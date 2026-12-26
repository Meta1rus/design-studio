"""Run from the root with python3 -m unittest discover -s tests -v."""
import io
import json
from pathlib import Path
import subprocess
import sys
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "plugins/design-studio/skills/design-ui"
sys.path.insert(0, str(SKILL / "scripts"))
sys.path.insert(0, str(ROOT / "tools"))
import check_ui
import build_studio


class UIChecks(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run([sys.executable, str(SKILL / "scripts/check_ui.py"), *args],
                              capture_output=True, text=True, timeout=10)

    def test_endpoints(self):
        self.assertAlmostEqual(check_ui.contrast("#000", "fff"), 21)
        self.assertAlmostEqual(check_ui.contrast("#ABC", "aabbcc"), 1)

    def test_demo(self):
        r = self.run_cli("--pair", "text", "FFFFFF", "0D9488",
                         "--pair", "text", "000", "0D9488")
        self.assertEqual(r.returncode, 1)
        self.assertIn("3.744:1", r.stdout)
        self.assertIn("5.609:1", r.stdout)

    def test_threshold_uses_unrounded_value(self):
        self.assertEqual(self.run_cli("--pair", "text", "777", "fff").returncode, 1)
        self.assertEqual(self.run_cli("--pair", "text", "767676", "fff").returncode, 0)
        self.assertEqual(self.run_cli("--pair", "large", "777", "fff").returncode, 0)
        self.assertEqual(self.run_cli("--pair", "control", "777", "fff").returncode, 0)

    def test_bad_input(self):
        for args in [[], ["--pair", "text", "ffee", "fff"],
                     ["--pair", "label", "000", "fff"], ["--font", "missing.ttf"]]:
            with self.subTest(args=args):
                self.assertEqual(self.run_cli(*args).returncode, 2)

    def test_missing_characters_keep_order(self):
        table = {ord("Е"): "uni0415", ord("Й"): ".notdef"}
        self.assertEqual(check_ui.missing_chars(table, "Е Ё Й Ёё"), "ЁЙё")


class StudioBuild(unittest.TestCase):
    def test_catalog(self):
        catalog = json.loads((ROOT / build_studio.CATALOG).read_bytes())
        plugin = ROOT / catalog["plugins"][0]["source"]["path"]
        self.assertTrue((plugin / "plugin.json").is_file())
        self.assertTrue((plugin / "skills/design-ui/SKILL.md").is_file())
        manifest = json.loads((ROOT / "tools/sources.json").read_bytes())
        self.assertEqual(set(manifest), set(build_studio.ROLES))

    def test_reject_modified_archive(self):
        buffer = io.BytesIO()
        with zipfile.ZipFile(buffer, "w") as archive:
            archive.writestr("snapshot/skill/test.md", "modified")
        spec = {"repo": "example/demo", "base": "skill", "files": {"test.md": "0"*40}}
        with zipfile.ZipFile(buffer) as archive, self.assertRaisesRegex(ValueError, "mismatch"):
            list(build_studio.verified_files(archive, spec))

    def test_reject_non_relative_paths(self):
        for value in ("../file", "dir/../file", "a\\b", "C:/file", "/file"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                build_studio.relative_path(value)


if __name__ == "__main__":
    unittest.main()
