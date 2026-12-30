"""Expose the public interface of dtos.utility.

Import shared names from dtos.utility and use the modules below for their implementations.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for dtos.utility.
    feature.py: Define feature utility dtos types.

Example:
    >>> from dtos.utility import FeatureStatusDTO
    >>> FeatureStatusDTO is not None
    True
"""

from dtos.utility.abstraction import IUtilityDTO
from dtos.utility.feature import FeatureStatusDTO, StartupReportDTO

__all__ = ["FeatureStatusDTO", "IUtilityDTO", "StartupReportDTO"]
