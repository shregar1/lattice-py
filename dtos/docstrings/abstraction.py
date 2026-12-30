"""Parse the ordered sections shared by the four Python docstring formats.

Extend IDocstringDTO when adding implementations to dtos.docstrings.

Class:
    IDocstringDTO: Validate a summary and map each declared heading to its documented entries.

Method:
    None.

Var:
    Text (Any): Nonempty documentation text with surrounding whitespace removed.
    Entries (Any): Mapping of section labels to nonempty descriptions.

Example:
    >>> from dtos.docstrings.abstraction import IDocstringDTO
    >>> from inspect import signature
    >>> 'text' in signature(IDocstringDTO.from_docstring).parameters
    True
"""

import inspect
import re
from typing import Annotated, Self

from pydantic import StringConstraints

from dtos.abstraction import IDTO

Text = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
Entries = dict[Text, Text]


class IDocstringDTO(IDTO):
    """Validate a summary and map each declared heading to its documented entries.

    Attributes:
        summary (Text): One sentence stating the purpose of the documented object.
        description (Text | None): Additional context and usage guidance.
        entity (str): Name used to identify the component within its layer.

    Methods:
        from_docstring(text) (Self): Parse raw or cleaned Python documentation and reject missing, duplicated or misplaced sections.

    Example:
        >>> from dtos.docstrings.abstraction import IDocstringDTO
        >>> from inspect import signature
        >>> 'text' in signature(IDocstringDTO.from_docstring).parameters
        True
    """

    summary: Text
    description: Text | None = None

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
        return type(self).__name__

    @classmethod
    def from_docstring(cls, text: str) -> Self:
        """Parse raw or cleaned Python documentation and reject missing, duplicated or misplaced sections.

        Args:
            text (str): Raw __doc__ or an already dedented docstring.

        Returns:
            Self: Validated summary, description and sections for the selected format.

        Raises:
            ValueError: A heading, entry, indentation level or required value is invalid.
        """
        text = inspect.cleandoc(text)
        headings = [field.alias for field in cls.model_fields.values() if field.alias]
        blocks = re.split(r"^([A-Z][a-z]+):\n", text, flags=re.MULTILINE)
        if blocks[1::2] != headings:
            raise ValueError("Expected sections in order: " + ", ".join(headings))
        summary, _, description = blocks[0].strip().partition("\n")
        values: dict[str, object] = {"summary": summary, "description": description.strip() or None}
        for title, block in zip(blocks[1::2], blocks[2::2], strict=True):
            lines = block.rstrip().splitlines()
            if not lines or any(line and not line.startswith("    ") for line in lines):
                raise ValueError(f"Expected indented content in {title}")
            content = "\n".join(line[4:] for line in lines)
            if title in ("Example", "Returns"):
                if title == "Example" and content != "None." and ">>>" not in content:
                    raise ValueError("Example must use a doctest prompt")
                if title == "Returns" and content != "None." and ": " not in content:
                    raise ValueError("Returns must state a type and description")
                values[title] = None if content == "None." else content
                continue
            entries = {}
            if content != "None.":
                for line in content.splitlines():
                    key, sep, detail = line.partition(": ")
                    if title in {"Args", "Attributes", "Var", "Methods", "Method"} and (
                        " (" not in key or not key.endswith(")")
                    ):
                        raise ValueError(f"Missing type in {title}")
                    if not sep or key in entries:
                        raise ValueError(f"Invalid or repeated entry in {title}")
                    entries[key] = detail
            values[title] = entries
        return cls.model_validate(values)
