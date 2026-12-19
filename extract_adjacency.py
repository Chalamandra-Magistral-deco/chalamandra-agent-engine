from __future__ import annotations

import ast
import json
import sys
from pathlib import Path
from typing import Any


def discover_modules(root: Path, exclude_dirs: set[str] | None = None) -> dict[str, Path]:
    excluded = exclude_dirs or {
        ".git",
        "__pycache__",
        ".pytest_cache",
        ".mypy_cache",
        ".ruff_cache",
        "venv",
        ".venv",
        "node_modules",
    }
    modules: dict[str, Path] = {}
    for py_file in sorted(root.rglob("*.py")):
        if any(part in excluded for part in py_file.parts):
            continue
        rel = py_file.relative_to(root).with_suffix("")
        parts = list(rel.parts)
        if parts and parts[-1] == "__init__":
            parts = parts[:-1]
        if parts:
            modules[".".join(parts)] = py_file
    return modules


def resolve_target(
    current_mod: str,
    raw_target: str | None,
    level: int,
    known_modules: set[str],
) -> str | None:
    candidates: list[str] = []

    if level > 0:
        pkg_parts = current_mod.split(".")[:-1]
        up = level - 1
        if up > len(pkg_parts):
            return None
        base_parts = pkg_parts[: len(pkg_parts) - up] if up > 0 else pkg_parts
        if raw_target:
            candidates.append(".".join(base_parts + raw_target.split(".")))
        else:
            candidates.append(".".join(base_parts))
    elif raw_target:
        candidates.append(raw_target)

    for cand in candidates:
        if cand in known_modules:
            return cand
        parts = cand.split(".")
        for i in range(len(parts) - 1, 0, -1):
            prefix = ".".join(parts[:i])
            if prefix in known_modules:
                return prefix

    return candidates[0] if candidates else None


def extract_imports(py_file: Path) -> list[dict[str, Any]]:
    source = py_file.read_text(encoding="utf-8", errors="replace")
    tree = ast.parse(source, filename=str(py_file))
    raw_imports: list[dict[str, Any]] = []

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                raw_imports.append(
                    {
                        "target": alias.name,
                        "level": 0,
                        "lineno": node.lineno,
                        "kind": "import",
                    }
                )
        elif isinstance(node, ast.ImportFrom):
            raw_imports.append(
                {
                    "target": node.module,
                    "level": node.level,
                    "lineno": node.lineno,
                    "kind": "from_import",
                }
            )
    return raw_imports


def build_graph(root: Path, pending_nodes: list[str] | None = None) -> dict[str, Any]:
    pending_set = set(pending_nodes or ["EnergyLedger"])
    modules = discover_modules(root)

    all_nodes = sorted(set(modules.keys()) | pending_set)
    index_of = {name: idx for idx, name in enumerate(all_nodes)}
    n = len(all_nodes)

    adj_matrix: list[list[int]] = [[0] * n for _ in range(n)]
    edge_map: dict[tuple[str, str], dict[str, Any]] = {}
    known_set = set(modules.keys())

    for src_mod, file_path in modules.items():
        for imp in extract_imports(file_path):
            resolved = resolve_target(src_mod, imp["target"], imp["level"], known_set)
            if not resolved or resolved not in index_of or src_mod == resolved:
                continue

            is_pending_edge = (src_mod in pending_set) or (resolved in pending_set)
            key = (src_mod, resolved)

            if key not in edge_map:
                edge_map[key] = {
                    "source": src_mod,
                    "target": resolved,
                    "type": "dependencia_codigo",
                    "evidence": "P" if is_pending_edge else "D",
                    "verified_by_trace": False,
                    "weight": 1,
                    "locations": [f"{file_path.relative_to(root)}:{imp['lineno']}"],
                }
            else:
                edge_map[key]["weight"] += 1
                edge_map[key]["locations"].append(
                    f"{file_path.relative_to(root)}:{imp['lineno']}"
                )

            if not is_pending_edge:
                i, j = index_of[src_mod], index_of[resolved]
                adj_matrix[i][j] = 1

    edges = [edge_map[k] for k in sorted(edge_map.keys())]

    d_out = {node: sum(adj_matrix[idx_i]) for idx_i, node in enumerate(all_nodes)}
    d_in = {
        node: sum(adj_matrix[idx_i][idx_j] for idx_i in range(n))
        for idx_j, node in enumerate(all_nodes)
    }

    nodes_info: list[dict[str, Any]] = []
    for node in all_nodes:
        out_deg = d_out[node]
        in_deg = d_in[node]
        total_deg = out_deg + in_deg

        if node in pending_set:
            role = "pending"
            state = "PENDIENTE_SIN_EVIDENCIA"
        elif out_deg > 0 and in_deg == 0:
            role = "source"
            state = "CODE_DISCOVERED"
        elif out_deg == 0 and in_deg > 0:
            role = "sink"
            state = "CODE_DISCOVERED"
        elif out_deg > 0 and in_deg > 0:
            role = "transit"
            state = "CODE_DISCOVERED"
        else:
            role = "isolated"
            state = "CODE_DISCOVERED"

        nodes_info.append(
            {
                "id": node,
                "status": state,
                "pending_verification": node in pending_set,
                "role": role,
                "d_out": out_deg,
                "d_in": in_deg,
                "d_total": total_deg,
            }
        )

    m_edges = sum(sum(row) for row in adj_matrix)
    density = round(m_edges / (n * (n - 1)), 6) if n > 1 else 0.0

    return {
        "root": str(root),
        "global_metrics": {
            "n_nodes": n,
            "m_edges_matrix": m_edges,
            "m_edges_total_listed": len(edges),
            "density": density,
            "pending_nodes": sorted(pending_set),
        },
        "nodes": nodes_info,
        "adjacency_matrix": {
            "order": all_nodes,
            "rows_are_source_cols_are_target": True,
            "matrix": adj_matrix,
        },
        "adjacency_list": edges,
    }


def main() -> int:
    if len(sys.argv) < 2:
        print("Uso: python extract_adjacency.py <ruta_repo> [--out salida.json]", file=sys.stderr)
        return 1

    root = Path(sys.argv[1]).resolve()
    if not root.exists():
        print(f"Ruta no encontrada: {root}", file=sys.stderr)
        return 1

    out_path: Path | None = None
    if "--out" in sys.argv:
        idx = sys.argv.index("--out")
        if idx + 1 < len(sys.argv):
            out_path = Path(sys.argv[idx + 1])

    report = build_graph(root, pending_nodes=["EnergyLedger"])
    payload = json.dumps(report, indent=2, ensure_ascii=False)

    if out_path:
        out_path.write_text(payload + "\n", encoding="utf-8")
        print(f"Reporte guardado en {out_path}")
    else:
        print(payload)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
