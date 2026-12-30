"""Define the common interface for migrations.

Extend IMigration when adding implementations to migrations.

Class:
    IMigration: Define the shared migration contract.

Method:
    None.

Var:
    None.

Example:
    >>> from migrations.abstraction import IMigration
    >>> IMigration.__name__
    'IMigration'
"""

from abstractions.migration import MigrationLayer


class IMigration(MigrationLayer):
    """Define the shared migration contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from migrations.abstraction import IMigration
        >>> IMigration.__name__
        'IMigration'
    """
