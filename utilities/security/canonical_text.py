import unicodedata

from utilities.security.abstraction import ISecurityUtility


# Names that look alike must not become two accounts. Compare and store the canonical form.
class CanonicalTextUtility(ISecurityUtility):
    # Scripts that share letter shapes with Latin.
    LOOKALIKES = frozenset({"CYRILLIC", "GREEK", "ARMENIAN", "CHEROKEE", "COPTIC"})

    # One form for every spelling: full-width letters, capitals, joined accents, invisible signs.
    @staticmethod
    def canonical(text: str) -> str:
        form = unicodedata.normalize("NFKC", text).casefold()
        # Folding can undo the normal form, so it is made once more.
        form = unicodedata.normalize("NFKC", form)
        # Signs without a width would make two equal-looking names differ.
        visible = "".join(sign for sign in form if unicodedata.category(sign) not in {"Cf", "Cc"})
        return " ".join(visible.split())

    # Latin mixed with a script whose letters look the same, as in "аdmin" with a Cyrillic "а".
    @classmethod
    def is_deceptive(cls, text: str) -> bool:
        scripts = {
            unicodedata.name(sign, "").partition(" ")[0]
            for sign in unicodedata.normalize("NFKC", text)
            if sign.isalpha()
        }
        return "LATIN" in scripts and not scripts.isdisjoint(cls.LOOKALIKES)

    @property
    def entity(self) -> str:
        return "CanonicalTextUtility"
