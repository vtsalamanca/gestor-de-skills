# WMCTRL: geometría de ventanas X11

Debian 13/XFCE; paquete oficial 1.07+git20240228.1105759-1, instalado sin root en ~/.local/bin/wmctrl. Usar DISPLAY=:0 solo tras verificar la sesión X11 autorizada.

Preflight: wmctrl -m, -d (área útil), -lG y -lp. Seleccionar ID de ventana propia/autorizada; no por título parcial. -i -r ID -e 0,x,y,ancho,alto modifica geometría. Verificar después.

Prueba 08/12/2026: xmessage temporal 240x100 a 400x220; posición leída por -lG (50,138) a (190,218), solicitud (180,160). Decoración 5,5,29,5: no asumir igualdad de coordenadas; comprobar marco y área útil. Xmessage no anuncia PID EWMH: título único de la prueba y limpieza del proceso propio. No sustituye BrowserLearn, DOM, captura, ni permite eludir controles. Coste 0 EUR.
