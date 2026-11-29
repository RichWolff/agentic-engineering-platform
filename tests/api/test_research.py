"""Verify API execution, safe errors, run inspection and artifact access."""

from pathlib import Path
from uuid import UUID

from fastapi.testclient import TestClient

from app.main import create_app
from app.workflows.research import create_research_service


def test_api_fixture_to_persisted_artifact(tmp_path: Path) -> None:
    """HTTP adapters use the same working research service as the CLI."""
    service = create_research_service(tmp_path / "state", fixture=True)
    with TestClient(create_app(research_service=service)) as client:
        response = client.post(
            "/research",
            json={
                "seed_urls": ["https://fixture.example/"],
                "objective": "Find refund period",
            },
            headers={"Idempotency-Key": "api-one"},
        )
        assert response.status_code == 200, response.text
        report = response.json()
        assert report["claims"]
        run = client.get("/runs/" + report["run_id"])
        assert run.status_code == 200
        assert run.json()["status"] == "succeeded"
        assert UUID(response.headers["X-Trace-ID"])
        artifact = client.get("/artifacts/" + report["artifact"]["id"])
        assert artifact.status_code == 200
        assert artifact.json()["claims"] == report["claims"]
        assert "attachment" in artifact.headers["Content-Disposition"]


def test_api_validation_does_not_echo_private_input(tmp_path: Path) -> None:
    """Malformed JSON/request fields never become a raw public exception."""
    with TestClient(
        create_app(
            research_service=create_research_service(tmp_path / "state", fixture=True)
        )
    ) as client:
        response = client.post(
            "/research",
            json={
                "seed_urls": ["https://fixture.example/"],
                "objective": "Find refund period",
                "api_key": "synthetic-private-value",
            },
        )
        assert response.status_code == 422
        assert "synthetic-private-value" not in response.text
        assert response.json()["error"]["code"] == "invalid_request"
        unsafe = client.post(
            "/research",
            json={
                "seed_urls": ["http://169.254.169.254/"],
                "objective": "Fetch metadata",
            },
        )
        assert unsafe.status_code == 422
        assert "Traceback" not in unsafe.text


def test_unconfigured_execution_is_explicit_without_breaking_health() -> None:
    """The starter does not choose a data location or pretend execution succeeded."""
    with TestClient(create_app()) as client:
        assert client.get("/health").status_code == 200
        response = client.post(
            "/research",
            json={
                "seed_urls": ["https://example.com/"],
                "objective": "Read public information",
            },
        )
        assert response.status_code == 503
        assert response.json()["error"]["code"] == "not_configured"


def test_readiness_fails_for_unavailable_configured_state(tmp_path: Path) -> None:
    """Readiness reflects the configured operational state, unlike liveness."""
    service = create_research_service(tmp_path / "state", fixture=True)
    with TestClient(create_app(research_service=service)) as client:
        assert client.get("/ready").status_code == 200
        (tmp_path / "state/research/state.sqlite3").unlink()
        assert client.get("/ready").status_code == 503
        assert client.get("/health").status_code == 200
