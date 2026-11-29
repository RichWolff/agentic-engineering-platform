"""Test safe local deployment ordering without executing Docker commands."""

from collections.abc import Sequence
import json
from pathlib import Path

import pytest

from deploy.local import CommandResult, DeploymentError, DeploymentSpec, LocalDeployment

GOOD = "sha256:" + "1" * 64
NEXT = "sha256:" + "2" * 64


class FakeRunner:
    """Model local Docker metadata and explicitly selected failure stages."""

    def __init__(self) -> None:
        self.commands: list[tuple[str, ...]] = []
        self.volumes: dict[str, dict[str, str]] = {}
        self.fail_up = False
        self.revision: str | None = None
        self.schema = "0002_artifacts"

    def run(self, argv: Sequence[str], *, timeout: int = 120) -> CommandResult:
        """Return deterministic synthetic metadata, never a live shell result."""
        args = tuple(argv)
        self.commands.append(args)
        if args[1:3] == ("context", "inspect"):
            return CommandResult(0, json.dumps("unix:///var/run/docker.sock"))
        if args[1:3] == ("image", "inspect"):
            return CommandResult(0, args[3])
        if args[1:3] == ("ps", "-a"):
            return CommandResult(0, "")
        if args[1:3] == ("volume", "inspect"):
            name = args[-1]
            return (
                CommandResult(0, json.dumps(self.volumes[name]))
                if name in self.volumes
                else CommandResult(1, "")
            )
        if args[1:3] == ("volume", "create"):
            labels = {
                item.split("=", 1)[0]: item.split("=", 1)[1]
                for i, item in enumerate(args)
                if i > 0 and args[i - 1] == "--label"
            }
            self.volumes.setdefault(args[-1], labels)
            return CommandResult(0, args[-1])
        if args[1] == "run":
            operation = args[-1]
            if operation == "schema":
                return CommandResult(0, json.dumps({"expected": self.schema}))
            if operation == "check":
                return CommandResult(
                    0,
                    json.dumps(
                        {
                            "revision": self.revision,
                            "expected": self.schema,
                            "compatible": True,
                        }
                    ),
                )
            if operation == "backup":
                return CommandResult(
                    0,
                    json.dumps(
                        {"backup": "synthetic-backup" if self.revision else None}
                    ),
                )
            if operation == "migrate":
                self.revision = self.schema
                return CommandResult(
                    0,
                    json.dumps(
                        {
                            "revision": self.revision,
                            "expected": self.schema,
                            "compatible": True,
                        }
                    ),
                )
        if args[1] == "inspect":
            return CommandResult(1, "")
        if "up" in args and self.fail_up:
            self.fail_up = False
            return CommandResult(1, "private Docker error")
        if "port" in args:
            return CommandResult(0, "127.0.0.1:34567\n")
        return CommandResult(0, "")


def controller(tmp_path: Path, runner: FakeRunner) -> LocalDeployment:
    """Select isolated control files and a deterministic successful readiness probe."""
    return LocalDeployment(
        control_root=tmp_path / "external",
        project="agent-test",
        runner=runner,
        probe=lambda port: True,
    )


def test_apply_uses_digest_preflight_backup_migration_and_readiness(
    tmp_path: Path,
) -> None:
    """A local deployment captures state before changing the running application."""
    runner = FakeRunner()
    deploy = controller(tmp_path, runner)
    record = deploy.apply(DeploymentSpec(image=GOOD, fixture=True))
    assert record.image == GOOD and record.schema_revision == "0002_artifacts"
    operations = [args[-1] for args in runner.commands if args[1] == "run"]
    assert operations == ["schema", "check", "backup", "migrate"]
    compose = json.loads(
        (tmp_path / "external" / "agent-test" / "compose.json").read_text()
    )
    app = compose["services"]["app"]
    assert app["image"] == GOOD and app["pull_policy"] == "never"
    assert app["environment"]["AGENT_FIXTURE"] == "1"
    assert app["environment"]["AGENT_STATE_ROOT"] == "/var/lib/agent"
    assert app["user"] == "10001:10001"
    assert not any("prune" in args or "--volumes" in args for args in runner.commands)


def test_bad_readiness_rolls_back_only_compatible_prior_image(tmp_path: Path) -> None:
    """A failed update restores the recorded prior image without restoring user data."""
    runner = FakeRunner()
    deploy = controller(tmp_path, runner)
    deploy.apply(DeploymentSpec(image=GOOD))
    runner.fail_up = True
    with pytest.raises(DeploymentError, match="rolled_back"):
        deploy.apply(DeploymentSpec(image=NEXT))
    assert deploy.status().image == GOOD
    assert not any("restore" in args or "prune" in args for args in runner.commands)


def test_existing_unowned_volume_is_never_adopted_or_removed(tmp_path: Path) -> None:
    """A colliding Docker resource does not become owned just because names match."""
    runner = FakeRunner()
    runner.volumes["agent-test-state"] = {"other-owner": "private"}
    with pytest.raises(DeploymentError, match="ownership"):
        controller(tmp_path, runner).apply(DeploymentSpec(image=GOOD))
    assert not any("up" in args or "rm" in args for args in runner.commands)


def test_incompatible_revision_blocks_migration_and_cleanup_preserves_data(
    tmp_path: Path,
) -> None:
    """Unknown schema metadata cannot trigger an automatic downgrade or restore."""
    runner = FakeRunner()
    deploy = controller(tmp_path, runner)
    deploy.apply(DeploymentSpec(image=GOOD))
    deploy.apply(DeploymentSpec(image=NEXT))
    runner.revision = "future_revision"
    runner.schema = "different_revision"
    with pytest.raises(DeploymentError, match="incompatible_schema"):
        deploy.rollback()
    deploy.stop()
    assert runner.volumes
    assert not any("prune" in args or "--volumes" in args for args in runner.commands)


def test_deploy_lock_prevents_overlapping_operations(tmp_path: Path) -> None:
    """A second operation cannot race an in-progress deployment."""
    import fcntl

    runner = FakeRunner()
    deploy = controller(tmp_path, runner)
    deploy.apply(DeploymentSpec(image=GOOD))
    lock = tmp_path / "external" / "agent-test" / ".lock"
    with lock.open("a") as stream:
        fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
        with pytest.raises(DeploymentError, match="busy"):
            deploy.stop()


def test_record_cannot_claim_a_different_resource_owner(tmp_path: Path) -> None:
    """Forged recovery metadata cannot authorize touching another owner's resources."""
    from uuid import uuid4

    runner = FakeRunner()
    deploy = controller(tmp_path, runner)
    deploy.apply(DeploymentSpec(image=GOOD))
    path = deploy.directory / "current.json"
    data = json.loads(path.read_text())
    data["owner"] = str(uuid4())
    path.write_text(json.dumps(data))
    with pytest.raises(DeploymentError, match="ownership"):
        deploy.apply(DeploymentSpec(image=NEXT))


def test_unlabelled_container_is_a_safe_ownership_failure(tmp_path: Path) -> None:
    """Docker's null label object is denied without a traceback or resource mutation."""

    class Runner(FakeRunner):
        def run(self, argv: Sequence[str], *, timeout: int = 120) -> CommandResult:
            """Return one colliding existing container with no labels."""
            if tuple(argv[1:3]) == ("ps", "-a"):
                return CommandResult(0, "existing-container")
            if argv[1] == "inspect":
                return CommandResult(0, "null")
            return super().run(argv, timeout=timeout)

    runner = Runner()
    with pytest.raises(DeploymentError, match="ownership"):
        controller(tmp_path, runner).apply(DeploymentSpec(image=GOOD))
    assert not any("up" in args or "rm" in args for args in runner.commands)


def test_failed_migration_with_unknown_state_stops_only_owned_app(
    tmp_path: Path,
) -> None:
    """An unreadable partial migration is retained for recovery, never blindly restored."""

    class Runner(FakeRunner):
        def run(self, argv: Sequence[str], *, timeout: int = 120) -> CommandResult:
            """Fail migration and subsequent schema inspection only after initial deploy."""
            if argv[1] == "run" and argv[-1] == "migrate" and self.fail_up:
                self.revision = "damaged"
                return CommandResult(2, '{"error":"incompatible_schema"}')
            if argv[1] == "run" and argv[-1] == "check" and self.revision == "damaged":
                return CommandResult(2, '{"error":"incompatible_schema"}')
            return super().run(argv, timeout=timeout)

    runner = Runner()
    deploy = controller(tmp_path, runner)
    deploy.apply(DeploymentSpec(image=GOOD))
    runner.fail_up = True
    with pytest.raises(DeploymentError, match="recovery_required"):
        deploy.apply(DeploymentSpec(image=NEXT))
    assert any("down" in args for args in runner.commands)
    assert runner.volumes


@pytest.mark.parametrize(
    "project,root", [("unowned", "/absolute"), ("agent-valid", "relative")]
)
def test_unsafe_deployment_configuration_is_rejected(project: str, root: str) -> None:
    """Names and control paths are explicit before any filesystem or Docker action."""
    with pytest.raises(DeploymentError, match="invalid_config"):
        LocalDeployment(control_root=Path(root), project=project)


def test_remote_docker_context_is_never_used(tmp_path: Path) -> None:
    """A user's selected remote context cannot be mistaken for a disposable local target."""

    class Runner(FakeRunner):
        def run(self, argv: Sequence[str], *, timeout: int = 120) -> CommandResult:
            """Report a remote endpoint regardless of the CLI's environment."""
            self.commands.append(tuple(argv))
            return CommandResult(0, '"ssh://other-host"')

    runner = Runner()
    with pytest.raises(DeploymentError, match="local_target_required"):
        controller(tmp_path, runner).apply(DeploymentSpec(image=GOOD))
    assert len(runner.commands) == 1


def test_explicit_rollback_swaps_only_compatible_recorded_images(
    tmp_path: Path,
) -> None:
    """The current and previous identities remain inspectable after application rollback."""
    runner = FakeRunner()
    deploy = controller(tmp_path, runner)
    deploy.apply(DeploymentSpec(image=GOOD, fixture=True))
    deploy.apply(DeploymentSpec(image=NEXT))
    restored = deploy.rollback()
    assert restored.image == GOOD and restored.previous_image == NEXT
    assert restored.fixture is True


def test_probe_failure_becomes_recovery_required_on_first_deployment(
    tmp_path: Path,
) -> None:
    """Failed startup retains owned data but does not report a nonexistent prior image."""
    runner = FakeRunner()
    deploy = LocalDeployment(
        control_root=tmp_path / "external",
        project="agent-test",
        runner=runner,
        probe=lambda port: False,
    )
    with pytest.raises(DeploymentError, match="recovery_required"):
        deploy.apply(DeploymentSpec(image=GOOD))
    assert (
        json.loads((deploy.directory / "failure.json").read_text())["error"]
        == "readiness_failed"
    )
    assert any("down" in args for args in runner.commands)
    assert runner.volumes


def test_status_without_configuration_has_safe_cli_exit(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """Operators see not_configured JSON rather than a false successful deployment."""
    import sys
    from deploy.local import main

    monkeypatch.setattr(
        sys,
        "argv",
        [
            "deploy",
            "status",
            "--control-root",
            str(tmp_path / "control"),
            "--project",
            "agent-test",
        ],
    )
    assert main() == 2
    assert json.loads(capsys.readouterr().out) == {
        "status": "not_configured",
        "error": "not_configured",
    }


def test_control_record_symlink_is_never_followed(tmp_path: Path) -> None:
    """A control-file link cannot be used to replace or read unrelated user state."""
    runner = FakeRunner()
    deploy = controller(tmp_path, runner)
    deploy.apply(DeploymentSpec(image=GOOD))
    target = tmp_path / "unrelated.json"
    target.write_text("{}")
    current = deploy.directory / "current.json"
    current.unlink()
    current.symlink_to(target)
    with pytest.raises(DeploymentError, match="ownership"):
        deploy.status()
    assert target.read_text() == "{}"


@pytest.mark.parametrize("operation", ["apply", "rollback", "status", "stop"])
def test_local_cli_executes_only_the_requested_operation(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    operation: str,
) -> None:
    """Explicit CLI operations reuse the same typed controller and safe JSON responses."""
    import sys
    from deploy.local import main

    runner = FakeRunner()
    deploy = controller(tmp_path, runner)
    deploy.apply(DeploymentSpec(image=GOOD))
    deploy.apply(DeploymentSpec(image=NEXT))
    monkeypatch.setattr("deploy.local.LocalDeployment", lambda **kwargs: deploy)
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "deploy",
            operation,
            "--control-root",
            str(tmp_path / "control"),
            "--project",
            "agent-test",
            "--image",
            GOOD,
        ],
    )
    assert main() == 0
    result = json.loads(capsys.readouterr().out)
    if operation == "stop":
        assert result == {"status": "stopped", "data": "preserved"}
    else:
        assert result["image"].startswith("sha256:")


def test_real_command_runner_refuses_remote_endpoint_and_categorizes_exec_failure(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """No Docker process starts against a remote host and OS errors remain sanitized."""
    from deploy.local import SubprocessRunner

    monkeypatch.setenv("DOCKER_HOST", "tcp://private-target:2375")
    with pytest.raises(DeploymentError, match="local_target_required"):
        SubprocessRunner().run(["docker", "ps"])
    monkeypatch.delenv("DOCKER_HOST")
    with pytest.raises(DeploymentError, match="command_failed"):
        SubprocessRunner().run(["/nonexistent-agent-template-test-command"])


def test_failed_apply_without_image_has_safe_cli_error(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """A missing immutable identity is a user configuration error before mutation."""
    import sys
    from deploy.local import main

    monkeypatch.setattr(
        sys,
        "argv",
        [
            "deploy",
            "apply",
            "--control-root",
            str(tmp_path / "control"),
            "--project",
            "agent-test",
        ],
    )
    assert main() == 2
    assert json.loads(capsys.readouterr().out)["error"] == "invalid_config"


def test_migration_helpers_have_the_same_process_privilege_boundary(
    tmp_path: Path,
) -> None:
    """Preflight/migration containers cannot inherit a privileged image user or rootfs."""
    runner = FakeRunner()
    controller(tmp_path, runner).apply(DeploymentSpec(image=GOOD))
    for args in runner.commands:
        if args[1] == "run":
            assert "--read-only" in args
            assert args[args.index("--user") + 1] == "10001:10001"
            assert args[args.index("--cap-drop") + 1] == "ALL"
            assert args[args.index("--security-opt") + 1] == "no-new-privileges:true"


def test_local_health_probe_checks_both_endpoints_and_closes_connections(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Readiness success alone is insufficient; every connection closes on all paths."""
    from deploy.local import _probe

    calls: list[str] = []
    statuses = [200, 200, 503]

    class Connection:
        """Return controlled HTTP statuses without opening a socket."""

        def __init__(self, host: str, port: int, *, timeout: int) -> None:
            assert host == "127.0.0.1" and port == 1234

        def request(self, method: str, path: str) -> None:
            """Capture the exact fixed safe endpoint."""
            calls.append(path)

        def getresponse(self) -> "Connection":
            """Expose the controlled response status."""
            return self

        @property
        def status(self) -> int:
            """Consume one synthetic HTTP response."""
            return statuses.pop(0)

        def close(self) -> None:
            """Record deterministic connection teardown."""
            calls.append("closed")

    monkeypatch.setattr("deploy.local.HTTPConnection", Connection)
    assert _probe(1234) is True
    assert calls == ["/ready", "closed", "/health", "closed"]
    assert _probe(1234) is False
    assert calls[-1] == "closed"


def test_invalid_local_metadata_is_not_a_remote_authorization(tmp_path: Path) -> None:
    """Malformed Docker context responses stop before resource discovery or creation."""

    class Runner(FakeRunner):
        def run(self, argv: Sequence[str], *, timeout: int = 120) -> CommandResult:
            """Return invalid JSON as an administrative metadata failure."""
            self.commands.append(tuple(argv))
            return CommandResult(0, "malformed-private-output")

    runner = Runner()
    with pytest.raises(DeploymentError, match="local_target_required"):
        controller(tmp_path, runner).apply(DeploymentSpec(image=GOOD))
    assert len(runner.commands) == 1


def test_existing_control_namespace_cannot_be_adopted(tmp_path: Path) -> None:
    """Unowned files are never turned into an approved deployment record."""
    runner = FakeRunner()
    deploy = controller(tmp_path, runner)
    deploy.directory.mkdir(parents=True)
    private = deploy.directory / "unrelated"
    private.write_text("retained")
    with pytest.raises(DeploymentError, match="ownership"):
        deploy.apply(DeploymentSpec(image=GOOD))
    assert private.read_text() == "retained"


def test_malformed_helper_output_stops_before_startup(tmp_path: Path) -> None:
    """Unexpected image output cannot be interpreted as successful schema preflight."""

    class Runner(FakeRunner):
        def run(self, argv: Sequence[str], *, timeout: int = 120) -> CommandResult:
            """Supply malformed output only for the fixed helper operation."""
            if argv[1] == "run":
                return CommandResult(0, "not-json")
            return super().run(argv, timeout=timeout)

    runner = Runner()
    with pytest.raises(DeploymentError, match="command_failed"):
        controller(tmp_path, runner).apply(DeploymentSpec(image=GOOD))
    assert not any("up" in args for args in runner.commands)


def test_rollback_without_prior_identity_fails_without_restart(tmp_path: Path) -> None:
    """Fresh deployments never invent a rollback target."""
    runner = FakeRunner()
    deploy = controller(tmp_path, runner)
    deploy.apply(DeploymentSpec(image=GOOD))
    runner.commands.clear()
    with pytest.raises(DeploymentError, match="no_previous_deployment"):
        deploy.rollback()
    assert not any("up" in args for args in runner.commands)
