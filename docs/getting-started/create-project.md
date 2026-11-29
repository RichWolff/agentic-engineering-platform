# Create a project from the scaffold

Use GitHub's **Use this template → Create a new repository**. The repository
administrator must enable the template setting first. Or use the local initializer from a trusted template checkout:

```sh
uv run agentctl init ../my-agent --name my-agent --template .
cd ../my-agent
uv sync --locked --all-groups
make verify
```

It refuses overwrites and resets assignment history. Do not add the template
repo as a dependency.
Do not copy historical assignments or approval claims into your new project.

1. Set your project name and repository identity in the project metadata,
   engineering manifest, docs title, README, and security contact. Source links
   derive from GITHUB_REPOSITORY or GitHub git origin; with neither, repository
   controls are omitted instead of linking to the template. Read
   [the security policy](../security.md); enable private vulnerability reporting
   and define the new project's reporting channel. Keep the generic `app` Python
   module name unless you deliberately migrate it.
2. Replace `.github/CODEOWNERS` placeholders with actual maintainers. Enable
   branch protection for main, independent review, stale approval dismissal,
   and the aggregate `quality-gate` required check. Template copies do not
   configure GitHub repository settings.
3. Install Python 3.14 and uv, then run `uv sync --locked --all-groups`.
4. Run `uv run uvicorn app.main:app --reload --port 8767`. Open `http://127.0.0.1:8767/docs`
   and request `http://127.0.0.1:8767/health`; expect `{"status":"ok"}`.
5. Read the root tree, [folder guides](../folder-guides/index),
   [ontology](../architecture/ontology.md), and role briefs before your first change.
6. Run the [complete offline research example](../application/quickstart.md),
   then explore [tasks, skills, and evaluations](../foundations.md). Keep models/history
   disabled until needed; a user must choose an external history location.
7. Run the [contributor checks](development.md), then hand off the
   [application ops guide](../application/operations.md). No model keys, database, or account setup is needed.

The folder layout and supplied CI are editable examples. Add or remove
components as the project grows; no scaffold-conformance scripts run before
shipping. Start with the service and opt into model/memory/artifact configuration
when a workflow needs those dependencies.

For docs publication, see [hosting](../hosting.md). Python 3.13 and older are
unsupported; install 3.14 rather than bypassing the interpreter requirement.

If your browser runs on a different computer from Uvicorn, follow the
[remote access instructions](../operations.md).
Localhost always refers to the computer running that browser.


## Reset and maintain your project

Replace this template's active assignments and candidate review status with your
own records; do not inherit another project's approvals. The task templates and
explicitly synthetic eval cases can remain as examples. Set your own Python
project name, service title, maintainer contacts, and publishing target. No
installation of a governance package or profile installer is involved.

To adopt later improvements, review the source diff and copy selected changes
on a branch. Run the locked checks and review operational/schema compatibility.
Rollback means reverting those commits, restoring the lockfile, and repeating
the health check; external history and backups require their own retention plan.
Git history and tags remain unchanged.
