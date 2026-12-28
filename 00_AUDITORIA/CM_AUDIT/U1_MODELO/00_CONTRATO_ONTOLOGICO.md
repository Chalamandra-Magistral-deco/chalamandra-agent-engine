# CM-AUDIT — CONTRATO ONTOLÓGICO
## Universo U1 — Modelo / Representación

Estado: BORRADOR
Versión: 1.0
Fecha: 2026-12-18

## 1. Principio rector

Ninguna entidad, propiedad, relación, restricción o conclusión
tiene validez metodológica hasta que su identidad, definición,
pertenencia y alcance estén establecidos y evaluados.

## 2. Separación de universos

- U1: Modelo / Representación.
- U2: Implementación.
- U3: Ejecución.

La validez de un universo no demuestra la validez de otro.

V(U1) no implica V(U2).
V(U2) no implica V(U3).

## 3. Identidad ontológica

Toda entidad se define mediante:

Identidad(E) = <ID, Nombre, Tipo, Criterio>

Condiciones:
- ID único y permanente.
- Nombre inequívoco.
- Tipo ontológico declarado.
- Criterio de pertenencia verificable.
- Definición y límites explícitos.

## 4. Certificación individual

DECISIÓN D-U1-001

Cada entidad debe satisfacer sus propios criterios
de identidad, definición, pertenencia, tipo ontológico
y delimitación.

La certificación no se hereda automáticamente.

Una clase no certifica sus perfiles.
Un componente no certifica sus actores relacionados.
Una relación no certifica automáticamente sus extremos.

Formalmente:

Cert(Ei) no implica Cert(Ej), para i distinto de j.

## 5. Separación de categorías

El modelo distingue:

- Clases y perfiles.
- Componentes y actores.
- Roles y responsabilidades.
- Objetos y eventos.
- Procesos y resultados.
- Evidencias y afirmaciones.
- Decisiones y confirmaciones.

Invariantes:

Tarea != Ejecución
Verificador != Verificación
Resultado != Candidato

## 6. Criterios de evaluación

C01 — Identidad.
C02 — Unicidad.
C03 — Tipo ontológico.
C04 — Definición.
C05 — Pertenencia.
C06 — Límites.
C07 — Propiedades.
C08 — Relaciones.
C09 — Granularidad.

## 7. Estados de evaluación

PASS: criterio demostrado.
FAIL: criterio incumplido.
PENDING: pendiente de evaluación.
N/A: no aplicable, con justificación.

Estados globales:

PASS
FAIL
INCOMPLETE
NOT_EVALUABLE

## 8. Regla de cierre U1

U1 solo podrá declararse PASS cuando se hayan validado:

- Identidades.
- Entidades.
- Tipos ontológicos.
- Propiedades.
- Relaciones.
- Restricciones.
- Granularidad.
- Integridad referencial.

## 9. Frontera epistemológica

U1 demuestra coherencia interna del modelo.
U1 no demuestra existencia en código.
U1 no demuestra funcionamiento runtime.

Toda conclusión debe declarar el universo al que pertenece.
