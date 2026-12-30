"""Test layer providers behavior.

Run these cases with python -m pytest tests/test_layer_providers.py.

Class:
    LayerProviderTests: Exercise layer provider behavior.

Method:
    None.

Var:
    None.

Example:
    None.
"""

from unittest import TestCase
from unittest.mock import Mock

from abstractions.dependency import dependency_scope
from constants.layer.model import Model
from constants.layer.repository import Repository
from dependencies import DTODependency, ExceptionDependency, ModelDependency, RepositoryDependency
from dependencies.dto import dto_type
from dtos.response.document.upload import UploadDocumentResponseDTO
from exceptions.app import ConflictException
from exceptions.http import ConflictException as HTTPConflict
from factories.exception import ExceptionFactory
from tests.abstraction import ITest


class LayerProviderTests(ITest, TestCase):
    """Exercise layer provider behavior.

    Attributes:
        None.

    Methods:
        test_schema_override_is_scoped_and_cached() (None): Verify that schema override is scoped and cached.
        test_repository_receives_overridden_model() (None): Verify that repository receives overridden model.
        test_http_translation_preserves_message_and_domain_code() (None): Verify that http translation preserves message and domain code.

    Example:
        None.
    """

    def test_schema_override_is_scoped_and_cached(self):
        """Verify that schema override is scoped and cached.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """
        schema = UploadDocumentResponseDTO
        override = Mock(return_value=schema)
        with dependency_scope({DTODependency(schema.__name__): lambda: override()}):
            self.assertIs(dto_type(schema), schema)
            self.assertIs(dto_type(schema), schema)
        self.assertIs(dto_type(schema), schema)
        override.assert_called_once_with()

    def test_repository_receives_overridden_model(self):
        """Verify that repository receives overridden model.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """
        model = Mock(__table__=object())
        with dependency_scope({ModelDependency(Model.DOCUMENT): lambda: model}):
            repository = RepositoryDependency(Repository.UPLOAD).resolve(postgres_database=Mock())
        self.assertIs(repository.model, model)

    def test_http_translation_preserves_message_and_domain_code(self):
        """Verify that http translation preserves message and domain code.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """
        error = ExceptionDependency.create(ConflictException, "Already stored")
        self.assertNotIsInstance(error, HTTPConflict)
        response = ExceptionFactory().translate(error)
        self.assertIsInstance(response, HTTPConflict)
        self.assertEqual(
            (response.status_code, response.key, response.message), (409, error.key, "Already stored")
        )
