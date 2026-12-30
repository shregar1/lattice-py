"""Provide reusable request framing operations.

Import RequestFramingUtility from utilities.security.request_framing.

Class:
    RequestFramingUtility: Provide reusable request framing operations.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.security.request_framing import RequestFramingUtility
    >>> from inspect import signature
    >>> 'headers' in signature(RequestFramingUtility.problem).parameters
    True
"""

from collections.abc import Iterable

from utilities.security.abstraction import ISecurityUtility


# A proxy and the app must agree on where a request ends. When its headers can be read in two
# ways, part of it could be taken for the start of somebody else's request.
class RequestFramingUtility(ISecurityUtility):
    # What is wrong with the headers of an HTTP/1 request, or None.
    """Provide reusable request framing operations.

    Attributes:
        entity (str): Name used to identify the component within its layer.

    Methods:
        problem(headers) (str | None): Return problem for RequestFramingUtility.

    Example:
        >>> from utilities.security.request_framing import RequestFramingUtility
        >>> from inspect import signature
        >>> 'headers' in signature(RequestFramingUtility.problem).parameters
        True
    """

    @staticmethod
    def problem(headers: Iterable[tuple[bytes, bytes]]) -> str | None:
        """Return problem for RequestFramingUtility.

        Args:
            headers (Iterable[tuple[bytes, bytes]]): Header values for the exchange.

        Returns:
            str | None: Problem result for RequestFramingUtility.

        Raises:
            None.
        """
        lengths, encodings = [], []
        for name, value in headers:
            name = name.lower()
            if name == b"content-length":
                lengths.append(value)
            elif name == b"transfer-encoding":
                encodings.append(value.strip().lower())
        if lengths and encodings:
            return "Send Content-Length or Transfer-Encoding, not both"
        if len(lengths) > 1:
            return "Send Content-Length once"
        # "+5", "5, 5" and " 5" are numbers to some servers and not to others.
        if lengths and not (lengths[0].isascii() and lengths[0].isdigit()):
            return "Content-Length must be a whole number"
        if encodings and encodings != [b"chunked"]:
            return "The only Transfer-Encoding accepted is chunked"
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
        return "RequestFramingUtility"
