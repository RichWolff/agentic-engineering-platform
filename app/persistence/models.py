"""SQLAlchemy rows for immutable run inputs and resumable step checkpoints."""

from datetime import datetime

from pydantic import JsonValue
from sqlalchemy import JSON, DateTime, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    """Metadata shared by the packaged Alembic revisions."""


class RunRow(Base):
    """A local owner's operational run; not a multi-user authorization boundary."""

    __tablename__ = "runs"
    __table_args__ = (
        UniqueConstraint(
            "owner",
            "workflow_id",
            "workflow_version",
            "idempotency_key",
            name="uq_run_idempotency",
        ),
    )
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    trace_id: Mapped[str] = mapped_column(String(36))
    owner: Mapped[str] = mapped_column(String(128))
    workflow_id: Mapped[str] = mapped_column(String(96))
    workflow_version: Mapped[str] = mapped_column(String(64))
    idempotency_key: Mapped[str | None] = mapped_column(String(256), nullable=True)
    status: Mapped[str] = mapped_column(String(16))
    request: Mapped[dict[str, JsonValue]] = mapped_column(JSON)
    configuration: Mapped[dict[str, JsonValue]] = mapped_column(JSON)
    output: Mapped[JsonValue] = mapped_column(JSON, nullable=True)
    artifacts: Mapped[list[dict[str, JsonValue]]] = mapped_column(JSON, default=list)
    error_code: Mapped[str | None] = mapped_column(String(64), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))


class StepRow(Base):
    """An immutable step specification and its latest attempt/checkpoint."""

    __tablename__ = "steps"
    run_id: Mapped[str] = mapped_column(
        ForeignKey("runs.id", ondelete="CASCADE"), primary_key=True
    )
    id: Mapped[str] = mapped_column(String(96), primary_key=True)
    position: Mapped[int] = mapped_column(Integer)
    spec: Mapped[dict[str, JsonValue]] = mapped_column(JSON)
    status: Mapped[str] = mapped_column(String(16))
    attempts: Mapped[int] = mapped_column(Integer, default=0)
    output: Mapped[JsonValue] = mapped_column(JSON, nullable=True)
    error_code: Mapped[str | None] = mapped_column(String(64), nullable=True)
    started_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    finished_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
