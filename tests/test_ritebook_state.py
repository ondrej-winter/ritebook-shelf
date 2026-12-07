"""Exercise the documented Make entry point using only the locked local Git objects."""

import io
import json
import os
import shutil
import subprocess
import sys
import sysconfig
import tarfile
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class StateGateTest(unittest.TestCase):
    def test_consistent_install_and_independent_drift(self):
        lock_file = ROOT / "ritebook.lock"
        entries = json.loads(lock_file.read_bytes())["skills"]
        revision = entries[0]["source_revision"]
        git_dir = subprocess.check_output(
            ["git", "rev-parse", "--absolute-git-dir"], cwd=ROOT, text=True
        ).strip()
        with tempfile.TemporaryDirectory() as tmp:
            fixture = Path(tmp).resolve()
            archive = subprocess.check_output(
                ["git", "archive", revision, "skills", ".clinerules"], cwd=ROOT
            )
            with tarfile.open(fileobj=io.BytesIO(archive)) as tree:
                tree.extractall(fixture, filter="data")
            for entry in entries:
                shutil.copytree(
                    fixture / entry["skill_path"], fixture / entry["target"]
                )
            for name in ("ios-app-development", "macos-app-development"):
                source = Path("skills/apple-development") / name
                if not (fixture / source).exists():
                    shutil.copytree(ROOT / source, fixture / source)
                mirror = fixture / ".agents/skills" / name
                if not mirror.exists():
                    shutil.copytree(fixture / source, mirror)

            for name in (
                "Makefile",
                "ritebook.toml",
                "ritebook.lock",
                "scripts/check_ritebook_state.py",
            ):
                destination = fixture / name
                destination.parent.mkdir(exist_ok=True)
                shutil.copyfile(ROOT / name, destination)
            subprocess.run(
                [
                    Path(sysconfig.get_path("scripts")) / "ritebook",
                    "indexes",
                    "publish",
                    "--skills-root",
                    "skills",
                    "--name",
                    entries[0]["index_name"],
                ],
                cwd=fixture,
                check=True,
                capture_output=True,
            )

            def gate():
                return subprocess.run(
                    [
                        "make",
                        f"RITEBOOK_PYTHON={sys.executable}",
                        "check-ritebook-state",
                    ],
                    cwd=fixture,
                    env={**os.environ, "GIT_DIR": git_dir},
                    text=True,
                    capture_output=True,
                    check=False,
                )

            clean = gate()
            self.assertEqual(clean.returncode, 0, clean.stdout + clean.stderr)
            self.assertIn("Installed bytes vs lock (0 differing): OK", clean.stdout)
            entry = entries[0]
            canonical = fixture / entry["skill_file"]
            mirror = fixture / entry["target"] / "SKILL.md"
            original = canonical.read_bytes()
            mirror.write_bytes(original + b"\nChanged local workflow.\n")
            mismatch = gate()
            self.assertNotEqual(mismatch.returncode, 0)
            self.assertIn("mirror differs from canonical source", mismatch.stdout)
            self.assertIn(
                "Installed bytes vs lock (1 differing): FAIL", mismatch.stdout
            )
            canonical.write_bytes(mirror.read_bytes())
            drift = gate()
            self.assertNotEqual(drift.returncode, 0)
            self.assertIn("and Cline scaffold: OK", drift.stdout)
            self.assertIn(
                f"Historical lock at {revision[:12]} ({len(entries)} entries): OK",
                drift.stdout,
            )
            self.assertIn("Installed bytes vs lock (1 differing): FAIL", drift.stdout)
            self.assertEqual(
                (fixture / "ritebook.lock").read_bytes(), lock_file.read_bytes()
            )


if __name__ == "__main__":
    unittest.main()
