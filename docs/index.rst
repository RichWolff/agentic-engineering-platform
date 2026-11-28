Agentic Engineering Platform
============================

A Python governance-contract library and engineering repo blueprint for teams
building software with coding agents. This repository applies its own policies
as **consumer zero**.

What it does today
------------------

- Provides strict Pydantic models for bootstrap exceptions, governance changes,
  check results, and release evidence.
- Documents a bounded change process: task, baseline SHA, assigned paths,
  checks, independent review, and recorded evidence.
- Provides CI, security, documentation, and package-build examples that teams
  can adapt to their own repositories.

**Important boundary:** installing the package gives you data contracts. It
does not run or sandbox agents, enforce allowed file paths, resolve the sample
project manifest, or configure your CI. Those controls still require project
instructions, manual review, and wiring the checks into your own workflow.

Choose your next step
---------------------

.. grid:: 1 1 2 2
   :gutter: 3

   .. grid-item-card:: Adopt the platform
      :link: getting-started/using-the-platform
      :link-type: doc

      Install the package, validate your first governance record, and wire
      checks into a consumer project's CI.

   .. grid-item-card:: Understand the patterns
      :link: architecture/patterns
      :link-type: doc

      See practical patterns for scoped changes, evidence, documentation,
      and project-level adoption.

   .. grid-item-card:: Work on this repository
      :link: getting-started/developing-the-platform
      :link-type: doc

      Set up the checkout, run its checks, and find the code and policy files
      for a change.

   .. grid-item-card:: Inspect the controls
      :link: architecture/agent-boundaries
      :link-type: doc

      Follow an assigned change through agent work, CI, human path review,
      approval, and integration.

Repository map
--------------

- ``src/agentic_engineering_platform/`` — governance contract models.
- ``.engineering/`` — this repo's profile manifest and bootstrap exceptions.
- ``.github/workflows/`` — CI quality, test, docs, security, and package jobs.
- ``tests/`` — contract validation and rejection cases.
- ``docs/`` — integration guidance, architecture, patterns, and API reference.

Current limits
--------------

Agent path leases, an execution sandbox, profile resolution, automatic
approval records, consumer compatibility checks, and package publication are
not implemented. CI builds and checks this repository's package; it does not
publish a package or GitHub Release automatically. Read the
:doc:`governance/bootstrap` page for the manual controls and tracked exceptions.

.. toctree::
   :maxdepth: 2
   :caption: Start here

   getting-started/using-the-platform
   getting-started/developing-the-platform
   getting-started/consumer-repositories

.. toctree::
   :maxdepth: 2
   :caption: How the platform works

   architecture/agent-boundaries
   architecture/ci-and-toolchain
   architecture/data-flows
   architecture/patterns

.. toctree::
   :maxdepth: 2
   :caption: Governance and reference

   governance/constitution
   governance/bootstrap
   governance/assignments
   governance/documentation-standards
   reference/api
   hosting
   architecture/decisions/0001-bootstrap-toolchain
   architecture/decisions/0002-documentation-storytelling
