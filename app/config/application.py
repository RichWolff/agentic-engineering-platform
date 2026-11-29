"""Load optional explicit TOML composition without loading a dotenv file."""

from pathlib import Path
import tomllib

from app.config.runtime import AppSettings


def load_settings(path: Path | None = None) -> AppSettings:
    """Read a bounded nonsecret config; credentials remain environment references."""
    if path is None:
        settings = AppSettings()
    else:
        if path.stat().st_size > 128 * 1024:
            raise ValueError("configuration limit exceeded")
        data = tomllib.loads(path.read_text())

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
        settings = AppSettings.model_validate(data)
    settings.selected_model()
    return settings
