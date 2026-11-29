# Explicit application configuration

`models.py` validates provider/model selection and constructs a Pydantic AI model
only when requested. `history.py` validates opt-in external history settings; `artifacts.py` selects
external output storage. `runtime.py` gathers these in AppSettings for the
app/resources.py composition function. `application.py` reads nonsecret TOML;
`profiles.py` selects named model configurations; `persistence.py` chooses
external operational state. The reference service uses these explicitly.
Neither is loaded by the health route; imports make no provider requests.

Install optional SDKs with `uv sync --locked --group models`. Select a provider
and model explicitly; hosted providers need an explicit secret key. Compatible
endpoints also need a base URL. Pass settings to build_model; the caller owns
client shutdown. ModelSettings excludes its API key from repr and dumps.

History defaults off. When enabled it requires an absolute external root and a
project slug. It uses a 30-day configurable retention period. This folder stores
configuration **code**, not keys, history, or model output.

Run `uv run pytest tests/foundations/test_settings.py`; no model calls occur.
See [configuration examples](../../docs/foundations.md).

[Parent guide](../README.md) · [Instructions](../../AGENTS.md)
