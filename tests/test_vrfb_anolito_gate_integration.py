import os
import pytest

from core import worker_loop


def test_gate_off_by_default(monkeypatch):
    monkeypatch.delenv("CHALAMANDRA_VRFB_HAL", raising=False)
    monkeypatch.delenv("CHALAMANDRA_VRFB_GATE", raising=False)
    state, block = worker_loop._evaluate_anolito_gate()
    assert state is None
    assert block is False


def test_gate_with_mock_but_not_enabled_does_not_block(monkeypatch):
    monkeypatch.setenv("CHALAMANDRA_VRFB_HAL", "mock")
    monkeypatch.delenv("CHALAMANDRA_VRFB_GATE", raising=False)
    worker_loop._vrfb_anolito_hal = None  # reset
    state, block = worker_loop._evaluate_anolito_gate()
    assert state is not None
    assert block is False
    assert "status" in state


def test_gate_blocks_when_energy_low(monkeypatch):
    monkeypatch.setenv("CHALAMANDRA_VRFB_HAL", "mock")
    monkeypatch.setenv("CHALAMANDRA_VRFB_GATE", "1")
    worker_loop._vrfb_anolito_hal = None  # reset

    # Forzar energia baja en el HAL: v2_frac <= 0.2 -> status conservative
    hal = worker_loop._get_anolito_hal()
    hal.inject_dopamine(0.9)  # v3=0.9, v2=0.1 => energy=0.1

    state, block = worker_loop._evaluate_anolito_gate()
    assert state is not None
    assert block is True
    assert state["status"] == "conservative"


def test_gate_allows_when_energy_high(monkeypatch):
    monkeypatch.setenv("CHALAMANDRA_VRFB_HAL", "mock")
    monkeypatch.setenv("CHALAMANDRA_VRFB_GATE", "1")
    worker_loop._vrfb_anolito_hal = None

    hal = worker_loop._get_anolito_hal()
    hal.inject_dopamine(0.1)  # v3=0.1, v2=0.9 => energy=0.9

    state, block = worker_loop._evaluate_anolito_gate()
    assert state is not None
    assert block is False
    assert state["status"] == "normal"
