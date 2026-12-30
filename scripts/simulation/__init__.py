"""Expose the public interface of scripts.simulation.

Import shared names from scripts.simulation and use the modules below for their implementations.

File:
    __init__.py: Expose the package interface.
    __main__.py: Define simulation behavior for ISimulationScript.
    abstraction.py: Define the common interface for scripts.simulation.
    runner.py: Define simulation runner behavior for ISimulationScript.

Example:
    >>> from scripts.simulation import ISimulationScript
    >>> ISimulationScript is not None
    True
"""

from scripts.simulation.abstraction import ISimulationScript

__all__ = ["ISimulationScript"]
