"""Exercise opt-in workflow resources without an agent or a model request."""

from pathlib import Path

import pytest
from pydantic import ValidationError

from app.config.artifacts import ArtifactSettings
from app.config.history import HistorySettings
from app.config.runtime import AppSettings
from app.resources import create_resources


def test_default_resources_need_no_provider_or_storage(tmp_path: Path) -> None:
    """A new project can compose resources without credentials or filesystem writes."""
    resources = create_resources(AppSettings(), repository_root=tmp_path)
    assert resources.model is None
    assert resources.artifacts.write_text("example") is None
    with resources.history.record("sample", {}):
        pass
    assert list(tmp_path.iterdir()) == []


def test_artifact_reference_can_be_recorded_in_external_history(tmp_path: Path) -> None:
    """A workflow stores content once and records its reference in run history."""
    checkout = tmp_path / "checkout"
    checkout.mkdir()
    settings = AppSettings(
        history=HistorySettings(
            enabled=True, root=tmp_path / "state", project="sample"
        ),
        artifacts=ArtifactSettings(
            enabled=True, root=tmp_path / "state", project="sample"
        ),
    )
    resources = create_resources(settings, repository_root=checkout)
    with resources.history.record("example", {"goal": "demo"}) as run:
        artifact = resources.artifacts.write_text("example report")
        assert artifact is not None
        run.output = {"artifact": artifact.model_dump(mode="json")}
    assert resources.artifacts.read(artifact.id) == b"example report"
    assert resources.history.list_runs()[0].output == {
        "artifact": artifact.model_dump(mode="json")
    }
    assert list(checkout.iterdir()) == []


def test_artifacts_are_isolated_by_project(tmp_path: Path) -> None:
    """Selecting another project cannot read the original project's artifact."""
    first = create_resources(
        AppSettings(
            artifacts=ArtifactSettings(
                enabled=True, root=tmp_path / "external", project="one"
            )
        ),
        repository_root=tmp_path / "checkout",
    )
    second = create_resources(
        AppSettings(
            artifacts=ArtifactSettings(
                enabled=True, root=tmp_path / "external", project="two"
            )
        ),
        repository_root=tmp_path / "checkout",
    )
    artifact = first.artifacts.write_bytes(
        b"example", media_type="application/octet-stream"
    )
    assert artifact is not None
    with pytest.raises(FileNotFoundError):
        second.artifacts.read(artifact.id)


def test_artifact_configuration_and_location_are_explicit(tmp_path: Path) -> None:
    """Enabled stores need an external root and a project namespace."""
    with pytest.raises(ValidationError):
        ArtifactSettings(enabled=True)
    with pytest.raises(ValueError, match="outside"):
        create_resources(
            AppSettings(
                artifacts=ArtifactSettings(
                    enabled=True, root=tmp_path / "artifacts", project="one"
                )
            ),
            repository_root=tmp_path,
        )


def test_artifact_namespace_cannot_redirect_through_symlink(tmp_path: Path) -> None:
    """An existing store must not write into another project through an alias."""
    resources = create_resources(
        AppSettings(
            artifacts=ArtifactSettings(
                enabled=True, root=tmp_path / "external", project="one"
            )
        ),
        repository_root=tmp_path / "checkout",
    )
    other = tmp_path / "external" / "two"
    other.mkdir(parents=True)
    (tmp_path / "external" / "one").symlink_to(other, target_is_directory=True)
    with pytest.raises(ValueError, match="symlink"):
        resources.artifacts.write_text("example")
    assert list(other.iterdir()) == []


def test_artifact_write_failure_leaves_no_partial_output(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A failed final rename leaves no half-written file or temporary output."""
    resources = create_resources(
        AppSettings(
            artifacts=ArtifactSettings(
                enabled=True, root=tmp_path / "external", project="one"
            )
        ),
        repository_root=tmp_path / "checkout",
    )

    def fail_replace(source: object, destination: object) -> None:
        raise OSError("simulated storage failure")

    monkeypatch.setattr("app.artifacts.store.os.replace", fail_replace)
    with pytest.raises(OSError):
        resources.artifacts.write_text("example")
    assert list((tmp_path / "external" / "one" / "artifacts").iterdir()) == []


def test_environment_sections_are_composed_explicitly(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The composition entry point reads the documented component prefixes."""
    monkeypatch.setenv("SCAFFOLD_ARTIFACTS_ENABLED", "true")
    monkeypatch.setenv("SCAFFOLD_ARTIFACTS_ROOT", str(tmp_path / "external"))
    monkeypatch.setenv("SCAFFOLD_ARTIFACTS_PROJECT", "sample")
    resources = create_resources(AppSettings(), repository_root=tmp_path / "checkout")
    artifact = resources.artifacts.write_text("sample")
    assert artifact is not None
    assert resources.artifacts.read(artifact.id) == b"sample"
    assert not resources.history.settings.enabled


def test_selected_provider_is_composed_without_a_request(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Future workflows receive the selected model without running an agent."""
    import httpx
    from pydantic import SecretStr
    from app.config.models import ModelSettings

    def forbid_request(*args: object, **kwargs: object) -> None:
        raise AssertionError("composition must not contact a provider")

    monkeypatch.setattr(httpx.AsyncClient, "send", forbid_request)
    resources = create_resources(
        AppSettings(
            model=ModelSettings(
                provider="openai",
                model="chosen-model",
                api_key=SecretStr("test-only-key"),
            )
        ),
        repository_root=tmp_path,
    )
    assert resources.model is not None
    assert resources.model.model_name == "chosen-model"
    assert list(tmp_path.iterdir()) == []
