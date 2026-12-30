from collections.abc import Mapping
from typing import Any

from exceptions.http import UnauthorizedException
from utilities.security.abstraction import ISecurityUtility


# For "Sign in with Microsoft", Google and others. Give it claims from a token whose signature,
# issuer and audience were already checked.
class ExternalIdentityUtility(ISecurityUtility):
    # The key to store with the account. Never the email address: at some providers the
    # administrator of any tenant can set it to the address of somebody else.
    @staticmethod
    def account_key(claims: Mapping[str, Any]) -> str:
        issuer, tenant, person = claims.get("iss"), claims.get("tid"), claims.get("oid")
        if not (tenant and person):
            tenant, person = "", claims.get("sub")
        parts = (issuer, tenant, person)
        if not issuer or not person or not all(isinstance(part, str) for part in parts):
            raise UnauthorizedException("The sign-in does not say who it is for")
        # A space cannot be in any of the parts, so two people never get the same key.
        if any(" " in part for part in parts):
            raise UnauthorizedException("The sign-in does not say who it is for")
        return " ".join(parts)

    # Only an address that the provider itself verified may link a sign-in to an account.
    @staticmethod
    def verified_email(claims: Mapping[str, Any]) -> str | None:
        email = claims.get("email")
        if isinstance(email, str) and email and claims.get("email_verified") is True:
            return email.lower()
        return None

    @property
    def entity(self) -> str:
        return "ExternalIdentityUtility"
