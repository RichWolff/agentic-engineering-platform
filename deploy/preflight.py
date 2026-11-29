"""Inspect and back up the owned local SQLite volume before migrations."""

import argparse
from contextlib import closing
import json
from pathlib import Path
import sqlite3
from uuid import uuid4

from alembic.config import Config
from alembic.script import ScriptDirectory

from app.persistence import repository
from app.persistence.repository import HEAD_REVISION, RunRepository
from deploy.local import DeploymentError


def _database(state_root: Path) -> Path:
    if not state_root.is_absolute() or state_root.resolve() != state_root:
        raise DeploymentError("invalid_config")
    path = state_root / "research" / "state.sqlite3"
    if path.resolve() != path:
        raise DeploymentError("invalid_config")
    return path


def check_state(state_root: Path) -> dict[str, object]:
    """Inspect current/target revisions without migrating or creating a database."""
    path = _database(state_root)
    config = Config()
    config.set_main_option(
        "script_location", str(Path(repository.__file__).parent / "migrations")
    )
    scripts = ScriptDirectory.from_config(config)
    if scripts.get_heads() != [HEAD_REVISION]:
        raise DeploymentError("incompatible_schema")
    revision: str | None = None
    if path.exists():
        with closing(
            sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)
        ) as connection:
            tables = {
                row[0]
                for row in connection.execute(
                    "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"
                )
            }
            if "alembic_version" not in tables and tables:
                raise DeploymentError("incompatible_schema")
            if "alembic_version" in tables:
                rows = connection.execute(
                    "SELECT version_num FROM alembic_version"
                ).fetchall()
                if len(rows) != 1:
                    raise DeploymentError("incompatible_schema")
                revision = rows[0][0]
    try:
        if revision is not None:
            list(scripts.walk_revisions(base=revision, head=HEAD_REVISION))
            if scripts.get_revision(revision) is None:
                raise DeploymentError("incompatible_schema")
    except Exception:
        raise DeploymentError("incompatible_schema") from None
    return {"revision": revision, "expected": HEAD_REVISION, "compatible": True}


def backup_state(state_root: Path, backup_root: Path) -> str | None:
    """Create a consistent UUID-named SQLite backup; never restore automatically."""
    check_state(state_root)
    path = _database(state_root)
    if not path.exists():
        return None
    if not backup_root.is_absolute() or backup_root.resolve() != backup_root:
        raise DeploymentError("invalid_config")
    backup_root.mkdir(mode=0o700, parents=True, exist_ok=True)
    name = uuid4().hex + ".sqlite3"
    with (
        closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as source,
        closing(sqlite3.connect(backup_root / name)) as destination,
    ):
        source.backup(destination)
    return name


def migrate_state(state_root: Path) -> dict[str, object]:
    """Apply packaged forward migrations only after compatibility preflight."""
    check_state(state_root)
    target = RunRepository("sqlite+pysqlite:///" + str(_database(state_root)))
    try:
        target.migrate()
        if not target.is_ready():
            raise DeploymentError("storage_unavailable")
        return check_state(state_root)
    finally:
        target.close()


def main() -> int:
    """Expose fixed owned-volume operations for the digest deployment controller."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=["schema", "check", "backup", "migrate"])
    parser.add_argument("--state-root", type=Path, default=Path("/var/lib/agent"))
    parser.add_argument(
        "--backup-root", type=Path, default=Path("/var/lib/agent-backups")
    )
    args = parser.parse_args()
    try:
        if args.operation == "schema":
            result: dict[str, object] = {"expected": HEAD_REVISION}
        elif args.operation == "check":
            result = check_state(args.state_root)
        elif args.operation == "backup":
            result = {"backup": backup_state(args.state_root, args.backup_root)}
        else:
            result = migrate_state(args.state_root)
        print(json.dumps(result))
        return 0
    except DeploymentError as error:
        print(json.dumps({"error": error.code}))
        return 2
    except Exception:
        print(json.dumps({"error": "storage_unavailable"}))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
