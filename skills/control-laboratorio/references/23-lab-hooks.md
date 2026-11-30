# LAB-HOOKS — control de trabajos y trazabilidad

## Alcance efectivo
ChatGPT normal: Control Debian registra automáticamente las llamadas MCP observadas. No hay acceso a eventos internos de selección de skills ni al final de todas las conversaciones. La inactividad no equivale a cierre. LAB-HOOKS revisa localmente el registro, integridad, capacidad, servicios y criterios de trabajos vinculados cada dos minutos aproximadamente (temporizador systemd de usuario). No envía mensajes, no reintenta operaciones inciertas y no concede permisos.

## Inicio, recuperación y cierre
1. Para un trabajo no trivial del laboratorio, localizar el expediente real y recuperar su contexto. Descubrir las herramientas disponibles. Si existe `debian_lab_hooks_estado`, consultar estado agregado, o indicar `task_id` e `include_context: true` para un trabajo ya vinculado. Si el catálogo de ChatGPT no se ha refrescado, no inventar la herramienta: usar la terminal revisada de Control Debian si está autorizada.
2. Para trabajos duraderos con criterios verificables, crear un plan y recibos mediante el verificador de ingeniería. Vincular explícitamente ID de tarea, expediente y bundle bajo proyectos; no vincular por semejanza de palabras. El bundle usa `plan.json` y `receipts.json`. En el workspace operativo de Control Debian, el CLI local es `python3 -B lab_hooks_tasks_v1.py begin ID EXPEDIENTE RUTA_RELATIVA`. Solo registrar con permiso aplicable; la vinculación no concede autorización de otras acciones.
3. Reanudar mediante `resume ID`; revisar con `review ID` o `scan`. Verificar evidencia, no solo el resultado de protocolo. No declarar cierre si faltan criterios. `finish ID --confirm-reviewed` archiva el seguimiento solo si todas las evidencias pasan y tras revisión expresa; no cierra por sí mismo el expediente.
4. Si hay una llamada incierta, reconciliar su efecto antes de cualquier reintento. Los hashes de prefijo detectan cambios respecto a una línea base local, no son una firma externa inviolable. El observador puede tener huecos. Respetar límites de almacenamiento y no borrar evidencias automáticamente.

## Agentes
- Codex: 14 eventos aprobados y probados con Codex nativo 0.171.0 y proveedor simulado local aislado; comprobar de nuevo tras cambios; comprobar estado efectivo y confianza con `/hooks`. No usar bypass ni editar archivos de confianza. Avisos de cierre limitados a uno por turno y solo para trabajos vinculados; sin bloqueo o continuación automática. Tokens solo si el evento los proporciona, no equivalen a coste.
- Goose: complemento de hooks en el proyecto local, y observación de su MCP existente. Distinguir llamadas reales del MCP, pruebas nativas con proveedor simulado y uso real de un modelo. No cambiar proveedor o habilitar gasto por defecto.
- Igor: instrumentación de su canal existente, sin ampliar operaciones permitidas. Las entradas y salidas observadas no acreditan por sí solas la corrección del resultado.
- No asumir que una nueva herramienta del servidor está visible en un chat abierto ni que Work/Free tienen idénticas capacidades.

## Diagnóstico y mantenimiento
Consultar `systemctl --user is-active lab-hooks-watchdog.timer` y el resumen privado `~/.local/state/control-laboratorio/lab-hooks-v1/latest.json` mediante el canal autorizado. No registrar prompts, argumentos, respuestas, credenciales ni claves de seudonimización. Verificar manifiesto de integridad, pruebas y reversión antes de cambiar código. El procedimiento y los scripts están desplegados en el laboratorio; este documento no instala ni ejecuta hooks al leerse.

Fuentes de referencia: https://developers.openai.com/codex/hooks ; https://github.com/aaif-goose/goose/blob/main/documentation/docs/guides/context-engineering/hooks.md .
