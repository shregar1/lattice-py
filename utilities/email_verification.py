import json
from pathlib import Path
from typing import Annotated

import idna
from pydantic import AfterValidator, EmailStr

_DOMAINS = frozenset(
    json.loads(
        (Path(__file__).resolve().parents[1] / "constants/disposable_email_domains.json").read_text(
            encoding="utf-8"
        )
    )
)


def disposable_email_domains() -> list[str]:
    return sorted(_DOMAINS)


def is_disposable_email(email: str) -> bool:
    domain = email.strip().rsplit("@", 1)[-1].rstrip(".")
    try:
        domain = idna.encode(domain, uts46=True).decode("ascii").lower()
    except idna.IDNAError:
        return False  # EmailStr handles malformed addresses.
    while domain:
        if domain in _DOMAINS:
            return True
        domain = domain.partition(".")[2]
    return False


def reject_disposable_email(email: str) -> str:
    if is_disposable_email(email):
        raise ValueError("Disposable email addresses are not accepted. Use a permanent email address.")
    return email


PermanentEmail = Annotated[EmailStr, AfterValidator(reject_disposable_email)]
