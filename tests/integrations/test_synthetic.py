"""Exercise capability-specific synthetic adapters without a business connector."""

import asyncio

import pytest

from app.integrations.contracts import (
    DataQuery,
    DataRecord,
    Event,
    SearchRequest,
    WriteRequest,
)
from app.integrations.mcp.contracts import IntegrationError
from app.integrations.synthetic import InProcessEvents, SyntheticData, SyntheticPlatform


def test_synthetic_platform_has_explicit_lifecycle_and_read_permissions() -> None:
    """Disabled/closed adapters cannot search or write an external platform."""

    async def scenario() -> None:
        disabled = SyntheticPlatform()
        with pytest.raises(IntegrationError) as failure:
            await disabled.start()
        assert failure.value.code == "disabled"
        platform = SyntheticPlatform(
            enabled=True,
            records=[DataRecord(key="one", values={"title": "Reference report"})],
        )
        await platform.start()
        assert (await platform.health()).status == "ready"
        result = await platform.search(SearchRequest(query="reference"))
        assert result.records[0].key == "one"
        assert platform.metadata.synthetic
        with pytest.raises(IntegrationError) as denied:
            await platform.write(
                WriteRequest(
                    key="two",
                    values={"title": "Unapproved"},
                    idempotency_key="write-one",
                )
            )
        assert denied.value.code == "unapproved"
        await platform.close()
        assert (await platform.health()).status == "closed"
        with pytest.raises(IntegrationError):
            await platform.read("one")

    asyncio.run(scenario())


def test_synthetic_data_pagination_stream_and_idempotent_write() -> None:
    """Structured query/checkpoints and synthetic writes need no SQL or real data API."""

    async def scenario() -> None:
        data = SyntheticData(
            enabled=True,
            allow_writes=True,
            records=[
                DataRecord(key=str(i), values={"kind": "fixture"}) for i in range(3)
            ],
        )
        await data.start()
        page = await data.query(DataQuery(filters={"kind": "fixture"}, limit=2))
        assert [row.key for row in page.records] == ["0", "1"]
        assert page.next_cursor == 2
        assert [
            row.key
            async for row in data.stream(
                DataQuery(filters={"kind": "fixture"}, cursor=2)
            )
        ] == ["2"]
        request = WriteRequest(
            key="new", values={"kind": "example"}, idempotency_key="same-write"
        )
        assert await data.write(request) == await data.write(request)
        assert (await data.read("new")).values == {"kind": "example"}
        with pytest.raises(IntegrationError) as failure:
            await data.write(request.model_copy(update={"values": {"kind": "changed"}}))
        assert failure.value.code == "idempotency_conflict"
        await data.close()

    asyncio.run(scenario())


def test_in_process_events_are_bounded_and_do_not_notify_external_services() -> None:
    """A synthetic publisher records events once and reports explicit capacity limits."""

    async def scenario() -> None:
        events = InProcessEvents(enabled=True, max_events=1)
        await events.start()
        event = Event(
            kind="research.completed", payload={"artifact": "fixture-reference"}
        )
        await events.publish(event)
        await events.publish(event)
        with pytest.raises(IntegrationError) as failure:
            await events.publish(Event(kind="research.completed", payload={}))
        assert failure.value.code == "limit_exceeded"
        assert await events.drain() == [event]
        assert await events.drain() == []
        await events.close()

    asyncio.run(scenario())


def test_synthetic_duplicates_missing_rows_and_event_conflicts_fail_safely() -> None:
    """Synthetic error contracts remain useful without a real connector."""
    row = DataRecord(key="one", values={})
    with pytest.raises(IntegrationError) as failure:
        SyntheticData(records=[row, row])
    assert failure.value.code == "invalid_config"
    with pytest.raises(IntegrationError):
        InProcessEvents(max_events=0)

    async def scenario() -> None:
        data = SyntheticData(enabled=True)
        await data.start()
        with pytest.raises(IntegrationError) as failure:
            await data.read("absent")
        assert failure.value.code == "not_found"
        events = InProcessEvents(enabled=True)
        await events.start()
        event = Event(kind="fixture.event", payload={"value": 1})
        await events.publish(event)
        with pytest.raises(IntegrationError) as failure:
            await events.publish(event.model_copy(update={"payload": {"value": 2}}))
        assert failure.value.code == "idempotency_conflict"
        await events.close()
        await data.close()

    asyncio.run(scenario())
