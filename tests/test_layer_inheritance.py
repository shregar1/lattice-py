"""Test layer inheritance behavior.

Run these cases with python -m pytest tests/test_layer_inheritance.py.

Class:
    LayerInheritanceTests: Exercise layer inheritance behavior.

Method:
    None.

Var:
    None.

Example:
    None.
"""

from importlib import import_module
from unittest import TestCase

from abstractions.abstraction import ILayer
from models.document import Document
from startup import logger
from tests.abstraction import ITest
from utilities.request.context import clear_request_context, set_request_context


class LayerInheritanceTests(ITest, TestCase):
    """Exercise layer inheritance behavior.

    Attributes:
        None.

    Methods:
        test_package_interfaces_inherit_layer() (None): Verify that package interfaces inherit layer.
        test_row_identity_does_not_become_request_identity() (None): Verify that row identity does not become request identity.
        test_nested_interfaces_inherit_and_export() (None): Verify that nested interfaces inherit and export.

    Example:
        None.
    """

    def test_package_interfaces_inherit_layer(self):
        """Verify that package interfaces inherit layer.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """
        for name, package in (
            ("Factory", "factories"),
            ("Service", "services"),
            ("Exception", "exceptions"),
            ("Dependency", "dependencies"),
            ("Decorator", "decorators"),
            ("Model", "models"),
            ("Repository", "repositories"),
            ("Configuration", "configurations"),
            ("Middleware", "middlewares"),
            ("Constant", "constants"),
        ):
            with self.subTest(layer=name):
                layer = getattr(import_module("abstractions." + name.lower()), name + "Layer")
                interface = getattr(import_module(package + ".abstraction"), "I" + name)
                self.assertTrue(issubclass(layer, ILayer))
                self.assertTrue(issubclass(interface, layer))

    def test_row_identity_does_not_become_request_identity(self):
        """Verify that row identity does not become request identity.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """
        document = Document.model_construct(tenant_urn="stored-tenant")
        records = []
        sink = logger.add(lambda msg: records.append(msg.record["extra"]))
        self.addCleanup(logger.remove, sink)
        self.addCleanup(clear_request_context)
        clear_request_context()
        document.logger.info("outside request")
        self.assertEqual(records[-1]["urn"], "-")
        self.assertEqual(records[-1]["tenant_urn"], "-")
        set_request_context(urn="request", user_urn="owner", tenant_urn="caller-tenant")
        document.logger.info("inside request")
        self.assertEqual(records[-1]["urn"], "request")
        self.assertEqual(records[-1]["tenant_urn"], "caller-tenant")
        self.assertEqual(document.tenant_urn, "stored-tenant")

    def test_nested_interfaces_inherit_and_export(self):
        """Verify that nested interfaces inherit and export.

        Args:
            None.

        Returns:
            None.

        Raises:
            None.
        """
        from pathlib import Path

        root = Path(__file__).resolve().parents[1]
        for folder in root.iterdir():
            if not (folder / "__init__.py").is_file() or folder.name == "abstractions":
                continue
            for file in folder.rglob("__init__.py"):
                path = file.parent.relative_to(root)
                with self.subTest(package=str(path)):
                    package = import_module(".".join(path.parts))
                    module = import_module(package.__name__ + ".abstraction")
                    interfaces = [
                        obj
                        for obj in vars(module).values()
                        if isinstance(obj, type)
                        and obj.__module__ == module.__name__
                        and (obj.__name__.startswith("I") or obj.__name__ == "RequestContext")
                    ]
                    self.assertTrue(interfaces)
                    for interface in interfaces:
                        self.assertIn(interface.__name__, package.__all__)
                        self.assertIs(getattr(package, interface.__name__), interface)
                        if len(path.parts) > 1:
                            parent = ".".join(path.parts[:-1]) + ".abstraction"
                            self.assertTrue(any(base.__module__ == parent for base in interface.__bases__))
