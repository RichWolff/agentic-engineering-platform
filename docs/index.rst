Agentic Project Scaffold
========================

A Python 3.14 FastAPI project template for agent-assisted development.
Create a repository from this scaffold, sync its lockfile, and run a typed
health API. Coding agents and users share folder guides, an ontology, and
clear review responsibilities.

.. grid:: 1 1 2 2
   :gutter: 3

   .. grid-item-card:: Start a project
      :link: getting-started/using-the-platform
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

Today only the health API executes. Application agents, tools, and workflows
are extension points. Instructions do not sandbox development agents.

.. toctree::
   :maxdepth: 1
   :caption: Start here

   getting-started/using-the-platform
   getting-started/developing-the-platform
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

.. toctree::
   :maxdepth: 1
   :caption: Governance and adoption

   getting-started/consumer-repositories
   security
   governance/constitution
   governance/bootstrap
   governance/assignments
   governance/documentation-standards
   migration
   hosting
   architecture/decisions/0003-fastapi-scaffold

.. toctree::
   :maxdepth: 1
   :caption: Historical decisions

   architecture/decisions/0001-bootstrap-toolchain
   architecture/decisions/0002-documentation-storytelling
