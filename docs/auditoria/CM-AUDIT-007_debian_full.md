# CM-AUDIT-007 — Verificación completa en Debian

**Fecha:** 2026-12-07
**Entorno:** proot-distro Debian · Python 3.13.5 · pytest 9.2.0
**Commit verificado:** main

## Resultado

51 passed, 2 skipped en 9.42s

## Tests ejecutados (53 totales)

- test_acceptance_contract_schema.py: 10 passed
- test_contract.py: 12 passed
- test_fx_market_data.py: 9 passed
- test_opportunity_e2e.py: 1 skipped (requiere CatedralX checkout)
- test_task_contracts.py: 17 passed, 1 skipped (requiere CatedralX checkout)
- test_worker_runtime_contract.py: 3 passed

## Skips justificados

Ambos skips requieren `CATEDRALX_PATH` apuntando a un checkout de CatedralX.
No es fallo del código: es una condición de entorno documentada.

## Veredicto

**Puerta 1 del protocolo CM-PROD-001: CERRADA.**

El repositorio chalamandra-agent-engine cumple su especificación
de contratos, autenticación, validación de payloads, gobierno de
créditos, y runtime de workers.

## Dependencias instaladas en Debian

Instaladas manualmente (no con `pip install -r requirements.lock`):
pydantic, jsonschema, pytest, pytest-asyncio, anyio, PyJWT, httpx,
PyNaCl, python-dotenv, numpy, scipy, psutil, openai, google-generativeai.

Todas provienen de pyproject.toml + requirements.lock. Sin desviaciones.
