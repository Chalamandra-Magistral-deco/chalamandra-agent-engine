"""Append-only, process-safe idempotency state for accepted-result distribution."""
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
    """Carpeta donde viven los archivos de estado."""
    return agents_state_dir()


def _events_file() -> Path:
    """Archivo: distribución del resultado completo."""
    return _state_dir() / "distribution_events.jsonl"


def _deliveries_file() -> Path:
    """Archivo: entrega a cada suscriptor."""
    return _state_dir() / "distribution_deliveries.jsonl"


@contextmanager
def _locked(path: Path) -> Iterator[None]:
    """
    Bloquea el archivo.
    Solo un proceso a la vez puede escribir.
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    lock_path = path.with_suffix(path.suffix + ".lock")
    with lock_path.open("a", encoding="utf-8") as stream:
        fcntl.flock(stream.fileno(), fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(stream.fileno(), fcntl.LOCK_UN)


def _read_all(path: Path) -> list[dict[str, Any]]:
    """Lee todas las líneas del JSONL."""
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
                raise ValueError(
                    f"Archivo de distribución inválido en línea {line_number}"
                ) from exc

            if not isinstance(record, dict):
                raise ValueError(
                    f"Registro de distribución no-objeto en línea {line_number}"
                )

            records.append(record)

    return records


def _append(path: Path, record: dict[str, Any]) -> None:
    """Agrega una línea nueva, la guarda en disco y la protege."""
    path.parent.mkdir(parents=True, exist_ok=True)

    encoded = (
        json.dumps(
            record,
            sort_keys=True,
            ensure_ascii=False,
            separators=(",", ":"),
            allow_nan=False,
        )
        + "\n"
    )

    with path.open("a", encoding="utf-8") as stream:
        stream.write(encoded)
        stream.flush()
        os.fsync(stream.fileno())

    try:
        path.chmod(0o600)
    except OSError:
        pass


def _now() -> datetime:
    """Hora actual en UTC."""
    return datetime.now(timezone.utc)


def _undelivered_subscriptions(
    result_id: str,
    subscription_ids: list[str],
) -> list[str]:
    """
    Regresa los suscriptores que AÚN no tienen entrega.

    Caso:
      - El resultado ya se envió.
      - Pero después se agregó un suscriptor nuevo.
      - Ese suscriptor no tiene nada, así que hay que enviarle.
    """
    if not subscription_ids:
        return []

    store = JsonlIndex(
        _deliveries_file(),
        ("result_id", "subscription_id"),
    )

    undelivered: list[str] = []

    with store.locked() as db:
        for subscription_id in subscription_ids:
            records = store.find_pair(
                db,
                result_id,
                subscription_id,
            )

            # Si NO existe ningún registro con status = delivered
            if not any(
                record.get("status") == "delivered"
                for record in records
            ):
                undelivered.append(subscription_id)

    return undelivered


def latest_dispatch(result_id: str) -> dict[str, Any] | None:
    """
    Regresa el ÚLTIMO evento de ese resultado.
    Ese último evento es el estado actual.
    """
    if not isinstance(result_id, str) or not result_id.strip():
        raise ValueError("result_id inválido")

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
    """
    RESERVA el envío del resultado.

    Regresa:
      - already_dispatched → ya estaba enviado
      - in_progress         → otro worker lo está haciendo
      - reserved            → ¡te toca a ti! Puedes enviar
    """
    if not isinstance(result_id, str) or not result_id.strip() or len(result_id) > 256:
        raise ValueError("result_id inválido")
    if not isinstance(event_id, str) or not event_id.strip() or len(event_id) > 128:
        raise ValueError("event_id inválido")
    if not isinstance(trace_id, str) or not _TRACE_ID_RE.fullmatch(trace_id):
        raise ValueError("trace_id inválido")
    if not isinstance(lease_seconds, int) or lease_seconds < 1:
        raise ValueError("lease_seconds debe ser positivo")

    path = _events_file()
    store = JsonlIndex(path, ("result_id", "event_id"))
    now = _now()

    with store.locked() as db:
        # ¿Ese event_id ya existe para OTRO resultado?
        event_matches = store.find(db, "event_id", event_id)
        if any(record.get("result_id") != result_id for record in event_matches):
            raise ValueError("event_id ya pertenece a otro result_id")

        # Historia de este resultado
        result_matches = store.find(db, "result_id", result_id)
        previous = result_matches[-1] if result_matches else None

        # CASO 1: Ya fue enviado
        if previous and previous.get("status") == "dispatched":
            if subscription_ids is None:
                return {
                    "status": "already_dispatched",
                    "result_id": result_id,
                    "event_id": previous.get("event_id"),
                    "trace_id": previous.get("trace_id"),
                    "delivered_count": previous.get("delivered_count", 0),
                }

            # ¿Hay suscriptores nuevos sin entregar?
            undelivered = _undelivered_subscriptions(
                result_id,
                subscription_ids,
            )

            if not undelivered:
                return {
                    "status": "already_dispatched",
                    "result_id": result_id,
                    "event_id": previous.get("event_id"),
                    "trace_id": previous.get("trace_id"),
                    "delivered_count": previous.get("delivered_count", 0),
                }

            # Sí hay pendientes → nueva reserva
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

        # CASO 2: Está en curso y el lease sigue vigente
        if previous and previous.get("status") == "dispatching":
            try:
                started = datetime.fromisoformat(
                    str(previous["recorded_at"])
                )
                if started.tzinfo is None:
                    raise ValueError("sin zona")
            except (KeyError, TypeError, ValueError) as exc:
                raise ValueError("timestamp inválido") from exc

            elapsed = (
                now - started.astimezone(timezone.utc)
            ).total_seconds()

            if elapsed < lease_seconds:
                return {
                    "status": "in_progress",
                    "result_id": result_id,
                    "event_id": previous.get("event_id"),
                    "trace_id": previous.get("trace_id"),
                    "delivered_count": 0,
                }

        # CASO 3: Se puede reservar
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
    """
    CIERRA el envío del resultado.

    Solo funciona si:
      - El último estado es dispatching
      - El event_id coincide
    """
    if status not in {"dispatched", "failed"}:
        raise ValueError("status inválido")
    if not isinstance(delivered_count, int) or delivered_count < 0:
        raise ValueError("delivered_count inválido")

    path = _events_file()
    store = JsonlIndex(path, ("result_id", "event_id"))

    with store.locked() as db:
        records = store.find(db, "result_id", result_id)
        latest = records[-1] if records else None

        if not latest:
            return False
        if latest.get("event_id") != event_id:
            return False
        if latest.get("status") != "dispatching":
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
    """
    RESERVA la entrega a UN solo suscriptor.
    """
    if not isinstance(result_id, str) or not result_id.strip():
        raise ValueError("result_id inválido")
    if not isinstance(subscription_id, str) or not subscription_id.strip():
        raise ValueError("subscription_id inválido")
    if not isinstance(event_id, str) or not event_id.strip():
        raise ValueError("event_id inválido")
    if not isinstance(trace_id, str) or not _TRACE_ID_RE.fullmatch(trace_id):
        raise ValueError("trace_id inválido")
    if not isinstance(lease_seconds, int) or lease_seconds < 1:
        raise ValueError("lease inválido")

    path = _deliveries_file()
    store = JsonlIndex(path, ("result_id", "subscription_id"))
    now = _now()

    with store.locked() as db:
        records = store.find_pair(db, result_id, subscription_id)
        previous = records[-1] if records else None

        # Ya le llegó
        if previous and previous.get("status") == "delivered":
            return {**previous, "status": "already_delivered"}

        # Está en curso
        if previous and previous.get("status") == "dispatching":
            try:
                started = datetime.fromisoformat(
                    str(previous["recorded_at"])
                )
                if started.tzinfo is None:
                    raise ValueError("sin zona")
            except (KeyError, TypeError, ValueError) as exc:
                raise ValueError("timestamp inválido") from exc

            elapsed = (
                now - started.astimezone(timezone.utc)
            ).total_seconds()

            if elapsed < lease_seconds:
                return {**previous, "status": "in_progress"}

        # Reservamos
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
    """
    CIERRA la entrega a un suscriptor.
    """
    if status not in {"delivered", "failed"}:
        raise ValueError("status inválido")

    path = _deliveries_file()
    store = JsonlIndex(path, ("result_id", "subscription_id"))

    with store.locked() as db:
        records = store.find_pair(db, result_id, subscription_id)
        latest = records[-1] if records else None

        if not latest:
            return False
        if latest.get("event_id") != event_id:
            return False
        if latest.get("status") != "dispatching":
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
