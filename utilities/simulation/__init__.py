"""Expose the public interface of utilities.simulation.

Import shared names from utilities.simulation and use the modules below for their implementations.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for utilities.simulation.
    client.py: Define simulation client behavior for ISimulationUtility.

Example:
    >>> from utilities.simulation import ISimulationUtility
    >>> ISimulationUtility is not None
    True
"""

from utilities.simulation.abstraction import ISimulationUtility

__all__ = ["ISimulationUtility"]
