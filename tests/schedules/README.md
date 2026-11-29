# Manual research tick behavior

`test_schedule_ticks.py` runs real fixture research and SQLite persistence to
verify opt-in configuration, bounded intervals, immutable bucket replay,
source additions/removals/hash changes, version drift, schedule isolation,
failed/cancelled state and safe errors. No public website or paid model call is
made. Temp state/artifacts live outside the checkout.

Run `uv run pytest tests/schedules -q`. Inject aware clocks instead of sleeping;
use actual research for behavior assertions and injected failures only for
explicit adapter/cancellation boundaries. There is no timer to supervise.

[Parent guide](../README.md) · [Workflow usage](../../app/workflows/README.md)
