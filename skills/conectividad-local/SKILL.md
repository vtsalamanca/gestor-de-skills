---
name: conectividad-local
description: Conecta dispositivos autorizados del laboratorio, selecciona LocalSend (Local Send), Tailscale, Taildrop, CDC y otros canales; verifica entregas, diagnostica fallos de red y recupera procedimientos sin copiar secretos ni eludir permisos.
version: 0.1.4
---
# Conectividad local — LAB-CONNECT

**Resumen:** LocalSend para enviar y recibir archivos, texto o fotos entre equipos y móvil por red local; diagnosticar «esperando respuesta» y recepción automática por favoritos autorizados. Elegir entre LocalSend, Tailscale, Taildrop y CDC; verificar identidad y recepción. No confundir red, transporte, ejecución ni autorización.

## Cuándo utilizar
Al enviar o recuperar archivos entre ordenador, teléfono y máquina virtual; diagnosticar LocalSend, Tailscale, Taildrop o conexiones entre agentes; configurar recepción de un dispositivo conocido. Activar también si se pide «mandar un fichero al móvil», «Local Send», «esperando respuesta» o recibir automáticamente desde un favorito. Para LocalSend abrir primero [enviar o recibir un archivo o fichero entre el móvil y Debian por LocalSend](references/localsend.md) y contrastar el programa LAB-CONNECT en el catálogo local; no presupone una operación MCP de LocalSend ni autoriza a cambiar ajustes o reenviar. Para actuar en Debian leer también control-laboratorio. Para recuperar un incidente leer bibliotecario-memoria; para cambios de software ingenieria-fiable. No cargar esta skill para una definición conceptual sin operación.

**Frontera operativa:** recuperar respuestas, coordinar encargos o intercambiar texto entre conversaciones ChatGPT por CDC corresponde a control-laboratorio y su procedimiento de conversaciones. No abrir conectividad-local solo por mencionar CDC. Sí abrirla si además se solicita transferencia entre dispositivos, diagnóstico de red, LocalSend, Taildrop o Tailscale, o se solicita expresamente este manual.

## Flujo mínimo
1. Consultar inventario local y autorización concreta; no descubrir o controlar equipos ajenos. El programa instalado se encuentra en el proyecto local LAB-CONNECT; localizarlo mediante el inventario o Bibliotecario, no asumir una ruta privada en otros equipos.
2. Elegir canal por finalidad: LocalSend para transferencia LAN, Taildrop para dispositivos propios en una tailnet, CDC para encargos estructurados, Control Debian o Desktop Commander para ejecución autorizada. Véase [matriz de canales](references/canales.md).
3. Antes de transferir, verificar identidad, conectividad, archivo exacto, tamaño y destino. Usar [procedimiento LocalSend](references/localsend.md) y el software genérico `tools/lab_connect.py`; comprobar el contrato real y sus permisos.
4. Distinguir `reachable`, `awaiting_receiver`, `transport_ack`, `verified_receipt` y `unknown`. Un timeout tras una escritura no autoriza reenvío: reconciliar primero el historial o el archivo exacto en destino. Verificar SHA-256 en el receptor por una ruta autorizada.
5. Conservar aceptación manual como opción. Recepción automática solo mediante funciones nativas para favoritos verificados y autorización específica; nunca aceptación global por defecto. No desactivar validación de identidad, cifrado, firewall o controles de herramientas. No ejecutar automáticamente archivos recibidos. Verificar ejecutables/paquetes contra una huella obtenida independientemente y revisar alcance antes de ejecutarlos.
6. Registrar resultados y fallos útiles en el expediente correspondiente, sin direcciones privadas, tokens, claves, conversaciones o documentos personales en el repositorio distribuible. Consultar [Tailscale y Taildrop](references/taildrop.md) y [manual de herramienta](references/herramienta.md). Coste adicional cero; no instalar ni activar servicios de coste desconocido.

La skill orienta y el software realiza acciones acotadas; ninguno confiere permisos. Una denegación de seguridad se respeta, no se usa un canal alternativo para esquivarla. La instalación de componentes en el destinatario corresponde al agente y usuario autorizados de ese equipo.

## Acceso remoto del titular
Para SSH desde Android mediante Tailscale y ConnectBot, seguir [procedimiento privado verificado](references/taildrop.md#acceso-ssh-privado-del-titular-desde-android). No crear una exposición pública ni exportar claves privadas.
