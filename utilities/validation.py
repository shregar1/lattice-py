"""Provide reusable validation operations.

Import ValidationUtility, canonical_uuid from utilities.validation.

Class:
    ValidationUtility: Provide reusable validation operations.

Method:
    canonical_uuid(value) (uuid.UUID | None): Return canonical uuid.

Var:
    None.

Example:
    >>> from utilities.validation import ValidationUtility
    >>> hasattr(ValidationUtility, "MAXIMUM_TEXT")
    True
"""

import html
import ipaddress
import re
import ulid
import uuid
from datetime import datetime
from decimal import Decimal, DecimalException
from typing import Any

from dependencies.exception import ExceptionDependency
from exceptions.app import BadInputException
from utilities.abstraction import IUtility


def canonical_uuid(value: str) -> uuid.UUID | None:
    """Return canonical uuid.

    Args:
        value (str): Value to process.

    Returns:
        uuid.UUID | None: Canonical uuid result.

    Raises:
        None.
    """
    try:
        parsed = uuid.UUID(value)
    except ValueError:
        return None
    return parsed if str(parsed) == value else None


class ValidationUtility(IUtility):
    """Provide reusable validation operations.

    Attributes:
        MAXIMUM_TEXT (int): Named value for maximum text.
        entity (str): Name used to identify the component within its layer.

    Methods:
        validate_none(value, field_name='field', required=True) (bool): Validate none.
        validate_instance(value, expected_type, field_name='field', required=True, disallow_bool=False) (Any): Validate instance.
        validate_empty(value, field_name='field') (Any): Validate empty.
        validate_regex(value, pattern, field_name='field', message=None) (str): Validate regex.
        validate_among(value, candidates, field_name='field', class_name=None) (Any): Validate among.
        validate_urn(value, field_name='urn', required=True) (str | None): Validate urn.
        validate_id(value, field_name='id', required=True) (int | None): Validate id.
        validate_string(value, field_name='string', required=True) (str | None): Validate string.
        validate_bool(value, field_name='bool', required=False) (bool | None): Validate bool.
        validate_int(value, field_name='int', required=True) (int | None): Validate int.
        validate_float(value, field_name='float', required=True) (float | None): Validate float.
        validate_decimal(value, field_name='decimal', required=True) (Decimal | None): Validate decimal.
        validate_list(value, field_name='list', required=True) (list | None): Validate list.
        validate_dict(value, field_name='dict', required=True) (dict | None): Validate dict.
        validate_tuple(value, field_name='tuple', required=True) (tuple | None): Validate tuple.
        validate_set(value, field_name='set', required=True) (set | None): Validate set.
        validate_code(value, valid_codes=None, field_name='code', required=True, class_name=None) (str | None): Validate code.
        validate_datetime(value, field_name='datetime', required=True) (datetime | None): Validate datetime.
        validate_email(value, field_name='email', required=True) (str | None): Validate email.
        validate_uuid(value, field_name='uuid', required=True) (str | None): Validate uuid.
        validate_url(value, field_name='url', required=True) (str | None): Validate url.
        validate_ip(value, field_name='ip_address', required=True) (str | None): Validate ip.
        validate_phone(value, field_name='phone', required=True) (str | None): Validate phone.
        validate_iban(value, field_name='iban', required=True) (str | None): Validate iban.
        format_iban(value, field_name='iban') (str): Format iban.
        validate_ascii(value, field_name='string', required=True) (str | None): Validate ascii.
        validate_luhn(value, field_name='number', required=True) (str | None): Validate luhn.
        sanitize_html(value, field_name='html', required=True) (str | None): Sanitize html.
        strip_html_tags(value, field_name='html', required=True) (str | None): Strip html tags.
        validate_json_schema(instance, schema, field_name='json') (Any): Validate json schema.

    Example:
        >>> from utilities.validation import ValidationUtility
        >>> hasattr(ValidationUtility, "MAXIMUM_TEXT")
        True
    """

    MAXIMUM_TEXT = 2048

    def validate_none(self, value: Any, field_name: str = "field", required: bool = True) -> bool:
        """Validate none.

        Args:
            value (Any): Field value to check.
            field_name (str): Field to identify in validation errors.
            required (bool): Whether an absent value is invalid.

        Returns:
            bool: Validated none value.

        Raises:
            BadInputException: Field name cannot be null.
        """
        if value is None:
            if required:
                raise ExceptionDependency.create(BadInputException, f"{field_name} cannot be null")
            return True
        return False

    def validate_instance(
        self,
        value: Any,
        expected_type: Any,
        field_name: str = "field",
        required: bool = True,
        disallow_bool: bool = False,
    ) -> Any:
        """Validate instance.

        Args:
            value (Any): Field value to check.
            expected_type (Any): Expected type.
            field_name (str): Field to identify in validation errors.
            required (bool): Whether an absent value is invalid.
            disallow_bool (bool): Disallow bool.

        Returns:
            Any: Validated instance value.

        Raises:
            BadInputException: Field name must be a valid type descmsg suffix, got bool. Field name must be a valid type descmsg suffix, got type(value). name.
        """
        if disallow_bool and isinstance(value, bool):
            msg_suffix = " when provided" if not required else ""
            type_desc = expected_type.__name__ if hasattr(expected_type, "__name__") else str(expected_type)
            raise ExceptionDependency.create(
                BadInputException, f"{field_name} must be a valid {type_desc}{msg_suffix}, got bool"
            )
        if not isinstance(value, expected_type):
            msg_suffix = " when provided" if not required else ""
            type_desc = expected_type.__name__ if hasattr(expected_type, "__name__") else str(expected_type)
            raise ExceptionDependency.create(
                BadInputException,
                f"{field_name} must be a valid {type_desc}{msg_suffix}, got {type(value).__name__}",
            )
        return value

    def validate_empty(self, value: Any, field_name: str = "field") -> Any:
        """Validate empty.

        Args:
            value (Any): Field value to check.
            field_name (str): Field to identify in validation errors.

        Returns:
            Any: Validated empty value.

        Raises:
            BadInputException: Field name cannot be empty.
        """
        if isinstance(value, str):
            if not value.strip():
                raise ExceptionDependency.create(BadInputException, f"{field_name} cannot be empty")
        elif hasattr(value, "__len__") and len(value) == 0:
            raise ExceptionDependency.create(BadInputException, f"{field_name} cannot be empty")
        return value

    def validate_regex(
        self, value: str, pattern: str, field_name: str = "field", message: str | None = None
    ) -> str:
        # A long text can keep a pattern busy. No address, link or number is this long.
        """Validate regex.

        Args:
            value (str): Field value to check.
            pattern (str): Pattern.
            field_name (str): Field to identify in validation errors.
            message (str | None): Message associated with the operation.

        Returns:
            str: Validated regex value.

        Raises:
            BadInputException: When len(value) > self.MAXIMUM_TEXT or not re.match(pattern, value) evaluates to true.
        """
        if len(value) > self.MAXIMUM_TEXT or not re.match(pattern, value):
            err_msg = message or f"{field_name} '{value}' does not match valid pattern"
            raise ExceptionDependency.create(BadInputException, err_msg)
        return value

    def validate_among(
        self,
        value: Any,
        candidates: Any,
        field_name: str = "field",
        class_name: str | None = None,
    ) -> Any:
        """Validate among.

        Args:
            value (Any): Field value to check.
            candidates (Any): Candidates.
            field_name (str): Field to identify in validation errors.
            class_name (str | None): Class name.

        Returns:
            Any: Validated among value.

        Raises:
            BadInputException: Invalid field name 'value'cls str. Must be one of: sorted candidates.
        """
        candidate_set = set(candidates)
        if value not in candidate_set:
            sorted_candidates = sorted(candidate_set)
            cls_str = f" for {class_name}" if class_name else ""
            raise ExceptionDependency.create(
                BadInputException,
                f"Invalid {field_name} '{value}'{cls_str}. Must be one of: {sorted_candidates}",
            )
        return value

    def validate_urn(self, value: Any, field_name: str = "urn", required: bool = True) -> str | None:
        """Validate urn.

        Args:
            value (Any): Field value to check.
            field_name (str): Field to identify in validation errors.
            required (bool): Whether an absent value is invalid.

        Returns:
            str | None: Validated urn value.

        Raises:
            BadInputException: Field name must be a plain UUID or ULID without 'urn:' prefix, got value. Field name 'value' does not match a valid URN, UUID, or ULID pattern.
        """
        if self.validate_none(value, field_name=field_name, required=required):
            return None
        v = self.validate_instance(value, str, field_name=field_name, required=required)
        cleaned = self.validate_empty(v.strip(), field_name=field_name)
        if cleaned.lower().startswith("urn:"):
            raise ExceptionDependency.create(
                BadInputException,
                f"{field_name} must be a plain UUID or ULID without 'urn:' prefix, got {value!r}",
            )
        try:
            uuid.UUID(cleaned)
            return cleaned
        except ValueError:
            pass
        try:
            ulid.ULID.from_str(cleaned)
            return cleaned
        except ValueError:
            pass
        raise ExceptionDependency.create(
            BadInputException, f"{field_name} '{value}' does not match a valid URN, UUID, or ULID pattern"
        )

    def validate_id(self, value: Any, field_name: str = "id", required: bool = True) -> int | None:
        """Validate id.

        Args:
            value (Any): Field value to check.
            field_name (str): Field to identify in validation errors.
            required (bool): Whether an absent value is invalid.

        Returns:
            int | None: Validated id value.

        Raises:
            BadInputException: Field name must be a positive integer greater than zero.
        """
        v = self.validate_int(value, field_name=field_name, required=required)
        if v is not None and v <= 0:
            raise ExceptionDependency.create(
                BadInputException, f"{field_name} must be a positive integer greater than zero"
            )
        return v

    def validate_string(self, value: Any, field_name: str = "string", required: bool = True) -> str | None:
        """Validate string.

        Args:
            value (Any): Field value to check.
            field_name (str): Field to identify in validation errors.
            required (bool): Whether an absent value is invalid.

        Returns:
            str | None: Validated string value.

        Raises:
            None.
        """
        if self.validate_none(value, field_name=field_name, required=required):
            return None
        v = self.validate_instance(value, str, field_name=field_name, required=required)
        return self.validate_empty(v, field_name=field_name)

    def validate_bool(self, value: Any, field_name: str = "bool", required: bool = False) -> bool | None:
        """Validate bool.

        Args:
            value (Any): Field value to check.
            field_name (str): Field to identify in validation errors.
            required (bool): Whether an absent value is invalid.

        Returns:
            bool | None: Validated bool value.

        Raises:
            None.
        """
        if self.validate_none(value, field_name=field_name, required=required):
            return None
        return self.validate_instance(value, bool, field_name=field_name, required=required)

    def validate_int(self, value: Any, field_name: str = "int", required: bool = True) -> int | None:
        """Validate int.

        Args:
            value (Any): Field value to check.
            field_name (str): Field to identify in validation errors.
            required (bool): Whether an absent value is invalid.

        Returns:
            int | None: Validated int value.

        Raises:
            None.
        """
        if self.validate_none(value, field_name=field_name, required=required):
            return None
        return self.validate_instance(
            value, int, field_name=field_name, required=required, disallow_bool=True
        )

    def validate_float(self, value: Any, field_name: str = "float", required: bool = True) -> float | None:
        """Validate float.

        Args:
            value (Any): Field value to check.
            field_name (str): Field to identify in validation errors.
            required (bool): Whether an absent value is invalid.

        Returns:
            float | None: Validated float value.

        Raises:
            None.
        """
        if self.validate_none(value, field_name=field_name, required=required):
            return None
        v = self.validate_instance(
            value, (float, int), field_name=field_name, required=required, disallow_bool=True
        )
        return float(v)

    def validate_decimal(
        self, value: Any, field_name: str = "decimal", required: bool = True
    ) -> Decimal | None:
        """Validate decimal.

        Args:
            value (Any): Field value to check.
            field_name (str): Field to identify in validation errors.
            required (bool): Whether an absent value is invalid.

        Returns:
            Decimal | None: Validated decimal value.

        Raises:
            BadInputException: Field name 'value' is not a valid decimal.
        """
        if self.validate_none(value, field_name=field_name, required=required):
            return None
        v = self.validate_instance(
            value, (Decimal, float, int, str), field_name=field_name, required=required, disallow_bool=True
        )
        try:
            return Decimal(str(v))
        except (DecimalException, ValueError):
            raise ExceptionDependency.create(
                BadInputException, f"{field_name} '{value}' is not a valid decimal"
            ) from None

    def validate_list(self, value: Any, field_name: str = "list", required: bool = True) -> list | None:
        """Validate list.

        Args:
            value (Any): Field value to check.
            field_name (str): Field to identify in validation errors.
            required (bool): Whether an absent value is invalid.

        Returns:
            list | None: Validated list value.

        Raises:
            None.
        """
        if self.validate_none(value, field_name=field_name, required=required):
            return None
        return self.validate_instance(value, list, field_name=field_name, required=required)

    def validate_dict(self, value: Any, field_name: str = "dict", required: bool = True) -> dict | None:
        """Validate dict.

        Args:
            value (Any): Field value to check.
            field_name (str): Field to identify in validation errors.
            required (bool): Whether an absent value is invalid.

        Returns:
            dict | None: Validated dict value.

        Raises:
            None.
        """
        if self.validate_none(value, field_name=field_name, required=required):
            return None
        return self.validate_instance(value, dict, field_name=field_name, required=required)

    def validate_tuple(self, value: Any, field_name: str = "tuple", required: bool = True) -> tuple | None:
        """Validate tuple.

        Args:
            value (Any): Field value to check.
            field_name (str): Field to identify in validation errors.
            required (bool): Whether an absent value is invalid.

        Returns:
            tuple | None: Validated tuple value.

        Raises:
            None.
        """
        if self.validate_none(value, field_name=field_name, required=required):
            return None
        return self.validate_instance(value, tuple, field_name=field_name, required=required)

    def validate_set(self, value: Any, field_name: str = "set", required: bool = True) -> set | None:
        """Validate set.

        Args:
            value (Any): Field value to check.
            field_name (str): Field to identify in validation errors.
            required (bool): Whether an absent value is invalid.

        Returns:
            set | None: Validated set value.

        Raises:
            None.
        """
        if self.validate_none(value, field_name=field_name, required=required):
            return None
        return self.validate_instance(value, set, field_name=field_name, required=required)

    def validate_code(
        self,
        value: Any,
        valid_codes: list | None = None,
        field_name: str = "code",
        required: bool = True,
        class_name: str | None = None,
    ) -> str | None:
        """Validate code.

        Args:
            value (Any): Field value to check.
            valid_codes (list | None): Valid codes.
            field_name (str): Field to identify in validation errors.
            required (bool): Whether an absent value is invalid.
            class_name (str | None): Class name.

        Returns:
            str | None: Validated code value.

        Raises:
            None.
        """
        v = self.validate_string(value, field_name=field_name, required=required)
        if v is not None and valid_codes:
            self.validate_among(v, valid_codes, field_name=field_name, class_name=class_name)
        return v

    def validate_datetime(
        self, value: Any, field_name: str = "datetime", required: bool = True
    ) -> datetime | None:
        """Validate datetime.

        Args:
            value (Any): Field value to check.
            field_name (str): Field to identify in validation errors.
            required (bool): Whether an absent value is invalid.

        Returns:
            datetime | None: Validated datetime value.

        Raises:
            BadInputException: Field name 'value' is not a valid ISO datetime format. Field name must be a datetime or ISO datetime stringmsg suffix, got type(value). name.
        """
        if self.validate_none(value, field_name=field_name, required=required):
            return None
        if isinstance(value, datetime):
            return value
        if isinstance(value, str):
            cleaned = self.validate_empty(value, field_name=field_name)
            try:
                return datetime.fromisoformat(cleaned)
            except ValueError:
                raise ExceptionDependency.create(
                    BadInputException, f"{field_name} '{value}' is not a valid ISO datetime format"
                )
        msg_suffix = " when provided" if not required else ""
        raise ExceptionDependency.create(
            BadInputException,
            f"{field_name} must be a datetime or ISO datetime string{msg_suffix}, got {type(value).__name__}",
        )

    def validate_email(self, value: Any, field_name: str = "email", required: bool = True) -> str | None:
        """Validate email.

        Args:
            value (Any): Field value to check.
            field_name (str): Field to identify in validation errors.
            required (bool): Whether an absent value is invalid.

        Returns:
            str | None: Validated email value.

        Raises:
            None.
        """
        if self.validate_none(value, field_name=field_name, required=required):
            return None
        v = self.validate_instance(value, str, field_name=field_name, required=required)
        cleaned = self.validate_empty(v, field_name=field_name)
        pattern = r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$"
        return self.validate_regex(
            cleaned,
            pattern,
            field_name=field_name,
            message=f"{field_name} '{value}' is not a valid email address",
        )

    def validate_uuid(self, value: Any, field_name: str = "uuid", required: bool = True) -> str | None:
        """Validate uuid.

        Args:
            value (Any): Field value to check.
            field_name (str): Field to identify in validation errors.
            required (bool): Whether an absent value is invalid.

        Returns:
            str | None: Validated uuid value.

        Raises:
            BadInputException: Field name 'value' is not a valid UUID.
        """
        if self.validate_none(value, field_name=field_name, required=required):
            return None
        v = self.validate_instance(value, str, field_name=field_name, required=required)
        cleaned = self.validate_empty(v, field_name=field_name)
        try:
            uuid.UUID(cleaned)
            return cleaned
        except ValueError:
            raise ExceptionDependency.create(BadInputException, f"{field_name} '{value}' is not a valid UUID")

    def validate_url(self, value: Any, field_name: str = "url", required: bool = True) -> str | None:
        """Validate url.

        Args:
            value (Any): Field value to check.
            field_name (str): Field to identify in validation errors.
            required (bool): Whether an absent value is invalid.

        Returns:
            str | None: Validated url value.

        Raises:
            None.
        """
        if self.validate_none(value, field_name=field_name, required=required):
            return None
        v = self.validate_instance(value, str, field_name=field_name, required=required)
        cleaned = self.validate_empty(v, field_name=field_name)
        pattern = r"(?i)^(?:http|ftp)s?://(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+(?:[A-Z]{2,6}\.?|[A-Z0-9-]{2,}\.?)|localhost|\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})(?::\d+)?(?:/?|[/?]\S+)$"
        return self.validate_regex(
            cleaned, pattern, field_name=field_name, message=f"{field_name} '{value}' is not a valid URL"
        )

    def validate_ip(self, value: Any, field_name: str = "ip_address", required: bool = True) -> str | None:
        """Validate ip.

        Args:
            value (Any): Field value to check.
            field_name (str): Field to identify in validation errors.
            required (bool): Whether an absent value is invalid.

        Returns:
            str | None: Validated ip value.

        Raises:
            BadInputException: Field name 'value' is not a valid IP address.
        """
        if self.validate_none(value, field_name=field_name, required=required):
            return None
        v = self.validate_instance(value, str, field_name=field_name, required=required)
        cleaned = self.validate_empty(v, field_name=field_name)
        try:
            ipaddress.ip_address(cleaned)
            return cleaned
        except ValueError:
            raise ExceptionDependency.create(
                BadInputException, f"{field_name} '{value}' is not a valid IP address"
            )

    def validate_phone(self, value: Any, field_name: str = "phone", required: bool = True) -> str | None:
        """Validate phone.

        Args:
            value (Any): Field value to check.
            field_name (str): Field to identify in validation errors.
            required (bool): Whether an absent value is invalid.

        Returns:
            str | None: Validated phone value.

        Raises:
            None.
        """
        if self.validate_none(value, field_name=field_name, required=required):
            return None
        v = self.validate_instance(value, str, field_name=field_name, required=required)
        cleaned = self.validate_empty(v, field_name=field_name)
        pattern = r"^\+?[1-9]\d{1,14}$"
        raw_digits = re.sub(r"[\s\-\(\)]", "", cleaned)
        self.validate_regex(
            raw_digits,
            pattern,
            field_name=field_name,
            message=f"{field_name} '{value}' is not a valid phone number",
        )
        return cleaned

    def validate_iban(self, value: Any, field_name: str = "iban", required: bool = True) -> str | None:
        """Validate iban.

        Args:
            value (Any): Field value to check.
            field_name (str): Field to identify in validation errors.
            required (bool): Whether an absent value is invalid.

        Returns:
            str | None: Validated iban value.

        Raises:
            BadInputException: Field name 'value' is not a valid IBAN format. Field name 'value' failed IBAN checksum verification.
        """
        if self.validate_none(value, field_name=field_name, required=required):
            return None
        v = self.validate_instance(value, str, field_name=field_name, required=required)
        cleaned = self.validate_empty(v, field_name=field_name).replace(" ", "").upper()
        if not re.match(r"^[A-Z]{2}\d{2}[A-Z0-9]{11,30}$", cleaned):
            raise ExceptionDependency.create(
                BadInputException, f"{field_name} '{value}' is not a valid IBAN format"
            )
        rearranged = cleaned[4:] + cleaned[:4]
        converted = "".join(str(ord(c) - 55) if c.isalpha() else c for c in rearranged)
        if int(converted) % 97 != 1:
            raise ExceptionDependency.create(
                BadInputException, f"{field_name} '{value}' failed IBAN checksum verification"
            )
        return cleaned

    def format_iban(self, value: Any, field_name: str = "iban") -> str:
        """Format iban.

        Args:
            value (Any): Value to process.
            field_name (str): Field to identify in validation errors.

        Returns:
            str: Format iban result for ValidationUtility.

        Raises:
            None.
        """
        v = self.validate_iban(value, field_name=field_name)
        return " ".join(v[i : i + 4] for i in range(0, len(v), 4))

    def validate_ascii(self, value: Any, field_name: str = "string", required: bool = True) -> str | None:
        """Validate ascii.

        Args:
            value (Any): Field value to check.
            field_name (str): Field to identify in validation errors.
            required (bool): Whether an absent value is invalid.

        Returns:
            str | None: Validated ascii value.

        Raises:
            BadInputException: Field name must contain only ASCII characters.
        """
        if self.validate_none(value, field_name=field_name, required=required):
            return None
        v = self.validate_instance(value, str, field_name=field_name, required=required)
        if not v.isascii():
            raise ExceptionDependency.create(
                BadInputException, f"{field_name} must contain only ASCII characters"
            )
        return v

    def validate_luhn(self, value: Any, field_name: str = "number", required: bool = True) -> str | None:
        """Validate luhn.

        Args:
            value (Any): Field value to check.
            field_name (str): Field to identify in validation errors.
            required (bool): Whether an absent value is invalid.

        Returns:
            str | None: Validated luhn value.

        Raises:
            BadInputException: Field name must contain digits for Luhn verification. Field name 'value' failed Luhn checksum verification.
        """
        if self.validate_none(value, field_name=field_name, required=required):
            return None
        v = self.validate_instance(value, str, field_name=field_name, required=required)
        digits = [int(c) for c in v if c.isdigit()]
        if not digits:
            raise ExceptionDependency.create(
                BadInputException, f"{field_name} must contain digits for Luhn verification"
            )
        checksum = 0
        reverse_digits = digits[::-1]
        for idx, digit in enumerate(reverse_digits):
            if idx % 2 == 1:
                doubled = digit * 2
                checksum += doubled - 9 if doubled > 9 else doubled
            else:
                checksum += digit
        if checksum % 10 != 0:
            raise ExceptionDependency.create(
                BadInputException, f"{field_name} '{value}' failed Luhn checksum verification"
            )
        return v

    def sanitize_html(self, value: Any, field_name: str = "html", required: bool = True) -> str | None:
        """Sanitize html.

        Args:
            value (Any): Value to process.
            field_name (str): Field to identify in validation errors.
            required (bool): Whether an absent value is invalid.

        Returns:
            str | None: Sanitize html result for ValidationUtility.

        Raises:
            None.
        """
        if self.validate_none(value, field_name=field_name, required=required):
            return None
        v = self.validate_instance(value, str, field_name=field_name, required=required)
        return html.escape(v)

    def strip_html_tags(self, value: Any, field_name: str = "html", required: bool = True) -> str | None:
        """Strip html tags.

        Args:
            value (Any): Value to process.
            field_name (str): Field to identify in validation errors.
            required (bool): Whether an absent value is invalid.

        Returns:
            str | None: Strip html tags result for ValidationUtility.

        Raises:
            None.
        """
        if self.validate_none(value, field_name=field_name, required=required):
            return None
        v = self.validate_instance(value, str, field_name=field_name, required=required)
        return re.sub(r"<[^>]*>", "", v)

    def validate_json_schema(self, instance: Any, schema: Any, field_name: str = "json") -> Any:
        """Validate json schema.

        Args:
            instance (Any): Instance.
            schema (Any): Expected structure of the data.
            field_name (str): Field to identify in validation errors.

        Returns:
            Any: Validated json schema value.

        Raises:
            BadInputException: JSON schema specification must be a dictionary.
        """
        if not isinstance(schema, dict):
            raise ExceptionDependency.create(
                BadInputException, "JSON schema specification must be a dictionary"
            )
        if "type" in schema:
            expected = schema["type"]
            if expected == "object":
                self.validate_dict(instance, field_name=field_name)
            elif expected == "array":
                self.validate_list(instance, field_name=field_name)
            elif expected == "string":
                self.validate_string(instance, field_name=field_name)
            elif expected == "integer":
                self.validate_int(instance, field_name=field_name)
            elif expected == "boolean":
                self.validate_bool(instance, field_name=field_name)
        return instance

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
        return type(self).__name__
