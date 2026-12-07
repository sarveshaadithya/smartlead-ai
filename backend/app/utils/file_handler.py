"""Safe file persistence and export helpers."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from ml_engine.src.data.compat import write_csv_records


ALLOWED_UPLOAD_EXTENSIONS = {".csv"}
MAX_UPLOAD_BYTES = 25 * 1024 * 1024  # 25 MB


def validate_csv_filename(filename: str | None) -> str:
    if not filename:
        raise ValueError("Filename is required.")
    suffix = Path(filename).suffix.lower()
    if suffix not in ALLOWED_UPLOAD_EXTENSIONS:
        raise ValueError("Only .csv files are permitted.")
    return Path(filename).name


def save_uploaded_bytes(raw_bytes: bytes, destination: str | Path) -> Path:
    if len(raw_bytes) == 0:
        raise ValueError("Uploaded file is empty.")
    if len(raw_bytes) > MAX_UPLOAD_BYTES:
        raise ValueError("Uploaded file exceeds 25 MB limit.")
    dest = Path(destination)
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(raw_bytes)
    return dest


def export_records_to_csv(path: str | Path, fieldnames: list[str], rows: list[dict[str, Any]]) -> Path:
    dest = Path(path)
    write_csv_records(dest, fieldnames, rows)
    return dest
