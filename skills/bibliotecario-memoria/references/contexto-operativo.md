# Contexto operativo compacto y traspaso referencial

**Subtítulo:** consultar referencias y estado sin cargar todo el expediente.

**Resumen:** delimitar el trabajo, leer lo imprescindible, conservar procedencia y comprobar vigencia y permisos.

Implementación local propia, `tools/contexto_operativo.py`, integrada por `deploy_local_bibliotecario.py`. No crea almacén adicional, no cambia la SQLite ni transmite permisos. Usa el ID exacto del expediente ya identificado; comprueba la revisión y la vista de pendientes antes y después de leer los checkpoints. Los estados históricos sin revisar no se convierten en acciones abiertas.

Ejemplo de solicitud local a interfaz_chat.py:
```json
{"action":"compact_context","work":"ID_CONFIRMADO","budget_chars":6000,"include_text":false}
```
Con include_text verdadero solo para lectura local autorizada, devuelve parte de los registros, no una memoria completa. El filtro de secretos es parcial. Conservar los datos privados en Debian. Los hashes de contenido tampoco son firmas ni autorización.

Para traspasar: context_handoff con work, budget_chars, sender, recipient; conservar el sobre por un canal permitido. El receptor solicita context_reconcile con work, recipient y envelope. Si cambió el expediente, falta un registro esencial, no coincide la referencia o se truncaron pendientes, devuelve recovery_required. Releer y verificar antes de actuar. Nunca usar un recibo como permiso.

Comprobación: prueba sintética de aislamiento de proyectos, revisión obsoleta, omisión de esenciales, redacción parcial, integridad, conflictos y presupuesto; prueba local mediante dos invocaciones independientes de la interfaz. No acredita que ChatGPT, Codex, Work o Goose consuman automáticamente el paquete.

## Almacenar con encabezado
En nuevos hitos relevantes, conservar el texto original en el mismo registro: `Título: ...`, `Subtítulo: ...`, `Resumen: ...` en tres líneas, línea vacía y detalle. Límites 80, 120 y 300 caracteres respectivamente; sin secretos. No migrar ni inventar resúmenes históricos. El resumen no sustituye restricciones o evidencia.

La candidata local ofrece `contexto_operativo.preview(snapshot, budget=2000)`: referencias y encabezados explícitos que caben en el presupuesto. Los registros antiguos quedan referenciados; los detalles no salen. Estado `orientation_only`: revisar vigencia y restricciones antes de actuar. No es un sobre de traspaso ni una operación desplegada de interfaz_chat.


## Operaciones de recuperación y registro

Aplicar siempre la excepción de autorización previa de [SKILL.md](../SKILL.md): los ejemplos de creación, registro, resguardo y distribución de habilidades o herramientas requieren permiso específico del lote; no constituyen autorización. La recuperación de solo lectura y el registro de proyectos ordinarios se rigen por sus permisos aplicables.

### Consulta transversal de pendientes
Si no se nombra expediente, no inventar ID ni llamar a continuidad con uno arbitrario. Consultar la vista paginada de trabajos y pendientes mediante tools/knowledge_status.py; completar páginas o declarar cobertura parcial. En Debian, ejecutar desde el repositorio canónico: `python3 skills/bibliotecario-memoria/tools/knowledge_status.py $HOME/bibliotecario-piloto/piloto.sqlite3 --limit 20 --offset 0`. Usar next_offset hasta null; informar errores y acciones truncadas.

### Búsqueda actual por proyecto y vigencia (23/11/2026)
La implementación canónica verificable está en [tools/busqueda_fts5.py](../tools/busqueda_fts5.py), desplegada como `busqueda.py` en el Bibliotecario local. El `find` de `interfaz_chat.py` emplea SQLite FTS5 en memoria, ranking con prioridad de título y `scope` opcional. Cuando una palabra aparezca en proyectos distintos (p. ej. InfoJobs en Goose), usar `{"action":"find","title":"InfoJobs","scope":"Buscar-Curro"}` y comprobar el título/ID antes de recuperar. El índice FTS no modifica las tablas persistentes; la búsqueda es **léxica**, no semántica. La procedencia y la versión probada deben confirmarse mediante `brief` y el documento original, no inferirse del score. Si FTS5 falta, la función usa búsqueda `LIKE` literal con ámbito y prioridad de título; nunca devuelve una coincidencia como prueba de ejecución.

### Pendientes vigentes y vinculación de proyectos (23/11/2026)
- Código canónico del estado de pendientes: [knowledge_status.py](../tools/knowledge_status.py). El despliegue idempotente con backup y verificación está en [deploy_local_bibliotecario.py](../tools/deploy_local_bibliotecario.py); por defecto se limita a previsualizar. Las revisiones y checkpoints originales son inmutables; un pendiente se marca `open|blocked|resolved|superseded` solo mediante `knowledge_transition` con identificador idempotente y **checkpoint posterior del mismo expediente** cuyo tipo valide la afirmación. Para `superseded` se exige otro `next_action` sustitutorio. Acciones antiguas sin clasificación quedan `historical_unreviewed`, no se presumen abiertas; únicamente las del último checkpoint se consideran provisionalmente abiertas. Nunca cerrar por similitud semántica, por la fecha ni por mensajes del agente sin evidencia. Consultar `knowledge_pending`; `next_actions` permanece como historial, **no lista vigente**. Si quedan sin clasificar, `review_required=true` y `review_actions` devuelve una página de candidatos con revisión, ordinal, huella y estado histórico (no son órdenes de ejecución). Para continuar la revisión usar `{"action":"knowledge_pending","work":"ID_REAL","limit":10,"review_offset":10}` con el valor real de `next_review_offset` hasta null. Un nuevo resultado no resuelve acciones anteriores. El paquete compacto permanece incomplete mientras exista revisión histórica pendiente. Los dos escritores semánticos existentes declaran cada nuevo next_action como open en la misma transacción del checkpoint; solo se aplica a nuevas declaraciones, no a históricos. El registro inicial no acredita ejecución. Para históricos, clasificar con evidencia explícita mediante knowledge_transition; sin reabrirlos en bloque.
- Alias de ámbitos explícitos: [vinculos_contexto.py](../tools/vinculos_contexto.py). La clave `scope` puede coincidir con título o alias previamente confirmado en la SQLite privada de proyectos. Un alias no autoriza acceso nuevo y no se publica con datos personales; si no existe, devolver lista vacía, nunca adivinar.
- Para `brief` utilizar `pending_knowledge` cuando el despliegue local lo devuelva. Los estados y las relaciones no se sincronizan automáticamente a nuevos chats por instalar esta skill: hay que leerlos mediante el canal real del Bibliotecario. Un `blocked` no equivale a un `resolved`.

### Protocolo exigible de registro verificado y continuación (01/11/2026)

1. **Identificar, no adivinar:** si están disponibles, ejecutar `debian_bibliotecario_buscar({title})`; contrastar título exacto y contexto, usar su ID de trabajo devuelto. A continuación `debian_bibliotecario_resumen({work})` para recuperar la revisión y los pendientes. No copiar identificadores reales a skills públicas.
2. **Decidir el hito:** registrar al completar una fase sustancial, al cambiar de fase y antes de cerrar una tarea duradera. Evitar duplicados, secretos y registros vacíos. Para habilidades y herramientas, cumplir la autorización previa específica para catalogación y resguardo; una autorización expresa de lote ya concedida no debe repetirse.
3. **Escribir con confirmación:** `operación de registro visible o interfaz local record_and_brief`, con ID de operación estable e idempotente y tipos permitidos `decision|constraint|verified_result|next_action|failure`. En la interfaz local exigir `write.status=saved` o `duplicate`, `write.revision` entero y un `brief` posterior que acredite los hitos; no asumir que devuelve `readback_confirmed`. Si la herramienta no devuelve estas pruebas, consultar nuevamente el resumen y confirmar que la revisión incorpora el resultado; si sigue dudoso, marcar `REGISTRO_NO_VERIFICADO`.
4. **Continuidad de la tarea:** el registro no sustituye completar fases pendientes en el mismo turno. Solo interrumpir cuando no quede trabajo autorizado y viable, haya impedimento técnico real o sea indispensable la intervención humana. Si el turno finaliza con trabajo pendiente, registrar su estado y siguiente acción cuando sea posible, sin prometer trabajo autónomo futuro.
5. **Diagnóstico sin fingir:** una skill no ejecuta hooks por sí sola y los conectores pueden no estar instalados en otro chat o en Free. Diferenciar herramienta anunciada, herramienta cargada, escritura real y lectura posterior. Si falta acceso, no atribuir al Bibliotecario un guardado que solo consta en la conversación.

**Control de calidad en proyectos con ejecutor:** cuando el ejecutor emita eventos identificables, comparar cada hito sustancial con la revisión y el identificador de operación en SQLite; reportar pérdidas, conflictos y demoras. Esta comparación no rastrea automáticamente todas las conversaciones ni instala servicios de vigilancia.

### Comportamiento al recuperar
1. Identifica el tema real de la conversación, sin suponer ningún proyecto preexistente. Busca con `{"action":"find","title":"TÍTULO"}` mediante `interfaz_chat.py` y comprueba el **título de cada coincidencia**: una mención incidental a un proyecto en otro trabajo no significa que ambos sean el mismo.
2. Si ya existe el trabajo adecuado, reutiliza su ID. Si no existe, consulta el protocolo local y, cuando haya un hito real que guardar, crea el trabajo para **cualquier proyecto** con `python3 /home/labgestor/bibliotecario-piloto/bibliotecario.py create "TÍTULO"`. Utiliza el ID que devuelva. Evita duplicados comprobando primero el catálogo real.
3. No crees registros prefabricados para una prueba de activación autónoma, no uses IDs fijos de ejemplo ni metas un proyecto en el trabajo de desarrollo del Bibliotecario por una simple coincidencia de palabras.
4. Recupera con `{"action":"brief","work":"ID_REAL"}` o `resume` de `/home/labgestor/bibliotecario-piloto/interfaz_chat.py` (petición JSON por stdin).
5. Reutiliza documentos y avances ya registrados sin afirmar que se han comprobado pasos que solo figuran como pendientes.

### Guardado proactivo: dos capas complementarias
- **Documentos:** cuando produzcas un informe, script o material importante, guárdalo en la carpeta del proyecto en Debian y verifica que existe y se puede leer. El Observador indexa cambios de archivos, pero NO crea checkpoints por sí solo.
- **Hitos estructurados:** al completar una fase sustancial, antes de cambiar de tema o al cerrar una respuesta que incluya decisiones importantes, registra un hito **sin esperar una orden específica del usuario**. Incluye la decisión, resultado comprobado, error o próxima acción y la ruta precisa de los documentos relacionados, si existen. No registres cada saludo ni dupliques hitos equivalentes.

Ejemplo (sustituir ID, textos y rutas por datos reales):
`{"action":"record_and_brief","work":"ID_REAL","operation_id":"id-estable-para-este-hito","label":"Fase de trabajo","entries":[{"kind":"verified_result","text":"Resultado comprobado; documento: /home/labgestor/proyectos/.../informe.md"},{"kind":"next_action","text":"Próxima comprobación pendiente"}]}`

El programa crea sesión y revisión atómicamente y devuelve `write.status` y `context.latest_revision`. Confirmar `saved` o `duplicate` y la revisión obtenida; `duplicate` solo es correcto para reintento idéntico con el mismo `operation_id`. Ante errores no afirmar que se ha guardado.

**Precauciones:** guardar solo hitos útiles, no conversaciones completas ni credenciales; verificar rutas antes de registrarlas; no borrar ni modificar proyectos ajenos. La habilidad es una directriz, no un hook de fin de turno: no puede asegurar activación en todos los mensajes ni guardar tras un cierre brusco. La selección espontánea y la ejecución de `record_and_brief` deben verificarse por separado.
