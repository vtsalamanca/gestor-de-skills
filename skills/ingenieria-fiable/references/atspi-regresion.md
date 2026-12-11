# Pruebas de regresión de accesibilidad y control gráfico

Aplicar el [procedimiento operativo AT-SPI](../../control-laboratorio/references/atspi-diagnostico.md) antes de diseñar una reparación. Separar error de contrato de gesto, fallo de registro, referencia obsoleta, árbol incompleto, campo no identificado y efecto de aplicación no comprobado.

1. Reproducir con un fixture inocuo y verificar ausencia/presencia de efecto. Revisar el contrato real: pasos de Firefox y de ventanas genéricas no son intercambiables.
2. Medir recorrido de metadatos visibles y acotados, sin contenidos sensibles. Presupuesto de consulta y límite externo no son equivalentes: una llamada remota puede superar el plazo interno.
3. Probar resultados negativos: duplicado visible, control protegido, agotamiento, proceso no registrado, referencia obsoleta. Aceptar solo identificación inequívoca; no promover una cobertura incompleta a éxito.
4. Si el registro es asíncrono, esperar por identidad con plazo acotado y despacho de eventos; no repetir una acción de escritura con resultado incierto.
5. Contrastar la reparación en el consumidor real con metadatos permitidos y verificar las regresiones de los consumidores anteriores. Limpiar los fixtures.
6. Registrar por separado identificación, interacción, postcondición y persistencia. No atribuir una reparación del recorrido al servicio AT-SPI completo. No sustituir procedimientos de autorización, ni distribuir datos o herramientas específicas de credenciales.

Evidencia de referencia: cuatro ensayos sintéticos GTK aprobados y búsqueda de etiqueta y relación única en Qt repetida con resultado correcto; las 33 pruebas del consumidor de autenticación pasaron. Esta referencia es metodológica; no instala ni ejecuta un controlador.
