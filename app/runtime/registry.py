"""Explicit versioned metadata and Pydantic AI tools, with no auto-discovery."""

import json

from pydantic_ai import Tool

from app.contracts.runtime import CapabilityManifest, ErrorCode
from app.runtime.errors import RuntimeFailure


def tool_name(identifier: str) -> str:
    """Map qualified capability IDs to provider-safe tool names."""
    return identifier.replace(".", "__").replace("-", "_")


def canonical_schema(schema: object) -> str:
    """Compare schema meaning after SDK removal of descriptive model titles."""

    def strip(value: object) -> object:
        if isinstance(value, dict):
            return {key: strip(item) for key, item in value.items() if key != "title"}
        if isinstance(value, list):
            return [strip(item) for item in value]
        return value

    return json.dumps(strip(schema), sort_keys=True, separators=(",", ":"))


class CapabilityRegistry:
    """Register explicit versions; selecting an ambiguous ID is an error."""

    def __init__(self) -> None:
        self._manifests: dict[tuple[str, str], CapabilityManifest] = {}

    def register(self, manifest: CapabilityManifest) -> None:
        """Reject duplicate IDs/versions rather than replacing trusted metadata."""
        key = (manifest.id, manifest.version)
        if key in self._manifests:
            raise RuntimeFailure(ErrorCode.DUPLICATE_CAPABILITY)
        self._manifests[key] = manifest.model_copy(deep=True)

    def get(self, identifier: str, version: str | None = None) -> CapabilityManifest:
        """Resolve exactly one version; no implicit latest-version selection."""
        matches = [
            manifest
            for (name, number), manifest in self._manifests.items()
            if name == identifier and (version is None or version == number)
        ]
        if not matches:
            raise RuntimeFailure(ErrorCode.UNKNOWN_CAPABILITY)
        if len(matches) != 1:
            raise RuntimeFailure(ErrorCode.AMBIGUOUS_CAPABILITY)
        return matches[0].model_copy(deep=True)

    def list(self, *, kind: str | None = None) -> list[CapabilityManifest]:
        """Return deterministic copies for offline discovery and documentation."""
        return [
            manifest.model_copy(deep=True)
            for _, manifest in sorted(self._manifests.items())
            if kind is None or manifest.kind == kind
        ]


class ToolRegistry[DepsT]:
    """Keep SDK tools behind separately checked metadata and permissions."""

    def __init__(self) -> None:
        self.capabilities = CapabilityRegistry()
        self._tools: dict[tuple[str, str], Tool[DepsT]] = {}
        self._names: dict[str, str] = {}

    def register(self, manifest: CapabilityManifest, tool: Tool[DepsT]) -> None:
        """Check manifest/signature drift before exposing an implementation."""
        if (
            manifest.kind != "tool"
            or tool.name != tool_name(manifest.id)
            or len(tool.name) > 64
        ):
            raise RuntimeFailure(ErrorCode.SCHEMA_DRIFT)
        if canonical_schema(tool.function_schema.json_schema) != canonical_schema(
            manifest.input_schema
        ):
            raise RuntimeFailure(ErrorCode.SCHEMA_DRIFT)
        if tool.function_schema.return_schema is None or canonical_schema(
            tool.function_schema.return_schema
        ) != canonical_schema(manifest.output_schema):
            raise RuntimeFailure(ErrorCode.SCHEMA_DRIFT)
        if tool.name in self._names and self._names[tool.name] != manifest.id:
            raise RuntimeFailure(ErrorCode.DUPLICATE_CAPABILITY)
        self.capabilities.register(manifest)
        tool.timeout = manifest.timeout_seconds
        tool.max_retries = 1 if manifest.retryable else 0
        self._tools[(manifest.id, manifest.version)] = tool
        self._names[tool.name] = manifest.id

    def select(
        self,
        identifiers: list[str] | tuple[str, ...],
        *,
        granted_permissions: set[str],
        versions: dict[str, str] | None = None,
    ) -> list[Tool[DepsT]]:
        """Return only selected, authorized tools; discovered is not approved."""
        selected: list[Tool[DepsT]] = []
        for identifier in identifiers:
            manifest = self.capabilities.get(
                identifier, (versions or {}).get(identifier)
            )
            if not set(manifest.permissions).issubset(granted_permissions):
                raise RuntimeFailure(ErrorCode.PERMISSION_DENIED)
            selected.append(self._tools[(identifier, manifest.version)])
        return selected
