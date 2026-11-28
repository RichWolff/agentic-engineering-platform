# How this platform constrains agent changes

The platform's purpose is to make agent-assisted changes reviewable and
bounded. An agent should receive a specific task, a baseline commit, and an
explicit set of paths it may change. The work proceeds on an isolated feature
branch and ends at an exact commit SHA that CI and a human reviewer can
evaluate.

## The allowed change path

```{mermaid}
:zoom:

flowchart TB
accTitle: Agent change path from assignment to independently reviewed merge
accDescr: A human records owner, baseline, allowed paths, and acceptance criteria; the agent proposes a scoped change; CI checks its commit; an independent human reviews before integration.

  subgraph authority["1. Set the authority"]
    direction LR
    request((Task request))
    assignment[(Owner + baseline SHA + paths)]
    request -->|expected outcome| assignment
  end

  subgraph change["2. Make a scoped change"]
    direction LR
    agent([Agent in feature worktree])
    diff[(Candidate diff + SHA)]
    agent -->|proposed edits| diff
  end

  subgraph check["3. Run CI"]
    direction LR
    ci([CI checks exact SHA])
    ci_results[(CI results)]
    ci -->|checks + logs| ci_results
  end

  subgraph decide["4. Human scope review and integration"]
    direction TB
    reviewer((Human reviewer))
    scope{Diff matches assigned paths?}
    approval{Approve change?}
    update[Stop. Update assignment before more edits]
    reviewer -->|manual path review| scope
    scope -->|yes| approval
    scope -->|no| update
    main[(Main branch)]
    approval -->|independent approval| main
  end

  authority -->|approved scope| change
  change -->|candidate SHA + diff| check
  check -->|CI results for candidate SHA| decide
  authority -->|assignment paths for comparison| decide
```

The policy limits an agent's **authorized change**, not its operating-system
permissions. Until an ownership lease service and an isolated execution
sandbox exist, the agent is expected to stay within its assignment and a human
reviewer must compare the final diff with that assignment. If a task needs
another path, stop and have the project manager update the assignment before
editing it.

## Rules that limit authority

- Work from a reviewed task on a short-lived `feature/<issue>-<summary>` branch.
- Record one owner, baseline SHA, allowed paths, acceptance criteria, and status
  in the assignment registry before work. The registry is currently manual.
- Keep overlapping work separate. Coordinate changes to shared policy,
  packaging, CI, contracts, or governance files through the project manager.
- Validate inputs and persisted records with strict Pydantic contracts. The
  contracts reject unknown fields; they do not grant a caller additional
  authority.
- Never let the author approve their own change. Mandatory governance,
  security, CI, ownership, and release policy changes need independent human
  review and a migration and rollback plan.
- Treat the exact commit SHA as the identity of the candidate. Do not claim
  checks, approval, or lifecycle transitions without evidence for that SHA.
- Keep temporary manual controls in the exception registry with an owner,
  compensating control, and expiration condition.

## What enforces the rules today

| Control | Current behavior | Boundary |
| --- | --- | --- |
| `AGENTS.md` and the constitution | Give repository agents and contributors mandatory task, scope, review, and evidence instructions | Instructions guide behavior; they are not a sandbox |
| Assignment registry | Records current owners and paths by hand | No automated lease or path validator yet |
| Pydantic contracts | Validate exception, governance-change, check-result, and release-evidence records | They validate data, not Git permissions or merge authority |
| `.github/CODEOWNERS` | Identifies sensitive governance paths and intended reviewers | It is advisory unless repository rules require its review |
| GitHub Actions | Runs CI on pushes to `main`, pull requests, and manual dispatch; the aggregate `quality-gate` fails if any required job fails | A workflow cannot itself require a merge block; repository branch rules must require the status check |
| Human review | Provides independent review against the changed paths and exact SHA | Required operationally; remote enforcement is tracked by `BOOT-001` |

The manifest records selected profiles but the package does not yet resolve
profiles or automatically enforce allowed paths. There is no agent runtime,
policy engine, ownership lease CLI, or automated approval registry in this
release. The manual steps are explicit bootstrap controls, not hidden
automation.

See [bootstrap exceptions](../governance/bootstrap.md) and the
[consumer integration guide](../getting-started/using-the-platform.md) for
adoption steps.
