"""Verify opt-in manual schedule ticks, durable replay and source comparisons."""

import asyncio
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
from pydantic import HttpUrl, ValidationError

from app.contracts.research import ResearchRequest
from app.contracts.runtime import ErrorCode, RunStatus
from app.contracts.schedules import ScheduleResult, ScheduleSpec
from app.runtime.errors import RuntimeFailure
from app.workflows.research import ResearchService, create_research_service
from app.workflows.schedules import tick

NOW = datetime(2026, 11, 29, 12, 1, tzinfo=UTC)


def specification(**updates: object) -> ScheduleSpec:
    """Build an explicitly enabled bounded synthetic research schedule."""
    values: dict[str, object] = {
        "id": "docs.watch",
        "enabled": True,
        "interval_seconds": 3600,
        "request": ResearchRequest(
            seed_urls=[HttpUrl("https://fixture.example/")],
            objective="Find refund period",
            use_sitemap=False,
        ),
    }
    values.update(updates)
    return ScheduleSpec.model_validate(values)


@pytest.fixture
def service(tmp_path: Path) -> ResearchService:
    """Compose real research with local fixtures and external temporary state."""
    return create_research_service(tmp_path / "state", fixture=True)


@pytest.mark.parametrize("interval", [0, 59, 604801])
def test_schedule_interval_and_default_opt_in(interval: int) -> None:
    """Reject unbounded polling and require explicit enablement."""
    with pytest.raises(ValidationError):
        specification(interval_seconds=interval)
    assert not ScheduleSpec(id="docs.watch", request=specification().request).enabled


@pytest.mark.parametrize("identifier", ["../watch", "", "Watch", "x:y"])
def test_schedule_identity_is_not_a_path(identifier: str) -> None:
    """Keep schedule identities stable and independent of arbitrary paths."""
    with pytest.raises(ValidationError):
        specification(id=identifier)


def test_disabled_tick_and_naive_clock_do_not_create_runs(
    service: ResearchService,
) -> None:
    """Invalid execution intent fails before durable state or research effects."""
    for spec, now in [
        (specification(enabled=False), NOW),
        (specification(), NOW.replace(tzinfo=None)),
    ]:
        with pytest.raises(RuntimeFailure) as caught:
            asyncio.run(tick(spec, service, clock=lambda: now))
        assert caught.value.code == ErrorCode.INVALID_CONFIG
    assert service.repository.list() == []


def test_tick_persists_typed_result_and_replays_exact_bucket(
    service: ResearchService,
) -> None:
    """A repeated explicit tick returns the original report without another run."""
    spec = specification()
    first = asyncio.run(tick(spec, service, clock=lambda: NOW))
    repeated = asyncio.run(
        tick(spec, service, clock=lambda: NOW + timedelta(minutes=20))
    )
    assert first == repeated
    assert first.bucket_start == NOW.replace(minute=0)
    assert first.previous_tick_id is None
    assert first.changes.added == sorted(source.id for source in first.report.sources)
    assert first.changes.changed == first.changes.removed == []
    row = service.repository.get(first.tick_run_id)
    assert row.workflow_id == "schedule.tick"
    assert row.status == RunStatus.SUCCEEDED
    assert ScheduleResult.model_validate(row.output) == first
    assert row.artifacts == service.repository.get(first.report.run_id).artifacts
    assert len(service.repository.list()) == 2


def test_next_tick_compares_last_success_not_other_schedule(
    service: ResearchService,
) -> None:
    """Successive buckets compare hashes while a separate schedule stays isolated."""
    first = asyncio.run(tick(specification(), service, clock=lambda: NOW))
    other = asyncio.run(
        tick(specification(id="other.watch"), service, clock=lambda: NOW)
    )
    second = asyncio.run(
        tick(specification(), service, clock=lambda: NOW + timedelta(hours=1))
    )
    assert second.previous_tick_id == first.tick_run_id
    assert second.previous_tick_id != other.tick_run_id
    assert (
        second.changes.added == second.changes.removed == second.changes.changed == []
    )
    assert second.report.run_id != first.report.run_id


def test_changed_same_version_configuration_requires_version_bump(
    service: ResearchService,
) -> None:
    """Do not silently change a saved schedule's interval or research intent."""
    first = asyncio.run(tick(specification(), service, clock=lambda: NOW))
    with pytest.raises(RuntimeFailure) as caught:
        asyncio.run(
            tick(
                specification(interval_seconds=7200),
                service,
                clock=lambda: NOW + timedelta(hours=3),
            )
        )
    assert caught.value.code == ErrorCode.SCHEMA_DRIFT
    newer = asyncio.run(
        tick(
            specification(version="2.0.0", interval_seconds=7200),
            service,
            clock=lambda: NOW + timedelta(hours=3),
        )
    )
    assert newer.previous_tick_id is None
    assert newer.config_digest != first.config_digest


def test_source_hash_changes_are_added_removed_and_changed(tmp_path: Path) -> None:
    """Compare actual website snapshots rather than regenerated report identities."""
    root = tmp_path / "state"
    service = create_research_service(
        root,
        fixture=True,
        fixture_pages={
            "https://fixture.example/": '<p>Refunds within 30 days.</p><a href="/old">Old</a>',
            "https://fixture.example/old": "<p>Refunds require a receipt.</p>",
        },
    )
    first = asyncio.run(tick(specification(), service, clock=lambda: NOW))
    service.repository.close()
    changed = create_research_service(
        root,
        fixture=True,
        fixture_pages={
            "https://fixture.example/": '<p>Refunds within 60 days.</p><a href="/new">New</a>',
            "https://fixture.example/new": "<p>Refunds are processed promptly.</p>",
        },
    )
    second = asyncio.run(
        tick(specification(), changed, clock=lambda: NOW + timedelta(hours=1))
    )
    ids = {
        source.url: source.id for source in first.report.sources + second.report.sources
    }
    assert second.changes.changed == [ids["https://fixture.example/"]]
    assert second.changes.removed == [ids["https://fixture.example/old"]]
    assert second.changes.added == [ids["https://fixture.example/new"]]


@pytest.mark.parametrize("terminal", ["running", "failed", "cancelled"])
def test_duplicate_incomplete_bucket_never_restarts_writes(
    service: ResearchService, terminal: str
) -> None:
    """An interrupted tick requires operator investigation, never automatic recovery."""
    first = asyncio.run(tick(specification(), service, clock=lambda: NOW))
    # Construct another bucket with the exact typed configuration, then interrupt it.
    previous = service.repository.get(first.tick_run_id)
    key = str(int((NOW + timedelta(hours=1)).timestamp()) // 3600)
    row = service.repository.create(
        workflow_id="schedule.tick",
        workflow_version="1.0.0",
        owner=previous.owner,
        request={"bucket": int(key)},
        configuration=previous.configuration,
        idempotency_key="1.0.0:" + key,
    )
    service.repository.start(row.id)
    if terminal == "failed":
        service.repository.fail(row.id, ErrorCode.STEP_FAILED)
    elif terminal == "cancelled":
        service.repository.cancel(row.id)
    with pytest.raises(RuntimeFailure) as caught:
        asyncio.run(
            tick(specification(), service, clock=lambda: NOW + timedelta(hours=1))
        )
    assert caught.value.code == ErrorCode.INVALID_STATE
    assert (
        len(
            [
                run
                for run in service.repository.list()
                if run.workflow_id == "website.research"
            ]
        )
        == 1
    )


def test_backdated_new_bucket_fails_without_research(service: ResearchService) -> None:
    """Never compare an older new snapshot with evidence from its future."""
    asyncio.run(tick(specification(), service, clock=lambda: NOW))
    with pytest.raises(RuntimeFailure) as caught:
        asyncio.run(
            tick(specification(), service, clock=lambda: NOW - timedelta(hours=1))
        )
    assert caught.value.code == ErrorCode.INVALID_STATE


def test_failed_research_has_safe_terminal_tick_and_no_implicit_retry(
    service: ResearchService, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Adapter exception details remain private and repeats cannot reissue effects."""
    calls = 0

    async def fail(*args: object, **kwargs: object) -> None:
        nonlocal calls
        calls += 1
        raise ValueError("private-token-not-for-output")

    monkeypatch.setattr(service, "run", fail)
    for _ in range(2):
        with pytest.raises(RuntimeFailure) as caught:
            asyncio.run(tick(specification(), service, clock=lambda: NOW))
        assert "private-token" not in str(caught.value)
    assert calls == 1
    assert service.repository.list()[0].status == RunStatus.FAILED


def test_cancelled_tick_records_cancel_and_does_not_retry(
    service: ResearchService, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Caller cancellation remains cancellation and records a stopped tick."""

    async def cancel(*args: object, **kwargs: object) -> None:
        raise asyncio.CancelledError

    monkeypatch.setattr(service, "run", cancel)
    with pytest.raises(asyncio.CancelledError):
        asyncio.run(tick(specification(), service, clock=lambda: NOW))
    assert service.repository.list()[0].status == RunStatus.CANCELLED
    with pytest.raises(RuntimeFailure) as caught:
        asyncio.run(tick(specification(), service, clock=lambda: NOW))
    assert caught.value.code == ErrorCode.INVALID_STATE


def test_research_selection_drift_rejects_saved_schedule(
    service: ResearchService,
) -> None:
    """A config file cannot silently select another provider on the same version."""
    asyncio.run(tick(specification(), service, clock=lambda: NOW))
    service.selection["model"] = {"profile": "changed"}
    with pytest.raises(RuntimeFailure) as caught:
        asyncio.run(tick(specification(), service, clock=lambda: NOW))
    assert caught.value.code == ErrorCode.SCHEMA_DRIFT


def test_old_completed_bucket_can_replay_after_new_success(
    service: ResearchService,
) -> None:
    """An old successful result is still immutable after later ticks."""
    first = asyncio.run(tick(specification(), service, clock=lambda: NOW))
    asyncio.run(tick(specification(), service, clock=lambda: NOW + timedelta(hours=1)))
    assert asyncio.run(tick(specification(), service, clock=lambda: NOW)) == first


def test_failed_tick_is_not_a_comparison_baseline(
    service: ResearchService, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Only an earlier successful tick supplies previous source hashes."""
    first = asyncio.run(tick(specification(), service, clock=lambda: NOW))
    original = service.run

    async def fail(*args: object, **kwargs: object) -> None:
        raise RuntimeFailure(ErrorCode.BUDGET_EXCEEDED)

    monkeypatch.setattr(service, "run", fail)
    with pytest.raises(RuntimeFailure) as caught:
        asyncio.run(
            tick(specification(), service, clock=lambda: NOW + timedelta(hours=1))
        )
    assert caught.value.code == ErrorCode.BUDGET_EXCEEDED
    monkeypatch.setattr(service, "run", original)
    third = asyncio.run(
        tick(specification(), service, clock=lambda: NOW + timedelta(hours=2))
    )
    assert third.previous_tick_id == first.tick_run_id


def test_schedule_identity_fits_supported_postgresql_owner_column(
    service: ResearchService,
) -> None:
    """Long valid schedule names cannot overflow PostgreSQL's owner namespace."""
    spec = specification(id="a" * 96, version="1" * 60 + ".0.0")
    result = asyncio.run(tick(spec, service, clock=lambda: NOW))
    assert len(service.repository.get(result.tick_run_id).owner) <= 128
    with pytest.raises(ValidationError):
        specification(version="1" * 61 + ".0.0")
