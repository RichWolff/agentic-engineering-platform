# Schema revision history

0001_initial.py creates operational run and step tables.
0002_artifacts.py adds an empty artifact-reference collection to existing runs.

Upgrade tests populate the prior revision, upgrade, then verify preserved data.
Downgrade functions are explicit operator tools and can remove schema/data; the
application never calls them automatically or deletes external artifact content.

[Parent guide](../README.md)
