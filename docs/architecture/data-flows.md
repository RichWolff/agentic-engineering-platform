# From a code change to evidence another team can use

The platform's goal is to make an engineering change reviewable from its
commit through its release. A developer contributes code, policy, and docs.
CI checks that exact source. A reviewer can see the results before deciding
whether to approve it. A release carries the package, documentation, and
evidence that consumers need.

## How a platform change earns trust

This is the intended end-to-end flow. CI checks, strict docs, and the package
build run today. The current workflow does not publish a package or GitHub
release automatically. Scope assignments, independent approval records, and
release publication still need the documented human process; see the
[agent boundary](agent-boundaries.md) and
[CI and toolchain](ci-and-toolchain.md) pages for current enforcement.

```{mermaid}
:zoom:

accTitle: A platform change moves from contribution through evidence and release
accDescr: CI checks the commit and produces evidence for human review before a versioned release reaches a consumer repository.

flowchart TD
  author((Contributor))
  source[(Git source)]
  checks([CI checks])
  evidence[(Results for commit SHA)]
  reviewer((Human reviewer))
  release[(Authorized versioned release)]
  consumer((Consumer repo))

  author -->|code, policy, docs| source
  source -->|commit SHA and lockfile| checks
  checks -->|test, docs, security results| evidence
  evidence -->|review evidence for same SHA| reviewer
  reviewer -->|approval and release authorization| release
  release -->|package, docs, policies| consumer
```

The SHA ties code, checks, and review together. A green CI run shows that the
configured checks passed; it does not replace human approval or prove that
capabilities not yet implemented were exercised.

## How a consumer project uses the platform

A consuming team chooses relevant profiles in its project manifest and applies
the matching tools in its own repository. Checks return results to the team.
Repeated gaps become a platform issue, regression test, or documented
improvement; a later release can then carry that improvement back to consumers.

```{mermaid}
:zoom:

accTitle: A project team applies platform patterns and feeds gaps back
accDescr: A project selects profiles, runs matching checks, reviews results, and reports gaps for future platform improvements.

flowchart TD
  team((Project team))
  repo[(Source and project manifest)]
  checks([Profile checks])
  results[(Test, security, docs results)]
  feedback[(Gaps and improvement requests)]
  release[(Platform release)]

  team -->|code and selected profiles| repo
  repo -->|source and configuration| checks
  checks -->|findings and passing evidence| results
  results -->|reviewed gaps| feedback
  feedback -->|regression and policy updates| release
  release -->|updated contracts and guidance| repo
```

The feedback loop is a required design direction. Consumers currently need to
record and report those gaps manually because platform-wide feedback and
compliance tooling is not yet available.
