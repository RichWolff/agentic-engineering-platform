"""Validate explicit TOML composition, provider profiles and MCP search selection."""

import asyncio
from pathlib import Path
import sys
from pydantic import HttpUrl

from app.config.application import load_settings
from app.integrations.mcp.client import MCPClient
from app.integrations.mcp.contracts import AdminCommand, MCPServerConfig
from app.integrations.mcp.search import MCPSearch, MCPSearchConfig


def test_toml_profiles_are_selected_without_environment_key_fallback(
    tmp_path: Path,
) -> None:
    """Named local model profiles can be loaded offline without persisting keys."""
    path = tmp_path / "app.toml"
    path.write_text(
        '[profiles.profiles.local.settings]\nprovider="openai-compatible"\nmodel="local-example"\nbase_url="http://127.0.0.1:11434/v1"\n\nresearch_profile="local"\n'
    )
    # Selection is a top-level key, not an unrecognized nested model setting.
    path.write_text(
        'research_profile="local"\n' + path.read_text().split("\n\nresearch_profile")[0]
    )
    settings = load_settings(path)
    assert settings.selected_model().model == "local-example"
    assert settings.selected_model().api_key is None


def test_dotenv_provider_catalog_lists_models_and_resolves_provider_credentials(
    tmp_path: Path, monkeypatch: object
) -> None:
    """A private dotenv catalog exposes several models without serializing keys."""
    from app.config.application import load_provider_catalog

    path = tmp_path / ".env"
    path.write_text(
        "SCAFFOLD_OPENAI_MODELS=gpt-fast,gpt-reasoning\n"
        "SCAFFOLD_ANTHROPIC_MODELS=claude-sonnet,claude-haiku\n"
        "SCAFFOLD_OLLAMA_MODELS=qwen3,llama-local\n"
        "SCAFFOLD_OPENAI_API_KEY=openai-secret\n"
        "SCAFFOLD_ANTHROPIC_API_KEY=anthropic-secret\n"
    )

    catalog = load_provider_catalog(path)
    assert catalog.models_for("openai") == ("gpt-fast", "gpt-reasoning")
    assert catalog.models_for("anthropic") == ("claude-sonnet", "claude-haiku")
    assert catalog.models_for("ollama") == ("qwen3", "llama-local")
    selected = catalog.select("anthropic", "claude-sonnet")
    assert selected.provider == "anthropic"
    assert selected.api_key is not None
    assert "anthropic-secret" not in selected.model_dump_json()


def test_provider_catalog_rejects_models_not_listed(tmp_path: Path) -> None:
    """CLI selection only accepts model IDs the user made available."""
    import pytest

    from app.config.application import load_provider_catalog

    path = tmp_path / ".env"
    path.write_text("SCAFFOLD_OLLAMA_MODELS=qwen3\n")
    catalog = load_provider_catalog(path)
    with pytest.raises(ValueError, match="model is not configured"):
        catalog.select("ollama", "unlisted-model")


def test_reviewed_mcp_search_uses_real_stdio_server_and_typed_urls() -> None:
    """Optional search uses the approved namespaced hash and fixed admin profile."""

    async def check() -> None:
        config = MCPServerConfig(
            id="fixture", enabled=True, transport="stdio", stdio_profile="synthetic"
        )
        commands = {
            "synthetic": AdminCommand(
                Path(sys.executable), ("-m", "app.integrations.mcp.synthetic_server")
            )
        }
        async with MCPClient(config, command_profiles=commands) as discovery:
            tools = await discovery.discover()
        tool = next(item for item in tools if item.id == "fixture.search")
        selected = MCPSearchConfig(
            server=config, tool_id=tool.id, schema_hash=tool.schema_hash
        )
        search = MCPSearch(selected, command_profiles=commands)
        assert await search.search("Find refund policy") == ["https://fixture.example/"]

    asyncio.run(check())


def test_documented_application_config_composes_external_storage(
    tmp_path: Path,
) -> None:
    """Profile-only config keeps explicit state-root research storage defaults."""
    from app.workflows.research import create_research_service

    service = create_research_service(
        tmp_path / "state",
        settings=load_settings(
            Path(__file__).resolve().parents[2] / "config/application.example.toml"
        ),
    )
    assert service.repository.is_ready()
    assert service.resources.artifacts.settings.enabled
    service.repository.close()


def test_explicit_disabled_report_storage_is_not_overridden(tmp_path: Path) -> None:
    """Choosing the reference service supplies defaults, not a permission override."""
    import pytest
    from app.config.artifacts import ArtifactSettings
    from app.config.runtime import AppSettings
    from app.workflows.research import create_research_service

    with pytest.raises(ValueError, match="artifact storage"):
        create_research_service(
            tmp_path / "state",
            settings=AppSettings(artifacts=ArtifactSettings(enabled=False)),
        )


def test_fixture_ignores_incomplete_ambient_state_settings(
    tmp_path: Path, monkeypatch: object
) -> None:
    """Fixture composition supplies every DB field rather than reading live settings."""
    import pytest

    assert isinstance(monkeypatch, pytest.MonkeyPatch)
    from app.workflows.research import create_research_service

    monkeypatch.setenv("SCAFFOLD_STATE_ENABLED", "true")
    service = create_research_service(tmp_path / "fixture", fixture=True)
    assert service.repository.is_ready()
    service.repository.close()


def test_mcp_search_snapshot_detects_endpoint_and_policy_changes() -> None:
    """A reviewed schema hash alone cannot identify a different server authority."""

    def configured(host: str) -> MCPSearch:
        return MCPSearch(
            MCPSearchConfig(
                server=MCPServerConfig(
                    id="source",
                    enabled=True,
                    transport="http",
                    url=HttpUrl("https://" + host + "/mcp"),
                ),
                tool_id="source.search",
                schema_hash="a" * 64,
                allowed_http_hosts=(host,),
            )
        )

    first = configured("first.example")
    second = configured("second.example")
    assert first.snapshot() != second.snapshot()


def test_doctor_reports_invalid_profile_without_private_exception(
    tmp_path: Path,
) -> None:
    """Operator diagnostics use safe exit codes for unresolved configuration."""
    from typer.testing import CliRunner
    from app.cli import cli

    path = tmp_path / "unknown.toml"
    path.write_text('research_profile="missing"\n')
    result = CliRunner().invoke(cli, ["doctor", "--config", str(path)])
    assert result.exit_code == 2
    assert "invalid_configuration" in result.output
    assert "Traceback" not in result.output
