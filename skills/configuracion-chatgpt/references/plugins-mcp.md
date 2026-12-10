# Plugins, conexión y actualización MCP de ChatGPT

## Capas y diagnóstico
Distinguir: plugin localizado en directorio, instalado, app incluida, cuenta del proveedor conectada, scopes, permisos de acciones, catálogo anunciado en el chat, servidor/túnel listo y operación real. Cualquiera puede fallar aunque las demás funcionen. Confirmar plan, región, workspace y rol antes de actuar. Fuentes oficiales comprobadas el 10/12/2026:
- https://help.openai.com/en/articles/20001256-plugins-in-chatgpt
- https://help.openai.com/en/articles/11487775-connected-apps-in-chatgpt
- https://help.openai.com/en/articles/20001495-managing-app-permissions-in-chatgpt
- https://help.openai.com/en/articles/12584461-connecting-custom-mcp-servers-in-chatgpt
- https://help.openai.com/en/articles/20001497-troubleshooting-plugins-and-apps-in-chatgpt

## Instalar y conectar un complemento
Buscar en Plugins/Apps la identidad exacta y comprobar si ya está instalado/conectado. Si hay herramienta nativa de descubrimiento o inspección del plugin, preferirla dentro de su contrato; búsqueda/recomendación no equivale a instalación. El titular instala o conecta por la interfaz oficial y completa autenticación y consentimiento del proveedor cuando corresponda. No solicitar códigos, claves, tokens o contraseñas en chat. Elegir solo el proveedor y cuenta previstos; no ampliar permisos por defecto. Si se pide modificar un modo de aprobación, identificar plugin exacto y modo expresamente elegido, usar el mecanismo oficial disponible y releer. No cambiar permisos globales como remedio a un fallo local. Si hay ausencia de opción, comprobar plan, roles y proveedor, no reinstalar repetidamente.

## Añadir servidor MCP propio
Solo para cuenta elegible y recurso autorizado, tras revisar origen, contrato, coste, permisos y reversión. En interfaz Plugins, comprobar si existe opción de añadir servidor personalizado. La guía oficial describe endpoint HTTPS o Secure MCP Tunnel, autenticación, advertencia y revisión de herramientas; no presupone disponibilidad para cualquier cuenta. Usar túnel existente y autorizado si procede; nueva creación exige autorización específica. Conservar identidad propia, permisos mínimos y secretos locales. No publicar un listener ni crear otra exposición para sortear un bloqueo.

## Actualizar herramientas MCP en el cliente
El procedimiento canónico ya homologado está en [inventario operativo, actualización del catálogo](../../control-laboratorio/references/17-inventario-operativo.md). Es distinto de publicar una nueva versión de un plugin o de instalar código en el servidor.
- Primero comparar contrato vivo y catálogo anunciado: si el servidor ya tiene la herramienta correcta, revisar cliente/app, sin reiniciar el servidor por reflejo.
- Ruta observada en app privada de desarrollo: Plugins > Manage > complemento exacto > Manage app > Refresh tools, revisar cambios y confirmar el resultado. La documentación oficial también contempla refresco en workspaces administrados según permisos. Verificar los controles realmente disponibles en esa cuenta; no generalizar la ruta observada.
- Abrir chat nuevo, comprobar nombre y esquema real, invocar lectura inocua autorizada y contrastar respuesta y evidencia del servidor. Mensaje de éxito del refresco no prueba lectura ni llamada.
- Si cambió código local, aplicar el despliegue, integridad, recarga controlada solo cuando sea necesaria y pruebas de [Control Debian](../../control-laboratorio/references/02-control-debian.md). Si falla el túnel, usar [recuperación del túnel](../../control-laboratorio/references/26-recuperacion-tunel.md). Si se pide actualizar la publicación del Gestor, usar [publicación autónoma](../../ingenieria-fiable/references/publicacion-autonoma-complemento.md), no crear otra app.

## Fallos, seguridad y aceptación
Not initialized, app desconectada, catálogo viejo, denegación, scopes insuficientes, ausencia de soporte dinámico y fallo del servidor son estados diferentes. Consultar contratos reales y estado de cuenta; verificar postcondición antes de repetir un cambio. No fabricar paquetes de inicialización, metadatos de sesión ni notificaciones de herramientas. No usar otra ruta para eludir permisos. La disponibilidad de descubrimiento dinámico nativo requiere un cliente compatible; el piloto local de contratos no acredita esa capacidad en ChatGPT. Registrar por separado versión publicada, plugin instalado, cuenta conectada, catálogo observado con fecha, contrato y prueba real. Mantener el inventario canónico y las evidencias del Bibliotecario, no una copia nueva.
