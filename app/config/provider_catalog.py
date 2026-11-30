"""Load a private, local catalog of provider model IDs for CLI selection."""

from __future__ import annotations

from typing import Literal

from pydantic import Field, HttpUrl, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

from app.config.models import ModelSettings

ProviderName = Literal["openai", "anthropic", "ollama"]


class ProviderCatalog(BaseSettings):
    """Configured provider model lists and credentials read from a local dotenv."""

    model_config = SettingsConfigDict(
        env_prefix="SCAFFOLD_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        hide_input_in_errors=True,
    )

    openai_models: str = ""
    openai_api_key: SecretStr | None = None
    anthropic_models: str = ""
    anthropic_api_key: SecretStr | None = None
    ollama_models: str = ""
    ollama_base_url: HttpUrl = Field(
        default="http://127.0.0.1:11434/v1", validate_default=True
    )

    def models_for(self, provider: ProviderName) -> tuple[str, ...]:
        """Return the unique, nonempty model IDs configured for a provider."""
        raw = getattr(self, f"{provider}_models")
        return tuple(
            dict.fromkeys(item.strip() for item in raw.split(",") if item.strip())
        )

    def select(self, provider: ProviderName, model: str) -> ModelSettings:
        """Resolve a listed model and its provider credentials without fallback."""
        if model not in self.models_for(provider):
            raise ValueError("model is not configured for the selected provider")
        if provider == "ollama":
            return ModelSettings(
                provider="openai-compatible",
                model=model,
                base_url=self.ollama_base_url,
            )
        return ModelSettings(
            provider=provider,
            model=model,
            api_key=getattr(self, f"{provider}_api_key"),
        )
