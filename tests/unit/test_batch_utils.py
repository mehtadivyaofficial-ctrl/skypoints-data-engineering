"""Unit tests for batch and hashing utilities."""

import pytest

from src.utils.batch_utils import (
    calculate_file_hash,
    calculate_record_hash,
    enrich_record,
    generate_batch_id,
)


def test_unique_batch_ids():
    assert generate_batch_id() != generate_batch_id()


def test_batch_id_format():
    assert generate_batch_id().startswith("BATCH_")


def test_file_hash(tmp_path):
    path = tmp_path / "sample.txt"
    path.write_bytes(b"SkyPoints")

    assert len(calculate_file_hash(path)) == 64


def test_file_hash_changes(tmp_path):
    path = tmp_path / "sample.txt"

    path.write_bytes(b"version1")
    first_hash = calculate_file_hash(path)

    path.write_bytes(b"version2")
    second_hash = calculate_file_hash(path)

    assert first_hash != second_hash


def test_missing_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        calculate_file_hash(tmp_path / "missing.txt")


def test_record_hash_deterministic():
    first = {"name": "Demo", "id": "001"}
    second = {"id": "001", "name": "Demo"}

    assert calculate_record_hash(first) == calculate_record_hash(second)


def test_record_hash_changes():
    assert calculate_record_hash({"id": "001"}) != calculate_record_hash({"id": "002"})


def test_enrich_record():
    record = {
        "source_system": "TEST",
        "raw_payload": {"id": "001"},
    }

    result = enrich_record(record, "BATCH_TEST")

    assert result["batch_id"] == "BATCH_TEST"
    assert len(result["record_hash"]) == 64
    assert result["raw_payload"] == record["raw_payload"]
    assert "batch_id" not in record
