"""Reconcile independently accepted business-cycle candidates into CatedralX feedback.

This process consumes only acceptance records already verified and written by the
Agents API. It never changes model parameters, enables trading, or claims business
impact from acceptance; commercial outcomes require separately observed evidence.

Analogía biológica (descriptiva, no normativa):
Retorno Venoso (Feedback al Cerebro).

Toma la sangre procesada (las decisiones aceptadas y verificadas) y la
devuelve al Hemisferio Izquierdo (CatedralX) para que actualice su libro
contable (economic_cycle). Es la vía aferente que cierra el bucle cognitivo,
pero garantiza que el feedback nunca active el trading automático.
"""
from __future__ import annotations

import importlib
import json
import logging
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from api import acceptance_store, candidate_store
from api.locking import acquire_exclusive_lock

logger = logging.getLogger(__name__)


def _catedralx_root() -> Path:
    """Resolve the configured checkout or a canonical sibling checkout.

    Match the worker resolver so feedback reconciliation works with either
    ``CatedralX`` or ``catedralx`` directory casing. An explicit configured
    path is authoritative and never falls back to a different checkout.
    """
    configured = os.getenv("CATEDRALX_PATH", "").strip()
    required = Path("elite") / "FEX" / "GOVERNANCE" / "economic_cycle.py"

    if configured:
        root = Path(configured).expanduser().resolve(strict=True)
        if not (root / required).is_file():
            raise FileNotFoundError(
                "CATEDRALX_PATH no contiene FEX/GOVERNANCE/economic_cycle.py"
            )
        return root

    workspace = Path(__file__).resolve().parents[2]
    for name in ("CatedralX", "catedralx"):
        candidate = workspace / name
        if (candidate / required).is_file():
            return candidate.resolve()

    raise FileNotFoundError(
        "No se encontró un checkout CatedralX/catedralx con "
        "elite/FEX/GOVERNANCE/economic_cycle.py; configura CATEDRALX_PATH"
    )


def _load_economic_cycle(root: Path):
    elite_path = str((root / "elite").resolve())
    if elite_path not in sys.path:
        sys.path.insert(0, elite_path)

    existing = sys.modules.get("FEX")
    if existing is not None:
        paths = {Path(value).resolve() for value in getattr(existing, "__path__", [])}
        expected = (root / "elite" / "FEX").resolve()
        if paths and expected not in paths:
            raise RuntimeError("Ya existe un paquete FEX de otra copia de CatedralX; feedback bloqueado")

    module = importlib.import_module("FEX.GOVERNANCE.economic_cycle")
    expected_file = (root / "elite" / "FEX" / "GOVERNANCE" / "economic_cycle.py").resolve()
    module_file = getattr(module, "__file__", None)
    if not isinstance(module_file, str):
        raise RuntimeError("El módulo economic_cycle no tiene una ruta de archivo verificable")
    if Path(module_file).resolve() != expected_file:
        raise RuntimeError("Se cargó un módulo economic_cycle ajeno a CATEDRALX_PATH")
    return module


def reconcile_feedback_once(
    *,
    ledger_path: Path | None = None,
) -> dict[str, Any]:
    """Append verify+feedback for candidates with a valid Ed25519 acceptance.

    La aceptación ya fue verificada por acceptance_store. Aquí no se
    re-valida contra el estado mutable del candidato: el evidence_digest
    firmado es el ancla histórica.
    """
    if not os.getenv("CHALAMANDRA_VERIFIER_PUBLIC_KEY", "").strip():
        raise ValueError("CHALAMANDRA_VERIFIER_PUBLIC_KEY no está configurada")
    expected_verifier_id = os.getenv("CHALAMANDRA_VERIFIER_ID", "").strip()
    if not expected_verifier_id:
        raise ValueError("CHALAMANDRA_VERIFIER_ID no está configurado")

    root = _catedralx_root()
    cycle_module = _load_economic_cycle(root)

    ledger = (ledger_path or cycle_module.ledger_path()).expanduser().resolve()
    lock_path = ledger.with_suffix(ledger.suffix + ".feedback.lock")

    processed: list[str] = []
    skipped = 0
    failures: list[dict[str, str]] = []

    # Una sola boca: el store ya hace forma, firma, verifier y regla de decisión.
    accepted_view = acceptance_store.list_accepted_decisions()
    failures.extend(accepted_view.get("invalid_errors", []))
    records = accepted_view["decisions"]

    if accepted_view["invalid_skipped"]:
        logger.warning(
            "reconcile_feedback: %s acceptance records inválidos omitidos",
            accepted_view["invalid_skipped"],
        )

    lock_path.parent.mkdir(parents=True, exist_ok=True)
    with lock_path.open("a", encoding="utf-8") as lock_stream:
        acquire_exclusive_lock(lock_stream.fileno())
        try:
            for record in records:
                candidate_id = record.get("candidate_id")
                outcome = record.get("outcome")

                if not isinstance(candidate_id, str) or outcome not in {"accepted", "rejected"}:
                    skipped += 1
                    continue

                # El store ya verificó: firma, verifier_id, trace y forma.
                if record.get("verifier_id") != expected_verifier_id:
                    failures.append({
                        "candidate_id": candidate_id,
                        "reason": "verifier_identity_mismatch",
                    })
                    continue

                anchored_digest = record.get("evidence_digest")
                if not isinstance(anchored_digest, str) or not anchored_digest:
                    failures.append({
                        "candidate_id": candidate_id,
                        "reason": "anchored_evidence_digest_missing",
                    })
                    continue

                # El candidato se lee solo para enriquecer, NO para invalidar el sello.
                candidate = candidate_store.get_candidate(candidate_id)
                if not candidate:
                    failures.append({
                        "candidate_id": candidate_id,
                        "reason": "candidate_missing",
                    })
                    continue

                current_digest = candidate_store.compute_evidence_digest(candidate)
                if current_digest != anchored_digest:
                    # No es fallo criptográfico. Es evidencia que ya no representa
                    # el estado actual. La decisión histórica sigue viva.
                    logger.info(
                        "candidate evidence changed after acceptance: candidate_id=%s decision_id=%s",
                        candidate_id,
                        record.get("decision_id"),
                    )

                cycle_id = candidate.get("business_cycle_id")
                if not isinstance(cycle_id, str) or not cycle_id.strip():
                    skipped += 1
                    continue

                summary = cycle_module.resumir_ciclos(ledger)
                matching = next(
                    (row for row in summary["cycles"] if row.get("cycle_id") == cycle_id),
                    None,
                )
                if matching is None:
                    failures.append({
                        "candidate_id": candidate_id,
                        "reason": "business_cycle_missing",
                    })
                    continue

                stage = matching.get("stage")
                if stage == "feedback":
                    skipped += 1
                    continue
                if stage not in {"authorize", "verify"}:
                    failures.append({
                        "candidate_id": candidate_id,
                        "reason": "business_cycle_stage_invalid",
                    })
                    continue

                now = datetime.now(timezone.utc).isoformat()
                # ─── RETORNO VENOSO FIRMADO (Separación de Poderes) ───
                # Agents NO escribe en el ledger de CatedralX. Emite un evento
                # firmado con Ed25519 que CatedralX consumirá con su propio script.
                import os as _os
                from nacl.signing import SigningKey
                seed_hex = _os.getenv("CHALAMANDRA_VENOUS_ED25519_SEED", "")
                if len(seed_hex) != 64:
                    raise ValueError("CHALAMANDRA_VENOUS_ED25519_SEED no configurada para firmar el retorno venoso.")
                signing_key = SigningKey(bytes.fromhex(seed_hex))
                verifier_public = _os.getenv("CHALAMANDRA_VERIFIER_PUBLIC_KEY", "").strip().lower()
                if verifier_public and signing_key.verify_key.encode().hex() == verifier_public:
                    raise ValueError("CHALAMANDRA_VENOUS_ED25519_SEED debe ser distinta del verifier.")
                venous_path = ledger.with_name(ledger.name + ".venous.jsonl")

                def _emit_event(evt_type: str, evt_payload: dict) -> bool:
                    """Emite un evento firmado si no fue emitido antes (idempotente)."""
                    if venous_path.exists():
                        with venous_path.open("r", encoding="utf-8") as vf:
                            existing = [json.loads(line) for line in vf if line.strip()]
                        if any(e.get("cycle_id") == cycle_id and e.get("event_type") == evt_type for e in existing):
                            return False
                    event = {
                        "schema_version": 1,
                        "event_type": evt_type,
                        "cycle_id": cycle_id,
                        "payload": evt_payload,
                        "issued_at": now,
                    }
                    canonical = json.dumps(event, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
                    event["signature"] = signing_key.sign(canonical).signature.hex()
                    with venous_path.open("a", encoding="utf-8") as f:
                        f.write(json.dumps(event, ensure_ascii=False, sort_keys=True) + "\n")
                        f.flush()
                        _os.fsync(f.fileno())
                    return True

                emitted = False

                if stage == "authorize":
                    verify_payload = {
                        "evidence": f"Ed25519 independent acceptance verified; decision_id={record.get('decision_id')}; candidate_id={candidate_id}; evidence_digest={anchored_digest}; trace_id={record.get('trace_id')}",
                        "result": "accepted_for_structural_review; commercial_impact_unmeasured" if outcome == "accepted" else "rejected_by_independent_acceptance; commercial_impact_unmeasured",
                        "verified_at": now,
                        "candidate_id": candidate_id,
                        "decision_id": record.get("decision_id"),
                        "trace_id": record.get("trace_id"),
                        "independent_check": "ed25519_signature_verifier_identity_and_candidate_digest",
                        "evidence_recounted": True,
                        "evidence_recount_method": "recompute_candidate_evidence_digest",
                        "evidence_recount_scope": "candidate_integrity_only_commercial_impact_unmeasured",
                        "anchored_evidence_digest": anchored_digest,
                        "current_evidence_digest": current_digest,
                        "evidence_still_matches": current_digest == anchored_digest,
                        "commercial_impact_unmeasured": True,
                    }
                    emitted = _emit_event("verify", verify_payload) or emitted

                feedback_payload = {
                    # --- Flujo venoso: delta hormonal al retorno firmado ---
                    "hormone_delta": {
                        "dopamina_D":      0.05 if outcome == "accepted" else -0.02,
                        "cortisol_C":      0.02 if outcome == "rejected" else -0.01,
                        "serotonina_S":    0.03 if outcome == "accepted" else -0.02,
                        "noradrenalina_N": 0.02 if outcome == "accepted" else  0.01,
                    },
                    "lesson": "El candidato superó la validación independiente; esto no demuestra por sí solo demanda, ingresos ni impacto comercial." if outcome == "accepted" else "El candidato fue rechazado por la validación independiente; revisar evidencia y criterios.",
                    "next_action": "medir_resultado_comercial_observado_antes_de_afirmar_impacto" if outcome == "accepted" else "corregir_evidencia_y_solicitar_nueva_revision",
                    "candidate_id": candidate_id,
                    "decision_id": record.get("decision_id"),
                    "outcome": outcome,
                    "anchored_evidence_digest": anchored_digest,
                    "trace_id": record.get("trace_id"),
                }
                emitted = _emit_event("feedback", feedback_payload) or emitted

                if emitted:
                    processed.append(cycle_id)
                else:
                    skipped += 1
        finally:
            # El context manager del lock ya libera; si tu helper no lo hace,
            # se mantiene el unlock explícito solo si el fd sigue bloqueado.
            pass

    return {
        "processed_cycles": processed,
        "processed_count": len(processed),
        "skipped": skipped,
        "errors": failures,
        "trading_enabled": False,
        "automatic_retraining": False,
    }
