"""Plan, extract, verify and compare controlled evidence without hidden effects."""

import re

from pydantic import JsonValue
from collections.abc import Sequence

from app.contracts.research import (
    ExtractedClaim,
    ResearchRequest,
    SnapshotComparison,
    SourceDocument,
)

STOP_WORDS = frozenset(
    {
        "a",
        "an",
        "and",
        "are",
        "as",
        "at",
        "be",
        "by",
        "find",
        "for",
        "from",
        "in",
        "is",
        "it",
        "of",
        "on",
        "or",
        "the",
        "this",
        "to",
        "what",
        "with",
    }
)


def keywords(text: str) -> set[str]:
    """Return simple reproducible relevance terms, without claiming semantic search."""
    return {
        word.rstrip("s") if len(word) > 3 else word
        for word in re.findall(r"[a-z0-9]+", text.lower())
        if word not in STOP_WORDS
    }


def rank_text(objective: str, text: str) -> int:
    """Count shared lexical terms for deterministic discovery/extraction ordering."""
    return len(keywords(objective) & keywords(text))


def plan_research(request: ResearchRequest) -> dict[str, JsonValue]:
    """Describe the fixed bounded traversal; never evaluate expressions or code."""
    return {
        "strategy": "bounded_breadth_first",
        "objective": request.objective,
        "seeds": [str(url) for url in request.seed_urls],
        "allowed_domains": list(request.allowed_domains),
        "max_pages": request.max_pages,
        "max_depth": request.max_depth,
    }


def analyze_documents(
    objective: str, documents: Sequence[SourceDocument]
) -> list[ExtractedClaim]:
    """Select up to two relevant verbatim statements from each supplied snapshot."""
    claims: list[ExtractedClaim] = []
    for document in documents:
        sentences = [
            part.strip()
            for part in re.split(r"(?<=[.!?])\s+|\n+", document.text)
            if part.strip()
        ]
        ranked = sorted(
            enumerate(sentences),
            key=lambda item: (-rank_text(objective, item[1]), item[0]),
        )
        selected = [
            text[:500].strip() for _, text in ranked if rank_text(objective, text) > 0
        ][:2]
        for quote in selected:
            if quote and not any(claim.quote == quote for claim in claims):
                claims.append(
                    ExtractedClaim(text=quote, source_id=document.id, quote=quote)
                )
    return verify_claims(claims, documents)


def verify_claims(
    claims: Sequence[ExtractedClaim], documents: Sequence[SourceDocument]
) -> list[ExtractedClaim]:
    """Reject invented identities, unsupported quotes and unverified paraphrases.

    Exact quoting is intentionally conservative. A substring is not evidence for
    an arbitrary generated claim; richer entailment evaluation remains optional.
    """
    sources = {document.id: document for document in documents}
    if len(sources) != len(documents):
        raise ValueError("duplicate source identities")
    for claim in claims:
        source = sources.get(claim.source_id)
        if (
            source is None
            or claim.quote not in source.text
            or claim.text != claim.quote
        ):
            raise ValueError("unsupported evidence")
    return list(claims)


def compare_snapshots(
    previous: Sequence[SourceDocument], current: Sequence[SourceDocument]
) -> SnapshotComparison:
    """Reuse stable source identities and raw-content hashes for change detection."""
    before = {document.id: document.content_hash for document in previous}
    after = {document.id: document.content_hash for document in current}
    return SnapshotComparison(
        added=sorted(after.keys() - before.keys()),
        removed=sorted(before.keys() - after.keys()),
        changed=sorted(
            key for key in before.keys() & after.keys() if before[key] != after[key]
        ),
    )
