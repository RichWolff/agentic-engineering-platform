# Application engineering instructions

Read the root AGENTS.md, this folder's README, and the ontology before editing.
Follow the full stack engineer role in `.engineering/roles/full-stack-engineer.md`.
Use tests first, strict typing, module docstrings, and public interface docstrings.
Routes adapt HTTP; workflows coordinate; agents reason with supplied tools;
tools implement capabilities; contracts define validated records. Read each
child README for its dependency rules. Inject clients; do not open network
connections at import time or build implicit global registries.
Update this folder's guide and the affected child guide with behavioral changes.
