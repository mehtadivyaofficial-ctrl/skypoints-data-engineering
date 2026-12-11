"""Streaming pipe-delimited member ingestion adapter."""

import csv
from collections.abc import Iterator
from pathlib import Path
from typing import Any

EXPECTED_HEADERS = {
    "Member_Name",
    "Member_Id",
    "Enrollment_Date",
    "Last_Flight_Date",
    "Tier_Code",
    "Agent_Name",
    "State",
    "Country",
    "DOB",
    "Is_Active",
}


def read_flat_file(
    file_path: str | Path,
) -> Iterator[dict[str, Any]]:
    """Read member records while preserving raw source values."""
    path = Path(file_path)

    with path.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.reader(
            file,
            delimiter="|",
            strict=True,
        )

        header = next(reader, None)

        if not header or header[:2] != ["", "H"]:
            raise ValueError("Invalid or missing header record")

        columns = header[2:]

        if len(columns) != len(set(columns)):
            raise ValueError("Duplicate header columns")

        if not EXPECTED_HEADERS.issubset(columns):
            raise ValueError("Missing required header columns")

        for row in reader:
            row_number = reader.line_num

            if not row or all(value == "" for value in row):
                continue

            if row[:2] != ["", "D"]:
                raise ValueError(f"Invalid detail record at line {row_number}")

            values = row[2:]

            if len(values) != len(columns):
                raise ValueError(f"Column count mismatch at line {row_number}")

            yield {
                "source_system": "MEMBER_FLAT_FILE",
                "source_file": path.name,
                "source_row_number": row_number,
                "raw_payload": dict(zip(columns, values, strict=True)),
            }
