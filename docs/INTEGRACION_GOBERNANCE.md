# Integración de gobernanza — documento retirado

> **Estado: RETIRADO / SUPERSEDED.** Este archivo conserva su nombre histórico, pero ya no es una especificación vigente. Para evitar dos fuentes de verdad, toda definición del contrato, responsabilidades, estados, fórmula y brechas de integración reside exclusivamente en [INTEGRACION_GOVERNANCE.md](./INTEGRACION_GOVERNANCE.md).

## Resolución de la divergencia

La versión anterior de este documento contenía afirmaciones que no corresponden al código inspeccionado en Agents:

- **`viability_bp` no se deriva de `buy`, `sell` ni `hold`.** Es una entrada explícita de `central_dimensions_bp`, validada como entero entre 0 y 10000 cuando se proporciona.
- **`reinvestment_surplus` no es una dimensión de `central_dimensions_bp`.** Pertenece a `dynamic_constraints`.
- **La validación estructural no demuestra procedencia.** El contrato actual no exige un sobre de procedencia verificable por cada puntuación.
- **No se ha demostrado un productor conectado ni una prueba E2E vigente con entradas reales.**

La referencia de código utilizada para esta reconciliación es Agents `main`, commit `8a1148143e62365ea108153865b6b5b0a02a1b61`. La evidencia de implementación se encuentra en `api/task_contracts.py` y `core/worker_loop.py`; la evaluación canónica consume las dimensiones explícitas que recibe CatedralX.

## Regla de mantenimiento

No añadir aquí especificaciones, fórmulas, ejemplos de payload ni estados. Cualquier cambio futuro debe realizarse en [INTEGRACION_GOVERNANCE.md](./INTEGRACION_GOVERNANCE.md), que es la única fuente documental canónica para esta integración.

Este archivo se mantiene temporalmente para que los enlaces históricos no queden rotos. Su eliminación, si se decide, debe ser una operación separada y explícita.
