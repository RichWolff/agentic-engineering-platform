"""Validate explicit TOML composition, provider profiles and MCP search selection."""

import asyncio
from pathlib import Path
import sys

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
