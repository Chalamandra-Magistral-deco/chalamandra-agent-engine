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
