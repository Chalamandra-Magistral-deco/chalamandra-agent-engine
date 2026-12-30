import pytest
from telemetry.vrfb_anolito_hal import MockAnolitoTankHAL
from telemetry.vrfb_semantic import build_semantic_state, SCHEMA_VERSION, SIDE


def test_semantic_normal():
    hal = MockAnolitoTankHAL()
    hal.inject_dopamine(0.1)  # v2=0.9
    s = build_semantic_state(hal, {"status": "normal", "risk_multiplier": 0.9})
    assert s["schema"] == SCHEMA_VERSION
    assert s["side"] == SIDE
    assert s["brake_engaged"] is False
    assert s["energy_drive"] == pytest.approx(0.9)
    assert s["symptoms"] == []


def test_semantic_brake_por_reserva_baja():
    hal = MockAnolitoTankHAL()
    hal.inject_dopamine(0.9)  # v2=0.1
    s = build_semantic_state(hal, {"status": "normal"})
    assert s["brake_engaged"] is True
    assert "reserva_baja" in s["symptoms"]
