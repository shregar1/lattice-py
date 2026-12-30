"""Select and construct model implementations.

Import ModelFactory from factories.model. Resolve registered implementations through the corresponding dependency.

Class:
    ModelFactory: Select and construct model implementations.

Method:
    None.

Var:
    None.

Example:
    >>> from factories.model import ModelFactory
    >>> callable(ModelFactory.registry)
    True
"""

from typing import Any

from abstractions.model import ModelLayer
from constants.layer.model import Model
from factories.abstraction import IFactory
from models.blacklist import Blacklist
from models.document import Document
from models.middleware_log import staff_access_log
from models.middleware_log import transaction_log


class ModelFactory(IFactory[ModelLayer]):
    # Add each model here under its name in constants/layer/model.py.
    """Select and construct model implementations.

    Attributes:
        None.

    Methods:
        registry() (dict[str, type[Any]]): Map supported keys to model implementations.

    Example:
        >>> from factories.model import ModelFactory
        >>> callable(ModelFactory.registry)
        True
    """

    def registry(self) -> dict[str, type[Any]]:
        """Map supported keys to model implementations.

        Args:
            None.

        Returns:
            dict[str, type[Any]]: Implementation types indexed by provider key.

        Raises:
            None.
        """
        return {
            Model.TRANSACTION_LOG: transaction_log,
            Model.STAFF_ACCESS_LOG: staff_access_log,
            Model.DOCUMENT: Document,
            Model.BLACKLIST: Blacklist,
        }
