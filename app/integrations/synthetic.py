"""In-memory platform/data/event fixtures; these are not live business adapters."""

from collections.abc import AsyncIterator, Sequence
from hashlib import sha256
import json

from app.integrations.contracts import (
    DataPage,
    DataQuery,
    DataRecord,
    Event,
    IntegrationHealth,
    IntegrationMetadata,
    SearchRequest,
    WriteRequest,
)
from app.integrations.errors import IntegrationError


class _SyntheticLifecycle:
    def __init__(self, *, enabled: bool, metadata: IntegrationMetadata) -> None:
        self.enabled = enabled
        self.metadata = metadata
        self._started = False

    async def start(self) -> None:
        """Open only this enabled in-memory fixture, without network I/O."""
        if not self.enabled:
            raise IntegrationError("disabled")
        self._started = True

    async def close(self) -> None:
        """Close the synthetic lifecycle; there is no production resource to delete."""
        self._started = False

    async def health(self) -> IntegrationHealth:
        """Distinguish ready/closed while labeling the response synthetic."""
        return IntegrationHealth(
            status="ready" if self._started else "closed", synthetic=True
        )

    def _require_started(self) -> None:
        if not self._started:
            raise IntegrationError("not_connected")


class _SyntheticRecords(_SyntheticLifecycle):
    def __init__(
        self,
        *,
        enabled: bool,
        allow_writes: bool,
        records: Sequence[DataRecord],
        metadata: IntegrationMetadata,
    ) -> None:
        super().__init__(enabled=enabled, metadata=metadata)
        self.allow_writes = allow_writes
        self._records = {record.key: record.model_copy(deep=True) for record in records}
        if len(self._records) != len(records):
            raise IntegrationError("invalid_config")
        self._writes: dict[str, tuple[str, DataRecord]] = {}

    async def read(self, key: str) -> DataRecord:
        """Read this fixture's record without passing values to an external API."""
        self._require_started()
        record = self._records.get(key)
        if record is None:
            raise IntegrationError("not_found")
        return record.model_copy(deep=True)

    async def write(self, request: WriteRequest) -> DataRecord:
        """Apply explicitly enabled in-memory writes with conflict detection."""
        self._require_started()
        if not self.allow_writes:
            raise IntegrationError("unapproved")
        fingerprint = sha256(
            json.dumps(
                {"key": request.key, "values": request.values},
                sort_keys=True,
                separators=(",", ":"),
            ).encode()
        ).hexdigest()
        existing = self._writes.get(request.idempotency_key)
        if existing:
            if existing[0] != fingerprint:
                raise IntegrationError("idempotency_conflict")
            return existing[1].model_copy(deep=True)
        if len(self._writes) >= 1000:
            raise IntegrationError("limit_exceeded")
        record = DataRecord(key=request.key, values=request.values).model_copy(
            deep=True
        )
        self._records[record.key] = record
        self._writes[request.idempotency_key] = (fingerprint, record)
        return record.model_copy(deep=True)

    @staticmethod
    def _page(records: list[DataRecord], cursor: int, limit: int) -> DataPage:
        end = cursor + limit
        return DataPage(
            records=[record.model_copy(deep=True) for record in records[cursor:end]],
            next_cursor=end if end < len(records) else None,
        )


class SyntheticPlatform(_SyntheticRecords):
    """Synthetic search/read and opt-in writes; no real platform SDK or credentials."""

    def __init__(
        self,
        *,
        enabled: bool = False,
        allow_writes: bool = False,
        records: Sequence[DataRecord] = (),
    ) -> None:
        permissions = {"platform.search", "platform.read"} | (
            {"platform.write"} if allow_writes else set()
        )
        super().__init__(
            enabled=enabled,
            allow_writes=allow_writes,
            records=records,
            metadata=IntegrationMetadata(
                id="synthetic.platform",
                capabilities=frozenset(permissions),
                permissions=frozenset(permissions),
                synthetic=True,
            ),
        )

    async def search(self, request: SearchRequest) -> DataPage:
        """Search fixture JSON text using case-insensitive substring matching."""
        self._require_started()
        records = [
            record
            for record in self._records.values()
            if request.query.casefold()
            in json.dumps(record.values, sort_keys=True).casefold()
        ]
        return self._page(records, request.cursor, request.limit)


class SyntheticData(_SyntheticRecords):
    """Synthetic typed query/read/stream and opt-in writes; no external database."""

    def __init__(
        self,
        *,
        enabled: bool = False,
        allow_writes: bool = False,
        records: Sequence[DataRecord] = (),
    ) -> None:
        permissions = {"data.query", "data.read", "data.stream"} | (
            {"data.write"} if allow_writes else set()
        )
        super().__init__(
            enabled=enabled,
            allow_writes=allow_writes,
            records=records,
            metadata=IntegrationMetadata(
                id="synthetic.data",
                capabilities=frozenset(permissions),
                permissions=frozenset(permissions),
                synthetic=True,
            ),
        )

    async def query(self, request: DataQuery) -> DataPage:
        """Apply exact JSON field matches, returning a bounded offset checkpoint."""
        self._require_started()
        records = [
            record
            for record in self._records.values()
            if all(
                record.values.get(key) == value
                for key, value in request.filters.items()
            )
        ]
        return self._page(records, request.cursor, request.limit)

    async def stream(self, request: DataQuery) -> AsyncIterator[DataRecord]:
        """Yield on demand from bounded pages; cancellation follows the caller."""
        cursor = request.cursor
        while True:
            page = await self.query(request.model_copy(update={"cursor": cursor}))
            for record in page.records:
                yield record
            if page.next_cursor is None:
                return
            cursor = page.next_cursor


class InProcessEvents(_SyntheticLifecycle):
    """Bounded in-memory event capture, with no production notification connector."""

    def __init__(self, *, enabled: bool = False, max_events: int = 1000) -> None:
        if not 1 <= max_events <= 10000:
            raise IntegrationError("invalid_config")
        super().__init__(
            enabled=enabled,
            metadata=IntegrationMetadata(
                id="synthetic.events",
                capabilities=frozenset({"events.publish"}),
                permissions=frozenset({"events.publish"}),
                synthetic=True,
            ),
        )
        self.max_events = max_events
        self._published: dict[str, Event] = {}
        self._pending: list[Event] = []

    async def publish(self, event: Event) -> None:
        """Capture once per ID; conflicting duplicate data and capacity overflow fail."""
        self._require_started()
        identifier = str(event.id)
        previous = self._published.get(identifier)
        if previous is not None:
            if previous != event:
                raise IntegrationError("idempotency_conflict")
            return
        if len(self._published) >= self.max_events:
            raise IntegrationError("limit_exceeded")
        self._published[identifier] = event.model_copy(deep=True)
        self._pending.append(event.model_copy(deep=True))

    async def drain(self) -> list[Event]:
        """Return pending local events; deduplication remains bounded by total capacity."""
        self._require_started()
        result, self._pending = self._pending, []
        return result
