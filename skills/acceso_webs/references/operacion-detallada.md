# Procedimientos de carga progresiva

Consultar cuando SKILL.md lo indique. Los procedimientos históricos no sustituyen el runbook vigente.

## Catálogo operativo de modalidades (orden orientativo por eficiencia)

**Primera acción ante cualquier incidencia:** consultar [catálogo genérico estructurado](modalidades.json), [selector de modalidades](../tools/selector_metodos.py) y [ciclo de aprendizaje](ciclo-aprendizaje.md). Un nombre de tienda o portal no constituye un método. Las modalidades solo se ejecutan cuando sus precondiciones y permisos están satisfechos.

| Prioridad | Método genérico | Recursos estimados | Seleccionarlo cuando... |
| ---: | --- | --- | --- |
| 0 | **M00_REUSO_VALIDADO**: caché/sesión vigente | Muy bajos | El dato sigue vigente, con origen y cobertura comprobados |
| 10 | **M10_FUENTE_ESTRUCTURADA**: API/feed/exportación oficial | Bajos | La fuente es gratuita, documentada y autorizada |
| 20 | **M20_HTTP_PUBLICO**: HTML/JSON/XML por HTTP | Bajos | Hay contenido público accesible y verificable |
| 25 | **M25_LECTOR_PUBLICO_EXTERNO**: lectura pública externa | Bajos | Caché antigua o lectura pública insuficiente, con permiso y coste cero |
| 30 | **M30_INSPECCION_SELECTIVA**: diagnóstico DOM/JS | Medios | Falta conocer dónde aparece el dato; inspección puntual permitida |
| 40 | **M40_NAVEGADOR_DOM**: navegador JS automatizado | Altos | Se necesita renderizado/interacción y está permitido |
| 45 | **M45_GRABAR_PROCEDIMIENTO_WEB**: BrowserLearn local en Debian | Alto, puntual | Se necesita aprender un recorrido repetible; instalación real, grabación y tratamiento de datos autorizados |
| 50 | **M50_NAVEGADOR_VISUAL**: navegador normal del titular | Altos | HTTP falla o es insuficiente pero hay sesión gráfica autorizada; verificar ventana, URL y contenido |
| 55 | **M55_RECUPERAR_CARGA_TRANSITORIA**: una recarga de página en blanco | Alto, acotado | Tras M50, si no hay HTML visible y no existe desafío ni error de certificado |
| 56 | **M56_RECUPERAR_NAVEGACION_TRANSITORIA**: reintento de URL | Alto, acotado | Sólo una vez, en la ventana autorizada y con URL comprobada |
| 90 | **M90_ALTERNATIVA_OFICIAL**: otra fuente o acción humana | Variables | No hay vía automática autorizada o suficiente |

**BrowserLearn (M45):** para grabar procedimientos humanos repetibles de páginas HTTP/HTTPS, consultar [manual local auditado](browserlearn-laboratorio.md). Es una herramienta **externa instalada en Debian**, no una nueva skill, ni una función de Control Debian o del plugin. Requiere el Chromium separado, consentimiento para la grabación y revisión de datos; no sustituye LAB-AUTH, ni se debe iniciar por una búsqueda puntual. No exportar grabaciones privadas a ChatGPT, Codex o GitHub.

**Capas transversales:** A10 autenticación y sesiones aprobadas (LAB-AUTH cuando exista), A20 verificación de extracción y cobertura, A30 presupuesto cero/límites. Un HTTP 401 no se resuelve como un 403 público. En 429, CAPTCHA, MFA pendiente o acceso no autorizado: **detenerse**, no probar evasiones. Una preferencia de menor coste no sustituye la prueba real del dato.

**Recuperación de carga:** una URL correcta no demuestra página cargada. M55 espera y solo permite un refresco de la pestaña actual, verificando de nuevo dominio, foco y datos; si sigue vacía, informa `RECARGA_ACOTADA_SIN_CONTENIDO`. No reintenta ante CAPTCHA, MFA ni errores de certificado.

**Aprendizaje obligatorio:** si falla un método, diagnosticar la capa exacta, intentar el siguiente método elegible del catálogo y, solo ante una capacidad no cubierta, diseñar y probar un mecanismo **con nombre neutro**, añadirlo al catálogo, sus pruebas y el consumidor real. Las variantes específicas de un sitio se documentan en ese proyecto. El selector es declarativo: una nueva entrada válida con señales y capacidades pasa a estar disponible sin añadir condiciones al código. No declarar universalidad por una prueba en un único sitio.


## Estrategia universal para portales, sesiones y aplicaciones web

**Principio:** generalizar mecanismos, no rutas, nombres de botones, códigos de error ni peculiaridades de una plataforma. No asumir que lo observado en un proyecto funcionará en otros: plantear hipótesis y validarlas con una prueba mínima.

### Árbol de diagnóstico reutilizable
1. **Recuperación:** identificar evidencias, capturas, versión de código, rutas ya examinadas, errores y resultados anteriores. Reutilizar y sanear los datos; no repetir búsquedas o ejecuciones.
2. **Contexto de acceso:** distinguir sesión existente de inicio de sesión, pestaña de navegador, WebView, navegador remoto, cliente HTTP y runner. Verificar continuidad de la sesión autorizada antes de reiniciarla. Conectividad de red, sesión autenticada y autorización de datos son propiedades diferentes.
3. **Interfaz adaptativa:** ante controles aparentemente ausentes, comparar viewport, modo móvil/escritorio, DOM accesible, scripts y navegación responsiva, sin concluir de inmediato que falla la autenticación.
4. **Identidad y redirecciones:** verificar el circuito permitido de login/federación, renovación de sesión, expiración, redirecciones y restricciones CSRF. Usar acceso interactivo del titular y mecanismos oficiales; no exportar cookies ni tokens a entornos de terceros.
5. **Transporte y contenido:** distinguir DNS/red, HTTP, redirecciones, documento HTML, carga JavaScript, peticiones autorizadas y extracción del dato final. HTTP 200 verifica una respuesta, no la presencia del dato ni que una API esté habilitada.
6. **Extracción:** comprobar el dato objetivo, campos, paginación y cobertura, formatos de archivo, MIME, tamaño, apertura, duplicados y errores parciales. Validar cada formato y acción por separado; no generalizar éxitos.
7. **Pruebas con hipótesis:** aislar la capa que falla; conservar un conjunto mínimo de evidencias saneadas y crear fixtures locales sin datos reales. Agrupar pruebas y ejecutar una sola validación remota cuando realmente haga falta; repetir únicamente con hipótesis nueva.
8. **Operación eficiente:** una vez demostrado el método, construir un conector mínimo, incremental, con caché, límites y métricas. Preferir las vías más ligeras, estables y autorizadas que recuperen la información completa.

### Decisión por coste total
Aplicar la tabla M00–M90 y `tools/selector_metodos.py`; validar disponibilidad, permisos, cuota gratuita y **datos recuperados** antes de subir de coste. El selector recomienda, no navega ni acredita éxito.

### Autenticación con LAB-AUTH (cuando exista en Debian)
Si la web exige inicio de sesión, comprobar antes si ya hay sesión autorizada o conector oficial. Con petición del titular y LAB-AUTH disponible, recuperar su expediente y manuales, verificar el adaptador del portal y ejecutar sólo las pruebas necesarias; hacer login únicamente con aprobación para ese portal. No transferir secretos al chat ni confundir sondeo de formulario con autenticación real. Seguir la [ruta LAB-AUTH](lab-auth.md) y coordinarla con la recuperación visual si el acceso público está bloqueado.

### Ejecución programada con sesión autenticada

Para tareas desatendidas, aplicar el [protocolo de autenticación, ejecución y entrega](automatizacion-lab-auth.md). Distinguir recogida local, lectura MCP y notificación; nunca confundir autorización interactiva con ejecución programada verificada.

### Recuperación visual autorizada
Si HTTP 403 con desafío o WebDriver sin contenido, **activar la recuperación visual integrada**, no anotar simplemente "bloqueado". En Debian, el módulo reutilizable `tools/navegador_visual.py` abre Firefox ESR normal, verifica origen, ventana, propietario y foco; recupera el HTML renderizado mediante la selección de página de X11 sin usar cookies fuera del navegador. Consumir su resultado con el adaptador de cada web y comprobar las fichas; nunca equiparar contenido copiado a stock o entrega confirmados. Si no hay X11/consentimiento o la web exige CAPTCHA, cerrar como BLOQUEADO, sin evasión. Seguir el [protocolo reutilizable](recuperacion-visual.md).

### Criterios verificables de finalización
No aceptar «se abre la página», «el botón es visible», «HTTP 200» o «workflow verde» como prueba del objetivo final. Confirmar registros esperados, integridad, cobertura real, tratamiento de adjuntos, resultados de las acciones y trazabilidad de errores. Distinguir evidencia comprobada de conjetura. Documentar mecanismo, coste por consulta, número de iteraciones, límites, fallos conocidos y forma de recuperación.

### Transferencia de aprendizaje
Tras resolver cualquier sitio: ejecutar `references/ciclo-aprendizaje.md`. Convertir el bloqueo en una señal genérica y una modalidad reutilizable **solo si es distinta**; guardar particularidades de páginas, selectores y expedientes fuera de esta skill. Registrar prueba, coste, límites y regresión.
