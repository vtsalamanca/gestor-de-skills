# Puerta de recuperación de procedimientos homologados (2026-12-04)

**Subtítulo:** reutilizar el método acreditado antes de rediseñar.

**Resumen:** ante una capacidad conocida o un fallo, localizar el procedimiento fijado, contrastar entorno y contrato, probar y diagnosticar sin eludir restricciones.
Se activa ante «antes funcionaba», «recupera», «repara» o regresión de una capacidad existente. No es autorización ni una vía para esquivar controles.
1. PROCEDIMIENTO FIJADO: consultar primero la referencia operativa aplicable. Solo si no basta, recuperar expediente y fuentes originales mediante find/brief; verificar título, ID y estado. No adivinar ni aceptar menciones incidentales.
2. PROCEDIMIENTO: recuperar archivo, versión/commit, contrato y pruebas del último método homologado. Identificar la operación concreta (lectura, gesto o envío) y su alcance. Diferenciar el método habitual de los experimentales.
3. CONTRASTE: comprobar instalación real, rutas locales, entorno y dependencias del método elegido. No deducir que faltan paquetes por PATH global ni que se desinstalaron sin historial APT/DPKG. Un diagnóstico alternativo no explica una regresión del método habitual.
4. PRUEBA: ejecutar primero una comprobación inocua del procedimiento original con autorización vigente, y verificar el efecto. Si falla, aislar transporte, contrato, datos y permisos. Ante denegación de seguridad, detener esa vía; nunca usar otro ejecutor para eludirla.
5. CIERRE: distinguir lectura, interacción y envío. Registrar método, versión, prueba y limitaciones; no declarar recuperación total si queda una función sin verificar. No pedir al usuario instalar o reiniciar sin evidencia causal.
## Caso de regresión Firefox
Ruta de lectura pública: `skills/acceso_webs/tools/navegador_visual.py` (FirefoxVisual; M50/M55/M56). Verificar versión local, pruebas y URL/HTML; su alcance no incluye cuentas ni envíos de formularios. No equipararla al controlador de ventanas seleccionadas ni al binario nativo de ensayo.
Gestos: contrastar el esquema de cada herramienta y ejemplos homologados; no inventar campos. Capturas: distinguir `structuredContent` de los elementos de imagen que devuelve el conector (`content_items` cuando esté presente). Una imagen no visible en el chat no prueba fallo de captura.
## Compuerta comprobable
Modelar con `ingenieria-fiable/tools/plan_operativo.py` la secuencia recuperar → contrastar → probar → diagnosticar → cambiar. No marcar fases posteriores como listas si falta evidencia de las anteriores. Si no existe procedimiento confirmado, declarar el estado y documentar la búsqueda antes de diseñar otro.
Esta regla y las pruebas estáticas no garantizan activación espontánea en todos los chats. Contrastar la versión instalada y la lectura efectiva en una conversación independiente antes de afirmar que la prevención está desplegada.
En el plan, `passed` significa que la fase dejó evidencia revisada, no que la función probada funcione. Un fallo observado puede permitir diagnosticar, nunca eludir permisos. Si la prueba original funciona, reutilizar la vía conforme a su alcance y no ejecutar cambios innecesarios. No marcar recuperar como pasada sin procedimiento consolidado identificado o evidencia histórica comprobada cuando sea necesaria.

### Gestos: contrato comprobado de Firefox
Clic izquierdo: `{"kind":"click","x":575,"y":559,"button":1}` (ejemplo). `button` es obligatorio. Coordenadas relativas a la ventana: redondear x*ancho_real/ancho_preview e y*alto_real/alto_preview; no sumar origen de pantalla. Validar geometria y foco recientes, objetivo visible y resultado con captura posterior.
Prueba base desechable: clic con button, `ctrl+l`, `{"kind":"type","text":"about:blank"}`, `Return`; exige cuatro pasos y limpieza. No implica escritura libre. Si el texto real es rechazado, verificar si se aplico y respetar el alcance; no trocearlo ni cambiar de ejecutor para evitar la denegacion.

Usar `tools/gui_click_plan.py` para calcular una propuesta de clic; no ejecuta ni autoriza nada. Verificar identidad y foco por MCP antes de aplicarla.

### Formularios y transacciones verificables
`tools/gui_form_plan.py` prepara datos no sensibles, valida tipos, fechas y metadatos de adjuntos, y verifica la lectura posterior sin volver a mostrar valores. No escribe en el navegador, no adjunta archivos y no concede permisos. El indicador de sensibilidad es una declaracion del consumidor, no un detector de secretos.
Separar preparacion, entrada, lectura de campos, envio externo y confirmacion del destinatario. Antes de cualquier envio usar una operacion autorizada y revisar destino, contenido y efecto; ante estado incierto reconciliar, nunca reenviar por defecto. `review_outcome` clasifica evidencias, no infiere una causa a partir de un error generico.
Prueba manual aislada del navegador: `PYTHONDONTWRITEBYTECODE=1 python3 tests/gui_form_browser_fixture.py` desde el repo. Usa Firefox headless, perfil temporal y servidor de loopback, cinco campos sinteticos y limpieza del proceso. No prueba entrada via MCP, autenticacion, publicacion externa ni permisos. No reutilizar el fixture sobre sitios reales.
Ampliar capacidades por superficie y accion usando `evaluacion_operativa.py` (matriz de evidencias), no una autorizacion general de escritorio. Las restricciones del conector prevalecen: no cambiar de ejecutor para eludir una denegacion. Exigir contrato tipado y despliegue aprobado por el proveedor de la capacidad, pruebas negativas y verificacion real antes de declarar una nueva accion disponible.
## Escritura de texto en formularios
Unicode, eñes y tildes no son por sí mismos una limitación de Debian o Firefox. En DecaDoc se verificó escritura Unicode con lectura de vuelta. Distinguir esa evidencia de la capacidad y autorización actuales de cada herramienta. Comprobar el contrato y el texto efectivo; no extrapolar un rechazo de un ejecutor a toda la plataforma ni eludirlo.
