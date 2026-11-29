"""Check the actual image's non-root writable state and configured-provider SDKs."""

import json
from pathlib import Path
import subprocess

import pytest


@pytest.mark.container
def test_image_has_owned_state_directories_and_optional_provider_support(
    owned_image: tuple[str, str],
) -> None:
    """A configured agent service can persist outside its application directory."""
    script = """import importlib.util,json,os,pathlib

def available(name):
    try: return importlib.util.find_spec(name) is not None
    except ModuleNotFoundError: return False
print(json.dumps({"uid":os.getuid(),"state":pathlib.Path("/var/lib/agent").is_dir(),"backup":pathlib.Path("/var/lib/agent-backups").is_dir(),"state_writable":os.access("/var/lib/agent",os.W_OK),"openai":available("openai"),"anthropic":available("anthropic"),"preflight":available("deploy.preflight")}))"""
    result = subprocess.run(
        [
            "docker",
            "run",
            "--rm",
            "--network",
            "none",
            "--pull",
            "never",
            owned_image[0],
            "python",
            "-c",
            script,
        ],
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert result.returncode == 0, result.stderr
    assert json.loads(result.stdout) == {
        "uid": 10001,
        "state": True,
        "backup": True,
        "state_writable": True,
        "openai": True,
        "anthropic": True,
        "preflight": True,
    }


@pytest.mark.container
def test_real_digest_deployment_failed_readiness_and_compatible_rollback(
    owned_image: tuple[str, str], tmp_path: Path
) -> None:
    """A real owned local rollout preserves volume data and recovers its prior digest."""
    from uuid import uuid4

    from deploy.local import (
        DeploymentError,
        DeploymentSpec,
        LocalDeployment,
        OWNER_LABEL,
    )

    project = "agent-qa-" + uuid4().hex[:12]
    deploy = LocalDeployment(control_root=tmp_path / "control", project=project)
    bad_tag = owned_image[1].replace(":test", ":bad")
    owner: str | None = None
    try:
        first = deploy.apply(DeploymentSpec(image=owned_image[0], fixture=True))
        owner = str(first.owner)
        assert first.image == owned_image[0] and first.port > 0
        content = """from http.server import BaseHTTPRequestHandler, HTTPServer
class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(503)
        self.end_headers()
    def log_message(self, *args): pass
HTTPServer(('0.0.0.0',8767), Handler).serve_forever()
"""
        context = tmp_path / "bad-image"
        context.mkdir()
        (context / "bad.py").write_text(content)
        (context / "Dockerfile").write_text(
            f"FROM {owned_image[1]}\nCOPY bad.py /opt/agent/bad.py\n"
            'CMD ["python", "/opt/agent/bad.py"]\n'
        )
        built = subprocess.run(
            [
                "docker",
                "build",
                "--label",
                OWNER_LABEL + "=" + owner,
                "-t",
                bad_tag,
                str(context),
            ],
            capture_output=True,
            text=True,
            timeout=90,
        )
        assert built.returncode == 0, built.stderr
        bad_digest = subprocess.check_output(
            ["docker", "image", "inspect", bad_tag, "--format", "{{.Id}}"], text=True
        ).strip()
        marker = subprocess.run(
            [
                "docker",
                "run",
                "--rm",
                "--network",
                "none",
                "--pull",
                "never",
                "--mount",
                f"type=volume,source={project}-state,target=/var/lib/agent",
                owned_image[0],
                "python",
                "-c",
                "from pathlib import Path; Path('/var/lib/agent/retained').write_text('owned-data')",
            ],
            capture_output=True,
            text=True,
            timeout=30,
        )
        assert marker.returncode == 0, marker.stderr
        with pytest.raises(DeploymentError, match="rolled_back"):
            deploy.apply(DeploymentSpec(image=bad_digest, fixture=True))
        recovered = deploy.status()
        assert recovered.image == first.image
        diagnostics = json.loads((deploy.directory / "failure.json").read_text())
        assert diagnostics["image"] == bad_digest
        assert diagnostics["backup"] is not None
        inspected = subprocess.run(
            [
                "docker",
                "run",
                "--rm",
                "--network",
                "none",
                "--pull",
                "never",
                "--mount",
                f"type=volume,source={project}-state,target=/var/lib/agent",
                "--mount",
                f"type=volume,source={project}-backups,target=/var/lib/agent-backups",
                owned_image[0],
                "python",
                "-c",
                "from pathlib import Path; assert Path('/var/lib/agent/retained').read_text()=='owned-data'; assert list(Path('/var/lib/agent-backups').glob('*.sqlite3'))",
            ],
            capture_output=True,
            text=True,
            timeout=30,
        )
        assert inspected.returncode == 0, inspected.stderr
        deploy.stop()
        for suffix in ["state", "backups"]:
            assert (
                subprocess.run(
                    ["docker", "volume", "inspect", project + "-" + suffix],
                    capture_output=True,
                ).returncode
                == 0
            )
    finally:
        if owner is not None:
            deploy.stop()
            for suffix in ["state", "backups"]:
                name = project + "-" + suffix
                info = subprocess.run(
                    [
                        "docker",
                        "volume",
                        "inspect",
                        name,
                        "--format",
                        "{{json .Labels}}",
                    ],
                    capture_output=True,
                    text=True,
                )
                if (
                    not info.returncode
                    and json.loads(info.stdout).get(OWNER_LABEL) == owner
                ):
                    subprocess.run(
                        ["docker", "volume", "rm", name],
                        capture_output=True,
                        text=True,
                        check=True,
                    )
            info = subprocess.run(
                [
                    "docker",
                    "image",
                    "inspect",
                    bad_tag,
                    "--format",
                    "{{json .Config.Labels}}",
                ],
                capture_output=True,
                text=True,
            )
            if (
                not info.returncode
                and json.loads(info.stdout).get(OWNER_LABEL) == owner
            ):
                subprocess.run(
                    ["docker", "image", "rm", bad_tag],
                    capture_output=True,
                    text=True,
                    check=True,
                )
