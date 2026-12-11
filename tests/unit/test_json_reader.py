"""Unit tests for JSON redemption ingestion."""

import json
from pathlib import Path

import pytest

from src.ingestion.json_reader import read_json

FIXTURE = Path("data/fixtures/redemptions_sample.json")


def test_read_json():
    records = list(read_json(FIXTURE))

    assert len(records) == 1
    assert records[0]["source_system"] == "PARTNER_JSON"
    assert records[0]["source_row_number"] == 1


def test_preserve_nested_redemptions():
    record = next(read_json(FIXTURE))
    payload = record["raw_payload"]

    assert payload["member_id"] == "900001"
    assert len(payload["redemptions"]) == 2
    assert payload["redemptions"][0]["miles_redeemed"] == 12000


def test_missing_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        list(read_json(tmp_path / "missing.json"))


def test_invalid_json(tmp_path):
    path = tmp_path / "invalid.json"
    path.write_text("{invalid}", encoding="utf-8")

    with pytest.raises(json.JSONDecodeError):
        list(read_json(path))


def test_multiple_documents(tmp_path):
    path = tmp_path / "multiple.json"

    documents = [
        {"member_id": "001", "redemptions": []},
        {"member_id": "002", "redemptions": []},
    ]

    path.write_text(json.dumps(documents), encoding="utf-8")

    records = list(read_json(path))

    assert len(records) == 2
    assert records[1]["source_row_number"] == 2


def test_invalid_document(tmp_path):
    path = tmp_path / "invalid.json"
    path.write_text("123", encoding="utf-8")

    with pytest.raises(TypeError, match="Invalid JSON document"):
        list(read_json(path))
