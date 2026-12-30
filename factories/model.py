from typing import Any

from abstractions.model import ModelLayer
from constants.layer.model import Model
from factories.abstraction import IFactory
from models.blacklist import Blacklist
from models.document import Document


class ModelFactory(IFactory[ModelLayer]):
    # Add each model here under its name in constants/layer/model.py.
    def registry(self) -> dict[str, type[Any]]:
        return {
            Model.DOCUMENT: Document,
            Model.BLACKLIST: Blacklist,
        }
