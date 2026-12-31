"""Command-line tools shipped with Lattice.

Import shared names from scripts and use the modules below for their implementations.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for scripts.
    agent_key.py: Define agent key behavior for IScript.
    backup.py: Snapshot, verify or recover the document database and its immutable S3 objects.
    bind_storage.py: Provision document storage after migration, using a dedicated one-time operator role.
    check_docstrings.py: Validate package, file, class and callable documentation.
    check_imports.py: Check ordered import blocks in repository Python sources, including local imports.
    check_quotas.py: Exercise the real shared quota store before admitting a release.
    import_configs.py: Define config importer for import configs.
    provision_blacklist.py: Run the provision blacklist command.
    prune_logs.py: Delete HTTP transaction summaries past their retention period.
    reconcile_uploads.py: Audit PostgreSQL upload metadata against a single configured S3 bucket.
    release_identity.py: Expose the installed bundle identity only to authenticated readiness probes.
    serve_release.py: Serve a validated release on loopback with bounded sockets.
    smoke_wheel.py: After a wheel install, run with python -I scripts/smoke_wheel.py.
    timer_metrics.py: Publish a systemd oneshot result for the Node Exporter textfile collector.
    verify_release.py: Deployment checks. Only the explicit staging commands create document records.
    wrk_server.py: Serve one disposable loopback benchmark worker.

Example:
    >>> from scripts import IScript
    >>> IScript is not None
    True
"""

from scripts.abstraction import IScript

__all__ = ["IScript"]
