"""Preview or apply retention to the explicitly configured external history."""

import argparse
import json
from pathlib import Path

from app.config.history import HistorySettings
from app.memory.store import HistoryStore


def main() -> None:
    """Purge only the selected project, with a dry run as the default."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["purge"])
    parser.add_argument("--apply", action="store_true", help="delete expired records")
    arguments = parser.parse_args()
    settings = HistorySettings()
    history = HistoryStore(
        settings, repository_root=Path(__file__).resolve().parents[2]
    )
    ids = history.purge(apply=arguments.apply)
    print(
        json.dumps(
            {
                "enabled": settings.enabled,
                "applied": arguments.apply,
                "expired_ids": [str(identifier) for identifier in ids],
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
