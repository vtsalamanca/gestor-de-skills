# Observación local de Codex

`tools/observacion_codex.py` clasifica eventos existentes en memoria, sin conservar comandos, respuestas ni transcripciones. No activa hooks, no cambia confianza, ni prueba lectura de habilidades automáticamente.

- `hook_fixture`: entrada JSON por stdin, normaliza un evento sintético con clave efímera y devuelve solo metadatos seudonimizados. No utilizar la clave efímera para correlacionar sesiones.
- `trace`: entrada JSONL autorizada por stdin, hasta 8 MB. Devuelve recuentos y lecturas candidatas; una mención o comando de lectura no prueba contenido íntegro ni activación.
- `match_manifest`: función de análisis de salida autorizada en memoria, compara fragmentos o contenido con manifiestos fijados. Distingue lectura íntegra con ruta, contenido sin ruta confirmada, coincidencia parcial y mención. La coincidencia no acredita carga oculta ni selección general.

No almacenar trazas crudas ni credenciales. Mantener los ensayos nativos L4 separados de los casos simulados. La instalación de observadores persistentes o hooks requiere autorización propia y prueba de compatibilidad, límites y privacidad. No se instala el observador persistente del piloto.

El clasificador añade `path_evidence`: `exact_catalog_path` (ruta absoluta literal del catálogo), `compatible_suffix` (solo coincidencia compatible) o `unconfirmed`. El campo histórico `path_confirmed` no distingue los dos primeros. Ninguno demuestra por sí solo la llamada de sistema ni la inyección interna. Las pruebas con instrucciones AGENTS.md son guiadas, no L4 espontánea.
