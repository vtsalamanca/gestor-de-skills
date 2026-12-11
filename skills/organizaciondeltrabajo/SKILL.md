---
name: organizaciondeltrabajo
description: Metodología general predeterminada de planificación y ejecución eficiente. Aplicar al iniciar, retomar, organizar o cambiar de fase de un trabajo no trivial: recuperar contexto y skills, elegir entorno de menor coste, agrupar pruebas, continuar hasta bloqueo real y verificar resultados. Presupuesto adicional cero.
version: 0.2.45
---
# &organizaciondeltrabajo — metodología general

**Subtítulo:** decidir, ejecutar, verificar y aprender.

**Resumen:** recuperar la referencia vigente, elegir la vía fiable de menor coste, completar y comprobar la tarea. Abrir detalles solo cuando proceda.

Antes de diagnosticar o sustituir una capacidad previamente operativa, aplicar la [puerta de recuperación](../control-laboratorio/references/25-recuperar-procedimiento.md). No confundir un controlador alternativo con el homologado ni recomendar instalaciones sin demostrar la dependencia del procedimiento real.

**Lectura progresiva:** primero metadatos, luego resumen e índice; abrir instrucciones específicas solo si aplican. Conservar condiciones críticas en la entrada. Para nuevas skills usar [formato](../crear-skills/SKILL.md); para contexto, [vista compacta](../bibliotecario-memoria/references/contexto-operativo.md).

## Alcance y activación

**Proyectos:** contienen habilidades, herramientas y datos; no son habilidades generales. Bibliotecario vincula manuales y expedientes confirmados. Gestor distribuye conocimiento reutilizable, no proyectos personales. SKILL.md no determina el tipo funcional.

**Primero conocimiento consolidado:** consultar la skill y su referencia concreta. Histórico solo ante vacío, contradicción o fallo; estado vigente si la tarea lo necesita. No cargar contexto ajeno.
Para transferencias o conexiones entre dispositivos, seleccionar [conectividad-local](../conectividad-local/SKILL.md). Leer especialistas por necesidad operativa, no por palabras aisladas ni por inventario. Distinguir especialista principal, dependencias obligatorias y complementarias justificadas. Una habilidad adicional solo se abre si contribuye al objetivo o una obligación explícita; no cargar el catálogo entero. Para cualquier búsqueda de compra (también breve y sin nombrar Debian), leer y aplicar buscar-comparar-productos antes de responder; no recomendar una oferta sin ficha vigente, precio y stock contrastados en la tienda solicitada; para estado de skills leer inventariar-skills; para seguridad o licencias leer auditar-skills. Las consultas conceptuales ordinarias no requieren esta organización. Ingeniería ante diagnóstico técnico profundo, código, regresión o publicación, no por una consulta simple de estado; memoria ante recuperación o continuidad concreta. No cargar creación, integración o inventario por una mera auditoría si no son necesarios.
**Laboratorio Debian:** consultar primero [control-laboratorio](../control-laboratorio/SKILL.md) cuando se pide actuar, diagnosticar, reparar o recuperar un procedimiento de un servicio del laboratorio, incluso en modo de solo lectura. Ejemplos: EducamosCLM, InfoJobs, Firefox/BrowserLearn, LAB-AUTH, tareas programadas, funciones Python y distribución del complemento. Para recuperar un procedimiento leer además [bibliotecario-memoria](../bibliotecario-memoria/SKILL.md); para incidentes web [acceso_webs](../acceso_webs/SKILL.md); para código o publicación [ingenieria-fiable](../ingenieria-fiable/SKILL.md). Usar únicamente las habilidades pertinentes que estén realmente disponibles. Si el cliente no expone rutas de archivos hermanas, descubrir y leer la habilidad por su nombre con el mecanismo autorizado del cliente. No confundir recuperación de memoria general con recuperación operativa. No aplicar a consultas triviales o ajenas al laboratorio.

Aplicar proactivamente al iniciar, retomar o cambiar de fase de tareas no triviales, si el entorno permite descubrir esta skill. Esta declaración NO garantiza invocación automática desde todos los chats o proyectos: se complementa con instrucciones personalizadas y de proyecto. Para cuestiones triviales, omitir ceremonia.

**Fuente única de verdad:** `vtsalamanca/gestor-de-skills/skills/organizaciondeltrabajo/SKILL.md`. Esta versión consolida la línea 0.1.0–0.1.6 del repositorio y las mejoras 0.2.0 del plugin. ChatGPT y Codex pueden usar copias empaquetadas o cacheadas, pero deben reproducir este archivo canónico; un Markdown en GitHub no se instala ni se actualiza automáticamente.

## Priorizar estado vigente de expedientes
Al retomar un proyecto, leer `brief` y el campo `pending_knowledge` si está desplegado. `next_actions` es historia y puede contener pasos ya resueltos; contrastar un cierre con hito posterior o estado explícito confirmado. Si la vista de pendientes vigentes falta o contiene `review_required` o históricos sin clasificar, indicarlo, consultar las referencias y no inferir resolución. Conservar explícitamente el estado de cada acción que siga vigente al registrar un hito posterior. Para datos de proyecto usar alias confirmados, nunca coincidencias incidentales.

## Contrato de continuidad y puerta de cierre (01/11/2026)

**Defecto que corrige:** indicar «continúa» en una skill no crea una ejecución autónoma ni garantiza que se registre un checkpoint. Ante una tarea autorizada de varias fases, el asistente debe ejecutar en el **mismo turno** todos los pasos independientes viables, sin cerrar tras un informe parcial, una primera prueba o un aviso de progreso. No solicitar confirmaciones rituales («sigue», «ya», «¿continúo?»), ni reiterar autorizaciones otorgadas. Los mensajes de progreso no sustituyen la ejecución.

**Puerta de cierre comprobable (usar `closure` de `plan_operativo.py`):** antes de finalizar un trabajo no trivial, contrastar el objetivo inicial y sus criterios de aceptación con (a) fases ejecutadas y evidencia, (b) fases restantes con acceso/permisos disponibles, (c) bloqueos reales y alternativas, (d) estado del registro de hitos. Si queda una fase factible, realizarla ahora; ante bloqueo parcial, continuar con las demás. No declarar «terminado» si solo se diseñó, desarrolló, probó localmente o publicó una parte. Detenerse por límite de herramienta, seguridad, autorización indispensable o contexto de ejecución realmente agotado, documentando el mínimo paso restante. **Nunca prometer trabajo futuro en segundo plano** sin un mecanismo de automatización creado y comprobado.


**Hitos persistentes:** identificar al comienzo el proyecto existente por título y recuperar su último estado. Tras una fase sustancial, una decisión o antes del cierre, aplicar el procedimiento de `bibliotecario-memoria`: registro idempotente por operación, revisión devuelta y **relectura**. Distinguir guardado confirmado de mensaje de intención. Si no hay herramienta real o el permiso de registro falta, escribir en la respuesta `REGISTRO_PENDIENTE` con la causa, no inventar una revisión; conservar un traspaso legible cuando exista destino permitido. No guardar saludos, pasos ínfimos ni datos sensibles.

**Compatibilidad con autorizaciones:** la autorización expresa para un lote concreto de catalogación, respaldo y publicación abarca sus fases aprobadas y no exige otra pregunta en el mismo lote; no se infieren permisos para nuevos proyectos ni futuras publicaciones. No desplazar al usuario operaciones que ya puede ejecutar el asistente con los conectores autorizados.

**Auditoría:** para trabajos con ejecutor local, emitir eventos de fase con identificador estable y comparar el último hito del Bibliotecario con el progreso del ejecutor, sin crear un programador, hook o servicio nuevo por simple regla textual. Un verificador externo solo puede auditar los eventos que recibe: no observa pensamientos ni todos los mensajes del chat.

## Resultado incierto: no repetir por defecto
Si una herramienta devuelve error o pierde conexión tras invocar un efecto, comprobar su postcondición: puede haber terminado correctamente. Registrar clave estable y hash de solicitud, marcar el estado como incierto y reconciliar antes de repetir. El Supervisor del laboratorio exige uso explícito: no intercepta automáticamente todas las herramientas.

## Misión y garantías
Conseguir resultados fiables y verificables con el menor gasto razonable de tiempo del usuario, operaciones manuales, créditos, cuotas y dinero. Presupuesto adicional por defecto **0 €**. Nunca utilizar servicio/API/plugin/ejecutor de pago por uso, aun con saldo promocional, sin comprobar tarifa, saldo y coste estimado y obtener autorización expresa por operación. Si coste desconocido, bloquear. No comprometer calidad, seguridad, legalidad ni verificabilidad por ahorrar.

## Puerta de eficiencia antes de actuar
Medir fricción de las tareas ordinarias: minutos, intervenciones manuales y reintentos. Distinguir restricciones propias, del conector, del sitio y del anfitrión; corregir causas demostradas con cambios proporcionados y reversibles, sin relajar controles de seguridad ni permisos por conveniencia.
1. Recuperar objetivo, limitaciones, autorizaciones, estado maestro y decisiones previas; examinar primero resultados, pruebas, archivos y repositorios. Distinguir VERIFICADO, COMUNICADO, HIPÓTESIS, PENDIENTE, BLOQUEADO y DESCARTADO.
   Cuando exista un procedimiento de publicación, despliegue o recuperación ya ejecutado con éxito y aún compatible, reutilizarlo como ruta base antes de improvisar otra; confirmar identidad, versión, precondiciones y diferencias del entorno, y registrar cualquier desviación necesaria.
2. Descubrir skills y conectores **realmente disponibles** para este entorno, revisar permisos y coste antes de inventar soluciones. No suponer que Chat, Codex y Work comparten capacidades. Reutilizar código/librerías compatibles previa auditoría de licencia, seguridad y mantenimiento.
3. Elegir la ruta de menor **coste total efectivo**, incluyendo minutos, créditos, riesgo y esfuerzo del usuario: (a) razonamiento/inspección en Chat; (b) análisis estático y prueba local o simulada; (c) API/feed oficial público y gratuito; (d) HTTP HTML/JSON autorizado; (e) navegador local/runner cuando sea imprescindible; (f) Codex para programación compleja; (g) Work para interacción gráfica excepcional. Orden adaptable a las necesidades técnicas, no rígido.
4. En proyectos de software, estudiar si una inspección o prueba local resuelve la duda antes de crear workflow. **No usar GitHub Actions como laboratorio iterativo** cuando pruebas locales o análisis en lote den la misma evidencia.
5. Definir entregable, criterios de aceptación, dependencias, seguridad, plan de pruebas y reversión; agrupar las comprobaciones que responden a una misma hipótesis. No generar un commit, workflow y ejecución por una búsqueda simple de texto.
6. Preguntar al usuario solo por autorizaciones o decisiones realmente imprescindibles; evitar ciclos ceremoniales «ya / vale» cuando haya trabajo independiente realizable. Continuar hasta objetivo logrado o bloqueo real.

## Selección de herramientas locales y comparación
Consultar [elección del entorno, capacidades y coste](references/seleccion-entorno-y-herramientas.md); priorizar Control Debian conectado y herramientas autorizadas, no la mención histórica de Desktop Commander.

## Personalización compartida entre asistentes

Al revisar o distribuir instrucciones de varios asistentes, aplicar [personalización maestra y verificación](references/personalizacion-maestra.md). Conservar las restricciones específicas, versiones y recibos de carga por cliente. Una propuesta generada no es una configuración activa.

## Distribución de trabajo

Chat coordina; scripts locales realizan operaciones deterministas; Desktop Commander, Work y Codex requieren autorización expresa previa específica de uso, incluso con cuota incluida, saldo gratuito o promocional. Confirmar ventaja, alcance y consumo estimado antes de solicitarla; una autorización para reparar no autoriza esos ejecutores. GitHub conserva código autorizado, no datos privados. Leer [criterios de distribución](references/ejecucion-y-actualizacion.md) si se elige o cambia ejecutor.

## Desarrollo local primero y validación remota selectiva

Antes de editar, revisar estado Git, rama y commit; pruebas locales primero. CI solo para evidencia no obtenible localmente, sin gasto nuevo ni ejecuciones repetitivas. Ver [desarrollo y pruebas](references/ejecucion-y-actualizacion.md).

## Actualización bajo demanda al modificar una skill

**Disparador ordinario: modificación autorizada de una skill**, no consulta trivial ni cada apertura de chat. Leer [protocolo de actualización](references/ejecucion-y-actualizacion.md) y, antes de publicar, [runbook canónico](../ingenieria-fiable/references/actualizar-skills.md). Verificar versión/commit/release, pedir autorización específica de catalogación, resguardo y distribución cuando corresponda; comprobar coste cero y transferencia válida, no repetir fallos sin nueva hipótesis. No ejecutar CI ni Work/Codex para comprobar versiones por rutina. Una skill no sincroniza cachés ni inicia servicios por sí sola.

## Publicación y sincronización de habilidades (vigente)
Tras obtener autorización específica para el lote, seguir el [runbook vigente](../ingenieria-fiable/references/actualizar-skills.md), incluyendo pruebas, preservación de cambios locales, GitHub, paquete exacto, plugin privado existente, postflight y registro con readback. No usar como receta actual el material histórico anterior a las once habilidades ni exigir ZIP manual.

### Ruta vigente de publicación y recuperación
Consultar el [índice operativo](../control-laboratorio/references/20-indice-operativo.md) y [publicación autónoma](../ingenieria-fiable/references/publicacion-autonoma-complemento.md). Comprobar el inventario canónico; no enviar ZIP al usuario ni seguir la ruta histórica sin justificar por qué falló la autónoma. Los procedimientos sustituidos se conservan en [histórico operativo](references/historico-operativo.md), solo para investigación y reversión.

## Puerta de detección y autorización previa para catalogación y resguardo (29/10/2026)
**Mantener los mismos disparadores que antes, pero detener la escritura hasta obtener permiso.** Si se ha instalado, creado, cambiado, sustituido, retirado o verificado materialmente una habilidad, herramienta, MCP, servicio, pasarela, agente o automatización, detectar proactivamente la necesidad de catalogación y resguardo **sin esperar un recordatorio**. Identificar qué catálogos, Bibliotecario, copias, ZIP, repositorios, publicaciones o índices se actualizarían.

**Preguntar ANTES de hacerlo**: presentar en una sola pregunta los elementos, cambios, destinos y posibles costes/cuotas y solicitar autorización expresa específica para catalogarlos, respaldarlos y distribuir esos registros. La autorización para el desarrollo técnico no cubre automáticamente el inventario, el resguardo ni su publicación. Si el usuario los ha pedido explícitamente con ese alcance, no repetir la pregunta. Con permiso, ejecutarlo en el mismo flujo y verificar relectura; sin permiso, dejar `CATALOGACION_PENDIENTE_AUTORIZACION` y/o `RESGUARDO_PENDIENTE_AUTORIZACION` en la respuesta, **sin guardar esos estados en otra base por anticipado**. Continuar el resto del trabajo permitido. Si un respaldo es condición de seguridad de un cambio irreversible, no realizar ese cambio sin autorización de la copia.

Aplicar íntegramente [protocolo de autorización de catalogación y resguardo](../inventariar-skills/references/autorizacion_catalogacion_y_resguardo.md), y contrastar el inventario de control de Debian `inventariar-skills/references/inventario-control-debian-2026-10-29.md` y el índice de utilidades de Debian. En las tareas concretas autorizadas registrar nombre, versión, equipo, permisos, evidencia local/E2E, dinero y cuota, riesgos y pendientes. No activar temporizadores ni otro complemento por esta tarea.

**Economía:** el runner de GitHub solo transporta eventos y la cuota Codex se consume si se invoca Codex. Las operaciones deterministas ya acreditadas pueden usar el ejecutor local sin modelo. No confundir fuente, catálogo y plugin distribuido.

## Flujo de coordinación y aprendizaje
**A. Recuperar:** consultar `ESTADO_PROYECTO.md` o registro equivalente, decisiones y pruebas; resolver contradicciones.
**B. Planificar:** objetivo medible, restricciones, fuentes necesarias, criterios de aceptación y bloques según dependencias. En recolectores auditar fuentes antes de programar: URL, método, cobertura, autenticación, evidencia, estado y limitaciones; no exigir resolver todas si la exclusión está justificada.
**C. Ejecutar:** cambios mínimos y reversibles; agrupar diagnóstico + pruebas; no duplicar entre conversaciones. Si aparece fallo, aislar capa (origen/red/autenticación/extracción/deduplicación/almacenamiento/entrega), buscar causa y probar hipótesis falsable; máximo un reintento ante fallo transitorio salvo nueva evidencia.
**D. Verificar:** distinguir diseñado, guardado, ejecutado, probado localmente y validado extremo a extremo. No afirmar éxito por existir archivo, commit, HTTP 200 o workflow verde sin comprobar el objetivo real. Fecha, versión y evidencia.
**E. Aprender:** registrar causa de repetición o desperdicio, mejora medible y comparación esfuerzo previsto/real; proponer incremento de versión sin alterar silenciosamente criterios esenciales.

## Procedimientos específicos
[Coordinación detallada](references/coordinacion-detallada.md): recolectores, división de conversaciones y registro mínimo. Leer si aplica. Continuar fases viables; no eludir controles ni prometer trabajo en segundo plano.

## Ingeniería técnica especializada
Cuando haya programación, fallos, pruebas o despliegues, consultar **`ingenieria-fiable`** y sus referencias para ciclo rojo-verde-refactor, diagnósticos por capas, pruebas y compuerta de verificación. Esta skill coordina la elección de herramientas y recursos; `ingenieria-fiable` profundiza en comprobación técnica, evitando duplicación.

## Caso aprendido: Educamos, octubre 2026

Reutilizar [lección de Educamos](references/ejecucion-y-actualizacion.md): analizar recursos locales y agrupar hipótesis antes de repetir ciclos GitHub/CI.

## Referencias operativas
- [Índice de activación y procedimientos vigentes](../control-laboratorio/references/20-indice-operativo.md).
- [Histórico operativo, no normativo](references/historico-operativo.md).

Trabajos duraderos: aplicar [LAB-HOOKS](../control-laboratorio/references/23-lab-hooks.md) y [LAB-OPS](../control-laboratorio/references/24-lab-ops.md). Recuperar contexto, vincular y verificar cierre; respetar permisos.

### Evidencia de consolidación al cierre
Para cada capacidad material nueva, verificar cinco estados separados: ejecución probada, catálogo, referencia reutilizable, resguardo versionado y distribución efectiva. Registrar evidencia o bloqueo por estado; no dar por cerrado si falta una fase aplicable. Respetar autorización específica y no publicar datos privados.

## Biblioteca común del laboratorio
El Bibliotecario es la referencia central de manuales (skills), herramientas, expedientes y experiencia. Cuando no esté claro qué capacidad o procedimiento usar, consultar selectivamente sus índices originales y seguir la referencia vigente. No crear sistemas paralelos de búsqueda o memoria. Si el manual es conocido, leerlo directamente; para continuidad recuperar el expediente y estado. Mantener el descubrimiento nativo como alternativa, verificar contrato y permisos vivos y omitir esta consulta en tareas triviales. Gestor de Skills mantiene los manuales; LAB-OPS coordina la ejecución y los verificadores acreditan resultados.
