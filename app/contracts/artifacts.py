"""References to externally stored outputs, separate from run metadata."""

from uuid import UUID

from pydantic import Field

from app.contracts.records import Record


class ArtifactRef(Record):
    """Identify saved content without embedding it in a run-history record."""

    id: UUID
    uri: str
    media_type: str = Field(min_length=1)
    size_bytes: int = Field(ge=0)
