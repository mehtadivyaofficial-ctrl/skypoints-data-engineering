# Operational Runbook

## Daily Execution

1. Confirm source file availability.
2. Verify Snowflake connectivity.
3. Execute raw ingestion.
4. Execute transformations.
5. Review audit and quarantine records.
6. Reconcile target tables.

## Commands

    python -m src.ingestion.run_ingestion

    python -m src.run_pipeline --as-of-date 2026-12-11

## Monitoring

    SELECT *
    FROM SKYPOINTS_DB.AUDIT.VW_PIPELINE_MONITORING
    ORDER BY STARTED_AT DESC;

## Failure Recovery

1. Identify the failed file or SQL script.
2. Review logs and audit records.
3. Resolve the underlying error.
4. Replay ingestion if necessary.
5. Replay transformations.
6. Verify counts, uniqueness and content reconciliation.

## Authentication Failure

Verify the configured private key and passphrase.
Never expose credentials in logs or version control.

## Recovery Limitation

The transformation runner commits individual scripts.
A later failure does not undo previously committed scripts.

Full transaction-level recovery and controlled failure
testing remain outstanding.
