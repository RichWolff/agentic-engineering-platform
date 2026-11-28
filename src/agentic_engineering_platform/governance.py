"""Validated Pydantic contracts for bootstrap governance evidence."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field, model_validator


class StrictContract(BaseModel):
    """Base for persisted governance contracts."""

    model_config = ConfigDict(extra="forbid", frozen=True, str_strip_whitespace=True)


class BootstrapException(StrictContract):
    """A temporary manual substitute for a missing platform capability."""

    id: str = Field(pattern=r"^BOOT-[0-9]{3,}$")
    missing_capability: str = Field(min_length=1)
    requirement: str = Field(min_length=1)
    manual_procedure: str = Field(min_length=1)
    responsible_owner: str = Field(min_length=1)
    risks: str = Field(min_length=1)
    compensating_controls: str = Field(min_length=1)
    required_release: str = Field(min_length=1)
    expiration_condition: str = Field(min_length=1)
    approval_authority: str = Field(min_length=1)


class GovernanceChangeRequest(StrictContract):
    """Review record for a proposed change to mandatory governance."""

    current_policy: str = Field(min_length=1)
    proposed_policy: str = Field(min_length=1)
    reason: str = Field(min_length=1)
    expected_benefit: str = Field(min_length=1)
    security_impact: str = Field(min_length=1)
    compatibility_impact: str = Field(min_length=1)
    affected_consumers: list[str] = Field(min_length=1)
    migration: str = Field(min_length=1)
    proposed_tests: list[str] = Field(min_length=1)
    rollback_procedure: str = Field(min_length=1)
    approving_authority: str = Field(min_length=1)
    approval_sha: str | None = None


class CheckResult(StrictContract):
    """Outcome of one named validation check."""

    name: str = Field(min_length=1)
    result: str = Field(pattern=r"^(passed|failed|not_run|not_applicable)$")
    evidence: str = Field(min_length=1)


class ReleaseEvidence(StrictContract):
    """Auditable evidence record for a platform release candidate."""

    platform_version: str = Field(min_length=1)
    previous_governance_version: str = Field(min_length=1)
    candidate_commit_sha: str = Field(pattern=r"^[0-9a-f]{40,64}$")
    integrated_feature_shas: list[str]
    feature_approvals: list[str]
    checks: list[CheckResult]
    newly_adopted_capabilities: list[str]
    outstanding_bootstrap_exceptions: list[str]
    closed_bootstrap_exceptions: list[str]
    known_limitations: list[str]
    required_consumer_actions: list[str]
    authorized_approvals: list[str]
    artifact_digests: list[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def reject_unsubstantiated_release(self) -> ReleaseEvidence:
        """Require complete evidence and reject any recorded failed check."""
        if not self.checks:
            raise ValueError("release evidence must include executed or scoped checks")
        if any(check.result == "failed" for check in self.checks):
            raise ValueError("release evidence cannot contain failed mandatory checks")
        return self
