# Diagnóstico AT-SPI y contratos de gestos

## Recuperación y comprobación
Ante timeout de dbind, objeto accesible inexistente o gesto que no produce efecto, separar transporte, contrato del MCP, foco y registro de aplicación, accesibilidad y resultado de la aplicación. Confirmar primero una operación tipada de lectura y una ventana sintética propia. No reiniciar D-Bus ni AT-SPI ni cambiar permisos por un error aislado. No usar otro ejecutor para eludir una denegación.

Control Debian 8.13.2+trustv2.1: el contrato observado para `debian_gui_owned_window_gesture` exige clic con exactamente `{"kind":"click","x":100,"y":100}`. No admite `button`; el contrato de Firefox seleccionado sí exige `button:1`. No intercambiar contratos ni asumir compatibilidad futura. El esquema exterior steps no describe todos los campos interiores; contrastar el validador vigente en modo lectura. Un ValueError con el campo adicional no acredita fallo de X11. La corrección del argumento está comprobada en una ventana Mousepad sintética, con captura antes/después, y cierre del fixture. No cambiar políticas ni aumentar la capacidad del controlador para corregir un argumento.

## Accesibilidad: búsqueda acotada y postcondiciones
AT-SPI 2.56.2 y python3-gi 3.50.0: en una prueba real, recorrer recursivamente todo el árbol Qt produjo timeout; una búsqueda limitada a controles visibles por aplicación, etiqueta exacta y relación LABEL_FOR encontró un único campo no protegido en menos de un segundo. En una prueba GTK se comprobó también que el registro de procesos nuevos es asíncrono. Son observaciones de ese entorno, no diagnóstico universal de Qt.

- Identificar el PID/UID autorizado, la ventana y su finalidad antes de consultar el árbol. No recorrer escritorios ni aplicaciones ajenos.
- Usar límites explícitos de tiempo, profundidad y nodos, con plazo externo de proceso. Descartar subárboles ocultos, tablas de datos y contenidos que no son necesarios. No consultar valores de campos protegidos ni de credenciales, portapapeles, tokens, sesiones o contenidos privados para diagnosticar la accesibilidad.
- Esperar registro del proceso exacto y procesar eventos; no confiar en una pausa fija ni en un identificador de objeto histórico. Ante objeto obsoleto o plazo agotado, informar cobertura incompleta, no inferir ausencia del control.
- Validar relación etiqueta-campo, unicidad, tipo no protegido, visibilidad, estado y geometría. La coincidencia de nombre por sí sola no acredita un destino. Si hay ambigüedad, referencia obsoleta, árbol incompleto o cambio de foco, no actuar.
- Un retorno de gesto exitoso no acredita el efecto. Verificarlo por lectura de estado no sensible o fixture, y reconciliar antes de repetir. No automatizar el desbloqueo, la autorización humana ni el acceso a secretos. Usar exclusivamente los contratos y mecanismos nativos aprobados para operaciones de autenticación.
- Cerrar solamente fixtures y procesos propios. Conservar evidencia mínima saneada y documentar alcance.

## Regresión y límites
Probar primero un formulario sintético: etiqueta visible con duplicado oculto, duplicado visible, control protegido rechazado, presupuesto de nodos, proceso aún no registrado y cambio de geometría/foco. Medir duración y cobertura; no declarar un fallo de D-Bus resuelto si solo se corrigió el consumidor. En el ensayo original se verificaron cuatro casos GTK y la identificación repetida de un campo en Qt; la última medida fue 610 ms, cero referencias obsoletas. No se verificó la escritura real ni la totalidad de aplicaciones. Las pruebas reales de cada consumidor permanecen en su expediente privado; no distribuir código específico de gestores de credenciales, datos, capturas ni identificadores locales.
