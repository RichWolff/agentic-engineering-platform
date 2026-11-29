# Typed development tasks

TaskSpec JSON files define bounded assignments; they are not a scheduler or a
permission grant. The assignment registry adds the active owner and baseline SHA.

## Contents and use

- `template.json`: Copy and replace the goal, owner, paths, acceptance criteria, skill, artifacts, and checks before assigning work.
- `add-version.json`: Sanitized example for GET /version. That endpoint is **not implemented**; no work starts just because this file exists.

Use exact checkout-relative paths or directory prefixes, not globs. Tasks use
roles from ../roles and skills from .agents/skills. The four example check names
are labels for a handoff, not shell commands an evaluator runs. Root handoff
checks still apply. Run `uv run python scripts/check_scaffold.py` after edits.

[Parent guide](../README.md) · [Task and skill guide](../../docs/foundations.md)
