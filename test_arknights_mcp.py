"""Safety checks with synthetic frames, not a running game."""
import asyncio
import contextlib
import io
import sys
import re
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import numpy as np

import arknights_mcp as m


class TestGuards(unittest.TestCase):
    target = (123, 456, 4, 3, 1.0)

    def run_tool(self, name, args=None):
        return asyncio.run(self.server.call_tool(name, args or {}))

    def setUp(self):
        self.driver = Mock()
        self.driver.post_click.return_value.wait.return_value.succeeded = True
        self.grab = Mock(return_value=np.full((3, 4, 3), 128, dtype=np.uint8))
        for patcher in (
            patch.object(m, "find_window", return_value=self.target),
            patch.object(m, "input_allowed", return_value=True),
            patch.object(m.Controller, "grab", self.grab),
            patch.object(m.Controller, "get", return_value=self.driver),
        ):
            self.addCleanup(patcher.stop)
            patcher.start()
        self.server = m.make_server(Path("Arknights.exe"), True)

    def shot(self):
        output = self.run_tool("screenshot")
        return re.search(r"frame_id=(\S+)", output[0].text).group(1)

    def click(self, frame, x=2, y=1, **kwargs):
        return self.run_tool("click", {"frame_id": frame, "x": x, "y": y, "settle_ms": 0, **kwargs})

    def test_default_read_only(self):
        self.server = m.make_server(Path("Arknights.exe"))
        names = {t.name for t in asyncio.run(self.server.list_tools())}
        self.assertEqual(names, {"status", "screenshot"})

    def test_dev_mode_exposes_limited_operations(self):
        names = {t.name for t in asyncio.run(self.server.list_tools())}
        self.assertEqual(names, {"status", "screenshot", "click", "swipe"})

    def test_no_replay(self):
        frame = self.shot()
        self.click(frame)
        with self.assertRaisesRegex(Exception, "截图编号"):
            self.click(frame)
        self.driver.post_click.assert_called_once_with(2, 1)

    def test_expired_frame(self):
        with patch.object(m.time, "monotonic", return_value=100):
            frame = self.shot()
        with patch.object(m.time, "monotonic", return_value=131):
            with self.assertRaisesRegex(Exception, "截图编号"):
                self.click(frame)
        self.driver.post_click.assert_not_called()

    def test_bounds_and_strict_type(self):
        for value in (-1, 4, 1.5, True):
            with self.subTest(value=value):
                with self.assertRaises(Exception):
                    self.click(self.shot(), x=value)
        self.driver.post_click.assert_not_called()

    def test_process_restart_denied(self):
        frame = self.shot()
        m.find_window.return_value = (*self.target[:4], 2.0)
        with self.assertRaisesRegex(Exception, "窗口已变化"):
            self.click(frame)
        self.driver.post_click.assert_not_called()

    def test_wrong_integrity_denied(self):
        frame = self.shot()
        m.input_allowed.return_value = False
        with self.assertRaisesRegex(Exception, "权限不匹配"):
            self.click(frame)
        self.driver.post_click.assert_not_called()

    def test_swipe_timing_bounds(self):
        args = {"frame_id": self.shot(), "x1": 0, "y1": 0, "x2": 3, "y2": 2, "duration_ms": 3001}
        with self.assertRaisesRegex(Exception, "时长"):
            self.run_tool("swipe", args)
        self.driver.post_swipe.assert_not_called()


class TestCLI(unittest.TestCase):
    def test_input_flag_must_be_explicit(self):
        args = ["arknights_mcp.py", "--game", "Arknights.exe", "--enable-in"]
        error = io.StringIO()
        with patch.object(sys, "argv", args), contextlib.redirect_stderr(error):
            with self.assertRaises(SystemExit) as exc:
                m.main()
        self.assertEqual(exc.exception.code, 2)
        self.assertIn("unrecognized arguments: --enable-in", error.getvalue())


if __name__ == "__main__":
    unittest.main()
