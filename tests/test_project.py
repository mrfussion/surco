import gzip
import hashlib
from pathlib import Path
import re
import tempfile
import unittest

from tools.verify_backup import layout, verify

ROOT = Path(__file__).resolve().parents[1]


class ProjectTests(unittest.TestCase):
    def test_local_links(self):
        for path in ROOT.rglob("*.md"):
            for link in re.findall(r"\]\(([^)]+)\)", path.read_text()):
                if not link.startswith("https://"):
                    target = (path.parent / link.split("#")[0]).resolve()
                    self.assertIn(ROOT, target.parents)
                    self.assertTrue(target.exists(), (path, link))

    def test_boot_profiles(self):
        for profile in ("baseline", "bt1"):
            config = (ROOT / "config" / (profile + ".config")).read_text().splitlines()
            for flag in ("EXT4_FS=y", "USB_G_SERIAL=y", "U_SERIAL_CONSOLE=y", "BRCMFMAC=m"):
                self.assertIn("CONFIG_" + flag, config)
            self.assertEqual("CONFIG_BT_HCIUART=m" in config, profile == "bt1")
        self.assertNotIn("mmcblk2", (ROOT / "boot/init").read_text())

    def test_sd_boot_failure_stops(self):
        init = (ROOT / "boot/init").read_text()
        self.assertNotRegex(init, r"(?m)^\s*exec\s+.*\b(?:sh|ash|bash)\b")
        self.assertIn("|| stop_boot", init)
        self.assertIn("while :; do /bin/busybox sleep 60; done", init)

    def test_layout(self):
        sizes = dict(layout())
        self.assertEqual(len(sizes), 956)
        self.assertEqual(sum(sizes.values()), 62521344 * 512 + 1048576)

    def test_verifier(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            name = "mmcblk2-00000MiB.img"
            data = b"test"
            manifest = d / "SHA256-uncompressed.txt"
            manifest.write_text(hashlib.sha256(data).hexdigest() + "  " + name + "\n")
            p = d / (name + ".gz")
            p.write_bytes(gzip.compress(data))
            self.assertEqual(verify(d, {name: 4}), 0)
            self.assertEqual(verify(d, {name: 4, "other": 4}), 2)
            p.write_bytes(gzip.compress(b"oops"))
            with self.assertRaises(ValueError):
                verify(d, {name: 4})
            manifest.write_text(manifest.read_text() * 2)
            with self.assertRaises(ValueError):
                verify(d, {name: 4})
