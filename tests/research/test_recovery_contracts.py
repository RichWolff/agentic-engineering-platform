"""Characterize reviewed cancellation and artifact-finalization recovery behavior."""

import asyncio
from pathlib import Path

import pytest
from pydantic import HttpUrl

from app.contracts.research import ResearchRequest
from app.contracts.runtime import ErrorCode, RunStatus
from app.runtime.errors import RuntimeFailure
from app.tools.web import FetchedPage
from app.workflows.research import create_research_service


def request() -> ResearchRequest:
    """Use one source so tests exercise lifecycle rather than crawl discovery."""
    return ResearchRequest(
        seed_urls=[HttpUrl("https://fixture.example/")],
        objective="Find refund period",
        use_sitemap=False,
    )


def test_finalization_recovery_reuses_completed_artifact_checkpoint(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Crash after checkpointing output, then finalize without repeating writes."""
    service = create_research_service(tmp_path / "state", fixture=True)
    original = service.repository.finish

    def unavailable(*args: object, **kwargs: object) -> None:
        raise RuntimeFailure(ErrorCode.STORAGE_UNAVAILABLE)

    monkeypatch.setattr(service.repository, "finish", unavailable)
    with pytest.raises(RuntimeFailure):
        asyncio.run(service.run(request(), idempotency_key="finalize-window"))
    state = service.repository.list()[0]
    assert state.status == RunStatus.RUNNING
    assert all(step.status == "succeeded" for step in state.steps)
    saved = sorted((tmp_path / "state/research/artifacts").iterdir())
    monkeypatch.setattr(service.repository, "finish", original)
    report = asyncio.run(service.resume(state.id))
    assert saved == sorted((tmp_path / "state/research/artifacts").iterdir())
    assert report.run_id == state.id
    assert service.repository.get(state.id).artifacts


def test_owned_cancellation_closes_fetcher_and_explicit_resume_completes(
    tmp_path: Path,
) -> None:
    """Cancelling local work persists its state and releases owned resources."""
    service = create_research_service(tmp_path / "state", fixture=True)
    original = service.fetcher_factory

    class BlockingFetcher:
        """Wait for cancellation while exposing resource teardown."""

        def __init__(self, entered: asyncio.Event) -> None:
            self.entered = entered
            self.closed = False

        async def fetch(self, url: str) -> FetchedPage:
            """Block until cancelled by the service's active-task owner."""
            self.entered.set()
            await asyncio.Event().wait()
            raise AssertionError("unreachable")

        async def aclose(self) -> None:
            """Release this test's fake network client."""
            self.closed = True

    async def scenario() -> None:
        entered = asyncio.Event()
        blocking = BlockingFetcher(entered)
        service.fetcher_factory = lambda _: blocking
        active = asyncio.create_task(service.run(request()))
        await asyncio.wait_for(entered.wait(), 3)
        run_id = service.repository.list()[0].id
        with pytest.raises(RuntimeFailure, match="invalid_state"):
            await service.resume(run_id)
        await service.cancel(run_id)
        assert active.cancelled() and blocking.closed
        assert service.repository.get(run_id).status == RunStatus.CANCELLED
        service.fetcher_factory = original
        completed = await service.resume(run_id)
        assert completed.run_id == run_id
        assert (await service.resume(run_id)).artifact == completed.artifact

    asyncio.run(scenario())
