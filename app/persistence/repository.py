"""Explicit migrations and short transactions for checkpointed workflow state."""

from collections.abc import Callable, Iterator, Sequence
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from uuid import UUID, uuid4

from alembic import command
from alembic.config import Config
from alembic.runtime.migration import MigrationContext
from alembic.util import CommandError
from pydantic import ConfigDict, JsonValue, RootModel, TypeAdapter, ValidationError
from sqlalchemy import Engine, create_engine, select, update
from sqlalchemy.engine import make_url
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session
from sqlalchemy.pool import NullPool, StaticPool

from app.contracts.artifacts import ArtifactRef
from app.contracts.runtime import (
    ErrorCode,
    RunSnapshot,
    RunStatus,
    StepSnapshot,
    StepSpec,
    StepStatus,
    aware_utc,
)
from app.memory.store import redact, utc_now
from app.persistence.models import RunRow, StepRow
from app.runtime.errors import RuntimeFailure

HEAD_REVISION = "0002_artifacts"


class JsonDocument(RootModel[JsonValue]):
    """Validate finite JSON without logging its potentially private input."""

    model_config = ConfigDict(allow_inf_nan=False, hide_input_in_errors=True)


def sanitized(value: JsonValue) -> JsonValue:
    """Validate JSON values and redact known secret fields before persistence."""
    try:
        return redact(JsonDocument.model_validate(value).root)
    except ValidationError:
        raise RuntimeFailure(ErrorCode.INVALID_CONFIG) from None


class RunRepository:
    """Persist one project's run/step state using SQLite or PostgreSQL/psycopg.

    Call migrate explicitly. SQLite file URLs must be absolute and outside Git
    checkouts; choose their external location yourself. There is no implicit
    database, user data deletion, or distributed exactly-once guarantee.
    A prebuilt Engine requires trusted_engine=True: its location, pool and
    credentials are an explicit trusted-caller responsibility. Use user-owned
    storage; path checks are not a hostile multi-user filesystem sandbox.
    """

    def __init__(
        self,
        database: str | Engine,
        *,
        clock: Callable[[], datetime] = utc_now,
        trusted_engine: bool = False,
    ) -> None:
        self.clock = clock
        if isinstance(database, Engine):
            if not trusted_engine:
                raise RuntimeFailure(ErrorCode.INVALID_CONFIG)
            self.engine = database
        else:
            parsed = make_url(database)
            if parsed.get_backend_name() not in {"sqlite", "postgresql"}:
                raise RuntimeFailure(ErrorCode.INVALID_CONFIG)
            self._sqlite_path: Path | None = None
            options: dict[str, object] = {
                "hide_parameters": True,
                "pool_pre_ping": True,
            }
            if parsed.get_backend_name() == "sqlite":
                if parsed.database is not None and parsed.database not in {
                    "",
                    ":memory:",
                }:
                    selected = Path(parsed.database)
                    if not selected.is_absolute():
                        raise RuntimeFailure(ErrorCode.INVALID_CONFIG)
                    path = selected.resolve()
                    if not path.is_absolute() or any(
                        (parent / ".git").is_file() or (parent / ".git/HEAD").is_file()
                        for parent in (path.parent, *path.parents)
                    ):
                        raise RuntimeFailure(ErrorCode.INVALID_CONFIG)
                    self._sqlite_path = path
                    database = parsed.set(database=str(path)).render_as_string(
                        hide_password=False
                    )
                options["connect_args"] = {"check_same_thread": False}
                if parsed.database in {None, "", ":memory:"}:
                    options["poolclass"] = StaticPool
                else:
                    options["poolclass"] = NullPool
            self.engine = create_engine(database, **options)
        if not hasattr(self, "_sqlite_path"):
            self._sqlite_path = None

    @contextmanager
    def _session(self) -> Iterator[Session]:
        if self._sqlite_path is not None and not self._sqlite_path.exists():
            raise RuntimeFailure(ErrorCode.STORAGE_UNAVAILABLE)
        try:
            with Session(self.engine, expire_on_commit=False) as session:
                with session.begin():
                    yield session
        except SQLAlchemyError, ValueError, TypeError:
            raise RuntimeFailure(ErrorCode.STORAGE_UNAVAILABLE) from None

    def migrate(self, revision: str = "head") -> None:
        """Upgrade through packaged Alembic revisions, preserving existing rows."""
        configuration = Config()
        configuration.set_main_option(
            "script_location", str(Path(__file__).parent / "migrations")
        )
        try:
            if self._sqlite_path is not None:
                self._sqlite_path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
                if not self._sqlite_path.exists():
                    self._sqlite_path.touch(mode=0o600, exist_ok=False)
            with self.engine.begin() as connection:
                configuration.attributes["connection"] = connection
                command.upgrade(configuration, revision)
        except Exception:
            raise RuntimeFailure(ErrorCode.STORAGE_UNAVAILABLE) from None

    def current_revision(self) -> str | None:
        """Return the actual database revision, without claiming schema readiness."""
        if self._sqlite_path is not None and not self._sqlite_path.exists():
            return None
        try:
            with self.engine.connect() as connection:
                return MigrationContext.configure(connection).get_current_revision()
        except SQLAlchemyError, CommandError:
            raise RuntimeFailure(ErrorCode.STORAGE_UNAVAILABLE) from None

    def is_ready(self) -> bool:
        """Require the current migration head and readable run/step tables."""
        try:
            if self.current_revision() != HEAD_REVISION:
                return False
            with self._session() as session:
                session.execute(select(RunRow.id).limit(1))
                session.execute(select(StepRow.id).limit(1))
            return True
        except RuntimeFailure:
            return False

    def close(self) -> None:
        """Release this repository's connection pool."""
        self.engine.dispose()

    def _row(self, session: Session, identifier: UUID) -> RunRow:
        row = session.get(RunRow, str(identifier))
        if row is None:
            raise RuntimeFailure(ErrorCode.NOT_FOUND)
        return row

    def _step(self, session: Session, identifier: UUID, step_id: str) -> StepRow:
        row = session.get(StepRow, (str(identifier), step_id))
        if row is None:
            raise RuntimeFailure(ErrorCode.NOT_FOUND)
        return row

    def _step_snapshot(self, row: StepRow) -> StepSnapshot:
        return StepSnapshot(
            run_id=UUID(row.run_id),
            spec=StepSpec.model_validate(row.spec),
            status=StepStatus(row.status),
            attempts=row.attempts,
            output=row.output,
            error_code=ErrorCode(row.error_code) if row.error_code else None,
            started_at=aware_utc(row.started_at) if row.started_at else None,
            finished_at=aware_utc(row.finished_at) if row.finished_at else None,
        )

    def _snapshot(self, session: Session, row: RunRow) -> RunSnapshot:
        steps = session.scalars(
            select(StepRow)
            .where(StepRow.run_id == row.id)
            .order_by(StepRow.position, StepRow.id)
        ).all()
        return RunSnapshot(
            id=UUID(row.id),
            trace_id=UUID(row.trace_id),
            owner=row.owner,
            workflow_id=row.workflow_id,
            workflow_version=row.workflow_version,
            idempotency_key=row.idempotency_key,
            status=RunStatus(row.status),
            request=row.request,
            configuration=row.configuration,
            output=row.output,
            artifacts=[ArtifactRef.model_validate(item) for item in row.artifacts],
            error_code=ErrorCode(row.error_code) if row.error_code else None,
            created_at=aware_utc(row.created_at),
            updated_at=aware_utc(row.updated_at),
            steps=[self._step_snapshot(step) for step in steps],
        )

    def create(
        self,
        *,
        workflow_id: str,
        workflow_version: str,
        request: dict[str, JsonValue],
        configuration: dict[str, JsonValue],
        idempotency_key: str | None = None,
        owner: str = "local",
    ) -> RunSnapshot:
        """Create once per owner/workflow/version/key; reject mismatched replay."""
        safe_request = TypeAdapter(dict[str, JsonValue]).validate_python(
            sanitized(request)
        )
        safe_config = TypeAdapter(dict[str, JsonValue]).validate_python(
            sanitized(configuration)
        )
        try:
            with self._session() as session:
                existing = self._idempotent(
                    session, owner, workflow_id, workflow_version, idempotency_key
                )
                if existing is not None:
                    return self._same_request(
                        session, existing, safe_request, safe_config
                    )
                now = self.clock()
                row = RunRow(
                    id=str(uuid4()),
                    trace_id=str(uuid4()),
                    owner=owner,
                    workflow_id=workflow_id,
                    workflow_version=workflow_version,
                    idempotency_key=idempotency_key,
                    status=RunStatus.QUEUED.value,
                    request=safe_request,
                    configuration=safe_config,
                    output=None,
                    artifacts=[],
                    error_code=None,
                    created_at=now,
                    updated_at=now,
                )
                session.add(row)
                session.flush()
                return self._snapshot(session, row)
        except RuntimeFailure as error:
            if (
                error.code == ErrorCode.STORAGE_UNAVAILABLE
                and idempotency_key is not None
            ):
                with self._session() as session:
                    existing = self._idempotent(
                        session, owner, workflow_id, workflow_version, idempotency_key
                    )
                    if existing is not None:
                        return self._same_request(
                            session, existing, safe_request, safe_config
                        )
            raise

    def _idempotent(
        self,
        session: Session,
        owner: str,
        workflow_id: str,
        version: str,
        key: str | None,
    ) -> RunRow | None:
        if key is None:
            return None
        return session.scalar(
            select(RunRow).where(
                RunRow.owner == owner,
                RunRow.workflow_id == workflow_id,
                RunRow.workflow_version == version,
                RunRow.idempotency_key == key,
            )
        )

    def _same_request(
        self,
        session: Session,
        row: RunRow,
        request: dict[str, JsonValue],
        configuration: dict[str, JsonValue],
    ) -> RunSnapshot:
        if row.request != request or row.configuration != configuration:
            raise RuntimeFailure(ErrorCode.IDEMPOTENCY_CONFLICT)
        return self._snapshot(session, row)

    def get(self, identifier: UUID) -> RunSnapshot:
        """Read a run and its ordered step checkpoints."""
        with self._session() as session:
            return self._snapshot(session, self._row(session, identifier))

    def list(self, *, limit: int = 100, owner: str | None = None) -> list[RunSnapshot]:
        """List recent runs for this project, optionally filtered by local owner."""
        if not 1 <= limit <= 1000:
            raise RuntimeFailure(ErrorCode.INVALID_CONFIG)
        with self._session() as session:
            query = (
                select(RunRow)
                .order_by(RunRow.created_at.desc(), RunRow.id)
                .limit(limit)
            )
            if owner is not None:
                query = query.where(RunRow.owner == owner)
            return [self._snapshot(session, row) for row in session.scalars(query)]

    def latest(
        self,
        *,
        owner: str,
        workflow_id: str,
        workflow_version: str,
        status: RunStatus | None = None,
    ) -> RunSnapshot | None:
        """Read one matching newest run without a bounded application-side scan."""
        with self._session() as session:
            query = select(RunRow).where(
                RunRow.owner == owner,
                RunRow.workflow_id == workflow_id,
                RunRow.workflow_version == workflow_version,
            )
            if status is not None:
                query = query.where(RunRow.status == status.value)
            row = session.scalar(
                query.order_by(RunRow.created_at.desc(), RunRow.id).limit(1)
            )
            return self._snapshot(session, row) if row is not None else None

    def latest_successful(
        self, *, owner: str, workflow_id: str, workflow_version: str
    ) -> RunSnapshot | None:
        """Find the most recent successful baseline for one explicit namespace."""
        return self.latest(
            owner=owner,
            workflow_id=workflow_id,
            workflow_version=workflow_version,
            status=RunStatus.SUCCEEDED,
        )

    def bind_steps(self, identifier: UUID, specs: Sequence[StepSpec]) -> None:
        """Freeze step metadata once; reject changed or missing recovery steps."""
        with self._session() as session:
            run = self._row(session, identifier)
            existing = list(
                session.scalars(select(StepRow).where(StepRow.run_id == run.id))
            )
            declared = {spec.id: spec.model_dump(mode="json") for spec in specs}
            if existing:
                if {step.id: step.spec for step in existing} != declared:
                    raise RuntimeFailure(ErrorCode.SCHEMA_DRIFT)
                return
            if run.status != RunStatus.QUEUED:
                raise RuntimeFailure(ErrorCode.INVALID_STATE)
            for position, spec in enumerate(specs):
                session.add(
                    StepRow(
                        run_id=run.id,
                        id=spec.id,
                        position=position,
                        spec=spec.model_dump(mode="json"),
                        status=StepStatus.QUEUED.value,
                        attempts=0,
                        output=None,
                        error_code=None,
                        started_at=None,
                        finished_at=None,
                    )
                )

    def start(self, identifier: UUID) -> RunSnapshot:
        """Atomically claim a queued run; a second active executor is rejected."""
        with self._session() as session:
            self._row(session, identifier)
            claimed = session.execute(
                update(RunRow)
                .where(RunRow.id == str(identifier), RunRow.status == RunStatus.QUEUED)
                .values(status=RunStatus.RUNNING.value, updated_at=self.clock())
                .returning(RunRow.id)
            ).scalar_one_or_none()
            if claimed is None:
                raise RuntimeFailure(ErrorCode.INVALID_STATE)
            session.expire_all()
            return self._snapshot(session, self._row(session, identifier))

    def start_step(self, identifier: UUID, spec: StepSpec) -> StepSnapshot:
        """Begin an explicitly bound step, preserving completed checkpoint data."""
        with self._session() as session:
            run = self._row(session, identifier)
            step = self._step(session, identifier, spec.id)
            if step.spec != spec.model_dump(mode="json"):
                raise RuntimeFailure(ErrorCode.SCHEMA_DRIFT)
            if run.status != RunStatus.RUNNING:
                raise RuntimeFailure(ErrorCode.INVALID_STATE)
            if step.status in {StepStatus.SUCCEEDED, StepStatus.SKIPPED}:
                return self._step_snapshot(step)
            if step.status not in {StepStatus.QUEUED, StepStatus.FAILED}:
                raise RuntimeFailure(ErrorCode.INVALID_STATE)
            step.status = StepStatus.RUNNING.value
            step.attempts += 1
            step.started_at = self.clock()
            step.finished_at = None
            step.error_code = None
            return self._step_snapshot(step)

    def checkpoint(
        self,
        identifier: UUID,
        step_id: str,
        output: JsonValue,
        *,
        status: StepStatus = StepStatus.SUCCEEDED,
        error_code: ErrorCode | None = None,
    ) -> StepSnapshot:
        """Persist one terminal attempt result; identical successful replay is safe."""
        with self._session() as session:
            run = self._row(session, identifier)
            step = self._step(session, identifier, step_id)
            safe_output = sanitized(output)
            if step.status in {StepStatus.SUCCEEDED, StepStatus.SKIPPED}:
                if step.status != status or step.output != safe_output:
                    raise RuntimeFailure(ErrorCode.IDEMPOTENCY_CONFLICT)
                return self._step_snapshot(step)
            if (
                run.status != RunStatus.RUNNING
                or step.status != StepStatus.RUNNING
                or status in {StepStatus.QUEUED, StepStatus.RUNNING}
            ):
                raise RuntimeFailure(ErrorCode.INVALID_STATE)
            step.status = status.value
            step.output = safe_output
            step.error_code = error_code.value if error_code else None
            step.finished_at = self.clock()
            run.updated_at = self.clock()
            return self._step_snapshot(step)

    def finish(
        self,
        identifier: UUID,
        output: JsonValue,
        *,
        artifacts: Sequence[ArtifactRef] = (),
    ) -> RunSnapshot:
        """Complete a running workflow; artifacts remain separately owned files."""
        with self._session() as session:
            run = self._row(session, identifier)
            if run.status != RunStatus.RUNNING:
                raise RuntimeFailure(ErrorCode.INVALID_STATE)
            unfinished = session.scalar(
                select(StepRow.id)
                .where(
                    StepRow.run_id == run.id,
                    StepRow.status.notin_(
                        [StepStatus.SUCCEEDED.value, StepStatus.SKIPPED.value]
                    ),
                )
                .limit(1)
            )
            if unfinished is not None:
                raise RuntimeFailure(ErrorCode.INVALID_STATE)
            run.status = RunStatus.SUCCEEDED.value
            run.output = sanitized(output)
            run.artifacts = [artifact.model_dump(mode="json") for artifact in artifacts]
            run.updated_at = self.clock()
            return self._snapshot(session, run)

    def fail(self, identifier: UUID, code: ErrorCode) -> RunSnapshot:
        """Record a public failure category without private exception contents."""
        with self._session() as session:
            run = self._row(session, identifier)
            if run.status != RunStatus.RUNNING:
                raise RuntimeFailure(ErrorCode.INVALID_STATE)
            run.status = RunStatus.FAILED.value
            run.error_code = code.value
            run.updated_at = self.clock()
            return self._snapshot(session, run)

    def cancel(self, identifier: UUID) -> RunSnapshot:
        """Cancel queued/running work; no completed outputs are deleted."""
        with self._session() as session:
            run = self._row(session, identifier)
            if run.status not in {RunStatus.QUEUED, RunStatus.RUNNING}:
                raise RuntimeFailure(ErrorCode.INVALID_STATE)
            run.status = RunStatus.CANCELLED.value
            run.error_code = ErrorCode.CANCELLED.value
            run.updated_at = self.clock()
            return self._snapshot(session, run)

    def recover(self, identifier: UUID) -> RunSnapshot:
        """Explicitly requeue interruption/failure while keeping completed steps.

        Checkpoint reuse does not make arbitrary external effects exactly-once:
        a crash between an effect and its checkpoint can require domain recovery.
        """
        with self._session() as session:
            run = self._row(session, identifier)
            if run.status not in {
                RunStatus.RUNNING,
                RunStatus.FAILED,
                RunStatus.CANCELLED,
            }:
                raise RuntimeFailure(ErrorCode.INVALID_STATE)
            for step in session.scalars(
                select(StepRow).where(StepRow.run_id == run.id)
            ):
                if step.status not in {StepStatus.SUCCEEDED, StepStatus.SKIPPED}:
                    step.status = StepStatus.QUEUED.value
                    step.output = None
                    step.error_code = None
                    step.started_at = None
                    step.finished_at = None
            run.status = RunStatus.QUEUED.value
            run.error_code = None
            run.output = None
            run.updated_at = self.clock()
            return self._snapshot(session, run)
