"""Provide reusable safe template operations.

Import SafeTemplateUtility from utilities.security.safe_template.

Class:
    SafeTemplateUtility: Provide reusable safe template operations.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.security.safe_template import SafeTemplateUtility
    >>> hasattr(SafeTemplateUtility, "BLANK")
    True
"""

import re
from collections.abc import Mapping

from dependencies.exception import ExceptionDependency
from exceptions.app import BadInputException
from utilities.security.abstraction import ISecurityUtility


# For a text that a person wrote with blanks in it, as "Hello {{ name }}". It only fills in the
# blanks: there is no template language in it that could run anything.
class SafeTemplateUtility(ISecurityUtility):
    """Provide reusable safe template operations.

    Attributes:
        BLANK (Any): Named value for blank.
        MAXIMUM_TEXT (int): Named value for maximum text.
        entity (str): Name used to identify the component within its layer.

    Methods:
        fill(text, values) (str): Fill safe template utility.

    Example:
        >>> from utilities.security.safe_template import SafeTemplateUtility
        >>> hasattr(SafeTemplateUtility, "BLANK")
        True
    """

    BLANK = re.compile(r"\{\{ ?([a-z_]{1,64}) ?\}\}")
    MAXIMUM_TEXT = 100_000

    # What is filled in is never read as a blank itself. In HTML, escape the values first.
    @classmethod
    def fill(cls, text: str, values: Mapping[str, str]) -> str:
        """Fill safe template utility.

        Args:
            text (str): Text.
            values (Mapping[str, str]): Values.

        Returns:
            str: Fill result for SafeTemplateUtility.

        Raises:
            BadInputException: The text is too long. Nothing is known to fill in ', '.join(sorted(unknown)).
        """
        if len(text) > cls.MAXIMUM_TEXT:
            raise ExceptionDependency.create(BadInputException, "The text is too long")
        unknown = {name for name in cls.BLANK.findall(text) if name not in values}
        if unknown:
            raise ExceptionDependency.create(
                BadInputException, f"Nothing is known to fill in {', '.join(sorted(unknown))}"
            )
        return cls.BLANK.sub(lambda blank: str(values[blank.group(1)]), text)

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
        return "SafeTemplateUtility"
