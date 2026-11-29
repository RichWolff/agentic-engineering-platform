# Research behavior and adversarial verification

Controlled websites/documents, deterministic SDK model doubles, exact citations,
recovery and API/CLI-to-artifact behavior. Default checks need no credentials,
public website access or paid requests. Inject trusted fixture transports rather
than adding a public private-network bypass.

- `test_agent.py`, `test_skills.py`: actual Pydantic AI tool execution, native
  extraction, exact quote validation and snapshot comparison.
- `test_workflow.py`: checkpointed research, external artifacts and replay.
- `test_security_adversarial.py`: hostile optional search results, sanitized
  provider failure, scoped sitemap discovery and visible page budgets.
- `test_runtime_evaluation.py`: measured positive/negative fixture suite and
  evaluator failures for corrupted source IDs, hashes, URLs, quotes and artifacts.

Run `uv run pytest tests/research --no-cov`. The
[runtime evaluation guide](../../evals/README.md) explains what each control
measures and why a deterministic pass does not prove live-model quality.

[Parent guide](../README.md) · [Research security](../../docs/application/security.md)
