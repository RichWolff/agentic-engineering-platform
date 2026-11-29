"""Initialize an independently owned application from a trusted source template."""

from pathlib import Path
import re
import shutil
import subprocess
import tempfile


def initialize_project(template: Path, destination: Path, project_name: str) -> Path:
    """Copy maintained source, reset identity/history, and create a new local Git repo.

    Existing destinations, unsafe names, and symlinked source files are rejected.
    Secrets/ignored outputs are not copied. No remote settings or publishing occur.
    """
    if not re.fullmatch(r"[a-z][a-z0-9-]{1,63}", project_name):
        raise ValueError("project name must be a lowercase slug of 2 to 64 characters")
    template = template.resolve()
    destination = destination.absolute()
    if destination.exists() or destination.is_symlink():
        raise ValueError("destination already exists")
    result = subprocess.run(
        ["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z"],
        cwd=template,
        capture_output=True,
        check=True,
    )
    files = [Path(name) for name in result.stdout.decode().split("\0") if name]
    files = [
        path
        for path in files
        if path.parts[0] not in {".planning", "planning"}
        and (template / path).is_file()
    ]
    if any(
        (template / path).is_symlink()
        or not (template / path).resolve().is_relative_to(template)
        for path in files
    ):
        raise ValueError("source contains symlinked or escaping files")
    destination.parent.mkdir(parents=True, exist_ok=True)
    staging = Path(tempfile.mkdtemp(prefix=".agent-template-", dir=destination.parent))
    try:
        for path in files:
            target = staging / path
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(template / path, target)
            if target.suffix in {
                ".md",
                ".toml",
                ".lock",
                ".yaml",
                ".yml",
                ".py",
                ".rst",
                ".json",
            }:
                content = target.read_text(encoding="utf-8")
                content = (
                    content.replace("agentic-project-scaffold", project_name)
                    .replace(
                        "Agentic Project Scaffold",
                        project_name.replace("-", " ").title(),
                    )
                    .replace("Agentic Scaffold", project_name.replace("-", " ").title())
                )
                target.write_text(content, encoding="utf-8")
        assignment = staging / "docs/governance/assignments.md"
        if assignment.parent.exists():
            assignment.write_text(
                "# Project assignments\n\nRecord this project's owners, scope, baseline, and review evidence here.\n"
            )
        subprocess.run(
            ["git", "init", "--quiet", "--initial-branch=main", str(staging)],
            check=True,
            capture_output=True,
        )
        staging.rename(destination)
    finally:
        if staging.exists():
            shutil.rmtree(staging)
    return destination
