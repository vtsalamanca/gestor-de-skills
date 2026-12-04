# Ciclo de vida del conocimiento y condensación selectiva

**Subtítulo:** conservar lo útil, retirar lo obsoleto y limitar el contexto activo.

**Resumen:** priorizar conocimiento fijado, condensar al cambiar de fase, revisar vigencia y archivar o expurgar solo con evidencia y autorización. Diseño candidato, no política de borrado activa.

## Capas y fuentes únicas
1. Índice: ID estable, título, subtítulo, resumen breve, alcance, estado, versión, fecha de revisión y referencia. Leer metadatos antes del manual. Los índices son derivados y regenerables, no otra fuente de verdad.
2. Procedimiento: una ficha vigente por capacidad en su skill canónica. Regla transversal con condiciones, excepciones, precondiciones y prueba; particularidades en referencias del proyecto.
3. Contexto: objetivo, decisiones, restricciones, resultados, pendientes, efectos inciertos y siguiente paso. Un resumen reemplazable por expediente y fase, ligado a revisión.
4. Histórico: eventos, pruebas y versiones anteriores. Solo ante vacío, contradicción o fallo. No inyectar el corpus ni encadenar resúmenes de resúmenes.

## Formato y presupuesto
Título <=80, subtítulo <=120, resumen <=300 caracteres. Orientación <=2000 y trabajo <=6000 iniciales, ampliables; no equivalen a tokens. Mantener restricciones críticas visibles. Si faltan esenciales, recuperar antes de actuar.

## Condensación por fase
Al concluir un bloque, cambiar objetivo o detectar saturación, reconstruir desde fuentes primarias. Reconciliar revisión, restricciones vigentes, decisiones, pendientes y efectos inciertos. No reabrir tareas cerradas por un resumen. Permisos históricos no transferibles; compactación local no modifica la ventana nativa de ChatGPT.

## Retención propuesta
Datos volátiles: caducidad de fuente/tarea; compras 48 h. Temporales reproducibles: revisión a 7 días. Experiencias no consolidadas: revisión a 30 días; a 90, proponer archivo o expurgo si se acredita falta de utilidad. Desuso no demuestra inutilidad. Proteger hitos únicos, errores relevantes, contradicciones y acciones abiertas.
Conocimiento vigente: no caduca por desuso. Revisar ante cambios de contrato, versión, entorno o 180 días sin contraste en capacidades sensibles. Obsoleto: retirar del índice activo y referir al sustituto. Histórico consolidado redundante: revisar a 90 días tras sustitución verificada. Nunca borrar revisiones inmutables de SQLite sin migración separada que preserve integridad.

## Retirada segura
Separar excluir del contexto, archivar y borrar. Exigir clasificación revisada, procedencia exacta, ausencia de dependencias y retenciones, sustituto cuando proceda y autorización expresa de borrado. Una búsqueda vacía no prueba ausencia. Si se autoriza: plan exacto, cuarentena reversible, recuperación probada y reconciliación antes de expurgar; no acumular copias infinitas.

## Implementación candidata
`tools/ciclo_vida_contexto.py`: `catalog` (skills y referencias mediante `--skill`), `active` (estado derivado), `essentials` (páginas de referencias imprescindibles), `detail` (registro exacto por revisión, ordinal y hash) y `retention` (simulación sobre memorias). `active` y `essentials` aceptan localmente `--review-file` con expediente, revisión y pares source/replacement revisados; no prueba equivalencia semántica ni concede permisos. Sin un reemplazo revisado, preservar restricciones y decisiones, declarar omisiones e incompletitud. No usar la vista como permiso o como resumen semántico automático. El instalador candidato añade operaciones de lectura a la interfaz; no está desplegado. Ante fallo durante aplicación normal restaura archivos; ante interrupción abrupta reconciliar con el manifiesto privado. No purgar datos.

## Validación
Comparar base/candidata en chats nuevos: top-3, continuidad, correcciones, abstención, caracteres/tokens observados, llamadas y tiempo. Exigir cero pérdida de esenciales, cero permisos inferidos y cero eliminaciones en simulación. Evaluar duplicados, referencias, contradicciones, falsos candidatos y restauración en fixtures. No homologar por cantidad de tests.

Fuentes: ECC strategic-compact/continuous-learning-v2; Agent Skills; Anthropic context engineering; Agent Workflow Memory; LightMem; LongMemEval. Plazos y presupuestos son hipótesis locales. No instalar software, crear otra memoria ni activar purgas automáticas en esta fase.
