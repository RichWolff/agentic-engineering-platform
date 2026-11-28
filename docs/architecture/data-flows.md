# Repository architecture: from change to consumer

This page maps the repository's intended change path for contributors. Start at
the [developer setup guide](../getting-started/developing-the-platform.md) to
clone the repo and run its checks. The diagrams show how a candidate moves
through assigned scope, CI evidence, independent review, and eventual consumer
use. They describe the process; several steps are manual today.

## Change path and release boundary

CI checks, strict docs, and the package build run today. The current workflow
does not publish a package or GitHub release automatically. Scope assignments,
independent approval, and release publication still need the documented human
process; see [agent boundaries](agent-boundaries.md) and
[CI and toolchain](ci-and-toolchain.md) for what is checked and what is manual.

```{mermaid}
:zoom:

flowchart TB
accTitle: A platform change moves from contribution through evidence and release
accDescr: CI checks the commit and produces evidence for human review before a versioned release reaches a consumer repository.

  subgraph scope["1. Scope the change"]
    direction LR
    author((Contributor))
    assignment[Task and allowed paths]
    author -->|task + baseline SHA| assignment
  end

  subgraph work["2. Prepare a candidate"]
    direction LR
    candidate([Agent on feature branch])
    commit[(Candidate commit SHA)]
    candidate -->|scoped diff| commit
  end

  subgraph verify["3. Build evidence"]
    direction LR
    checks([CI checks])
    evidence[(Results for same SHA)]
    checks -->|status + logs| evidence
  end

  subgraph release["4. Approve and deliver"]
    direction LR
    reviewer((Independent reviewer))
    version[(Manually authorized release)]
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

## Consumer feedback path

A consumer records the practices it wants, wires relevant tools into its own
CI, and reviews results for its commit. Repeated gaps become a platform issue,
regression test, or documented improvement. Updated guidance can then return
to consumers in a later authorized release.

```{mermaid}
:zoom:

flowchart TB
accTitle: A project team applies platform patterns and feeds gaps back
accDescr: A project selects profiles, runs matching checks, reviews results, and reports gaps for future platform improvements.

  subgraph choose["1. Choose controls"]
    direction LR
    team((Project team))
    manifest[Selected profiles]
    team -->|project needs| manifest
  end

  subgraph apply["2. Apply in the project"]
    direction LR
    repo[(Project repository)]
    checks([Selected CI checks])
    evidence[(Results for commit SHA)]
    repo -->|source + manifest| checks
    checks -->|findings + evidence| evidence
  end

  subgraph improve["3. Feed improvements back"]
    direction LR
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
