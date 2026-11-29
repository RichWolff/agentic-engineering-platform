"""Store completed runs in an explicitly selected external project namespace."""

from collections.abc import Callable, Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
import os
from pathlib import Path
import tempfile
from uuid import UUID

from pydantic import JsonValue

from app.config.history import HistorySettings
from app.contracts.history import RunRecord

SECRET_KEYS = frozenset(
    {
        "apikey",
        "accesstoken",
        "refreshtoken",
        "password",
        "authorization",
        "secret",
        "clientsecret",
        "credential",
        "credentials",
        "token",
    }
)


def redact(value: JsonValue) -> JsonValue:
    """Remove known secret fields recursively; free text still needs caller review."""
    if isinstance(value, dict):
        return {
            key: (
                "[REDACTED]"
                if key.lower().replace("_", "").replace("-", "") in SECRET_KEYS
                else redact(item)
            )
            for key, item in value.items()
        }
    if isinstance(value, list):
        return [redact(item) for item in value]
    return value


def utc_now() -> datetime:
    """Return an aware UTC timestamp for a completed run."""
    return datetime.now(UTC)


@dataclass
class RunCapture:
    """Let a future runner supply JSON output before its context completes."""

    output: JsonValue = None


class HistoryStore:
    """Persist typed JSON outside checkouts; no IO occurs while disabled.

    The root is a user-owned directory, not an untrusted multi-user filesystem.
    Namespace/path checks reject existing symlink escapes but are not a sandbox
    against another process concurrently replacing directories.
    """

    def __init__(
        self,
        settings: HistorySettings,
        *,
        repository_root: Path,
        clock: Callable[[], datetime] = utc_now,
    ) -> None:
        self.settings = settings
        self.repository_root = repository_root.resolve()
        self.clock = clock
        self.root = settings.root.resolve() if settings.root is not None else None
        self.directory = (
            self.root / str(settings.project) / "runs"
            if self.root is not None
            else None
        )
        if settings.enabled:
            self._validate_location()

    def _validate_location(self) -> Path:
        if self.root is None or self.directory is None:
            raise ValueError("history requires an external root")
        original = self.settings.root
        if original is None or original.resolve() != self.root:
            raise ValueError("history root changed after configuration")
        location = self.directory.resolve()
        if (
            self.root == Path(self.root.anchor)
            or location.is_relative_to(self.repository_root)
            or self.root.is_relative_to(self.repository_root)
        ):
            raise ValueError(
                "history must be outside the repository in a dedicated root"
            )
        if not location.is_relative_to(self.root) or location != self.directory:
            raise ValueError("history namespace escapes the external root")
        for path in (self.root, location):
            if any(
                (parent / ".git").is_file() or (parent / ".git" / "HEAD").is_file()
                for parent in (path, *path.parents)
            ):
                raise ValueError("history cannot live inside a Git repository")
        return location

    @contextmanager
    def record(
        self, task_id: str, task_input: dict[str, JsonValue]
    ) -> Iterator[RunCapture]:
        """Capture success/failure for future runners, then re-raise original errors.

        Store only an exception's class name. No error text, environment, model
        configuration, automatic recall, or model execution is involved.
        """
        capture = RunCapture()
        started = self.clock()
        try:
            yield capture
        except BaseException as error:
            if self.settings.enabled:
                try:
                    self.save(
                        RunRecord(
                            task_id=task_id,
                            task_input=task_input,
                            output=capture.output,
                            started_at=started,
                            finished_at=self.clock(),
                            status="failed",
                            error_type=type(error).__name__,
                        )
                    )
                except Exception:
                    error.add_note("Run history could not be persisted.")
            raise
        else:
            if self.settings.enabled:
                self.save(
                    RunRecord(
                        task_id=task_id,
                        task_input=task_input,
                        output=capture.output,
                        started_at=started,
                        finished_at=self.clock(),
                        status="succeeded",
                    )
                )

    def save(self, record: RunRecord) -> Path | None:
        """Atomically write a redacted record, then prune expired runs.

        Persistence failures propagate to the caller. The caller decides how
        unavailable history affects its own operation; this is not a queue.
        """
        if not self.settings.enabled:
            return None
        directory = self._validate_location()
        directory.mkdir(mode=0o700, parents=True, exist_ok=True)
        self._validate_location()
        data = record.model_dump(mode="json")
        data["task_input"] = redact(record.task_input)
        data["output"] = redact(record.output)
        safe = RunRecord.model_validate(data)
        destination = directory / f"{safe.id}.json"
        descriptor, name = tempfile.mkstemp(
            prefix=".run-", suffix=".tmp", dir=directory
        )
        temporary = Path(name)
        try:
            with os.fdopen(descriptor, "w", encoding="utf-8") as stream:
                stream.write(safe.model_dump_json(indent=2) + "\n")
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(temporary, destination)
        finally:
            temporary.unlink(missing_ok=True)
        self.purge(apply=True)
        return destination

    def list_runs(self) -> list[RunRecord]:
        """Read only typed UUID-named records in this project; reject corruption."""
        if not self.settings.enabled:
            return []
        directory = self._validate_location()
        records: list[RunRecord] = []
        for path in sorted(directory.glob("*.json")):
            if path.is_symlink():
                continue
            try:
                identifier = UUID(path.stem)
            except ValueError:
                continue
            if str(identifier) != path.stem:
                continue
            record = RunRecord.model_validate_json(path.read_text(encoding="utf-8"))
            if record.id != identifier:
                raise ValueError("history filename does not match record ID")
            records.append(record)
        return records

    def purge(self, *, apply: bool = False) -> list[UUID]:
        """Preview expired record IDs, or delete them only with explicit apply."""
        if not self.settings.enabled:
            return []
        directory = self._validate_location()
        cutoff = self.clock() - timedelta(days=self.settings.retention_days)
        expired = [
            record.id for record in self.list_runs() if record.finished_at < cutoff
        ]
        if apply:
            for identifier in expired:
                path = directory / f"{identifier}.json"
                self._validate_location()
                if not path.is_symlink():
                    path.unlink(missing_ok=True)
        return expired
