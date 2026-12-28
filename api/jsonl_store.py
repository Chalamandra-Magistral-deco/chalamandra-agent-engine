"""Shared JSONL append/read with fsync + chmod 0600."""
from __future__ import annotations

import json
import logging
import os
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)

def append_jsonl(path: Path, record: dict[str, Any], *, sort_keys: bool = False) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if sort_keys:
        encoded = json.dumps(record, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False) + "\n"
    else:
        encoded = json.dumps(record, ensure_ascii=False, allow_nan=False) + "\n"
    with path.open("a", encoding="utf-8") as stream:
        stream.write(encoded)
        stream.flush()
        os.fsync(stream.fileno())
    try:
        path.chmod(0o600)
    except OSError:
        logger.debug("jsonl state path unavailable", exc_info=True)

def read_jsonl(path: Path, *, invalid_prefix: str, non_object_prefix: str) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    records: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as stream:
        for line_number, line in enumerate(stream, 1):
            if not line.strip():
                continue
            try:
                record = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"{invalid_prefix} {line_number}") from exc
            if not isinstance(record, dict):
                raise ValueError(f"{non_object_prefix} {line_number}")
            records.append(record)
    return records
