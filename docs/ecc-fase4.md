# Fase 4 — gestión de contexto y agentes

Pilotos experimentales, sin despliegue en producción.

- 14: presupuesto explícito de caracteres o mediciones nativas de tokens; no confundir ambos. En el expediente real revisión 46, 80 registros y 31.053 caracteres de entrada: con presupuesto 1.500 se omitieron 10 registros esenciales; con 3.000, 2; con 6.000 se conservaron todos los esenciales (5.953 caracteres serializados, 21 registros). El estado incompleto obliga a recuperar información. No es compresión semántica sin pérdidas ni medición de tokens de sesión.
- 15: correlación de capas conexión, autorización, capacidad, ejecución, verificación y entrega. Prueba con evidencia histórica de reconciliación local: ejecución y verificación acreditadas; faltan evidencias de otras capas, incluida recepción. No atribuye causa por orden de capas ni reintenta automáticamente.
- 16: benchmark con fixture idéntico, rúbrica mecánica, cobertura y medidas explícitas. Un turno real Codex incluido, efímero, read-only: acertó clasificación sintética de entrega sin recepción, 5.068 ms, 26.355 tokens de entrada (13.952 cacheados) y 15 de salida, sin herramientas. No constituye evaluación general, ni prueba L4. Goose instalado pero ejecución/cuota no comprobadas; Igor inactivo y Ollama no responde. No hay ranking comparativo válido.
- 17: contrato de revisión por fuentes distintas, huellas de sujeto y artefacto, desacuerdos y duplicados. Probado con fixtures; independencia real no acreditada, aprobación automática deshabilitada.
- 18: selector de candidatos según disponibilidad, capacidades verificadas, permisos y coste. Ante solicitud de selección espontánea homologada, bloqueó todos los candidatos: Codex carece de validación E2E y los demás de evidencia suficiente. No ejecuta ni concede permisos.

Pruebas propias acumuladas 144, batería conjunta 311. Persisten advertencias SQLite heredadas (ver log completo). No se han activado servicios, hooks ni dependencias; no se ha usado proveedor de pago por uso ni comprado créditos. Los datos de ejecución privados permanecen fuera del repositorio.
