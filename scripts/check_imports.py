"""Check ordered import blocks in repository Python sources, including local imports.

Run python -m scripts.check_imports from the repository root.

Class:
    None.

Method:
    sort_key(node, local) (tuple): Order imports by group, module and imported names.
    blocks(tree) (Iterator): Find contiguous import groups within each Python scope.
    ordered(source, local) (Any): Reorder import statements without moving them across executable code.
    main() (int): Run the check imports command using the supplied command-line options.

Var:
    ROOT (Any): Named value for root.
    IMPORTS (tuple): Named value for imports.

Example:
    >>> from scripts.check_imports import sort_key
    >>> from inspect import signature
    >>> 'node' in signature(sort_key).parameters
    True
"""

import argparse
import ast
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
IMPORTS = (ast.Import, ast.ImportFrom)


def sort_key(node, local):
    """Order imports by group, module and imported names.

    Args:
        node (Any): Node.
        local (Any): Local.

    Returns:
        tuple: Sort key result.

    Raises:
        None.
    """
    if isinstance(node, ast.Import):
        return (0, 0, node.names[0].name, ast.unparse(node))
    module = "." * node.level + (node.module or "")
    top = module.split(".")[0]
    if module == "__future__":
        group = -1
    elif node.level or top in local:
        group = 2
    elif top in sys.stdlib_module_names:
        group = 0
    else:
        group = 1
    return (group, 1, module, ast.unparse(node))


def blocks(tree):
    # Preserve scope and runtime order across executable code, guards and exception handlers.
    """Find contiguous import groups within each Python scope.

    Args:
        tree (Any): Tree.

    Returns:
        Iterator: Values yielded during blocks.

    Raises:
        None.
    """
    for parent in ast.walk(tree):
        for _, body in ast.iter_fields(parent):
            if not isinstance(body, list):
                continue
            block = []
            for node in body:
                if isinstance(node, IMPORTS):
                    block.append(node)
                elif block:
                    yield block
                    block = []
            if block:
                yield block


def ordered(source, local):
    """Reorder import statements without moving them across executable code.

    Args:
        source (str): Source snapshot or input from which records are derived.
        local (Any): Local.

    Returns:
        Any: Ordered result.

    Raises:
        ValueError: Use one import statement per line at line node.lineno.
    """
    lines = source.splitlines(keepends=True)
    tree = ast.parse(source)
    for block in sorted(blocks(tree), key=lambda b: b[0].lineno, reverse=True):
        start = block[0].lineno - 1
        end = block[-1].end_lineno
        items = []
        previous = start
        for node in block:
            first = node.lineno - 1
            prefix = [line for line in lines[previous:first] if line.strip()]
            text = lines[first : node.end_lineno]
            if not text[0].lstrip().startswith(("import ", "from ")) or ";" in text[-1].split("#")[0]:
                raise ValueError(f"Use one import statement per line at line {node.lineno}")
            if len(node.names) > 1:
                # Move the original spellings and aliases, preserving the surrounding formatting.
                names = sorted(node.names, key=lambda n: (n.name, n.asname or ""))
                for old, new in reversed(list(zip(node.names, names))):
                    i = old.lineno - node.lineno
                    line = text[i]
                    text[i] = line[: old.col_offset] + ast.unparse(new) + line[old.end_col_offset :]
                node.names = names
            items.append((sort_key(node, local), prefix + text))
            previous = node.end_lineno
        result = []
        last = None
        for key, text in sorted(items, key=lambda item: item[0]):
            if last is not None and last != key[0]:
                result.append("\n")
            result.extend(text)
            last = key[0]
        lines[start:end] = result
    return "".join(lines)


def main():
    """Run the check imports command using the supplied command-line options.

    Args:
        None.

    Returns:
        int: Main result.

    Raises:
        SystemExit: Path: exc.
    """
    parser = argparse.ArgumentParser(description=(__doc__ or "").partition("\n")[0])
    parser.add_argument("--fix", action="store_true")
    args = parser.parse_args()
    paths = (
        subprocess.check_output(
            ["git", "ls-files", "-co", "--exclude-standard", "-z", "--", "*.py"], cwd=ROOT
        )
        .decode()
        .split("\0")
    )
    files = [ROOT / name for name in paths if name and (ROOT / name).is_file()]
    local = {path.relative_to(ROOT).parts[0].removesuffix(".py") for path in files}
    changed = 0
    for path in files:
        source = path.read_text(encoding="utf-8")
        try:
            result = ordered(source, local)
        except (ValueError, SyntaxError) as exc:
            raise SystemExit(f"{path}: {exc}") from exc
        if result == source:
            continue
        changed += 1
        if args.fix:
            ast.parse(result, filename=str(path))
            path.write_text(result, encoding="utf-8")
        else:
            print(path.relative_to(ROOT))
    print(f"{len(files)} Python files checked, {changed} {'updated' if args.fix else 'out of order'}")
    return int(bool(changed) and not args.fix)


if __name__ == "__main__":
    raise SystemExit(main())
