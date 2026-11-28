"""Bootstrap governance contracts reject incomplete or unsafe evidence."""

from pathlib import Path

import pytest
import yaml
from pydantic import ValidationError

from agentic_engineering_platform import BootstrapException, ReleaseEvidence
from agentic_engineering_platform.governance import CheckResult

ROOT = Path(__file__).resolve().parents[1]


def test_bootstrap_exception_registry_is_complete_and_valid() -> None:
    """Every temporary exception has a complete manual control record."""
    data = yaml.safe_load(
        (ROOT / ".engineering" / "bootstrap_exceptions.yaml").read_text()
    )
    assert data["schema_version"] == 1
    exceptions = [
        BootstrapException.model_validate(item) for item in data["exceptions"]
    ]
    assert {item.id for item in exceptions} == {"BOOT-001", "BOOT-002", "BOOT-003"}


def test_bootstrap_exception_rejects_missing_expiration() -> None:
    """A temporary exemption cannot omit its closure condition."""
    with pytest.raises(ValidationError):
        BootstrapException.model_validate(
            {
                "id": "BOOT-999",
                "missing_capability": "automation",
                "requirement": "review",
                "manual_procedure": "review by hand",
                "responsible_owner": "manager",
                "risks": "incomplete record",
                "compensating_controls": "independent review",
                "required_release": "0.1",
                "approval_authority": "governance reviewer",
            }
        )


def test_release_evidence_rejects_failed_checks() -> None:
    """A failed gate cannot be represented as releasable evidence."""
    with pytest.raises(ValidationError, match="failed mandatory checks"):
        ReleaseEvidence(
            platform_version="0.0.0",
            previous_governance_version="none",
            candidate_commit_sha="a" * 40,
            integrated_feature_shas=[],
            feature_approvals=[],
            checks=[CheckResult(name="tests", result="failed", evidence="exit 1")],
            newly_adopted_capabilities=[],
            outstanding_bootstrap_exceptions=["BOOT-001"],
            closed_bootstrap_exceptions=[],
            known_limitations=[],
            required_consumer_actions=[],
            authorized_approvals=[],
        )


def test_contracts_reject_unrecognized_authority_fields() -> None:
    """Callers cannot silently add fields that imply extra authority."""
    with pytest.raises(ValidationError, match="Extra inputs are not permitted"):
        CheckResult(name="review", result="passed", evidence="sha", self_approved=True)
