"""Expose the public interface of configurations.

Import shared names from configurations and use the modules below for their implementations.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for configurations.
    runtime.py: Define settings behavior for IConfiguration.
    store.py: Define config store behavior for IConfiguration.
    transport.py: Bound the number of sockets on the HTTP listener.

Example:
    >>> from configurations import IConfiguration
    >>> IConfiguration is not None
    True
"""

from configurations.abstraction import IConfiguration, IStoredConfiguration

__all__ = ["IConfiguration", "IStoredConfiguration"]
