#!/usr/bin/env python3
# Copyright (c) 2026 Bus Pirate (http://buspirate.com)
# SPDX-License-Identifier: MIT

"""Refresh the command-reference capture suite with one command."""

import argparse
from pathlib import Path
import re
import subprocess
import sys


TOOLS_DIR = Path(__file__).resolve().parent
REFERENCE_FILE = TOOLS_DIR.parent / "content" / "docs" / "command-reference.md"
MASTER_SNIP = TOOLS_DIR / "cmdref-snip.txt"
MASTER_CAST = TOOLS_DIR / "cmdref-cast.txt"
PLATFORM_SCRIPTS = (TOOLS_DIR / "cmdref-rp2350-snip.txt",)

EXCLUDED = {
    "cmdref-otpdump": "requires an RP2350 firmware target",
    "cmdref-usbpd-status": "requires an AP33772S and USB PD source",
    "cmdref-usbpd-request-fixed": "requires an AP33772S and USB PD source",
    "cmdref-usbpd-request-programmable": "requires an AP33772S and USB PD source",
    "cmdref-usbpd-reset": "requires an AP33772S and USB PD source",
    "cmdref-usbpd-help": "belongs to the dedicated USB PD capture suite",
    "cmdref-i2c-example": "contains external I2C transactions",
}


def capture_ids(path: Path) -> set[str]:
    return {
        line.partition("#")[2].strip()
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip().startswith("#") and line.strip() != "# stop"
    }


def referenced_capture_ids() -> set[str]:
    text = REFERENCE_FILE.read_text(encoding="utf-8")
    return set(re.findall(r"(?:snippets/|screencast/)([A-Za-z0-9-]+)\.(?:html|json)", text))


def report_coverage() -> bool:
    snips = capture_ids(MASTER_SNIP)
    casts = capture_ids(MASTER_CAST)
    master = snips | casts
    for script in PLATFORM_SCRIPTS:
        master.update(capture_ids(script))
    referenced = referenced_capture_ids()
    omitted = referenced - master
    omissions = sorted(capture for capture in omitted if capture.startswith("cmdref-") and capture not in EXCLUDED)
    print(f"Master snips: {len(snips)}")
    print(f"Master casts: {len(casts)}")
    print(f"Platform-specific scripts: {len(PLATFORM_SCRIPTS)}")
    if omissions:
        print("Unclassified command-reference captures:")
        for capture in omissions:
            print(f"  - {capture}")
        return False
    print("Classified exceptions:")
    for capture, reason in sorted(EXCLUDED.items()):
        if capture in referenced:
            print(f"  - {capture}: {reason}")
    dedicated = sorted(capture for capture in omitted if not capture.startswith("cmdref-"))
    print(f"Dedicated external-device captures left in place: {len(dedicated)}")
    return True


def verify_outputs(snips: set[str], casts: set[str]) -> None:
    snippet_dir = TOOLS_DIR.parent / "static" / "snippets"
    cast_dir = TOOLS_DIR.parent / "static" / "screencast"
    missing = [
        *(f"{capture}.html" for capture in snips if not (snippet_dir / f"{capture}.html").is_file()),
        *(f"{capture}.vt1" for capture in snips if not (snippet_dir / f"{capture}.vt1").is_file()),
        *(f"{capture}.json" for capture in casts if not (cast_dir / f"{capture}.json").is_file()),
    ]
    if missing:
        raise RuntimeError("missing generated captures: " + ", ".join(missing))
    broken = []
    for capture in snips:
        content = (snippet_dir / f"{capture}.vt1").read_text(encoding="utf-8", errors="ignore")
        if capture not in EXCLUDED and ("Invalid&nbsp;command" in content or "Invalid command" in content):
            broken.append(f"{capture}: invalid-command error")
    if broken:
        raise RuntimeError("broken snippet captures: " + ", ".join(broken))


def command_for(tool: str, args: argparse.Namespace) -> list[str]:
    command = [
        sys.executable,
        str(TOOLS_DIR / tool),
        "-p",
        args.port,
        "-b",
        str(args.baudrate),
        "-i",
        str(MASTER_SNIP if tool == "autosnip.py" else MASTER_CAST),
        "--toolbar",
        "off" if tool == "autosnip.py" else "on",
    ]
    if args.debug:
        command.append("-d")
    return command


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("-p", "--port", default="/dev/ttyUSB0")
    parser.add_argument("-b", "--baudrate", type=int, default=115200)
    parser.add_argument("-d", "--debug", action="store_true")
    parser.add_argument("--dry-run", action="store_true", help="audit and print commands without opening the serial port")
    phase = parser.add_mutually_exclusive_group()
    phase.add_argument("--snips-only", action="store_true", help="run only the static snippet phase")
    phase.add_argument("--casts-only", action="store_true", help="run only the asciinema cast phase")
    args = parser.parse_args()

    if not report_coverage():
        return 1
    commands = []
    if not args.casts_only:
        commands.append(command_for("autosnip.py", args))
    if not args.snips_only:
        commands.append(command_for("autocast.py", args))
    for command in commands:
        print("$", " ".join(command))
        if not args.dry_run:
            subprocess.run(command, cwd=TOOLS_DIR, check=True)
    if not args.dry_run:
        verify_outputs(set() if args.casts_only else capture_ids(MASTER_SNIP),
                       set() if args.snips_only else capture_ids(MASTER_CAST))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
