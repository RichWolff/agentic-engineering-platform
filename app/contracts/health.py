"""Define the stable HTTP liveness response."""

from typing import Literal

from pydantic import BaseModel, ConfigDict


class HealthResponse(BaseModel):
    """Report a running process without claiming dependency readiness."""

    model_config = ConfigDict(extra="forbid", frozen=True)
    status: Literal["ok"]


class ReadyResponse(BaseModel):
    """Report readiness of the configured local service, separately from liveness."""

    model_config = ConfigDict(extra="forbid", frozen=True)
    status: Literal["ready"]
