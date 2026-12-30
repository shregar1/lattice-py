"""Define simulation runner behavior for ISimulationScript.

Import SimulationRunner from scripts.simulation.runner.

Class:
    SimulationRunner: Define simulation runner behavior for ISimulationScript.

Method:
    None.

Var:
    None.

Example:
    >>> from scripts.simulation.runner import SimulationRunner
    >>> hasattr(SimulationRunner, "PLACEHOLDER")
    True
"""

import re
from collections.abc import Sequence
from fnmatch import fnmatchcase
from typing import Any, Final

from constants.api.definition import APIS
from dependencies.dto import dto_type
from dtos.simulation import CaseDTO, CaseResultDTO
from scripts.simulation.abstraction import ISimulationScript
from scripts.simulation.journeys.abstraction import IJourney
from utilities.simulation.client import SimulationClient


class SimulationRunner(ISimulationScript):
    """Define simulation runner behavior for ISimulationScript.

    Attributes:
        PLACEHOLDER (Final[re.Pattern[str]]): Named value for placeholder.
        client (SimulationClient): Client used to communicate with the underlying service.
        variables (bool): Variables.

    Methods:
        run(journey) (list[CaseResultDTO]): Run the simulation runner operation.
        missing(journeys) (set[str]): Return missing for SimulationRunner.

    Example:
        >>> from scripts.simulation.runner import SimulationRunner
        >>> hasattr(SimulationRunner, "PLACEHOLDER")
        True
    """

    PLACEHOLDER: Final[re.Pattern[str]] = re.compile(r"\{(\w+)\}")

    def __init__(self, client: SimulationClient, variables: dict[str, Any] | None = None) -> None:
        """Initialize SimulationRunner with client, variables.

        Args:
            client (SimulationClient): Client used to communicate with the underlying service.
            variables (dict[str, Any] | None): Variables.

        Returns:
            None.

        Raises:
            None.
        """
        self.client = client
        self.variables = variables or {}

    # The steps of a journey run in order. After a failure the rest has nothing to build on.
    def run(self, journey: IJourney) -> list[CaseResultDTO]:
        """Run the simulation runner operation.

        Args:
            journey (IJourney): Journey.

        Returns:
            list[CaseResultDTO]: Outcome of the simulation runner operation.

        Raises:
            None.
        """
        saved = self.variables.copy()
        results: list[CaseResultDTO] = []
        for case in journey.cases():
            result = self._run_case(journey, case, saved)
            results.append(result)
            if result.problems:
                break
        return results

    @staticmethod
    def missing(journeys: Sequence[IJourney]) -> set[str]:
        """Return missing for SimulationRunner.

        Args:
            journeys (Sequence[IJourney]): Journeys.

        Returns:
            set[str]: Missing result for SimulationRunner.

        Raises:
            None.
        """
        definitions = {api.operation_id for api in APIS}
        return definitions - {case.api.operation_id for item in journeys for case in item.cases()}

    def _run_case(self, journey: IJourney, case: CaseDTO, saved: dict[str, Any]) -> CaseResultDTO:
        """Run case.

        Args:
            journey (IJourney): Journey.
            case (CaseDTO): Case.
            saved (dict[str, Any]): Saved.

        Returns:
            CaseResultDTO: Run case result for SimulationRunner.

        Raises:
            None.
        """
        status, problems = None, []
        try:
            response = self.client.call(
                api=case.api,
                path_params=self._fill(case.path_params, saved),
                query=self._fill(case.query, saved),
                headers=self._fill(case.headers, saved),
                body=self._fill(case.body, saved),
                files=case.files,
            )
            status = response.status_code
            problems = self._check(case, status, response, saved)
        except Exception as error:  # noqa: BLE001 - reported as a failed case
            problems = [f"{type(error).__name__}: {error}"]
        return dto_type(CaseResultDTO)(
            journey=journey.name,
            case=case.name,
            status=status,
            problems=problems,
        )

    def _check(self, case: CaseDTO, status: int, response: Any, saved: dict[str, Any]) -> list[str]:
        """Check simulation runner.

        Args:
            case (CaseDTO): Case.
            status (int): Outcome or current state of the operation.
            response (Any): Response sent to the caller.
            saved (dict[str, Any]): Saved.

        Returns:
            list[str]: Check result for SimulationRunner.

        Raises:
            None.
        """
        expected = case.status or case.api.status_code
        if status != expected:
            return [f"expected {expected}, got {status}: {response.text[:300]}"]
        if not case.expect and not case.save:
            return []
        body = response.json()
        problems = []
        for path, value in self._fill(case.expect, saved).items():
            actual = self._read(body, path)
            if actual != value:
                problems.append(f"{path}: expected {value!r}, got {actual!r}")
        for name, path in case.save.items():
            saved[name] = self._read(body, path)
            if saved[name] is None:
                problems.append(f"{path} is missing; {self._names(body, path)}")
        return problems

    # "{name}" becomes the value an earlier step saved under that name.
    def _fill(self, value: Any, saved: dict[str, Any]) -> Any:
        """Fill simulation runner.

        Args:
            value (Any): Value to process.
            saved (dict[str, Any]): Saved.

        Returns:
            Any: Fill result for SimulationRunner.

        Raises:
            None.
        """
        if isinstance(value, dict):
            return {key: self._fill(item, saved) for key, item in value.items()}
        if isinstance(value, (list, tuple)):
            return [self._fill(item, saved) for item in value]
        if not isinstance(value, str):
            return value
        whole = self.PLACEHOLDER.fullmatch(value)
        if whole:
            return saved[whole[1]]
        return self.PLACEHOLDER.sub(lambda match: str(saved[match[1]]), value)

    # Names only: the values can be tokens.
    def _names(self, body: Any, path: str) -> str:
        """Return names for SimulationRunner.

        Args:
            body (Any): Payload supplied by the caller.
            path (str): Location of the target resource.

        Returns:
            str: Names result for SimulationRunner.

        Raises:
            None.
        """
        parent = path.rpartition(".")[0]
        found = self._read(body, parent) if parent else body
        return f"{parent or 'the response'} has {sorted(found) if isinstance(found, dict) else type(found).__name__}"

    # "data.items.0.urn" reads the first item, "data.items.code=DRAFT.urn" the one with that code.
    # "data.*_a_*" finds a name with a random part, such as the access token's.
    @staticmethod
    def _read(body: Any, path: str) -> Any:
        """Read simulation runner.

        Args:
            body (Any): Payload supplied by the caller.
            path (str): Location of the target resource.

        Returns:
            Any: Read result for SimulationRunner.

        Raises:
            None.
        """
        for part in path.split("."):
            if isinstance(body, dict):
                body = next((value for name, value in body.items() if fnmatchcase(name, part)), None)
            elif isinstance(body, list) and part.isdigit() and int(part) < len(body):
                body = body[int(part)]
            elif isinstance(body, list) and "=" in part:
                name, _, value = part.partition("=")
                body = next((item for item in body if str(item.get(name)) == value), None)
            else:
                return None
        return body
