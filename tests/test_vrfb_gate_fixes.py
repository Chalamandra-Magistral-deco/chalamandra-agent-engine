"""Tests para los fixes de la auditoría: #8 crash, #1 fail-closed, #6 hormonal."""
import pytest

from core import worker_loop
from core.cognitive_state import CognitiveInputs, CognitiveController
from telemetry.vrfb_anolito_hal import MockAnolitoTankHAL


# ─── Fix #8: mark_task_completed con status válido ───
def test_blocked_status_is_valid_for_mark_task_completed(tmp_path, monkeypatch):
    """'blocked' debe estar en {candidate, blocked, failed}."""
    from api import task_bus
    db = tmp_path / "tasks.db"
    monkeypatch.setattr(task_bus, "_db_path", lambda: db)
    task_bus.init_db()

    task_id = task_bus.enqueue_task({"objective": "test blocked"})
    claimed = task_bus.get_next_task(lease_seconds=120)
    assert claimed is not None
    assert claimed["attempt_count"] == 1

    ok = task_bus.mark_task_completed(
        task_id,
        {"status": "blocked", "reason": "vrfb_anolito_low_energy"},
        None,
        lease_token=claimed["lease_token"],
    )
    assert ok is True
    row = task_bus.get_task_status(task_id)
    assert row["status"] == "blocked"
    assert row["lease_token"] is None


def test_deferred_status_is_rejected(tmp_path, monkeypatch):
    """Documenta el bug original: 'deferred' lanza ValueError."""
    from api import task_bus
    db = tmp_path / "tasks.db"
    monkeypatch.setattr(task_bus, "_db_path", lambda: db)
    task_bus.init_db()

    task_id = task_bus.enqueue_task({"objective": "test rejected"})
    claimed = task_bus.get_next_task(lease_seconds=120)

    with pytest.raises(ValueError, match="candidate status must be"):
        task_bus.mark_task_completed(
            task_id,
            {"status": "deferred", "reason": "old bug"},
            None,
            lease_token=claimed["lease_token"],
        )


# ─── Fix #1: fail-closed cuando HAL configurado pero eval falla ───
def test_gate_fail_closed_when_hal_configured_but_eval_raises(monkeypatch):
    """Si HAL existe pero la evaluación explota → block (fail-closed)."""
    monkeypatch.setenv("CHALAMANDRA_VRFB_HAL", "mock")
    monkeypatch.setenv("CHALAMANDRA_VRFB_GATE", "1")
    worker_loop._vrfb_anolito_hal = None

    # Monkeypatch energy_from_anolito para forzar excepción
    import telemetry.vrfb_anolito_hal as hal_mod
    original = hal_mod.energy_from_anolito

    def boom(*a, **k):
        raise RuntimeError("simulated HAL failure")

    monkeypatch.setattr(hal_mod, "energy_from_anolito", boom)

    state, should_block = worker_loop._evaluate_anolito_gate(task=None)
    assert state is None
    assert should_block is True  # fail-closed

    # Restaurar (por seguridad)
    monkeypatch.setattr(hal_mod, "energy_from_anolito", original)


def test_gate_no_block_when_hal_not_configured(monkeypatch):
    """Sin HAL configurado → gate off, no block. No es error."""
    monkeypatch.delenv("CHALAMANDRA_VRFB_HAL", raising=False)
    monkeypatch.delenv("CHALAMANDRA_VRFB_GATE", raising=False)
    worker_loop._vrfb_anolito_hal = None

    state, should_block = worker_loop._evaluate_anolito_gate(task=None)
    assert state is None
    assert should_block is False


# ─── Fix #6: from_hormones ───
def test_from_hormones_high_energy():
    h = {
        "concentracion": {
            "dopamina_D": 0.9, "glutamato_E": 0.8,
            "cortisol_C": 0.2, "gaba_G": 0.3,
            "noradrenalina_N": 0.7, "serotonina_S": 0.6,
            "acetilcolina_A": 0.5,
        }
    }
    inp = CognitiveInputs.from_hormones(h)
    assert inp.energy > 0.8
    assert inp.stress < 0.4
    st = CognitiveController().update(inp)
    assert st.status == "normal"


def test_from_hormones_high_stress_blocks():
    h = {
        "concentracion": {
            "dopamina_D": 0.4, "glutamato_E": 0.5,
            "cortisol_C": 0.9, "gaba_G": 0.8,
            "noradrenalina_N": 0.3, "serotonina_S": 0.3,
            "acetilcolina_A": 0.4,
        }
    }
    inp = CognitiveInputs.from_hormones(h)
    assert inp.stress > 0.8
    st = CognitiveController().update(inp)
    assert st.status == "conservative"
    assert st.risk_multiplier < 0.4


def test_from_hormones_handles_bad_input_gracefully():
    assert CognitiveInputs.from_hormones(None) == CognitiveInputs()
    assert CognitiveInputs.from_hormones({}) == CognitiveInputs()
    assert CognitiveInputs.from_hormones("not a dict") == CognitiveInputs()
    # Valores no numéricos caen a defaults
    inp = CognitiveInputs.from_hormones({"concentracion": {"dopamina_D": "nan"}})
    assert inp.energy == pytest.approx(0.5, abs=0.1)


def test_gate_uses_payload_hormones_when_present(monkeypatch):
    """Con payload.hormones de estrés alto, gate bloquea aunque energy local sea alto."""
    monkeypatch.setenv("CHALAMANDRA_VRFB_HAL", "mock")
    monkeypatch.setenv("CHALAMANDRA_VRFB_GATE", "1")
    worker_loop._vrfb_anolito_hal = None

    # Anolito local en equilibrio (v2=0.5 → energy=0.5, no block por sí solo)
    hal = worker_loop._get_anolito_hal()
    hal.inject_dopamine(0.5)  # v2=0.5, energy=0.5

    task = {
        "task_id": "t-hormonal",
        "payload": {
            "hormones": {
                "concentracion": {
                    "dopamina_D": 0.4, "glutamato_E": 0.5,
                    "cortisol_C": 0.9, "gaba_G": 0.8,  # stress muy alto
                    "noradrenalina_N": 0.3, "serotonina_S": 0.3,
                    "acetilcolina_A": 0.4,
                }
            }
        },
    }
    state, should_block = worker_loop._evaluate_anolito_gate(task=task)
    assert state is not None
    assert should_block is True
    assert state["status"] == "conservative"


# ─── Fix #4: potential_V usa 1 electrón ───
def test_potential_V_uses_one_electron():
    hal = MockAnolitoTankHAL()
    hal.inject_dopamine(0.5)  # v2=0.5, v3=0.5 → ln(1)=0
    t = hal.read()
    assert t.potential_V == pytest.approx(0.0, abs=1e-6)

    # Con v3 > 0.5, potencial positivo
    hal.inject_dopamine(0.9)  # v3=0.9 → ln(9) > 0
    t = hal.read()
    assert t.potential_V > 0.0
    # V = (R·T/F)·ln(9) ≈ 0.0257·2.197 ≈ 0.0565
    assert t.potential_V == pytest.approx(0.0565, abs=0.001)
