from typing import Any, NoReturn
from xml.etree import ElementTree
from xml.parsers import expat

from exceptions.http import BadInputException
from utilities.security.abstraction import ISecurityUtility


# XML from outside. A document type can read files of this computer or grow without an end, so a
# document that has one is refused before anything in it is resolved.
class SafeXMLUtility(ISecurityUtility):
    MAXIMUM_BYTES = 5 * 1024 * 1024

    @classmethod
    def parse(cls, data: bytes, maximum: int = MAXIMUM_BYTES) -> ElementTree.Element:
        if len(data) > maximum:
            raise BadInputException(f"The XML cannot be larger than {maximum} bytes")
        try:
            check = expat.ParserCreate()
            check.StartDoctypeDeclHandler = cls._refuse
            check.EntityDeclHandler = cls._refuse
            check.ExternalEntityRefHandler = cls._refuse
            check.Parse(data, True)
            return ElementTree.fromstring(data)
        except (expat.ExpatError, ElementTree.ParseError, ValueError, LookupError):
            raise BadInputException("The XML is not valid") from None

    @staticmethod
    def _refuse(*_: Any) -> NoReturn:
        raise BadInputException("XML with a document type is not accepted")

    @property
    def entity(self) -> str:
        return "SafeXMLUtility"
