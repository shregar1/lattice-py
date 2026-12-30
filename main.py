"""Start the configured application process.

Run this entry point after configuring the application environment.

Class:
    None.

Method:
    run() (None): Run main.

Var:
    production (bool): Production.
    app (Any): Application that owns the request lifecycle.

Example:
    None.
"""

import os
import uvicorn

from dotenv import load_dotenv

from app import Application
from configurations.runtime import Settings
from scripts.verify_release import production_app
from startup import logger
from utilities.feature import FeatureUtility

load_dotenv()
production = os.getenv("LATTICE_ENV") == "production"
if not production:
    # A missing setting ends here, with a list of what to fix. The release checks its own.
    FeatureUtility(Settings.from_env).start_or_stop()
app = production_app() if production else Application()


def run() -> None:
    """Run main.

    Args:
        None.

    Returns:
        None.

    Raises:
        None.
    """
    host = os.getenv("HOST", "127.0.0.1")
    port = int(os.getenv("PORT", "8000"))
    logger.info(f"Starting on {host}:{port}")
    uvicorn.run(app, host=host, port=port, proxy_headers=False, access_log=False)


if __name__ == "__main__":
    run()
