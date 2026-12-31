# Consumo del contrato ontológico de cartografía — Agents

**Estado:** adopción documental inicial; no certifica el grafo de Agents.  
**Repositorio:** `Chalamandra-Magistral-deco/chalamandra-agent-engine`  
**Versión canónica:** [Contrato ontológico para cartografía verificable v1](https://github.com/Chalamandra-Magistral-deco/CatedralX/blob/471baaa3ea754c1ff1b049cc5e61588bf7e02808/docs/ONTOLOGIA_GRAFO_CONTRATO_V1.md)  
**Commit canónico:** `471baaa3ea754c1ff1b049cc5e61588bf7e02808`

## 1. Regla de autoridad

Agents consume la especificación ontológica mantenida en CatedralX. Este documento registra la adopción y las particularidades de aplicación; no duplica el catálogo normativo ni redefine sus firmas.

Los fixtures de contratos ya existentes en Agents siguen siendo fixtures de compatibilidad para sus contratos propios. No deben reutilizarse como si fueran el esquema ontológico.

## 2. Aplicación al repositorio

El inventario de Agents debe clasificar las entidades observadas bajo las clases canónicas:

- `Repository`: repositorio y commit analizado.
- `Module`: módulos Python y paquetes internos.
- `Symbol`: funciones, clases, métodos y handlers.
- `Process`: API, worker, CLI, daemon o entrypoint demostrado.
- `Endpoint`: rutas HTTP y destinos de cliente identificables.
- `Resource`: TaskBus, stores, ledgers, archivos y sockets identificados.
- `EnvironmentVariable`: nombres de configuración referenciados.
- `ExternalPackage`: dependencias externas declaradas o importadas.
- `ArchitecturalLayer`: capas documentadas y justificadas.

Una ruta de archivo no demuestra que un proceso esté activo. Una clase de adaptador no demuestra que el proveedor esté configurado. Una prueba HTTP simulada no demuestra conectividad remota.

## 3. Capas que deben conservarse separadas

| Capa | Aplicación en Agents | Condición de aceptación |
|---|---|---|
| G1 — Imports | Módulo origen → módulo destino o paquete externo | Import estático y destino resuelto |
| G2 — Calls | Símbolo llamador → símbolo llamado | Destino estáticamente resuelto; dinámicos quedan como observaciones |
| G3 — Fronteras | API/worker/CLI, endpoints, TaskBus, stores, sockets y variables de entorno | Operación y recurso/destino demostrados en código |
| G4 — Arquitectura | Clasificación de módulos/símbolos/procesos en core, adapters, registry, pipeline, dynamics, telemetry, tools, api, etc. | Regla de clasificación explícita; no inferida solo por nombre |

Los contratos de tareas, aceptación y DecisionResult son objetos de dominio y recursos de frontera cuando corresponda; no deben confundirse con módulos ni con propiedades de relación.

## 4. Evidencia mínima por relación

Cada arista aceptada en Agents debe señalar:

1. commit completo del repositorio Agents;
2. ruta y localizador de código (líneas o símbolo AST);
3. extractor y versión;
4. hash del artefacto de evidencia;
5. propiedad ontológica declarada;
6. resultado de tipificación, dominio y rango;
7. nivel de evidencia (estático, prueba o runtime).

Las referencias ambiguas, llamadas dinámicas, destinos HTTP configurables y recursos dependientes de variables ausentes se conservan como observaciones no resueltas con su estado y motivo. No se inventa una entidad destino para cerrar la arista.

## 5. Validación de compatibilidad

Antes de certificar cualquier cartografía de Agents:

- validar que las clases y propiedades usadas pertenecen a la versión canónica enlazada;
- comprobar dominio y rango de todas las relaciones;
- rechazar relaciones sin evidencia o con referencias rotas;
- preservar los grupos G1–G4 sin colapsarlos;
- conservar `UNCERTAIN`, `UNKNOWN` y `BLOCKED_MISSING_INPUT` fuera del conjunto de relaciones aceptadas;
- generar un manifiesto reproducible con commit, extractor, versión y hashes;
- ejecutar pruebas negativas para destinos inexistentes, clases incompatibles, dominio/rango inválidos y evidencia ausente.

La presencia de este documento no equivale a haber ejecutado esos controles. La validación automatizada y la reconstrucción del inventario completo son tareas posteriores que deben producir artefactos y resultados verificables.

## 6. No duplicación

No agregar una segunda copia de las definiciones de clases, propiedades, dominios, rangos o estados en Agents. Si el contrato canónico cambia, actualizar el commit fijado aquí y ejecutar las pruebas de compatibilidad correspondientes. Una discrepancia se registra como incompatibilidad; no se resuelve mediante divergencia silenciosa.
