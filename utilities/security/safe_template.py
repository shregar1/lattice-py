import re
from collections.abc import Mapping

from exceptions.http import BadInputException
from utilities.security.abstraction import ISecurityUtility


# For a text that a person wrote with blanks in it, as "Hello {{ name }}". It only fills in the
# blanks: there is no template language in it that could run anything.
class SafeTemplateUtility(ISecurityUtility):
    BLANK = re.compile(r"\{\{ ?([a-z_]{1,64}) ?\}\}")
    MAXIMUM_TEXT = 100_000

    # What is filled in is never read as a blank itself. In HTML, escape the values first.
    @classmethod
    def fill(cls, text: str, values: Mapping[str, str]) -> str:
        if len(text) > cls.MAXIMUM_TEXT:
            raise BadInputException("The text is too long")
        unknown = {name for name in cls.BLANK.findall(text) if name not in values}
        if unknown:
            raise BadInputException(f"Nothing is known to fill in {', '.join(sorted(unknown))}")
        return cls.BLANK.sub(lambda blank: str(values[blank.group(1)]), text)

    @property
    def entity(self) -> str:
        return "SafeTemplateUtility"
