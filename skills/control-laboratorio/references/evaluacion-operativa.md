# Evaluación operativa por evidencias

`tools/evaluacion_operativa.py`: herramienta propia, manual, sin acceso de red ni ejecución de comandos. No inicia agentes, no habilita hooks, no modifica configuración y no concede permisos. Solo lee un JSON explícito de tamaño limitado; para ledger se exige un fichero privado propio y SQLite en modo lectura.

Operaciones CLI: `python3 tools/evaluacion_operativa.py ACCION --input solicitud.json`.

- diagnose: events (run,id,layer,state,evidence_sha256), run. Separa conexión, autorización, capacidad, ejecución, verificación, entrega; el primer tramo sin acreditar no demuestra causa raíz.
- capabilities: requirements, observations. Nivel mínimo, evidencia y coste por superficie independiente; no heredar capacidades de Codex a ChatGPT.
- connector: contract y receipt. Distingue descubrimiento, transporte, resultado, relectura y cambios de contrato; nunca repite una escritura incierta.
- route: requirements, agents. Candidatos con nivel, coste, permisos y disponibilidad explícitos. No ejecuta; revisar permiso actual.
- resources: available_mib, cpus, requested_mib, workers, reserve_mib. Estimaciones, no medición del pico.
- specialists: needed, inventory. Candidatos revisados; sin instalación.
- review: subject_sha, criteria, reviews. Compara evidencia y discrepancias; la independencia real debe verificarse aparte.
- benchmark: cases, agents, runs. Fixtures fijos por hash y resultados por caso. Desconocidos no equivalen a cero. No ordenar agentes con cobertura incompleta.
- configuration: entries, expected. Señales sobre declaraciones habilitadas y permisos; sin eliminación automática.
- canary: required, checks. Distingue fixture y producción; no rollback automático.
- ledger: path (ruta autorizada al Supervisor). Resumen de estados y hashes sin leer mensajes.
- delivery: expected, stages. Colección, informe, transporte, confirmación del destinatario deben corresponder a la misma ejecución.

Para el control diario real, `python3 tools/auditoria_diaria.py --day AAAA-MM-DD` contrasta los dos informes del Supervisor con sus hashes y el informe inmobiliario con su matriz activa. Solo lectura; sin reejecutar recolectores ni enviar informes. No confirma cobertura de empleo/escuela ni recepción. Si falta algún archivo, informa auditoría incompleta.

Para una futura evaluación L4-R, conservar el banco histórico sin cambios y utilizar `eval_cases_v2.jsonl`: `expected_skills` obligatorias y `optional_skills` justificadas por intención. Las adicionales fuera de ambos grupos se revisan; no toda lectura complementaria es error. El evaluador admite ambas categorías y conserva el cálculo estricto histórico. Para recibos usar score_marker_receipts solo después de comprobar SQLite, campaña, versión, identidad del caso y hash del manifiesto mediante el lector privado. La función no verifica por sí sola el origen de sus entradas y no acredita una traza nativa. Incluye la cobertura frente al banco íntegro y rechaza variantes de protocolo mezcladas. Un bloqueo de transporte se etiqueta por separado; no excluir expectativas del denominador principal ni confundir una lectura declarada con un recibo validado o traza nativa. Nunca repetir tickets ni declarar una selección real a partir de pruebas sintéticas.

Los esquemas y ejemplos están en tests/test_evaluacion_operativa.py. Reutilizar preflight_agentes, Doctor, Supervisor y los recibos existentes. No crear bases de datos o servicios alternativos. Hashes y etiquetas de procedencia son referencias, no pruebas autenticadas de veracidad, revisión independiente ni recepción. Los datos y permisos vigentes deben contrastarse con su fuente. Nunca persistir secretos ni trazas completas.
