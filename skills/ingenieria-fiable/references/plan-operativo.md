# Plan operativo comprobable

Herramienta local propia `tools/plan_operativo.py`. Lee una solicitud JSON explícita, no ejecuta comandos, no crea permisos, ni cambia estados persistentes. Usar solo sobre datos de la tarea autorizada.

| Operación | Campos de entrada | Resultado |
|---|---|---|
| next | phases (id, depends_on), states | fases listas, esperando, bloqueadas, inciertas |
| closure | phases (id, depends_on), states, receipts (id → SHA-256), stops (id → motivo) | decisión de continuidad y revisión del cierre; no concede permisos ni ejecuta |
| metrics | events (id, tool, outcome, duration_ms, cost_micros) | medidas conocidas y valores desconocidos separados |
| retry | attempts (id, hypothesis, state, reconciled), hypothesis, max_attempts | recomendación, nunca reintento automático |
| policy | action (kind, scope, effect, cost), policy (triples kind/scope/effect) | elegibilidad para revisión, nunca autorización |
| parallel | tasks (id, depends_on, resource, effect), states, capacity | lecturas independientes, excluye recursos inciertos |
| validate | phases (id, depends_on, criteria: id/evidence_type/required) | valida grafo y criterios, no acredita ejecución |
| coverage | requirements (id, required), phases, links (requirement, criterion) | requisitos obligatorios sin criterio obligatorio; criterios obligatorios y fases sin requisito; enlaces inválidos rechazados |

Usar `coverage` antes de una implementación importante con requisitos identificados. Los enlaces son explícitos y las fases se obtienen del grafo existente: no crear otro plan. Un requisito obligatorio no se considera cubierto por un criterio opcional. `ready_for_review` significa cobertura estructural, no corrección semántica, prueba pasada ni cierre. Contrastar contenido y recibos mediante control-evidencias/LAB-GATE. Al cerrar, volver al objetivo original y revisar las discrepancias en vez de añadir requisitos retrospectivos. Inspiración: GitHub Spec Kit analyze/converge (MIT), implementación propia sin dependencias.

Invocar con `python3 tools/plan_operativo.py next --input solicitud.json` desde la habilidad. Los estados de una fase se sustentan con recibos verificados; no inferirlos del plan. Una operación incierta debe reconciliarse con la fuente original antes de cualquier repetición. Una hipótesis distinta no concede permiso ni demuestra que sea nueva. Los costes desconocidos no son cero. Los límites de CPU/concurrencia son recomendaciones; no sustituyen un sandbox, el Supervisor ni los permisos MCP. Si falla una fase, continuar con las independientes permitidas; el cierre exige contrastar evidencias. Ejemplos comprobables en tests/test_plan_operativo.py.

## Comprobación antes de cerrar una tarea operativa
Reutilizar el grafo vigente, incluyendo todas las fases obligatorias e independientes. Invocar `closure` con estados y huellas de recibos realmente observados; no fabricar estados ni pruebas. Motivos admitidos para fases fallidas/bloqueadas: user_action, permission, tool_unavailable, safety, external_dependency, execution_limit. `continue`: ejecutar fases listas autorizadas; `reconcile`: comprobar efectos inciertos antes de repetir; `await_result`: recoger resultado de una ejecución en curso por el mecanismo disponible; `review_evidence`: faltan recibos o motivo de parada. Solo `complete_for_review` o `blocked_for_review` son candidatos a cierre, no certificación: revisar cobertura, procedencia de recibos, autorización y posibilidades restantes. No ocultar fases independientes detrás de un bloqueo ni confundir una declaración de motivo con prueba de su existencia. La herramienta es explícita, no intercepta respuestas de ChatGPT, no reanuda chats ni acredita la veracidad de los datos por sí sola. Evaluar el comportamiento en tareas reales y sesiones nuevas antes de declarar corregida la continuidad.
