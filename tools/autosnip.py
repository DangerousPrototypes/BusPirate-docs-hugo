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
    parser.add_argument("--toolbar", choices=("on", "off"), default="off")
    return parser.parse_args()


def read_commands(input_file, toolbar):
    commands = [(0, line) for line in toolbar_setup_commands(toolbar)]
    with open(input_file, "r", encoding="utf-8") as file:
        commands.extend((line_number, line.strip()) for line_number, line in enumerate(file, 1))
    return commands


def close_capture(filename, file_handle, output):
    output = re.sub(r"^\s*\n", "", output)
    output = output.replace(" ", "&nbsp;")
    output = output.replace("\x03", "")
    output = output.replace("\x07", "")
    file_handle.write(output)
    file_handle.close()

    with open(filename + ".vt1", "r", encoding="utf-8", newline="") as vt100_file:
        html_output = AnsiToHtml().to_html(vt100_file.read())
    with open(filename + ".html", "w", encoding="utf-8") as html_file:
        html_file.write(html_output)


def main():
    args = parse_arguments()
    commands = read_commands(args.input, args.toolbar)
    html_file = None

    state_idle = 0
    state_wait_prompt = 1
    state_delay = 2
    state_end = 3
    state = state_idle
    delay_time = 0
    prompt_drain_delay = 0.25

    output = ""
    current_filename = None
    vt100_query = "\x1b7\x1b[999;999H\x1b[6n\x1b8"
    vt100_data_last = ""

    with Serial(args.port, args.baudrate, timeout=1) as serial_conn:
        if args.debug:
            print(f"Connected to {args.port} at {args.baudrate} baud.")

        while state != state_end:
            data = serial_conn.read(serial_conn.in_waiting).decode("utf-8", errors="ignore")
            if data:
                if args.debug:
                    print(data, end="")
                if html_file:
                    output += data.replace("<", "&lt")

                vt100_search = vt100_data_last + data
                if vt100_query in vt100_search:
                    serial_conn.write(b"[24;80R")
                    vt100_data_last = ""
                    if args.debug:
                        print("VT100 query detected")
                        print("Sent VT100 reply")
                else:
                    vt100_data_last = data

            if state == state_idle:
                if not commands:
                    if html_file is not None:
                        raise RuntimeError(f"capture {current_filename} is not closed with '# stop'")
                    state = state_end
                    continue

                line_number, line = commands.pop(0)
                try:
                    action = parse_script_line(line, line_number)
                except ValueError as error:
                    raise SystemExit(f"Invalid capture script: {error}") from error

                if isinstance(action, str):
                    if action == "stop":
                        if html_file is None:
                            raise SystemExit("No file to close.")
                        close_capture(current_filename, html_file, output)
                        html_file = None
                        if args.debug:
                            print("Closed file.")
                    else:
                        if html_file is not None:
                            close_capture(current_filename, html_file, output)
                        current_filename = args.output + action
                        html_file = open(current_filename + ".vt1", "w", encoding="utf-8")
                        output = ""
                        serial_conn.write(b"\r")
                        state = state_wait_prompt
                        if args.debug:
                            print(f"Saving output to {action}.")
                    continue

                serial_conn.write(action.payload)
                if action.append_enter:
                    serial_conn.write(b"\r")
                if action.wait == "prompt":
                    state = state_wait_prompt
                else:
                    state = state_delay
                    delay_time = time.time() + action.wait

            elif state == state_wait_prompt:
                if "\x03" in data:
                    state = state_delay
                    delay_time = time.time() + prompt_drain_delay
                    if args.debug:
                        print("Prompt detected")

            elif state == state_delay:
                if time.time() >= delay_time:
                    state = state_idle


if __name__ == "__main__":
    main()
