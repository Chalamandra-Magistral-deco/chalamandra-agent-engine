"""Capa semántica VRFB lado Anolito (Agents = Potencia/Accion)."""
from __future__ import annotations
from typing import Any

from telemetry.vrfb_anolito_hal import VRFBAnolitoHAL

SCHEMA_VERSION = "vrfb_semantic_v1"
SIDE = "anolito_accion"


def build_semantic_state(
    hal: VRFBAnolitoHAL,
    cognitive_state: dict[str, Any] | None = None,
) -> dict[str, Any]:
    t = hal.read()
    cog = cognitive_state or {}

    energy = float(t.soc_anolito)
    status = str(cog.get("status", "unknown"))

    symptoms: list[str] = []
    if t.leak:
        symptoms.append("fuga_anolito")
    if t.temp_C > 45.0:
        symptoms.append("sobretemperatura")
    if energy <= 0.2:
        symptoms.append("reserva_baja")
    if t.perceive_open and t.output_open:
        symptoms.append("cortocircuito_hidraulico")
    if t.contactor == "CHARGE":
        symptoms.append("en_carga")

    brake = (status == "conservative") or (energy <= 0.2)

    return {
        "schema": SCHEMA_VERSION,
        "side": SIDE,
        "potential_V": round(t.potential_V, 4),
        "reserve_reduced_V2": round(t.v2_frac, 4),
        "oxidized_V3": round(t.v3_frac, 4),
        "energy_drive": round(energy, 4),
        "cognitive_status": status,
        "risk_multiplier": cog.get("risk_multiplier"),
        "flow_mL_min": round(t.flow_mL_min, 3),
        "temp_C": round(t.temp_C, 2),
        "perceive_open": t.perceive_open,
        "output_open": t.output_open,
        "contactor": t.contactor,
        "brake_engaged": brake,
        "symptoms": symptoms,
    }
