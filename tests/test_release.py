#!/usr/bin/env python3
"""Verify deterministic release assets and their embedded source."""

from __future__ import annotations

import hashlib
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile

REPO = Path(__file__).resolve().parents[1]
VERSION = (REPO / "VERSION").read_text(encoding="utf-8").strip()
SCRIPT = REPO / "scripts" / "build_release.py"


class ReleaseAssetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.temp = tempfile.TemporaryDirectory(prefix="frontier-weaver-release-test-")
        cls.output = Path(cls.temp.name) / "release"
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "--output", str(cls.output)],
            text=True,
            capture_output=True,
            check=False,
        )
        if result.returncode:
            raise AssertionError(f"Release build failed:\n{result.stdout}\n{result.stderr}")
        cls.assets = cls.output / "assets"
        cls.skill = cls.assets / f"universal-frontier-research-{VERSION}.skill"
        cls.adapters = cls.assets / f"frontier-weaver-{VERSION}-adapters.zip"
        cls.source = cls.assets / f"frontier-weaver-{VERSION}-opensource.zip"

    @classmethod
    def tearDownClass(cls) -> None:
        cls.temp.cleanup()

    def test_expected_assets_and_notes(self) -> None:
        self.assertTrue(self.skill.is_file())
        self.assertTrue(self.adapters.is_file())
        self.assertTrue(self.source.is_file())
        notes = (self.output / "RELEASE_NOTES.md").read_text(encoding="utf-8")
        self.assertIn(f"# Frontier Weaver v{VERSION}", notes)
        self.assertIn("## Release assets", notes)

    def test_skill_archive_matches_canonical_source(self) -> None:
        with zipfile.ZipFile(self.skill) as archive:
            self.assertIsNone(archive.testzip())
            for path in (REPO / "universal-frontier-research").rglob("*"):
                if not path.is_file() or "__pycache__" in path.parts or path.suffix in {".pyc", ".pyo"}:
                    continue
                name = f"universal-frontier-research/{path.relative_to(REPO / 'universal-frontier-research').as_posix()}"
                self.assertEqual(archive.read(name), path.read_bytes())

    def test_adapter_archive_is_complete_and_deterministic(self) -> None:
        with zipfile.ZipFile(self.adapters) as archive:
            self.assertIsNone(archive.testzip())
            names = archive.namelist()
            self.assertEqual(names, sorted(names))
            self.assertEqual(len(names), 326)
            self.assertIn("canonical/universal-frontier-research/scripts/compare_workflows.py", names)
            self.assertTrue(all(info.date_time == (1980, 1, 1, 0, 0, 0) for info in archive.infolist()))
            self.assertIn("agent-plugin/plugin.json", names)
            self.assertIn("scenarios/scenarios/index.md", names)

    def test_open_source_archive_contains_automation_and_generated_dist(self) -> None:
        with zipfile.ZipFile(self.source) as archive:
            self.assertIsNone(archive.testzip())
            names = set(archive.namelist())
            self.assertIn("frontier-weaver/.github/workflows/ci.yml", names)
            self.assertIn("frontier-weaver/.github/workflows/release.yml", names)
            self.assertIn("frontier-weaver/LICENSE.txt", names)
            self.assertIn("frontier-weaver/tests/test_distribution.py", names)
            self.assertIn("frontier-weaver/tests/test_release.py", names)
            self.assertIn("frontier-weaver/dist/build-manifest.json", names)
            self.assertIn("frontier-weaver/dist/universal-frontier-research-dist.zip", names)
            self.assertFalse(any("__pycache__" in name or name.endswith(".pyc") for name in names))

    def test_checksums_match_assets(self) -> None:
        lines = (self.assets / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(lines), 3)
        for line in lines:
            digest, name = line.split("  ", 1)
            payload = (self.assets / name).read_bytes()
            self.assertEqual(hashlib.sha256(payload).hexdigest(), digest)


if __name__ == "__main__":
    unittest.main(verbosity=2)
