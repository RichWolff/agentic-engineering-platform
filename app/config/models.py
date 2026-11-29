"""Configure optional providers without creating an agent or invoking a model."""

from __future__ import annotations

from typing import TYPE_CHECKING, Literal, Self

from pydantic import Field, HttpUrl, SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

if TYPE_CHECKING:
    from pydantic_ai.models import Model


class ModelSettings(BaseSettings):
    """Read explicit application model choices; credentials never serialize."""

    model_config = SettingsConfigDict(
        env_prefix="SCAFFOLD_MODEL_",
        str_strip_whitespace=True,
        extra="forbid",
        hide_input_in_errors=True,
    )
    provider: Literal["openai", "anthropic", "openai-compatible"] | None = None
    model: str | None = Field(default=None, min_length=1)
    api_key: SecretStr | None = Field(default=None, exclude=True, repr=False)
    base_url: HttpUrl | None = None

    @model_validator(mode="after")
    def validate_selection(self) -> Self:
        """Require deliberate configuration when any provider is selected."""
        if self.provider is None:
            if (
                self.model is not None
                or self.api_key is not None
                or self.base_url is not None
            ):
                raise ValueError("select provider explicitly")
            return self
        if not self.model:
            raise ValueError("select a model explicitly")
        if self.provider in {"openai", "anthropic"} and (
            self.api_key is None or not self.api_key.get_secret_value().strip()
        ):
            raise ValueError("hosted provider requires an explicit API key")
        if self.provider == "openai-compatible" and self.base_url is None:
            raise ValueError("compatible provider requires an explicit base URL")
        if self.base_url and (
            self.base_url.username
            or self.base_url.password
            or self.base_url.query
            or self.base_url.fragment
        ):
            raise ValueError(
                "base URL cannot contain credentials, query parameters, or fragments"
            )
        return self


def build_model(settings: ModelSettings) -> Model:
    """Construct a configured Pydantic AI model; never send a request.

    Install the optional models dependency group first. The future caller owns
    provider client lifecycle. Adding a provider means adding a tested adapter
    here and its SDK dependency, not changing task or history contracts.
    """
    if settings.provider is None or settings.model is None:
        raise ValueError("provider and model must be configured before construction")
    try:
        from pydantic_ai.models.anthropic import AnthropicModel
        from pydantic_ai.models.openai import OpenAIChatModel
        from pydantic_ai.providers.anthropic import AnthropicProvider
        from pydantic_ai.providers.openai import OpenAIProvider
    except ImportError as error:
        raise RuntimeError(
            "install optional providers with uv sync --group models"
        ) from error
    key = settings.api_key.get_secret_value() if settings.api_key else None
    url = str(settings.base_url) if settings.base_url else None
    if settings.provider == "anthropic":
        return AnthropicModel(
            settings.model, provider=AnthropicProvider(api_key=key, base_url=url)
        )
    # A non-secret sentinel keeps local keyless endpoints from falling back to
    # credentials in the host environment. It is never a hosted default key.
    return OpenAIChatModel(
        settings.model,
        provider=OpenAIProvider(api_key=key or "local-endpoint-no-auth", base_url=url),
    )
