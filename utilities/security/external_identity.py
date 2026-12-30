"""Provide reusable external identity operations.

Import ExternalIdentityUtility from utilities.security.external_identity.

Class:
    ExternalIdentityUtility: Provide reusable external identity operations.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.security.external_identity import ExternalIdentityUtility
    >>> from inspect import signature
    >>> 'claims' in signature(ExternalIdentityUtility.account_key).parameters
    True
"""

from collections.abc import Mapping
from typing import Any

from dependencies.exception import ExceptionDependency
from exceptions.app import UnauthorizedException
from utilities.security.abstraction import ISecurityUtility


# For "Sign in with Microsoft", Google and others. Give it claims from a token whose signature,
# issuer and audience were already checked.
class ExternalIdentityUtility(ISecurityUtility):
    # The key to store with the account. Never the email address: at some providers the
    # administrator of any tenant can set it to the address of somebody else.
    """Provide reusable external identity operations.

    Attributes:
        entity (str): Name used to identify the component within its layer.

    Methods:
        account_key(claims) (str): Return account key for ExternalIdentityUtility.
        verified_email(claims) (str | None): Return verified email for ExternalIdentityUtility.

    Example:
        >>> from utilities.security.external_identity import ExternalIdentityUtility
        >>> from inspect import signature
        >>> 'claims' in signature(ExternalIdentityUtility.account_key).parameters
        True
    """

    @staticmethod
    def account_key(claims: Mapping[str, Any]) -> str:
        """Return account key for ExternalIdentityUtility.

        Args:
            claims (Mapping[str, Any]): Claims.

        Returns:
            str: Account key result for ExternalIdentityUtility.

        Raises:
            UnauthorizedException: The sign-in does not say who it is for.
        """
        issuer, tenant, person = claims.get("iss"), claims.get("tid"), claims.get("oid")
        if not (tenant and person):
            tenant, person = "", claims.get("sub")
        parts = (issuer, tenant, person)
        if not issuer or not person or not all(isinstance(part, str) for part in parts):
            raise ExceptionDependency.create(UnauthorizedException, "The sign-in does not say who it is for")
        # A space cannot be in any of the parts, so two people never get the same key.
        if any(" " in part for part in parts):
            raise ExceptionDependency.create(UnauthorizedException, "The sign-in does not say who it is for")
        return " ".join(parts)

    # Only an address that the provider itself verified may link a sign-in to an account.
    @staticmethod
    def verified_email(claims: Mapping[str, Any]) -> str | None:
        """Return verified email for ExternalIdentityUtility.

        Args:
            claims (Mapping[str, Any]): Claims.

        Returns:
            str | None: Verified email result for ExternalIdentityUtility.

        Raises:
            None.
        """
        email = claims.get("email")
        if isinstance(email, str) and email and claims.get("email_verified") is True:
            return email.lower()
        return None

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
        return "ExternalIdentityUtility"
