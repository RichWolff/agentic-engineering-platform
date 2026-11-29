Agentic Project Scaffold
========================

Build an owned Python 3.14+ agent application with typed HTTP and CLI entry
points, a working cited-research workflow, explicit external state, and
Pydantic AI tools. Start offline without model credentials; extend the example
using the same tests, docs and CI.

.. grid:: 1 1 2 2
   :gutter: 3

   .. grid-item-card:: Run an offline example
      :link: application/quickstart
      :link-type: doc

      Produce a cited report without credentials, then create your project.

   .. grid-item-card:: Find the right folder
      :link: folder-guides/root
      :link-type: doc

      Explore the root tree and the canonical guide in every maintained folder.

   .. grid-item-card:: Understand the components
      :link: architecture/ontology
      :link-type: doc

      Distinguish development agents, application agents, tools, and workflows.

   .. grid-item-card:: Operate the service
      :link: application/operations
      :link-type: doc

      Start, probe, troubleshoot, stop, and roll back a running service.

The reference workflow retrieves bundled pages, invokes a registered SDK tool,
verifies source quotes and saves a cited artifact. Live models and MCP tools
require explicit configuration and approval. This is source to adapt: no
scaffold-layout shipping checks, automatic memory recall or production access
perimeter are installed. Instructions do not sandbox coding agents.

.. toctree::
   :maxdepth: 1
   :caption: Build and operate

   application/quickstart
   application/configuration
   application/extensions
   application/security
   application/operations
   application/upgrades
   generated/index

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
