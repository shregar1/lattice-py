"""Provide verification email utilities operations.

Import disposable_email_domains, normalized_domain, email_domain from utilities.email.verification.

Class:
    None.

Method:
    disposable_email_domains() (list[str]): Return disposable email domains.
    normalized_domain(domain) (str): Return normalized domain.
    email_domain(email) (str): Return email domain.
    is_disposable_email(email) (bool): Check whether is disposable email.
    reject_disposable_email(email) (str): Reject disposable email.

Var:
    None.

Example:
    >>> from utilities.email.verification import disposable_email_domains
    >>> callable(disposable_email_domains)
    True
"""

import idna

from constants.disposable_email import DisposableEmail


def disposable_email_domains() -> list[str]:
    """Return disposable email domains.

    Args:
        None.

    Returns:
        list[str]: Disposable email domains result.

    Raises:
        None.
    """
    return sorted(DisposableEmail.DOMAINS)


# Lower case, and written the way DNS does: münchen.de is xn--mnchen-3ya.de.
def normalized_domain(domain: str) -> str:
    """Return normalized domain.

    Args:
        domain (str): Domain.

    Returns:
        str: Normalized domain result.

    Raises:
        None.
    """
    domain = domain.strip().rstrip(".")
    try:
        return idna.encode(domain, uts46=True).decode("ascii").lower()
    except idna.IDNAError:
        return domain.lower()


def email_domain(email: str) -> str:
    """Return email domain.

    Args:
        email (str): Email.

    Returns:
        str: Email domain result.

    Raises:
        None.
    """
    return normalized_domain(email.strip().rsplit("@", 1)[-1])


# A subdomain of a disposable domain is disposable too.
def is_disposable_email(email: str) -> bool:
    """Check whether is disposable email.

    Args:
        email (str): Email.

    Returns:
        bool: Whether the disposable email condition holds.

    Raises:
        None.
    """
    domain = email_domain(email)
    while domain:
        if domain in DisposableEmail.DOMAINS:
            return True
        domain = domain.partition(".")[2]
    return False


def reject_disposable_email(email: str) -> str:
    """Reject disposable email.

    Args:
        email (str): Email.

    Returns:
        str: Email returned to the caller.

    Raises:
        ValueError: Disposable email addresses are not accepted. Use a permanent email address.
    """
    if is_disposable_email(email):
        raise ValueError("Disposable email addresses are not accepted. Use a permanent email address.")
    return email
