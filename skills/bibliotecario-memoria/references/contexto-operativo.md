# Contexto operativo compacto y traspaso referencial

Implementación local propia, `tools/contexto_operativo.py`, integrada por `deploy_local_bibliotecario.py`. No crea almacén adicional, no cambia la SQLite ni transmite permisos. Usa el ID exacto del expediente ya identificado; comprueba la revisión y la vista de pendientes antes y después de leer los checkpoints. Los estados históricos sin revisar no se convierten en acciones abiertas.

Ejemplo de solicitud local a interfaz_chat.py:
```json
{"action":"compact_context","work":"ID_CONFIRMADO","budget_chars":6000,"include_text":false}
```
Con include_text verdadero solo para lectura local autorizada, devuelve parte de los registros, no una memoria completa. El filtro de secretos es parcial. Conservar los datos privados en Debian. Los hashes de contenido tampoco son firmas ni autorización.

Para traspasar: context_handoff con work, budget_chars, sender, recipient; conservar el sobre por un canal permitido. El receptor solicita context_reconcile con work, recipient y envelope. Si cambió el expediente, falta un registro esencial, no coincide la referencia o se truncaron pendientes, devuelve recovery_required. Releer y verificar antes de actuar. Nunca usar un recibo como permiso.

Comprobación: prueba sintética de aislamiento de proyectos, revisión obsoleta, omisión de esenciales, redacción parcial, integridad, conflictos y presupuesto; prueba local mediante dos invocaciones independientes de la interfaz. No acredita que ChatGPT, Codex, Work o Goose consuman automáticamente el paquete.
