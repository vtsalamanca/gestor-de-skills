# Comparación incremental de snapshots

`tools/comparar_snapshots.py` compara dos extracciones normalizadas de un mismo origen, ámbito y versión de esquema. No consulta portales, no escribe en la caché ni acredita por sí mismo cobertura o actualidad.

Entrada JSON: old y new, cada uno con source, scope, schema (identificadores estables), captured_at (ISO 8601 con zona), coverage (complete, partial, unknown) e items (mapa de identificador estable a registro normalizado). Excluir campos volátiles de presentación solo si el contrato del consumidor los considera irrelevantes; mantener precio, estado y campos que afecten a su decisión. No almacenar credenciales o datos sensibles en el snapshot.

Ejecutar `python3 tools/comparar_snapshots.py --input solicitud.json`. Devuelve nuevos, cambios, ausencias bajo cobertura completa declarada y ausencias no confirmadas. Una extracción parcial, vacía sin explicación, inaccesible o de otro ámbito nunca equivale a «sin novedades». Verificar de forma independiente cobertura, fecha, origen y permiso antes de suministrar complete. La salida del CLI dice comparison_only y source_coverage_independently_verified=false. Nunca eliminar automáticamente registros por ausencia.

Reutilizar el validador de navegación disponible y los recibos reales del consumidor. Una simulación histórica no acredita búsqueda viva ni recepción del informe. Aplicar límites de frecuencia, tamaño y coste.
