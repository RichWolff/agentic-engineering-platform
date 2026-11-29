# Repository automation

CI demonstrates a working Python 3.14 engineering harness. Adapt its requirements
to your project; copying files does not configure remote branch protections,
environments, required reviewers, template flags or registry permissions.

## Pull requests and main

`ci.yml` keeps the existing check IDs `python-quality`, `application-tests`,
`offline-evaluations`, `documentation`, `security`, `service-startup`, and
`quality-gate`. Additional `container-startup`, `migrations`, and
`generated-project` jobs exercise actual owned local deployment, databases and a
fresh source project. `quality-gate` fails if any required dependency fails.

Jobs have deadlines and PR concurrency cancellation, read-only default token
permissions, locked dependencies, and immutable third-party action references.
Security includes Gitleaks, dependency auditing, Bandit medium/high findings,
checksum-verified actionlint, Trivy vulnerability/secret/configuration scanning,
and a dependency CycloneDX SBOM artifact. Updating a pin means reviewing the
upstream official action commit and rerunning actionlint and workflow tests.

Default tests and offline evaluations do not need model/provider credentials.
Container/PostgreSQL jobs create unique owned resources and preserve unrelated
host resources. A generated project uses the same verification commands as a
user checkout. No mandatory scaffold layout or README validators are added.

## Publication

`docs-pages.yml` publishes strict Sphinx documentation with write/OIDC permission
limited to its deployment job and the `github-pages` environment.

`image-publish.yml` is manual/main only and disabled unless the owner explicitly
sets `ENABLE_IMAGE_PUBLISH=true` and configures the protected `image-publish`
environment. It verifies source, publishes a candidate with SBOM/provenance,
tests its immutable digest, then promotes that same manifest to a unique verified
tag. A failed candidate is not promoted. It has no live deployment target and
has not been executed during local scaffold implementation.

See [deployment instructions](../../deploy/README.md) for local rehearsal,
compatibility limits, retention and explicit recovery. Configure required check
names and environment reviewers in each derived GitHub repository; a local YAML
file alone does not enforce remote approval.

## Verify changes

Run the matching local commands, `actionlint`, and
`uv run pytest tests/deploy/test_ci.py --no-cov`. A candidate workflow cannot
approve its own governance authority; obtain independent final-SHA review.

[Parent guide](../README.md) · [Shared instructions](../../AGENTS.md)
