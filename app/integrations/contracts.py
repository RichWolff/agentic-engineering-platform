"""Capability-specific extension ports; no business-platform SDK or query engine."""

from collections.abc import AsyncIterator
from datetime import UTC, datetime
from typing import Literal, Protocol
from uuid import UUID, uuid4

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, JsonValue


class IntegrationRecord(BaseModel):
    """Validate exchanged records while keeping arbitrary payloads as JSON data."""

    model_config = ConfigDict(extra="forbid", frozen=True, hide_input_in_errors=True)


class IntegrationMetadata(IntegrationRecord):
    """Identify an adapter, version, offered capabilities, and required permissions."""

    id: str = Field(pattern=r"^[a-z][a-z0-9.-]{0,127}$")
    version: str = "1.0.0"
    capabilities: frozenset[str]
    permissions: frozenset[str]
    synthetic: bool = False


class IntegrationHealth(IntegrationRecord):
    """Report lifecycle state without probing an unrelated external service."""

    status: Literal["ready", "closed"]
    synthetic: bool


class DataRecord(IntegrationRecord):
    """One typed synthetic document/row and its explicit provenance."""

    key: str = Field(min_length=1, max_length=128)
    values: dict[str, JsonValue]
    provenance: str = "synthetic://fixture"


class SearchRequest(IntegrationRecord):
    """Bound a text search and its offset checkpoint."""

    query: str = Field(min_length=1, max_length=256)
    limit: int = Field(default=20, gt=0, le=100)
    cursor: int = Field(default=0, ge=0)


class DataQuery(IntegrationRecord):
    """Use exact JSON field predicates, not executable SQL or expressions."""

    filters: dict[str, JsonValue] = Field(default_factory=dict)
    limit: int = Field(default=20, gt=0, le=100)
    cursor: int = Field(default=0, ge=0)


class DataPage(IntegrationRecord):
    """Return bounded data and a checkpoint for the next synthetic page."""

    records: list[DataRecord]
    next_cursor: int | None = None


class WriteRequest(IntegrationRecord):
    """Describe one explicitly authorized synthetic write with an idempotency key."""

    key: str = Field(min_length=1, max_length=128)
    values: dict[str, JsonValue]
    idempotency_key: str = Field(min_length=1, max_length=128)


class Event(IntegrationRecord):
    """An in-process event, not authorization to send an external notification."""

    id: UUID = Field(default_factory=uuid4)
    version: str = "1.0.0"
    kind: str = Field(pattern=r"^[a-z][a-z0-9.-]{0,127}$")
    payload: dict[str, JsonValue]
    occurred_at: AwareDatetime = Field(default_factory=lambda: datetime.now(UTC))


class LifecyclePort(Protocol):
    """Expose a managed lifecycle only for adapters that own a connection/state."""

    metadata: IntegrationMetadata

    async def start(self) -> None:
        """Explicitly enable the owned integration resource."""
        ...

    async def close(self) -> None:
        """Release only this adapter's owned resources."""
        ...

    async def health(self) -> IntegrationHealth:
        """Describe current lifecycle state without exposing configuration."""
        ...


class SearchPort(Protocol):
    """Search/read/write are separate capabilities; unsupported ones are not required."""

    async def search(self, request: SearchRequest) -> DataPage:
        """Search documents using a bounded typed request."""
        ...


class ReadPort(Protocol):
    """Read one known record without assuming search or mutation support."""

    async def read(self, key: str) -> DataRecord:
        """Read an available record or return a safe not-found failure."""
        ...


class WritePort(Protocol):
    """Mutation is an opt-in capability with explicit idempotency semantics."""

    async def write(self, request: WriteRequest) -> DataRecord:
        """Apply one authorized mutation at most once for its idempotency key."""
        ...


class QueryPort(Protocol):
    """Query a bounded page without making every data source a SQL database."""

    async def query(self, request: DataQuery) -> DataPage:
        """Return rows matching the adapter's documented predicate semantics."""
        ...


class StreamPort(Protocol):
    """Expose an async iterator only where the underlying capability supports it."""

    def stream(self, request: DataQuery) -> AsyncIterator[DataRecord]:
        """Read bounded pages from an explicit checkpoint."""
        ...


class EventPublisher(Protocol):
    """Publish an event without assuming a production messaging connector."""

    async def publish(self, event: Event) -> None:
        """Publish according to this adapter's explicit delivery semantics."""
        ...
