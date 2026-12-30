"""Provide reusable canonical text operations.

Import CanonicalTextUtility from utilities.security.canonical_text.

Class:
    CanonicalTextUtility: Provide reusable canonical text operations.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.security.canonical_text import CanonicalTextUtility
    >>> hasattr(CanonicalTextUtility, "LOOKALIKES")
    True
"""

import unicodedata

from utilities.security.abstraction import ISecurityUtility


# Names that look alike must not become two accounts. Compare and store the canonical form.
class CanonicalTextUtility(ISecurityUtility):
    # Scripts that share letter shapes with Latin.
    """Provide reusable canonical text operations.

    Attributes:
        LOOKALIKES (frozenset): Named value for lookalikes.
        entity (str): Name used to identify the component within its layer.

    Methods:
        canonical(text) (str): Return canonical for CanonicalTextUtility.
        is_deceptive(text) (bool): Check whether is deceptive.

    Example:
        >>> from utilities.security.canonical_text import CanonicalTextUtility
        >>> hasattr(CanonicalTextUtility, "LOOKALIKES")
        True
    """

    LOOKALIKES = frozenset({"CYRILLIC", "GREEK", "ARMENIAN", "CHEROKEE", "COPTIC"})

    # One form for every spelling: full-width letters, capitals, joined accents, invisible signs.
    @staticmethod
    def canonical(text: str) -> str:
        """Return canonical for CanonicalTextUtility.

        Args:
            text (str): Text.

        Returns:
            str: Canonical result for CanonicalTextUtility.

        Raises:
            None.
        """
        form = unicodedata.normalize("NFKC", text).casefold()
        # Folding can undo the normal form, so it is made once more.
        form = unicodedata.normalize("NFKC", form)
        # Signs without a width would make two equal-looking names differ.
        visible = "".join(sign for sign in form if unicodedata.category(sign) not in {"Cf", "Cc"})
        return " ".join(visible.split())

    # Latin mixed with a script whose letters look the same, as in "аdmin" with a Cyrillic "а".
    @classmethod
    def is_deceptive(cls, text: str) -> bool:
        """Check whether is deceptive.

        Args:
            text (str): Text.

        Returns:
            bool: Whether the deceptive condition holds.

        Raises:
            None.
        """
        scripts = {
            unicodedata.name(sign, "").partition(" ")[0]
            for sign in unicodedata.normalize("NFKC", text)
            if sign.isalpha()
        }
        return "LATIN" in scripts and not scripts.isdisjoint(cls.LOOKALIKES)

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
        return "CanonicalTextUtility"
