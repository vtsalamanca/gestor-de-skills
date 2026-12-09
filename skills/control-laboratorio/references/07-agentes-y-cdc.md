# Igor, Goose, Ollama, CDC y puentes entre entornos

## Roles y límites
- **Control Debian:** vía de ejecución autorizada del chat hacia Debian. Preferirla para operaciones tipadas, terminal revisada y lectura de estado. No necesita una IA local para entrar a Educamos o usar LAB-AUTH cuando el MCP y el adaptador ya funcionan.
- **Igor:** nombre funcional del ayudante local y canal de encargos. Comprobar el estado real de igor-canal.path, servicios asociados, cola, logs saneados, herramientas permitidas y resultados antes de delegar.
- **Goose:** agente local que puede usar modelos remotos o locales según configuración activa. No asumir que «Goose instalado» implica que su aplicación Desktop funciona, que tiene permiso root o que puede navegar el escritorio.
- **Ollama/Qwen:** modelos locales sujetos a RAM, disponibilidad del servicio/modelo y capacidad para usar herramientas. La inferencia local no sustituye permisos, perfiles autenticados ni verificaciones.
- **Groq u otros proveedores:** pueden tener cuota gratuita, pero nunca activar facturación, usar saldo promocional ni invocar APIs tarifadas sin consultar límites y autorización explícita. No leer archivos secrets.yaml ni publicar configuración privada.
- **CDC:** comunicación de tareas/hitos entre procesos o chats por rutas autorizadas; distinguir gateway, registro de mensajes, entrega efectiva y respuesta. Un checkpoint no es envío automáticamente consumido en otra conversación.
- **Puente GitHub:** alternativa de continuidad histórica, con repositorio privado y receptor de eventos. Preservar si ya está configurada; no sustituirla por un túnel nuevo ni destruir su respaldo sin evaluación.

## Enrutamiento inteligente
Preguntar: ¿la tarea exige razonamiento/agente o solo ejecutar una función conocida? Para estado, logs, lectura de Informe y autenticación documentada, Control Debian + script es más directo que Goose. Para programación compleja o decisiones secuenciales, comparar Chat/analítica local, Codex, Goose/Ollama y Work por permiso, cuota, tiempo, privacidad y fiabilidad. Preferir herramientas sin nueva instalación ni coste. La decisión de usar un agente no autoriza órdenes peligrosas o navegar por cuentas sin consentimiento.

## Gestión de procesos
Antes de intervenir, usar inventario de servicios y directorios reales. Confirmar la diferencia entre proceso vivo, instalación, configuración, canal escuchando, encargo aceptado y trabajo concluido. Para rutas persistentes, probar reconexión tras reinicio cuando el usuario lo solicite y exista una recuperación fiable; un simple status no es prueba de persistencia.

## Integración con otras habilidades
organizaciondeltrabajo planifica; ingenieria-fiable prueba; bibliotecario-memoria recuerda; acceso_webs selecciona navegador/portal; control-laboratorio compone la secuencia sin duplicar código. No generar múltiples asistentes/servicios para suplir un permiso que el MCP realmente deniega: diagnosticar la barrera y mantener controles.

## Evidencia completa
Regresar con quién recibió el encargo, versión y canal, inicio y final reales, salida o artefacto, comprobación, gasto/cuota, pendientes. Cuando una delegación se queda «pending», no afirmar que se completó.


Para abrir conversaciones normales y recuperar sus respuestas mediante Firefox autorizado, consultar [22-conversaciones-chatgpt.md](22-conversaciones-chatgpt.md). CDC no sustituye la apertura. La recuperación visual de una respuesta final y el retorno al chat de origen se revalidaron el 09/12/2026; no equivalen a transferencia literal por CDC. Cuando se requiera literalidad, comprobar exchange_id, destinatario, estado replied y hash de respuesta. Una respuesta negativa puede completar la comunicación sin resolver el encargo. El 09/12/2026 se revalidó el recorrido emisor→receptor→emisor entre dos conversaciones reales con alias declarados de prueba y base aislada: activación gráfica autorizada, recepción del texto por claim_next, respuesta pertinente, recuperación literal UTF-8 y SHA-256 coincidente. No acredita identidad nativa, activación autónoma, cliente Free ni uso de buzones de producción.

## Descubrimiento del CDC local (05/12/2026)
Si no aparece una funcion MCP CDC, consultar primero `$HOME/proyectos/comunicacion-chats/PROTOCOLO_PARA_CHATS.md`. El gateway `cdc_gateway.py` admite JSON por stdin. Control Debian, con consentimiento local vigente, ha verificado `send` y `status` mediante `printf` de una linea JSON y `python3 -u cdc_gateway.py` en ese directorio. No confundir queued con respuesta. Respetar rechazos y aliases autorizados.
Preferir invocaciones no interactivas autorizadas: `send`, `status`, `claim_next`, `reply_claimed` y `result` por stdin, siguiendo el esquema real del gateway. 05/12: intercambio entre dos chats verificado con hash exacto tras orientacion; el puente interactivo devolvio not initialized. No afirmar descubrimiento autonomo ni identidad nativa por alias. Verificar estado antes de repetir.

## Recepción íntegra antes de responder
`claim` por ID solo devuelve reserva y token, no el encargo; `claim_next` devuelve además request_text, origin, request_id, request_sha256, request_bytes y request_truncated. Preferir este último. Si falta texto completo, recuperar únicamente el mensaje original autorizado con `get_message` (alias=origin, message_id=request_id), verificar hash y tamaño; no leer el resto del buzón ajeno. Para textos de más de 800 caracteres la vista de claim_next está truncada; no confundir caracteres con bytes. No ejecutar ni contestar genéricamente como si se conociera un encargo no recibido: si el original no es accesible, informar bloqueo y gestionar la reserva. No divulgar tokens. El contador attempts puede reiniciarse al liberar una reserva, no mide ejecuciones históricas. Confirmar `replied` y recuperar por `result` el texto y su hash desde el emisor; distinguir pertinencia del resultado, persistencia e integridad. Dos nuevas pruebas locales validan reserva sin contenido y originales largos con Unicode, recuperación por ID exacto, rechazo de alias incorrecto para ese mensaje e idempotencia. Estas pruebas no constituyen autenticación ni una garantía de ejecución única de efectos externos.

CDC local 0.4.3: gateway action=follow con origin, exchange_id, timeout 0..10 s recupera respuesta registrada y verifica SHA-256. Si recovered=false conservar ID sin reenviar. No acredita activacion nativa ni seguimiento tras cierre del turno. Pruebas locales 25/25; validacion diferida entre chats pendiente.

**CDC (comunicación entre chats y asistentes):** recuperar primero la habilidad existente `comunicacion-chats` del complemento `cdc-laboratorio` para enviar, recibir, delegar o recuperar respuestas. `control-laboratorio` ejecuta la activación gráfica autorizada de otro chat, no es un transporte alternativo. Antes de pedir intervención humana, comprobar la ruta 22 y sus contratos efectivos; si no está disponible o se deniega, usar activación manual. Para varios buzones consultar `coordinador-cdc`. No afirmar que CDC despierta conversaciones cerradas por sí mismo.
