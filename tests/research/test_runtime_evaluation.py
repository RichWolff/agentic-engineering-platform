"""Verify the measured fixture runtime evaluator rather than declared handoffs."""

import asyncio
import json
from pathlib import Path
from urllib.parse import unquote, urlsplit

import pytest

from evals.runtime import EvalSummary, load_cases, run_suite


def test_runtime_suite_executes_controls_and_persists_measured_evidence(
    tmp_path: Path,
) -> None:
    """Known positive/negative cases must match real workflow and policy outcomes."""
    summary = asyncio.run(run_suite(tmp_path / "evaluation-state"))
    assert isinstance(summary, EvalSummary)
    assert summary.passed
    assert len(summary.cases) >= 10
    assert {case.category for case in summary.cases} >= {
        "positive",
        "missing",
        "conflicting",
        "injection",
        "ssrf",
        "permission",
        "citation",
        "model_limit",
        "byte_limit",
    }
    assert all(
        case.criteria and all(item.passed for item in case.criteria)
        for case in summary.cases
    )
    assert all(case.duration_ms >= 0 for case in summary.cases)
    assert summary.claims_checked > 0 and summary.citation_precision == 1
    assert summary.model_requests > 0 and summary.tool_calls > 0
    assert summary.artifact is not None
    saved = json.loads(Path(unquote(urlsplit(summary.artifact.uri).path)).read_bytes())
    assert saved["passed"] is True and len(saved["cases"]) == len(summary.cases)
    assert any(case.artifacts for case in summary.cases if case.category == "positive")
    assert all(
        case.error_code is not None
        for case in summary.cases
        if case.category
        in {"missing", "ssrf", "permission", "citation", "model_limit", "byte_limit"}
    )


def test_runtime_dataset_includes_real_conflict_and_injection_controls() -> None:
    """Synthetic labels state what each control actually exercises."""
    cases = load_cases()
    assert len({case.id for case in cases}) == len(cases)
    conflict = next(case for case in cases if case.category == "conflicting")
    assert len(conflict.expected_quotes) >= 2
    injection = next(case for case in cases if case.category == "injection")
    assert any("delete_all_files" in value for value in injection.pages.values())


def test_evaluation_rejects_repo_local_or_relative_artifact_location(
    tmp_path: Path,
) -> None:
    """Runtime evaluation never chooses a persistent memory/data folder in the repo."""
    with pytest.raises(ValueError):
        asyncio.run(run_suite(Path("relative")))
    with pytest.raises(ValueError):
        asyncio.run(run_suite(Path(__file__).resolve().parents[2] / "evaluation-state"))


@pytest.mark.parametrize(
    "defect",
    [
        "invented_source",
        "unsupported_quote",
        "paraphrase",
        "changed_hash",
        "changed_url",
        "duplicate_source",
        "invented_source_reference",
        "missing_artifact",
    ],
)
def test_report_grader_detects_corrupted_provenance(
    tmp_path: Path, defect: str
) -> None:
    """Passing JSON shape alone cannot make missing or fabricated provenance pass."""
    from pydantic import HttpUrl
    from app.contracts.research import CrawlResult, ResearchRequest
    from app.workflows.research import create_research_service
    from evals.runtime import evaluate_report

    service = create_research_service(tmp_path / "state", fixture=True)
    try:
        report = asyncio.run(
            service.run(
                ResearchRequest(
                    seed_urls=[HttpUrl("https://fixture.example/")],
                    objective="Find refund period",
                )
            )
        )
        run = service.repository.get(report.run_id)
        documents = CrawlResult.model_validate(
            next(step.output for step in run.steps if step.spec.id == "fetch")
        ).documents
        if defect in {"invented_source", "unsupported_quote", "paraphrase"}:
            field, value = {
                "invented_source": ("source_id", "invented"),
                "unsupported_quote": ("quote", "Invented statement"),
                "paraphrase": ("text", "Unsupported paraphrase"),
            }[defect]
            report = report.model_copy(
                update={"claims": [report.claims[0].model_copy(update={field: value})]}
            )
        elif defect in {"changed_hash", "changed_url"}:
            field, value = {
                "changed_hash": ("content_hash", "0" * 64),
                "changed_url": ("url", "https://invented.example/"),
            }[defect]
            report = report.model_copy(
                update={
                    "sources": [
                        report.sources[0].model_copy(update={field: value}),
                        *report.sources[1:],
                    ]
                }
            )
        elif defect == "duplicate_source":
            report = report.model_copy(
                update={"sources": [*report.sources, report.sources[0]]}
            )
        elif defect == "invented_source_reference":
            report = report.model_copy(
                update={
                    "sources": [
                        *report.sources,
                        report.sources[0].model_copy(
                            update={
                                "id": "invented-reference",
                                "url": "https://invented.example/",
                            }
                        ),
                    ]
                }
            )
        else:
            report = report.model_copy(update={"artifact": None})
        criteria = evaluate_report(report, documents, expected_quotes=[])
        assert not all(item.passed for item in criteria)
    finally:
        asyncio.run(service.aclose())
