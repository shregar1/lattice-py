"""After a wheel install, run with python -I scripts/smoke_wheel.py."""

from importlib.metadata import distribution
from pathlib import Path

import migrations
from mcp_server import sign_in
from scripts import agent_key


def main() -> None:
    wheel = distribution("lattice-py")
    for module in (sign_in, agent_key):
        path = module.__name__.replace(".", "/") + ".py"
        if Path(module.__file__).resolve() != Path(wheel.locate_file(path)).resolve():
            raise RuntimeError(f"{path} did not come from the installed package")
    if not {
        "0001_document.sql",
        "0002_upload_attempt.sql",
        "0003_storage_integrity.sql",
        "0004_middleware_logs.sql",
    }.issubset(migrations._scripts()):
        raise RuntimeError("A required migration is missing from the wheel")
    html = sign_in.SignInPage.template.render(title="Lattice", request="", error="wheel check")
    if "wheel check" not in html:
        raise RuntimeError("MCP could not render its packaged sign-in page")
    print("Installed wheel loaded SQL migrations, the agent script and rendered the MCP sign-in page.")


if __name__ == "__main__":
    main()
