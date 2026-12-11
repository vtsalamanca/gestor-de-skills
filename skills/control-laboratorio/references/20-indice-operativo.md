# Índice operativo del Gestor de Skills (punto de entrada ligero)

**Revisión:** 2026-12-09 · **fuente:** checkout canónico local `vtsalamanca/gestor-de-skills`; comprobar release publicada por separado. **Evidencia:** L0 documentos y tests en Debian; NO demuestra activación espontánea en nuevos chats ni ejecución autenticada E2E.

**Subtítulo:** catálogo breve de capacidades vigentes.

**Resumen:** seleccionar habilidad y referencia sin abrir manuales ajenos. El índice orienta; la versión instalada y los permisos se verifican aparte.

## Algoritmo de entrada (30 segundos, sin cargar manuales enteros)
1. Identificar la tarea y su proyecto exacto; cargar `organizaciondeltrabajo` si no es trivial.
2. Seleccionar una única skill principal en la tabla; para trabajo de Debian usar antes `control-laboratorio`, y para cambios de software añadir `ingenieria-fiable`.
3. Consultar primero el procedimiento consolidado indicado en este índice y en la skill principal. Bibliotecario: solo estado actual del proyecto o recuperación histórica si falta conocimiento aplicable.
4. Abrir solo la referencia concreta necesaria. Si la tarea retoma un proyecto, verificar su estado actual y pendientes; si es nueva, no recuperar expedientes sin motivo.
5. Ejecutar, verificar efectos y registrar nueva lección con versión, evidencia y `supersedes` explícito. Sin coste extra ni traslado de trabajo al usuario.

## Tabla canónica de enrutamiento
| Skill | Versión fuente local | Activación principal | Referencia | Situación de la prueba |
|---|---:|---|---|---|
| `organizaciondeltrabajo` | 0.2.45 | Planificar/retomar trabajo no trivial | `skills/organizaciondeltrabajo/SKILL.md` | L0 + escenarios |
| `control-laboratorio` | 0.2.35 | Debian/TPM2/Bibliotecario/servicios | `skills/control-laboratorio/SKILL.md y references/14-guia-rapida.md` | L0/L3; E2E total pendiente |
| `bibliotecario-memoria` | 0.3.31 | Recuperar, registrar, releer | `skills/bibliotecario-memoria/SKILL.md` | L0/L3 recuperación probada |
| `ingenieria-fiable` | 0.1.6 | Reparación y pruebas de software | `skills/ingenieria-fiable/SKILL.md y references/actualizar-skills.md` | L0 + escenarios |
| `conectividad-local` | 0.1.4 | Transferencias y conexiones entre dispositivos (LocalSend, Taildrop, Tailscale) | `skills/conectividad-local/SKILL.md` | L0 + sondas LAN |
| `acceso_webs` | 0.5.21 | Web, sesiones, BrowserLearn | `skills/acceso_webs/SKILL.md` | L0 + escenarios |
| `buscar-comparar-productos` | 0.3.23 | Productos, precios, historial público | `skills/buscar-comparar-productos/SKILL.md` | L0 + escenarios |
| `descubrir-skills` | sin versión individual | Buscar alternativas de habilidades | `skills/descubrir-skills/SKILL.md` | L0 |
| `auditar-skills` | sin versión individual | Seguridad/coste/licencia de habilidades | `skills/auditar-skills/SKILL.md` | L0 |
| `crear-skills` | sin versión individual | Diseñar habilidad y tests | `skills/crear-skills/SKILL.md` | L0 |
| `integrar-skills` | 0.1.3 | Compatibilidad, plugin y Codex | `skills/integrar-skills/SKILL.md` | L0 |
| `inventariar-skills` | 0.1.1 | Inventario de versiones y permisos | `skills/inventariar-skills/SKILL.md` | L0 |

| `configuracion-chatgpt` | 0.1.0 | Ajustes del cliente, plugins, MCP, onboarding LUP | `skills/configuracion-chatgpt/SKILL.md` | Candidata: L0/L1; escritura larga no homologada |

## Personalización compartida
Para instrucciones de varios asistentes: `organizaciondeltrabajo` → `references/personalizacion-maestra.md`. Separar generación, aplicación, carga y comportamiento; mantener configuraciones privadas fuera del repositorio.

## Conversaciones independientes
Abrir chats, enviar consultas, recuperar respuestas y contrastar L4-R: `control-laboratorio` → [22-conversaciones-chatgpt.md](22-conversaciones-chatgpt.md), más `acceso_webs` si procede. Apertura, envío único, recuperación visual final y retorno acreditados el 09/12/2026; reutilizar pestañas dentro de una única ventana verificada. Transferencia literal completa solo cuando se verifica por CDC u otro canal autorizado; no confundir comunicación completa con encargo resuelto.

## Enrutamiento obligatorio por intención (mínimos observables)
| Consulta de usuario | Skill principal | Añadir / procedimiento |
|---|---|---|
| recupera respuesta de otra conversacion ChatGPT | `control-laboratorio` | `bibliotecario-memoria` para recuperación de procedimiento; `acceso_webs` si procede; CDC literal en 07-agentes-y-cdc.md |
| abre otro chat | `control-laboratorio` | `comunicacion-chats` si hay delegación; 22-conversaciones-chatgpt.md |
| abrir otra conversacion ChatGPT y recuperar respuesta | `control-laboratorio` | `comunicacion-chats` para transferencia literal; 22-conversaciones-chatgpt.md |
| enviar encargo a otro chat | `comunicacion-chats` | `control-laboratorio` para activación gráfica; 07-agentes-y-cdc.md |
| envia encargo a otro chat por CDC | `comunicacion-chats` | `control-laboratorio`; 07-agentes-y-cdc.md; no activar conectividad-local salvo transferencia entre dispositivos |
| recuperar respuesta de otro chat por CDC | `comunicacion-chats` | `control-laboratorio` para la activación; follow y comprobación literal |
| coordinar varios buzones CDC | `cdc-laboratorio/coordinador-cdc` | `comunicacion-chats`; verificar contratos y alias |
| envia archivo por LocalSend | `conectividad-local` | `control-laboratorio` si opera Debian; verificar receptor |
| actualiza el complemento | `control-laboratorio` | `ingenieria-fiable` → `actualizar-skills.md` vigente |
| publica el plugin sin ZIP manual | `ingenieria-fiable` | `publicacion-autonoma-complemento.md` |
| modifica la personalizacion de ChatGPT | `configuracion-chatgpt` | `organizaciondeltrabajo`; fuente maestra, editor oficial y relectura |
| comprueba las instrucciones personalizadas de ChatGPT | `configuracion-chatgpt` | comparar perfil guardado, no reescribir por defecto |
| actualiza herramientas MCP en ChatGPT | `configuracion-chatgpt` | `control-laboratorio` si hay diagnóstico de servidor; Refresh tools |
| no aparecen las nuevas herramientas MCP en ChatGPT | `configuracion-chatgpt` | `control-laboratorio`; contrastar servidor y catálogo |
| conecta un plugin en ChatGPT | `configuracion-chatgpt` | identidad, plan, autorización y cuenta del proveedor |
| configura ChatGPT Free para el laboratorio portatil | `configuracion-chatgpt` | `organizaciondeltrabajo`, `control-laboratorio` si se prueba Debian |
| autenticar un portal y separar su configuracion del conocimiento general | `acceso_webs` | `bibliotecario-memoria` si se recupera el proyecto; frontera funcional |
| autenticar un portal | `acceso_webs` | `control-laboratorio` si es un portal del laboratorio; no abrir sin permiso |
| repara BrowserLearn | `acceso_webs` | `control-laboratorio` + `ingenieria-fiable` y referencia BrowserLearn |
| comprueba emparejamiento BrowserLearn | `acceso_webs` | `control-laboratorio` obligatorio; ingeniería si hay reparación de código |
| entra en InfoJobs | `acceso_webs` | `control-laboratorio` + LAB-AUTH |
| InfoJobs | `user/busqueda-de-empleo-personal` | `control-laboratorio` |
| busca curro | `user/busqueda-de-empleo-personal` | `control-laboratorio` |
| busca empleo | `user/busqueda-de-empleo-personal` | `control-laboratorio` |
| recupera pendientes del proyecto | `bibliotecario-memoria` | `organizaciondeltrabajo` |
| continua con los pendientes | `bibliotecario-memoria` | `organizaciondeltrabajo` |
| consulta Educamos | `control-laboratorio` | LAB-AUTH y automatizaciones |
| busca oferta en Amazon | `buscar-comparar-productos` | comprobación de vendedor y precio real |
| busca ofertas o histórico de precios | `buscar-comparar-productos` | fichas y fuente histórica; organización si no trivial |
| continúa el trabajo pendiente | `organizaciondeltrabajo` | `bibliotecario-memoria` → buscar/brief |
| qué hemos aprendido sobre FTS5 | `bibliotecario-memoria` | proyecto + procedencia + actualidad |
| Control Debian da error | `control-laboratorio` | Doctor + diagnóstico por capas |
| resuelve los errores AT-SPI | `control-laboratorio` | `atspi-diagnostico.md` + `ingenieria-fiable` |
| necesito una skill nueva | `descubrir-skills` | `auditar-skills`, luego `crear-skills` |
| inventaría herramientas | `inventariar-skills` | autorización específica para escrituras |
| audita estado instalado / versiones | `inventariar-skills` | integrar si verifica cliente; auditar solo si hay examen de riesgos |
| audita seguridad y licencias | `auditar-skills` | inventariar si también se pide catálogo instalado |
| comprueba versiones Codex | `integrar-skills` | marketplace/caché, lectura real |
| redacta pruebas de regresión | `ingenieria-fiable` | tests rojo/verde y postcondición |

## Precedencia y caducidad
- **Vigente**: SKILL.md actual + `actualizar-skills.md` vigente + evidencias verificadas. Un procedimiento viejo nunca reemplaza uno homologado solo porque un buscador devolvió su texto.
- **Histórico**: `actualizar-skills-historico.md`, `historico-operativo.md`, `lecciones-historicas-acceso.md`; consultar solo para investigar incidentes o rollback.
- **Procedencia**: cada corrección debe registrar ruta, commit/version, fecha, prueba, resultado y campo `supersedes` con ruta anterior. Las skills no ejecutan ni garantizan hooks automáticos.
- **Pruebas**: L0 sintaxis/enlaces/índice, L1 selección simulada, L2 lectura real, L3 ejecución autorizada, L4 nuevos chats. No confundir una L1 simulada con selección real del modelo en L4.

## Bibliotecario
Buscar con FTS5 local + prioridad de títulos y parámetro opcional `scope` para filtrar por proyecto (p. ej. `Buscar-Curro`), verificando siempre nombre completo; usar `brief` solo después de resolver ambigüedad. El índice FTS se prepara en memoria y no cambia la base existente. El algoritmo léxico no equivale a una búsqueda semántica.

## Cierre y registro
Si un flujo falla: diagnóstico por capa → solución comprobada → actualización de referencia → marcar anterior como sustituido → prueba de regresión → comprobación de distribución → registro idempotente y relectura.


## Evidencia de nuevas conversaciones y segundo ciclo de mejoras
- El 23/11/2026 el titular aportó informes de **dos conversaciones nuevas**: una validación guiada y otra petición ordinaria de retomar InfoJobs. Ambas declararon selección pertinente y carga 0.4.56. Son **informes facilitados por el usuario**, no trazas MCP independientes accesibles desde el repositorio; valen como indicio L4 acotado, no como ensayo automatizado de 26 casos.
- Banco histórico: [26 casos positivos y negativos](eval_cases.jsonl). Banco prospectivo, 30 casos con roles explícitos: [eval_cases_v2.jsonl](eval_cases_v2.jsonl); la herramienta [evaluador L4](../tools/eval_skill_routing.py) calcula precisión, recuperación y falsos positivos solo al recibir observaciones verificables. Sin observaciones indica `not_evaluated`.
- `brief.next_actions` es el historial; `brief.pending_knowledge` es la vista vigente. Cada resolución/sustitución/bloqueo requiere un hito posterior concreto, sin borrar checkpoint.
- Alias de proyecto y asociaciones de archivos son datos locales privados; código canónico en `bibliotecario-memoria/tools/vinculos_contexto.py`. Nunca publicar rutas privadas o correos.
- Reconciliaciones del Supervisor solo con prueba independiente; los `unknown` no se limpian mediante reintento. Copia y restauración de SQLite no certifican restauración VM.
- Procedimientos ampliados: [auditoría de segunda pasada](21-mejoras-revision-20261123.md).


## Cierre de incidentes Educamos y evaluación independiente · 23/11/2026
- El 20 y 21/11/2026 el servicio diario Educamos terminó con job_returned_error y resultado exit-code, verificado en journal de usuario con ventanas temporales concretas. Los dos registros se cerraron como failed_effects_unknown, no como succeeded ni not_applied. Cero reejecuciones y copia previa del Supervisor SQLite.
- El evaluador eval_skill_routing.py distingue procedencia (user_report o verified_tool_trace), versión e independencia de las conversaciones. Los informes previos 0.4.56 no certifican la versión actual. Los 26 casos están redactados, pero no se han ejecutado automáticamente en 26 conversaciones nuevas desde este chat. Prohibido declarar L4 completo basándose en fixtures o informes ajenos.


El evaluador comprueba integridad del JSONL y correspondencia entre llamadas reales listadas y habilidades declaradas, **pero no dispone de firma de procedencia oficial del servicio ChatGPT**. El operador tiene que comprobar que el archivo proviene de un registro auténtico del chat; una huella SHA-256 no distingue material falsificado de material legítimo.

Desde 0.4.59, el evaluador rechaza trazas vacías y reconoce el identificador `skill://` que devuelve la lectura del complemento privado vigente, además del formato anterior. En un caso negativo, la fuente debe acreditar la cobertura del turno completo, aunque no haya lecturas de habilidades. Una captura parcial o el historial de un conector externo solo acreditan los eventos que muestran. Para puntuar conversaciones de una release anterior con el evaluador corregido, indicar su versión con `--version`.

- LAB-HOOKS: [23-lab-hooks.md](23-lab-hooks.md), observacion, vinculacion explicita, cierre y agentes.

- LAB-OPS: [24-lab-ops.md](24-lab-ops.md), panel, vinculacion, aprendizaje, seleccion y mantenimiento.

## Regresión de capacidades conocidas
Aplicar primero la [puerta de recuperación](25-recuperar-procedimiento.md); no diagnosticar un método alternativo como si fuera el habitual.
