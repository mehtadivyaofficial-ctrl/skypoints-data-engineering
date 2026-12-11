"""Auditable and idempotent SkyPoints ingestion pipeline."""

from datetime import UTC, datetime
from pathlib import Path

from src.ingestion.excel_reader import read_excel
from src.ingestion.flat_file_reader import read_flat_file
from src.ingestion.json_reader import read_json
from src.ingestion.snowflake_loader import bulk_load
from src.utils.audit import (
    finish_batch,
    is_file_loaded,
    log_file,
    start_batch,
)
from src.utils.batch_utils import (
    calculate_file_hash,
    generate_batch_id,
)
from src.utils.snowflake_connection import get_connection


def main():
    """Execute the ingestion pipeline."""
    batch_id = generate_batch_id()
    as_of_date = datetime.now(UTC).date()

    sources = [
        ("data/raw/IND.xlsx", "IND_EXCEL", read_excel, "members"),
        ("data/raw/USA.xlsx", "USA_EXCEL", read_excel, "members"),
        ("data/raw/AUS.xlsx", "AUS_EXCEL", read_excel, "members"),
        (
            "data/fixtures/members_sample.txt",
            "MEMBER_FLAT_FILE",
            read_flat_file,
            "members",
        ),
        (
            "data/fixtures/redemptions_sample.json",
            "PARTNER_JSON",
            read_json,
            "redemptions",
        ),
    ]

    total_loaded = 0
    skipped_files = 0

    with get_connection() as connection:
        connection.autocommit(False)

        start_batch(connection, batch_id, as_of_date)
        connection.commit()

        for path, source_system, reader, target in sources:
            file_path = Path(path)
            file_hash = None

            try:
                file_hash = calculate_file_hash(file_path)

                if is_file_loaded(
                    connection,
                    source_system,
                    file_path.name,
                    file_hash,
                ):
                    skipped_files += 1

                    log_file(
                        connection,
                        batch_id,
                        source_system,
                        file_path.name,
                        file_hash,
                        "SKIPPED",
                    )
                    connection.commit()
                    print(f"Skipped: {file_path.name}")
                    continue

                loaded = bulk_load(
                    connection,
                    reader(file_path),
                    f"{batch_id}__FILE__{source_system}",
                    target,
                )

                log_file(
                    connection,
                    batch_id,
                    source_system,
                    file_path.name,
                    file_hash,
                    "SUCCESS",
                    loaded,
                )

                connection.commit()
                total_loaded += loaded

                print(f"Loaded: {file_path.name} | {loaded}")

            except Exception as error:
                connection.rollback()

                if file_hash is not None:
                    log_file(
                        connection,
                        batch_id,
                        source_system,
                        file_path.name,
                        file_hash,
                        "FAILED",
                        error_message=type(error).__name__,
                    )

                finish_batch(
                    connection,
                    batch_id,
                    "FAILED",
                    records_read=total_loaded,
                    records_accepted=total_loaded,
                    error_message=type(error).__name__,
                )

                connection.commit()
                raise

        finish_batch(
            connection,
            batch_id,
            "SUCCESS",
            records_read=total_loaded,
            records_accepted=total_loaded,
        )

        connection.commit()

    print(f"Batch ID: {batch_id}")
    print(f"Records loaded: {total_loaded}")
    print(f"Files skipped: {skipped_files}")


if __name__ == "__main__":
    main()
