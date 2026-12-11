# Firefox: contrato de gestos y escritura revisada

Evidencia 06/12/2026, Control Debian 8.13.2+trustv2.1: la captura, clic, scroll, Page_Down y texto breve funcionan en una ventana seleccionada. No confundir error de validación con desconexión del navegador. Se contrastó bridge_gui_actions.py y su validador real. No extrapolar a otras versiones.

## Contrato verificado
- Lote: 1–8 acciones; foco, identidad, geometría y consentimiento vigentes. Coordenadas relativas a la ventana real, no a la previsualización reducida.
- Clic: `{"kind":"click","x":100,"y":100,"button":1}`.
- Scroll: `{"kind":"scroll","direction":"down","amount":3}`. Solo estos tres campos; cantidad 1–5. No añadir x/y. La posición previa del puntero puede afectar al área desplazada.
- Teclado: `{"kind":"key","key":"Page_Down"}`. Consultar allowlist vigente; no inferir atajos. Confirmar cambio visual.
- Escritura: `{"kind":"type","text":"Texto de prueba"}`. La versión observada exige 1–160 caracteres, comienza por letra ASCII o dígito, y admite únicamente letras ASCII, números, espacio y signos . , ; : _ ? ! ( ) @ / -. No admite tildes, saltos de línea, =, &, etc. Hay además filtro de patrones sensibles; no garantiza detección de todos los secretos.
- Validar antes de invocar con tools/firefox_gesture_preflight.py. Su resultado es diagnóstico, nunca autorización. Si el servidor cambia, prevalece el contrato vigente.

## Rechazos y mejora controlada
Error genérico no significa que Firefox esté averiado. Comprobar efecto, separar validación/foco/transporte/permisos, y no repetir una operación denegada con otro ejecutor, troceos o codificaciones para eludir límites. No modificar la política activa para resolver un rechazo. Si la entrada excede el contrato, ofrecer inserción manual autorizada o preparar una ampliación formal del proveedor. No enviar formularios sin verificar campo y efecto.

Candidato de ampliación: nueva acción tipada, diferenciada de type, con revisión local explícita del contenido íntegro y destino (ventana, identidad, campo, foco), límite de 16 KiB UTF-8, sin credenciales ni controles no permitidos, huella vinculada a aprobación de un solo uso, caducidad, comprobación del valor introducido, sin envío automático. El filtro por palabras no sustituye revisión humana. Probar primero en fixture, sin cuentas reales; pruebas negativas de secreto, tamaño, Unicode inválido, foco cambiado, repetición y destino distinto. reviewed_text_plan únicamente prepara metadatos: no ejecuta, no emite permiso, no habilita esta acción. Despliegue de una capacidad ampliada requiere aprobación y revisión del proveedor, pruebas reales y reversión. No declarar disponible por tener un prototipo.

## Evidencia
En sesión real se verificó scroll con formato exacto y Page_Down; los formatos con coordenadas adicionales y las entradas incompatibles fueron rechazados. El preflight y sus tests son una mejora del software de planificación, no una ampliación de permisos del MCP.

Prueba adicional: fixture local Firefox de cinco campos con texto largo Unicode y saltos de línea, comprobación exacta del valor enviado a loopback, éxito; no prueba de entrada MCP. Batería de acceso_webs: 93 tests OK.

## Lectura posterior obligatoria (2026-12-11)

Prueba Firefox aislada: cuatro gestos declarados correctos dejaron dos campos vacíos. El vaciado inmediato del portapapeles es hipótesis, no causa raíz demostrada. Una interfaz de accesibilidad también devolvió éxito sin efecto; otra prueba sintética verificó dos valores exactos sin portapapeles.
Regla de cierre de campo: confirmar destino inequívoco, foco, permiso y lectura exacta; ante discrepancia detener el lote y reconciliar antes de repetir. No registrar valores privados. Un éxito sintético no acredita permisos ni funcionamiento en una cuenta real. Si la ejecución se bloquea por seguridad, detener esa operación sin cambiar de vía.

## Plazo del ensayo local (2026-12-11)

El fixture DOM local necesitó 10,466 s para recibir sus cinco campos. El límite anterior de 9 s generaba falsos fallos. Nuevo plazo de 25 s, con diagnóstico de arranque, envío, salida del navegador y discrepancia de datos. No modifica permisos ni valida la entrada MCP o formularios externos.
