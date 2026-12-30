from collections.abc import Callable
from xml.etree.ElementTree import Element

from exceptions.http import UnauthorizedException
from utilities.security.abstraction import ISecurityUtility
from utilities.security.safe_xml import SafeXMLUtility


# A forged SAML answer has a signed part and another part with the name of an administrator.
# So the name is read only from the bytes that the signature covers.
class SamlAssertionUtility(ISecurityUtility):
    ASSERTION = "{urn:oasis:names:tc:SAML:2.0:assertion}Assertion"
    SUBJECT = "{urn:oasis:names:tc:SAML:2.0:assertion}Subject"
    NAME = "{urn:oasis:names:tc:SAML:2.0:assertion}NameID"

    # verify: from a maintained SAML or XML signature library. It checks the signature against
    # the certificate we stored, and the audience and times, and returns the signed bytes.
    # It raises when anything is wrong. Checking signatures is not done here.
    @classmethod
    def subject(cls, answer: bytes, verify: Callable[[bytes], bytes]) -> str:
        if len(list(SafeXMLUtility.parse(answer).iter(cls.ASSERTION))) != 1:
            raise UnauthorizedException("The sign-in must hold exactly one assertion")
        return cls._name(SafeXMLUtility.parse(verify(answer)))

    @classmethod
    def _name(cls, signed: Element) -> str:
        assertions = list(signed.iter(cls.ASSERTION))
        subjects = assertions[0].findall(cls.SUBJECT) if len(assertions) == 1 else []
        names = subjects[0].findall(cls.NAME) if len(subjects) == 1 else []
        # A comment inside a name splits its text, and some parsers then read only the start.
        if len(names) != 1 or len(names[0]) or not (names[0].text or "").strip():
            raise UnauthorizedException("The signed part does not name one person")
        return str(names[0].text).strip()

    @property
    def entity(self) -> str:
        return "SamlAssertionUtility"
