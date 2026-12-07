"""
Casos analíticos exactos — cognitive_state.py
Cada test compara contra un valor calculado a mano.
No usa aleatoriedad. Si falla, el código no cumple la fórmula.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from core.cognitive_state import CognitiveController, CognitiveInputs

TOL = 1e-9


def test_risk_stress_cero_uncertainty_cero_energia_plena():
    """risk = (1-0)(1-0)*1 = 1.0 EXACTO"""
    s = CognitiveController().update(CognitiveInputs(stress=0.0, uncertainty=0.0, energy=1.0))
    assert abs(s.risk_multiplier - 1.0) < TOL


def test_risk_mitad_estres_mitad_incertidumbre():
    """risk = (1-0.325)(1-0.300)*1 = 0.675*0.700 = 0.4725 EXACTO"""
    s = CognitiveController().update(CognitiveInputs(stress=0.5, uncertainty=0.5, energy=1.0))
    assert abs(s.risk_multiplier - 0.4725) < TOL


def test_risk_panico_energia_plena():
    """risk = (1-0.65)(1-0.60)*1 = 0.35*0.40 = 0.14 EXACTO"""
    s = CognitiveController().update(CognitiveInputs(stress=1.0, uncertainty=1.0, energy=1.0))
    assert abs(s.risk_multiplier - 0.14) < TOL


def test_risk_panico_media_energia():
    """risk = 0.35*0.40*0.5 = 0.07 EXACTO"""
    s = CognitiveController().update(CognitiveInputs(stress=1.0, uncertainty=1.0, energy=0.5))
    assert abs(s.risk_multiplier - 0.07) < TOL


def test_risk_panico_sin_energia():
    """risk = 0.35*0.40*0.0 = 0.0 EXACTO"""
    s = CognitiveController().update(CognitiveInputs(stress=1.0, uncertainty=1.0, energy=0.0))
    assert abs(s.risk_multiplier) < TOL


def test_learning_rate_caso_base():
    """lr = 0.1 * (0.5 + 0 + 0) * (0.5 + 0.5) = 0.1 * 0.5 * 1.0 = 0.05 EXACTO"""
    s = CognitiveController(base_learning_rate=0.1).update(
        CognitiveInputs(uncertainty=0.0, energy=1.0, prediction=None, actual=None)
    )
    assert abs(s.learning_rate - 0.05) < TOL


def test_exploration_caso_medio():
    """explore = 0.5 * 0.5 * (1-0.5) = 0.125 EXACTO"""
    s = CognitiveController().update(
        CognitiveInputs(curiosity=0.5, uncertainty=0.5, confidence=0.5)
    )
    assert abs(s.exploration - 0.125) < TOL


def test_confidence_ajustada_caso_medio():
    """conf_aj = 0.5 * (1-0.25) * (0.5+0.25) = 0.5 * 0.75 * 0.75 = 0.28125 EXACTO"""
    s = CognitiveController().update(
        CognitiveInputs(confidence=0.5, uncertainty=0.5, memory_reliability=0.5)
    )
    assert abs(s.confidence - 0.28125) < TOL


def test_status_normal():
    """stress<0.75, unc<0.8, energy>0.2 → 'normal' EXACTO"""
    s = CognitiveController().update(
        CognitiveInputs(stress=0.5, uncertainty=0.5, energy=0.5)
    )
    assert s.status == "normal"


def test_status_conservative_por_estres():
    """stress>=0.75 → 'conservative'"""
    s = CognitiveController().update(
        CognitiveInputs(stress=0.75, uncertainty=0.0, energy=1.0)
    )
    assert s.status == "conservative"


def test_status_conservative_por_incertidumbre():
    """unc>=0.8 → 'conservative'"""
    s = CognitiveController().update(
        CognitiveInputs(stress=0.0, uncertainty=0.8, energy=1.0)
    )
    assert s.status == "conservative"


def test_status_conservative_por_energia_baja():
    """energy<=0.2 → 'conservative'"""
    s = CognitiveController().update(
        CognitiveInputs(stress=0.0, uncertainty=0.0, energy=0.2)
    )
    assert s.status == "conservative"
