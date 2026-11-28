# Engineering constitution

## Consumer zero

This platform governs its own repository to the same applicable standards it
distributes. No permanent bootstrap exemption exists. Each capability is
adopted in the next development increment after it becomes usable. The
`.engineering/project.yaml` manifest identifies the platform's profiles.

## Trust and approvals

Implementation authors cannot approve their own work. Evidence names exact
commit SHAs. Candidate source, workflows, and validators are not trusted to
validate changes that alter their own authority. Mandatory governance changes
need independent human approval and a recorded migration and rollback plan.

## Quality and security

Use reproducible locked dependencies, strict lint/format/type/test checks,
secret and dependency scanning, and strict documentation builds. New persisted
or integration contracts use Pydantic. LLM agents use Pydantic AI. Least
privilege applies to automation. Never claim a control prevents an action until
its enforcement has been tested in the relevant environment.

## Git and delivery

Develop on short-lived feature branches, isolate concurrent work in worktrees,
record ownership, and keep shared configuration changes coordinated. Validate
the final commit after rebasing. Integrate only independently approved feature
SHAs. A release needs implementation, governance, adversarial, compatibility,
upgrade, documentation, package, security, and integrity evidence appropriate
to its scope. Publish only through authorized release automation.

## Continuous improvement

Repeated failures become reproducible regression tests and proposed platform
improvements. Every release includes a self-adoption assessment, outstanding
bootstrap exceptions, known limitations, and required consumer actions.
