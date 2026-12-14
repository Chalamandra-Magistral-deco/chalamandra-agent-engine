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
