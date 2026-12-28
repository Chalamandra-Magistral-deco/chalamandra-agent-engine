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

from core.cognitive_state import CognitiveController, CognitiveInputs  # noqa: E402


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


def test_monotonia_estres_dominio_completo():
    """INV-3: El riesgo no aumenta cuando aumenta el estrés."""
    controller = CognitiveController()
    valores = [0.0, 0.1, 0.25, 0.5, 0.75, 0.9, 1.0]

    for uncertainty in valores:
        for energy in valores:
            riesgos = [
                controller.update(
                    CognitiveInputs(
                        stress=stress,
                        uncertainty=uncertainty,
                        energy=energy,
                    )
                ).risk_multiplier
                for stress in valores
            ]
            assert all(
                riesgos[i + 1] <= riesgos[i]
                for i in range(len(riesgos) - 1)
            )


def test_monotonia_incertidumbre():
    """INV-5: El riesgo no aumenta cuando aumenta la incertidumbre."""
    controller = CognitiveController()
    valores = [0.0, 0.1, 0.25, 0.5, 0.75, 0.9, 1.0]

    for stress in valores:
        for energy in valores:
            riesgos = [
                controller.update(
                    CognitiveInputs(
                        stress=stress,
                        uncertainty=uncertainty,
                        energy=energy,
                    )
                ).risk_multiplier
                for uncertainty in valores
            ]
            assert all(
                riesgos[i + 1] <= riesgos[i]
                for i in range(len(riesgos) - 1)
            )


def test_monotonia_energia():
    """INV-6: El riesgo no disminuye cuando aumenta la energía."""
    controller = CognitiveController()
    valores = [0.0, 0.1, 0.25, 0.5, 0.75, 0.9, 1.0]

    for stress in valores:
        for uncertainty in valores:
            riesgos = [
                controller.update(
                    CognitiveInputs(
                        stress=stress,
                        uncertainty=uncertainty,
                        energy=energy,
                    )
                ).risk_multiplier
                for energy in valores
            ]
            assert all(
                riesgos[i + 1] >= riesgos[i]
                for i in range(len(riesgos) - 1)
            )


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
