"""Unit tests for pipe-delimited ingestion."""

from pathlib import Path

import pytest

from src.ingestion.flat_file_reader import read_flat_file

FIXTURE = Path("data/fixtures/members_sample.txt")


def test_read_flat_file():
    records = list(read_flat_file(FIXTURE))

    assert len(records) == 5
    assert records[0]["source_row_number"] == 2
    assert records[0]["source_system"] == "MEMBER_FLAT_FILE"
    assert records[0]["raw_payload"]["Member_Id"] == "900001"


def test_preserve_leading_zero():
    records = list(read_flat_file(FIXTURE))

    assert records[0]["raw_payload"]["DOB"] == "03051985"


def test_preserve_empty_value():
    records = list(read_flat_file(FIXTURE))

    assert records[3]["raw_payload"]["DOB"] == ""


def test_missing_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        list(read_flat_file(tmp_path / "missing.txt"))


@pytest.mark.parametrize(
    "content, error",
    [
        ("", "Invalid or missing header"),
        ("|D|Test", "Invalid or missing header"),
        ("|H|Member_Name", "Missing required"),
        ("|H|Member_Name|Member_Name", "Duplicate header"),
    ],
)
def test_invalid_header(tmp_path, content, error):
    path = tmp_path / "invalid.txt"
    path.write_text(content, encoding="utf-8")

    with pytest.raises(ValueError, match=error):
        list(read_flat_file(path))


def test_invalid_detail_record(tmp_path):
    header = FIXTURE.read_text(encoding="utf-8-sig").splitlines()[0]
    path = tmp_path / "invalid.txt"
    path.write_text(header + "\n|D|Incomplete", encoding="utf-8")

    with pytest.raises(ValueError, match="Column count mismatch"):
        list(read_flat_file(path))
