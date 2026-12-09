# Copyright (c) 2026 Bus Pirate (http://buspirate.com)
# SPDX-License-Identifier: MIT

import unittest

from autosnip import update_last_prompt
from capture_script import parse_script_line, toolbar_setup_commands


class CaptureScriptTests(unittest.TestCase):
    def test_ordinary_command_keeps_prompt_wait_and_enter(self):
        action = parse_script_line("m i2c -h # mode help", 1)
        self.assertEqual(action.payload, b"m i2c -h")
        self.assertTrue(action.append_enter)
        self.assertEqual(action.wait, "prompt")
        self.assertEqual(action.comment, "mode help")

    def test_control_key_defaults_to_short_delay_without_enter(self):
        action = parse_script_line("<ctrl-q>", 2)
        self.assertEqual(action.payload, b"\x11")
        self.assertFalse(action.append_enter)
        self.assertEqual(action.wait, 0.25)

    def test_key_sequence_waits_for_prompt(self):
        action = parse_script_line("<ctrl-q wait=prompt>", 3)
        self.assertEqual(action.payload, b"\x11")
        self.assertEqual(action.wait, "prompt")

    def test_named_sequence_is_atomic(self):
        action = parse_script_line("<keys tab,ctrl-c wait=1>", 4)
        self.assertEqual(action.payload, b"\t\x03")
        self.assertEqual(action.wait, 1.0)

    def test_command_directive_can_open_fullscreen_app(self):
        action = parse_script_line("<command edit notes.txt wait=1.5>", 5)
        self.assertEqual(action.payload, b"edit notes.txt")
        self.assertTrue(action.append_enter)
        self.assertEqual(action.wait, 1.5)

    def test_capture_control_is_preserved(self):
        self.assertEqual(parse_script_line("# cmdref-info", 6), "cmdref-info")
        self.assertEqual(parse_script_line("# stop", 7), "stop")

    def test_invalid_key_names_fail_with_line_number(self):
        with self.assertRaisesRegex(ValueError, "line 8.*not-a-key"):
            parse_script_line("<not-a-key>", 8)

    def test_toolbar_setup_saves_configuration(self):
        self.assertEqual(toolbar_setup_commands("off"), ["c", "3", "1", "x"])
        self.assertEqual(toolbar_setup_commands("on"), ["c", "3", "2", "x"])
        self.assertEqual(toolbar_setup_commands(None), [])

    def test_prompt_extraction_uses_last_firmware_marker(self):
        prompt, pending = update_last_prompt("old output\r\n\x1b[0mHiZ> \x03", "")
        self.assertEqual(prompt, "\x1b[0mHiZ> ")
        self.assertEqual(pending, "")

    def test_prompt_extraction_handles_split_serial_reads(self):
        prompt, pending = update_last_prompt("output\r\nHiZ> ", "")
        self.assertEqual(prompt, "HiZ> ")
        prompt, pending = update_last_prompt("\x03", pending)
        self.assertEqual(prompt, "HiZ> ")
        self.assertEqual(pending, "")


if __name__ == "__main__":
    unittest.main()
