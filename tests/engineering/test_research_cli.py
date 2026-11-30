"""Drive the packaged CLI through a real persisted fixture workflow."""

import json
from pathlib import Path

from typer.testing import CliRunner

from app.cli import cli

runner = CliRunner()


def test_cli_workflow_and_run_inspection(tmp_path: Path) -> None:
    """The CLI executes the shared service and exposes its persisted result."""
    result = runner.invoke(
        cli,
        [
            "workflow",
            "run",
            "--fixture",
            "--state-root",
            str(tmp_path / "state"),
            "--seed",
            "https://fixture.example/",
            "--objective",
            "Find refund period",
            "--idempotency-key",
            "cli-one",
        ],
    )
    assert result.exit_code == 0, result.output
    report = json.loads(result.stdout)
    assert report["claims"]
    assert report["mode"] == "model-double"
    inspected = runner.invoke(
        cli,
        ["runs", "inspect", report["run_id"], "--state-root", str(tmp_path / "state")],
    )
    assert inspected.exit_code == 0, inspected.output
    assert json.loads(inspected.stdout)["status"] == "succeeded"
    assert json.loads(inspected.stdout)["artifacts"]


def test_cli_validation_is_safe(tmp_path: Path) -> None:
    """Unsafe URLs fail before fetching without printing a traceback or key."""
    result = runner.invoke(
        cli,
        [
            "workflow",
            "run",
            "--fixture",
            "--state-root",
            str(tmp_path / "state"),
            "--seed",
            "http://127.0.0.1/",
            "--objective",
            "Read metadata",
        ],
    )
    assert result.exit_code == 2
    assert "invalid_request" in result.output
    assert "Traceback" not in result.output


def test_provider_selection_help_lists_only_configured_models(
    tmp_path: Path, monkeypatch: object
) -> None:
    """Provider-selected long and short help show that provider's dotenv model IDs."""
    import pytest

    assert isinstance(monkeypatch, pytest.MonkeyPatch)
    monkeypatch.chdir(tmp_path)
    (tmp_path / ".env").write_text(
        "SCAFFOLD_OPENAI_MODELS=gpt-fast,gpt-reasoning\n"
        "SCAFFOLD_OLLAMA_MODELS=qwen3,llama-local\n"
    )
    for help_option in ("--help", "-h"):
        result = runner.invoke(
            cli, ["workflow", "run", "--provider", "ollama", help_option]
        )
        assert result.exit_code == 0, result.output
        assert "qwen3" in result.output
        assert "llama-local" in result.output
        assert "gpt-fast" not in result.output


def test_cli_workflow_uses_selected_provider_and_model(
    tmp_path: Path, monkeypatch: object
) -> None:
    """Explicit CLI selection resolves the chosen provider/model from local config."""
    import pytest

    assert isinstance(monkeypatch, pytest.MonkeyPatch)
    from app.config.runtime import AppSettings

    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("SCAFFOLD_MODEL_PROVIDER", "openai")
    (tmp_path / ".env").write_text("SCAFFOLD_OLLAMA_MODELS=qwen3\n")
    config = tmp_path / "app.toml"
    config.write_text('research_profile = "an-unselected-profile"\n')
    selected_settings: list[AppSettings] = []

    class FakeReport:
        def model_dump_json(self, *, indent: int) -> str:
            return "{}"

    class FakeService:
        async def run(
            self, request: object, *, idempotency_key: str | None
        ) -> FakeReport:
            return FakeReport()

        async def aclose(self) -> None:
            return None

    def fake_create_research_service(
        state_root: Path, *, fixture: bool, settings: AppSettings
    ) -> FakeService:
        selected_settings.append(settings)
        return FakeService()

    monkeypatch.setattr(
        "app.commands.workflows.create_research_service", fake_create_research_service
    )
    result = runner.invoke(
        cli,
        [
            "workflow",
            "run",
            "--state-root",
            str(tmp_path / "state"),
            "--seed",
            "https://example.com/",
            "--objective",
            "Find the support contact",
            "--config",
            str(config),
            "--provider",
            "ollama",
            "--model",
            "qwen3",
            "--use-model",
        ],
    )
    assert result.exit_code == 0, result.output
    selected = selected_settings[0]
    assert selected.model.provider == "openai-compatible"
    assert selected.model.model == "qwen3"
    assert str(selected.model.base_url) == "http://127.0.0.1:11434/v1"


def test_cli_migration_and_document_analysis(tmp_path: Path) -> None:
    """Operational setup and pure document skills are callable without a server."""
    migrated = runner.invoke(cli, ["migrate", "--state-root", str(tmp_path / "state")])
    assert migrated.exit_code == 0, migrated.output
    assert json.loads(migrated.stdout)["revision"] == "0002_artifacts"
    document = tmp_path / "input.json"
    document.write_text(
        json.dumps(
            {
                "objective": "Find refund period",
                "documents": [
                    {
                        "id": "s1",
                        "url": "https://fixture.example/",
                        "title": "Policy",
                        "text": "Refunds are available within 30 days.",
                        "content_hash": "a" * 64,
                        "retrieved_at": "2026-01-01T00:00:00Z",
                    }
                ],
            }
        )
    )
    analyzed = runner.invoke(cli, ["analyze", str(document)])
    assert analyzed.exit_code == 0, analyzed.output
    assert (
        json.loads(analyzed.stdout)["claims"][0]["quote"]
        == "Refunds are available within 30 days."
    )


def test_resume_accepts_the_same_explicit_configuration(tmp_path: Path) -> None:
    """Operator recovery can supply the same profile file used by execution."""
    started = runner.invoke(
        cli,
        [
            "workflow",
            "run",
            "--fixture",
            "--state-root",
            str(tmp_path / "state"),
            "--seed",
            "https://fixture.example/",
            "--objective",
            "Find refund period",
        ],
    )
    assert started.exit_code == 0, started.output
    report = json.loads(started.stdout)
    config = tmp_path / "app.toml"
    config.write_text("")
    resumed = runner.invoke(
        cli,
        [
            "runs",
            "resume",
            report["run_id"],
            "--state-root",
            str(tmp_path / "state"),
            "--fixture",
            "--config",
            str(config),
        ],
    )
    assert resumed.exit_code == 0, resumed.output
    assert json.loads(resumed.stdout)["run_id"] == report["run_id"]


def test_inspection_and_migration_use_selected_state_configuration(
    tmp_path: Path,
) -> None:
    """Operational CLI commands select the same custom state as the service."""
    config = tmp_path / "custom.toml"
    config.write_text(
        '[state]\nenabled=true\nroot="'
        + str(tmp_path / "state")
        + '"\nproject="custom-state"\n'
    )
    migrated = runner.invoke(
        cli,
        ["migrate", "--state-root", str(tmp_path / "state"), "--config", str(config)],
    )
    assert migrated.exit_code == 0, migrated.output
    assert (tmp_path / "state/custom-state/state.sqlite3").exists()
    assert not (tmp_path / "state/research/state.sqlite3").exists()
    checked = runner.invoke(
        cli,
        ["doctor", "--state-root", str(tmp_path / "state"), "--config", str(config)],
    )
    assert checked.exit_code == 0, checked.output
    assert json.loads(checked.stdout)["state_ready"] is True
    listed = runner.invoke(
        cli,
        [
            "runs",
            "list",
            "--state-root",
            str(tmp_path / "state"),
            "--config",
            str(config),
        ],
    )
    assert listed.exit_code == 0, listed.output
    assert json.loads(listed.stdout) == []


def test_state_inspection_does_not_require_valid_model_credentials(
    tmp_path: Path, monkeypatch: object
) -> None:
    """Run operations remain usable while a hosted provider key is unavailable."""
    import pytest

    assert isinstance(monkeypatch, pytest.MonkeyPatch)
    started = runner.invoke(
        cli,
        [
            "workflow",
            "run",
            "--fixture",
            "--state-root",
            str(tmp_path / "state"),
            "--seed",
            "https://fixture.example/",
            "--objective",
            "Find refund period",
        ],
    )
    assert started.exit_code == 0, started.output
    run_id = json.loads(started.stdout)["run_id"]
    monkeypatch.setenv("SCAFFOLD_MODEL_PROVIDER", "openai")
    monkeypatch.setenv("SCAFFOLD_MODEL_MODEL", "synthetic")
    inspected = runner.invoke(
        cli, ["runs", "inspect", run_id, "--state-root", str(tmp_path / "state")]
    )
    assert inspected.exit_code == 0, inspected.output
    assert json.loads(inspected.stdout)["status"] == "succeeded"
