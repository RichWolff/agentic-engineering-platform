"""Common validation rules for exchanged scaffold records."""

from pydantic import BaseModel, ConfigDict


class Record(BaseModel):
    """Reject unknown fields and keep validated boundary records immutable."""

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        str_strip_whitespace=True,
        hide_input_in_errors=True,
    )


def relative_path(value: str) -> str:
    """Accept a nonempty POSIX path relative to the checkout, without traversal."""
    if (
        not value
        or value.startswith("/")
        or "\\" in value
        or ":" in value
        or any(part in {"", ".", ".."} for part in value.split("/"))
    ):
        raise ValueError("paths must be relative POSIX paths without traversal")
    return value
