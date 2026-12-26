from typing import Any

from dependencies.abstraction import IDependency


class ConfigurationDependency(IDependency):
    def factory(self) -> Any:
        from factories.configuration import ConfigurationFactory

        return ConfigurationFactory()
