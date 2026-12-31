"""Serve a validated release on loopback using the same socket budget as local runs.

Use python -I -m scripts.serve_release under the installed service account.

Class:
    None.

Method:
    None.

Var:
    None.

Example:
    None.
"""

import argparse

from configurations.transport import serve
from scripts.verify_release import production_app

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("--root-path", default="")
    serve(production_app(), "127.0.0.1", 8000, parser.parse_args().root_path)
