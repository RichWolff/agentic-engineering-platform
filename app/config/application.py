"""Load optional explicit TOML composition without loading a dotenv file."""

from pathlib import Path
import tomllib

from app.config.persistence import PersistenceSettings
from app.config.models import ModelSettings
from app.config.provider_catalog import ProviderCatalog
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


def load_settings(
    path: Path | None = None,
    *,
    validate_model: bool = True,
    model_override: ModelSettings | None = None,
) -> AppSettings:
    """Read a bounded nonsecret config; credentials remain environment references."""
    if path is None:
        settings = (
            AppSettings()
            if model_override is None
            else AppSettings(model=model_override)
        )
    else:
        data = _read_configuration(path)
        if model_override is not None:
            data["model"] = model_override
        settings = AppSettings.model_validate(data)
    if validate_model:
        settings.selected_model()
    return settings


def load_provider_catalog(env_file: Path | None = None) -> ProviderCatalog:
    """Load provider model lists from `.env` and explicit process environment."""
    return ProviderCatalog(_env_file=env_file or ".env")  # type: ignore[call-arg]


def load_state_settings(path: Path | None = None) -> PersistenceSettings:
    """Read only operational state so missing model credentials cannot block recovery."""
    if path is None:
        return PersistenceSettings()
    return PersistenceSettings.model_validate(
        _read_configuration(path).get("state", {})
    )
