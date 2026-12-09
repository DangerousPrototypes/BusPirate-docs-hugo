# Copyright (c) 2026 Bus Pirate (http://buspirate.com)
# SPDX-License-Identifier: MIT

import unittest

from ansi2html import AnsiToHtml


class AnsiToHtmlTests(unittest.TestCase):
    def test_unsupported_cursor_movement_does_not_truncate_output(self):
        output = AnsiToHtml().to_html("HiZ> \x1b[5Ci\x1b[6C\r\nresult\r\n")
        self.assertEqual(output, "HiZ> i\nresult\n")

    def test_color_and_cursor_controls_are_both_handled(self):
        output = AnsiToHtml().to_html("\x1b[38;2;1;2;3mDIO>\x1b[0m\x1b[2;8H f")
        self.assertEqual(output, '<span style="color:rgb(1,2,3)">DIO></span> f')


if __name__ == "__main__":
    unittest.main()
