# Procedimientos de carga progresiva

Consultar cuando SKILL.md lo indique. Los procedimientos históricos no sustituyen el runbook vigente.

## Motor semántico contextual (ChatGPT durante la conversación, Free/Plus)
ChatGPT actúa como intérprete de recuerdos al trabajar en un chat activo. No depende de APIs de pago, otro LLM ni de un proceso continuo. Aplicar a cualquier trabajo, no solo a un proyecto concreto.

1. Recupera el trabajo mediante la interfaz habitual y contrasta los checkpoints originales. Los resúmenes extractivos sirven de índice; la detección de coincidencias léxicas de contexto_relaciones.py solo genera candidatos.
2. Compara el significado del hito anterior y posterior: asunto exacto, condiciones de éxito, prueba real, alcance parcial y hechos pendientes. No equipares "se abrió manualmente" con "se abre automáticamente". Descarta relaciones sin contexto suficiente.
3. Clasifica como related, resolved, superseded, contradicts, still_open, unrelated o insufficient_evidence, expresando una justificación concreta, límites y referencias a ID de checkpoint, revisión y ordinal. Prioriza insufficient_evidence ante la duda.
4. Si procede registrar una hipótesis, ejecuta en Debian evaluacion_semantica.py: draft(work,(checkpoint_anterior,ordinal),(checkpoint_posterior,ordinal),relation,reason,uncertainties), verify y record. La salida es agent_hypothesis_unapproved y se guarda aparte. Los hashes comprueban citas, no demuestran la interpretación; reviewer=human no acredita identidad ni autoriza cambios.
5. En la respuesta diferencia: hecho corroborado, interpretación fundamentada e hipótesis. Solo registra verified_result en la memoria principal si el hecho se comprobó realmente. Nunca declares cerrada una tarea basándote en similitud superficial.
6. Conserva originales y procedencia, evita duplicados mediante claves estables. No borres, fusiones o sustituyas hitos automáticamente. Si falla la conexión, declara el límite en lugar de inventar verificaciones.

La skill orienta conductas, NO garantiza ejecución espontánea en cada turno, recuperación tras cierre abrupto ni funcionamiento cuando ChatGPT no está activo. Observador de Debian y auditoría horaria son procesos distintos y no generan inferencia. Coste adicional objetivo: 0 €.


## Continuidad de Control Debian y del puente alternativo (01/11/2026)
- Localizar primero los trabajos existentes por título exacto (homologación de Control Debian, Gestor de Skills y CDC). Recuperar identificadores reales del Bibliotecario local; nunca incluir IDs privados en skills públicas ni reutilizarlos como autorización.
- El canal cotidiano de archivos/GUI/terminal limitada y registro es ChatGPT → Control Debian → Secure MCP Tunnel → Debian, cuando las herramientas de Bibliotecario están efectivamente cargadas en el chat. GitHub→Issues/Actions→runner→CDC/ejecutor local sigue disponible como **alternativa de recuperación y mantenimiento**; no desinstalarlo ni deshabilitarlo por completar la vía directa.
- Conservar los originales del Bibliotecario, `operation_id` estable y comprobación de revisión; no leer credenciales ni usar GitHub para datos personales. No inferir que el canal MCP permite registrar memoria hasta probar una operación propia y autorizada.
- Evidencia y riesgos: consultar inventario fechado 01/11/2026 de `inventariar-skills`; presupuesto marginal 0 € y catalogación/resguardo solo tras permiso específico.
