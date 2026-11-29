# Application research skills

Reusable plan, lexical relevance, exact-quote extraction, evidence verification,
and snapshot comparison. These are runtime application functions; .agents/skills
contains procedures for coding assistants instead.

research.py has no network or storage effects. A workflow supplies typed source
snapshots and chooses whether to add a bounded model through app/agents. Quotes
are accepted only when text and supporting excerpt match an actual supplied
source; this does not establish live-model reasoning quality.

Run `uv run pytest tests/research/test_skills.py`. [Parent guide](../README.md).
