"""Compose the HTTP service without opening connections at import time."""

from fastapi import FastAPI

from app.api.health import router


def create_app() -> FastAPI:
    """Create an independent service instance for a server or test client."""
    application = FastAPI(title="Agentic Project", version="0.1.0")
    application.include_router(router)
    return application


app = create_app()
