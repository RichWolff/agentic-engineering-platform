# Adopt and customize the template

Follow [create a project](create-project.md). This scaffold supplies source,
CI, instructions, and documentation; it is not an installable engineering tool.
Keep folder READMEs current as you add components. Select practices appropriate
to the actual project rather than promising unimplemented automation.

The first service is a typed health API. Add runtime agents, tools, and workflows
using the ontology and their individual guides. Define your deployment target,
security/access model, data ownership, and failure behavior before exposing
new capabilities. The starter does not provide authentication or a production
network perimeter.


Begin with [a bounded task and skill](../foundations.md), then extend the rubric
with representative failure cases. The optional provider factory supplies a
composition point when an actual LLM feature is needed. Keep external history
user-selected; do not add a repo-local data folder for private runtime state.
