# Application engineering behavior tests

Test installed CLI/imports, including local dotenv provider catalogs,
provider-specific model help, direct chat without workflows or live providers,
safe template initialization, container/deployment behavior and generated code
using temporary, owned resources. These tests verify features of the starter;
they do not mandate a downstream folder layout.

Run `uv run pytest tests/engineering`. Container tests run only in the explicit
disposable integration command. [Parent guide](../README.md).
