"""W3D4 - S1-T41 (Part 3): JSON persistence using 'with' context managers and type hints."""

import json
from pathlib import Path
from typing import Any


class JsonStorageError(Exception):
    """Raised when reading or writing JSON storage fails."""


def save_records(filepath: Path, records: list[dict[str, Any]]) -> None:
    """Write a list of dictionary records to a JSON file using a context manager."""
    try:
        filepath.parent.mkdir(parents=True, exist_ok=True)
        with filepath.open(mode="w", encoding="utf-8") as handle:
            json.dump(records, handle, indent=2)
    except OSError as exc:
        raise JsonStorageError(f"Could not write JSON file {filepath}") from exc


def load_records(filepath: Path) -> list[dict[str, Any]]:
    """Read and validate a list of dictionary records from a JSON file."""
    if not filepath.exists():
        return []

    try:
        with filepath.open(mode="r", encoding="utf-8") as handle:
            data = json.load(handle)
    except (OSError, json.JSONDecodeError) as exc:
        raise JsonStorageError(f"Could not read valid JSON from {filepath}") from exc

    if not isinstance(data, list):
        raise JsonStorageError(f"Expected a JSON list in {filepath}, got {type(data).__name__}")

    return data


if __name__ == "__main__":
    store_path = Path(__file__).parent / "sample_records.json"
    sample_data: list[dict[str, Any]] = [
        {"lot_number": "LOT-101", "status": "available", "qty": 250.0},
        {"lot_number": "LOT-102", "status": "hold", "qty": 75.5},
    ]
    save_records(store_path, sample_data)
    loaded = load_records(store_path)
    print(f"Loaded {len(loaded)} records from {store_path.name}: {loaded}")