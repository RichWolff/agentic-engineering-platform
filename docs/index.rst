Agentic Project Scaffold
========================

A Python 3.14 FastAPI project template for agent-assisted development.
Create a repository from this scaffold, sync its lockfile, and run a typed
health API. Coding agents and users share folder guides, an ontology, and
clear review responsibilities.

.. grid:: 1 1 2 2
   :gutter: 3

   .. grid-item-card:: Start a project
      :link: getting-started/create-project
      :link-type: doc

      Create a repository, run the service, and verify your first request.

   .. grid-item-card:: Find the right folder
      :link: folder-guides/root
      :link-type: doc

      Explore the root tree and the canonical guide in every maintained folder.

   .. grid-item-card:: Understand the components
      :link: architecture/ontology
      :link-type: doc

      Distinguish development agents, application agents, tools, and workflows.

   .. grid-item-card:: Operate the service
      :link: operations
      :link-type: doc

      Start, probe, troubleshoot, stop, and roll back a running service.

The health API runs without model keys. Task contracts, a reusable development
skill, offline handoff evaluations, optional provider setup, and external history/artifact adapters
are ready to extend. No application agent runs yet. Instructions do not sandbox
development agents. Adapt the supplied folders and CI to your project;
there are no custom scaffold or documentation-layout checks before shipping.

.. toctree::
   :maxdepth: 1
   :caption: Start here

   getting-started/create-project
   getting-started/development
   foundations
   operations
   folder-guides/index

.. toctree::
   :maxdepth: 1
   :caption: Architecture

   architecture/ontology
   architecture/data-flows
   architecture/agent-boundaries
   architecture/ci-and-toolchain
   architecture/patterns
   reference/api
   reference/handoff-rubric

.. toctree::
   :maxdepth: 1
   :caption: Governance and adoption

   getting-started/customization
   security
   governance/engineering-policy
   governance/repository-setup
   governance/assignments
   governance/documentation-standards
   hosting
   architecture/decisions/0001-scaffold-foundations

.. toctree::
   :maxdepth: 1
   :caption: Application decisions

   architecture/decisions/0002-application-layout-and-packaging
   architecture/decisions/0003-bounded-reference-orchestration
   architecture/decisions/0004-operational-state-and-external-storage
   architecture/decisions/0005-untrusted-transports-and-capabilities
   architecture/decisions/0006-disposable-container-delivery
   architecture/decisions/0007-shared-engineering-and-generated-docs
   architecture/decisions/0008-generated-project-lifecycle
