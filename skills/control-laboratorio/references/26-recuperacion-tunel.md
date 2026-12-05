# Recuperacion de tunel y productividad
401: comprobar caducidad y autenticacion del control-plane antes de reiniciar. Servicio activo y ready=true no acreditan acceso. El usuario verifica integridad de la clave local sin mostrarla; coincidencia del sufijo no basta. Reiniciar solo el servicio tras corregirla. Validar llamada MCP real. No reiniciar sistemas ni ampliar permisos por rutina. USB: separar fallo del anfitrion y del invitado.

## Productividad y pruebas
Medir tiempo, pasos humanos y errores en tareas normales. Probar USB propio, pegado manual y formularios con datos sinteticos. Separar usuario, adaptador, anfitrion y plataforma; no atribuir un fallo a una politica sin evidencia. Conservar controles de secretos y permisos. Revisar alternativas autorizadas si el contrato no cubre el caso. No confundir una prueba local con una prueba MCP real.

## Sesion y USB
Firefox ESR: perfil `default-esr`, reapertura autenticada verificada con `firefox-esr -P default-esr --new-window https://chatgpt.com/`. No exportar cookies ni duplicar perfil. USB: montaje de unidades en Thunar habilitado; no habilitar autoejecucion. El invitado solo puede montar dispositivos ya entregados por VirtualBox; verificar deteccion fisica antes de declarar exito.
