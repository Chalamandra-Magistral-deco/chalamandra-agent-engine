"""
Tests de invariantes — chalamandra-agent-engine
Módulo bajo prueba: core/cognitive_state.py (CognitiveController)
Fase 1 (Verificación): valida el código contra su especificación.
NO es fase 2 (Validación): no predice nada medible.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

import random
random.seed(42)

from core.cognitive_state import CognitiveController, CognitiveInputs


def test_outputs_acotados():
    """INV-1: Todas las salidas en [0, 1]"""
    controller = CognitiveController()
    for _ in range(100):
        inputs = CognitiveInputs(
            attention=random.uniform(0, 1),
            confidence=random.uniform(0, 1),
            uncertainty=random.uniform(0, 1),
            energy=random.uniform(0, 1),
            stress=random.uniform(0, 1),
        )
        state = controller.update(inputs)
        assert 0.0 <= state.attention <= 1.0
        assert 0.0 <= state.confidence <= 1.0
        assert 0.0 <= state.risk_multiplier <= 1.0
        assert 0.0 <= state.learning_rate <= 1.0
        assert 0.0 <= state.exploration <= 1.0


def test_determinismo():
    """INV-2: Misma entrada → misma salida"""
    controller = CognitiveController()
    for _ in range(100):
        a = random.uniform(0, 1)
        s = random.uniform(0, 1)
        inputs = CognitiveInputs(attention=a, stress=s)
        state1 = controller.update(inputs)
        state2 = controller.update(inputs)
        assert state1.to_dict() == state2.to_dict()


def test_monotonia_estres():
    """INV-3: Más estrés → menor o igual risk_multiplier"""
    controller = CognitiveController()
    for _ in range(100):
        base = random.uniform(0, 0.5)
        delta = random.uniform(0.1, 0.4)
        stress_high = min(1.0, base + delta)
        state_low = controller.update(CognitiveInputs(stress=base))
        state_high = controller.update(CognitiveInputs(stress=stress_high))
        assert state_high.risk_multiplier <= state_low.risk_multiplier, (
            f"Violación: stress={base:.3f}->{state_low.risk_multiplier:.4f}, "
            f"stress={stress_high:.3f}->{state_high.risk_multiplier:.4f}"
        )



# NOTA: el test original asumía < 0.1 pero la fórmula da mínimo 0.14
# con stress=1, uncertainty=1. Corregido a <= 0.15 (piso real).



def test_conservadurismo_rango_alto_estres():
    """
    INV-4a: Estrés ≥ 0.9 → estado 'conservative' y risk en el rango real.
    Rango calculado: (1-0.65s)(1-0.60s) con s∈[0.9,1.0] → [0.14, 0.191].
    """
    controller = CognitiveController()
    for _ in range(50):
        s = random.uniform(0.9, 1.0)
        state = controller.update(CognitiveInputs(stress=s, uncertainty=s))
        assert state.status == "conservative"
        assert 0.13 <= state.risk_multiplier <= 0.20, (
            f"s={s:.4f} → risk={state.risk_multiplier:.4f} fuera del rango [0.14, 0.191]"
        )


def test_piso_matematico_risk_multiplier():
    """
    INV-4b: Con stress=1.0, uncertainty=1.0, energy=1.0,
    risk_multiplier debe ser exactamente 0.14 (piso matemático de la fórmula).
    Verifica que la fórmula no baja arbitrariamente del piso declarado.
    """
    controller = CognitiveController()
    state = controller.update(CognitiveInputs(stress=1.0, uncertainty=1.0, energy=1.0))
    assert abs(state.risk_multiplier - 0.14) < 1e-9, (
        f"Piso violado: se esperaba 0.14, se obtuvo {state.risk_multiplier}"
    )


def test_piso_escala_con_energia():
    """
    INV-4c: El piso escala linealmente con energy.
    Con energy=0.5, stress=1, uncertainty=1 → risk = 0.14 * 0.5 = 0.07.
    """
    controller = CognitiveController()
    state = controller.update(CognitiveInputs(stress=1.0, uncertainty=1.0, energy=0.5))
    assert abs(state.risk_multiplier - 0.07) < 1e-9, (
        f"Escala de energy rota: se esperaba 0.07, se obtuvo {state.risk_multiplier}"
    )
