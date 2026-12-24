# Repository instructions

## Repository orientation

This repository distributes reusable Agent Skills through Microsoft APM.

- `skills/` is the canonical authored skill source.
- `apm.yml` selects local collections and individual skills for the checked-in
  `.agents/skills/` mirrors. Edit canonical sources first, then run
  `make sync-skills`. Review the mirrors, generated `apm.lock.yaml` and
  APM's block in `.gitattributes` together. Preserve local edits and avoid force.
- Leave the legacy Ritebook manifest, index and lock untouched. Never run
  Ritebook sync against APM-managed paths. See `README.md` for the transition.
- The root `.clinerules/` directory is the canonical reusable Cline bootstrap.
  Its packaged copies under `author-agents-config/assets/clinerules/` must remain
  byte-identical.

## Working rules

- Inspect the working tree and relevant source files before editing. Preserve
  unrelated user changes and existing project ownership decisions.
- Follow the relevant task procedure under `.agents/skills/` when its trigger
  matches. Keep durable repository policy here and Cline-only mechanics in
  `.clinerules/`.
- When a canonical skill changes, update its version as required by
  `author-agent-skill` and synchronize any installed copy.
- Do not address unrelated audit findings or perform opportunistic migrations.

## Validation and completion

- Run focused checks for the affected skill or documentation before broader
  repository validation.
- For skill changes, run the open Agent Skills reference validator when available.
- Run `make check-apm-state` for local lock and mirror checks and `make test`
  for the collection and migration regression tests.
- Verify canonical-to-installed parity and any declared template parity before
  handoff.
- Report checks actually run, distinguish documented compatibility from observed
  runtime behavior, and identify any unverified or deferred work.

## Git and external actions

Local inspection, editing, and validation are allowed in Act mode. Creating a
commit, pushing, publishing or refreshing Ritebook indexes, mutating another
local repository or any remote system, and running destructive commands require
an explicit user request. Approval for one named operation does not authorize
other Git, publication, remote, or destructive actions.
