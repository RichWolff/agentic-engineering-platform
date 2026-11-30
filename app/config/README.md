# Explicit application configuration

`models.py` validates provider/model selection and constructs a Pydantic AI model
only when requested. `provider_catalog.py` reads multiple provider model lists
and secrets from the workflow/chat CLI's Git-ignored `.env`; `.env.example` is
the starting point. `history.py` validates opt-in external history settings;
`artifacts.py` selects external output storage. `runtime.py` gathers these in
AppSettings for `app/resources.py`. `application.py` reads nonsecret TOML;
`profiles.py` selects named model configurations; `persistence.py` chooses
external operational state. The health route does not load model catalogs;
imports make no provider requests.

Install optional SDKs with `uv sync --locked --group models`. The CLI requires
an explicit provider and listed model; hosted providers need a provider-specific
secret key. Ollama uses its explicit local base URL. Pass settings to
`build_model`; the caller owns client shutdown. ModelSettings excludes keys from
repr and dumps.

History defaults off. When enabled it requires an absolute external root and a
project slug. It uses a 30-day configurable retention period. This folder stores
configuration **code**, not keys, history, or model output.

Run `uv run pytest tests/foundations/test_settings.py`; no model calls occur.
See [configuration examples](../../docs/foundations.md).

[Parent guide](../README.md) · [Instructions](../../AGENTS.md)
