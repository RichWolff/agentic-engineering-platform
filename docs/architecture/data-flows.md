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

flowchart LR
  subgraph scope["1. Scope the change"]
    direction TB
    author((Contributor))
    assignment[Task and allowed paths]
    author -->|task + baseline SHA| assignment
  end

  subgraph work["2. Prepare a candidate"]
    direction TB
    candidate([Agent on feature branch])
    commit[(Candidate commit SHA)]
    candidate -->|scoped diff| commit
  end

  subgraph verify["3. Build evidence"]
    direction TB
    checks([CI checks])
    evidence[(Results for same SHA)]
    checks -->|status + logs| evidence
  end

  subgraph release["4. Approve and deliver"]
    direction TB
    reviewer((Independent reviewer))
    version[(Authorized release)]
    consumer((Consumer repo))
    reviewer -->|approval + authorization| version
    version -->|package + docs| consumer
  end

  scope -->|approved paths| work
  work -->|candidate SHA| verify
  verify -->|diff + results| release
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

flowchart LR
  subgraph choose["1. Choose controls"]
    direction TB
    team((Project team))
    manifest[Selected profiles]
    team -->|project needs| manifest
  end

  subgraph apply["2. Apply in the project"]
    direction TB
    repo[(Project repository)]
    checks([Selected CI checks])
    evidence[(Results for commit SHA)]
    repo -->|source + manifest| checks
    checks -->|findings + evidence| evidence
  end

  subgraph improve["3. Feed improvements back"]
    direction TB
    gaps[Reviewed gaps]
    platform[(Platform guidance + contracts)]
    team2((Project team))
    gaps -->|proposed regression| platform
    platform -->|versioned update| team2
  end

  choose -->|adopted profiles| apply
  apply -->|manual feedback today| improve
  improve -->|updated guidance| choose
```

The feedback loop is a required design direction. Consumers currently need to
record and report those gaps manually because platform-wide feedback and
compliance tooling is not yet available.
