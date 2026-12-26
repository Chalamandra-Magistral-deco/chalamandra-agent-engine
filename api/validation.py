"""Validación única de identificadores."""
from __future__ import annotations

import re

_TRACE_ID_RE = re.compile(r"^[0-9a-f]{32}$")
_DECISION_ID_RE = re.compile(r"^[0-9a-fA-F-]{8,64}$")

def is_valid_trace_id(value) -> bool:
    return (
        isinstance(value, str)
        and _TRACE_ID_RE.fullmatch(value) is not None
        and value != "0" * 32
    )

def is_valid_decision_id(value) -> bool:
    return isinstance(value, str) and _DECISION_ID_RE.fullmatch(value) is not None

_SHA256_HEX_RE = re.compile(r"^[0-9a-f]{64}$")

def is_valid_sha256_hex(value) -> bool:
    return isinstance(value, str) and _SHA256_HEX_RE.fullmatch(value) is not None

def is_valid_evaluation_hash(value) -> bool:
    return is_valid_sha256_hex(value)

def is_valid_contract_hash(value) -> bool:
    return is_valid_sha256_hex(value)

def is_valid_cycle_digest(value) -> bool:
    return is_valid_sha256_hex(value)

def is_valid_evidence_digest(value) -> bool:
    return is_valid_sha256_hex(value)

def is_valid_opportunity_digest(value) -> bool:
    return is_valid_sha256_hex(value)

_RESULT_ID_RE = re.compile(r"^[0-9a-f]{32}$")

def is_valid_result_id(value) -> bool:
    # Identidad del resultado, no correlacion. Permite 0*32 como hoy; distinto de trace_id que lo rechaza.
    return isinstance(value, str) and _RESULT_ID_RE.fullmatch(value) is not None

_ED25519_PUBLIC_KEY_RE = re.compile(r"^[0-9a-fA-F]{64}$")
_ED25519_SIGNATURE_RE = re.compile(r"^[0-9a-fA-F]{128}$")
_HMAC_KEY_RE = re.compile(r"^[0-9a-fA-F]{64}$")

def is_valid_ed25519_public_key_hex(value) -> bool:
    # Llave publica Ed25519, 32 bytes. No es SHA-256 ni llave HMAC aunque comparta largo.
    return isinstance(value, str) and _ED25519_PUBLIC_KEY_RE.fullmatch(value) is not None

def is_valid_ed25519_signature_hex(value) -> bool:
    # Firma Ed25519, 64 bytes. Misma en decision y en attestation.
    return isinstance(value, str) and _ED25519_SIGNATURE_RE.fullmatch(value) is not None

def is_valid_hmac_key_hex(value) -> bool:
    # Llave simetrica HMAC-SHA256, 32 bytes hex. No es llave publica Ed25519.
    return isinstance(value, str) and _HMAC_KEY_RE.fullmatch(value) is not None
