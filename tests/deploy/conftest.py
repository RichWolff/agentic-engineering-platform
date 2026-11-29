"""Own image fixtures for explicitly selected disposable container tests."""

from collections.abc import Iterator
import json
import os
import re
from pathlib import Path
import subprocess
from uuid import uuid4

import pytest

ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture(scope="module")
def owned_image() -> Iterator[tuple[str, str]]:
    """Build a uniquely labelled local image and remove only its owned test tag."""
    owner = "agent-platform-test-" + uuid4().hex[:12]
    tag = owner + ":test"
    supplied = os.environ.get("AGENT_TEST_IMAGE")
    try:
        if supplied is not None:
            assert re.fullmatch(r"sha256:[a-f0-9]{64}", supplied)
            existing = subprocess.run(
                ["docker", "image", "inspect", tag], capture_output=True
            )
            assert existing.returncode != 0
            subprocess.run(
                ["docker", "tag", supplied, tag], check=True, capture_output=True
            )
            yield supplied, tag
            return
        result = subprocess.run(
            [
                "docker",
                "build",
                "--label",
                "agent-template.test=" + owner,
                "-t",
                tag,
                ".",
            ],
            cwd=ROOT,
            capture_output=True,
            text=True,
            timeout=300,
        )
        assert result.returncode == 0, result.stderr
        digest = subprocess.check_output(
            ["docker", "image", "inspect", tag, "--format", "{{.Id}}"], text=True
        ).strip()
        yield digest, tag
    finally:
        result = subprocess.run(
            ["docker", "image", "inspect", tag, "--format", "{{json .Config.Labels}}"],
            capture_output=True,
            text=True,
        )
        if not result.returncode and (
            json.loads(result.stdout).get("agent-template.test") == owner
            or supplied is not None
            and subprocess.check_output(
                ["docker", "image", "inspect", tag, "--format", "{{.Id}}"], text=True
            ).strip()
            == supplied
        ):
            subprocess.run(
                ["docker", "image", "rm", tag], capture_output=True, text=True
            )
