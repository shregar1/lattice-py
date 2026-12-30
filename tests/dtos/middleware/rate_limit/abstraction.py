"""Define the common interface for tests.dtos.middleware.rate_limit.

Use this module when assembling fixtures and test helpers for rate limit middleware dtos.

Class:
    IRateLimitMiddlewareDTOTest: Define the shared rate limit middleware DTO test contract.

Method:
    None.

Var:
    None.

Example:
    None.
"""

from tests.dtos.middleware.abstraction import IMiddlewareDTOTest


class IRateLimitMiddlewareDTOTest(IMiddlewareDTOTest):
    """Define the shared rate limit middleware DTO test contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        None.
    """
