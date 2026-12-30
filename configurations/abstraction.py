from abstractions.configuration import ConfigurationLayer, StoredConfigurationLayer


class IConfiguration(ConfigurationLayer):
    """Common interface for configurations."""


class IStoredConfiguration(StoredConfigurationLayer, IConfiguration):
    pass
