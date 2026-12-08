# Copyright (c) 2026 Bus Pirate (http://buspirate.com)
# SPDX-License-Identifier: MIT

from dataclasses import dataclass
from typing import List, Optional, Union


@dataclass(frozen=True)
class CaptureAction:
    payload: bytes
    wait: Union[str, float]
    append_enter: bool = False
    comment: str = ""


_KEYS = {
    "backspace": b"\x7f",
    "ctrl-c": b"\x03",
    "ctrl-q": b"\x11",
    "ctrl-s": b"\x13",
    "delete": b"\x1b[3~",
    "down": b"\x1b[B",
    "end": b"\x1b[F",
    "enter": b"\r",
    "esc": b"\x1b",
    "escape": b"\x1b",
    "f1": b"\x1bOP",
    "f2": b"\x1bOQ",
    "f3": b"\x1bOR",
    "f4": b"\x1bOS",
    "f5": b"\x1b[15~",
    "f6": b"\x1b[17~",
    "f7": b"\x1b[18~",
    "f8": b"\x1b[19~",
    "f9": b"\x1b[20~",
    "f10": b"\x1b[21~",
    "f11": b"\x1b[23~",
    "f12": b"\x1b[24~",
    "home": b"\x1b[H",
    "insert": b"\x1b[2~",
    "left": b"\x1b[D",
    "pagedown": b"\x1b[6~",
    "pageup": b"\x1b[5~",
    "right": b"\x1b[C",
    "tab": b"\t",
    "up": b"\x1b[A",
}


def parse_wait(value: str) -> Union[str, float]:
    if value == "prompt":
        return "prompt"
    if value == "none":
        return 0.0
    try:
        seconds = float(value)
    except ValueError as error:
        raise ValueError(f"invalid wait value: {value}") from error
    if seconds < 0:
        raise ValueError("wait value cannot be negative")
    return seconds


def _key_names(tokens: List[str]) -> List[str]:
    names = []
    for token in tokens:
        names.extend(name for name in token.split(",") if name)
    return names


def parse_script_line(line: str, line_number: int) -> Union[CaptureAction, str]:
    stripped = line.strip()
    command_text, separator, comment = stripped.partition("#")
    command_text = command_text.strip()
    comment = comment.strip() if separator else ""

    if not command_text:
        if comment:
            return comment
        return CaptureAction(b"\r\n", "prompt", comment=comment)

    if not (command_text.startswith("<") and command_text.endswith(">")):
        return CaptureAction(command_text.encode("utf-8"), "prompt", append_enter=True, comment=comment)

    tokens = command_text[1:-1].split()
    if not tokens:
        raise ValueError(f"line {line_number}: empty capture directive")

    wait: Union[str, float] = 0.25
    wait_tokens = [token for token in tokens if token.startswith("wait=")]
    if len(wait_tokens) > 1:
        raise ValueError(f"line {line_number}: only one wait value is allowed")
    if wait_tokens:
        wait = parse_wait(wait_tokens[0].partition("=")[2])
    tokens = [token for token in tokens if not token.startswith("wait=")]

    if not tokens:
        raise ValueError(f"line {line_number}: directive has no action")

    if tokens[0] == "delay":
        if len(tokens) != 2 or wait_tokens:
            raise ValueError(f"line {line_number}: use <delay seconds>")
        return CaptureAction(b"", parse_wait(tokens[1]), comment=comment)

    if tokens[0] == "command":
        command = " ".join(tokens[1:])
        if not command:
            raise ValueError(f"line {line_number}: command directive has no command")
        return CaptureAction(command.encode("utf-8"), wait, append_enter=True, comment=comment)

    names = tokens[1:] if tokens[0] in ("key", "keys") else tokens
    if not names:
        raise ValueError(f"line {line_number}: key directive has no key")

    payload = b""
    for name in _key_names(names):
        normalized = name.lower()
        if normalized.startswith("ctrl-") and len(normalized) == 6 and normalized[-1].isalpha():
            payload += bytes((ord(normalized[-1].lower()) & 0x1F,))
        elif normalized in _KEYS:
            payload += _KEYS[normalized]
        else:
            raise ValueError(f"line {line_number}: unknown key: {name}")
    return CaptureAction(payload, wait, comment=comment)


def toolbar_setup_commands(toolbar: Optional[str]) -> List[str]:
    if toolbar is None:
        return []
    if toolbar not in ("on", "off"):
        raise ValueError("toolbar setup must be 'on' or 'off'")
    return ["c", "3", "2" if toolbar == "on" else "1", "x"]
