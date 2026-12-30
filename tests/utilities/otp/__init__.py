"""Expose the public interface of tests.utilities.otp.

Use this package to group the tests for otp utilities.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for tests.utilities.otp.

Example:
    None.
"""

from tests.utilities.otp.abstraction import IOTPUtilityTest

__all__ = ["IOTPUtilityTest"]
