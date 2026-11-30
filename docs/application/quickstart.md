# Run a cited research task

Start with the offline example in the root README. Python 3.14 and locked uv
dependencies are the only application prerequisites; no API key is needed.

```sh
uv sync --locked --all-groups
uv run agentctl workflow run --fixture --state-root /tmp/my-agent-state \
  --seed https://fixture.example/ --objective "Find refund period" \
  --idempotency-key first-research
```

Expect nonempty claims, source URLs, retrieval timestamps, hashes, quoted evidence,
explicit omissions, request/tool counts and a report artifact. Inspect the printed
run ID with `uv run agentctl runs inspect RUN_ID --state-root /tmp/my-agent-state`.
Repeat the same request/key to replay its saved report. Change the request with
the same key and execution rejects the conflict.

The fixture demonstrates one bounded actual SDK tool call with TestModel. For
public retrieval, omit `--fixture`, select your public URL, and keep native
extraction (the default). Only `--use-model` enables your explicitly configured
provider. Read [configuration](configuration.md) before using live dependencies.

## Connect a live model and interact with the research agent

(live-model-quickstart)=

This is the shortest live path from a checkout to an application agent. It
executes the existing `website.research` workflow: the agent receives retrieved
page snapshots, extracts candidate quotes with a supplied tool, and the workflow
checks those quotes before returning a cited JSON report. The CLI needs an
absolute state directory outside the checkout; it stores checkpoints and report
artifacts there. For direct model messages, see
{ref}`chat directly with a model <chat-directly-with-a-model>`.

Create your private provider catalog from the committed example and install the
optional provider SDKs once:

```sh
cp .env.example .env
uv sync --locked --group models
```

Edit `.env` to list the model IDs you want available for each provider and add
hosted API keys. `.env` is excluded from Git. Model lists are comma-separated;
use exact IDs accepted by the provider. The CLI reads this file from the
current working directory.

### Ollama (local)

Install and start [Ollama](https://ollama.com/download), then pull a model that
supports tool calling. For example, Ollama's tool-calling guide uses `qwen3`:

```sh
ollama pull qwen3
```

In `.env`, set `SCAFFOLD_OLLAMA_MODELS` to the model name reported by
`ollama list` (including its tag, if present). You can list multiple models:
`qwen3,llama3.3`.
Ollama's local OpenAI-compatible API is normally available at
`http://127.0.0.1:11434/v1`; its OpenAI client compatibility and local endpoint
are described in the [Ollama API guide](https://docs.ollama.com/api/openai-compatibility).
See [tool calling](https://docs.ollama.com/capabilities/tool-calling) for model
capabilities.

No hosted API key is needed. The adapter supplies a local placeholder key to
the OpenAI SDK; Ollama ignores it. Keep the endpoint on a trusted local address.

### OpenAI

Add your desired model IDs to `SCAFFOLD_OPENAI_MODELS` and your API key to
`SCAFFOLD_OPENAI_API_KEY` in `.env`. Create a key in the
[OpenAI dashboard](https://platform.openai.com/api-keys). Do not commit it or
paste it into TOML.

### Claude through the Anthropic API

Set `SCAFFOLD_ANTHROPIC_MODELS` and `SCAFFOLD_ANTHROPIC_API_KEY` in `.env`. Create
the key in the [Claude Console](https://console.anthropic.com/settings/keys).
This uses an Anthropic API key and API model identifier. A Claude web
subscription does not configure API access.

Model IDs and account access are provider-managed. Select IDs enabled for your
account and compatible with tool use; the scaffold does not choose a default.
For hosted providers, use a secret manager in persistent environments.

### Run the agent

Select a provider, then inspect the model IDs configured for it:

```sh
uv run agentctl workflow run --provider ollama --help
uv run agentctl workflow run --provider openai --help
uv run agentctl workflow run --provider anthropic --help
```

The same options accept `-h`. The output lists only the selected provider's
configured models. Choose one and run:

```sh
uv run agentctl workflow run \
  --state-root "$HOME/.local/share/my-agent-state" \
  --seed https://example.com/ \
  --objective "Find the support contact and quote the source" \
  --provider ollama \
  --model qwen3 \
  --use-model
```

Replace the URL with a public site you are authorized to retrieve. The state
root must be absolute and user-owned. This command makes live page requests and
a live model request. Expect JSON containing the run ID, cited claims, source
URLs, quoted evidence, omissions and artifact references. If a page cannot be
retrieved or the model/provider rejects the request, the command reports a
failure; check endpoint availability, key access, model ID and tool-calling
support, then rerun with a fresh idempotency key if you supplied one.

Use `--provider openai --model <id>` or `--provider anthropic --model <id>` for
the hosted providers. A model must be listed in `.env`; unknown IDs are rejected
before execution. For a no-network check before using a live provider, use the
fixture command at the top of this page. Fixture mode ignores provider/model
selection and does not prove credentials or live model access. See
[configuration](configuration.md) for named TOML profiles, HTTP-service setup,
state and provider details.

## Chat directly with a model

(chat-directly-with-a-model)=

Use `agentctl chat` to message the configured model without a research workflow,
tools, checkpoints or saved conversation history. It uses the same `.env`
provider catalog and lists the selected provider's models in `--help` or `-h`.
Install the optional model SDK group with `uv sync --locked --group models` if
you have not already installed it.

Send one prompt:

```sh
uv run agentctl chat --provider ollama --model qwen3 \
  "Hi, what can you help with?"
```

Or start an interactive conversation by omitting the prompt:

```sh
uv run agentctl chat --provider ollama --model qwen3
```

Enter messages at `You:`; the assistant's response follows. Type `/exit` or
`/quit`, or send EOF (Ctrl-D), to end the session. Conversation turns stay in
process memory and are discarded when it exits. Use `--provider openai --model <id>`
or `--provider anthropic --model <id>` for hosted providers. The command
makes live model requests; it does not save prompts or replies.

## What happens

```mermaid
flowchart TB
  subgraph request[Request]
    A[Objective and URLs] -->|validated limits| B[Persist run]
  end
  subgraph evidence[Evidence]
    direction TB
    C[Bounded crawl] -->|snapshots| D[Extract quotes]
    D -->|candidate claims| E[Verify support]
  end
  subgraph output[Result]
    F[Write artifacts] -->|references| G[Finish run]
  end
  request -->|immutable config| evidence
  evidence -->|verified claims| output
```

The workflow is fixed Python composition, not a configurable code-execution or
visual workflow engine. Each step records versioned inputs, status and output.
Native HTTP enforces scope, DNS/IP, redirects, robots, rate, content and byte
bounds. Model tools receive already retrieved evidence; page text cannot grant
new tools or change their permissions. Report claims are exact retrieved quotes,
not independent truth checks. Conflicting statements remain attributed quotes.

## HTTP and other compositions

Set `AGENT_STATE_ROOT` and `AGENT_FIXTURE=1`, then run the service as shown in the
root README. POST the JSON in `examples/research-request.json` to `/research`.
Use `Idempotency-Key` for request replay. `/runs`, `/runs/{id}`, `/artifacts/{id}`
and the explicit resume/cancel endpoints use the same service as the CLI.
Artifact downloads use UUIDs, never arbitrary file paths.

`uv run agentctl analyze examples/document-analysis.json` reuses the extraction/verification
skill on supplied documents. `uv run agentctl compare examples/snapshot-comparison.json`
reuses source hashes to identify added, removed and changed snapshots. An explicit
schedule tick uses the same workflow and persists its comparison; no daemon or
external notification connector is installed. See [operations](operations.md).
