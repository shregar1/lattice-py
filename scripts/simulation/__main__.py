import sys

from dtos.simulation import CaseResultDTO
from main import app
from scripts.simulation.journeys import JOURNEYS
from scripts.simulation.runner import SimulationRunner
from utilities.simulation.client import SimulationClient


# Calls the app in memory. Point DATABASE_URL at a throwaway database first: the calls really write.
class Simulation:
    def run(self) -> int:
        results: list[CaseResultDTO] = []
        with SimulationClient(app) as client:
            runner = SimulationRunner(client)
            for journey in JOURNEYS:
                results.extend(runner.run(journey))
        for result in results:
            print(f"{'FAIL' if result.problems else 'PASS'} {result.journey}: {result.case}")
            for problem in result.problems:
                print(f"     {problem}")
        failed = sum(bool(result.problems) for result in results)
        missing = len(runner.missing(JOURNEYS))
        print(f"{len(results) - failed} passed, {failed} failed, {missing} APIs have no sample yet")
        return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(Simulation().run())
