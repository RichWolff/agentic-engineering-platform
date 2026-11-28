Agentic Engineering Platform
============================

Engineering work should leave evidence
---------------------------------------

A useful engineering standard does more than tell a team what to do. It makes
the work understandable, checks important promises, and leaves evidence that
another person can review.

This repository is building that path for agent-assisted software projects.
It is also the platform's first consumer: its own code, policies, and releases
follow the standards it distributes.

The platform is a Python package of validated governance contracts plus
reusable policies and engineering patterns. Add it to a project, select the
practices that fit, and wire those checks into that project's CI. The package
does not yet install profiles or enforce the manifest automatically.

Its central constraint is that an agent receives a task, baseline SHA, and
allowed paths, then hands off a candidate for CI and independent human review.
Today those scope and approval rules are instructions and manual records;
there is no agent sandbox or automatic path lease yet. Learn about the
`agent change boundary <architecture/agent-boundaries.html>`_ and the
`CI pipeline and tool choices <architecture/ci-and-toolchain.html>`_.

**New here?** Follow the `project integration guide
<getting-started/using-the-platform.html>`_ for installation, a starter
manifest, CI checks, and contract examples. Browse the `engineering patterns
<architecture/patterns.html>`_ for reusable ways to apply it.

Start with the story of a change, then follow the links to the details:

.. toctree::
   :maxdepth: 2
   :caption: Understand the platform

   architecture/data-flows
   architecture/agent-boundaries
   architecture/ci-and-toolchain
   getting-started/using-the-platform
   architecture/patterns
   governance/documentation-standards
   getting-started/consumer-repositories

.. toctree::
   :maxdepth: 2
   :caption: Governance and operations

   governance/constitution
   governance/bootstrap
   governance/assignments
   hosting
   architecture/decisions/0001-bootstrap-toolchain
   architecture/decisions/0002-documentation-storytelling

What works today
----------------

The bootstrap release includes a Python package with Pydantic governance
contracts, a locked Python toolchain, GitHub Actions quality and security
checks, strict Sphinx builds, and wheel build/import validation. The CI
workflow does not publish packages or create GitHub releases automatically.

Ownership leases, automated lifecycle operations, full adversarial governance,
independent consumer validation, and upgrade validation are still being built.
The documentation and release evidence call out those limits rather than
presenting the target flow as finished automation.

API reference
-------------

.. automodule:: agentic_engineering_platform.governance
   :members:
