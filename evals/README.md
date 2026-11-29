# Evaluate runtime behavior and declared handoffs

Use the deterministic runtime controls to verify actual cited research behavior.
Keep the declaration-based handoff rubric for a separate development-agent review.
Neither result is independent approval or a benchmark of live-model accuracy.

## Measured offline runtime controls

`runtime.py` exposes `async run_suite(state_root: Path) -> EvalSummary`. Choose
an absolute external storage root; every run creates a new UUID namespace there.
The bundled `runtime_cases.json` contains reviewed synthetic website data, never
runtime memory or private source material.

```python
import asyncio
from pathlib import Path
from evals.runtime import run_suite

summary = asyncio.run(run_suite(Path.home() / ".local/state/agent-evaluations"))
print(summary.model_dump_json(indent=2))
raise SystemExit(0 if summary.passed else 1)
```

Eleven controls execute actual workflow/SDK/policy behavior: supported evidence,
missing evidence, conflicting sources, instructions inside source content,
deduplication, byte caps, private-address SSRF, denied tool permission, invented
citations, invalid structured output, and model request caps. TestModel executes
the real Pydantic AI tool flow without provider credentials or paid requests.

The result records each criterion, observed error category, duration, actual
model/tool calls, checked/supported quote counts, citation precision and source/
report artifact references. The evaluator reads stored source/report bytes and
checks citation IDs, URLs, hashes and exact excerpts against actual checkpoints.
It persists a summary artifact externally and returns its reference. Expected
negative cases pass only when their specific controlled rejection matches;
unexpected harness failures propagate instead of being counted as success.

Conflict controls preserve both cited statements. Injection controls test the
fixed capability boundary; source instructions may still be quoted as data.
Exact provenance does not prove truth, entailment, completeness or resistance of
a live model to every attack. Timings are diagnostic, not production SLAs.

Run `uv run pytest tests/research/test_runtime_evaluation.py --no-cov` to check the
evaluator itself, including corrupted-provenance negative controls. The root
`python -m evals` entry point composes runtime/handoff execution separately;
consult `uv run python -m evals --help` for its current CLI options.

## Declared development-agent handoffs

`evaluate.py` assesses a **declared** submission against TaskSpec: task identity,
allowed paths, acceptance coverage, artifacts and check reports. It does not
execute commands, inspect a diff, fetch evidence or invoke an agent/model. A
passing declaration can be false; humans must inspect actual evidence.

```bash
uv run python -m evals --task .engineering/tasks/add-version.json \
  --submission evals/cases/complete.json
```

`models.py` supplies handoff contracts; [cases/](cases/README.md) contains labeled
passing/incomplete declaration fixtures; `rubric.md` guides human review. The
handoff CLI uses 0 for pass, 1 for unmet criteria and 2 for invalid input. Synthetic
suite success means expected outcomes matched, not that `/version` was built.

Keep real evaluation outputs outside the checkout. Users own access control,
backup, export and deletion for reports and artifacts; no automatic memory recall
or permission grant is attached to an evaluation result.

[Parent guide](../README.md) · [Research security](../docs/application/security.md)

The default `uv run python -m evals` runs both suites and deletes its temporary
runtime evidence afterward. To retain actual measured results outside Git:

```sh
uv run python -m evals --runtime --state-root /absolute/user-owned/eval-evidence
```

No live inference benchmark is included in this deterministic score. Establish
separate quality thresholds against your chosen provider/model before using
model results for business decisions.
