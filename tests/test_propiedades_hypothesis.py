"""
Pruebas basadas en propiedades para core.cognitive_state.

Propiedades examinadas:
- Monotonía no creciente del multiplicador respecto al estrés.
- Idempotencia de _unit.
- Energía cero implica multiplicador de riesgo cero.
- Multiplicador de riesgo dentro del intervalo [0, 1].

Hypothesis explora casos generados; no constituye una demostración
matemática universal.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import pytest
pytest.importorskip("hypothesis")
from hypothesis import given, strategies as st, settings, assume

from core.cognitive_state import CognitiveController, CognitiveInputs, _unit


# ==================================================
# MONOTONÍA: stress ↑ ⇒ risk ↓ (para TODO par s1 ≤ s2)
# ==================================================
@given(
    s1=st.floats(min_value=0.0, max_value=1.0, allow_nan=False, allow_infinity=False),
    s2=st.floats(min_value=0.0, max_value=1.0, allow_nan=False, allow_infinity=False),
    u=st.floats(min_value=0.0, max_value=1.0, allow_nan=False, allow_infinity=False),
)
@settings(max_examples=500, deadline=None)
def test_monotonia_no_creciente_risk(s1, s2, u):
    """Si s1 ≤ s2 entonces risk(s1) ≥ risk(s2)."""
    assume(s1 <= s2)
    c = CognitiveController()
    r1 = c.update(CognitiveInputs(stress=s1, uncertainty=u, energy=1.0)).risk_multiplier
    r2 = c.update(CognitiveInputs(stress=s2, uncertainty=u, energy=1.0)).risk_multiplier
    assert r1 >= r2 - 1e-12, f"Violación: s1={s1:.6f}, s2={s2:.6f}, r1={r1:.6f}, r2={r2:.6f}"


# ==================================================
# IDEMPOTENCIA: _unit(_unit(x)) = _unit(x)
# ==================================================
@given(
    x=st.floats(min_value=-10.0, max_value=10.0, allow_nan=False, allow_infinity=False)
)
@settings(max_examples=500, deadline=None)
def test_idempotencia_unit(x):
    """Aplicar _unit dos veces = aplicarla una vez."""
    y1 = _unit("test", x)
    y2 = _unit("test", y1)
    assert abs(y1 - y2) < 1e-15, f"Idempotencia falla: _unit({x})={y1}, _unit({y1})={y2}"


# ==================================================
# CONSERVACIÓN: energy = 0 ⇒ risk_multiplier = 0
# ==================================================
@given(
    s=st.floats(min_value=0.0, max_value=1.0, allow_nan=False, allow_infinity=False),
    u=st.floats(min_value=0.0, max_value=1.0, allow_nan=False, allow_infinity=False),
)
@settings(max_examples=200, deadline=None)
def test_energy_cero_anula_riesgo(s, u):
    """Sin energía, el sistema no asume riesgo."""
    c = CognitiveController()
    r = c.update(CognitiveInputs(stress=s, uncertainty=u, energy=0.0)).risk_multiplier
    assert abs(r) < 1e-12, f"Energía=0 pero risk_multiplier={r}"


# ==================================================
# RANGO: risk_multiplier siempre en [0, 1]
# ==================================================
@given(
    s=st.floats(min_value=0.0, max_value=1.0, allow_nan=False, allow_infinity=False),
    u=st.floats(min_value=0.0, max_value=1.0, allow_nan=False, allow_infinity=False),
    e=st.floats(min_value=0.0, max_value=1.0, allow_nan=False, allow_infinity=False),
)
@settings(max_examples=300, deadline=None)
def test_risk_en_rango_cero_uno(s, u, e):
    """El multiplicador de riesgo nunca sale de [0, 1]."""
    c = CognitiveController()
    r = c.update(CognitiveInputs(stress=s, uncertainty=u, energy=e)).risk_multiplier
    assert 0.0 - 1e-12 <= r <= 1.0 + 1e-12, f"Riesgo fuera de rango: {r}"
