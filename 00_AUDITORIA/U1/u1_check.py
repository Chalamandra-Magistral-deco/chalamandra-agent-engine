#!/usr/bin/env python3
import json
from pathlib import Path

inv = Path("U1_INVENTARIO_BASE.md")
text = inv.read_text(encoding="utf-8")

rows = []
for line in text.splitlines():
    line = line.strip()
    if not line or line.startswith("#"):
        continue

    parts = [p.strip() for p in line.split("|")]
    if len(parts) >= 6:
        rows.append({
            "id": parts[0],
            "tipo": parts[1],
            "nombre": parts[2],
            "universo": parts[3],
            "definicion": parts[4],
            "pertenencia": parts[5],
        })

universos_validos = {
    "Agents",
    "Interfaz",
    "Autorizacion",
    "Evidencia"
}

errores = []
ids = set()
duplicados = []

for r in rows:
    if not r["id"]:
        errores.append("Elemento sin ID")
    elif r["id"] in ids:
        duplicados.append(r["id"])
    else:
        ids.add(r["id"])

    if r["universo"] not in universos_validos:
        errores.append(
            f"{r['id']}: universo inválido -> {r['universo']}"
        )

    if not r["definicion"]:
        errores.append(f"{r['id']}: sin definición")

    if not r["pertenencia"]:
        errores.append(f"{r['id']}: sin criterio de pertenencia")

total = len(rows)
incompletos = [
    r for r in rows
    if not r["definicion"]
    or not r["pertenencia"]
    or r["universo"] not in universos_validos
]

def pct(a, b):
    return 0 if b == 0 else round(a * 100 / b, 2)

resultado = {
    "U1": "PASS" if total > 0 and not errores and not duplicados else "FAIL",
    "repositorio": "chalamandra-agent-engine",
    "universo_principal": "Agents",
    "elementos_totales": total,
    "cobertura_pct": pct(total - len(incompletos), total),
    "incompletitud_pct": pct(len(incompletos), total),
    "errores": errores,
    "duplicados": duplicados,
    "regla": "U1 FAIL congela métricas topológicas, U2 y U3"
}

print(json.dumps(resultado, indent=2, ensure_ascii=False))
Path("U1_RESULTADO.json").write_text(
    json.dumps(resultado, indent=2, ensure_ascii=False),
    encoding="utf-8"
)
