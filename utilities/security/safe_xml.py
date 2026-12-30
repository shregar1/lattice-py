"""Provide reusable safe XML operations.

Import SafeXMLUtility from utilities.security.safe_xml.

Class:
    SafeXMLUtility: Provide reusable safe XML operations.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.security.safe_xml import SafeXMLUtility
    >>> hasattr(SafeXMLUtility, "MAXIMUM_BYTES")
    True
"""

from typing import Any, NoReturn
from xml.etree import ElementTree
from xml.parsers import expat

from dependencies.exception import ExceptionDependency
from exceptions.app import BadInputException
from utilities.security.abstraction import ISecurityUtility


# XML from outside. A document type can read files of this computer or grow without an end, so a
# document that has one is refused before anything in it is resolved.
class SafeXMLUtility(ISecurityUtility):
    """Provide reusable safe XML operations.

    Attributes:
        MAXIMUM_BYTES (Any): Named value for maximum bytes.
        entity (str): Name used to identify the component within its layer.

    Methods:
        parse(data, maximum=...) (ElementTree.Element): Parse safe XML utility.

    Example:
        >>> from utilities.security.safe_xml import SafeXMLUtility
        >>> hasattr(SafeXMLUtility, "MAXIMUM_BYTES")
        True
    """

    MAXIMUM_BYTES = 5 * 1024 * 1024

    @classmethod
    def parse(cls, data: bytes, maximum: int = MAXIMUM_BYTES) -> ElementTree.Element:
        """Parse safe XML utility.

        Args:
            data (bytes): Input data for this operation.
            maximum (int): Maximum.

        Returns:
            ElementTree.Element: Parse result for SafeXMLUtility.

        Raises:
            BadInputException: The XML cannot be larger than maximum bytes. The XML is not valid.
        """
        if len(data) > maximum:
            raise ExceptionDependency.create(
                BadInputException, f"The XML cannot be larger than {maximum} bytes"
            )
        try:
            check = expat.ParserCreate()
            check.StartDoctypeDeclHandler = cls._refuse
            check.EntityDeclHandler = cls._refuse
            check.ExternalEntityRefHandler = cls._refuse
            check.Parse(data, True)
            return ElementTree.fromstring(data)
        except (expat.ExpatError, ElementTree.ParseError, ValueError, LookupError):
            raise ExceptionDependency.create(BadInputException, "The XML is not valid") from None

    @staticmethod
    def _refuse(*_: Any) -> NoReturn:
        """Refuse safe XML utility.

        Args:
            _ (Any): _.

        Returns:
            NoReturn: Control does not return to the caller.

        Raises:
            BadInputException: XML with a document type is not accepted.
        """
        raise ExceptionDependency.create(BadInputException, "XML with a document type is not accepted")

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
        return "SafeXMLUtility"
