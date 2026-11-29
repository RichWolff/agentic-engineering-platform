# Explicit runtime helpers

Versioned capability metadata, selected SDK tools, safe failure categories, and
a small bounded step helper for application-owned workflows. This is not a
configuration language or an arbitrary plugin loader.

`registry.py` separates discovery from tool permission checks. IDs/versions are
explicit; duplicate or ambiguous versions and SDK schema drift are rejected.
Qualified IDs use dots, while SDK tool names replace dots with double underscores.
`errors.py` exposes stable categories without adapter exception messages.

The Pydantic AI factory lives in app/agents/factory.py. It uses these explicit
tools and the existing provider factory; no hosted model or tool is selected
implicitly. Code tests use TestModel and require no credentials or paid calls.

Run `uv run pytest tests/runtime tests/agents/test_factory.py` and strict mypy.
State/checkpoint persistence is separate from legacy completed-run history.

[Parent guide](../README.md) · [Contracts](../contracts/README.md)

## Execute an application-owned fixed workflow

steps.py accepts StepTask(spec, async_callable, when=optional_python_predicate).
StepSpec identifies the capability/version, prerequisites and explicit
DependencyBinding(step_id, output_path) inputs. The helper validates dependency
references/cycles and budgets before calling anything. It never evaluates code
expressions or imports user-provided callable paths.

execute_steps(tasks, run_id=..., repository=..., limits=...) binds the immutable
step definitions, claims a queued run, bounds concurrency and deadlines, and
checkpoints attempts through RunRepository. It stores/returns a mapping keyed
by step ID; make the report a final named step such as report. A successful
replay returns checkpoints. After interruption, call repository.recover explicitly
before rerunning; succeeded/skipped steps are reused, incomplete work is retried.
Automatic retries require an explicitly eligible non-write step and at most three
attempts. Python predicates can skip steps; dependent bindings receive None for
that skipped output. Bounds and path failures expose safe categories only.

run_agent in app/agents/factory.py supplies native SDK request/tool/token budgets
and a deadline; workflow execution categorizes SDK usage limits as budget failures.
Callables must use cooperative asynchronous IO. Sync database operations are
short transactions; this helper cannot preempt arbitrary blocking Python code.

Checkpoint reuse is not distributed exactly-once execution. A crash after an
external effect but before its checkpoint may require domain recovery. The
website reference workflow performs read-only external work.

A domain that owns artifact references can pass finalize_run=False. Successful
steps then leave the run running, and the application calls repository.finish
with its explicitly typed artifact list. The helper never scans arbitrary JSON
for URIs. Failure/cancellation handling stays active. If final persistence fails,
explicit recovery can reuse all completed checkpoints before retrying the domain
commit. Confirm the previous executor has stopped before manual recovery.
