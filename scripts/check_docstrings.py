"""Check all four Python docstring formats without importing the files under review.

Run python -m scripts.check_docstrings from the repository root.

Class:
    None.

Method:
    check_file(path, siblings) (list[str]): Return source locations for malformed docstrings and stale file or argument inventories.
    main() (int): Check tracked and new Python sources and return a nonzero status on any mismatch.

Var:
    CLASS (Any): Class documentation schema selected by the DTO provider.
    FILE (Any): File documentation schema selected by the DTO provider.
    METHOD (Any): Method documentation schema selected by the DTO provider.
    MODULE (Any): Module documentation schema selected by the DTO provider.
    ROOT (Any): Repository root used to enumerate tracked and new Python sources.

Example:
    >>> from scripts.check_docstrings import check_file
    >>> from inspect import signature
    >>> 'path' in signature(check_file).parameters
    True
"""

import ast
import subprocess
from pathlib import Path

from dependencies.dto import DTODependency
from dtos.docstrings import ClassDocstringDTO, FileDocstringDTO, MethodDocstringDTO, ModuleDocstringDTO

CLASS = DTODependency(ClassDocstringDTO.__name__).resolve()
FILE = DTODependency(FileDocstringDTO.__name__).resolve()
METHOD = DTODependency(MethodDocstringDTO.__name__).resolve()
MODULE = DTODependency(ModuleDocstringDTO.__name__).resolve()
ROOT = Path(__file__).resolve().parents[1]


def check_file(path: Path, siblings: set[str]) -> list[str]:
    """Return source locations for malformed docstrings and stale file or argument inventories.

    Args:
        path (Path): Python source file to inspect.
        siblings (set[str]): Python filenames in the same package.

    Returns:
        list[str]: One location and diagnostic per invalid definition.

    Raises:
        OSError: The source file cannot be read.
        SyntaxError: The source file is not valid Python.
    """
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    errors = []
    for node in ast.walk(tree):
        try:
            if isinstance(node, ast.Module):
                if path.name == "__init__.py":
                    package = MODULE.from_docstring(ast.get_docstring(node) or "")
                    if set(package.files) != siblings:
                        raise ValueError("File list differs from package contents")
                else:
                    module = FILE.from_docstring(ast.get_docstring(node) or "")
                    classes = {child.name for child in node.body if isinstance(child, ast.ClassDef)}
                    if set(module.classes) != {name for name in classes if not name.startswith("_")}:
                        raise ValueError("Class inventory differs from the public classes")
            elif isinstance(node, ast.ClassDef):
                module = CLASS.from_docstring(ast.get_docstring(node) or "")
            elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                method = METHOD.from_docstring(ast.get_docstring(node) or "")
                args = node.args
                parameters = [*args.posonlyargs, *args.args, args.vararg, *args.kwonlyargs, args.kwarg]
                names = [arg.arg for arg in parameters if arg and arg.arg not in ("self", "cls")]
                if [entry.partition(" (")[0] for entry in method.args] != names:
                    raise ValueError("Args differ from the callable signature")
            if isinstance(node, ast.ClassDef) or (
                isinstance(node, ast.Module) and path.name != "__init__.py"
            ):
                methods = module.methods
                expected = {
                    child.name
                    for child in node.body
                    if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef))
                    and not child.name.startswith("_")
                    and not any(ast.unparse(d).endswith("property") for d in child.decorator_list)
                }
                if {entry.partition("(")[0] for entry in methods} != expected:
                    raise ValueError("Method inventory differs from the public callables")
        except ValueError as error:
            errors.append(f"{path}:{getattr(node, 'lineno', 1)} {str(error).splitlines()[0]}")
    return errors


def main() -> int:
    """Check tracked and new Python sources and return a nonzero status on any mismatch.

    Args:
        None.

    Returns:
        int: Zero for a clean inventory or one when any documentation errors are found.

    Raises:
        None.
    """
    output = subprocess.check_output(
        ["git", "ls-files", "-co", "--exclude-standard", "-z", "--", "*.py"], cwd=ROOT
    )
    files = [ROOT / name for name in output.decode().split("\0") if name and (ROOT / name).is_file()]
    packages: dict[Path, set[str]] = {}
    for path in files:
        packages.setdefault(path.parent, set()).add(path.name)
    errors = [error for path in files for error in check_file(path, packages[path.parent])]
    for error in errors:
        print(error)
    print(f"{len(files)} Python files checked, {len(errors)} documentation errors")
    return int(bool(errors))


if __name__ == "__main__":
    raise SystemExit(main())
