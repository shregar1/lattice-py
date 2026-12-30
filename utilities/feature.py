"""Provide reusable feature operations.

Import FeatureUtility from utilities.feature.

Class:
    FeatureUtility: Provide reusable feature operations.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.feature import FeatureUtility
    >>> hasattr(FeatureUtility, "OPTIONAL")
    True
"""

import os
import sys
from collections.abc import Callable
from typing import Any, ClassVar, NoReturn

from constants.feature import Feature
from dependencies.dto import dto_type
from dependencies.exception import ExceptionDependency
from dtos.utility.feature import FeatureStatusDTO, StartupReportDTO
from exceptions.app import ServiceUnavailableException
from startup import logger
from utilities.abstraction import IUtility
from utilities.env import first_env


# What is set up on this computer. A feature that is missing a setting is off and says why. The
# app does not start while a critical one is off.
class FeatureUtility(IUtility):
    # Every group needs one of its names set.
    """Provide reusable feature operations.

    Attributes:
        OPTIONAL (ClassVar[dict[str, tuple[tuple[str, ...], ...]]]): Named value for optional.
        NUMBERS (ClassVar[tuple[str, ...]]): Named value for numbers.
        settings (Callable[[], Any]): Runtime configuration for this component.
        entity (str): Name used to identify the component within its layer.

    Methods:
        report() (StartupReportDTO): Report feature utility.
        status(name) (FeatureStatusDTO): Return status for FeatureUtility.
        is_enabled(name) (bool): Check whether is enabled.
        require(name) (None): Require feature utility.
        start_or_stop() (StartupReportDTO): Start or stop.
        stop(report) (NoReturn): Stop feature utility.

    Example:
        >>> from utilities.feature import FeatureUtility
        >>> hasattr(FeatureUtility, "OPTIONAL")
        True
    """

    OPTIONAL: ClassVar[dict[str, tuple[tuple[str, ...], ...]]] = {
        Feature.CACHE: (("REDIS_URL",),),
        Feature.EMAIL: (("SMTP_HOST", "SENDGRID_API_KEY"), ("EMAIL_FROM",)),
        Feature.MONGO: (("MONGO_URL",),),
        Feature.QUEUE: (("SQS_QUEUE_URL",),),
        Feature.RAZORPAY: (("RAZORPAY_KEY_ID",), ("RAZORPAY_KEY_SECRET",)),
        Feature.SLACK: (("SLACK_WEBHOOK_URL",),),
        Feature.SMS: (("SMS_API_URL",),),
        Feature.STORAGE: (("STORAGE_BUCKET", "R2_BUCKET"),),
        Feature.STRIPE: (("STRIPE_SECRET_KEY",),),
        Feature.TEAMS: (("TEAMS_WEBHOOK_URL",),),
        Feature.TELEGRAM: (("TELEGRAM_BOT_TOKEN",),),
        Feature.WHATSAPP: (("WHATSAPP_ACCESS_TOKEN",), ("WHATSAPP_PHONE_NUMBER_ID",)),
    }
    NUMBERS: ClassVar[tuple[str, ...]] = ("MAX_CONCURRENT_UPLOADS", "BLACKLIST_MAX_STALE_SECONDS")

    # settings: reads the settings of the app, and raises with a reason when one is wrong.
    def __init__(self, settings: Callable[[], Any], *args: Any, **kwargs: Any) -> None:
        """Initialize FeatureUtility with settings, args, kwargs.

        Args:
            settings (Callable[[], Any]): Runtime configuration for this component.
            args (Any): Additional positional arguments.
            kwargs (Any): Additional keyword arguments.

        Returns:
            None.

        Raises:
            None.
        """
        super().__init__(*args, **kwargs)
        self.settings = settings

    def report(self) -> StartupReportDTO:
        """Report feature utility.

        Args:
            None.

        Returns:
            StartupReportDTO: Report result for FeatureUtility.

        Raises:
            None.
        """
        critical = (
            self._critical(Feature.SERVER, self._server()),
            self._critical(Feature.SETTINGS, self._settings()),
        )
        return dto_type(StartupReportDTO).build(features=(*critical, *map(self.status, self.OPTIONAL)))

    # Of a feature that the app can run without.
    @classmethod
    def status(cls, name: str) -> FeatureStatusDTO:
        """Return status for FeatureUtility.

        Args:
            name (str): Name that identifies the requested item.

        Returns:
            FeatureStatusDTO: Status result for FeatureUtility.

        Raises:
            None.
        """
        missing = [" or ".join(names) for names in cls.OPTIONAL[name] if not first_env(*names)]
        return dto_type(FeatureStatusDTO).build(
            name=name,
            is_critical=False,
            is_enabled=not missing,
            reason=f"Set {', '.join(missing)}" if missing else None,
        )

    @classmethod
    def is_enabled(cls, name: str) -> bool:
        """Check whether is enabled.

        Args:
            name (str): Name that identifies the requested item.

        Returns:
            bool: Whether the enabled condition holds.

        Raises:
            None.
        """
        return cls.status(name).is_enabled

    # For code that cannot go on without the feature. The caller gets a 503, not a server error.
    @classmethod
    def require(cls, name: str) -> None:
        """Require feature utility.

        Args:
            name (str): Name that identifies the requested item.

        Returns:
            None.

        Raises:
            ServiceUnavailableException: Name.capitalize() is not available.
        """
        status = cls.status(name)
        if not status.is_enabled:
            logger.warning(f"{name} was asked for, but is off: {status.reason}")
            raise ExceptionDependency.create(
                ServiceUnavailableException, f"{name.capitalize()} is not available"
            )

    # Ends the program with the list of what to fix instead of an error trace.
    def start_or_stop(self) -> StartupReportDTO:
        """Start or stop.

        Args:
            None.

        Returns:
            StartupReportDTO: Report returned to the caller.

        Raises:
            None.
        """
        report = self.report()
        for each in report.disabled:
            logger.info(f"Feature off: {each.name} ({each.reason})")
        if not report.can_start:
            self.stop(report)
        return report

    @staticmethod
    def stop(report: StartupReportDTO) -> NoReturn:
        """Stop feature utility.

        Args:
            report (StartupReportDTO): Report.

        Returns:
            NoReturn: Control does not return to the caller.

        Raises:
            None.
        """
        for each in report.blocking:
            logger.critical(f"Cannot start without {each.name}: {each.reason}")
        logger.critical("The app was not started. Fix the settings above and start it again.")
        sys.exit(1)

    @staticmethod
    def _critical(name: str, reason: str | None) -> FeatureStatusDTO:
        """Return critical for FeatureUtility.

        Args:
            name (str): Name that identifies the requested item.
            reason (str | None): Reason.

        Returns:
            FeatureStatusDTO: Critical result for FeatureUtility.

        Raises:
            None.
        """
        return dto_type(FeatureStatusDTO).build(
            name=name,
            is_critical=True,
            is_enabled=reason is None,
            reason=reason,
        )

    @staticmethod
    def _server() -> str | None:
        """Return server for FeatureUtility.

        Args:
            None.

        Returns:
            str | None: Server result for FeatureUtility.

        Raises:
            None.
        """
        port = os.getenv("PORT", "8000")
        if not port.isascii() or not port.isdigit() or not 0 < int(port) < 65536:
            return "Set PORT to a number from 1 to 65535"
        return None

    # The settings raise ValueError and RuntimeError with their own words. Any other text could
    # quote a value.
    def _settings(self) -> str | None:
        """Return settings for FeatureUtility.

        Args:
            None.

        Returns:
            str | None: Settings result for FeatureUtility.

        Raises:
            None.
        """
        for name in self.NUMBERS:
            value = os.getenv(name)
            if value and not (value.isascii() and value.isdigit()):
                return f"Set {name} to a number"
        try:
            self.settings()
        except Exception as exc:  # noqa: BLE001
            if type(exc) in (ValueError, RuntimeError):
                return str(exc)
            return f"The settings cannot be read ({type(exc).__name__})"
        return None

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
        return "FeatureUtility"
