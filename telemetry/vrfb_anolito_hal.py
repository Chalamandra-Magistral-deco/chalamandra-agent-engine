"""HAL del Tanque de Anolito VRFB en Agents (Polo Positivo de Potencia/Accion).

Simetria con CatedralX OPTIMIZE/homeostasis.py -> BateriaVanadioReal (Catolito/Reserva).

Anolito = V2+/V3+ (V2 reducido, V3 oxidado). La oxidacion V2+ -> V3+ + e-
libera electrones: es el impulso de ejecucion de tareas (dopamina/accion).
Este HAL es un mock de tanque; no altera el contrato de CognitiveController.
"""
from __future__ import annotations

import time as _time
from dataclasses import dataclass, asdict
from math import isfinite, log
from typing import Literal, Protocol, runtime_checkable

F = 96485.33212
R = 8.314462618
T_REF = 298.15
E0_CELL = 1.26
H_PLUS = 3.0

ContactorState = Literal["OFF", "CHARGE", "DISCHARGE"]


@dataclass
class AnolitoTelemetry:
    timestamp: float
    v2_frac: float
    v3_frac: float
    level_mL: float
    temp_C: float
    flow_mL_min: float
    pump_pwm: float
    perceive_open: bool
    output_open: bool
    contactor: ContactorState = "OFF"
    leak: bool = False
    delta_p_kPa: float = 0.0

    @property
    def soc_anolito(self) -> float:
        return max(0.0, min(1.0, self.v2_frac))

    @property
    def potential_V(self) -> float:
        """Nernst semicelda V3+ + e- -> V2+ (1 electrón, sin dependencia de H+).

        E = E° + (R·T/F)·ln(a_V3+/a_V2+)

        El modelo previo tenía coeficiente 2.0 (incorrecto: son 2 e-, no 1) y
        añadía un término de H+ que corresponde al cátodo VO2+/VO2+, no al ánodo.
        Fix cosmético — solo afecta al mock; Nernst real de CatedralX está aparte.
        """
        soc = max(1e-4, min(1.0 - 1e-4, self.v3_frac))
        return R * T_REF / F * log(soc / (1.0 - soc))

    def to_dict(self) -> dict:
        d = asdict(self)
        d["soc_anolito"] = self.soc_anolito
        d["potential_V"] = self.potential_V
        return d


@dataclass
class AnolitoCommand:
    timestamp: float
    pump_pwm: float
    perceive_open: bool = False
    output_open: bool = False
    contactor: ContactorState = "OFF"
    emergency_isolate: bool = False

    def validate(self) -> None:
        if self.perceive_open and self.output_open:
            raise ValueError(
                "Invariante violada: PERCEIVE y salida abiertas simultaneamente "
                "(cortocircuito hidraulico lado anolito)"
            )
        if self.contactor not in ("OFF", "CHARGE", "DISCHARGE"):
            raise ValueError("contactor invalido")
        if not (0.0 <= self.pump_pwm <= 100.0):
            raise ValueError("PWM fuera de rango [0,100]")


@runtime_checkable
class VRFBAnolitoHAL(Protocol):
    def read(self) -> AnolitoTelemetry: ...
    def apply(self, cmd: AnolitoCommand) -> None: ...
    def emergency_stop(self) -> None: ...


class MockAnolitoTankHAL:
    """Simulador del tanque Anolito V2+/V3+ (1 L) para pruebas."""

    def __init__(self, volume_mL: float = 1000.0, q_max_mL_min: float = 120.0):
        self.volume_mL = volume_mL
        self.q_max = q_max_mL_min
        self.v2_frac = 0.5
        self.v3_frac = 0.5
        self.level_mL = 500.0
        self.temp_C = 25.0
        self.flow_mL_min = 0.0
        self.pump_pwm = 0.0
        self.perceive_open = False
        self.output_open = False
        self.contactor: ContactorState = "OFF"
        self.leak = False

    def read(self) -> AnolitoTelemetry:
        return AnolitoTelemetry(
            timestamp=0.0,
            v2_frac=self.v2_frac,
            v3_frac=self.v3_frac,
            level_mL=self.level_mL,
            temp_C=self.temp_C,
            flow_mL_min=self.flow_mL_min,
            pump_pwm=self.pump_pwm,
            perceive_open=self.perceive_open,
            output_open=self.output_open,
            contactor=self.contactor,
            leak=self.leak,
        )

    def apply(self, cmd: AnolitoCommand) -> None:
        cmd.validate()
        if cmd.emergency_isolate:
            self.pump_pwm = 0.0
            self.flow_mL_min = 0.0
            self.perceive_open = False
            self.output_open = False
            self.contactor = "OFF"
            return
        self.pump_pwm = cmd.pump_pwm
        self.flow_mL_min = (self.pump_pwm / 100.0) * self.q_max if cmd.perceive_open else 0.0
        self.perceive_open = cmd.perceive_open
        self.output_open = cmd.output_open
        self.contactor = cmd.contactor

    def emergency_stop(self) -> None:
        self.apply(AnolitoCommand(0.0, 0.0, emergency_isolate=True))

    def inject_dopamine(self, dopamine: float) -> None:
        d = float(dopamine)
        if not isfinite(d):
            raise ValueError("dopamina no finita")
        d = max(0.0, min(1.0, d))
        self.v3_frac = d
        self.v2_frac = 1.0 - d


def energy_from_anolito(hal: VRFBAnolitoHAL) -> float:
    """Deriva el campo `energy` de CognitiveInputs desde el tanque Anolito."""
    return hal.read().soc_anolito


def effective_flow_mL_min(flow_anolito: float, flow_catolito: float) -> float:
    """La rama menor limita la reaccion (doble asiento sincronizado)."""
    return min(flow_anolito, flow_catolito)

# --- estado_anolito (delega al HAL real) ---
# Singleton lazy: MockAnolitoTankHAL por defecto si no hay hardware real.
_HAL_SINGLETON = None


def _get_hal():
    global _HAL_SINGLETON
    if _HAL_SINGLETON is None:
        _HAL_SINGLETON = MockAnolitoTankHAL()
    return _HAL_SINGLETON


def estado_anolito() -> dict:
    """Lee estado del anolito V2+/V3+ desde el HAL.

    Devuelve un dict compatible con:
      - campos canónicos del HAL: v2_frac, v3_frac, soc_anolito, potential_V,
        level_mL, temp_C, flow_mL_min, contactor, leak, delta_p_kPa
      - alias legacy que consumidores previos esperaban: potencia_disponible,
        carga_actual, temperatura_c, presion_kpa (alias de delta_p_kPa diferencial, no absoluta), valvula_abierta, especies, ts
    """
    hal = _get_hal()
    t = hal.read()
    return {
        # canónicos HAL
        "v2_frac": t.v2_frac,
        "v3_frac": t.v3_frac,
        "soc_anolito": t.soc_anolito,
        "potential_V": t.potential_V,
        "level_mL": t.level_mL,
        "temp_C": t.temp_C,
        "flow_mL_min": t.flow_mL_min,
        "contactor": t.contactor,
        "leak": t.leak,
        "delta_p_kPa": t.delta_p_kPa,
        # alias legacy (endpoint /v1/anolito sigue funcionando)
        "potencia_disponible": t.soc_anolito,
        "carga_actual": t.soc_anolito,
        "temperatura_c": t.temp_C,
        "presion_kpa": t.delta_p_kPa,
        "valvula_abierta": bool(t.output_open),
        "especies": {"V2+": t.v2_frac, "V3+": t.v3_frac},
        "ts": _time.time(),
    }
