"""Define config importer for import configs.

Import ConfigImporter from scripts.import_configs.

Class:
    ConfigImporter: Define config importer for import configs.

Method:
    None.

Var:
    None.

Example:
    >>> from scripts.import_configs import ConfigImporter
    >>> from inspect import signature
    >>> 'overwrite' in signature(ConfigImporter.run).parameters
    True
"""

import argparse
import json
import sys
from collections import Counter
from pathlib import Path
from urllib.parse import urlsplit

if __name__ == "__main__" and not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from dotenv import load_dotenv

from configurations.store import ConfigStore


# Copies every file in configs/ to the "config" collection. Prints names only, never values.
class ConfigImporter:
    """Define config importer for import configs.

    Attributes:
        store (ConfigStore): Store.

    Methods:
        run(overwrite, remove_files) (int): Run the config importer operation.

    Example:
        >>> from scripts.import_configs import ConfigImporter
        >>> from inspect import signature
        >>> 'overwrite' in signature(ConfigImporter.run).parameters
        True
    """

    def __init__(self, store: ConfigStore) -> None:
        """Initialize ConfigImporter with store.

        Args:
            store (ConfigStore): Store.

        Returns:
            None.

        Raises:
            None.
        """
        self.store = store

    def run(self, overwrite: bool, remove_files: bool) -> int:
        """Run the config importer operation.

        Args:
            overwrite (bool): Overwrite.
            remove_files (bool): Remove files.

        Returns:
            int: Outcome of the config importer operation.

        Raises:
            None.
        """
        url = self.store.url()
        if not url:
            print("Set MONGO_URL first")
            return 1
        print(f"Target: {urlsplit(url).hostname}, database {self.store.database()}")
        files = {path: json.loads(path.read_text(encoding="utf-8")) for path in self.store.files()}
        types = {path: self.store.config_type(path) for path in files}
        repeated = [name for name, count in Counter(types.values()).items() if count > 1]
        if repeated:
            print(f"These files share a config_type: {repeated}")
            return 1

        stored = self.store.load()
        for path, config in files.items():
            if types[path] not in stored or (overwrite and stored[types[path]] != config):
                self.store.save(types[path], config)

        # Read everything back: a file goes only when its copy is identical.
        stored = self.store.load()
        different = 0
        for path, config in files.items():
            same = types[path] in stored and stored[types[path]] == config
            different += not same
            if same and remove_files:
                path.unlink()
            state = "different, file kept" if not same else "removed" if remove_files else "stored"
            print(f"{types[path]:32} {path.relative_to(self.store.directory())}: {state}")
        if different:
            print(f"{different} differ. Use --overwrite to replace them with the files")
        return 1 if different else 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--overwrite", action="store_true")
    parser.add_argument("--remove-files", action="store_true")
    options = parser.parse_args()
    load_dotenv(Path.cwd() / ".env")
    sys.exit(ConfigImporter(ConfigStore()).run(options.overwrite, options.remove_files))
