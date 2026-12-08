# Copyright (c) 2026 Bus Pirate (http://buspirate.com)
# SPDX-License-Identifier: MIT

"""Generate asciinema captures from Bus Pirate terminal commands."""

import argparse
from collections import deque
import json
import random
import time

from serial import Serial

from capture_script import parse_script_line, toolbar_setup_commands


def parse_arguments():
    parser = argparse.ArgumentParser(description="Generate Bus Pirate terminal asciinema captures.")
    parser.add_argument("-p", "--port", default="/dev/ttyUSB0")
    parser.add_argument("-b", "--baudrate", type=int, default=115200)
    parser.add_argument("-i", "--input", default="commands.txt")
    parser.add_argument("-o", "--output", default="../static/screencast/")
    parser.add_argument("-d", "--debug", action="store_true")
    parser.add_argument(
        "--toolbar",
        choices=("on", "off"),
        default="on",
        help="Save this toolbar state to bpconfig.bp before capture (default: on)",
    )
    return parser.parse_args()


def read_commands(input_file, toolbar):
    commands = [(0, line) for line in toolbar_setup_commands(toolbar)]
    with open(input_file, "r", encoding="utf-8") as file:
        commands.extend((line_number, line.strip()) for line_number, line in enumerate(file, 1))
    return deque(commands)


def write_cast_entry(file_handle, start_time, kind, value):
    timestamp = 0 if start_time is None else round(time.time() - start_time, 6)
    json.dump([f"{timestamp:.6f}", kind, value], file_handle)
    file_handle.write("\n")


def close_cast(file_handle, start_time):
    timestamp = 2 if start_time is None else round(time.time() - start_time, 6) + 2
    file_handle.write(f'[{timestamp}, "o", ""]\n')
    file_handle.close()


def main():
    args = parse_arguments()
    commands = read_commands(args.input, args.toolbar)

    state_idle = 0
    state_type = 1
    state_execute = 2
    state_wait_prompt = 3
    state_delay = 4
    state = state_idle

    type_queue = deque()
    next_type_time = 0.0
    next_state_time = 0.0
    pending_action = None

    asciinema_file = None
    start_time = None
    vt100_query = "\x1b7\x1b[999;999H\x1b[6n\x1b8"
    vt100_data_last = ""

    with Serial(args.port, args.baudrate, timeout=1) as serial:
        if args.debug:
            print(f"Connected to {args.port} at {args.baudrate} baud.")

        while commands or state != state_idle or asciinema_file is not None:
            data = serial.read(serial.in_waiting).decode("utf-8", errors="ignore")
            if data:
                if args.debug:
                    print(data, end="")
                if asciinema_file:
                    write_cast_entry(asciinema_file, start_time, "o", data)

                vt100_search = vt100_data_last + data
                if vt100_query in vt100_search:
                    serial.write(b"[24;80R")
                    vt100_data_last = ""
                else:
                    vt100_data_last = data

            now = time.time()
            if state == state_type:
                if type_queue and now >= next_type_time:
                    serial.write(bytes((type_queue.popleft(),)))
                    next_type_time = now + random.uniform(0.1, 0.4)
                if not type_queue:
                    state = state_execute
                    next_state_time = now + 1.0
                continue

            if state == state_execute:
                if now >= next_state_time:
                    serial.write(b"\r\n")
                    if pending_action.wait == "prompt":
                        state = state_wait_prompt
                    else:
                        state = state_delay
                        next_state_time = now + pending_action.wait
                continue

            if state == state_wait_prompt:
                if "\x03" in data:
                    state = state_delay
                    next_state_time = now + 1.0
                continue

            if state == state_delay:
                if now >= next_state_time:
                    state = state_idle
                continue

            if not commands:
                if asciinema_file is not None:
                    raise RuntimeError("cast is not closed with '# stop'")
                break

            line_number, line = commands.popleft()
            try:
                action = parse_script_line(line, line_number)
            except ValueError as error:
                raise SystemExit(f"Invalid capture script: {error}") from error

            if isinstance(action, str):
                if action == "stop":
                    if asciinema_file is None:
                        raise SystemExit("No cast file is open.")
                    close_cast(asciinema_file, start_time)
                    asciinema_file = None
                    start_time = None
                    continue

                if asciinema_file is not None:
                    close_cast(asciinema_file, start_time)
                asciinema_file = open(args.output + action + ".json", "w", encoding="utf-8")
                start_time = time.time()
                asciinema_file.write(
                    '{"version": 2, "width": 80, "height": 24, "timestamp": '
                    + str(time.time())
                    + ', "env": {"SHELL": "/bin/bash", "TERM": "xterm-256color"}}\n'
                )
                serial.write(b"\x02")
                state = state_delay
                next_state_time = now + 1.0
                continue

            if action.comment and asciinema_file:
                write_cast_entry(asciinema_file, start_time, "m", action.comment)

            pending_action = action
            if action.append_enter:
                type_queue.extend(action.payload)
                state = state_type
                next_type_time = 0.0
            else:
                serial.write(action.payload)
                if action.wait == "prompt":
                    state = state_wait_prompt
                else:
                    state = state_delay
                    next_state_time = now + action.wait


if __name__ == "__main__":
    main()
