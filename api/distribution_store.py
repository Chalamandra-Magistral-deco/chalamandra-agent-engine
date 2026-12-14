"""Append-only, process-safe idempotency state for accepted-result distribution.

BIOMIMETICA TELEOLOGICA
- CatedralX = verdad soberana
- acceptance_store = memoria de lo aceptado
- distribution_store = memoria corporal de la accion
"""
from __future__ import annotations

import fcntl
import json
import os
import re
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterator

from api.jsonl_index import JsonlIndex
from api.state_dir import agents_state_dir

_TRACE_ID_RE = re.compile(r"^[0-9a-f]{32}$")


def _state_dir() -> Path:
    return agents_state_dir()


def _events_file() -> Path:
    return _state_dir() / "distribution_events.jsonl"


def _deliveries_file() -> Path:
    return _state_dir() / "distribution_deliveries.jsonl"


@contextmanager
def _locked(path: Path) -> Iterator[None]:
    path.parent.mkdir(parents=True, exist_ok=True)
    lock_path = path.with_suffix(path.suffix + ".lock")
    with lock_path.open("a", encoding="utf-8") as stream:
        fcntl.flock(stream.fileno(), fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(stream.fileno(), fcntl.LOCK_UN)


def _read_all(path: Path) -> list[dict[str, Any]]:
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
                raise ValueError(f"Archivo de distribucion invalido en linea {line_number}") from exc
            if not isinstance(record, dict):
                raise ValueError(f"Registro no-objeto en linea {line_number}")
            records.append(record)
    return records


def _append(path: Path, record: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    encoded = json.dumps(record, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False) + "\n"
    with path.open("a", encoding="utf-8") as stream:
        stream.write(encoded)
        stream.flush()
        os.fsync(stream.fileno())
    try:
        path.chmod(0o600)
    except OSError:
        logger.debug("distribution state path unavailable", exc_info=True)


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _undelivered_subscriptions(
    result_id: str, subscription_ids: list[str]
) -> list[str]:
    if not subscription_ids:
        return []
    store = JsonlIndex(_deliveries_file(), ("result_id", "subscription_id"))
    undelivered: list[str] = []
    with store.locked() as db:
        for subscription_id in subscription_ids:
            records = store.find_pair(db, result_id, subscription_id)
            if not any(record.get("status") == "delivered" for record in records):
                undelivered.append(subscription_id)
    return undelivered


def latest_dispatch(result_id: str) -> dict[str, Any] | None:
    if not isinstance(result_id, str) or not result_id.strip():
        raise ValueError("result_id invalido")
    path = _events_file()
    store = JsonlIndex(path, ("result_id", "event_id"))
    with store.locked() as db:
        records = store.find(db, "result_id", result_id)
        return records[-1] if records else None


def reserve_dispatch(
    result_id: str,
    event_id: str,
    trace_id: str,
    *,
    lease_seconds: int = 300,
    subscription_ids: list[str] | None = None,
) -> dict[str, Any]:
    if not isinstance(result_id, str) or not result_id.strip() or len(result_id) > 256:
        raise ValueError("result_id invalido")
    if not isinstance(event_id, str) or not event_id.strip() or len(event_id) > 128:
        raise ValueError("event_id invalido")
    if not isinstance(trace_id, str) or not _TRACE_ID_RE.fullmatch(trace_id) or trace_id == "0" * 32:
        raise ValueError("trace_id invalido")
    if not isinstance(lease_seconds, int) or lease_seconds < 1:
        raise ValueError("lease_seconds debe ser positivo")

    path = _events_file()
    store = JsonlIndex(path, ("result_id", "event_id"))
    now = _now()

    with store.locked() as db:
        event_matches = store.find(db, "event_id", event_id)
        if any(record.get("result_id") != result_id for record in event_matches):
            raise ValueError("event_id ya pertenece a otro result_id")

        result_matches = store.find(db, "result_id", result_id)
        previous = result_matches[-1] if result_matches else None

        if previous and previous.get("status") == "dispatched":
            if subscription_ids is None:
                return {
                    "status": "already_dispatched",
                    "result_id": result_id,
                    "event_id": previous.get("event_id"),
                    "trace_id": previous.get("trace_id"),
                    "delivered_count": previous.get("delivered_count", 0),
                    "occurred_at": previous.get("occurred_at") or previous.get("recorded_at"),
                }
            undelivered = _undelivered_subscriptions(result_id, subscription_ids)
            if not undelivered:
                return {
                    "status": "already_dispatched",
                    "result_id": result_id,
                    "event_id": previous.get("event_id"),
                    "trace_id": previous.get("trace_id"),
                    "delivered_count": previous.get("delivered_count", 0),
                    "occurred_at": previous.get("occurred_at") or previous.get("recorded_at"),
                }
            redispatch = {
                "result_id": result_id,
                "event_id": previous.get("event_id"),
                "trace_id": trace_id,
                "status": "dispatching",
                "recorded_at": now.isoformat(),
                "occurred_at": previous.get("occurred_at") or previous.get("recorded_at"),
                "delivered_count": 0,
                "redispatch_for": undelivered,
            }
            store.append(db, redispatch)
            return {**redispatch, "status": "reserved"}

        if previous and previous.get("status") == "dispatching":
            try:
                started = datetime.fromisoformat(str(previous["recorded_at"]))
                if started.tzinfo is None or started.utcoffset() is None:
                    raise ValueError("sin zona")
            except (KeyError, TypeError, ValueError) as exc:
                raise ValueError("timestamp invalido") from exc
            elapsed = (now - started.astimezone(timezone.utc)).total_seconds()
            if elapsed < lease_seconds:
                return {
                    "status": "in_progress",
                    "result_id": result_id,
                    "event_id": previous.get("event_id"),
                    "trace_id": previous.get("trace_id"),
                    "delivered_count": 0,
                }

        stable_event_id = (
            previous.get("event_id")
            if previous and previous.get("status") == "failed"
            else event_id
        )
        stable_occurred_at = (
            previous.get("occurred_at") or previous.get("recorded_at")
            if previous and previous.get("status") == "failed"
            else now.isoformat()
        )

        reservation = {
            "result_id": result_id,
            "event_id": stable_event_id,
            "trace_id": trace_id,
            "status": "dispatching",
            "recorded_at": now.isoformat(),
            "occurred_at": stable_occurred_at,
            "delivered_count": 0,
        }
        store.append(db, reservation)
        return {**reservation, "status": "reserved"}


def finish_dispatch(
    result_id: str,
    event_id: str,
    *,
    status: str,
    delivered_count: int,
    error_code: str | None = None,
) -> bool:
    if status not in {"dispatched", "failed"}:
        raise ValueError("status terminal invalido")
    if not isinstance(delivered_count, int) or delivered_count < 0:
        raise ValueError("delivered_count invalido")

    path = _events_file()
    store = JsonlIndex(path, ("result_id", "event_id"))
    with store.locked() as db:
        records = store.find(db, "result_id", result_id)
        latest = records[-1] if records else None
        if not latest or latest.get("event_id") != event_id or latest.get("status") != "dispatching":
            return False
        record = {
            "result_id": result_id,
            "event_id": event_id,
            "trace_id": latest.get("trace_id"),
            "status": status,
            "recorded_at": _now().isoformat(),
            "occurred_at": latest.get("occurred_at") or latest.get("recorded_at"),
            "delivered_count": delivered_count,
        }
        if error_code:
            record["error_code"] = str(error_code)[:80]
        store.append(db, record)
        return True


def reserve_subscription_delivery(
    result_id: str,
    subscription_id: str,
    event_id: str,
    trace_id: str,
    *,
    lease_seconds: int = 300,
) -> dict[str, Any]:
    if not isinstance(result_id, str) or not result_id.strip() or len(result_id) > 256:
        raise ValueError("result_id invalido")
    if not isinstance(subscription_id, str) or not subscription_id.strip() or len(subscription_id) > 256:
        raise ValueError("subscription_id invalido")
    if not isinstance(event_id, str) or not event_id.strip() or len(event_id) > 128:
        raise ValueError("event_id invalido")
    if not isinstance(trace_id, str) or not _TRACE_ID_RE.fullmatch(trace_id) or trace_id == "0" * 32:
        raise ValueError("trace_id invalido")
    if not isinstance(lease_seconds, int) or lease_seconds < 1:
        raise ValueError("lease_seconds debe ser positivo")

    path = _deliveries_file()
    store = JsonlIndex(path, ("result_id", "subscription_id"))
    now = _now()

    with store.locked() as db:
        records = store.find_pair(db, result_id, subscription_id)
        previous = records[-1] if records else None

        if previous and previous.get("status") == "delivered":
            return {**previous, "status": "already_delivered"}

        if previous and previous.get("status") == "dispatching":
            try:
                started = datetime.fromisoformat(str(previous["recorded_at"]))
                if started.tzinfo is None or started.utcoffset() is None:
                    raise ValueError("sin zona")
            except (KeyError, TypeError, ValueError) as exc:
                raise ValueError("timestamp invalido") from exc
            elapsed = (now - started.astimezone(timezone.utc)).total_seconds()
            if elapsed < lease_seconds:
                return {**previous, "status": "in_progress"}

        reservation = {
            "result_id": result_id,
            "subscription_id": subscription_id,
            "event_id": event_id,
            "trace_id": trace_id,
            "status": "dispatching",
            "recorded_at": now.isoformat(),
        }
        store.append(db, reservation)
        return {**reservation, "status": "reserved"}


def finish_subscription_delivery(
    result_id: str,
    subscription_id: str,
    event_id: str,
    *,
    status: str,
    error_code: str | None = None,
) -> bool:
    if status not in {"delivered", "failed"}:
        raise ValueError("status invalido")
    path = _deliveries_file()
    store = JsonlIndex(path, ("result_id", "subscription_id"))
    with store.locked() as db:
        records = store.find_pair(db, result_id, subscription_id)
        latest = records[-1] if records else None
        if not latest or latest.get("event_id") != event_id or latest.get("status") != "dispatching":
            return False
        record = {
            "result_id": result_id,
            "subscription_id": subscription_id,
            "event_id": event_id,
            "trace_id": latest.get("trace_id"),
            "status": status,
            "recorded_at": _now().isoformat(),
        }
        if error_code:
            record["error_code"] = str(error_code)[:80]
        store.append(db, record)
        return True
