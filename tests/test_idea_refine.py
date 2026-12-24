"""Check the idea directory helper from an independent project."""

import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

HELPER = (
    Path(__file__).resolve().parents[1]
    / "skills/agnostic-software-development/idea-refine/scripts/idea-refine.sh"
)


class IdeaRefineTest(unittest.TestCase):
    def test_workspace_module_cannot_shadow_json(self):
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            (project / "json.py").write_text("# Project-specific module\n")
            result = subprocess.run(
                ["sh", HELPER],
                cwd=project,
                env={"PATH": os.environ["PATH"], "PYTHONPATH": directory},
                capture_output=True,
                text=True,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(
                json.loads(result.stdout),
                {"status": "ready", "directory": "docs/ideas"},
            )
            self.assertTrue((project / "docs/ideas").is_dir())
