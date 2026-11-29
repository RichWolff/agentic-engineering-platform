# Scaffold engineering policy

These records describe contributions to this repository. They are not a runtime
feature or a policy engine installed into projects. Derived teams choose which
practices and review settings fit their own work. The starter has no custom
scaffold, structure, or rendered-site shipping validators.

## Apply the scaffold's own standards

This Python 3.14+ FastAPI scaffold follows the engineering practices it supplies
to new projects. `.engineering/project.yaml` records the selected practices;
it is not an automatic profile installer. Derived projects own their policies,
code, dependencies, CI settings, and operational handoff after copying the source.

## Trust and approvals

Implementation authors cannot approve their own changes. Review evidence names
the exact final commit SHA. Candidate source, workflows, and validators cannot
independently approve changes to their own authority. Mandatory policy, CI,
security, ownership, and approval changes require independent human review,
plus migration and rollback steps where those controls change.

## Quality and security

Use Python 3.14+, uv, the committed lockfile, strict typing, lint/format checks,
behavior tests with coverage, secret/dependency scanning, and strict Sphinx.
New shared or persisted application contracts use Pydantic. Application LLM
agents use Pydantic AI. Explicit fixture research runs SDK doubles and real
registered tools; live model requests remain opt-in.
Follow the security policy and use least privilege in environments and automation.
Do not claim instructions or checks enforce a control without actual evidence.

## Documentation and ownership

Every maintained folder has a README explaining purpose, contents, dependencies,
commands/tests, and its parent guide. Keep the root tree accurate; Sphinx
publishes these canonical guides. Generated/vendor/local private files are excluded.
The staff behavioral UX/UI designer owns frontend, README, and docs journeys;
full stack engineers own code quality, TDD, typing, docstrings, and ops facts.
Use the ontology consistently. Explain meaningful data/control boundaries with
small Mermaid diagrams, label exchanged data/events, group separable phases,
and distinguish implemented behavior from extension points. Inspect changed
UI/diagrams in a browser at desktop and narrow sizes before claiming visual review.

## Git and delivery

Use short-lived feature branches and isolated worktrees for concurrent work.
Record owner, baseline SHA, allowed paths, and acceptance criteria before work.
Coordinate shared configuration. For behavior changes, write a failing test,
implement, then refactor; keep real red/green evidence in the PR. Use appropriate
checks for documentation/configuration-only changes. Integrate independently
approved final SHAs with passing required checks and documented ops handoff.

Publishing follows the destination project's authorized workflow. The scaffold
provides documentation publication and opt-in manual image workflow
configuration plus a local owned Compose controller; it is not a production deployment service. Repository administrators configure protected branches, CODEOWNERS,
private reporting, and Pages/Read the Docs settings per repository.

## Improvement and evidence

Turn repeated defects into meaningful regression coverage and update guidance
with implementation changes. Record actual checks, known limitations, manual
controls, and migration/rollback where applicable. New projects reset assignment
and approval evidence; template files do not
prove completed work or configured remote controls.
