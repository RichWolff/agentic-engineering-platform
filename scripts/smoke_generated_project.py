"""Bootstrap and exercise an owned downstream project, never validate repo layout."""

import argparse
from collections.abc import Callable
import json
from pathlib import Path
import subprocess
import tempfile

from app.scaffold import initialize_project


def _run(command: list[str], cwd: Path) -> None:
    subprocess.run(command, cwd=cwd, check=True)


def verify_generated_project(
    template: Path,
    destination: Path,
    *,
    run: Callable[[list[str], Path], None] = _run,
    container: bool = False,
) -> dict[str, str]:
    """Create a new project and stop on the first failed real verification command.

    Keep the owned checkout for diagnosis. Temporary demo state is outside it and
    deleted when this smoke finishes; user destinations are never overwritten.
    """
    project = initialize_project(template, destination, "generated-agent")
    with tempfile.TemporaryDirectory(prefix="generated-agent-state-") as state:
        commands = [
            ["uv", "sync", "--locked", "--all-groups"],
            ["make", "verify"],
            ["uv", "build"],
            [
                "uv",
                "run",
                "agentctl",
                "workflow",
                "run",
                "--fixture",
                "--state-root",
                state,
                "--seed",
                "https://fixture.example/",
                "--objective",
                "Find refund period",
            ],
        ]
        if container:
            commands.append(["uv", "run", "pytest", "-m", "container", "--no-cov"])
        for command in commands:
            run(command, project)
    return {
        "status": "passed",
        "project": str(project),
        "container": "passed" if container else "not_requested",
    }


def main() -> None:
    """Use a disposable destination unless the operator chooses a new path."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--template", type=Path, default=Path(__file__).resolve().parents[1]
    )
    parser.add_argument("--destination", type=Path)
    parser.add_argument("--container", action="store_true")
    arguments = parser.parse_args()
    if arguments.destination:
        result = verify_generated_project(
            arguments.template, arguments.destination, container=arguments.container
        )
    else:
        with tempfile.TemporaryDirectory(prefix="generated-agent-smoke-") as workspace:
            result = verify_generated_project(
                arguments.template,
                Path(workspace) / "project",
                container=arguments.container,
            )
    print(json.dumps(result))


if __name__ == "__main__":
    main()
