from scripts.simulation.journeys.abstraction import IJourney

# Add an instance of each journey here.
JOURNEYS: tuple[IJourney, ...] = ()

__all__ = ["JOURNEYS", "IJourney"]
