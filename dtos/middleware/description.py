"""Represent API description data exchanged between layers.

Import APIDescriptionDTO, Text from dtos.middleware.description.

Class:
    APIDescriptionDTO: Represent API description data exchanged between layers.

Method:
    None.

Var:
    Text (Any): Text.

Example:
    >>> from dtos.middleware.description import APIDescriptionDTO
    >>> from inspect import signature
    >>> 'user_types' in signature(APIDescriptionDTO.text).parameters
    True
"""

from collections.abc import Sequence
from typing import Annotated

from pydantic import ConfigDict, StringConstraints

from dtos.middleware.abstraction import IMiddlewareDTO
from utilities.pydantic import TextField

Text = Annotated[str, StringConstraints(strip_whitespace=True, min_length=20, max_length=700)]


class APIDescriptionDTO(IMiddlewareDTO):
    """Represent API description data exchanged between layers.

    Attributes:
        model_config (ConfigDict): Pydantic settings applied when validating and serializing this model.
        does (Text): What the API does.
        use_when (Text): When to use it.
        avoid_when (Text): When not to use it, and which API to use instead, if there is one.
        result (Text): What comes back.
        before (Text | None): What the caller needs first, such as where a URN comes from.
        effects (Text | None): What changes, who is notified and whether it can be undone. Null: nothing changes.
        entity (str): Name used to identify the component within its layer.

    Methods:
        text(user_types) (str): Return text for APIDescriptionDTO.

    Example:
        >>> from dtos.middleware.description import APIDescriptionDTO
        >>> from inspect import signature
        >>> 'user_types' in signature(APIDescriptionDTO.text).parameters
        True
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        json_schema_extra={"description": "What an agent reads to choose an API and to call it correctly."},
    )

    does: Text = TextField.output(description="What the API does")
    use_when: Text = TextField.output(description="When to use it")
    avoid_when: Text = TextField.output(
        description="When not to use it, and which API to use instead, if there is one"
    )
    result: Text = TextField.output(description="What comes back")
    before: Text | None = TextField.output(
        default=None, description="What the caller needs first, such as where a URN comes from"
    )
    effects: Text | None = TextField.output(
        default=None,
        description="What changes, who is notified and whether it can be undone. Null: nothing changes.",
    )

    def text(self, user_types: Sequence[str]) -> str:
        """Return text for APIDescriptionDTO.

        Args:
            user_types (Sequence[str]): User types.

        Returns:
            str: Text result for APIDescriptionDTO.

        Raises:
            None.
        """
        users = ", ".join(name.replace("_", " ").lower() for name in user_types)
        blocks = (
            (None, self.does),
            ("Use it when", self.use_when),
            ("Do not use it when", self.avoid_when),
            ("Who can use it", f"{users}."),
            ("Before calling", self.before),
            ("Result", self.result),
            ("Effects", self.effects or "None. Nothing is changed."),
        )
        return "\n\n".join(f"{name}: {text}" if name else text for name, text in blocks if text)

    @property
    def entity(self) -> str:
        """Return the name used to identify this component in its layer.

        Args:
            None.

        Returns:
            str: Layer entity name.

        Raises:
            None.
        """
        return "APIDescriptionDTO"
