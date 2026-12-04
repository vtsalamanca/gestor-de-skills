# Contexto operativo compacto y traspaso referencial

**Subtítulo:** consultar referencias y estado sin cargar todo el expediente.

**Resumen:** delimitar el trabajo, leer lo imprescindible, conservar procedencia y comprobar vigencia y permisos.

Implementación local propia, `tools/contexto_operativo.py`, integrada por `deploy_local_bibliotecario.py`. No crea almacén adicional, no cambia la SQLite ni transmite permisos. Usa el ID exacto del expediente ya identificado; comprueba la revisión y la vista de pendientes antes y después de leer los checkpoints. Los estados históricos sin revisar no se convierten en acciones abiertas.

Ejemplo de solicitud local a interfaz_chat.py:
```json
{"action":"compact_context","work":"ID_CONFIRMADO","budget_chars":6000,"include_text":false}
```
Con include_text verdadero solo para lectura local autorizada, devuelve parte de los registros, no una memoria completa. El filtro de secretos es parcial. Conservar los datos privados en Debian. Los hashes de contenido tampoco son firmas ni autorización.

Para traspasar: context_handoff con work, budget_chars, sender, recipient; conservar el sobre por un canal permitido. El receptor solicita context_reconcile con work, recipient y envelope. Si cambió el expediente, falta un registro esencial, no coincide la referencia o se truncaron pendientes, devuelve recovery_required. Releer y verificar antes de actuar. Nunca usar un recibo como permiso.

Comprobación: prueba sintética de aislamiento de proyectos, revisión obsoleta, omisión de esenciales, redacción parcial, integridad, conflictos y presupuesto; prueba local mediante dos invocaciones independientes de la interfaz. No acredita que ChatGPT, Codex, Work o Goose consuman automáticamente el paquete.

## Almacenar con encabezado
En nuevos hitos relevantes, conservar el texto original en el mismo registro: `Título: ...`, `Subtítulo: ...`, `Resumen: ...` en tres líneas, línea vacía y detalle. Límites 80, 120 y 300 caracteres respectivamente; sin secretos. No migrar ni inventar resúmenes históricos. El resumen no sustituye restricciones o evidencia.

La candidata local ofrece `contexto_operativo.preview(snapshot, budget=2000)`: referencias y encabezados explícitos que caben en el presupuesto. Los registros antiguos quedan referenciados; los detalles no salen. Estado `orientation_only`: revisar vigencia y restricciones antes de actuar. No es un sobre de traspaso ni una operación desplegada de interfaz_chat.
