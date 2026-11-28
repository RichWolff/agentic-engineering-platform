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

This repository is private. Read the Docs Community requires a public source
repository; connecting this private repository directly requires Read the Docs
Business. Making the source repository public is a separate decision and is
not required to show the rendered documentation.

## GitHub Pages for an employer-facing site

GitHub Pages is a separate host. This repo includes an enabled GitHub Pages
site and an Actions workflow that builds only the Sphinx HTML and deploys it.
The repository source can remain private, while the published Pages site is
public. GitHub Pages supports private source repositories on GitHub Pro, Team,
and Enterprise plans. Treat every document in the build as public and keep
secrets and internal-only material out of the Sphinx source.

The public URL is
<https://richwolff.github.io/agentic-engineering-platform/>. Pushes to `main`
rebuild the docs. The workflow deploys only the generated HTML, not the source
repository.

GitHub Pages is the lower-friction showcase path while this source repository
stays private. Read the Docs remains configured for versioned builds if the
repository later becomes public or moves to Read the Docs Business.
