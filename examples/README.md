# Copyable application inputs

`research-request.json` is the offline API/CLI workflow request. Use bundled
fixture mode; the hostname is synthetic. `document-analysis.json` supplies a
normalized document to the shared pure extraction skill.
`snapshot-comparison.json` demonstrates added/removed/changed source hashes.
`schedule.json` is disabled until an operator explicitly enables manual ticks.
No example contains credentials or private content.

Run `agentctl analyze examples/document-analysis.json` and
`agentctl compare examples/snapshot-comparison.json`. Workflow, config and
schedule tests validate the corresponding typed contracts.
[Parent guide](../README.md).
