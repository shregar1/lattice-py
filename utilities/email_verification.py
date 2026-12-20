from typing import List

import idna

from constants.disposable_email import DisposableEmail


def disposable_email_domains() -> List[str]:
    return sorted(DisposableEmail.DOMAINS)


# Lower case, and written the way DNS does: münchen.de is xn--mnchen-3ya.de.
def normalized_domain(domain: str) -> str:
    domain = domain.strip().rstrip(".")
    try:
        return idna.encode(domain, uts46=True).decode("ascii").lower()
    except idna.IDNAError:
        return domain.lower()


def email_domain(email: str) -> str:
    return normalized_domain(email.strip().rsplit("@", 1)[-1])


# A subdomain of a disposable domain is disposable too.
def is_disposable_email(email: str) -> bool:
    domain = email_domain(email)
    while domain:
        if domain in DisposableEmail.DOMAINS:
            return True
        domain = domain.partition(".")[2]
    return False


def reject_disposable_email(email: str) -> str:
    if is_disposable_email(email):
        raise ValueError(
            "Disposable email addresses are not accepted. Use a permanent email address."
        )
    return email
