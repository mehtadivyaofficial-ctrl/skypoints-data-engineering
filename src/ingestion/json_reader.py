"""JSON redemption ingestion adapter."""

import json
from collections.abc import Iterator
from pathlib import Path
from typing import Any


def read_json(file_path: str | Path) -> Iterator[dict[str, Any]]:
    """Read JSON documents and preserve nested redemption data."""
    path = Path(file_path)

    with path.open(encoding="utf-8-sig") as file:
        payload = json.load(file)

    documents = payload if isinstance(payload, list) else [payload]

    for row_number, document in enumerate(documents, start=1):
        if not isinstance(document, dict):
            raise TypeError(f"Invalid JSON document at position {row_number}")

        yield {
            "source_system": "PARTNER_JSON",
            "source_file": path.name,
            "source_row_number": row_number,
            "raw_payload": document,
        }
