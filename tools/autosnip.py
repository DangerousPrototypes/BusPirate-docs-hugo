# Copyright (c) 2026 Bus Pirate (http://buspirate.com)
# SPDX-License-Identifier: MIT

"""Generate static HTML captures from Bus Pirate terminal commands."""

import argparse
from collections import deque
import re
import time

from ansi2html import AnsiToHtml
from serial import Serial

from capture_script import parse_script_line, toolbar_setup_commands


def parse_arguments():
    parser = argparse.ArgumentParser(description="Generate Bus Pirate terminal HTML captures.")
    parser.add_argument("-p", "--port", default="/dev/ttyUSB0")
    parser.add_argument("-b", "--baudrate", type=int, default=115200)
    parser.add_argument("-i", "--input", default="commands.txt")
    parser.add_argument("-o", "--output", default="../static/snippets/")
    parser.add_argument("-d", "--debug", action="store_true")
    parser.add_argument(
        "--toolbar",
        choices=("on", "off"),
        default="off",
        help="Save this toolbar state to bpconfig.bp before capture (default: off)",
    )
    return parser.parse_args()


def read_commands(input_file, toolbar):
    commands = [(0, line) for line in toolbar_setup_commands(toolbar)]
    with open(input_file, "r", encoding="utf-8") as file:
        commands.extend((line_number, line.strip()) for line_number, line in enumerate(file, 1))
    return deque(commands)


def close_capture(filename, file_handle, output):
    output = re.sub(r"^\s*\n", "", output)
    output = output.replace(" ", "&nbsp;")
    output = output.replace("\x03", "")
    output = output.replace("\x07", "")
    output = output.replace("\x0d", "")
    file_handle.write(output)
    file_handle.close()

    with open(filename + ".vt1", "r", encoding="utf-8") as vt100_file:
        html_output = AnsiToHtml().to_html(vt100_file.read())
    with open(filename + ".html", "w", encoding="utf-8") as html_file:
        html_file.write(html_output)


def update_last_prompt(received: str, pending: str) -> tuple[str, str]:
    combined = pending + received
    if "\x03" not in combined:
        return last_line(combined), combined
    marker = combined.rfind("\x03")
    before_marker = combined[:marker]
    prompt_start = before_marker.rfind("\n") + 1
    return before_marker[prompt_start:], combined[marker + 1 :]


def last_line(text: str) -> str:
    line = text.rsplit("\n", 1)[-1]
    return line[-4096:]


def main():
    args = parse_arguments()
    commands = read_commands(args.input, args.toolbar)

    state_idle = 0
    state_wait_prompt = 1
    state_delay = 2
    state = state_idle
    delay_time = 0.0
    prompt_settle_delay = 0.5

    html_file = None
    output = ""
    current_filename = None
    last_prompt = ""
    prompt_buffer = ""
    vt100_query = "\x1b7\x1b[999;999H\x1b[6n\x1b8"
    vt100_data_last = ""

    with Serial(args.port, args.baudrate, timeout=1) as serial:
        if args.debug:
            print(f"Connected to {args.port} at {args.baudrate} baud.")

        while commands or state != state_idle or html_file is not None:
            data = serial.read(serial.in_waiting).decode("utf-8", errors="ignore")
            if data:
                if args.debug:
                    print(data, end="")
                if html_file:
                    output += data.replace("<", "&lt")
                last_prompt, prompt_buffer = update_last_prompt(data, prompt_buffer)

                vt100_search = vt100_data_last + data
                if vt100_query in vt100_search:
                    serial.write(b"[24;80R")
                    vt100_data_last = ""
                else:
                    vt100_data_last = data

            now = time.time()
            if state == state_wait_prompt:
                if "\x03" in data:
                    state = state_delay
                    delay_time = now + prompt_settle_delay
                continue

            if state == state_delay:
                if now >= delay_time:
                    state = state_idle
                continue

            if not commands:
                if html_file is not None:
                    raise RuntimeError(f"capture {current_filename} is not closed with '# stop'")
                break

            line_number, line = commands.popleft()
            try:
                action = parse_script_line(line, line_number)
            except ValueError as error:
                raise SystemExit(f"Invalid capture script: {error}") from error

            if isinstance(action, str):
                if action == "stop":
                    if html_file is None:
                        raise SystemExit("No snippet file is open.")
                    close_capture(current_filename, html_file, output)
                    html_file = None
                    output = ""
                    continue

                if html_file is not None:
                    close_capture(current_filename, html_file, output)
                current_filename = args.output + action
                html_file = open(current_filename + ".vt1", "w", encoding="utf-8")
                output = last_prompt.replace("<", "&lt")
                continue

            serial.write(action.payload)
            if action.append_enter:
                serial.write(b"\r\n")
            if action.wait == "prompt":
                state = state_wait_prompt
            else:
                delay_time = now + action.wait
                state = state_delay


if __name__ == "__main__":
    main()
