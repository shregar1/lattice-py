"""Define the common interface for tests.scripts.

Inherit this interface in tests of the command-line tools.

Class:
    IScriptTest: Define the shared script test contract.

Method:
    None.

Var:
    None.

Example:
    None.
"""

from tests.abstraction import ITest


class IScriptTest(ITest):
    """Define the shared script test contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        None.
    """
