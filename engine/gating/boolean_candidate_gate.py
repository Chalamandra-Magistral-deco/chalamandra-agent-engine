"""
Boolean Candidate Gate.

Evaluador discreto puro sobre un espacio finito x ∈ {0,1}^n.
NO autoriza, NO ejecuta, NO reemplaza guards, HMAC ni Φ.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from itertools import product
from typing import Any, Callable

EVALUATOR = "boolean_candidate_gate"
VERSION = "1.0.0"


@dataclass(frozen=True)
class RestriccionDura:
    nombre: str
    descripcion: str
    viola: Callable[[dict[str, int]], bool]


@dataclass(frozen=True)
class PesosHamiltoniano:
    version: str
    acciones: tuple[str, ...]
    h: dict[str, float]
    J: dict[tuple[str, str], float]
    lambda_dura: float = 1_000_000.0
    delta_min: float = 0.05

    def __post_init__(self) -> None:
        if not self.acciones:
            raise ValueError("acciones no puede estar vacío")
        for a in self.acciones:
            if a not in self.h:
                raise ValueError(f"falta h para {a}")
        if self.lambda_dura < 0:
            raise ValueError("lambda_dura no puede ser negativo")
        if self.delta_min < 0:
            raise ValueError("delta_min no puede ser negativo")


def _par(a: str, b: str) -> tuple[str, str]:
    return (a, b) if a < b else (b, a)


def _violaciones(
    x: dict[str, int],
    restricciones: list[RestriccionDura],
) -> list[str]:
    out: list[str] = []
    for r in restricciones:
        try:
            if bool(r.viola(x)):
                out.append(r.nombre)
        except Exception:
            # Fail-closed: una restricción que no se evalúa cuenta como violación.
            out.append(f"{r.nombre}:eval_error")
    return out


def energia(
    x: dict[str, int],
    pesos: PesosHamiltoniano,
    restricciones: list[RestriccionDura],
) -> tuple[float, list[str]]:
    e = 0.0

    for i, a in enumerate(pesos.acciones):
        if x.get(a, 0) == 1:
            e += pesos.h[a]

    for i in range(len(pesos.acciones)):
        for j in range(i + 1, len(pesos.acciones)):
            a = pesos.acciones[i]
            b = pesos.acciones[j]
            if x.get(a, 0) == 1 and x.get(b, 0) == 1:
                e += pesos.J.get(_par(a, b), 0.0)

    viol = _violaciones(x, restricciones)
    if viol:
        e += pesos.lambda_dura

    return round(e, 9), viol


def boolean_candidate_gate(
    pesos: PesosHamiltoniano,
    restricciones: list[RestriccionDura] | None = None,
    candidatos_permitidos: list[dict[str, int]] | None = None,
    permitir_reposo: bool = True,
) -> dict[str, Any]:
    """
    Enumera exactamente 2^n.

    Salida:
      OK     → hay un mínimo estable
      HOLD   → empate o brecha energética pequeña
      REJECT → todas las combinaciones violan restricciones duras
      BLOCK  → configuración inválida
    """
    restricciones = restricciones or []

    if len(pesos.acciones) > 12:
        return {
            "status": "BLOCK",
            "selected": None,
            "ranked": [],
            "violaciones": ["n_demasiado_grande"],
            "evaluator": EVALUATOR,
            "evaluator_version": VERSION,
            "authority": "none",
            "may_execute": False,
        }

    resultados: list[dict[str, Any]] = []

    for bits in product((0, 1), repeat=len(pesos.acciones)):
        x = dict(zip(pesos.acciones, bits))
        e, viol = energia(x, pesos, restricciones)
        resultados.append({
            "x": x,
            "E": e,
            "violaciones": viol,
        })

    resultados.sort(key=lambda r: (r["E"], tuple(sorted(r["x"].items()))))

    reposo = dict.fromkeys(pesos.acciones, 0)
    e_reposo, _ = energia(reposo, pesos, restricciones)

    if candidatos_permitidos is not None:
        permitidos = [dict(x) for x in candidatos_permitidos]
        conjunto_permitido = {
            tuple(sorted(x.items())) for x in permitidos
        }
        resultados = [
            r for r in resultados
            if tuple(sorted(r["x"].items())) in conjunto_permitido
        ]

    if not permitir_reposo:
        resultados = [
            r for r in resultados
            if any(v == 1 for v in r["x"].values())
        ]

    validos = [r for r in resultados if not r["violaciones"]]

    if not validos:
        return {
            "status": "REJECT",
            "selected": None,
            "ranked": resultados,
            "violaciones": sorted({v for r in resultados for v in r["violaciones"]}),
            "evaluator": EVALUATOR,
            "evaluator_version": VERSION,
            "authority": "none",
            "may_execute": False,
            "E_reposo": e_reposo,
        }

    primero = validos[0]
    segundo = validos[1] if len(validos) > 1 else None
    delta = None if segundo is None else round(segundo["E"] - primero["E"], 9)

    if segundo is not None and abs(segundo["E"] - primero["E"]) < 1e-12:
        return {
            "status": "HOLD",
            "selected": None,
            "ranked": resultados,
            "violaciones": ["degeneracion"],
            "E_min": primero["E"],
            "delta_energia": 0.0,
            "evaluator": EVALUATOR,
            "evaluator_version": VERSION,
            "authority": "none",
            "may_execute": False,
        }

    if delta is not None and delta < pesos.delta_min:
        return {
            "status": "HOLD",
            "selected": None,
            "ranked": resultados,
            "violaciones": ["brecha_energetica_fragil"],
            "E_min": primero["E"],
            "delta_energia": delta,
            "evaluator": EVALUATOR,
            "evaluator_version": VERSION,
            "authority": "none",
            "may_execute": False,
            "E_reposo": e_reposo,
        }

    return {
        "status": "OK",
        "selected": primero["x"],
        "ranked": resultados,
        "violaciones": [],
        "E_min": primero["E"],
        "delta_energia": delta,
        "evaluator": EVALUATOR,
        "evaluator_version": VERSION,
        "authority": "none",
        "may_execute": False,
        "E_reposo": e_reposo,
    }
