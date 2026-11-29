# Repository instructions for Copilot

Read root AGENTS.md, the ontology in docs/architecture/ontology.md, and the
README and scoped AGENTS.md for affected folders. Use the shared role briefs
in .engineering/roles/: the UX designer owns frontend and docs journeys; full
stack engineers own implementation, typing, tests, docstrings, and ops facts.
Follow test-first development and request independent review of the final SHA.
These instructions do not configure autonomous orchestration or path sandboxing.

Canonical skills live in .agents/skills. For an assigned HTTP change, read
.agents/skills/add-typed-api-endpoint/SKILL.md and its TaskSpec in .engineering/tasks.
The add-version example is not implemented. Use offline evals for declared
handoffs; they do not verify actual execution or grant approval. Models are
optional and explicit; history is opt-in at a user-defined external location.
Never write private run data to the checkout or automatically recall it.

Use app/config/runtime.py and app/resources.py to connect optional model,
external history, and artifact storage for a future workflow. These adapters are
starting points to adapt. There are no scaffold layout, task/skill metadata, or
rendered-site validation scripts to run before shipping. Store content externally
and keep typed ArtifactRef references in run results when storage is enabled.
