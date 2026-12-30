"""Define the common interface for configurations.

Extend IConfiguration when adding implementations to configurations.

Class:
    IConfiguration: Common interface for configurations.
    IStoredConfiguration: Define the shared stored configuration contract.

Method:
    None.

Var:
    None.

Example:
    >>> from configurations.abstraction import IConfiguration
    >>> IConfiguration.__name__
    'IConfiguration'
"""

from abstractions.configuration import ConfigurationLayer, StoredConfigurationLayer


class IConfiguration(ConfigurationLayer):
    """Common interface for configurations.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from configurations.abstraction import IConfiguration
        >>> IConfiguration.__name__
        'IConfiguration'
    """


class IStoredConfiguration(StoredConfigurationLayer, IConfiguration):
    """Define the shared stored configuration contract.

    Attributes:
        None.

    Methods:
        None.

    Example:
        >>> from configurations.abstraction import IStoredConfiguration
        >>> IStoredConfiguration.__name__
        'IStoredConfiguration'
    """
