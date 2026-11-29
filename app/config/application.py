"""Load optional explicit TOML composition without loading a dotenv file."""

from pathlib import Path
import tomllib

from app.config.persistence import PersistenceSettings
from app.config.runtime import AppSettings


def _read_configuration(path: Path) -> dict[str, object]:
    if path.stat().st_size > 128 * 1024:
        raise ValueError("configuration limit exceeded")
    data: dict[str, object] = tomllib.loads(path.read_text())

    def reject_secrets(value: object) -> None:
        if isinstance(value, dict):
            if {"api_key", "database_url", "token", "authorization"} & value.keys():
                raise ValueError("use environment credentials")
            for item in value.values():
                reject_secrets(item)
        elif isinstance(value, list):
            for item in value:
                reject_secrets(item)

    reject_secrets(data)
    return data


def load_settings(path: Path | None = None) -> AppSettings:
    """Read a bounded nonsecret config; credentials remain environment references."""
    settings = (
        AppSettings()
        if path is None
        else AppSettings.model_validate(_read_configuration(path))
    )
    settings.selected_model()
    return settings


def load_state_settings(path: Path | None = None) -> PersistenceSettings:
    """Read only operational state so missing model credentials cannot block recovery."""
    if path is None:
        return PersistenceSettings()
    return PersistenceSettings.model_validate(
        _read_configuration(path).get("state", {})
    )
