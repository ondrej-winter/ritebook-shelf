"""Exercise the shelf's Make targets in disposable, local-only consumers."""

import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class ShelfTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.project = Path(temp.name).resolve()
        for name in ("skills", ".clinerules", "scripts"):
            shutil.copytree(ROOT / name, self.project / name)
        for name in ("Makefile", "apm.yml", "apm.lock.yaml"):
            shutil.copyfile(ROOT / name, self.project / name)
        self.skills = self.project / "skills"
        self.mirrors = self.project / ".agents/skills"

    def make(self, target, *, fails=False):
        result = subprocess.run(
            ["make", target],
            cwd=self.project,
            check=False,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
        )
        self.assertEqual(result.returncode != 0, fails, result.stdout)
        return result.stdout

    def test_collection_update_and_local_edits(self):
        self.make("sync-skills")
        expected = {"ios-app-development", "macos-app-development"}
        for collection in ("agnostic-software-development", "writing-and-editing"):
            expected.update(
                p.parent.name for p in (self.skills / collection).glob("*/SKILL.md")
            )
        self.assertEqual({p.name for p in self.mirrors.iterdir()}, expected)
        self.make("check-apm-state")

        new = self.skills / "writing-and-editing/example-skill"
        new.mkdir()
        (new / "SKILL.md").write_text(
            "---\nname: example-skill\ndescription: Check new skills.\n---\n# Example\n"
        )
        (new / "example.txt").write_bytes(b"resource\n")
        lock = self.project / "apm.lock.yaml"
        before = lock.read_bytes()
        self.make("check-apm-state", fails=True)
        self.assertEqual(lock.read_bytes(), before)
        self.make("sync-skills")
        resource = self.mirrors / new.name / "example.txt"
        self.assertEqual(resource.read_bytes(), b"resource\n")
        self.assertNotEqual(lock.read_bytes(), before)

        resource.write_bytes(b"local edit\n")
        unrelated = self.mirrors / "independent/SKILL.md"
        unrelated.parent.mkdir()
        unrelated.write_bytes(b"keep me\n")
        self.make("sync-skills")
        self.assertEqual(resource.read_bytes(), b"local edit\n")
        self.assertEqual(unrelated.read_bytes(), b"keep me\n")
        output = self.make("check-apm-state", fails=True)
        self.assertIn("example-skill/example.txt", output)
        self.assertIn("independent", output)

    def test_scaffold_drift(self):
        rule = self.project / ".clinerules/000-readme.md"
        rule.write_text("changed\n")
        self.assertIn("000-readme.md", self.make("check-apm-state", fails=True))

    def test_all_collections_as_a_consumer(self):
        collections = sorted(p for p in self.skills.iterdir() if p.is_dir())
        (self.project / "apm.yml").write_text(
            "name: example-consumer\nversion: 1.0.0\ntargets: [agent-skills]\n"
            "dependencies:\n  apm:\n"
            + "".join(f"    - path: ./skills/{p.name}\n" for p in collections)
        )
        self.make("sync-skills")
        packages = list(self.skills.glob("*/*/SKILL.md"))
        self.assertEqual(len(packages), len(list(self.mirrors.iterdir())))
        self.assertEqual(
            {p.parent.name for p in packages}, {p.name for p in self.mirrors.iterdir()}
        )
        self.make("check-apm-state")


if __name__ == "__main__":
    unittest.main()
