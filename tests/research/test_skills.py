"""Verify reusable evidence skills with controlled public-document fixtures."""

from datetime import UTC, datetime

import pytest
from pydantic import JsonValue, ValidationError

from app.contracts.research import ResearchRequest, SourceDocument, ExtractedClaim
from app.skills.research import analyze_documents, compare_snapshots, verify_claims


def source(text: str, identifier: str = "policy") -> SourceDocument:
    """Create a synthetic, explicitly cited input independent of retrieval."""
    return SourceDocument(
        id=identifier,
        url="https://fixture.example/policy",
        title="Policy",
        text=text,
        content_hash="a" * 64,
        retrieved_at=datetime(2026, 11, 29, tzinfo=UTC),
    )


def test_objective_drives_exact_source_supported_claims() -> None:
    """The common extraction skill selects relevant statements and exact evidence."""
    documents = [
        source(
            "Welcome to our site. Refunds are available within 30 days. Contact support for help."
        )
    ]
    claims = analyze_documents("Find the refund period", documents)
    assert claims
    assert any("30 days" in claim.text for claim in claims)
    assert verify_claims(claims, documents) == claims


def test_unsupported_claims_and_forged_sources_fail() -> None:
    """A model output cannot invent evidence or cite a source outside the input."""
    documents = [source("Refunds are available within 30 days.")]
    for candidate in [
        ExtractedClaim(
            text="Refunds are unlimited.",
            source_id="policy",
            quote="Refunds are unlimited.",
        ),
        ExtractedClaim(
            text="Refunds are available within 30 days.",
            source_id="forged",
            quote="Refunds are available within 30 days.",
        ),
    ]:
        with pytest.raises(ValueError):
            verify_claims([candidate], documents)


def test_paraphrase_is_not_automatically_claimed_as_verified() -> None:
    """Substring evidence alone cannot prove an arbitrary model-authored claim."""
    document = source("Refunds are available within 30 days.")
    candidate = ExtractedClaim(
        text="Everyone always qualifies.",
        source_id="policy",
        quote="Refunds are available within 30 days.",
    )
    with pytest.raises(ValueError):
        verify_claims([candidate], [document])


def test_snapshot_comparison_reuses_source_hashes() -> None:
    """Comparison identifies changed/added/removed documents without live adapters."""
    old = [source("Old policy")]
    new = [
        source("New policy").model_copy(update={"content_hash": "b" * 64}),
        source("Products", "product"),
    ]
    comparison = compare_snapshots(old, new)
    assert comparison.changed == ["policy"]
    assert comparison.added == ["product"]
    assert comparison.removed == []


def test_request_derives_scope_but_rejects_unknown_or_excessive_limits() -> None:
    """The minimal URL/objective input has bounded defaults and explicit scope."""
    request = ResearchRequest.model_validate(
        {"seed_urls": ["https://fixture.example/"], "objective": "Find refund policy"}
    )
    assert request.allowed_domains == ("fixture.example",)
    invalid: list[dict[str, JsonValue]] = [
        {"max_pages": 10000},
        {"max_depth": -1},
        {"unknown": True},
    ]
    for extra in invalid:
        with pytest.raises(ValidationError):
            ResearchRequest.model_validate(
                {
                    "seed_urls": ["https://fixture.example/"],
                    "objective": "policy",
                    **extra,
                }
            )


def test_irrelevant_documents_do_not_fill_a_research_report() -> None:
    """Source support alone does not make an unrelated statement relevant."""
    documents = [
        source("Refunds are available within 30 days."),
        source("Our office is painted blue.", "irrelevant"),
    ]
    claims = analyze_documents("Find refund period", documents)
    assert claims
    assert all(claim.source_id != "irrelevant" for claim in claims)
