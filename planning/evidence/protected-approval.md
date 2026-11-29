# Human approval of protected changes

On 2026-11-29 the user explicitly approved the reviewable local candidate:

> i approve the the protected changes. and the agents.md changes

The preceding approval request linked the full protected diff and scoped the
requested action to committing and integrating the tested candidate into the
workspace feature branch. This is user authorization, not an author/subagent
self-approval or approval inferred from elapsed time.

- Original workspace baseline: e39f162.
- Prepared committed candidate head: f780bf7, plus the reviewed staged changes.
- Approved diff SHA256:
  `56bb2df255993a68c238ac2271f945da538fb0495b829dead0f17c72c2fc13ee`.
- Diff was recomputed after approval and matches the linked review packet exactly.
- Reviewed paths: `.engineering/project.yaml`, `AGENTS.md`, `CLAUDE.md`,
  `SECURITY.md`, `.github/workflows`, `.github/CODEOWNERS`, `docs/governance`,
  and `.agents`.
- Source, tests and protected content remain the tested candidate. This follow-up
  only records approval and updates the delivery ledger.

Automatic approval review previously rejected an optional CI-setting edit and
committing protected governance without human review. The optional rejected edit
was not applied. The explicit user approval now supplies the missing authority
for the prepared local changes. No bypass is used.

The separate workspace-integration.md record identifies the exact implementation
commit once created. Existing local test/evaluation/security/browser evidence is
in final-verification.md. Remote push, main merge, publication, environment
settings and production deployment are not part of this approval action.
