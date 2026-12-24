# ritebook-shelf

Reusable [Agent Skills](https://agentskills.io/) distributed directly from Git
with [Microsoft Agent Package Manager](https://microsoft.github.io/apm/).
Each folder under [skills/](skills/) is an independently installable collection.

## Install in another project

Use APM 1.0.1. From the consuming project's root, add the collections you want
to `apm.yml`. Merge with existing dependencies and targets if present.

```yaml
name: example-consumer
version: 1.0.0
targets: [agent-skills]
dependencies:
  apm:
    - ondrej-winter/ritebook-shelf/skills/agnostic-software-development
    - ondrej-winter/ritebook-shelf/skills/writing-and-editing
    # Optional collections
    # - ondrej-winter/ritebook-shelf/skills/python-software-development
    # - ondrej-winter/ritebook-shelf/skills/apple-development
```

```sh
uvx --from apm-cli==1.0.1 apm install
uvx --from apm-cli==1.0.1 apm audit --ci
```

The `agent-skills` target installs into `.agents/skills/`. Use the collection
paths above to avoid importing this checkout's own dependencies. For one skill,
append its directory name to the collection path, for example
`ondrej-winter/ritebook-shelf/skills/apple-development/ios-app-development`.

Review the installed files, including the MIT license APM copies into each
Git-installed skill. Track `apm.yml`, `apm.lock.yaml` and the generated
`.gitattributes` block. Ignore `apm_modules/`. Keep installed skills in Git if
agents should discover them immediately after cloning.

The lock pins the resolved Git revisions. Use `apm install --frozen` to
reproduce them and `apm update` to review newer revisions and newly added
collection members. Append `#<full-commit-id>` to a dependency to hold it at
one revision even during updates. These commands assume the same APM version
as above, either [installed](https://microsoft.github.io/apm/getting-started/installation/)
or invoked through `uvx`.

## Maintain this shelf

Use Make, Python 3.11+ and uv. Make runs the pinned APM CLI through `uvx`.
With APM 1.0.1 already installed, pass `APM=apm` to Make.

1. Edit the canonical `skills/<collection>/<name>/` package first. Follow
   [author-agent-skill](skills/agnostic-software-development/author-agent-skill/SKILL.md)
   for metadata, resources and validation. Run `skills-ref validate` on each
   changed directory when available.
2. Run `make sync-skills`. The [local manifest](apm.yml) selects the agnostic
   and writing collections plus the iOS and macOS skills. APM reads local
   source directories directly, so uncommitted changes can be tested here.
   Review `.agents/skills/`, `apm.lock.yaml` and `.gitattributes` together.
3. Run `make check-apm-state` and `make test` before handoff. No index
   publication or separate lock refresh is needed. Git consumers can update
   once the new source revision is available on their chosen ref.

The check rebuilds the locked selection in a temporary directory, runs
`apm audit --ci` there and compares every installed file and executable bit
with the checkout and canonical sources. It also checks both packaged copies
of the root `.clinerules/` scaffold. This local check does not evaluate remote
organization policy. The tests exercise all four collections, changes in
membership, stale locks, local edits, unexpected copies and scaffold drift.

If APM reports a conflict or keeps an edited mirror, inspect the diff and
preserve the edit outside the installation. Apply intended changes to the
canonical source, move the conflicting copy aside and rerun the sync and
checks. Avoid `--force`. A successful install can leave an edited copy in place.

## Moving a consumer from Ritebook

Existing projects can migrate independently. Some projects still consume
the Ritebook catalog. There is no cutoff date.

1. Start from a clean branch. Record the current revision, save local skill
   edits and inventory the directories owned by `ritebook.lock`. Keep unrelated
   skills in place. Stop running Ritebook sync on the selected targets.
2. Translate each collection to the Git path above. For example,
   `ondrej-winter-ritebook-shelf/writing-and-editing` becomes
   `ondrej-winter/ritebook-shelf/skills/writing-and-editing`. Use a clean
   checkout or move the old managed copies aside after reviewing them.
3. Install and audit. Compare membership, scripts, references, assets and local
   changes. Verify a frozen install in a fresh checkout and check discovery in
   your client before retiring the old automation.
4. To roll back, use the saved pre-migration checkout and its original files.
   Preserve any later edits separately. Never let both managers write the
   same directories.

This shelf retains `ritebook-index.json`, `ritebook.toml` and `ritebook.lock`
as legacy records. They do not describe the active APM installation. The
[pre-migration revision](https://github.com/ondrej-winter/ritebook-shelf/tree/81e7acee75f35cf094fc782b68be72d871a27d3f)
contains the former Make targets and instructions. Consumers that need the old
catalog should retain their known-good Git revision. Report migration problems
to the shelf maintainer, who can decide when to remove legacy files after
checking remaining consumers.
