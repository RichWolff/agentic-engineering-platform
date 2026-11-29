"""Deploy only locally available immutable images with owned Compose resources."""

import argparse
from collections.abc import Callable, Iterator, Sequence
from contextlib import contextmanager
from dataclasses import dataclass
import fcntl
import json
import os
from pathlib import Path
import subprocess
import tempfile
from typing import Protocol
from http.client import HTTPConnection
from uuid import UUID, uuid4

from pydantic import BaseModel, ConfigDict, Field, ValidationError

OWNER_LABEL = "io.agent-template.owner"


class DeploymentError(Exception):
    """Report only a safe operation category, never raw command output."""

    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


@dataclass(frozen=True)
class CommandResult:
    """Capture an operation result whose output is parsed but not echoed blindly."""

    returncode: int
    stdout: str


class CommandRunner(Protocol):
    """Inject real Docker commands or deterministic local test responses."""

    def run(self, argv: Sequence[str], *, timeout: int = 120) -> CommandResult:
        """Run one argument vector without a shell."""
        ...


class SubprocessRunner:
    """Execute bounded local commands without expanding user text in a shell."""

    def run(self, argv: Sequence[str], *, timeout: int = 120) -> CommandResult:
        """Capture output privately; errors are categorized by the controller."""
        endpoint = os.environ.get("DOCKER_HOST", "")
        if endpoint and not endpoint.startswith(("unix://", "npipe://")):
            raise DeploymentError("local_target_required")
        try:
            result = subprocess.run(
                list(argv), capture_output=True, text=True, timeout=timeout, check=False
            )
        except OSError, subprocess.TimeoutExpired:
            raise DeploymentError("command_failed") from None
        return CommandResult(result.returncode, result.stdout)


class DeploymentSpec(BaseModel):
    """Select an installed digest, optional fixture mode, and loopback host port."""

    model_config = ConfigDict(extra="forbid", frozen=True, hide_input_in_errors=True)
    image: str = Field(pattern=r"^sha256:[a-f0-9]{64}$")
    fixture: bool = False
    port: int = Field(default=0, ge=0, le=65535)


class DeploymentRecord(DeploymentSpec):
    """Keep current/prior immutable identities and safe recovery metadata."""

    owner: UUID
    schema_revision: str
    requested_port: int
    previous_image: str | None = None
    previous_schema: str | None = None
    previous_fixture: bool = False
    backup: str | None = None


def _probe(port: int) -> bool:
    for path in ["/ready", "/health"]:
        connection = HTTPConnection("127.0.0.1", port, timeout=2)
        try:
            connection.request("GET", path)
            if connection.getresponse().status != 200:
                return False
        except OSError:
            return False
        finally:
            connection.close()
    return True


def _owned_labels(raw: str, owner: UUID) -> bool:
    try:
        labels = json.loads(raw)
    except ValueError:
        return False
    return isinstance(labels, dict) and labels.get(OWNER_LABEL) == str(owner)


def _write(path: Path, value: object) -> None:
    if path.is_symlink():
        raise DeploymentError("ownership")
    descriptor, name = tempfile.mkstemp(prefix=".operation-", dir=path.parent)
    temporary = Path(name)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8") as stream:
            json.dump(value, stream, indent=2)
            stream.write("\n")
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


class LocalDeployment:
    """Operate one explicitly owned project, preserving volumes/backups/images.

    The local Docker socket remains an administrative capability, not a sandbox
    for hostile images. Use images built/reviewed by your project. This helper
    does not configure production targets, registries, secrets, or remote hosts.
    """

    def __init__(
        self,
        *,
        control_root: Path,
        project: str,
        runner: CommandRunner | None = None,
        probe: Callable[[int], bool] = _probe,
    ) -> None:
        import re

        if (
            not re.fullmatch(r"agent-[a-z0-9][a-z0-9-]{0,47}", project)
            or not control_root.is_absolute()
        ):
            raise DeploymentError("invalid_config")
        root = control_root.resolve()
        checkout = Path(__file__).resolve().parents[1]
        if (
            root == Path(root.anchor)
            or root.is_relative_to(checkout)
            or any(
                (parent / ".git").is_file() or (parent / ".git/HEAD").is_file()
                for parent in (root, *root.parents)
            )
        ):
            raise DeploymentError("external_control_root_required")
        self.directory = root / project
        if self.directory.resolve() != self.directory:
            raise DeploymentError("ownership")
        self.project = project
        self.runner = runner or SubprocessRunner()
        self.probe = probe

    def _command(
        self, *argv: str, allow_failure: bool = False, timeout: int = 120
    ) -> CommandResult:
        result = self.runner.run(argv, timeout=timeout)
        if result.returncode and not allow_failure:
            raise DeploymentError("command_failed")
        return result

    def _local(self) -> None:
        result = self._command(
            "docker",
            "context",
            "inspect",
            "--format",
            "{{json .Endpoints.docker.Host}}",
        )
        try:
            endpoint = json.loads(result.stdout)
        except ValueError:
            raise DeploymentError("local_target_required") from None
        if not isinstance(endpoint, str) or not endpoint.startswith(
            ("unix://", "npipe://")
        ):
            raise DeploymentError("local_target_required")

    @contextmanager
    def _lock(self) -> Iterator[None]:
        self.directory.mkdir(mode=0o700, parents=True, exist_ok=True)
        lock = self.directory / ".lock"
        if lock.is_symlink():
            raise DeploymentError("ownership")
        with lock.open("a") as stream:
            try:
                fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                raise DeploymentError("busy") from None
            try:
                yield
            finally:
                fcntl.flock(stream, fcntl.LOCK_UN)

    def _owner(self) -> UUID:
        path = self.directory / "owner.json"
        if path.is_symlink():
            raise DeploymentError("ownership")
        if not path.exists():
            if any(item.name != ".lock" for item in self.directory.iterdir()):
                raise DeploymentError("ownership")
            _write(path, {"owner": str(uuid4())})
        try:
            return UUID(json.loads(path.read_text())["owner"])
        except ValueError, KeyError, TypeError:
            raise DeploymentError("ownership") from None

    def _resources(self, owner: UUID, *, create: bool) -> None:
        result = self._command(
            "docker",
            "ps",
            "-a",
            "--filter",
            f"label=com.docker.compose.project={self.project}",
            "--format",
            "{{.ID}}",
        )
        for identifier in result.stdout.splitlines():
            info = self._command(
                "docker", "inspect", "--format", "{{json .Config.Labels}}", identifier
            )
            if not _owned_labels(info.stdout, owner):
                raise DeploymentError("ownership")
        for suffix in ["state", "backups"]:
            name = self.project + "-" + suffix
            found = self._command(
                "docker",
                "volume",
                "inspect",
                "--format",
                "{{json .Labels}}",
                name,
                allow_failure=True,
            )
            if found.returncode:
                if not create:
                    continue
                self._command(
                    "docker",
                    "volume",
                    "create",
                    "--label",
                    OWNER_LABEL + "=" + str(owner),
                    "--label",
                    "io.agent-template.project=" + self.project,
                    name,
                )
                found = self._command(
                    "docker", "volume", "inspect", "--format", "{{json .Labels}}", name
                )
            if not _owned_labels(found.stdout, owner):
                raise DeploymentError("ownership")

    def _helper(self, owner: UUID, image: str, operation: str) -> dict[str, object]:
        name = self.project + "-op-" + uuid4().hex[:12]
        try:
            result = self._command(
                "docker",
                "run",
                "--rm",
                "--name",
                name,
                "--network",
                "none",
                "--user",
                "10001:10001",
                "--read-only",
                "--cap-drop",
                "ALL",
                "--security-opt",
                "no-new-privileges:true",
                "--pids-limit",
                "128",
                "--pull",
                "never",
                "--label",
                OWNER_LABEL + "=" + str(owner),
                "--mount",
                f"type=volume,source={self.project}-state,target=/var/lib/agent",
                "--mount",
                f"type=volume,source={self.project}-backups,target=/var/lib/agent-backups",
                image,
                "python",
                "-m",
                "deploy.preflight",
                operation,
                allow_failure=True,
            )
            try:
                data = json.loads(result.stdout)
            except ValueError:
                raise DeploymentError("command_failed") from None
            if not isinstance(data, dict):
                raise DeploymentError("command_failed")
            if result.returncode:
                code = data.get("error")
                raise DeploymentError(
                    code
                    if isinstance(code, str)
                    and code
                    in {"incompatible_schema", "storage_unavailable", "invalid_config"}
                    else "command_failed"
                )
            return data
        finally:
            info = self._command(
                "docker",
                "inspect",
                "--format",
                "{{json .Config.Labels}}",
                name,
                allow_failure=True,
            )
            if not info.returncode:
                if not _owned_labels(info.stdout, owner):
                    raise DeploymentError("ownership")
                self._command("docker", "rm", "-f", name)

    def _compose(self, *args: str) -> None:
        self._command(
            "docker",
            "compose",
            "--project-name",
            self.project,
            "--file",
            str(self.directory / "compose.json"),
            *args,
        )

    def _configuration(self, owner: UUID, spec: DeploymentSpec) -> None:
        environment = {"AGENT_STATE_ROOT": "/var/lib/agent", "TMPDIR": "/run/agent"}
        if spec.fixture:
            environment["AGENT_FIXTURE"] = "1"

        def volume(suffix: str, target: str) -> dict[str, str]:
            return {"type": "volume", "source": suffix, "target": target}

        config = {
            "services": {
                "app": {
                    "image": spec.image,
                    "pull_policy": "never",
                    "user": "10001:10001",
                    "init": True,
                    "read_only": True,
                    "tmpfs": [
                        "/run/agent:rw,noexec,nosuid,size=64m,uid=10001,gid=10001,mode=0700"
                    ],
                    "cap_drop": ["ALL"],
                    "security_opt": ["no-new-privileges:true"],
                    "pids_limit": 128,
                    "environment": environment,
                    "labels": {OWNER_LABEL: str(owner)},
                    "ports": [f'127.0.0.1:{spec.port or ""}:8767'],
                    "volumes": [
                        volume("state", "/var/lib/agent"),
                        volume("backups", "/var/lib/agent-backups"),
                    ],
                    "healthcheck": {
                        "test": [
                            "CMD",
                            "python",
                            "-c",
                            "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8767/ready', timeout=2)",
                        ],
                        "interval": "1s",
                        "timeout": "3s",
                        "retries": 3,
                        "start_period": "2s",
                    },
                }
            },
            "volumes": {
                suffix: {"external": True, "name": self.project + "-" + suffix}
                for suffix in ["state", "backups"]
            },
        }
        _write(self.directory / "compose.json", config)

    def _start(self, owner: UUID, spec: DeploymentSpec) -> int:
        self._configuration(owner, spec)
        self._compose(
            "up", "--detach", "--pull", "never", "--wait", "--wait-timeout", "30"
        )
        result = self._command(
            "docker",
            "compose",
            "--project-name",
            self.project,
            "--file",
            str(self.directory / "compose.json"),
            "port",
            "app",
            "8767",
        )
        try:
            host, port = result.stdout.strip().rsplit(":", 1)
            actual = int(port)
        except ValueError:
            raise DeploymentError("readiness_failed") from None
        if host != "127.0.0.1" or not self.probe(actual):
            raise DeploymentError("readiness_failed")
        return actual

    def status(self) -> DeploymentRecord:
        """Read recorded state without assuming that a deployment was configured."""
        path = self.directory / "current.json"
        if not path.exists():
            raise DeploymentError("not_configured")
        if path.is_symlink():
            raise DeploymentError("ownership")
        record = DeploymentRecord.model_validate_json(path.read_text())
        if record.owner != self._owner():
            raise DeploymentError("ownership")
        return record

    def apply(self, spec: DeploymentSpec) -> DeploymentRecord:
        """Preflight, backup, migrate and verify an explicitly selected local digest."""
        with self._lock():
            self._local()
            owner = self._owner()
            self._resources(owner, create=True)
            image = self._command(
                "docker", "image", "inspect", spec.image, "--format", "{{.Id}}"
            ).stdout.strip()
            if image != spec.image:
                raise DeploymentError("image_unavailable")
            previous = (
                self.status() if (self.directory / "current.json").exists() else None
            )
            expected = self._helper(owner, spec.image, "schema")["expected"]
            checked = self._helper(owner, spec.image, "check")
            if checked.get("compatible") is not True:
                raise DeploymentError("incompatible_schema")
            backup = self._helper(owner, spec.image, "backup").get("backup")
            try:
                migrated = self._helper(owner, spec.image, "migrate")
                if migrated.get("revision") != expected:
                    raise DeploymentError("incompatible_schema")
                port = self._start(owner, spec)
            except DeploymentError as failure:
                _write(
                    self.directory / "failure.json",
                    {"error": failure.code, "image": spec.image, "backup": backup},
                )
                try:
                    current = self._helper(owner, spec.image, "check")
                except DeploymentError:
                    current = {}
                if (
                    previous is not None
                    and current.get("revision") == previous.schema_revision
                ):
                    restored_port = self._start(
                        owner,
                        DeploymentSpec(
                            image=previous.image,
                            fixture=previous.fixture,
                            port=previous.requested_port,
                        ),
                    )
                    _write(
                        self.directory / "current.json",
                        previous.model_copy(update={"port": restored_port}).model_dump(
                            mode="json"
                        ),
                    )
                    raise DeploymentError("rolled_back") from None
                if (self.directory / "compose.json").exists():
                    self._compose("down", "--remove-orphans")
                raise DeploymentError("recovery_required") from None
            record = DeploymentRecord(
                image=spec.image,
                fixture=spec.fixture,
                port=port,
                owner=owner,
                schema_revision=str(expected),
                requested_port=spec.port,
                previous_image=previous.image if previous else None,
                previous_schema=previous.schema_revision if previous else None,
                previous_fixture=previous.fixture if previous else False,
                backup=str(backup) if backup else None,
            )
            _write(self.directory / "current.json", record.model_dump(mode="json"))
            return record

    def rollback(self) -> DeploymentRecord:
        """Roll back application only when the prior image accepts the current schema."""
        with self._lock():
            self._local()
            owner = self._owner()
            self._resources(owner, create=False)
            current = self.status()
            if current.previous_image is None or current.previous_schema is None:
                raise DeploymentError("no_previous_deployment")
            state = self._helper(owner, current.previous_image, "check")
            if (
                state.get("revision") != current.previous_schema
                or state.get("expected") != current.previous_schema
            ):
                raise DeploymentError("incompatible_schema")
            spec = DeploymentSpec(
                image=current.previous_image,
                fixture=current.previous_fixture,
                port=current.requested_port,
            )
            port = self._start(owner, spec)
            restored = current.model_copy(
                update={
                    "image": spec.image,
                    "fixture": spec.fixture,
                    "port": port,
                    "schema_revision": current.previous_schema,
                    "previous_image": current.image,
                    "previous_schema": current.schema_revision,
                    "previous_fixture": current.fixture,
                }
            )
            _write(self.directory / "current.json", restored.model_dump(mode="json"))
            return restored

    def stop(self) -> None:
        """Remove only this owned project's containers; preserve volumes and images."""
        with self._lock():
            self._local()
            owner = self._owner()
            self._resources(owner, create=False)
            if (self.directory / "compose.json").exists():
                self._compose("down", "--remove-orphans")


def main() -> int:
    """Run explicit local operations and print only safe structured results."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=["apply", "status", "rollback", "stop"])
    parser.add_argument("--control-root", type=Path, required=True)
    parser.add_argument("--project", required=True)
    parser.add_argument("--image")
    parser.add_argument("--port", type=int, default=0)
    parser.add_argument("--fixture", action="store_true")
    args = parser.parse_args()
    try:
        controller = LocalDeployment(
            control_root=args.control_root, project=args.project
        )
        if args.operation == "apply":
            if args.image is None:
                raise DeploymentError("invalid_config")
            result = controller.apply(
                DeploymentSpec(image=args.image, port=args.port, fixture=args.fixture)
            )
        elif args.operation == "rollback":
            result = controller.rollback()
        elif args.operation == "status":
            result = controller.status()
        else:
            controller.stop()
            print(json.dumps({"status": "stopped", "data": "preserved"}))
            return 0
        print(result.model_dump_json(indent=2))
        return 0
    except DeploymentError as error:
        print(
            json.dumps(
                {
                    "status": (
                        "not_configured" if error.code == "not_configured" else "failed"
                    ),
                    "error": error.code,
                }
            )
        )
        return 2
    except ValidationError, OSError, ValueError:
        print(json.dumps({"status": "failed", "error": "invalid_config"}))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
