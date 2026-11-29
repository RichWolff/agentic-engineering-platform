"""Validate model settings without contacting providers or loading an agent."""

import pytest
from pydantic import HttpUrl, SecretStr, ValidationError

from app.config.models import ModelSettings, build_model


def test_unconfigured_model_is_valid_but_cannot_be_built() -> None:
    """The HTTP starter works without a provider or credential."""
    settings = ModelSettings()
    with pytest.raises(ValueError, match="provider"):
        build_model(settings)


@pytest.mark.parametrize("provider", ["openai", "anthropic"])
def test_remote_provider_requires_explicit_model_and_key(provider: str) -> None:
    """No implicit paid model or credential is selected."""
    with pytest.raises(ValidationError):
        ModelSettings.model_validate({"provider": provider, "model": "test-model"})


def test_credentials_are_not_serialized() -> None:
    """Settings must not leak secrets into history or diagnostics."""
    settings = ModelSettings(
        provider="openai", model="test-model", api_key=SecretStr("unit-test-credential")
    )
    assert "unit-test-credential" not in repr(settings)
    assert "unit-test-credential" not in settings.model_dump_json()


@pytest.mark.parametrize("provider", ["openai", "anthropic", "openai-compatible"])
def test_model_construction_is_offline(
    provider: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Construct each provider while making accidental outbound requests fail."""
    import httpx

    def forbid_request(*args: object, **kwargs: object) -> None:
        raise AssertionError("provider construction attempted a network request")

    monkeypatch.setattr(httpx.AsyncClient, "send", forbid_request)
    monkeypatch.setattr(httpx.Client, "send", forbid_request)
    settings = ModelSettings.model_validate(
        {
            "provider": provider,
            "model": "test-model",
            "api_key": "test-only-placeholder",
            "base_url": (
                "http://localhost:9999/v1" if provider == "openai-compatible" else None
            ),
        }
    )
    model = build_model(settings)
    assert model.model_name == "test-model"


def test_keyless_compatible_provider_ignores_host_key(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A local endpoint must not inherit a hosted credential from the SDK."""
    monkeypatch.setenv("OPENAI_API_KEY", "unrelated-host-key")
    settings = ModelSettings(
        provider="openai-compatible",
        model="local-model",
        base_url=HttpUrl("http://localhost:9999/v1"),
    )
    model = build_model(settings)
    assert model.client.api_key == "local-endpoint-no-auth"  # type: ignore[attr-defined]


def test_model_environment_is_explicit_and_secret_safe(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Read namespaced settings and omit their key from serialized output."""
    monkeypatch.setenv("SCAFFOLD_MODEL_PROVIDER", "openai")
    monkeypatch.setenv("SCAFFOLD_MODEL_MODEL", "chosen-model")
    monkeypatch.setenv("SCAFFOLD_MODEL_API_KEY", "test-environment-key")
    settings = ModelSettings()
    assert settings.model == "chosen-model"
    assert "test-environment-key" not in settings.model_dump_json()


def test_invalid_settings_error_does_not_echo_credentials() -> None:
    """Validation errors cannot include their full raw input mapping."""
    with pytest.raises(ValidationError) as failure:
        ModelSettings.model_validate(
            {"provider": "openai", "api_key": "test-private-key"}
        )
    assert "test-private-key" not in str(failure.value)


@pytest.mark.parametrize(
    "url",
    [
        "https://name:pass@example.com",
        "https://example.com/?key=secret",
        "https://example.com/#secret",
    ],
)
def test_provider_url_cannot_embed_secrets(url: str) -> None:
    """Credentials belong in the dedicated secret field, not a visible URL."""
    with pytest.raises(ValidationError):
        ModelSettings.model_validate(
            {"provider": "openai-compatible", "model": "local", "base_url": url}
        )


def test_optional_sdk_missing_has_actionable_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Core startup needs no SDK, and explicit construction explains installation."""
    import sys

    monkeypatch.setitem(sys.modules, "pydantic_ai.models.anthropic", None)
    settings = ModelSettings(
        provider="openai", model="test-model", api_key=SecretStr("test-only-key")
    )
    with pytest.raises(RuntimeError, match="group models"):
        build_model(settings)
