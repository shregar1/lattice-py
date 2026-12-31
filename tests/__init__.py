"""Expose the public interface of tests.

Run the package with the repository test runner to exercise the application layers.

File:
    __init__.py: Expose the package interface.
    abstraction.py: Define the common interface for tests.
    adversarial_uploads.py: Reproducible retry journeys using isolated files and application instances.
    conftest.py: Collect the MCP suites only when the optional SDK is installed.
    test_backup.py: Test backup behavior.
    test_check_quotas.py: Test check quotas behavior.
    test_config_store.py: Test config store behavior.
    test_database.py: Test database behavior.
    test_database_integration.py: Set LATTICE_TEST_DATABASE_URL to a disposable PostgreSQL database. Never uses DATABASE_URL.
    test_dependencies.py: Test dependencies behavior.
    test_deployment.py: Test deployment behavior.
    test_device_hmac.py: Test device hmac behavior.
    test_http_concurrency.py: Verify HTTP admission under load and connection reuse.
    test_import_order.py: Test import order behavior.
    test_layer_inheritance.py: Test layer inheritance behavior.
    test_layer_providers.py: Test layer providers behavior.
    test_logging_middleware.py: Test logging middleware behavior.
    test_mcp.py: Test mcp behavior.
    test_mcp_definition.py: Test mcp definition behavior.
    test_monitoring.py: Test monitoring behavior.
    test_postgres_target.py: Test postgres target behavior.
    test_pre_context.py: Test pre context behavior.
    test_providers.py: Test providers behavior.
    test_providers_aws.py: Test providers aws behavior.
    test_prune_logs.py: Test prune logs behavior.
    test_rate_limit.py: Test rate limit behavior.
    test_reconcile_uploads.py: Test reconcile uploads behavior.
    test_redis.py: Test redis behavior.
    test_redis_integration.py: Only runs against a disposable instance supplied via LATTICE_TEST_REDIS_URL.
    test_release.py: Test release behavior.
    test_release_integration.py: Exercise the operator commands against a local ASGI deployment with a fake bucket.
    test_request_boundaries.py: Test request boundaries behavior.
    test_request_context.py: Test request context behavior.
    test_runtime.py: Test runtime behavior.
    test_signed_context.py: Test signed context behavior.
    test_storage_binding.py: Test storage binding behavior.
    test_upload.py: Test upload behavior.
    test_upload_failures.py: Test upload failures behavior.
    test_upload_integration.py: Verify the production HTTP to PostgreSQL path against a disposable database.

Example:
    None.
"""

from tests.abstraction import ITest

__all__ = ["ITest"]
