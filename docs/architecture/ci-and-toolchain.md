# CI pipeline and the tools behind it

The CI pipeline asks five different questions about the same candidate commit:
is the code clean and typed, do tests pass, are security checks clean, do the
docs build, and can the package be built and imported? The `quality-gate`
aggregates those results. A passing gate is evidence for review; it does not
replace an independent reviewer or automatically configure branch protection.

## Candidate commit through CI

```{mermaid}
:zoom:

accTitle: One candidate SHA flows through five checks and an aggregate gate
accDescr: The same pull request commit is checked by quality, tests, security, docs, and package jobs; the aggregate gate passes only if every job succeeds, after which a reviewer decides whether to integrate it.

flowchart TD
  sha[(Pull request commit SHA)]
  quality([Ruff, Black, mypy])
  tests([pytest and coverage])
  security([Gitleaks and pip-audit])
  docs([Strict Sphinx and docs-site check])
  package([Build wheel and source archive; import wheel])
  gate{All five jobs pass?}
  review((Independent human review))
  integrate[(Merge to main)]

  sha -->|same source revision| quality
  sha -->|same source revision| tests
  sha -->|same source revision| security
  sha -->|same source revision| docs
  sha -->|same source revision| package
  quality -->|result| gate
  tests -->|result| gate
  security -->|result| gate
  docs -->|result| gate
  package -->|result| gate
  gate -->|green quality-gate| review
  review -->|approval and repository rules| integrate
```

These jobs are defined in `.github/workflows/ci.yml`. Pull requests and pushes
to `main` trigger them. The docs job also checks that the rendered landing page
still explains the platform and links to usage guidance, and that each
platform diagram retains responsive styling and zoom controls. The Pages
workflow separately rebuilds and publishes the Sphinx site after relevant
changes to `main`.

CI currently builds and imports the wheel; it does not automatically publish
a package or create a GitHub Release. The release evidence model can validate
a record, but release approval and publication still require the authorized
release process described in [bootstrap operations](../governance/bootstrap.md).

## Why these tools are here

| Package or tool | Role | Why it is used here |
| --- | --- | --- |
| `uv` | Installs Python, resolves and syncs dependencies, and builds distributions | One lockfile-backed environment keeps local and CI dependency versions reproducible |
| `hatchling` | PEP 517 build backend | Builds the package from the `src/` layout without including unrelated repo files |
| `pydantic` | Runtime contract validation | Rejects missing or unexpected fields and freezes validated governance records |
| `PyYAML` | YAML parsing in governance-record tests | Loads the bootstrap exception registry before each record is validated; it does not load `.engineering/project.yaml` for consumers yet |
| `ruff` | Lint and import checks | Finds common errors quickly and runs as a pinned local pre-commit hook and CI check |
| `black` | Formatting | Keeps Python formatting predictable and checked in CI |
| `mypy` | Static type checking | Checks the package with strict typing before integration |
| `pytest` and `pytest-cov` | Contract tests and coverage threshold | Exercises valid and rejected evidence; CI requires at least 80% coverage |
| `pre-commit` hooks | Fast local checks for Python, YAML/TOML, whitespace, commit messages, and secrets | Catches common mistakes before a push; GitHub Actions repeats the important checks |
| `gitleaks` | Secret scanning | Detects credentials and secret-like material in the repository history and changes |
| `pip-audit` | Python dependency vulnerability audit | Flags known vulnerable installed packages |
| `Sphinx`, `MyST`, and `sphinxcontrib-mermaid` | HTML documentation and Markdown/Mermaid rendering | Keeps guidance in version control, makes references strict, and shows data/control flows in the docs site |
| Pydantic AI | Conditional policy for future platform agents | It is selected only when agents exist; the current platform package does not install an agent framework |

The manifest and tool list describe the intended project profile. Not every
profile is installed or enforced by a platform command today. See the
[manifest and integration guide](../getting-started/using-the-platform.md)
before adopting the checks in another repository.
