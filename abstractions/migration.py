"""Shared context for migrations.

Import MigrationLayer from abstractions.migration.

Class:
    MigrationLayer: Shared context for migrations.

Method:
    None.

Var:
    None.

Example:
    >>> from abstractions.migration import MigrationLayer
    >>> MigrationLayer.__name__
    'MigrationLayer'
"""

from abstractions.abstraction import ILayer


class MigrationLayer(ILayer):
    """Shared context for migrations.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from abstractions.migration import MigrationLayer
        >>> MigrationLayer.__name__
        'MigrationLayer'
    """
