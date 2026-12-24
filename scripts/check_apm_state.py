"""Reproduce the local APM install without writing to the checkout."""

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def snapshot(root):
    """Include file contents and executable bits, and reject links."""
    if root.is_symlink() or not root.is_dir():
        raise ValueError(f"expected a directory: {root}")
    files = {}
    for path in root.rglob("*"):
        if path.is_symlink():
            raise ValueError(f"unexpected symlink: {path}")
        if path.is_dir():
            files[path.relative_to(root)] = None
        elif path.is_file():
            files[path.relative_to(root)] = (
                path.read_bytes(),
                path.stat().st_mode & 0o111,
            )
        else:
            raise ValueError(f"unexpected file type: {path}")
    return files


def compare(expected, actual):
    left, right = snapshot(expected), snapshot(actual)
    if left != right:
        paths = left.keys() ^ right.keys()
        paths.update(p for p in left.keys() & right.keys() if left[p] != right[p])
        raise ValueError(
            f"{actual} differs from {expected}: " + ", ".join(map(str, sorted(paths)))
        )


def check(root, scratch, apm):
    skills = root / "skills"
    mirrors = root / ".agents/skills"
    scaffold = "author-agents-config/assets/clinerules"
    compare(root / ".clinerules", skills / "agnostic-software-development" / scaffold)
    compare(root / ".clinerules", mirrors / scaffold)

    for name in ("apm.yml", "apm.lock.yaml"):
        shutil.copyfile(root / name, scratch / name)
    shutil.copytree(skills, scratch / "skills", symlinks=True)
    subprocess.run([*apm, "install", "--frozen"], cwd=scratch, check=True)
    subprocess.run([*apm, "audit", "--ci"], cwd=scratch, check=True)
    compare(scratch / ".agents/skills", mirrors)

    # Check that APM preserved each entire source package, including resources.
    installed = list(mirrors.iterdir())
    for mirror in installed:
        sources = list(skills.glob(f"*/{mirror.name}"))
        if len(sources) != 1 or not (sources[0] / "SKILL.md").is_file():
            raise ValueError(f"expected one canonical skill for {mirror.name}")
        compare(sources[0], mirror)
    print(f"Verified {len(installed)} APM mirrors and both Cline scaffold copies.")


if __name__ == "__main__":
    try:
        with tempfile.TemporaryDirectory(prefix="shelf-check-") as directory:
            check(Path.cwd(), Path(directory).resolve(), sys.argv[1:] or ["apm"])
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        sys.exit(f"Shelf check failed: {error}")
