"""Write generated files to user-selected storage and return typed references."""

import os
from pathlib import Path
import tempfile
from uuid import UUID, uuid4

from app.config.artifacts import ArtifactSettings
from app.contracts.artifacts import ArtifactRef


class ArtifactStore:
    """A local-filesystem starting point that can be replaced by object storage.

    Content is opaque: callers sanitize it before writing. The user owns access,
    backup, and deletion. History retention never deletes referenced artifacts.
    Use a user-owned root; checks do not defend against hostile concurrent edits.
    """

    def __init__(self, settings: ArtifactSettings, *, repository_root: Path) -> None:
        self.settings = settings
        self.repository_root = repository_root.resolve()
        self.root = settings.root.resolve() if settings.root else None
        if settings.enabled:
            self._directory()

    def _directory(self) -> Path:
        if (
            self.root is None
            or self.settings.root is None
            or self.settings.project is None
        ):
            raise ValueError("artifact location is not configured")
        directory = self.root / self.settings.project / "artifacts"
        if (
            self.settings.root.resolve() != self.root
            or directory.resolve() != directory
        ):
            raise ValueError("artifact root or namespace changed through a symlink")
        if (
            self.root == Path(self.root.anchor)
            or directory.is_relative_to(self.repository_root)
            or self.root.is_relative_to(self.repository_root)
        ):
            raise ValueError(
                "artifacts must live outside the repository in a dedicated root"
            )
        if any(
            (parent / ".git").is_file() or (parent / ".git/HEAD").is_file()
            for parent in (directory, *directory.parents)
        ):
            raise ValueError("artifacts must live outside Git checkouts")
        return directory

    def write_text(
        self, content: str, *, media_type: str = "text/plain"
    ) -> ArtifactRef | None:
        """Save UTF-8 content, or return None without writing when disabled."""
        return self.write_bytes(content.encode("utf-8"), media_type=media_type)

    def write_bytes(self, content: bytes, *, media_type: str) -> ArtifactRef | None:
        """Atomically save bytes under a generated UUID and return their reference."""
        if not self.settings.enabled:
            return None
        directory = self._directory()
        identifier = uuid4()
        destination = directory / str(identifier)
        reference = ArtifactRef(
            id=identifier,
            uri=destination.as_uri(),
            media_type=media_type,
            size_bytes=len(content),
        )
        directory.mkdir(mode=0o700, parents=True, exist_ok=True)
        self._directory()
        descriptor, name = tempfile.mkstemp(prefix=".artifact-", dir=directory)
        temporary = Path(name)
        try:
            with os.fdopen(descriptor, "wb") as stream:
                stream.write(content)
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(temporary, destination)
        finally:
            temporary.unlink(missing_ok=True)
        return reference

    def read(self, identifier: UUID) -> bytes:
        """Read this project's artifact by ID; disabled or absent storage fails."""
        if not self.settings.enabled:
            raise FileNotFoundError("artifact storage is disabled")
        path = self._directory() / str(UUID(str(identifier)))
        if path.is_symlink():
            raise ValueError("artifact files cannot be symlinks")
        return path.read_bytes()
