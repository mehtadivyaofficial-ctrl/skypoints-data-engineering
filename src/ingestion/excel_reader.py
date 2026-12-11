"""Memory-efficient Excel ingestion adapter for SkyPoints."""

from collections.abc import Iterator
from datetime import date, datetime
from pathlib import Path
from typing import Any

from openpyxl import load_workbook

from config.source_config import EXCEL_SOURCES


def serialize_value(value: Any) -> Any:
    """Convert Excel date values into JSON-compatible values."""
    if isinstance(value, (datetime, date)):
        return value.isoformat()

    return value


def read_excel(file_path: str | Path) -> Iterator[dict[str, Any]]:
    """Read Excel records with source metadata."""

    path = Path(file_path)

    if not path.is_file():
        raise FileNotFoundError(f"Source file not found: {path}")

    if path.name not in EXCEL_SOURCES:
        raise ValueError(f"Unsupported source file: {path.name}")

    config = EXCEL_SOURCES[path.name]

    workbook = load_workbook(
        filename=path,
        read_only=True,
        data_only=True,
    )

    try:
        if config.sheet_name not in workbook.sheetnames:
            raise ValueError(f"Expected sheet not found: {config.sheet_name}")

        worksheet = workbook[config.sheet_name]

        rows = worksheet.iter_rows(values_only=True)

        headers = next(rows, None)

        if not headers:
            raise ValueError(f"Empty worksheet: {path.name}")

        if len(headers) != len(set(headers)):
            raise ValueError(f"Duplicate headers: {path.name}")

        expected_columns = set(config.column_mapping)
        actual_columns = set(headers)

        missing_columns = expected_columns - actual_columns

        if missing_columns:
            raise ValueError(
                f"Missing columns in {path.name}: {sorted(missing_columns)}"
            )

        for row_number, row in enumerate(rows, start=2):
            if all(value is None for value in row):
                continue

            raw_payload = {
                str(header): serialize_value(value)
                for header, value in zip(headers, row, strict=True)
            }

            yield {
                "source_system": config.source_system,
                "source_file": path.name,
                "source_row_number": row_number,
                "raw_payload": raw_payload,
            }

    finally:
        workbook.close()
