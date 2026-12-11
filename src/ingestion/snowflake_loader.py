"""Bulk ingestion into Snowflake raw tables."""

import json
from collections.abc import Iterable
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

from src.utils.batch_utils import enrich_record

TARGET_TABLES = {
    "members": "SKYPOINTS_DB.RAW.RAW_MEMBERS",
    "redemptions": "SKYPOINTS_DB.RAW.RAW_REDEMPTIONS",
}

STAGE = "@SKYPOINTS_DB.RAW.SOURCE_STAGE"


def bulk_load(
    connection,
    records: Iterable[dict[str, Any]],
    batch_id: str,
    target: str,
) -> int:
    """Upload NDJSON and bulk-load raw records."""
    if target not in TARGET_TABLES:
        raise ValueError(f"Unsupported target: {target}")

    table = TARGET_TABLES[target]
    stage_path = f"{STAGE}/{batch_id}/{target}"

    with TemporaryDirectory() as directory:
        path = Path(directory) / "records.json"
        count = 0

        with path.open("w", encoding="utf-8") as file:
            for record in records:
                enriched = enrich_record(record, batch_id.split("__FILE__")[0])
                file.write(
                    json.dumps(
                        enriched,
                        ensure_ascii=False,
                        allow_nan=False,
                    )
                    + "\n"
                )
                count += 1

        if count == 0:
            return 0

        with connection.cursor() as cursor:
            file_uri = path.as_uri().replace("'", "''")

            cursor.execute(
                f"PUT '{file_uri}' {stage_path} AUTO_COMPRESS=TRUE OVERWRITE=TRUE"
            )

            cursor.execute(
                f"""
                COPY INTO {table} (
                    SOURCE_SYSTEM,
                    SOURCE_FILE,
                    SOURCE_ROW_NUMBER,
                    BATCH_ID,
                    RAW_PAYLOAD,
                    RECORD_HASH
                )
                FROM (
                    SELECT
                        $1:source_system::VARCHAR,
                        $1:source_file::VARCHAR,
                        $1:source_row_number::NUMBER,
                        $1:batch_id::VARCHAR,
                        $1:raw_payload,
                        $1:record_hash::VARCHAR
                    FROM {stage_path}/records.json.gz
                )
                FILE_FORMAT = (TYPE = JSON)
                ON_ERROR = ABORT_STATEMENT
                """
            )

            results = cursor.fetchall()
            loaded = sum(int(row[3]) for row in results)

            if loaded != count:
                raise RuntimeError(f"Expected {count} records, loaded {loaded}")

        return loaded
