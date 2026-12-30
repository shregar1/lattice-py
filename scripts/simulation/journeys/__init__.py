"""Expose the public interface of scripts.simulation.journeys.

Import shared names from scripts.simulation.journeys and use the modules below for their implementations.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for scripts.simulation.journeys.
    upload.py: Define upload journey behavior for IJourney.

Example:
    >>> from scripts.simulation.journeys import JOURNEYS
    >>> JOURNEYS is not None
    True
"""

from scripts.simulation.journeys.abstraction import IJourney
from scripts.simulation.journeys.upload import UploadJourney

JOURNEYS: tuple[IJourney, ...] = (UploadJourney(),)

__all__ = ["JOURNEYS", "IJourney"]
