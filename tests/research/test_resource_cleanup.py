"""Close owned retrieval resources when optional discovery fails or cancels."""

import asyncio
from pathlib import Path

import pytest
from pydantic import HttpUrl

from app.contracts.research import ResearchRequest
from app.runtime.errors import RuntimeFailure
from app.tools.web import FetchedPage
from app.workflows.research import create_research_service


@pytest.mark.parametrize("cancelled", [False, True])
def test_discovery_failure_always_closes_fetcher(
    tmp_path: Path, cancelled: bool
) -> None:
    """Search failure cannot bypass the crawler's resource ownership boundary."""

    class OwnedFetcher:
        """Track teardown of the adapter created for this failed crawl."""

        closed = False

        async def fetch(self, url: str) -> FetchedPage:
            """Never retrieve after discovery failed."""
            raise AssertionError("unexpected fetch")

        async def aclose(self) -> None:
            """Release the owned fake client."""
            self.closed = True

    class FailedSearch:
        """Simulate provider failure or task cancellation without any network."""

        async def search(self, objective: str) -> list[str]:
            """Raise the selected deterministic failure."""
            if cancelled:
                raise asyncio.CancelledError
            raise ValueError("synthetic failure")

    service = create_research_service(tmp_path / "state", fixture=True)
    fetcher = OwnedFetcher()
    service.fetcher_factory = lambda _: fetcher
    service.search = FailedSearch()
    with pytest.raises(asyncio.CancelledError if cancelled else RuntimeFailure):
        asyncio.run(
            service.run(
                ResearchRequest(
                    seed_urls=[HttpUrl("https://fixture.example/")],
                    objective="Find refund period",
                )
            )
        )
    assert fetcher.closed
