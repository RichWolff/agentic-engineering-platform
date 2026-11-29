"""Verify the public service health and discovery contracts over ASGI."""

import pytest
from httpx import ASGITransport, AsyncClient, Response

from app.main import create_app


@pytest.fixture
def anyio_backend() -> str:
    """Use the service's asyncio backend without requiring a second runtime."""
    return "asyncio"


async def get(path: str) -> Response:
    """Request an isolated application through an in-process ASGI transport."""
    async with AsyncClient(
        transport=ASGITransport(app=create_app()), base_url="http://test"
    ) as client:
        return await client.get(path)


@pytest.mark.anyio
async def test_health_returns_typed_status() -> None:
    """Operators receive a stable response without external dependencies."""
    response = await get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


@pytest.mark.anyio
async def test_openapi_describes_health_contract() -> None:
    """Clients can discover the health endpoint and its response schema."""
    response = await get("/openapi.json")
    assert response.status_code == 200
    schema = response.json()
    assert "/health" in schema["paths"]
    assert (
        schema["components"]["schemas"]["HealthResponse"]["properties"]["status"][
            "const"
        ]
        == "ok"
    )


@pytest.mark.anyio
async def test_interactive_docs_are_available() -> None:
    """Developers can explore the API using the built-in documentation."""
    response = await get("/docs")
    assert response.status_code == 200
    assert "Swagger UI" in response.text


@pytest.mark.anyio
async def test_root_leads_to_interactive_docs() -> None:
    """Opening the advertised service URL gives a useful API starting point."""
    response = await get("/")
    assert response.status_code == 307
    assert response.headers["location"] == "/docs"
    destination = await get(response.headers["location"])
    assert destination.status_code == 200
    assert "Swagger UI" in destination.text
