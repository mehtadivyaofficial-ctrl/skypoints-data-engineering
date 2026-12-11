"""Batch identification and deterministic hashing utilities."""

import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from uuid import uuid4


def generate_batch_id() -> str:
    """Generate a unique ingestion batch identifier."""
    timestamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%S")
    return f"BATCH_{timestamp}_{uuid4().hex}"


def calculate_file_hash(file_path: str | Path) -> str:
    """Calculate SHA-256 without loading the entire file."""
    digest = hashlib.sha256()

    with Path(file_path).open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(chunk)

    return digest.hexdigest()


def calculate_record_hash(payload: dict[str, Any]) -> str:
    """Generate a deterministic hash for a raw record."""
    serialized = json.dumps(
        payload,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
        allow_nan=False,
    )

    return hashlib.sha256(serialized.encode("utf-8")).hexdigest()


def enrich_record(
    record: dict[str, Any],
    batch_id: str,
) -> dict[str, Any]:
    """Attach batch metadata and record checksum."""
    return {
        **record,
        "batch_id": batch_id,
        "record_hash": calculate_record_hash(record["raw_payload"]),
    }
