# Publish the documentation

Read the Docs and GitHub Pages both host documentation pages, but they are
separate services.

## Read the Docs

Read the Docs connects to GitHub and builds versioned Sphinx documentation
when commits or tags arrive. It hosts the generated pages at a
`<project>.readthedocs.io` URL and can report build status back to GitHub. To
connect a repository, sign in to Read the Docs with GitHub, install its GitHub
App for the repository, choose **Add project**, and select the repository.
This repo's `.readthedocs.yaml` installs the package with its `docs` extra and
builds `docs/conf.py` with warnings treated as errors.

This repository is public, so it can be imported into Read the Docs Community
without a Business subscription. After connecting GitHub, install the Read the
Docs Community GitHub App, choose **Add project**, and select
`agentic-engineering-platform`. Read the Docs will build the branch and tags
using this repository's `.readthedocs.yaml`. The hosted project URL will be
shown after import; the GitHub Pages preview remains available meanwhile.

## GitHub Pages for an employer-facing site

GitHub Pages is a separate host. This repo includes an enabled GitHub Pages
site and an Actions workflow that builds only the Sphinx HTML and deploys it.
The Pages site and source are both public now. Treat every document in the build
as public and keep secrets and internal-only material out of the Sphinx source.

The public URL is
<https://richwolff.github.io/agentic-engineering-platform/>. Pushes to `main`
rebuild the docs. The workflow deploys only the generated HTML, not the source
repository.

GitHub Pages is the live showcase path. Read the Docs remains configured for
versioned builds; import the public repository into Read the Docs Community to
publish that second documentation site.
