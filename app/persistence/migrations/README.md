# Packaged operational migrations

Alembic env.py runs revisions using the explicitly provided SQLAlchemy connection.
RunRepository.migrate owns the transaction and calls this directory from installed
application resources, so migration does not depend on the source working directory.

versions/ contains immutable revisions. 0001 creates operational runs/steps;
0002 adds artifact-reference metadata while retaining prior run data. Neither
revision touches completed-run JSON history or external artifacts.

Run the fresh/prior-schema tests under tests/persistence before changing migrations.
Use repository readiness to detect unknown/missing revisions. An unknown database
revision fails migration and must be investigated rather than stamped as current.

[Parent guide](../README.md) · [Revisions](versions/README.md)
