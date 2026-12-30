"""Define simulation behavior for ISimulationScript.

Run python -m scripts.simulation.__main__ from the repository root.

Class:
    Simulation: Define simulation behavior for ISimulationScript.

Method:
    main() (int): Run the main command using the supplied command-line options.

Var:
    None.

Example:
    None.
"""

import argparse
from pathlib import Path
from tempfile import TemporaryDirectory

from app import Application
from configurations.runtime import Settings
from dtos.simulation import CaseResultDTO
from scripts.simulation.abstraction import ISimulationScript
from scripts.simulation.journeys import JOURNEYS
from scripts.simulation.runner import SimulationRunner
from utilities.simulation.client import SimulationClient


class Simulation(ISimulationScript):
    """Define simulation behavior for ISimulationScript.

    Attributes:
        None.

    Methods:
        run(*, strict=False) (int): Run the simulation operation.

    Example:
        None.
    """

    def run(self, *, strict: bool = False) -> int:
        """Run the simulation operation.

        Args:
            strict (bool): Strict.

        Returns:
            int: Outcome of the simulation operation.

        Raises:
            None.
        """
        results: list[CaseResultDTO] = []
        # Never load deployment credentials, databases or object storage for examples.
        with TemporaryDirectory() as directory:
            app = Application(Settings(local_directory=Path(directory)))
            token = app.state.jwt.create_access_token("simulation", user_type_code="ADMIN")
            with SimulationClient(app) as client:
                runner = SimulationRunner(client, {"admin_token": token})
                for journey in JOURNEYS:
                    results.extend(runner.run(journey))
        for result in results:
            print(f"{'FAIL' if result.problems else 'PASS'} {result.journey}: {result.case}")
            for problem in result.problems:
                print(f"     {problem}")
        failed = sum(bool(result.problems) for result in results)
        missing = runner.missing(JOURNEYS)
        print(f"{len(results) - failed} passed, {failed} failed, {len(missing)} uncovered operations")
        for operation in sorted(missing):
            print(f"Missing sample for {operation}")
        return int(bool(failed or (strict and (not results or missing))))


def main() -> int:
    """Run the main command using the supplied command-line options.

    Args:
        None.

    Returns:
        int: Main result.

    Raises:
        None.
    """
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--strict", action="store_true", help="Fail on zero cases or missing operation coverage"
    )
    return Simulation().run(strict=parser.parse_args().strict)


if __name__ == "__main__":
    raise SystemExit(main())
