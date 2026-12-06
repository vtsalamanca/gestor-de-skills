# Tailscale y Taildrop — procedimiento

Fuentes oficiales: https://tailscale.com/docs/features/taildrop y https://tailscale.com/docs/reference/tailscale-cli ; comprobar condiciones del plan personal gratuito en https://tailscale.com/pricing antes de nuevas operaciones.

1. Inventariar cliente y servicio: localizar tailscale en PATH y rutas del sistema, comprobar servicio tailscaled en Linux. Si falta, revisar instalación/paquetes antes de reinstalar. No cambiar cuentas, políticas, Serve, Funnel o firewall sin autorización.
2. Si está instalado, consultar `tailscale status --json` localmente, filtrar exclusivamente estado y dispositivos propios pertinentes. No volcar inventario privado. Confirmar que el destinatario está autorizado en la misma tailnet y tiene Taildrop habilitado.
3. Envío Linux: `tailscale file cp archivo destino:` usando nombre exacto aprobado. Recepción Linux: `tailscale file get directorio`; puede requerir autorización local/privilegios según plataforma. No elevar privilegios por vías indirectas. Verificar archivo exacto y huella. No descargar todos los pendientes si el usuario solo autoriza uno: usar el mecanismo oficial compatible y limitar la revisión a los archivos autorizados.
4. Android: compartir archivo mediante Tailscale, seleccionar dispositivo propio. Para recibir, comprobar notificación y ubicación real según permisos de la app; no suponer acceso a almacenamiento Android. En Windows, comprobar carpeta efectiva desde la aplicación.
5. Si falta autenticación o permiso, detenerse y solicitar la mínima intervención del titular. No exponer la red mediante Funnel para arreglar Taildrop.

Estado del entorno: existen antecedentes históricos de acceso privado y transferencias con Android, pero no constituyen una prueba de comandos reproducibles actuales. En la comprobación Debian del 06/12/2026 no estaba el ejecutable en PATH ni rutas habituales, y tailscaled figuraba inactivo. Revalidación pendiente; no se ha reinstalado nada. El software LAB-CONNECT solo informa disponibilidad de binarios en esta primera versión; no invoca Taildrop ni cambia configuración.
