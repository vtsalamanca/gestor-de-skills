# Canales y estado de homologación

| Finalidad | Canal | Condición |
|---|---|---|
| Archivos/textos en LAN | LocalSend HTTPS | Par previamente identificado, aplicación escuchando, recepción autorizada |
| Archivos fuera de LAN | Taildrop | Dispositivos propios autenticados en tailnet, política y cuota permitidas |
| Encargos y respuestas | CDC | Gateway existente, aliases autorizados, identificador y recibo |
| Operar Debian | Control Debian | Herramienta real y permiso específico |
| Operar Windows autorizado | Remote Desktop Commander | Cuenta y dispositivo correctos, consentimiento y cuota |
| SSH/SFTP | Manual/pendiente | Host key verificada, autenticación autorizada y permisos |
| Android/USB/Bluetooth | Manual/pendiente | Dispositivo propio, autorización explícita y prueba real |

LocalSend, CDC y control remoto son capacidades distintas: enviar un documento no despierta un chat ni autoriza ejecutar código. Tailscale proporciona conectividad privada; Taildrop es su función de transferencia. No abrir puertos públicos ni crear túneles para sortear un rechazo. Comprobar si el mecanismo está instalado; el estado histórico no acredita disponibilidad actual.

Para CDC, utilizar la [referencia vigente](../../control-laboratorio/references/07-agentes-y-cdc.md). Para ventanas y comandos usar las herramientas tipadas y [procedimiento Control Debian](../../control-laboratorio/references/02-control-debian.md). No crear otro servidor ni duplicar servicios existentes por comodidad.

Criterio de selección: minimizar coste, permisos, intervención humana y riesgo; si el método no está disponible, informar el motivo. No cambiar de método para eludir una autorización denegada.
