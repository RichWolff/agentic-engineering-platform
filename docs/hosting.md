# Publish the documentation

The existing GitHub Pages workflow builds Sphinx on Python 3.14, checks the
rendered site, and publishes its HTML. Enable Pages with **GitHub Actions** as
the source in each repository; configure its environment permissions. The site
is public only when the repository's Pages settings permit it.

Read the Docs uses `.readthedocs.yaml` to install uv, sync the locked docs
and runtime groups, and build the same Sphinx project. Import the new repository
in Read the Docs and enable the desired versions. This is an external setup
step, not a consequence of copying files. The docs config uses GITHUB_REPOSITORY
when present; update its fallback repository identity for a copied project.

Folder guides are generated include wrappers around each maintained README.
Edit the original README, not the ignored docs/folder-guides build sources.
For local inspection, build Sphinx and serve `docs/_build/html` with
`uv run python -m http.server 8765 --directory docs/_build/html`.
