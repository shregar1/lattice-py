"""Stage a streaming export privately and publish a complete file without overwriting data.

Import ExportUtility from utilities.export.

Class:
    ExportUtility: Protect local exports from partial writes and concurrent overwrites.

Method:
    None.

Var:
    None.

Example:
    >>> from utilities.export import ExportUtility
    >>> callable(ExportUtility.destination)
    True
"""

import json
import os
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

from utilities.abstraction import IUtility


class ExportUtility(IUtility):
    """Publish one local export on the same filesystem as its destination.

    Attributes:
        None.

    Methods:
        destination(path) (Iterator): Yield a staging path for a streaming writer.
        write(relation, path) (None): Stream a tabular relation into a new local export.

    Example:
        >>> from utilities.export import ExportUtility
        >>> callable(ExportUtility.destination)
        True
    """

    @staticmethod
    @contextmanager
    def destination(path: str | Path) -> Iterator[Path]:
        """Make a complete private file visible only after its writer succeeds.

        Args:
            path (str | Path): New file in a trusted operator-controlled directory.

        Returns:
            Iterator: A private path with the requested extension.

        Raises:
            ValueError: The requested format is unsupported.
            FileExistsError: A destination already exists or a concurrent writer won.
        """
        target = Path(path).absolute()
        suffix = target.suffix.lower()
        if suffix not in {".csv", ".json", ".parquet"}:
            raise ValueError("Use a .csv, .json or .parquet destination")
        if os.path.lexists(target):
            raise FileExistsError(target)
        with TemporaryDirectory(dir=target.parent, prefix=".export-") as directory:
            staging = Path(directory) / ("data" + suffix)
            yield staging
            staging.chmod(0o600)
            # A same-volume hard link publishes atomically and never replaces a file.
            os.link(staging, target)

    @classmethod
    def write(cls, relation: Any, path: str | Path) -> None:
        """Export a DuckDB-compatible relation, delegating binary encoding to its native writer.

        Args:
            relation (Any): Authorized projected relation with columns and bounded fetchmany.
            path (str | Path): New file in a trusted operator-controlled directory.

        Returns:
            None.

        Raises:
            ValueError: Duplicate JSON field names or an unsupported output format.
            FileExistsError: A destination already exists.
        """
        with cls.destination(path) as staging:
            if staging.suffix == ".parquet":
                relation.write_parquet(str(staging), row_group_size=8192)
            elif staging.suffix == ".csv":
                relation.write_csv(str(staging), header=True)
            else:
                fields = tuple(relation.columns)
                if len(fields) != len(set(fields)):
                    raise ValueError("JSON field names must be unique")
                with staging.open("x", encoding="utf-8") as handle:
                    handle.write("[")
                    prefix = ""
                    while batch := relation.fetchmany(1024):
                        for row in batch:
                            record = dict(zip(fields, row, strict=True))
                            handle.write(prefix)
                            json.dump(record, handle, default=str, allow_nan=False)
                            prefix = ",\n"
                    handle.write("]\n")
