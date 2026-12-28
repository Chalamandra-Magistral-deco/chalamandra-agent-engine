"""Canonical payload and Ed25519 verification for the Agents API.

This module deliberately contains no signing function. The verifier private
seed lives only in verifier/independent_acceptance_verifier.py, which is not
copied into the production API image. Venous return signing uses a separate
seed in api/catedralx_feedback.py and must never equal the verifier identity.

Analogía biológica (descriptiva, no normativa):
Anticuerpos y Verificación Criptográfica (Ed25519).

Este módulo es el sistema inmune del cuerpo. No firma nada (la firma ocurre solo en el verificador independiente). Su única
función es validar que la firma Ed25519 de un candidato sea auténtica
y que los datos no hayan sido manipulados en el camino.
"""
from __future__ import annotations

import json
import logging
import os
from typing import Any

from api.validation import is_valid_ed25519_public_key_hex, is_valid_ed25519_signature_hex

try:
    from nacl.exceptions import BadSignatureError
    from nacl.signing import VerifyKey

    NACL_AVAILABLE = True
except ImportError:
    NACL_AVAILABLE = False

logger = logging.getLogger(__name__)

# ÚNICA fuente de verdad. acceptance_store debe importar esto,
# no redefinir su propia lista.
CANONICAL_DECISION_FIELDS = (
    "decision_id",
    "candidate_id",
    "outcome",
    "criteria_checked",
    "reasons",
    "missing_evidence",
    "verifier_id",
    "evidence_digest",
    "decided_at",
    "trace_id",
)

# Compatibilidad interna
_CANONICAL_FIELDS = CANONICAL_DECISION_FIELDS



def create_canonical_payload(decision_record: dict[str, Any]) -> bytes:
    """Serializa de forma estable los campos cubiertos por la firma."""
    canonical = {
        key: decision_record.get(key)
        for key in CANONICAL_DECISION_FIELDS
    }
    return json.dumps(
        canonical,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
        allow_nan=False,
    ).encode("utf-8")


def _require_nacl() -> None:
    if not NACL_AVAILABLE:
        raise RuntimeError(
            "PyNaCl no está instalado; no se puede validar una firma Ed25519."
        )


class VerifierConfigurationError(RuntimeError):
    """Falla de despliegue: clave publica ausente o malformada."""


def _load_public_key() -> VerifyKey:
    public_hex = os.getenv("CHALAMANDRA_VERIFIER_PUBLIC_KEY", "").strip()
    if not is_valid_ed25519_public_key_hex(public_hex):
        raise VerifierConfigurationError(
            "CHALAMANDRA_VERIFIER_PUBLIC_KEY debe contener exactamente "
            "64 caracteres hexadecimales"
        )
    return VerifyKey(bytes.fromhex(public_hex))


def verify_decision(
    decision_record: dict[str, Any],
    signature_hex: str,
) -> bool:
    """Verifica exclusivamente con clave pública; no puede firmar decisiones.

    Nunca lanza por firma inválida: devuelve False.
    Los errores de configuración sí pueden lanzar, porque son fallas de
    despliegue y no una firma mala.
    """
    _require_nacl()

    if not isinstance(decision_record, dict):
        logger.warning("verify_decision: el registro no es un objeto")
        return False

    if not isinstance(signature_hex, str) or not is_valid_ed25519_signature_hex(signature_hex):
        logger.warning("verify_decision: formato de firma inválido")
        return False

    public_key = _load_public_key()
    try:
        signature = bytes.fromhex(signature_hex)
        payload = create_canonical_payload(decision_record)
        public_key.verify(payload, signature)
        return True
    except BadSignatureError:
        logger.info("verify_decision: firma Ed25519 inválida")
        return False
    except TypeError as exc:
        # No se imprime el record completo: puede contener datos de negocio.
        logger.info("verify_decision: verificación fallida: %s", type(exc).__name__)
        return False
    except (ValueError, KeyError) as exc:
        logger.info("verify_decision: payload no canonicalizable: %s", type(exc).__name__)
        return False
