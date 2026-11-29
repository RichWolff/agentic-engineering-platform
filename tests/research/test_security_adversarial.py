"""Independently exercise research security boundaries with hostile source/search data."""

import asyncio
from pathlib import Path

import pytest
from pydantic import HttpUrl

from app.contracts.research import ResearchRequest
from app.integrations.errors import IntegrationError
from app.runtime.errors import RuntimeFailure
from app.workflows.research import create_research_service


class SearchCandidates:
    """Return explicitly injected candidates without trusting them as fetch authority."""

    def __init__(self, urls: list[str]) -> None:
        self.urls = urls
        self.calls = 0

    async def search(self, objective: str) -> list[str]:
        """Supply hostile and duplicate URL values as untrusted provider output."""
        self.calls += 1
        return self.urls


def test_search_cannot_expand_scope_or_retrieve_metadata(tmp_path: Path) -> None:
    """Optional provider output still passes native URL/domain checks before fetch."""
    search = SearchCandidates(
        [
            "http://169.254.169.254/",
            "https://outside.example/private",
            "https://fixture.example/",
            "https://fixture.example/policy",
        ]
    )
    service = create_research_service(
        tmp_path / "state",
        fixture=True,
        search=search,
        fixture_pages={
            "https://fixture.example/": "<p>Refund information is available.</p>",
            "https://fixture.example/policy": "<p>Refunds are available within 30 days.</p>",
        },
    )
    try:
        report = asyncio.run(
            service.run(
                ResearchRequest(
                    seed_urls=[HttpUrl("https://fixture.example/")],
                    objective="Find refund period",
                    use_sitemap=False,
                )
            )
        )
        assert search.calls == 1
        assert all(
            source.url.startswith("https://fixture.example/")
            for source in report.sources
        )
        assert any("out-of-scope search result" in item for item in report.omissions)
        assert any("30 days" in claim.quote for claim in report.claims)
    finally:
        asyncio.run(service.aclose())


def test_search_errors_cannot_become_successful_or_leak_private_details(
    tmp_path: Path,
) -> None:
    """Provider failures persist a fixed run category and no successful report."""

    class FailedSearch:
        async def search(self, objective: str) -> list[str]:
            """Raise a synthetic internal failure without performing any I/O."""
            raise IntegrationError("synthetic-private-provider-error")

    service = create_research_service(
        tmp_path / "state", fixture=True, search=FailedSearch()
    )
    try:
        with pytest.raises(RuntimeFailure, match="step_failed") as failure:
            asyncio.run(
                service.run(
                    ResearchRequest(
                        seed_urls=[HttpUrl("https://fixture.example/")],
                        objective="Find refund period",
                    )
                )
            )
        assert "synthetic-private" not in str(failure.value)
        run = service.repository.list(limit=1)[0]
        assert run.status == "failed" and run.output is None
        assert "synthetic-private" not in run.model_dump_json()
    finally:
        asyncio.run(service.aclose())


def test_scoped_sitemap_discovery_uses_the_same_fixture_fetch_policy(
    tmp_path: Path,
) -> None:
    """A sitemap adds scoped sources without a hidden external connector."""
    service = create_research_service(
        tmp_path / "state",
        fixture=True,
        fixture_pages={
            "https://fixture.example/": "<p>Refund information is available.</p>",
            "https://fixture.example/policy": "<p>Refunds are available within 30 days.</p>",
            "https://fixture.example/sitemap.xml": "<urlset><url><loc>https://fixture.example/policy</loc></url><url><loc>http://169.254.169.254/</loc></url></urlset>",
        },
    )
    try:
        report = asyncio.run(
            service.run(
                ResearchRequest(
                    seed_urls=[HttpUrl("https://fixture.example/")],
                    objective="Find refund period",
                )
            )
        )
        assert any(source.url.endswith("/policy") for source in report.sources)
        assert all("169.254" not in source.url for source in report.sources)
    finally:
        asyncio.run(service.aclose())


def test_page_and_depth_limits_are_visible_in_the_report(tmp_path: Path) -> None:
    """Exhausted discovery capacity yields cited bounded output and an omission."""
    service = create_research_service(
        tmp_path / "state",
        fixture=True,
        fixture_pages={
            "https://fixture.example/": "<p>Refunds are available within 30 days.</p><a href='/more'>More</a>",
            "https://fixture.example/more": "<p>Refunds are available within 14 days.</p>",
        },
    )
    try:
        report = asyncio.run(
            service.run(
                ResearchRequest(
                    seed_urls=[HttpUrl("https://fixture.example/")],
                    objective="Find refund period",
                    max_pages=1,
                    use_sitemap=False,
                )
            )
        )
        assert report.metrics.pages == 1
        assert all("14 days" not in claim.quote for claim in report.claims)
        assert any("budgets limited discovery" in item for item in report.omissions)
    finally:
        asyncio.run(service.aclose())
