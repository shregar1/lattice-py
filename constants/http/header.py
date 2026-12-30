"""Define the supported values for HTTP header.

Import HTTPHeader from constants.http.header.

Class:
    HTTPHeader: Define the supported values for HTTP header.

Method:
    None.

Var:
    None.

Example:
    >>> from constants.http.header import HTTPHeader
    >>> hasattr(HTTPHeader, "CONTENT_TYPE")
    True
"""

from typing import Final

from constants.http.abstraction import IHTTPConstant


class HTTPHeader(IHTTPConstant):
    """Define the supported values for HTTP header.

    Attributes:
        CONTENT_TYPE (Final[str]): Named value for content type.
        CONTENT_LENGTH (Final[str]): Named value for content length.
        ACCEPT (Final[str]): Named value for accept.
        AUTHORIZATION (Final[str]): Named value for authorization.
        ORIGIN (Final[str]): Named value for origin.
        COOKIE (Final[str]): Named value for cookie.
        SET_COOKIE (Final[str]): Named value for set cookie.
        LOCATION (Final[str]): Named value for location.
        CACHE_CONTROL (Final[str]): Named value for cache control.
        ETAG (Final[str]): Named value for etag.
        IF_NONE_MATCH (Final[str]): Named value for if none match.
        HOST (Final[str]): Named value for host.
        USER_AGENT (Final[str]): Named value for user agent.
        REFERER (Final[str]): Named value for referer.
        X_AGENT (Final[str]): Named value for x agent.
        X_AGENT_KEY (Final[str]): Named value for x agent key.
        X_MCP_KEY (Final[str]): Named value for x mcp key.
        X_REQUEST_ID (Final[str]): Named value for x request id.
        X_CORRELATION_ID (Final[str]): Named value for x correlation id.
        X_TRANSACTION_URN (Final[str]): Named value for x transaction urn.
        X_REFERENCE_ID (Final[str]): Named value for x reference id.
        X_TRANSACTION_ID (Final[str]): Named value for x transaction id.
        X_DEVICE_FINGERPRINT (Final[str]): Named value for x device fingerprint.
        X_REFERENCE_URN (Final[str]): Named value for x reference urn.
        X_FORWARDED_FOR (Final[str]): Named value for x forwarded for.
        X_FORWARDED_PROTO (Final[str]): Named value for x forwarded proto.
        X_REAL_IP (Final[str]): Named value for x real ip.
        X_API_KEY (Final[str]): Named value for x api key.
        X_WEBHOOK_SIGNATURE (Final[str]): Named value for x webhook signature.
        X_WEBHOOK_TIMESTAMP (Final[str]): Named value for x webhook timestamp.
        STRIPE_SIGNATURE (Final[str]): Named value for stripe signature.
        IDEMPOTENCY_KEY (Final[str]): Named value for idempotency key.
        TRACEPARENT (Final[str]): Named value for traceparent.
        TRACESTATE (Final[str]): Named value for tracestate.
        X_B3_TRACEID (Final[str]): Named value for x b3 traceid.
        X_B3_SPANID (Final[str]): Named value for x b3 spanid.
        X_B3_SAMPLED (Final[str]): Named value for x b3 sampled.
        CONTENT_ENCODING (Final[str]): Named value for content encoding.
        TRANSFER_ENCODING (Final[str]): Named value for transfer encoding.
        ACCEPT_ENCODING (Final[str]): Named value for accept encoding.
        ACCEPT_LANGUAGE (Final[str]): Named value for accept language.
        STRICT_TRANSPORT_SECURITY (Final[str]): Named value for strict transport security.
        X_FRAME_OPTIONS (Final[str]): Named value for x frame options.
        X_CONTENT_TYPE_OPTIONS (Final[str]): Named value for x content type options.
        X_XSS_PROTECTION (Final[str]): Named value for x xss protection.
        CONTENT_SECURITY_POLICY (Final[str]): Named value for content security policy.
        REFERRER_POLICY (Final[str]): Named value for referrer policy.
        ACCESS_CONTROL_ALLOW_ORIGIN (Final[str]): Named value for access control allow origin.
        ACCESS_CONTROL_ALLOW_METHODS (Final[str]): Named value for access control allow methods.
        ACCESS_CONTROL_ALLOW_HEADERS (Final[str]): Named value for access control allow headers.
        ACCESS_CONTROL_EXPOSE_HEADERS (Final[str]): Named value for access control expose headers.
        ACCESS_CONTROL_MAX_AGE (Final[str]): Named value for access control max age.
        ACCESS_CONTROL_ALLOW_CREDENTIALS (Final[str]): Named value for access control allow credentials.
        ACCESS_CONTROL_REQUEST_METHOD (Final[str]): Named value for access control request method.
        ACCESS_CONTROL_REQUEST_HEADERS (Final[str]): Named value for access control request headers.
        VARY (Final[str]): Named value for vary.
        entity (str): Name used to identify the component within its layer.

    Methods:
        None.

    Example:
        >>> from constants.http.header import HTTPHeader
        >>> hasattr(HTTPHeader, "CONTENT_TYPE")
        True
    """

    CONTENT_TYPE: Final[str] = "content-type"
    CONTENT_LENGTH: Final[str] = "content-length"
    ACCEPT: Final[str] = "accept"
    AUTHORIZATION: Final[str] = "authorization"
    ORIGIN: Final[str] = "origin"
    COOKIE: Final[str] = "cookie"
    SET_COOKIE: Final[str] = "set-cookie"
    LOCATION: Final[str] = "location"
    CACHE_CONTROL: Final[str] = "cache-control"
    ETAG: Final[str] = "etag"
    IF_NONE_MATCH: Final[str] = "if-none-match"
    HOST: Final[str] = "host"
    USER_AGENT: Final[str] = "user-agent"
    REFERER: Final[str] = "referer"
    X_AGENT: Final[str] = "x-agent"
    X_AGENT_KEY: Final[str] = "x-agent-key"
    X_MCP_KEY: Final[str] = "x-mcp-key"
    X_REQUEST_ID: Final[str] = "x-request-id"
    X_CORRELATION_ID: Final[str] = "x-correlation-id"
    X_TRANSACTION_URN: Final[str] = "x-transaction-urn"
    X_REFERENCE_ID: Final[str] = "x-reference-id"
    X_TRANSACTION_ID: Final[str] = "x-transaction-id"
    X_DEVICE_FINGERPRINT: Final[str] = "x-device-fingerprint"
    X_REFERENCE_URN: Final[str] = "x-reference-urn"
    X_FORWARDED_FOR: Final[str] = "x-forwarded-for"
    X_FORWARDED_PROTO: Final[str] = "x-forwarded-proto"
    X_REAL_IP: Final[str] = "x-real-ip"
    X_API_KEY: Final[str] = "x-api-key"
    X_WEBHOOK_SIGNATURE: Final[str] = "x-webhook-signature"
    X_WEBHOOK_TIMESTAMP: Final[str] = "x-webhook-timestamp"
    STRIPE_SIGNATURE: Final[str] = "stripe-signature"
    IDEMPOTENCY_KEY: Final[str] = "idempotency-key"
    TRACEPARENT: Final[str] = "traceparent"
    TRACESTATE: Final[str] = "tracestate"
    X_B3_TRACEID: Final[str] = "x-b3-traceid"
    X_B3_SPANID: Final[str] = "x-b3-spanid"
    X_B3_SAMPLED: Final[str] = "x-b3-sampled"
    CONTENT_ENCODING: Final[str] = "content-encoding"
    TRANSFER_ENCODING: Final[str] = "transfer-encoding"
    ACCEPT_ENCODING: Final[str] = "accept-encoding"
    ACCEPT_LANGUAGE: Final[str] = "accept-language"
    STRICT_TRANSPORT_SECURITY: Final[str] = "strict-transport-security"
    X_FRAME_OPTIONS: Final[str] = "x-frame-options"
    X_CONTENT_TYPE_OPTIONS: Final[str] = "x-content-type-options"
    X_XSS_PROTECTION: Final[str] = "x-xss-protection"
    CONTENT_SECURITY_POLICY: Final[str] = "content-security-policy"
    REFERRER_POLICY: Final[str] = "referrer-policy"
    ACCESS_CONTROL_ALLOW_ORIGIN: Final[str] = "access-control-allow-origin"
    ACCESS_CONTROL_ALLOW_METHODS: Final[str] = "access-control-allow-methods"
    ACCESS_CONTROL_ALLOW_HEADERS: Final[str] = "access-control-allow-headers"
    ACCESS_CONTROL_EXPOSE_HEADERS: Final[str] = "access-control-expose-headers"
    ACCESS_CONTROL_MAX_AGE: Final[str] = "access-control-max-age"
    ACCESS_CONTROL_ALLOW_CREDENTIALS: Final[str] = "access-control-allow-credentials"
    ACCESS_CONTROL_REQUEST_METHOD: Final[str] = "access-control-request-method"
    ACCESS_CONTROL_REQUEST_HEADERS: Final[str] = "access-control-request-headers"
    VARY: Final[str] = "vary"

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
        return "HTTPHeader"
