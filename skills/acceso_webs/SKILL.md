---
name: acceso_webs
description: Acceso web autorizado, autenticación y sesiones, diagnóstico BrowserLearn/Firefox y extracción eficiente; diseño de conectores genéricos. Prioriza verificación de cobertura, bajo consumo y coste adicional cero.
version: 0.5.23
---
# acceso_webs — acceso, extracción y conectores eficientes

**Firefox del laboratorio:** recuperar primero la [ruta homologada y su contrato](../control-laboratorio/references/25-recuperar-procedimiento.md). Distinguir el adaptador de lectura pública, el controlador de gestos y el controlador nativo alternativo. No usar una ruta distinta para eludir una denegación de seguridad.

**Gestos Firefox:** consultar [contrato y escritura revisada](references/firefox-gestos-escritura.md) y validar con tools/firefox_gesture_preflight.py antes de invocar. Validar el lote exacto completo, no solo el texto. Ctrl+T no admitido en 8.13.2: usar el boton visible de nueva pestana con clic validado y geometria actual. Verificar captura posterior; nunca ampliar permisos para corregir un atajo.
**Verificación de escritura:** no equiparar éxito del gesto con valor introducido. Comprobar campo, foco y lectura exacta; detener el lote si difiere. Aplicar la regla de cierre de campo de la referencia anterior y respetar cualquier bloqueo de seguridad.

## Decisión inicial: operativo frente a conceptual
Emparejar, comprobar, diagnosticar o reparar BrowserLearn en Firefox es una operación del laboratorio: antes de consultar estado, leer **también** [control-laboratorio](../control-laboratorio/SKILL.md) por el lector de skills disponible. Esta dependencia es obligatoria incluso en solo lectura o planificación; si no se puede leer, informar de la limitación. Una pregunta sobre qué es Firefox o qué significa CAPTCHA no exige esta habilidad ni acceso al perfil.

## Coordinación para operaciones de nuestro laboratorio
En nuestro contexto, toda comprobación operativa de BrowserLearn (emparejamiento Firefox incluso en solo lectura) exige leer también el manifiesto de control-laboratorio aunque no se mencione Debian, salvo otro entorno explícito. Si la consulta se refiere al Firefox/BrowserLearn de Debian, InfoJobs o un portal ya operado en el laboratorio, abrir también [control-laboratorio](../control-laboratorio/SKILL.md) antes de diagnosticar: la skill de web elige el método de acceso, la de control acredita herramientas, límites y procedimiento local. Si se retoma un incidente anterior, abrir además [bibliotecario-memoria](../bibliotecario-memoria/SKILL.md) y recuperar el expediente. No extender esta regla a consultas web externas sin relación con el laboratorio.


## Propósito
Metodología transversal de investigación de fuentes web, autenticación autorizada, extracción y diseño de conectores. Generaliza el aprendizaje acumulado en proyectos anteriores sin incorporar dependencias, rutas o supuestos exclusivos de una web. Los manuales particulares de autenticación pertenecen a su proyecto consumidor: consultar su original mediante Bibliotecario si procede. Esta habilidad consolida únicamente los patrones transversales; no presupone una migración íntegra ni acceso a credenciales.

## Frontera entre mecanismo general y conocimiento de dominio

Esta skill es infraestructura transversal: recibe objetivos, restricciones y contratos de extracción declarados por el consumidor. No incorpora inventarios sectoriales, URLs de consulta, selectores específicos de sitios, ubicaciones, taxonomías, criterios comerciales ni reglas de negocio de una tarea. Los procedimientos concretos, adaptadores y evidencias se conservan en el proyecto consumidor, recuperables por su expediente o índice propio.

Al aprender de un caso real, trasladar aquí únicamente el mecanismo generalizable, con parámetros neutros y pruebas sintéticas. Un validador de cobertura recibe los ámbitos y categorías del consumidor; no decide cuáles son aplicables ni interpreta semánticamente los registros de un sector. El proyecto consumidor fija sus exigencias de actualidad, relevancia y aceptación. Antes de integrar cambios, comprobar que el núcleo no depende de ningún portal ni dominio de negocio. No crear una nueva skill sectorial automáticamente: primero mantener un perfil operativo de proyecto y promoverlo solo si existe reutilización independiente demostrada.

## Catálogo operativo de modalidades (orden orientativo por eficiencia)

**Antes de elegir una modalidad**, leer el [catálogo operativo detallado](references/operacion-detallada.md), [catálogo genérico estructurado](references/modalidades.json), [selector](tools/selector_metodos.py) y [ciclo de aprendizaje](references/ciclo-aprendizaje.md). Priorizar reuso y fuente oficial/HTTP autorizado, después navegador. BrowserLearn (M45) requiere consentimiento y entorno separado: [manual](references/browserlearn-laboratorio.md). Ante 429, CAPTCHA, MFA pendiente o falta de autorización, detenerse; no eludir controles. M55/M56: un único reintento permitido y verificable, nunca ante desafío o error de certificado.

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

**Para diagnosticar o automatizar un portal, leer obligatoriamente** la estrategia del [procedimiento detallado](references/operacion-detallada.md): contexto, sesión, interfaz, transporte, extracción, evidencia y recuperación. Para tareas programadas, leer [automatización LAB-AUTH](references/automatizacion-lab-auth.md). Antes de autenticar leer [LAB-AUTH](references/lab-auth.md) y [sesiones, navegador y llavero](references/sesiones-navegador-llavero-oauth.md); ante navegación visual, [recuperación visual](references/recuperacion-visual.md). Nunca exportar secretos, repetir acciones inciertas ni equiparar HTTP 200 a dato verificado. Mantener cobertura, coste y aprendizaje trazables.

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
Este método solo cubre consultas públicas: máximo 256 caracteres, sin controles ASCII ni saltos de línea. No es el contrato general de Firefox, Selenium ni de formularios autenticados. Para estos casos recuperar el procedimiento homologado y comprobar su autorización; no eludir rechazos.
Usar FirefoxVisual.introducir_texto_publico con callbacks que comprueben documento y foco sin alterar el portapapeles. Pega la consulta completa, verifica el valor exacto y no envía el formulario si difiere. No utilizar para credenciales ni pagos. La evidencia de pruebas en sitios concretos se conserva en sus proyectos consumidores. Once pruebas del navegador superadas; conservar el límite de intentos y cerrar solo pestañas propias.

## Continuidad del navegador y HTML grande
No confundir sesion persistente con proceso vivo: comprobar identidad, PID y cgroup. Para lanzadores locales revisados, separar el navegador del servicio MCP con un scope systemd de usuario; conservar KillMode y los permisos. Extraer HTML completo acotado localmente y transmitir solo campos necesarios. Los datos estructurados de una lista no acreditan el estado de cada registro; separar resultados principales de secundarios y declarar cobertura parcial.

## Puerta de evidencia de navegación real (desarrollo local)
Para catálogos de cualquier sector, usar `tools/evidencia_navegacion.py` y [el contrato de evidencia](references/evidencia-navegacion.md). Separar respuesta del origen, permiso de automatización, contenido, frescura y cobertura. Una búsqueda indexada, un HTTP 200, un DOM o una portada no prueban que los datos objetivo estén actualizados. Las pruebas de formularios públicos de solo lectura deben verificar los filtros devueltos y el rango/total del resultado. Comprobar reloj y sincronización antes de certificar fechas; detectar páginas repetidas incluso si cambia su HTML; excluir recomendaciones de otros ámbitos. No forzar acceso cuando se deniega. Mantener evidencias locales saneadas, sin identificadores de sesión.

## Detección de desafíos basada en evidencia (0.5.13)
Una palabra como CAPTCHA, access denied o checking your browser dentro de scripts, comentarios, plantillas o atributos no acredita un bloqueo. Usar `tools/detector_desafios.py` para separar títulos, texto de verificación visible, formularios y rutas de desafío de código inactivo. Un HTML indeterminado no demuestra acceso ni bloqueo confirmado: detener la extracción automática si hay incertidumbre de seguridad. HTTP 401/403/429, CAPTCHA confirmado, error de certificado y denegación explícita no autorizan reintentos ni cambios de método para sortearlos. Si no hay señales positivas y faltan datos, conservar el estado contenido no verificado; solo considerar la navegación ordinaria autorizada y detenerse ante cualquier desafío. No confundir la ausencia de señales con prueba de datos correctos. Añadir regresiones de falsos positivos y bloqueos reales.

## Contenido multimedia público
M10: descubrir oEmbed/reproductor oficial; M20: leer JSON estructurado del HTML público. Validar ID exacto, estado y campos; separar descripción, subtítulos y reproducción real. Error del lector no implica denegación del origen. No sortear restricciones ni registrar URLs firmadas.

Subtítulos públicos: comprobar idioma, formato y marcas temporales; contrastar duración y no confundirlos con audio escuchado. Verificar MIME y alcance antes de leer recursos.
