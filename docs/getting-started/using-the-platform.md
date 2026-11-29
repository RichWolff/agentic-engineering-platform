# Create a project from the scaffold

Use GitHub's **Use this template → Create a new repository**. The repository
administrator must enable the template setting first. If unavailable, copy the
repository contents into a new repository; do not add this repo as a dependency.
Do not copy historical assignments or approval claims into your new project.

1. Set your project name and repository identity in the project metadata,
   engineering manifest, docs config, README, and security contact. Read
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
6. Run the [contributor checks](developing-the-platform.md), then hand off the
   [ops guide](../operations.md). No model keys, database, or account setup is needed.

For docs publication, see [hosting](../hosting.md). Python 3.13 and older are
unsupported; install 3.14 rather than bypassing the interpreter requirement.

If your browser runs on a different computer from Uvicorn, follow the
[remote access instructions](../operations.md#browse-from-another-computer).
Localhost always refers to the computer running that browser.
