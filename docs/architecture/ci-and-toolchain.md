# CI pipeline and the tools behind it

The CI pipeline asks five different questions about the same candidate commit:
is the code clean and typed, do tests pass, are security checks clean, do the
docs build, and can the package be built and imported? The `quality-gate`
aggregates those results. A passing gate is evidence for review; it does not
replace an independent reviewer or automatically configure branch protection.

## Candidate commit through CI

```{mermaid}
:zoom:

flowchart TB
accTitle: One candidate SHA flows through five checks and an aggregate gate
accDescr: The same pull request commit is checked by quality, tests, security, docs, and package jobs; the aggregate gate passes only if every job succeeds, after which a reviewer decides whether to integrate it.

  subgraph candidate["1. Candidate"]
    sha[(Pull request commit SHA)]
  end

  subgraph checks["2. Parallel CI jobs"]
    direction TB
    quality([Quality])
    tests([Tests])
    security([Security])
    docs([Docs])
    package([Package])
    gate{All five jobs pass?}
    quality -->|result| gate
    tests -->|result| gate
    security -->|result| gate
    docs -->|result| gate
    package -->|result| gate
  end

  subgraph decision["3. Gate and decision"]
    direction TB
    review((Independent human review))
    integrate[(Merge to main)]
    review -->|approval + repository rules| integrate
  end

  candidate -->|same source revision| checks
  checks -->|green quality-gate| decision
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

## What gets installed with the package

These are the package's declared runtime dependencies. They are added to a
consumer when it installs the platform from Git:

| Dependency | Why it is here | Current limitation |
| --- | --- | --- |
| `pydantic` | Rejects missing or unexpected fields and freezes validated governance records | Validates supplied records; it does not enforce Git or CI policy |
| `PyYAML` | Reads YAML-backed governance records; the repo's tests load and validate the bootstrap exception registry | The package itself does not load consumer `.engineering/project.yaml` yet, so this runtime dependency is a candidate for cleanup |

## What contributors and CI use

These tools belong to this repository's development and CI setup. Installing
the package in a consumer project does **not** install them:

| Tool | Where it runs | Why it is used |
| --- | --- | --- |
| `uv` | Developer machine and GitHub Actions | Installs Python, syncs the committed lockfile, and builds distributions reproducibly |
| `hatchling` | Package build | Builds from the `src/` layout without including unrelated repository files |
| `ruff`, `black`, `mypy` | Local hooks and quality job | Lint, format, and strictly type-check the Python package |
| `pytest` and `pytest-cov` | Unit-test job | Exercise accepted and rejected contracts; CI requires 80% coverage |
| `pre-commit` | Developer machine | Runs pinned Python, YAML/TOML, whitespace, commit-message, and secret checks before handoff |
| `gitleaks` | Local hook and CI security job | Detects committed credentials and secret-like material |
| `pip-audit` | CI security job | Reports known vulnerabilities in installed Python dependencies |
| `Sphinx`, `MyST`, `sphinxcontrib-mermaid` | Docs job and Pages build | Build strict HTML docs from reStructuredText/Markdown and display Mermaid data flows |
| PyData Sphinx Theme | Docs job and Pages build | Provide responsive navigation, keyboard search, and page-level table of contents; used by the pandas and NumPy docs |
| Sphinx Design | Docs job and Pages build | Provide responsive task cards on the docs landing page without a custom HTML layout |
| Pydantic AI | Not installed today | The manifest selects it only if platform agents are introduced; no agent runtime is included in this release |

The manifest and tool list describe the intended project profile. Not every
profile is installed or enforced by a platform command today. See the
[manifest and integration guide](../getting-started/using-the-platform.md)
before adopting the checks in another repository.
