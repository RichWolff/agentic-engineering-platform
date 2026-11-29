"""Stable integration error categories without raw transport or record values."""


class IntegrationError(RuntimeError):
    """Expose a safe category instead of credentials, URLs, or provider exceptions."""

    def __init__(self, code: str) -> None:
        self.code = code
        messages = {
            "disabled": "Integration is disabled.",
            "invalid_config": "Integration configuration is invalid or not approved.",
            "not_connected": "Integration has no active connection.",
            "connection_failed": "Integration connection failed.",
            "timeout": "Integration operation exceeded its deadline.",
            "unapproved": "The capability has not been approved.",
            "schema_changed": "The capability changed and needs a new approval.",
            "invalid_input": "Capability input does not match its approved schema.",
            "invalid_output": "Capability output does not match its declared schema.",
            "limit_exceeded": "Integration resource limit exceeded.",
            "not_found": "The requested integration record was not found.",
            "idempotency_conflict": "The idempotency key already names different content.",
        }
        super().__init__(messages.get(code, "Integration operation failed."))
