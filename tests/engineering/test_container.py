"""Build/start a disposable application container and clean only owned resources."""

import json
from pathlib import Path
import subprocess
import time
from urllib.request import urlopen
from uuid import uuid4

import pytest

ROOT = Path(__file__).resolve().parents[2]


@pytest.mark.container
def test_non_root_container_has_liveness_and_readiness() -> None:
    """A real image runs as non-root and responds before owned cleanup."""
    owner = "agent-template-test-" + uuid4().hex[:12]
    image = owner + ":test"
    container = owner
    try:
        build = subprocess.run(
            [
                "docker",
                "build",
                "--label",
                "agent-template.test=" + owner,
                "-t",
                image,
                ".",
            ],
            cwd=ROOT,
            capture_output=True,
            text=True,
            timeout=240,
        )
        assert build.returncode == 0, build.stderr
        user = subprocess.check_output(
            ["docker", "image", "inspect", image, "--format", "{{.Config.User}}"],
            text=True,
        ).strip()
        assert user not in {"", "0", "root"}
        subprocess.run(
            [
                "docker",
                "run",
                "-d",
                "--name",
                container,
                "--label",
                "agent-template.test=" + owner,
                "-p",
                "127.0.0.1::8767",
                image,
            ],
            check=True,
            capture_output=True,
            text=True,
        )
        port = (
            subprocess.check_output(
                ["docker", "port", container, "8767/tcp"], text=True
            )
            .strip()
            .rsplit(":", 1)[1]
        )
        deadline = time.monotonic() + 40
        while True:
            try:
                with urlopen(
                    "http://127.0.0.1:" + port + "/ready", timeout=1
                ) as response:
                    assert json.load(response)["status"] == "ready"
                break
            except OSError:
                if time.monotonic() > deadline:
                    raise
                time.sleep(0.2)
        with urlopen("http://127.0.0.1:" + port + "/health", timeout=1) as response:
            assert json.load(response) == {"status": "ok"}
    finally:
        subprocess.run(["docker", "logs", container], capture_output=True, text=True)
        subprocess.run(
            ["docker", "rm", "-f", container], capture_output=True, text=True
        )
        subprocess.run(["docker", "image", "rm", image], capture_output=True, text=True)
