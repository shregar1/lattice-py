#!/usr/bin/env bash
set -euo pipefail
# Pass an empty, new directory outside the project.
target=${1:?Pass a new artifact directory}
mkdir "$target"
export SOURCE_DATE_EPOCH=${SOURCE_DATE_EPOCH:-$(git log -1 --format=%ct)}
uv export --no-header --no-emit-project --locked --no-dev --extra aws --format requirements-txt --output-file "$target/requirements.txt" --quiet
uv export --no-header --no-emit-project --locked --no-dev --extra mcp --format requirements-txt --output-file "$target/requirements-mcp.txt" --quiet
uv build --no-sources --quiet --wheel --out-dir "$target"
python3 - "$target" <<'PY'
from hashlib import sha256
from pathlib import Path
import sys

root = Path(sys.argv[1])
wheel, = root.glob("lattice_py-*.whl")
(root / "SHA256SUMS").write_text("".join(
    f"{sha256(f.read_bytes()).hexdigest()}  {f.name}\n"
    for f in [wheel, root / "requirements.txt", root / "requirements-mcp.txt"]
))
PY
