---
name: acceso_webs
description: Acceso web autorizado, autenticación y sesiones, diagnóstico BrowserLearn/Firefox y extracción eficiente; diseño de conectores genéricos. Prioriza verificación de cobertura, bajo consumo y coste adicional cero.
version: 0.5.10
---
# acceso_webs — acceso, extracción y conectores eficientes

## Coordinación para operaciones de nuestro laboratorio
En nuestro contexto, toda comprobación operativa de BrowserLearn (emparejamiento Firefox incluso en solo lectura) exige leer también el manifiesto de control-laboratorio aunque no se mencione Debian, salvo otro entorno explícito. Si la consulta se refiere al Firefox/BrowserLearn de Debian, InfoJobs o un portal ya operado en el laboratorio, abrir también [control-laboratorio](../control-laboratorio/SKILL.md) antes de diagnosticar: la skill de web elige el método de acceso, la de control acredita herramientas, límites y procedimiento local. Si se retoma un incidente anterior, abrir además [bibliotecario-memoria](../bibliotecario-memoria/SKILL.md) y recuperar el expediente. No extender esta regla a consultas web externas sin relación con el laboratorio.


## Propósito
Metodología transversal de investigación de fuentes web, autenticación autorizada, extracción y diseño de conectores. Generaliza el aprendizaje acumulado en proyectos anteriores sin incorporar dependencias, rutas o supuestos exclusivos de una web. La habilidad original «autenticarse» no fue localizada; no se afirma una migración íntegra.

## Frontera entre mecanismo general y conocimiento de dominio

Esta skill es infraestructura transversal: recibe objetivos, restricciones y contratos de extracción declarados por el consumidor. No incorpora inventarios sectoriales, URLs de consulta, selectores específicos de sitios, ubicaciones, taxonomías, criterios comerciales ni reglas de negocio de una tarea. Los procedimientos concretos, adaptadores y evidencias se conservan en el proyecto consumidor, recuperables por su expediente o índice propio.

Al aprender de un caso real, trasladar aquí únicamente el mecanismo generalizable, con parámetros neutros y pruebas sintéticas. Un validador de cobertura recibe los ámbitos y categorías del consumidor; no decide cuáles son aplicables ni interpreta semánticamente los registros de un sector. El proyecto consumidor fija sus exigencias de actualidad, relevancia y aceptación. Antes de integrar cambios, comprobar que el núcleo no depende de ningún portal ni dominio de negocio. No crear una nueva skill sectorial automáticamente: primero mantener un perfil operativo de proyecto y promoverlo solo si existe reutilización independiente demostrada.

## Catálogo operativo de modalidades (orden orientativo por eficiencia)

**Primera acción ante cualquier incidencia:** consultar [catálogo genérico estructurado](references/modalidades.json), [selector de modalidades](tools/selector_metodos.py) y [ciclo de aprendizaje](references/ciclo-aprendizaje.md). Un nombre de tienda o portal no constituye un método. Las modalidades solo se ejecutan cuando sus precondiciones y permisos están satisfechos.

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

**BrowserLearn (M45):** para grabar procedimientos humanos repetibles de páginas HTTP/HTTPS, consultar [manual local auditado](references/browserlearn-laboratorio.md). Es una herramienta **externa instalada en Debian**, no una nueva skill, ni una función de Control Debian o del plugin. Requiere el Chromium separado, consentimiento para la grabación y revisión de datos; no sustituye LAB-AUTH, ni se debe iniciar por una búsqueda puntual. No exportar grabaciones privadas a ChatGPT, Codex o GitHub.

**Capas transversales:** A10 autenticación y sesiones aprobadas (LAB-AUTH cuando exista), A20 verificación de extracción y cobertura, A30 presupuesto cero/límites. Un HTTP 401 no se resuelve como un 403 público. En 429, CAPTCHA, MFA pendiente o acceso no autorizado: **detenerse**, no probar evasiones. Una preferencia de menor coste no sustituye la prueba real del dato.

**Recuperación de carga:** una URL correcta no demuestra página cargada. M55 espera y solo permite un refresco de la pestaña actual, verificando de nuevo dominio, foco y datos; si sigue vacía, informa `RECARGA_ACOTADA_SIN_CONTENIDO`. No reintenta ante CAPTCHA, MFA ni errores de certificado.

**Aprendizaje obligatorio:** si falla un método, diagnosticar la capa exacta, intentar el siguiente método elegible del catálogo y, solo ante una capacidad no cubierta, diseñar y probar un mecanismo **con nombre neutro**, añadirlo al catálogo, sus pruebas y el consumidor real. Las variantes específicas de un sitio se documentan en ese proyecto. El selector es declarativo: una nueva entrada válida con señales y capacidades pasa a estar disponible sin añadir condiciones al código. No declarar universalidad por una prueba en un único sitio.

## Activación
Aplicar cuando haya que investigar un portal, comprender cómo obtener datos, iniciar o mantener acceso legítimo, diseñar un conector, corregir scraping/paginación o mejorar un recolector existente. Coordinar con `organizaciondeltrabajo` e `ingenieria-fiable`.

## Restricciones
- Presupuesto adicional por defecto **0 €**. No ejecutar servicios, APIs ni plugins de pago por uso, incluso con créditos promocionales, sin conocer tarifa, saldo y coste estimado y autorización explícita para esa operación. Si coste incierto, no ejecutar.
- No eludir controles de acceso, CAPTCHA, MFA, bloqueos, permisos ni salvaguardas; respetar privacidad, legalidad y condiciones aplicables. Nunca almacenar credenciales, cookies, tokens o datos personales sensibles en skills, GitHub, logs o ejemplos.
- No confundir una página visible con cobertura completa, ni un resultado HTTP 200 con extracción correcta. Diferenciar documentación oficial, observación, inferencia e hipótesis.
- No habilitar tareas programadas ni conexiones externas persistentes sin autorización.

## Puerta previa de eficiencia
1. Recuperar los conectores, procedimientos y fallos previos, código, estado del repositorio y evidencias para evitar repetir trabajo.
2. Inventariar herramientas **realmente disponibles** (conectores propios, GitHub, Python/HTTP, navegador, Firecrawl u otros) y comparar capacidad, límites, privacidad, fiabilidad, mantenimiento, tarifas, cuota y **consumo computacional**.
3. Elegir el método más ligero que satisfaga los criterios: a) datos oficiales exportables / feed / API pública gratuita y permitida; b) peticiones HTTP de HTML, JSON o XML accesibles; c) análisis selectivo de páginas y JavaScript; d) navegador automatizado para interacción imprescindible; e) herramientas/agentes de investigación o extracción especializados solo cuando den ventaja comprobable y coste autorizado.
4. Priorizar estrategias incrementales: caché validada, ETag/Last-Modified, intervalos prudentes, campos mínimos, paginación acotada, deduplicación, límites de tamaño/tiempo, lotes y reintentos limitados con backoff. Medir peticiones, páginas, tiempo de CPU, memoria, tráfico, minutos runner y esfuerzo humano. Para comparar snapshots de alcance equivalente, consultar [comparación incremental](references/comparacion-incremental.md); no convertir una ausencia no confirmada en baja.
5. Antes de escribir un conector nuevo, comprobar si existe un método o biblioteca reutilizable, y si una inspección local o una captura única de respuestas resuelve la duda.

## Investigación de acceso a una web
Documentar URL de origen, dominio, rutas, estructura, enlaces, mapa de sitio, filtros, parámetros, paginación, contenido estático/dinámico, cambios observados, autenticación necesaria, límites y evidencia. Las API internas observadas en herramientas de desarrollo no se consideran API públicas documentadas: verificar permiso, estabilidad, mantenimiento y seguridad antes de usarlas.

Separar las capas: descubrimiento de URLs, obtención, autenticación/sesión, parseo, normalización, deduplicación, persistencia, informes y alertas. Diagnosticar cada fallo en su capa y no repetir pruebas sin hipótesis nueva.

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
Si la web exige inicio de sesión, comprobar antes si ya hay sesión autorizada o conector oficial. Con petición del titular y LAB-AUTH disponible, recuperar su expediente y manuales, verificar el adaptador del portal y ejecutar sólo las pruebas necesarias; hacer login únicamente con aprobación para ese portal. No transferir secretos al chat ni confundir sondeo de formulario con autenticación real. Seguir la [ruta LAB-AUTH](references/lab-auth.md) y coordinarla con la recuperación visual si el acceso público está bloqueado.

### Ejecución programada con sesión autenticada

Para tareas desatendidas, aplicar el [protocolo de autenticación, ejecución y entrega](references/automatizacion-lab-auth.md). Distinguir recogida local, lectura MCP y notificación; nunca confundir autorización interactiva con ejecución programada verificada.

### Recuperación visual autorizada
Si HTTP 403 con desafío o WebDriver sin contenido, **activar la recuperación visual integrada**, no anotar simplemente "bloqueado". En Debian, el módulo reutilizable `tools/navegador_visual.py` abre Firefox ESR normal, verifica origen, ventana, propietario y foco; recupera el HTML renderizado mediante la selección de página de X11 sin usar cookies fuera del navegador. Consumir su resultado con el adaptador de cada web y comprobar las fichas; nunca equiparar contenido copiado a stock o entrega confirmados. Si no hay X11/consentimiento o la web exige CAPTCHA, cerrar como BLOQUEADO, sin evasión. Seguir el [protocolo reutilizable](references/recuperacion-visual.md).

### Criterios verificables de finalización
No aceptar «se abre la página», «el botón es visible», «HTTP 200» o «workflow verde» como prueba del objetivo final. Confirmar registros esperados, integridad, cobertura real, tratamiento de adjuntos, resultados de las acciones y trazabilidad de errores. Distinguir evidencia comprobada de conjetura. Documentar mecanismo, coste por consulta, número de iteraciones, límites, fallos conocidos y forma de recuperación.

### Transferencia de aprendizaje
Tras resolver cualquier sitio: ejecutar `references/ciclo-aprendizaje.md`. Convertir el bloqueo en una señal genérica y una modalidad reutilizable **solo si es distinta**; guardar particularidades de páginas, selectores y expedientes fuera de esta skill. Registrar prueba, coste, límites y regresión.

## Integración MCP: convertir acceso web en herramientas reutilizables

Consultar [el protocolo de integración MCP](references/integracion-mcp.md) **antes de diseñar, probar o exponer un conector**. Separar adaptador, extracción y contrato MCP; aplicar permisos mínimos, autenticación autorizada, protección de secretos y límites de coste y cobertura. No crear un servidor nuevo si una vía existente basta. Validar por separado contrato local, servidor, cliente real y operación.

## Construcción de conectores reutilizables
Definir contrato de entrada/salida, esquema de campos, procedencia/fecha, errores tipificados, reintentos, checkpoints e idempotencia. Aislar adaptadores por portal y compartir transporte HTTP, validación, normalización y observabilidad. Incluir tests con fixtures sin secretos, ejemplos sintéticos, condiciones de suspensión y alternativa manual autorizada.
La operación diaria debe poder ejecutarse con recursos gratuitos cuando sea viable y sin depender del servicio usado para investigar el portal.

## Evidencias y criterio de verificación
Para cada sitio registrar: fuente | URL | mecanismo | autenticación | paginación/cobertura | campos | consumo por ejecución | herramientas evaluadas | restricciones | prueba y fecha | confianza | próximo paso.
Estados obligatorios: HIPÓTESIS, DOCUMENTADO, PROBADO LOCALMENTE, VALIDADO EN ORIGEN, VALIDADO EXTREMO A EXTREMO, BLOQUEADO. No declarar cobertura total si las páginas o respuestas no se comprobaron exhaustivamente.

## Referencias especializadas
- [Sesiones de navegador, llavero y OAuth](references/sesiones-navegador-llavero-oauth.md) para autenticación real.
- [Patrones de proyectos evaluados](references/patrones-repositorios-evaluados.md): documentación orientativa, no dependencias instaladas.
- [Lecciones históricas de red, sesiones y OAuth](references/lecciones-historicas-acceso.md), subordinadas a la política vigente.
- [Índice para selección de herramientas y habilidades](../control-laboratorio/references/20-indice-operativo.md).

## Aprendizaje y distribución
Al resolver un problema, registrar estrategia validada y métricas, añadir un caso reproducible genérico y extraer patrones a la skill; evitar guardar detalles operativos sensibles del sitio o credenciales. Mantener este repositorio como fuente canónica. Después de cambios, validar, versionar y publicar en el mismo plugin privado y marketplace de Codex cuando existan herramientas/permisos, sin confundir commit con despliegue.

## Lectura publica externa y recuperacion de Debian (M25)
TinyFetch: https://www.tinyfish.ai/pricing (0 EUR, 150 URL/min, 1000/dia; verificar cuota). Solo fetch gratuito, sin secretos, login ni evasion. ttl:0 pide frescura pero no garantiza origen; contrastar contenido y fecha. No sustituye LAB-AUTH ni repara MCP. Ante ERROR_CONECTOR diagnosticar Control Debian y probar la postcondicion antes de cambiar de canal.

## Entrada verificada en formularios públicos (0.5.7)
Usar FirefoxVisual.introducir_texto_publico con callbacks que comprueben documento y foco sin alterar el portapapeles. Pega la consulta completa, verifica el valor exacto y no envía el formulario si difiere. No utilizar para credenciales ni pagos. La evidencia de pruebas en sitios concretos se conserva en sus proyectos consumidores. Once pruebas del navegador superadas; conservar el límite de intentos y cerrar solo pestañas propias.

## Continuidad del navegador y HTML grande
No confundir sesion persistente con proceso vivo: comprobar identidad, PID y cgroup. Para lanzadores locales revisados, separar el navegador del servicio MCP con un scope systemd de usuario; conservar KillMode y los permisos. Extraer HTML completo acotado localmente y transmitir solo campos necesarios. Los datos estructurados de una lista no acreditan el estado de cada registro; separar resultados principales de secundarios y declarar cobertura parcial.

## Puerta de evidencia de navegación real (desarrollo local)
Para catálogos de cualquier sector, usar `tools/evidencia_navegacion.py` y [el contrato de evidencia](references/evidencia-navegacion.md). Separar respuesta del origen, permiso de automatización, contenido, frescura y cobertura. Una búsqueda indexada, un HTTP 200, un DOM o una portada no prueban que los datos objetivo estén actualizados. Las pruebas de formularios públicos de solo lectura deben verificar los filtros devueltos y el rango/total del resultado. Comprobar reloj y sincronización antes de certificar fechas; detectar páginas repetidas incluso si cambia su HTML; excluir recomendaciones de otros ámbitos. No forzar acceso cuando se deniega. Mantener evidencias locales saneadas, sin identificadores de sesión.
