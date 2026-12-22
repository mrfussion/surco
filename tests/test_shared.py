import runpy
import tempfile
import unittest
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]


class SharedTests(unittest.TestCase):
    def test_lite(self):
        install = runpy.run_path(str(ROOT / "tools/setup-netsurf.py"))["install"]
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp) / "my browser"
            defaults = Path(temp) / "defaults"
            defaults.write_text("Other|example.org|https://example.org/?q=%s||\n")
            folder.mkdir()
            choices = folder / "Choices"
            original = "enable_javascript:1\nhomepage_url:about:blank\n"
            choices.write_text(original)
            for _ in range(2):
                install(folder, defaults)
            self.assertEqual((folder / "Choices.before-lite").read_text(), original)
            self.assertEqual(choices.read_text().count("homepage_url:"), 1)
            self.assertIn("enable_javascript:1", choices.read_text())
            fields = dict(row.split(":", 1) for row in choices.read_text().splitlines())
            providers = (folder / "SearchEngines").read_text().splitlines()
            self.assertEqual(len(providers), 2)
            self.assertIn("https://lite.duckduckgo.com/lite/?q=%s",
                          providers[int(fields["search_provider"])])
            self.assertEqual(urlparse(fields["homepage_url"]).scheme, "file")
            self.assertIn('name="q"', (folder / "inicio.html").read_text())

    def test_shared_paths(self):
        launcher = (ROOT / "config/x11/scummvm").read_text()
        self.assertIn('--config="$lib/scummvm.ini"', launcher)
        self.assertIn('--savepath="$lib/saves"', launcher)
        self.assertIn("flock -n", launcher)
        dropin = ROOT / "config/x11/shared-library.conf"
        self.assertIn("SupplementaryGroups=users", dropin.read_text())
