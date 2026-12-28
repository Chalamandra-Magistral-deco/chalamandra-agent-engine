# CM-AUDIT-007 — Verificación de contratos y runtime en Debian

**Fecha:** 2026-12-07
**Entorno:** proot-distro Debian · Python 3.13.5 · pytest 9.2.0
**Commit remoto probado:** a5be1b9
**Alcance:** seis archivos de pruebas seleccionados.

## Resultado

51 passed, 2 skipped, 53 tests recopilados en 9.42 s.

## Desglose

- test_acceptance_contract_schema.py: 10 passed
- test_contract.py: 12 passed
- test_fx_market_data.py: 9 passed
- test_opportunity_e2e.py: 1 skipped
- test_task_contracts.py: 16 passed, 1 skipped
- test_worker_runtime_contract.py: 3 passed

## Tests omitidos

Los dos tests de integración requieren el checkout canónico de CatedralX,
proporcionado por el trabajo de integración continua.

Por tanto, no se considera verificada aquí la integración completa
Worker → CatedralX → aceptación independiente.

## Dependencias

Las dependencias se instalaron manualmente en Debian.
`pip check` devolvió: No broken requirements found.

Esto acredita consistencia del entorno instalado, pero no demuestra
reproducibilidad exacta desde requirements.lock.

## Conclusión

El conjunto seleccionado de pruebas valida los casos cubiertos de:

- Contratos y esquemas de aceptación.
- Autenticación y autorización.
- Validación de datos de mercado.
- Contratos económicos y de oportunidades.
- Runtime de workers.

No equivale a una ejecución completa de la suite ni permite cerrar
la integración con CatedralX.

**Estado: VERIFICACIÓN PARCIAL APROBADA.**
