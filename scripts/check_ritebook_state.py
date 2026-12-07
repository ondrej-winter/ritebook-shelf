"""Check this publisher checkout and its consumer lock without syncing either."""

import hashlib
import io
import json
import re
import shutil
import subprocess
import sys
import sysconfig
import tarfile
import tempfile
from pathlib import Path

from ritebook.features.skill_installation.adapters.outbound.json_installation_state.adapter import (
    JsonInstallationStateAdapter,
)
from ritebook.features.skill_installation.adapters.outbound.toml_requirements.reader import (
    TomlRequirementsReader,
)
from ritebook.features.skill_installation.adapters.outbound.tree_digest import (
    canonical_tree_digest,
)
from ritebook.features.skill_installation.application.errors import (
    SkillInstallationError,
)
from ritebook.shared_kernel.schema_v1_catalog import parse_schema_v1_catalog_bytes

INDEX = "ritebook-index.json"
INDEX_NAME = "ondrej-winter-ritebook-shelf"
CHECKOUT_COPIES = (
    "apple-development/ios-app-development",
    "apple-development/macos-app-development",
)
PUBLISHER_URL = re.compile(
    r"(?:git@github\.com:|(?:https://|ssh://)github\.com/)ondrej-winter/ritebook-shelf(?:\.git)?/?",
    re.IGNORECASE,
)


def report(label, differences):
    print(f"{label}: {'FAIL' if differences else 'OK'}")
    for difference in differences:
        print(f"  {difference}")
    return not differences


def check_index(root, scratch):
    """Run the same publisher as the release workflow, entirely in scratch space."""
    shutil.copytree(root / "skills", scratch / "skills", symlinks=True)
    ritebook = Path(sysconfig.get_path("scripts")) / "ritebook"
    subprocess.run(
        [
            ritebook,
            "indexes",
            "publish",
            "--skills-root",
            "skills",
            "--name",
            INDEX_NAME,
        ],
        cwd=scratch,
        check=True,
        stdout=subprocess.DEVNULL,
    )
    expected = json.loads((scratch / INDEX).read_bytes())
    current = json.loads((root / INDEX).read_bytes())
    for index in (expected, current):
        index.pop("generated_at")
    return report(
        "Publisher index",
        [] if current == expected else ["index differs from canonical skills"],
    )


def selected_targets(root, catalog):
    """Expand this index's exact-skill and immediate collection requirements."""
    requirements = TomlRequirementsReader().read_requirements(
        str(root / "ritebook.toml")
    )
    selected = {}
    seen = set()
    for requirement in requirements.skills:
        if requirement.name in seen:
            raise ValueError(f"duplicate requirement: {requirement.name}")
        seen.add(requirement.name)
        alias, selector = requirement.name.split("/", 1)
        if alias != catalog.published_name:
            raise ValueError(f"unknown shelf index: {alias}")
        exact = [skill for skill in catalog.skills if skill.path == selector]
        skills = exact or [
            skill
            for skill in catalog.skills
            if Path(skill.path).parent.as_posix() == selector
        ]
        if not skills or (not exact and requirement.target_path is not None):
            raise ValueError(f"unresolvable requirement: {requirement.name}")
        for skill in skills:
            target = (
                Path(requirements.targets[requirement.target]) / skill.name
                if requirement.target is not None
                else Path(requirement.target_path)
            )
            if target.is_absolute() or ".." in target.parts or target == Path("."):
                raise ValueError(f"target must be inside the checkout: {target}")
            if any(
                target.is_relative_to(p) or p.is_relative_to(target) for p in selected
            ):
                raise ValueError(f"overlapping installation destination: {target}")
            selected[target] = (skill.path, requirement.target)
    return selected


def check_mirrors(root, selected):
    sources = {target: root / "skills" / path for target, (path, _) in selected.items()}
    for path in CHECKOUT_COPIES:
        sources[Path(".agents/skills") / Path(path).name] = root / "skills" / path
    mirror_dir = root / ".agents/skills"
    extra = {
        p.relative_to(root) for p in mirror_dir.iterdir() if p.is_dir()
    } - sources.keys()
    differences = [f"undeclared checkout copy: {p}" for p in sorted(extra)]
    for target, source in sources.items():
        if not (root / target).is_dir() or not source.is_dir():
            differences.append(f"missing source or mirror: {target}")
        elif canonical_tree_digest(source) != canonical_tree_digest(root / target):
            differences.append(f"mirror differs from canonical source: {target}")
    scaffold = (
        root
        / "skills/agnostic-software-development/author-agents-config/assets/clinerules"
    )
    if canonical_tree_digest(root / ".clinerules") != canonical_tree_digest(scaffold):
        differences.append("root .clinerules differs from packaged scaffold")
    return report(
        f"Canonical and installed copies ({len(sources)}) and Cline scaffold",
        differences,
    )


def check_lock(root, scratch, selected):
    lock = root / "ritebook.lock"
    raw = json.loads(lock.read_bytes())
    entries = (
        JsonInstallationStateAdapter()
        .read_lockfile_ownership(
            str(lock),
            requirements_file=str(root / "ritebook.toml"),
        )
        .entries
    )
    if (
        raw["state"] != "complete"
        or raw["issues"]
        or raw["requirements_file"] != "ritebook.toml"
        or len(entries) != len(raw["skills"])
        or any(e.status != "materialized" for e in entries)
    ):
        raise ValueError(
            "lock must record complete materialization of the declared requirements"
        )

    expected = {
        (str(target), f"{INDEX_NAME}/{path}", ref)
        for target, (path, ref) in selected.items()
    }
    recorded = {(e.target, e.requirement, e.target_ref) for e in entries}
    coverage = report(
        "Lock requirement coverage",
        [f"missing {t[0]}" for t in sorted(expected - recorded)]
        + [f"unexpected {t[0]}" for t in sorted(recorded - expected)],
    )
    revisions = {e.source_revision for e in entries}
    if len(revisions) != 1 or len({e.source for e in entries}) != 1:
        raise ValueError("expected one locked shelf source and revision")
    if not PUBLISHER_URL.fullmatch(entries[0].source) or any(
        e.source_type != "git_url" for e in entries
    ):
        raise ValueError(
            "lock source must identify the ondrej-winter/ritebook-shelf Git publisher"
        )
    revision = revisions.pop()
    if not re.fullmatch(r"[a-f0-9]{40}|[a-f0-9]{64}", revision):
        raise ValueError("lock requires a full Git object ID")
    index_bytes = subprocess.check_output(
        ["git", "show", f"{revision}:{INDEX}"], cwd=root
    )
    catalog = parse_schema_v1_catalog_bytes(index_bytes)
    digest = "sha256:" + hashlib.sha256(index_bytes).hexdigest()
    historical_skills = {
        f"{catalog.published_name}/{s.path}": s for s in catalog.skills
    }
    archive = subprocess.check_output(["git", "archive", revision, "skills"], cwd=root)
    history = scratch / "history"
    with tarfile.open(fileobj=io.BytesIO(archive)) as tree:
        tree.extractall(history, filter="data")
    historical = []
    current = []
    for entry in entries:
        skill = historical_skills.get(entry.requirement)
        if (
            skill is None
            or entry.index_name != catalog.published_name
            or entry.skill_name != skill.name
            or entry.skill_path != f"{catalog.skills_root}/{skill.path}"
            or entry.skill_file != f"{catalog.skills_root}/{skill.skill_file}"
            or entry.index_digest != digest
            or canonical_tree_digest(history / entry.skill_path)
            != entry.installed_tree_digest
        ):
            historical.append(f"locked catalog or tree mismatch: {entry.requirement}")
        target = root / entry.target
        if (
            not target.is_dir()
            or canonical_tree_digest(target) != entry.installed_tree_digest
        ):
            current.append(entry.target)
    valid_history = report(
        f"Historical lock at {revision[:12]} ({len(entries)} entries)", historical
    )
    matches_checkout = report(
        f"Installed bytes vs lock ({len(current)} differing)", current
    )
    return coverage and valid_history and matches_checkout


def main():
    root = Path.cwd()
    with tempfile.TemporaryDirectory(prefix="ritebook-check-") as directory:
        scratch = Path(directory).resolve()
        catalog = parse_schema_v1_catalog_bytes((root / INDEX).read_bytes())
        index_ok = check_index(root, scratch)
        selected = selected_targets(root, catalog)
        mirrors_ok = check_mirrors(root, selected)
        lock_ok = check_lock(root, scratch, selected)
        return 0 if index_ok and mirrors_ok and lock_ok else 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (
        OSError,
        ValueError,
        KeyError,
        tarfile.TarError,
        SkillInstallationError,
        subprocess.CalledProcessError,
    ) as error:
        sys.exit(f"Ritebook consistency check failed: {error}")
