# Apertura y recuperación de conversaciones ChatGPT

Procedimiento operativo permanente, comprobado el 29/11/2026 en Debian. Leer este documento cuando se pida abrir chats, delegar consultas, ejecutar evaluaciones independientes o recuperar sus respuestas. No requiere una API facturable ni Work si la ruta gráfica autorizada está disponible.

## Alcance y evidencia
- Firefox normal autenticado en ChatGPT, sesión del titular; usar solamente la interfaz visible y las operaciones MCP de ventana seleccionada. No leer cookies, tokens, almacenamiento de sesión, trazas internas ni endpoints privados.
- Prueba real: apertura y envío autónomos de dos conversaciones nuevas (consulta sobre Codex y saludo), respuestas finales visibles, recibos L4-R contrastados en SQLite. Otros casos de lectura se enviaron por la misma vía. La lectura de una captura acredita solo el contenido visible, no un historial completo.
- La capacidad depende de sesión, permisos y catálogo vigentes. No se garantiza despertar chats cerrados, extraer automáticamente todas las respuestas ni funcionar sin intervención si el control local la exige.

## 1. Preparar y comprobar
1. Recuperar restricciones, expediente y resultados existentes. Comprobar si ya hay una conversación o envío equivalente; no duplicar. Abrir control-laboratorio y acceso_webs. Para delegación de varias fases usar organización del trabajo.
2. Descubrir las herramientas reales; verificar conexión, escritorio y ventanas con debian_host_desktop_status y debian_gui_windows_reviewed. No fijar el número de herramientas ni IDs de ventana de ejemplos anteriores.
3. Si no hay ventana de trabajo apropiada, abrir Firefox normal en https://chatgpt.com/ mediante un lanzamiento local revisado y autorizado. Registrar qué ventana o proceso pertenece a la prueba; no cerrar ventanas previas del titular.
4. Comprobar que la página está autenticada y que se usa Chat, no Work, salvo autorización y justificación. No iniciar sesión por métodos alternativos ante un bloqueo; usar LAB-AUTH o solicitar intervención si procede.

## 2. Abrir y enviar
1. Seleccionar la ventana Firefox real con debian_gui_focus_verified y capturar con debian_gui_selected_firefox_preview (confirm=mostrar_una_captura). La variante antigua window_preview_verified tiene requisitos distintos y puede rechazar la ventana; no confundir ambas.
2. Usar debian_gui_selected_firefox_gesture (confirm=ejecutar_gestos) solamente para gestos permitidos sobre esa ventana en primer plano. Respetar consentimiento por operación. La captura puede venir reducida: cotejar dimensiones de ventana y transformar coordenadas antes de hacer clic.
3. En una pestaña propia, navegar con ctrl+l, escribir https://chatgpt.com/ y Return. Verificar la pantalla inicial y el cuadro vacío; escribir la petición y enviar una sola vez. Los límites de texto y teclas son los del contrato vigente; si es necesario dividir texto permitido en fragmentos, verificar la petición completa. No introducir credenciales ni sortear validaciones.
4. Confirmar visualmente texto enviado, URL de conversación /c/ y estado de generación. Guardar identificador privado y clave de operación; una URL provisional no acredita identidad definitiva. Si la respuesta aún está generándose, no reenviar. Ante incertidumbre comprobar la conversación antes de decidir otro intento.
5. Abrir los casos independientes en chats nuevos, no turnos de uno anterior. Limitar concurrencia y reutilizar únicamente pestañas propias de casos terminados. Para pruebas, no permitir cambios reales, compras, publicación ni otros efectos no autorizados. En L4-R consentido, autorizar expresamente solo el recibo de lectura previsto en el piloto; el resto sigue en solo lectura y planificación. Usar un protocolo uniforme y tickets nuevos. No revelar marcadores ni sugerir habilidades concretas en las preguntas de evaluación.

## 3. Recuperar y contrastar
1. Volver a la URL registrada mediante la interfaz normal o seleccionar su pestaña. Comprobar que petición e identidad coinciden. Verificar fin de generación (respuesta final y controles normales visibles), no interpretar un mensaje de progreso como resultado.
2. Capturar y recorrer con desplazamientos permitidos hasta obtener las partes necesarias. Contrastar fuentes y efectos con herramientas del laboratorio. Si no se puede leer el texto completo, informar el alcance; no afirmar copia literal o cobertura integral a partir de capturas parciales.
3. Para transferencia literal, usar CDC si ambas conversaciones activas tienen acceso autorizado y alias explícitos, conforme a 07-agentes-y-cdc.md y al protocolo CDC vigente. Verificar exchange_id, estado replied, texto y hash. CDC no crea ni despierta un chat; no declarar entrega solo por haber puesto una tarea en cola.
4. Para evaluación L4-R, usar ticket consentido y recibos MCP asociados al caso y sesión, con versión y SHA-256 cotejados en Debian. Ausencia de recibo no acredita ausencia de lectura; un recibo no es la traza nativa completa. No obtener marcadores del evaluador ni reusar tickets entre chats. Conservar banco original y explicitar habilidades adicionales.

## 4. Fallos y cierre
- Ante operación denegada, diagnosticar identidad de ventana, foco, consentimiento, política y estado de conexión. No reiterar el mismo gesto sin causa ni usar shell, otro conector o acceso a sesión para eludir un rechazo. Solicitar consentimiento local si es necesario.
- Si el navegador o el lector de habilidades no están disponibles, registrar bloqueo real. Las tareas programadas pueden abrir ejecuciones distintas, pero en la prueba del 29/11/2026 no expusieron el lector de habilidades; no sustituir automáticamente un chat normal por ellas.
- Conservar solo datos mínimos privados: caso, URL/ID, estado, momento, recibos o hash autorizado, limitaciones. Nunca subir conversaciones, tickets ni marcadores a GitHub público.
- Cerrar únicamente pestañas o procesos propios una vez verificadas sus respuestas; si una prueba sigue en curso, indicar estado real, no afirmar finalización. Registrar hito en Bibliotecario. Coste adicional cero; sin nuevos túneles ni ampliación de permisos.

## Criterios de aceptación
Identidad del nuevo chat observada; petición enviada una vez; respuesta final recuperada al alcance necesario; efecto o recibo cotejado; limpieza acotada. Si falta uno, clasificarlo como parcial. Pruebas negativas con ausencia de recibos quedan como no observado, no como ausencia de activación demostrada.
