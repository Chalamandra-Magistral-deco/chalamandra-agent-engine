# CM-AUDIT — MATRIZ DE PROPIEDADES E01–E09

Universo: Chalamandra Agent Engine
Unidad: U1 — Modelo
Estado: BORRADOR
Versión: 1.0
Fecha: 2026-12-18

## 1. Objetivo

Formalizar las propiedades candidatas de E01–E09.
Esta matriz no certifica implementación U2 ni ejecución U3.

Cada propiedad se representa como:

p = <entidad, nombre, dominio, tipo, cardinalidad, semántica>

Su evaluación se define mediante:

V(p) = D(p) AND T(p) AND C(p) AND S(p)

D = dominio definido.
T = tipo compatible.
C = cardinalidad definida.
S = semántica inequívoca.

PASS significa que el criterio está demostrado en U1.
PENDING significa que falta definición o justificación.
FAIL significa contradicción demostrada.

## 2. Convenciones

Dominio:
E01–E09 identifica la entidad a la que pertenece la propiedad.

Tipo:
Identifier = identificador único de entidad.
PENDING = tipo aún no determinado.

Cardinalidad:
1 = exactamente un valor.
PENDING = cardinalidad todavía no determinada.

La cardinalidad de una propiedad no se deduce de su nombre.
No se presupone que una propiedad candidata sea obligatoria.

## 3. Matriz

| ID | Entidad | Propiedad | Dominio | Tipo | Cardinalidad | Semántica | D | T | C | S | V |
|---|---|---|---|---|---|---|---|---|---|---|---|
| P01 | E01 Agente | identidad | E01 | Identifier | 1 | Identifica unívocamente la entidad | PASS | PASS | PASS | PASS | PASS |
| P02 | E01 Agente | misión | E01 | PENDING | PENDING | PENDING | PASS | PENDING | PENDING | PENDING | PENDING |
| P03 | E01 Agente | capacidades | E01 | PENDING | PENDING | PENDING | PASS | PENDING | PENDING | PENDING | PENDING |
| P04 | E01 Agente | restricciones | E01 | PENDING | PENDING | PENDING | PASS | PENDING | PENDING | PENDING | PENDING |
| P05 | E02 Master | identidad | E02 | Identifier | 1 | Identifica unívocamente la entidad | PASS | PASS | PASS | PASS | PASS |
| P06 | E02 Master | responsabilidad | E02 | PENDING | PENDING | PENDING | PASS | PENDING | PENDING | PENDING | PENDING |
| P07 | E02 Master | alcance | E02 | PENDING | PENDING | PENDING | PASS | PENDING | PENDING | PENDING | PENDING |
| P08 | E03 Executor | identidad | E03 | Identifier | 1 | Identifica unívocamente la entidad | PASS | PASS | PASS | PASS | PASS |
| P09 | E03 Executor | responsabilidad | E03 | PENDING | PENDING | PENDING | PASS | PENDING | PENDING | PENDING | PENDING |
| P10 | E03 Executor | alcance | E03 | PENDING | PENDING | PENDING | PASS | PENDING | PENDING | PENDING | PENDING |
| P11 | E04 Agents API | identidad | E04 | Identifier | 1 | Identifica unívocamente la entidad | PASS | PASS | PASS | PASS | PASS |
| P12 | E04 Agents API | funciones | E04 | PENDING | PENDING | PENDING | PASS | PENDING | PENDING | PENDING | PENDING |
| P13 | E04 Agents API | límites de admisión | E04 | PENDING | PENDING | PENDING | PASS | PENDING | PENDING | PENDING | PENDING |
| P14 | E05 TaskBus | identidad | E05 | Identifier | 1 | Identifica unívocamente la entidad | PASS | PASS | PASS | PASS | PASS |
| P15 | E05 TaskBus | función | E05 | PENDING | PENDING | PENDING | PASS | PENDING | PENDING | PENDING | PENDING |
| P16 | E05 TaskBus | contrato de distribución | E05 | PENDING | PENDING | PENDING | PASS | PENDING | PENDING | PENDING | PENDING |
| P17 | E06 Worker | identidad | E06 | Identifier | 1 | Identifica unívocamente la entidad | PASS | PASS | PASS | PASS | PASS |
| P18 | E06 Worker | responsabilidad | E06 | PENDING | PENDING | PENDING | PASS | PENDING | PENDING | PENDING | PENDING |
| P19 | E06 Worker | capacidad de procesamiento | E06 | PENDING | PENDING | PENDING | PASS | PENDING | PENDING | PENDING | PENDING |
| P20 | E07 Candidate Store | identidad | E07 | Identifier | 1 | Identifica unívocamente la entidad | PASS | PASS | PASS | PASS | PASS |
| P21 | E07 Candidate Store | función | E07 | PENDING | PENDING | PENDING | PASS | PENDING | PENDING | PENDING | PENDING |
| P22 | E07 Candidate Store | política de conservación | E07 | PENDING | PENDING | PENDING | PASS | PENDING | PENDING | PENDING | PENDING |
| P23 | E08 Verificador | identidad | E08 | Identifier | 1 | Identifica unívocamente la entidad | PASS | PASS | PASS | PASS | PASS |
| P24 | E08 Verificador | criterios | E08 | PENDING | PENDING | PENDING | PASS | PENDING | PENDING | PENDING | PENDING |
| P25 | E08 Verificador | ámbito de verificación | E08 | PENDING | PENDING | PENDING | PASS | PENDING | PENDING | PENDING | PENDING |
| P26 | E09 Herramienta interna | identidad | E09 | Identifier | 1 | Identifica unívocamente la entidad | PASS | PASS | PASS | PASS | PASS |
| P27 | E09 Herramienta interna | función | E09 | PENDING | PENDING | PENDING | PASS | PENDING | PENDING | PENDING | PENDING |
| P28 | E09 Herramienta interna | condiciones de invocación | E09 | PENDING | PENDING | PENDING | PASS | PENDING | PENDING | PENDING | PENDING |

## 4. Resultado provisional

Entidades incluidas: 9.
Propiedades registradas: 28.
Propiedades de identidad: 9.
Propiedades específicas candidatas: 19.

Las nueve propiedades de identidad tienen evaluación formal PASS
bajo el contrato de identidad y unicidad de U1.

Las diecinueve propiedades específicas permanecen PENDING.
No se presume su tipo, cardinalidad ni semántica.

## 5. Condiciones para avanzar

Para evaluar cada propiedad específica se requiere:

1. Definición semántica inequívoca.
2. Tipo de valor o estructura.
3. Cardinalidad mínima y máxima.
4. Justificación de pertenencia a la entidad.
5. Distinción entre propiedad obligatoria y opcional.
6. Coherencia con las restricciones ontológicas.

La clasificación ontológica de E06 Worker permanece pendiente:
no se presupone que sea un proceso ejecutable por aparecer como Worker.

## 6. Frontera epistemológica

Esta matriz pertenece exclusivamente a U1.
No demuestra que las propiedades existan en código ni que tengan
valores durante la ejecución.

No se declara cierre U1 con esta matriz.
