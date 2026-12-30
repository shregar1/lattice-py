"""Define the supported values for log.

Import Log from constants.log.

Class:
    Log: Define the supported values for log.

Method:
    None.

Var:
    None.

Example:
    >>> from constants.log import Log
    >>> hasattr(Log, "APP_STARTED")
    True
"""

from typing import Final

from constants.abstraction import IConstant


class Log(IConstant):
    """Define the supported values for log.

    Attributes:
        APP_STARTED (Final[str]): Named value for app started.
        APP_SHUTDOWN (Final[str]): Named value for app shutdown.
        CONTROLLER_STARTED (Final[str]): Named value for controller started.
        CONTROLLER_COMPLETED (Final[str]): Named value for controller completed.
        CONTROLLER_FAILED (Final[str]): Named value for controller failed.
        REQUEST_STARTED (Final[str]): Named value for request started.
        REQUEST_COMPLETED (Final[str]): Named value for request completed.
        REQUEST_FAILED (Final[str]): Named value for request failed.
        DB_QUERY_SLOW (Final[str]): Named value for db query slow.
        REPOSITORY_STARTED (Final[str]): Named value for repository started.
        REPOSITORY_COMPLETED (Final[str]): Named value for repository completed.
        REPOSITORY_FAILED (Final[str]): Named value for repository failed.
        REPOSITORY_OPERATION (Final[str]): Named value for repository operation.
        SERVICE_STARTED (Final[str]): Named value for service started.
        SERVICE_COMPLETED (Final[str]): Named value for service completed.
        SERVICE_FAILED (Final[str]): Named value for service failed.
        UTILITY_STARTED (Final[str]): Named value for utility started.
        UTILITY_COMPLETED (Final[str]): Named value for utility completed.
        UTILITY_FAILED (Final[str]): Named value for utility failed.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from constants.log import Log
        >>> hasattr(Log, "APP_STARTED")
        True
    """

    APP_STARTED: Final[str] = "app_started"
    APP_SHUTDOWN: Final[str] = "app_shutdown"
    CONTROLLER_STARTED: Final[str] = "controller_started"
    CONTROLLER_COMPLETED: Final[str] = "controller_completed"
    CONTROLLER_FAILED: Final[str] = "controller_failed"
    REQUEST_STARTED: Final[str] = "request_started"
    REQUEST_COMPLETED: Final[str] = "request_completed"
    REQUEST_FAILED: Final[str] = "request_failed"
    DB_QUERY_SLOW: Final[str] = "db_query_slow"
    REPOSITORY_STARTED: Final[str] = "repository_started"
    REPOSITORY_COMPLETED: Final[str] = "repository_completed"
    REPOSITORY_FAILED: Final[str] = "repository_failed"
    REPOSITORY_OPERATION: Final[str] = "repository_operation"
    SERVICE_STARTED: Final[str] = "service_started"
    SERVICE_COMPLETED: Final[str] = "service_completed"
    SERVICE_FAILED: Final[str] = "service_failed"
    UTILITY_STARTED: Final[str] = "utility_started"
    UTILITY_COMPLETED: Final[str] = "utility_completed"
    UTILITY_FAILED: Final[str] = "utility_failed"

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
        return "Log"
