"""Define feature utility dtos types.

Import FeatureStatusDTO, StartupReportDTO from dtos.utility.feature.

Class:
    FeatureStatusDTO: Represent feature status data exchanged between layers.
    StartupReportDTO: Represent startup report data exchanged between layers.

Method:
    None.

Var:
    None.

Example:
    >>> from dtos.utility.feature import FeatureStatusDTO
    >>> from inspect import signature
    >>> 'name' in signature(FeatureStatusDTO.build).parameters
    True
"""

from typing import Self

from pydantic import ConfigDict

from dtos.utility.abstraction import IUtilityDTO
from utilities.pydantic import BooleanField, ListField, StringField


class FeatureStatusDTO(IUtilityDTO):
    """Represent feature status data exchanged between layers.

    Attributes:
        model_config (ConfigDict): Pydantic settings applied when validating and serializing this model.
        name (str): Name of the feature.
        is_critical (bool): Whether the app cannot run without it.
        is_enabled (bool): Whether it is set up and can be used.
        reason (str | None): Why it is off. Names settings, never their values.
        entity (str): Name used to identify the component within its layer.

    Methods:
        build(name, is_critical, is_enabled, reason=None) (Self): Build feature status DTO.

    Example:
        >>> from dtos.utility.feature import FeatureStatusDTO
        >>> from inspect import signature
        >>> 'name' in signature(FeatureStatusDTO.build).parameters
        True
    """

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
        """Build feature status DTO.

        Args:
            name (str): Name that identifies the requested item.
            is_critical (bool): Whether critical is enabled.
            is_enabled (bool): Whether enabled is enabled.
            reason (str | None): Reason.

        Returns:
            Self: Build result for FeatureStatusDTO.

        Raises:
            None.
        """
        return cls(
            name=name,
            is_critical=is_critical,
            is_enabled=is_enabled,
            reason=reason,
        )

    @property
    def entity(self) -> str:
        """Return the name used to identify this component in its layer.

        Args:
            None.

        Returns:
            str: Layer entity name.

        Raises:
            None.
        """
        return "FeatureStatusDTO"


class StartupReportDTO(IUtilityDTO):
    """Represent startup report data exchanged between layers.

    Attributes:
        model_config (ConfigDict): Pydantic settings applied when validating and serializing this model.
        can_start (bool): Whether everything the app cannot run without is set up.
        features (tuple[FeatureStatusDTO, ...]): Every feature, the critical ones first.
        blocking (tuple[FeatureStatusDTO, ...]): Blocking.
        disabled (tuple[FeatureStatusDTO, ...]): Disabled.
        entity (str): Name used to identify the component within its layer.

    Methods:
        build(features) (Self): Build startup report DTO.

    Example:
        >>> from dtos.utility.feature import StartupReportDTO
        >>> from inspect import signature
        >>> 'features' in signature(StartupReportDTO.build).parameters
        True
    """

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
        """Build startup report DTO.

        Args:
            features (tuple[FeatureStatusDTO, ...]): Features.

        Returns:
            Self: Build result for StartupReportDTO.

        Raises:
            None.
        """
        return cls(
            can_start=all(each.is_enabled for each in features if each.is_critical),
            features=features,
        )

    @property
    def blocking(self) -> tuple[FeatureStatusDTO, ...]:
        """Return blocking for StartupReportDTO.

        Args:
            None.

        Returns:
            tuple[FeatureStatusDTO, ...]: Blocking result for StartupReportDTO.

        Raises:
            None.
        """
        return tuple(each for each in self.features if each.is_critical and not each.is_enabled)

    @property
    def disabled(self) -> tuple[FeatureStatusDTO, ...]:
        """Return disabled for StartupReportDTO.

        Args:
            None.

        Returns:
            tuple[FeatureStatusDTO, ...]: Disabled result for StartupReportDTO.

        Raises:
            None.
        """
        return tuple(each for each in self.features if not each.is_critical and not each.is_enabled)

    @property
    def entity(self) -> str:
        """Return the name used to identify this component in its layer.

        Args:
            None.

        Returns:
            str: Layer entity name.

        Raises:
            None.
        """
        return "StartupReportDTO"
