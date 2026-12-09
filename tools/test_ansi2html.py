# Copyright (c) 2026 Bus Pirate (http://buspirate.com)
# SPDX-License-Identifier: MIT

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from ansi2html import AnsiToHtml


class AnsiToHtmlTests(unittest.TestCase):
    def test_unsupported_cursor_movement_does_not_truncate_output(self):
        output = AnsiToHtml().to_html("HiZ> \x1b[5Ci\x1b[6C\r\nresult\r\n")
        self.assertEqual(output, "HiZ> i\nresult\n")

    def test_color_and_cursor_controls_are_both_handled(self):
        output = AnsiToHtml().to_html("\x1b[38;2;1;2;3mDIO>\x1b[0m\x1b[2;8H f")
        self.assertEqual(output, '<span style="color:rgb(1,2,3)">DIO></span> f')

    def test_linenose_prompt_redraw_keeps_only_final_line(self):
        capture = (
            "I2C> \x1b[0K\x1b[5C\r\x1b[0K\x1b[6CI2C> m"
            "\x1b[0;95;49m [mode]\x1b[0m\x1b[0K\x1b[7C"
            "\r\x1b[0K\x1b[6CI2C> m h\x1b[0m\x1b[0K\x1b[8C"
            "\r\x1b[0K\x1b[6CI2C> m hiz\r\n"
        )
        output = AnsiToHtml().to_html(capture)
        self.assertEqual(output, "I2C> m hiz\n")

    def test_each_ghost_hint_is_discarded(self):
        capture = (
            "\x1b[38;2;1;2;3mHiZ>\x1b[0m W \x1b[0;95;49m[volts]\x1b[0m\x1b[0K"
            "\r\x1b[6C\r"
            "\x1b[38;2;1;2;3mHiZ>\x1b[0m W -u \x1b[0;95;49m<%>\x1b[0m\x1b[0K"
            "\r\x1b[7C\r"
            "\x1b[38;2;1;2;3mHiZ>\x1b[0m W -h\x1b[0K\r\x1b[9C\r\n"
        )
        output = AnsiToHtml().to_html(capture)
        self.assertEqual(output, '<span style="color:rgb(1,2,3)">HiZ></span> W -h\n')

    def test_ordinary_crlf_is_not_collapsed(self):
        output = AnsiToHtml().to_html("first\r\nsecond\r\n")
        self.assertEqual(output, "first\nsecond\n")

    def test_vt1_file_read_preserves_cr_redraws(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "capture.vt1"
            path.write_bytes(b"HiZ> first\r\x1b[0K\rHiZ> final\r\n")
            with path.open("r", encoding="utf-8", newline="") as capture:
                output = AnsiToHtml().to_html(capture.read())
            self.assertEqual(output, "HiZ> final\n")


if __name__ == "__main__":
    unittest.main()
