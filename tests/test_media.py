from pathlib import Path
import runpy
import unittest
from unittest.mock import Mock, patch, call

X11 = Path(__file__).resolve().parents[1] / "config/x11"


class MediaTests(unittest.TestCase):
    def setUp(self):
        self.launch = runpy.run_path(str(X11 / "login-game"))["launch"]
        self.origin = ("tty2", "351")
        self.run = Mock(return_value=Mock(returncode=1))
        self.env = {"login": Mock(return_value=self.origin),
                    "active": Mock(return_value="tty8"),
                    "subprocess": Mock(run=self.run)}

    def test_return_to_original_console(self):
        with patch.dict(self.launch.__globals__, self.env):
            self.launch(self.origin)
        self.run.assert_has_calls([
            call(["chvt", "8"], check=True),
            call(["systemctl", "start", "--wait", "surco-game.service"]),
            call(["chvt", "2"], check=True),
        ])

    def test_login_changed(self):
        self.env["login"].return_value = None
        with patch.dict(self.launch.__globals__, self.env):
            self.launch(self.origin)
        self.run.assert_not_called()

    def test_existing_x_or_lookup_failure(self):
        for status in (0, 2):
            self.run.reset_mock()
            self.run.return_value.returncode = status
            with patch.dict(self.launch.__globals__, self.env):
                self.launch(self.origin)
            self.run.assert_called_once_with(["pgrep", "-x", "Xorg"])

    def test_helpers_parse(self):
        for name in ("surco-menu-hold", "surco-session"):
            compile((X11 / name).read_text(), name, "exec")
