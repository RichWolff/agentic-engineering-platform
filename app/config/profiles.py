"""Named model profiles reuse the existing explicit provider factory."""

from pydantic import BaseModel, ConfigDict, Field

from app.config.models import ModelSettings, build_model
from app.contracts.runtime import ErrorCode
from app.runtime.errors import RuntimeFailure

from pydantic_ai.models import Model


class ModelProfile(BaseModel):
    """One named provider/model choice; keys remain excluded by ModelSettings."""

    model_config = ConfigDict(extra="forbid")
    settings: ModelSettings

    def build(self) -> Model:
        """Construct the selected model without issuing a request."""
        return build_model(self.settings)


class ModelProfiles(BaseModel):
    """Validate profile references before a workflow starts."""

    model_config = ConfigDict(extra="forbid")
    profiles: dict[str, ModelProfile] = Field(default_factory=dict)

    def get(self, identifier: str) -> ModelProfile:
        """Reject unknown references instead of choosing a hosted default."""
        try:
            return self.profiles[identifier]
        except KeyError:
            raise RuntimeFailure(ErrorCode.INVALID_CONFIG) from None
