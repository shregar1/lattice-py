"""Test request boundaries behavior.

Run these cases with python -m pytest tests/test_request_boundaries.py.

Class:
    RequestBoundaryTests: Exercise request boundary behavior.

Method:
    None.

Var:
    None.

Example:
    None.
"""

import ast
from pathlib import Path
from unittest import IsolatedAsyncioTestCase
from unittest.mock import AsyncMock, sentinel

from pydantic import ValidationError

from constants.api.definition import APIS
from decorators.api import api
from dtos.middleware import APIDefinitionDTO
from orchestrator.api.v1.upload import UploadOrchestrator
from tests.abstraction import ITest


class RequestBoundaryTests(ITest, IsolatedAsyncioTestCase):
    """Exercise request boundary behavior.

    Attributes:
        None.

    Methods:
        test_registry_rejects_duplicate_operations_and_routes() (None): Verify that registry rejects duplicate operations and routes.
        test_upload_returns_service_data() (None): Verify that upload returns service data.
        test_repository_and_response_boundaries() (None): Verify that repository and response boundaries.
        test_duplicate_decorator_is_rejected() (None): Verify that duplicate decorator is rejected.
        test_sql_statements_belong_to_repositories() (None): Verify that sql statements belong to repositories.

    Example:
        None.
    """

    def test_registry_rejects_duplicate_operations_and_routes(self):
        """Verify that registry rejects duplicate operations and routes.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """
        api = APIS[0]
        with self.assertRaisesRegex(ValidationError, "operation IDs"):
            APIDefinitionDTO(apis=(api, api))
        with self.assertRaisesRegex(ValidationError, "routes"):
            APIDefinitionDTO(apis=(api, api.model_copy(update={"operation_id": "OTHER"})))

    async def test_upload_returns_service_data(self):
        """Verify that upload returns service data.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """
        service = AsyncMock()
        service.run.return_value = sentinel.data
        result = await UploadOrchestrator(service).execute(sentinel.request)
        self.assertIs(result, sentinel.data)
        service.run.assert_awaited_once_with(sentinel.request)

    def test_repository_and_response_boundaries(self):
        """Verify that repository and response boundaries.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """
        root = Path(__file__).resolve().parents[1]
        for layer in ("controllers", "orchestrator", "middlewares"):
            for path in (root / layer).rglob("*.py"):
                tree = ast.parse(path.read_text())
                for node in ast.walk(tree):
                    if isinstance(node, ast.ImportFrom):
                        self.assertNotEqual((node.module or "").split(".")[0], "repositories", str(path))
                    if isinstance(node, ast.Attribute):
                        self.assertNotIn(
                            node.attr, {"repository", "find_by_urn", "record_staff_access"}, str(path)
                        )
                    if layer == "orchestrator" and isinstance(node, ast.Name):
                        self.assertNotEqual(node.id, "Envelope", str(path))

    def test_duplicate_decorator_is_rejected(self):
        """Verify that duplicate decorator is rejected.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """

        @api(APIS[0])
        def handle():
            """Handle test request boundaries.

            Args:
                None.

            Returns:
                None.

            Raises:
                None.
            """

        with self.assertRaisesRegex(ValueError, "Duplicate API"):
            api(APIS[0])(handle)

    def test_sql_statements_belong_to_repositories(self):
        """Verify that sql statements belong to repositories.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """
        root = Path(__file__).resolve().parents[1]
        for layer in ("controllers", "orchestrator", "middlewares", "services", "utilities", "scripts"):
            for path in (root / layer).rglob("*.py"):
                for node in ast.walk(ast.parse(path.read_text())):
                    if isinstance(node, ast.Call):
                        if isinstance(node.func, ast.Attribute):
                            self.assertNotEqual(node.func.attr, "exec_driver_sql", str(path))
                        if isinstance(node.func, ast.Name) and node.func.id == "text" and node.args:
                            query = ast.unparse(node.args[0]).upper()
                            for command in ("SELECT ", "INSERT INTO ", "DELETE FROM ", "UPDATE "):
                                self.assertNotIn(command, query, str(path))
