"""Unit tests for the Excel ingestion adapter."""

from datetime import datetime

import pytest
from openpyxl import Workbook

from config.source_config import EXCEL_SOURCES
from src.ingestion.excel_reader import read_excel, serialize_value


def create_workbook(path, sheet_name, headers, rows):
    """Create a synthetic Excel workbook for testing."""
    workbook = Workbook()
    worksheet = workbook.active
    worksheet.title = sheet_name
    worksheet.append(headers)

    for row in rows:
        worksheet.append(row)

    workbook.save(path)
    workbook.close()

    return path


@pytest.mark.parametrize("filename", list(EXCEL_SOURCES))
def test_read_supported_sources(tmp_path, filename):
    config = EXCEL_SOURCES[filename]
    headers = list(config.column_mapping)

    path = create_workbook(
        tmp_path / filename,
        config.sheet_name,
        headers,
        [["sample"] * len(headers)],
    )

    records = list(read_excel(path))

    assert len(records) == 1
    assert records[0]["source_system"] == config.source_system
    assert records[0]["source_file"] == filename
    assert records[0]["source_row_number"] == 2
    assert records[0]["raw_payload"] == dict.fromkeys(headers, "sample")


def test_missing_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        list(read_excel(tmp_path / "IND.xlsx"))


def test_unsupported_source(tmp_path):
    path = tmp_path / "UNKNOWN.xlsx"
    path.touch()

    with pytest.raises(ValueError, match="Unsupported source"):
        list(read_excel(path))


def test_missing_columns(tmp_path):
    path = create_workbook(
        tmp_path / "IND.xlsx",
        "in",
        ["ID", "Name"],
        [[1, "Test Member"]],
    )

    with pytest.raises(ValueError, match="Missing columns"):
        list(read_excel(path))


def test_missing_sheet(tmp_path):
    path = create_workbook(
        tmp_path / "IND.xlsx",
        "WrongSheet",
        ["ID", "Name"],
        [[1, "Test Member"]],
    )

    with pytest.raises(ValueError, match="Expected sheet"):
        list(read_excel(path))


def test_duplicate_headers(tmp_path):
    path = create_workbook(
        tmp_path / "IND.xlsx",
        "in",
        ["ID", "ID"],
        [[1, 2]],
    )

    with pytest.raises(ValueError, match="Duplicate headers"):
        list(read_excel(path))


def test_blank_rows_are_skipped(tmp_path):
    headers = list(EXCEL_SOURCES["USA.xlsx"].column_mapping)

    path = create_workbook(
        tmp_path / "USA.xlsx",
        "in",
        headers,
        [
            [1, "Test Member", "GLD", 6152022, 8202022],
            [None] * len(headers),
            [2, "Another Member", "SLV", 1052022, 1152022],
        ],
    )

    records = list(read_excel(path))

    assert len(records) == 2
    assert records[0]["source_row_number"] == 2
    assert records[1]["source_row_number"] == 4


def test_serialize_datetime():
    value = datetime(2022, 1, 1)

    assert serialize_value(value) == "2022-01-01T00:00:00"


def test_serialize_null():
    assert serialize_value(None) is None


def test_serialize_invalid_date_preserved():
    assert serialize_value("2021-13-13") == "2021-13-13"
