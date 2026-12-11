"""Snowflake batch auditing and file replay detection."""

from datetime import date

AUDIT = "SKYPOINTS_DB.AUDIT"


def start_batch(connection, batch_id: str, as_of_date: date):
    """Register a new ingestion batch."""
    with connection.cursor() as cursor:
        cursor.execute(
            f"""
            INSERT INTO {AUDIT}.BATCH_CONTROL (
                BATCH_ID, PIPELINE_NAME, AS_OF_DATE, STATUS
            )
            VALUES (%s, %s, %s, %s)
            """,
            (batch_id, "RAW_INGESTION", as_of_date, "RUNNING"),
        )


def is_file_loaded(
    connection,
    source_system: str,
    source_file: str,
    file_hash: str,
) -> bool:
    """Check whether an identical file was successfully loaded."""
    with connection.cursor() as cursor:
        cursor.execute(
            f"""
            SELECT COUNT(*)
            FROM {AUDIT}.FILE_LOAD_HISTORY
            WHERE SOURCE_SYSTEM = %s
              AND SOURCE_FILE = %s
              AND FILE_HASH = %s
              AND STATUS = 'SUCCESS'
            """,
            (source_system, source_file, file_hash),
        )
        return cursor.fetchone()[0] > 0


def log_file(
    connection,
    batch_id: str,
    source_system: str,
    source_file: str,
    file_hash: str,
    status: str,
    records_loaded: int = 0,
    error_message: str | None = None,
):
    """Persist file-level ingestion metadata."""
    with connection.cursor() as cursor:
        cursor.execute(
            f"""
            INSERT INTO {AUDIT}.FILE_LOAD_HISTORY (
                BATCH_ID,
                SOURCE_SYSTEM,
                SOURCE_FILE,
                FILE_HASH,
                STATUS,
                RECORDS_LOADED,
                ERROR_MESSAGE
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            """,
            (
                batch_id,
                source_system,
                source_file,
                file_hash,
                status,
                records_loaded,
                error_message,
            ),
        )


def finish_batch(
    connection,
    batch_id: str,
    status: str,
    records_read: int = 0,
    records_accepted: int = 0,
    records_rejected: int = 0,
    error_message: str | None = None,
):
    """Update the final execution status."""
    with connection.cursor() as cursor:
        cursor.execute(
            f"""
            UPDATE {AUDIT}.BATCH_CONTROL
            SET STATUS = %s,
                COMPLETED_AT = CURRENT_TIMESTAMP(),
                RECORDS_READ = %s,
                RECORDS_ACCEPTED = %s,
                RECORDS_REJECTED = %s,
                ERROR_MESSAGE = %s
            WHERE BATCH_ID = %s
            """,
            (
                status,
                records_read,
                records_accepted,
                records_rejected,
                error_message,
                batch_id,
            ),
        )
