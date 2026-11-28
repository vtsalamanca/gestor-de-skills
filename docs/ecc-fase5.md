# Fase 5 — controles preventivos, regresión y vigencia

Pilotos 19–24, fuera del paquete de habilidades. No activados en producción.

- 19: retry_guard distingue fallo, resultado incierto, bloqueo, repetición de hipótesis y límite de intentos. El ledger real contiene dos operaciones de efectos inciertos; recomendación de reconciliar, no ejecutar de nuevo.
- 20: action_policy evalúa operaciones estructuradas, ámbito, efecto y coste. Acciones destructivas o externas requieren autorización explícita. No es un sandbox ni un analizador seguro de comandos arbitrarios; no sustituye permisos MCP.
- 21: supply_chain verifica pins exactos y SHA-256 de artefactos locales; identifica cambios de origen y manifest. 11/11 SKILL.md cotejados contra sus blobs del commit anterior local. No acredita autenticidad remota, dependencias transitivas ni seguridad de contenido.
- 22: regression_evidence clasifica recibos de mutación. Cinco mutaciones deliberadas de mecanismos críticos en copias temporales: todas detectadas mediante fallos de aserción con baseline verde; no se modificó el código original durante el experimento. No es una cobertura exhaustiva de mutaciones.
- 23: change_impact calcula dependencias estáticas transitivas por AST y señala incertidumbre de imports dinámicos. Un cambio de quality_gate afecta 14 módulos en el piloto actual (incluido el propio módulo). No asegura cobertura de contratos externos.
- 24: knowledge_freshness señala diferencias de versión, caducidad explícita y supersesiones a revisar, nunca invalida ni borra automáticamente. Solo 4 de 11 SKILL.md declaran version en este snapshot; cotejo local coherente, no verificación de vigencia histórica. Falta normalizar metadatos y conectar fuentes reales de versión.

## Correcciones de regresión en rama experimental
Se cerraron explícitamente conexiones SQLite en Doctor y pruebas de restauración/supervisión. El Doctor no contaba failed_effects_unknown como unsettled: test rojo reproducido (ok en vez de warning) y corregido. Batería completa 341/341, sin ResourceWarning de conexiones no cerradas en la ejecución con avisos habilitados.

No se han reejecutado operaciones inciertas, instalado software, modificado la rama principal ni publicado el complemento. Los recibos privados se conservan fuera de Git.
