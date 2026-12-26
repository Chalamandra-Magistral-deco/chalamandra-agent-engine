# CM-AUDIT — CATÁLOGO DE ENTIDADES
## Universo U1 — Modelo / Representación

Estado: BORRADOR
Versión: 1.0
Fecha: 2026-12-18

## 1. Reglas del catálogo

- Cada entidad posee un ID único y permanente.
- Cada entidad tiene tipo ontológico declarado.
- Cada entidad requiere definición y criterio de pertenencia.
- Ninguna certificación se hereda.
- Los tipos y criterios aquí registrados son propuestas pendientes
  de evaluación individual.
- Este catálogo no demuestra implementación ni ejecución.

## 2. Entidades

| ID | Nombre | Tipo ontológico preliminar | Definición | Criterio de pertenencia |
|---|---|---|---|---|
| E01 | Agente | Clase abstracta | Unidad lógica de actor con identidad, misión, capacidades y restricciones. | Posee identidad conceptual, misión, capacidades delimitadas y restricciones de actuación. |
| E02 | Master | Componente arquitectónico | Componente responsable de la coordinación central. | Organiza o coordina el flujo de trabajo de agentes. |
| E03 | Executor | Componente arquitectónico | Componente que media el procesamiento de trabajo delegado. | Recibe o media trabajo delegado dentro de un alcance definido. |
| E04 | Agents API | Interfaz | Interfaz de admisión y control de solicitudes. | Expone un punto de interacción para admitir o controlar solicitudes. |
| E05 | TaskBus | Componente de infraestructura | Mecanismo de distribución y seguimiento de tareas. | Transporta, distribuye o registra tareas entre participantes. |
| E06 | Worker | Actor de procesamiento | Actor responsable de procesar trabajo asignado. | Asume trabajo asignado y realiza procesamiento dentro de un alcance. |
| E07 | Candidate Store | Componente de persistencia | Repositorio lógico de candidatos. | Conserva y permite recuperar candidatos identificables. |
| E08 | Verificador | Rol | Responsabilidad de evaluar objetos frente a criterios. | Tiene asignada la responsabilidad de verificar conforme a criterios. |
| E09 | Herramienta interna | Clase de recurso | Recurso funcional invocable bajo condiciones establecidas. | Proporciona una capacidad invocable dentro de límites definidos. |
| E10 | Tarea | Objeto de dominio | Unidad de trabajo con objetivo y requisitos. | Representa trabajo definido con objetivo y condiciones. |
| E11 | Plan | Objeto de planificación | Estructura que organiza tareas, dependencias y secuencia. | Organiza unidades de trabajo y sus dependencias. |
| E12 | Resultado | Objeto de dominio | Salida informativa de un procesamiento. | Representa una salida identificable de una actividad. |
| E13 | Candidato | Objeto evaluado | Objeto susceptible de evaluación y posible aceptación. | Es sometido a evaluación bajo criterios definidos. |
| E14 | Contrato | Especificación | Conjunto de condiciones, obligaciones y restricciones. | Establece condiciones aplicables a entidades o actividades. |
| E15 | Artefacto | Clase de objeto | Producto identificable y conservable. | Posee identidad y puede conservarse o versionarse. |
| E16 | Evidencia | Clase de objeto | Información verificable que respalda una afirmación. | Permite respaldar una afirmación mediante procedencia verificable. |
| E17 | Traza | Registro de correlación | Registro que correlaciona operaciones o eventos. | Conserva referencias que permiten correlacionar actividad. |
| E18 | Decisión de aceptación | Decisión / registro | Determinación formal sobre el cumplimiento de criterios. | Registra un veredicto respecto de un objeto y criterios identificados. |
| E19 | Ejecución | Evento | Acontecimiento de procesamiento de una tarea. | Representa un procesamiento ocurrido o registrado. |
| E20 | Verificación | Evento | Acontecimiento de evaluación frente a criterios. | Registra una evaluación de un objeto conforme a criterios. |
| E21 | Confirmación operador | Evento | Acto mediante el cual un operador confirma una acción o estado. | Registra una confirmación atribuible a un operador. |

## 3. Distinciones obligatorias

- E01 Agente no equivale a E06 Worker.
- E03 Executor no equivale a E19 Ejecución.
- E08 Verificador no equivale a E20 Verificación.
- E10 Tarea no equivale a E19 Ejecución.
- E12 Resultado no equivale a E13 Candidato.
- E18 Decisión de aceptación no equivale a E21 Confirmación operador.

## 4. Estado de certificación

Todas las entidades comienzan en estado PENDING.

La declaración previa de una entidad como CERTIFICADA
no sustituye la evaluación de los nueve criterios C01-C09.

## 5. Frontera epistemológica

Este catálogo representa el modelo conceptual propuesto.
No demuestra que las entidades existan en el código ni
que sus funciones ocurran durante la ejecución.
