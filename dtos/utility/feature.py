from typing import Self

from pydantic import ConfigDict

from dtos.utility.abstraction import IUtilityDTO
from utilities.pydantic import BooleanField, ListField, StringField


class FeatureStatusDTO(IUtilityDTO):
    model_config = ConfigDict(
        json_schema_extra={"description": "Whether one feature is set up and can be used."}
    )

    name: str = StringField.output(description="Name of the feature", examples=["email"])
    is_critical: bool = BooleanField.output(description="Whether the app cannot run without it")
    is_enabled: bool = BooleanField.output(description="Whether it is set up and can be used")
    reason: str | None = StringField.output(
        default=None,
        description="Why it is off. Names settings, never their values.",
        examples=["Set ENCRYPTION_KEY"],
    )

    @classmethod
    def build(
        cls,
        name: str,
        is_critical: bool,
        is_enabled: bool,
        reason: str | None = None,
    ) -> Self:
        return cls(
            name=name,
            is_critical=is_critical,
            is_enabled=is_enabled,
            reason=reason,
        )

    @property
    def entity(self) -> str:
        return "FeatureStatusDTO"


class StartupReportDTO(IUtilityDTO):
    model_config = ConfigDict(
        json_schema_extra={"description": "What is set up, and whether the app may start."}
    )

    can_start: bool = BooleanField.output(
        description="Whether everything the app cannot run without is set up"
    )
    features: tuple[FeatureStatusDTO, ...] = ListField.output(
        description="Every feature, the critical ones first"
    )

    @classmethod
    def build(cls, features: tuple[FeatureStatusDTO, ...]) -> Self:
        return cls(
            can_start=all(each.is_enabled for each in features if each.is_critical),
            features=features,
        )

    @property
    def blocking(self) -> tuple[FeatureStatusDTO, ...]:
        return tuple(each for each in self.features if each.is_critical and not each.is_enabled)

    @property
    def disabled(self) -> tuple[FeatureStatusDTO, ...]:
        return tuple(
            each for each in self.features if not each.is_critical and not each.is_enabled
        )

    @property
    def entity(self) -> str:
        return "StartupReportDTO"
