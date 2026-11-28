# Auditoría de cambios y trazabilidad

`tools/auditoria_cambios.py`: herramienta local propia, sin red ni ejecución de código inspeccionado. Complementa `verificador_trabajo.py`, `prueba_correccion.py` y `control_evidencias.py`; no los sustituye. Invocar con `python3 tools/auditoria_cambios.py ACCION --input solicitud.json` y, cuando proceda, `--root DIRECTORIO_AUTORIZADO`.

Operaciones:
- scan: sources (id → texto). Señales estáticas, posiciones y conteos sin emitir valores coincidentes; no afirma vulnerabilidades.
- verify_supply: entries (id, origin, commit, artifact, sha256) y raíz autorizada. Verifica hashes y pins, no reputación, licencia ni dependencias transitivas.
- compare_supply: old,new. Identifica cambios y procedencias distintas.
- impact: sources (módulo Python → texto), changed. Grafo de importación estático y señal de incertidumbre dinámica; no garantiza grafo completo.
- freshness: records, versions, today. Señales de versión desconocida, revisión vencida y referencias sustitutorias; no elimina conocimiento.
- regressions: baseline, mutants. Contrasta recibos de mutación, no ejecuta código ni certifica independencia.
- research: required, observations. Identifica objetivos con fuentes confirmadas y los pendientes; no verifica veracidad automáticamente.
- release: path relativo, manifest, raíz. Revisa ZIP sin extraer, miembros, hashes y límites; no publica ni acredita autenticidad.
- dashboard/html: rows. Resume estados declarados; no convierte una etiqueta en evidencia. HTML sin scripts, salida por stdout.

Ejemplos: tests/test_auditoria_cambios.py. Usar solo sobre datos autorizados y no transportar secretos. Las señales son hipótesis para revisión; comprobar la procedencia real de todos los recibos. La integridad del ZIP no demuestra que el complemento esté instalado. No instalar código externo ni publicar registros sin autorización.
