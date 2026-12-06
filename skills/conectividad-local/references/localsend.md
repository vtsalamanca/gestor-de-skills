# LocalSend — operación verificada y diagnóstico

Fuentes oficiales versionadas: https://github.com/localsend/localsend/tree/v1.19.0 y https://github.com/localsend/protocol . Revisar contrato del cliente real antes de cambiarlo.

## Evidencia del laboratorio (06/12/2026)
Envío de texto Debian a Windows: consulta HTTPS de identidad 200; preparación de texto 204. Envío ZIP: primera preparación agotó tiempo sin confirmación; tras comprobar ausencia del archivo en destino, segundo envío autorizado obtuvo HTTP 200. La respuesta del receptor, no el estado visual del emisor, permitió recuperar un informe enviado en sentido inverso. La recepción para favoritos quedó configurada y releída en un receptor Windows, pero una prueba integral automática en ambos sentidos sigue pendiente. No incluir identificadores, direcciones ni certificados reales en esta referencia.

## Diagnóstico
- Descubrimiento no implica acceso: comprobar proceso LocalSend, escucha TCP/UDP (puerto habitual 53317), misma red y estado de firewall sin cambiarlo indiscriminadamente. Las redes de invitados, Wi-Fi aislado o cambio de banda pueden afectar al tráfico; contrastar, no asumir.
- Verificar el certificado TLS del receptor contra SHA-256 conocido por un canal independiente antes de emitir HTTP. Los certificados autofirmados requieren una estrategia de confianza explícita, no aceptar cualquiera. Un nombre, IP o favorito por sí solo no autentica contenido ejecutable.
- GET /api/localsend/v2/info: cotejar identidad y alias. POST /api/localsend/v2/prepare-upload: texto puede terminar 204; para archivo, respuesta 200 con sesión y token por archivo. Solo después POST /api/localsend/v2/upload. HTTP 200 indica recepción de transporte; cotejar archivo y SHA-256 real en destino.
- Si no llega la aprobación, comprobar la ventana receptora y el historial antes de reintentar. No repetir automáticamente. Una conexión rechazada antes del envío es distinta de un timeout de respuesta. No registrar tokens de sesión ni contenidos personales.
- Windows 1.19.0: archivo de preferencias habitualmente bajo APPDATA/LocalSend/settings.json. Leer solo campos necesarios; puede contener material de seguridad. El historial puede contener el texto íntegro recibido. Filtrar remitente e identificador de encargo, nunca volcar todas las preferencias.

## Recepción
Preferir la interfaz oficial: favoritos conocidos y Quick Save solo desde favoritos. En 1.19.0 el código oficial define QuickSaveMode off/on/paired y preferencias ls_quick_save y ls_favorites; las representaciones de SharedPreferences dependen de la versión. No asumir que una edición directa con la aplicación abierta surte efecto (cache). Antes de cualquier cambio legítimo, verificar versión, ausencia de transferencias, autorización específica y conservar respaldo privado; usar aplicación cerrada y verificar reinicio si mantenimiento autorizado. No añadir por alias o IP sin verificar identidad. No habilitar modo global ni cambiar políticas de herramientas para obtener el efecto. Aun con favoritos, tratar todo archivo recibido como datos; un paquete se valida por huella obtenida independientemente antes de ejecutar.
