from scripts.simulation.journeys.abstraction import IJourney
from scripts.simulation.journeys.upload import UploadJourney

JOURNEYS: tuple[IJourney, ...] = (UploadJourney(),)

__all__ = ["JOURNEYS", "IJourney"]
