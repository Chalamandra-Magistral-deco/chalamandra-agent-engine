import math

from api.task_contracts import (
    CATEDRALX_OPPORTUNITY_EVALUATION,
    validate_task_contract,
)


def payload_valido():
    return {
        "opportunity_id": "opp-001",
        "name": "Oportunidad de prueba",
        "category": "digital",
        "income_model": "active",
        "currency": "MXN",
        "horizon_months": 12,
        "capital_required": 1000,
        "available_capital": 2000,
        "evidence": [{
            "evidence_id": "ev-001",
            "source": "test_fixture",
            "digest": "a" * 64,
            "observed_at": "2026-12-07T12:00:00Z",
        }],
        "revenue": [{
            "amount": 500,
            "frequency": "monthly",
            "evidence_id": "ev-001",
        }],
        "costs": [{
            "amount": 100,
            "frequency": "monthly",
            "evidence_id": "ev-001",
        }],
        "assumptions": ["Supuesto de prueba"],
        "scenarios": [
            {
                "name": "conservative",
                "revenue_multiplier": 0.7,
                "cost_multiplier": 1.2,
            },
            {
                "name": "base",
                "revenue_multiplier": 1.0,
                "cost_multiplier": 1.0,
            },
            {
                "name": "optimistic",
                "revenue_multiplier": 1.2,
                "cost_multiplier": 0.9,
            },
        ],
        "trace_id": "b" * 32,
    }


def validar(payload):
    return validate_task_contract(
        CATEDRALX_OPPORTUNITY_EVALUATION,
        payload,
    )


def test_payload_valido():
    """INV-1: El contrato acepta una oportunidad válida."""
    assert validar(payload_valido()) is None


def test_tres_escenarios_exactos():
    """INV-2: Se requieren exactamente tres escenarios."""
    for cantidad in (2, 4):
        payload = payload_valido()
        payload["scenarios"] = payload["scenarios"][:3]
        if cantidad == 2:
            payload["scenarios"].pop()
        else:
            payload["scenarios"].append({
                "name": "extra",
                "revenue_multiplier": 1.1,
                "cost_multiplier": 1.0,
            })

        assert validar(payload) == "opportunity_requires_three_scenarios"


def test_nombres_y_duplicados():
    """INV-3: Los nombres deben ser válidos y únicos."""
    payload = payload_valido()
    payload["scenarios"][0]["name"] = "pesimista"
    assert validar(payload) == "opportunity_scenario_name_invalid"

    payload = payload_valido()
    payload["scenarios"][1]["name"] = "conservative"
    assert validar(payload) == "opportunity_scenario_duplicate"


def test_multiplicadores_positivos_y_finitos():
    """INV-4: Los multiplicadores deben ser finitos y mayores que cero."""
    casos = [
        ("revenue_multiplier", 0.0,
         "opportunity_revenue_multiplier_invalid"),
        ("cost_multiplier", -0.5,
         "opportunity_cost_multiplier_invalid"),
        ("revenue_multiplier", math.inf,
         "opportunity_revenue_multiplier_invalid"),
    ]

    for campo, valor, esperado in casos:
        payload = payload_valido()
        payload["scenarios"][0][campo] = valor
        assert validar(payload) == esperado


def test_orden_de_escenarios_no_importa():
    """INV-5: El orden no altera la validez del contrato."""
    payload = payload_valido()
    payload["scenarios"].reverse()
    assert validar(payload) is None
