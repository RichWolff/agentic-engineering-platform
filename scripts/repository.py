"""Derive source links from the current checkout, never a template fallback."""

import os
from pathlib import Path
import re
import subprocess

IDENTITY = r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+"


def github_identity(environment: str | None, origin: str) -> str | None:
    """Prefer CI identity, then accept a GitHub HTTPS/SSH origin, or omit links."""
    if environment and re.fullmatch(IDENTITY, environment):
        return environment
    match = re.fullmatch(
        r"(?:https://github\.com/|git@github\.com:|ssh://git@github\.com/)("
        + IDENTITY
        + r")/?",
        origin.strip(),
    )
    if match:
        return match[1].removesuffix(".git")
    return None


def current_repository(root: Path) -> str | None:
    """Read origin without network access; a copied directory may have no Git."""
    result = subprocess.run(
        ["git", "config", "--get", "remote.origin.url"],
        cwd=root,
        capture_output=True,
        text=True,
        check=False,
    )
    return github_identity(os.environ.get("GITHUB_REPOSITORY"), result.stdout)
