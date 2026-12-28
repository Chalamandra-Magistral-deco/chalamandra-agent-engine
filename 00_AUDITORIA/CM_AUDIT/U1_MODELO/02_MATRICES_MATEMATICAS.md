# CM-AUDIT — MATRICES MATEMÁTICAS U1
## Universo: Chalamandra Agent Engine

Estado: BORRADOR
Versión: 1.0
Fecha: 2026-12-18

## 1. Dominio del modelo

E = {E01, E02, ..., E21}
|E| = 21

U1 representa el modelo conceptual.
No demuestra implementación U2 ni ejecución U3.

Cada identidad se cuenta una sola vez.
Las categorías ontológicas no se suman como entidades adicionales.

## 2. Matriz de propiedades candidatas

Cada propiedad se formaliza como:

p = <entidad, nombre, dominio, tipo, cardinalidad, restricción>

| Entidad | Propiedades candidatas |
|---|---|
| E01 Agente | identidad, misión, capacidades, restricciones |
| E02 Master | identidad, responsabilidad, alcance |
| E03 Executor | identidad, responsabilidad, alcance |
| E04 Agents API | identidad, funciones, límites de admisión |
| E05 TaskBus | identidad, función, contrato de distribución |
| E06 Worker | identidad, responsabilidad, capacidad de procesamiento |
| E07 Candidate Store | identidad, función, política de conservación |
| E08 Verificador | identidad, criterios, ámbito de verificación |
| E09 Herramienta interna | identidad, función, condiciones de invocación |
| E10 Tarea | identidad, objetivo, requisitos, estado |
| E11 Plan | identidad, tareas, dependencias, secuencia |
| E12 Resultado | identidad, contenido, origen |
| E13 Candidato | identidad, objeto evaluado, estado de evaluación |
| E14 Contrato | identidad, alcance, condiciones, restricciones |
| E15 Artefacto | identidad, tipo, contenido o referencia |
| E16 Evidencia | identidad, contenido, procedencia |
| E17 Traza | identidad, correlación, contexto |
| E18 Decisión de aceptación | identidad, veredicto, criterios, decisor |
| E19 Ejecución | identidad, origen, contexto, estado |
| E20 Verificación | identidad, objeto evaluado, criterios, conclusión |
| E21 Confirmación operador | identidad, operador, objeto confirmado, decisión |

Regla de validación:

V(p) = D(p) AND T(p) AND C(p) AND S(p)

D: dominio definido.
T: tipo compatible.
C: cardinalidad definida.
S: semántica inequívoca.

Una propiedad sin dominio, tipo o cardinalidad queda PENDING.
No se presume que todas las propiedades candidatas sean obligatorias.

## 3. Matriz de relaciones candidatas

Cada relación:

r = <origen, verbo, destino, tipo>

| ID | Origen | Verbo | Destino |
|---|---|---|---|
| R01 | E02 Master | coordina | E01 Agente |
| R02 | E02 Master | delega trabajo a | E03 Executor |
| R03 | E03 Executor | admite solicitudes mediante | E04 Agents API |
| R04 | E03 Executor | distribuye tareas mediante | E05 TaskBus |
| R05 | E05 TaskBus | asigna trabajo a | E06 Worker |
| R06 | E06 Worker | procesa | E10 Tarea |
| R07 | E06 Worker | utiliza | E09 Herramienta interna |
| R08 | E08 Verificador | verifica | E12 Resultado |
| R09 | E07 Candidate Store | conserva | E13 Candidato |
| R10 | E11 Plan | organiza | E10 Tarea |
| R11 | E19 Ejecución | procesa | E10 Tarea |
| R12 | E19 Ejecución | produce | E12 Resultado |
| R13 | E12 Resultado | puede originar | E13 Candidato |
| R14 | E14 Contrato | establece criterios para | E10 Tarea |
| R15 | E15 Artefacto | contiene | E16 Evidencia |
| R16 | E16 Evidencia | respalda | E12 Resultado |
| R17 | E17 Traza | correlaciona | E19 Ejecución |
| R18 | E20 Verificación | evalúa | E13 Candidato |
| R19 | E18 Decisión de aceptación | determina estado de | E13 Candidato |
| R20 | E21 Confirmación operador | confirma | E18 Decisión de aceptación |

Todas las relaciones anteriores son HIPÓTESIS pendientes de validación.
La existencia de una relación conceptual no demuestra una llamada de código.

Matriz de adyacencia:

A[i,j] = 1 si existe relación validada Ei -> Ej.
A[i,j] = 0 si se ha determinado que no existe.
A[i,j] = UNKNOWN si no ha sido evaluada.

No convertir UNKNOWN en cero.

Grado de salida:
d+(Ei) = suma de A[i,j] sobre j evaluables.

Grado de entrada:
d-(Ei) = suma de A[j,i] sobre j evaluables.

No calcular grados definitivos mientras existan relaciones sin resolver.

## 4. Restricciones e invariantes

| ID | Restricción |
|---|---|
| K01 | Cada entidad tiene identificador. |
| K02 | Los identificadores son únicos. |
| K03 | La pertenencia tiene criterio explícito. |
| K04 | Cada entidad tiene tipo ontológico. |
| K05 | Cada entidad tiene definición. |
| K06 | Los límites no contradicen la definición. |
| K07 | Las propiedades tienen dominio y tipo. |
| K08 | Las relaciones identifican origen, verbo y destino. |
| K09 | El origen de una relación pertenece al universo. |
| K10 | El destino de una relación pertenece al universo. |
| K11 | Las referencias son íntegramente resolubles. |
| K12 | Tarea != Ejecución. |
| K13 | Resultado != Candidato. |
| K14 | Verificador != Verificación. |
| K15 | La evidencia declara procedencia. |
| K16 | La decisión identifica objeto y criterios. |
| K17 | Los eventos declaran correlación cuando corresponde. |
| K18 | La granularidad está declarada. |
| K19 | U1 no implica U2 ni U3. |
| K20 | Relación conceptual no implica implementación. |
| K21 | Cada elemento declara su nivel. |
| K22 | Las métricas comparadas usan granularidad compatible. |
| K23 | Las composiciones jerárquicas tienen vínculos definidos. |
| K24 | No existe doble conteo de identidades. |

Estados de cada restricción:
PASS, FAIL, PENDING, N/A justificado.

## 5. Granularidad

G0 = sistema.
G1 = subsistema.
G2 = componente, actor o rol.
G3 = objeto, registro o evento.
G4 = propiedad o atributo.

Asignación preliminar:

E01-E09: G2.
E10-E21: G3.

Esta asignación es provisional y debe revisarse individualmente.
No comparar cardinalidades de niveles diferentes sin una regla explícita.

Función:

g: E -> {G0,G1,G2,G3,G4}

## 6. Flujos

Se distinguen tres flujos:

FN = flujo normal.
FI = flujo inverso.
FIV = flujo invertido.

Cada flujo:

F = <entrada, transformaciones, condiciones, salida, restricciones>

Flujo normal:
Entrada por Agents API; análisis externo por CatedralX; retorno de propuesta fundamentada.
Estado: PENDING.

Flujo inverso:
Recorrido y reglas todavía no formalizados suficientemente.
Estado: PENDING.

Flujo invertido:
Operación autónoma en segundo plano; propuesta sometida a presupuestos y compuertas de veto.
Estado: PENDING.

No asumir que flujo inverso equivale a publicación inversa.
No confundir flujos con universos U1, U2 y U3.
CatedralX es un universo de auditoría independiente.

## 7. Métricas aritméticas

Cardinalidad de entidades:
NE = |E| = 21.

Cobertura de evaluación:
CE = evaluadas / total * 100.

Tasa de cumplimiento:
TC = PASS / (PASS + FAIL) * 100.

Los PENDING y N/A no se incluyen como PASS.
Si el denominador es cero, el resultado es N/A.

Integridad referencial:
IR = referencias válidas / referencias evaluadas * 100.

Densidad de grafo dirigido simple sin bucles:
DG = |R_validas| / (NE * (NE - 1)).

Con NE = 21, el máximo teórico es 420 aristas.
No implica que deban existir 420 relaciones.

Consistencia de restricciones:
KC = K_PASS / K_evaluadas * 100.

Toda métrica debe registrar:
universo, numerador, denominador, granularidad,
fuente, estado y regla de cálculo.

No calcular porcentajes definitivos con datos PENDING.
No dividir entre cero.
No mezclar entidades, relaciones, eventos y propiedades.
No usar métricas U2/U3 para certificar U1.

## 8. Regla de cierre

U1_PASS requiere:

Identidad PASS
AND Entidades PASS
AND Propiedades PASS
AND Relaciones PASS
AND Restricciones PASS
AND Granularidad PASS
AND Flujos PASS
AND Integridad referencial PASS.

Un solo criterio obligatorio FAIL impide PASS.
Un criterio obligatorio PENDING impide PASS.

Estados globales:
PASS, FAIL, INCOMPLETE, NOT_EVALUABLE.

## 9. Frontera epistemológica

Este documento formaliza hipótesis del modelo U1.
No certifica implementación, runtime ni interoperabilidad.
Toda hipótesis requiere evaluación y evidencia antes de convertirse en PASS.
