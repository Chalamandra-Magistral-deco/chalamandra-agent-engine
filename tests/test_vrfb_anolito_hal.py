from types import SimpleNamespace

import pytest

import telemetry.vrfb_anolito_hal as hal_module

from telemetry.vrfb_anolito_hal import (
    AnolitoCommand,
    MockAnolitoTankHAL,
    effective_flow_mL_min,
    energy_from_anolito,
)


def test_mock_anolito_inicia_equilibrado():
    hal = MockAnolitoTankHAL()
    t = hal.read()
    assert t.v2_frac == 0.5
    assert t.v3_frac == 0.5
    assert t.soc_anolito == pytest.approx(0.5)
    assert t.flow_mL_min == 0.0


def test_inject_dopamine_oxida_anolito():
    hal = MockAnolitoTankHAL()
    hal.inject_dopamine(0.8)
    t = hal.read()
    assert t.v3_frac == pytest.approx(0.8)
    assert t.v2_frac == pytest.approx(0.2)
    assert energy_from_anolito(hal) == pytest.approx(0.2)


@pytest.mark.parametrize("bad", [float("nan"), float("inf"), float("-inf")])
def test_inject_dopamine_no_finita_no_muta(bad):
    hal = MockAnolitoTankHAL()
    hal.inject_dopamine(0.8)
    before = (hal.v2_frac, hal.v3_frac)
    with pytest.raises(ValueError, match="no finita"):
        hal.inject_dopamine(bad)
    assert (hal.v2_frac, hal.v3_frac) == before


def test_perceive_abre_flujo():
    hal = MockAnolitoTankHAL()
    hal.apply(AnolitoCommand(0.0, 50.0, perceive_open=True))
    t = hal.read()
    assert t.flow_mL_min > 0
    assert t.perceive_open is True


def test_perceive_y_salida_no_simultaneas():
    with pytest.raises(ValueError, match="cortocircuito"):
        AnolitoCommand(0.0, 50.0, perceive_open=True, output_open=True).validate()


def test_emergency_stop_aisla():
    hal = MockAnolitoTankHAL()
    hal.apply(AnolitoCommand(0.0, 50.0, perceive_open=True))
    hal.emergency_stop()
    t = hal.read()
    assert t.flow_mL_min == 0.0
    assert t.contactor == "OFF"


def test_flujo_efectivo_rama_menor():
    assert effective_flow_mL_min(50.0, 40.0) == 40.0
    assert effective_flow_mL_min(30.0, 80.0) == 30.0


def test_estado_anolito_presion_kpa_es_delta_sin_inventar_absoluta(monkeypatch):
    telemetry = SimpleNamespace(
        v2_frac=0.5,
        v3_frac=0.5,
        soc_anolito=0.5,
        potential_V=0.0,
        level_mL=100.0,
        temp_C=25.0,
        flow_mL_min=0.0,
        contactor="OFF",
        leak=False,
        delta_p_kPa=0.0,
        output_open=False,
    )
    monkeypatch.setattr(
        hal_module,
        "_HAL_SINGLETON",
        SimpleNamespace(read=lambda: telemetry),
    )

    state = hal_module.estado_anolito()
    assert state["delta_p_kPa"] == 0.0
    assert state["presion_kpa"] == 0.0

    telemetry.delta_p_kPa = 2.5
    state = hal_module.estado_anolito()
    assert state["presion_kpa"] == 2.5
