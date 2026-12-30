"""Test pre context behavior.

Run these cases with python -m pytest tests/test_pre_context.py.

Class:
    PreRequestContextTests: Exercise pre request context behavior.

Method:
    None.

Var:
    None.

Example:
    None.
"""

from unittest import TestCase
from uuid import uuid4

from pydantic import ValidationError

from dtos.middleware.request_context import PostRequestContext, PreRequestContext
from tests.abstraction import ITest


class PreRequestContextTests(ITest, TestCase):
    """Exercise pre request context behavior.

    Attributes:
        None.

    Methods:
        test_matching_immutable_fields_and_identity_enrichment() (None): Verify that matching immutable fields and identity enrichment.

    Example:
        None.
    """

    def test_matching_immutable_fields_and_identity_enrichment(self):
        """Verify that matching immutable fields and identity enrichment.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """
        pre = PreRequestContext.from_verified(uuid4().hex, "reference", "verified-device")
        self.assertIsNone(pre.idempotency_key)
        self.assertNotIn("verified-device", pre.model_dump_json())
        self.assertEqual(
            set(pre.model_dump()),
            {"request_id", "urn", "reference_id", "reference_urn", "idempotency_key", "device_fingerprint"},
        )
        for field in ("urn", "reference_urn", "device_fingerprint", "user_id"):
            with self.subTest(field=field), self.assertRaises(ValidationError):
                PreRequestContext.model_validate({**pre.model_dump(), field: "different"})
        with self.assertRaises(ValidationError):
            pre.reference_id = "replace"
        post = PostRequestContext.authenticated(pre, user_id=9, user_urn="account", user_type_id=2)
        self.assertEqual(post.model_dump(include=set(pre.model_dump())), pre.model_dump())
        with self.assertRaises(ValidationError):
            PostRequestContext.authenticated(pre, user_id=9, user_urn="bad\nactor", user_type_id=2)
