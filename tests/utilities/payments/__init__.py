"""Expose the public interface of tests.utilities.payments.

Use this package to group the tests for payments utilities.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for tests.utilities.payments.

Example:
    None.
"""

from tests.utilities.payments.abstraction import IPaymentsUtilityTest

__all__ = ["IPaymentsUtilityTest"]
