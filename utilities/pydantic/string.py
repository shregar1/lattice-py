"""Define string pydantic utilities types.

Import StringField, TextField, DescriptionField from utilities.pydantic.string.

Class:
    StringField: Define string field behavior for IField.
    TextField: Define text field behavior for StringField.
    DescriptionField: Define description field behavior for TextField.
    NameField: Define name field behavior for StringField.
    EmailField: Define email field behavior for StringField.
    SecretField: Define secret field behavior for StringField.
    PasswordField: Define password field behavior for SecretField.
    TokenField: Define token field behavior for SecretField.
    OTPField: Define OTP field behavior for SecretField.
    Argon2Field: Define argon2 field behavior for SecretField.
    BcryptField: Define bcrypt field behavior for SecretField.
    URLField: Define URL field behavior for StringField.
    HTTPURLField: Define HTTPURL field behavior for URLField.
    PhoneField: Define phone field behavior for StringField.
    CodeField: Define code field behavior for StringField.
    CurrencyCodeField: Define currency code field behavior for CodeField.
    CountryCodeField: Define country code field behavior for CodeField.
    DialCodeField: Define dial code field behavior for CodeField.
    SlugField: Define slug field behavior for StringField.
    TimezoneField: Define timezone field behavior for StringField.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.pydantic.string import StringField
    >>> hasattr(StringField, "RULES")
    True
"""

from typing import Any, ClassVar, Self
from zoneinfo import ZoneInfo

from pydantic import AnyUrl, HttpUrl, TypeAdapter, validate_email
from pydantic_core import PydanticCustomError

from constants.auth import Auth
from utilities.email.verification import email_domain, normalized_domain, reject_disposable_email
from utilities.pydantic.abstraction import IField
from utilities.security.canonical_text import CanonicalTextUtility


class StringField(IField):
    """Define string field behavior for IField.

    Attributes:
        RULES (ClassVar[dict[str, Any]]): Named value for rules.

    Methods:
        None.

    Example:
        >>> from utilities.pydantic.string import StringField
        >>> hasattr(StringField, "RULES")
        True
    """

    RULES: ClassVar[dict[str, Any]] = {"allow_empty": True}


class TextField(StringField):
    """Define text field behavior for StringField.

    Attributes:
        RULES (ClassVar[dict[str, Any]]): Named value for rules.

    Methods:
        None.

    Example:
        >>> from utilities.pydantic.string import TextField
        >>> hasattr(TextField, "RULES")
        True
    """

    RULES: ClassVar[dict[str, Any]] = {"description": "Long text", "examples": ["A few sentences of text."]}


class DescriptionField(TextField):
    """Define description field behavior for TextField.

    Attributes:
        RULES (ClassVar[dict[str, Any]]): Named value for rules.

    Methods:
        None.

    Example:
        >>> from utilities.pydantic.string import DescriptionField
        >>> hasattr(DescriptionField, "RULES")
        True
    """

    RULES: ClassVar[dict[str, Any]] = {
        "description": "What this is, in a few sentences",
        "examples": ["Builds the booking API."],
    }


class NameField(StringField):
    """Define name field behavior for StringField.

    Attributes:
        RULES (ClassVar[dict[str, Any]]): Named value for rules.

    Methods:
        None.

    Example:
        >>> from utilities.pydantic.string import NameField
        >>> hasattr(NameField, "RULES")
        True
    """

    RULES: ClassVar[dict[str, Any]] = {
        "description": "Name",
        "examples": ["Asha Rao"],
        "allow_empty": False,
        "max_length": 255,
    }


# domains: the only domains accepted, as a list or a constants class. A subdomain is another domain.
# allow_disposable: for signing in, where an older account may use a disposable address.
class EmailField(StringField):
    """Define email field behavior for StringField.

    Attributes:
        RULES (ClassVar[dict[str, Any]]): Named value for rules.
        CHECKED (Any): Named value for checked.
        domains (list[str] | None): Domains.

    Methods:
        create(options) (Self): Create email field.
        check_rule(value) (Any): Check rule.
        check_domain(value) (None): Check domain.
        documented() (dict[str, Any]): Return documented for EmailField.

    Example:
        >>> from utilities.pydantic.string import EmailField
        >>> hasattr(EmailField, "RULES")
        True
    """

    RULES: ClassVar[dict[str, Any]] = {
        "allow_empty": False,
        "allow_disposable": False,
        "description": "Email address",
        "examples": ["person@example.com"],
        "max_length": 254,
        "json_schema_extra": {"format": "email"},
    }
    CHECKED = IField.CHECKED | {"domains", "allow_disposable"}

    domains: list[str] | None

    @classmethod
    def create(cls, options: dict[str, Any]) -> Self:
        """Create email field.

        Args:
            options (dict[str, Any]): Options controlling the operation.

        Returns:
            Self: Self returned to the caller.

        Raises:
            None.
        """
        self = super().create(options)
        domains = self.rules.get("domains")
        self.domains = None if domains is None else self._domains(domains)
        if self.domains is not None and "examples" not in options:
            self.rules["examples"] = [f"person@{self.domains[0]}"]
        return self

    def check_rule(self, value: Any) -> Any:
        """Check rule.

        Args:
            value (Any): Value to process.

        Returns:
            Any: Check rule result for EmailField.

        Raises:
            PydanticCustomError: Email_letters.
        """
        value = validate_email(super().check_rule(value))[1].lower()
        # An address that only looks like another one is refused, not changed into it.
        if CanonicalTextUtility.canonical(value) != value or CanonicalTextUtility.is_deceptive(value):
            raise PydanticCustomError("email_letters", "The email address has letters that are not accepted")
        self.check_domain(value)
        return value if self.rules["allow_disposable"] else reject_disposable_email(value)

    def check_domain(self, value: str) -> None:
        """Check domain.

        Args:
            value (str): Value to process.

        Returns:
            None.

        Raises:
            PydanticCustomError: Email_domain.
        """
        if self.domains is not None and email_domain(value) not in self.domains:
            raise PydanticCustomError(
                "email_domain",
                "Use an email address from: {domains}",
                {"domains": ", ".join(self.domains)},
            )

    def documented(self) -> dict[str, Any]:
        """Return documented for EmailField.

        Args:
            None.

        Returns:
            dict[str, Any]: Documented result for EmailField.

        Raises:
            None.
        """
        found = super().documented()
        return found if self.domains is None else {**found, "x-email-domains": self.domains}

    @classmethod
    def _domains(cls, domains: Any) -> list[str]:
        """Return domains for EmailField.

        Args:
            domains (Any): Domains.

        Returns:
            list[str]: Found returned to the caller.

        Raises:
            TypeError: Give the domains as a list.
        """
        if isinstance(domains, str):
            raise TypeError("Give the domains as a list")
        found = [normalized_domain(domain) for domain in cls.values(domains)]
        for domain in found:
            # Stops the app at start, and not at the first email, when a domain is misspelled.
            validate_email(f"person@{domain}")
        return found


# Left out when the DTO is printed or logged.
class SecretField(StringField):
    """Define secret field behavior for StringField.

    Attributes:
        RULES (ClassVar[dict[str, Any]]): Named value for rules.

    Methods:
        None.

    Example:
        >>> from utilities.pydantic.string import SecretField
        >>> hasattr(SecretField, "RULES")
        True
    """

    RULES: ClassVar[dict[str, Any]] = {"description": "Secret value", "repr": False, "allow_empty": False}


# The length is for a new password. Pass min_length=None where an old one is checked.
class PasswordField(SecretField):
    """Define password field behavior for SecretField.

    Attributes:
        RULES (ClassVar[dict[str, Any]]): Named value for rules.

    Methods:
        None.

    Example:
        >>> from utilities.pydantic.string import PasswordField
        >>> hasattr(PasswordField, "RULES")
        True
    """

    RULES: ClassVar[dict[str, Any]] = {
        "description": "Password",
        "min_length": Auth.PASSWORD_MIN_LENGTH,
        "max_length": Auth.PASSWORD_MAX_LENGTH,
        "json_schema_extra": {"format": "password"},
    }


class TokenField(SecretField):
    """Define token field behavior for SecretField.

    Attributes:
        RULES (ClassVar[dict[str, Any]]): Named value for rules.

    Methods:
        None.

    Example:
        >>> from utilities.pydantic.string import TokenField
        >>> hasattr(TokenField, "RULES")
        True
    """

    RULES: ClassVar[dict[str, Any]] = {"description": "Token"}


class OTPField(SecretField):
    """Define OTP field behavior for SecretField.

    Attributes:
        RULES (ClassVar[dict[str, Any]]): Named value for rules.

    Methods:
        None.

    Example:
        >>> from utilities.pydantic.string import OTPField
        >>> hasattr(OTPField, "RULES")
        True
    """

    RULES: ClassVar[dict[str, Any]] = {
        "description": "One-time code",
        "examples": ["482913"],
        "pattern": r"^[0-9]{4,8}$",
    }


# The hash of a password, never the password itself.
class Argon2Field(SecretField):
    """Define argon2 field behavior for SecretField.

    Attributes:
        RULES (ClassVar[dict[str, Any]]): Named value for rules.

    Methods:
        None.

    Example:
        >>> from utilities.pydantic.string import Argon2Field
        >>> hasattr(Argon2Field, "RULES")
        True
    """

    RULES: ClassVar[dict[str, Any]] = {
        "description": "Argon2 hash",
        "max_length": 255,
        "pattern": r"^\$argon2(id|i|d)\$(v=[0-9]+\$)?m=[0-9]+,t=[0-9]+,p=[0-9]+"
        r"\$[A-Za-z0-9+/]+\$[A-Za-z0-9+/]+$",
    }


# The hash of a password, never the password itself. Always 60 characters, with a cost from 4 to 31.
class BcryptField(SecretField):
    """Define bcrypt field behavior for SecretField.

    Attributes:
        RULES (ClassVar[dict[str, Any]]): Named value for rules.

    Methods:
        None.

    Example:
        >>> from utilities.pydantic.string import BcryptField
        >>> hasattr(BcryptField, "RULES")
        True
    """

    RULES: ClassVar[dict[str, Any]] = {
        "description": "Bcrypt hash",
        "pattern": r"^\$2[abxy]\$(0[4-9]|[12][0-9]|3[01])\$[./A-Za-z0-9]{53}$",
    }


class URLField(StringField):
    """Define URL field behavior for StringField.

    Attributes:
        RULES (ClassVar[dict[str, Any]]): Named value for rules.
        URL (TypeAdapter): Named value for url.

    Methods:
        check_rule(value) (Any): Check rule.

    Example:
        >>> from utilities.pydantic.string import URLField
        >>> hasattr(URLField, "RULES")
        True
    """

    RULES: ClassVar[dict[str, Any]] = {
        "allow_empty": False,
        "description": "URL",
        "examples": ["https://example.com/page"],
        "max_length": 2048,
        "json_schema_extra": {"format": "uri"},
    }
    URL = TypeAdapter(AnyUrl)

    def check_rule(self, value: Any) -> Any:
        """Check rule.

        Args:
            value (Any): Value to process.

        Returns:
            Any: Value returned to the caller.

        Raises:
            None.
        """
        value = super().check_rule(value)
        self.URL.validate_python(str(value))
        # Pydantic adds a slash to a bare host, so the value stays as it was sent.
        return value


class HTTPURLField(URLField):
    """Define HTTPURL field behavior for URLField.

    Attributes:
        RULES (ClassVar[dict[str, Any]]): Named value for rules.
        URL (TypeAdapter): Named value for url.

    Methods:
        None.

    Example:
        >>> from utilities.pydantic.string import HTTPURLField
        >>> hasattr(HTTPURLField, "RULES")
        True
    """

    RULES: ClassVar[dict[str, Any]] = {"description": "Web address starting with http or https"}
    URL = TypeAdapter(HttpUrl)


class PhoneField(StringField):
    """Define phone field behavior for StringField.

    Attributes:
        RULES (ClassVar[dict[str, Any]]): Named value for rules.

    Methods:
        None.

    Example:
        >>> from utilities.pydantic.string import PhoneField
        >>> hasattr(PhoneField, "RULES")
        True
    """

    RULES: ClassVar[dict[str, Any]] = {
        "allow_empty": False,
        "description": "Phone number, with or without the dialling code",
        "examples": ["8000000001"],
        "max_length": 32,
        "pattern": r"^\+?[0-9(][0-9 ().-]{2,30}[0-9]$",
    }


class CodeField(StringField):
    """Define code field behavior for StringField.

    Attributes:
        RULES (ClassVar[dict[str, Any]]): Named value for rules.

    Methods:
        None.

    Example:
        >>> from utilities.pydantic.string import CodeField
        >>> hasattr(CodeField, "RULES")
        True
    """

    RULES: ClassVar[dict[str, Any]] = {
        "description": "Lookup code",
        "examples": ["FULL_TIME"],
        "allow_empty": False,
        "max_length": 255,
    }


class CurrencyCodeField(CodeField):
    """Define currency code field behavior for CodeField.

    Attributes:
        RULES (ClassVar[dict[str, Any]]): Named value for rules.

    Methods:
        None.

    Example:
        >>> from utilities.pydantic.string import CurrencyCodeField
        >>> hasattr(CurrencyCodeField, "RULES")
        True
    """

    RULES: ClassVar[dict[str, Any]] = {
        "description": "Currency code of three letters (ISO 4217)",
        "examples": ["INR"],
        "max_length": 3,
        "pattern": r"^[A-Z]{3}$",
    }


# The country itself. A dialling code such as +91 is not one.
class CountryCodeField(CodeField):
    """Define country code field behavior for CodeField.

    Attributes:
        RULES (ClassVar[dict[str, Any]]): Named value for rules.

    Methods:
        None.

    Example:
        >>> from utilities.pydantic.string import CountryCodeField
        >>> hasattr(CountryCodeField, "RULES")
        True
    """

    RULES: ClassVar[dict[str, Any]] = {
        "description": "Country code of two letters (ISO 3166)",
        "examples": ["IN"],
        "max_length": 2,
        "pattern": r"^[A-Z]{2}$",
    }


class DialCodeField(CodeField):
    """Define dial code field behavior for CodeField.

    Attributes:
        RULES (ClassVar[dict[str, Any]]): Named value for rules.

    Methods:
        None.

    Example:
        >>> from utilities.pydantic.string import DialCodeField
        >>> hasattr(DialCodeField, "RULES")
        True
    """

    RULES: ClassVar[dict[str, Any]] = {
        "description": "Dialling code of the country",
        "examples": ["+91"],
        "max_length": 5,
        "pattern": r"^\+?[1-9][0-9]{0,3}$",
    }


class SlugField(StringField):
    """Define slug field behavior for StringField.

    Attributes:
        RULES (ClassVar[dict[str, Any]]): Named value for rules.

    Methods:
        None.

    Example:
        >>> from utilities.pydantic.string import SlugField
        >>> hasattr(SlugField, "RULES")
        True
    """

    RULES: ClassVar[dict[str, Any]] = {
        "allow_empty": False,
        "description": "Name used in a URL",
        "examples": ["sample-company"],
        "max_length": 255,
        "pattern": r"^[a-z0-9]+(?:-[a-z0-9]+)*$",
    }


class TimezoneField(StringField):
    """Define timezone field behavior for StringField.

    Attributes:
        RULES (ClassVar[dict[str, Any]]): Named value for rules.

    Methods:
        check_rule(value) (Any): Check rule.

    Example:
        >>> from utilities.pydantic.string import TimezoneField
        >>> hasattr(TimezoneField, "RULES")
        True
    """

    RULES: ClassVar[dict[str, Any]] = {
        "allow_empty": False,
        "description": "Time zone name",
        "examples": ["Asia/Kolkata"],
        "max_length": 100,
    }

    def check_rule(self, value: Any) -> Any:
        """Check rule.

        Args:
            value (Any): Value to process.

        Returns:
            Any: Value returned to the caller.

        Raises:
            ValueError: Unknown time zone.
        """
        value = super().check_rule(value)
        try:
            ZoneInfo(value)
        except (OSError, ValueError, KeyError):
            raise ValueError("Unknown time zone") from None
        return value
