"""Categorized public runtime failures without private exception content."""

from app.contracts.runtime import ErrorCode


class RuntimeFailure(Exception):
    """Expose a stable category instead of propagating an adapter's error text."""

    def __init__(self, code: ErrorCode) -> None:
        self.code = code
        super().__init__(code.value)
