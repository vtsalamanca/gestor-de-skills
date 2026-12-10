---
name: bibliotecario-memoria
description: Recupera expedientes, procedimientos aprendidos e hitos vigentes del laboratorio Debian; consulta Bibliotecario y registra hitos autorizados en SQLite. Para recuperar procedimientos de EducamosCLM o InfoJobs, incluso sin abrir sesión, leer también control-laboratorio. Contrasta la última revisión.
version: 0.3.31
---
# Bibliotecario — memoria y documentación

**Subtítulo:** continuidad y recuperación selectiva.

**Resumen:** localizar el expediente y estado vigente; consultar primero el resumen y luego únicamente la evidencia necesaria.

**Memoria operativa:** priorizar la habilidad y su referencia consolidada. Bibliotecario para estado vigente o investigar vacíos, contradicciones y fallos; aplicar [aprendizaje operativo](references/aprendizaje-operativo.md).

## Recuperar y actuar

1. Descubrir herramientas efectivamente anunciadas. No inferir disponibilidad, permisos ni identidad del expediente. Usar búsqueda por título y ámbito confirmado; contrastar coincidencias, reutilizar ID real y consultar última revisión y pendientes. No crear registros de prueba para simular activación. No mezclar proyectos ni reutilizar IDs de ejemplo.
2. Sin expediente identificado, resolverlo con find/brief o las herramientas tipadas visibles, como debian_bibliotecario_buscar y debian_bibliotecario_resumen cuando existan. Para consulta transversal usar knowledge_status.py paginado hasta next_offset=null o declarar cobertura parcial. Leer [contexto operativo](references/contexto-operativo.md) para contratos exactos, búsqueda por proyecto, estados y registro.
3. Priorizar pending_knowledge/knowledge_pending, no next_actions histórico. Nunca cerrar por semejanza o antigüedad. Una transición requiere evidencia posterior del mismo expediente y clave idempotente; un pendiente bloqueado no está resuelto. Confirmar originales, versión y condiciones. `review_required` exige revisar y paginar `review_actions`: cero abiertos no significa cierre; no ejecutar históricos.
4. Para recuperar un procedimiento de EducamosCLM, InfoJobs, BrowserLearn o un servicio del laboratorio, leer también [control-laboratorio](../control-laboratorio/SKILL.md) y su referencia operativa, incluso en solo lectura. Para continuar un incidente web, leer [acceso_webs](../acceso_webs/SKILL.md). Omitir dependencias en consultas conceptuales.
5. Python estándar y SQLite local; coste adicional 0 €. Si las herramientas tipadas faltan, usar interfaz_chat.py con JSON por stdin en Debian autorizado. Si falla el canal, consultar [continuidad y alternativas](references/interpretacion-y-continuidad.md); no simular acceso ni eludir denegaciones. No exponer credenciales ni datos de otros expedientes.

## Biblioteca central: habilidades, proyectos y herramientas
Ver [ciclo de vida](references/ciclo-vida-contexto.md): distinguir habilidades generales, proyectos y herramientas por `functional_type`, no por URI. `native_read_state=observed_only` no acredita acceso. Si el lector nativo no anuncia la URI, consultar `private_export` si existe: resguardo privado descargado por la vía oficial con autorización del titular, distinto de lectura nativa. Leer desde la raíz local `~/bibliotecario-piloto/` solo con acceso autorizado y verificar `manual_sha256`. Si no existe o no es accesible, seguir `fallback_refs`; no eludir denegaciones, no inferir activación ni publicar datos privados.

Consultar índices originales de habilidades versionadas, MCP y utilidades. Gestor mantiene manuales; ejecutor verifica contrato vivo y permisos. Buscar candidatos con debian_bibliotecario_catalog_search si está anunciado o interfaz local catalog_search. Ejemplo: `{"action":"catalog_search","query":"salud conexion host","kind":"all","limit":5}`. No exigir consulta de catálogo para cada tarea trivial, ni sustituir find/brief o dependencias obligatorias.

Leer [ciclo de vida del contexto](references/ciclo-vida-contexto.md) para recuperar procedimientos, cautelas, routing_refs y antecedentes de ámbito explícito. Ejemplos: LocalSend enviar archivo → conectividad-local y LAB-CONNECT; salud conexion host → control-laboratorio y salud tipada. Routing-v3 usa también encabezados canónicos, no certifica L4. No abrir conectividad-local para recuperar respuestas entre chats salvo que también se trate de dispositivos o redes. Comprobar coverage, fuente, versión, vigencia y disponibilidad. Un índice ausente o candidato recuperado no acredita ausencia, ejecución ni autorización. No crear otra memoria.

## Registro verificado y continuación

- Guardar solo documentos útiles y hitos sustanciales, con título, subtítulo, resumen y detalle en el mismo registro, decisión, evidencia, fallo y próximo paso. No inventar resúmenes históricos, guardar secretos ni transcripciones completas. Verificar rutas y evitar duplicados. Para proyectos ordinarios, registrar proactivamente al completar fase, cambiar objetivo o cerrar; aplicar primero la excepción de autorización siguiente.
- Identificar expediente real, usar operación de registro anunciada o record_and_brief con clave estable, tipos decision|constraint|verified_result|next_action|failure. Confirmar write.status=saved o duplicate idéntico, write.revision y relectura mediante brief o verificación tipada. Si falta evidencia, recuperar resumen; si persiste duda, REGISTRO_NO_VERIFICADO. No repetir efectos inciertos.
- El registro no sustituye el trabajo pendiente. Continuar fases viables autorizadas hasta terminar o bloqueo real. No prometer ejecución posterior sin mecanismo probado. No confundir habilidad instalada con activación, declaración con escritura o traza con éxito. Una skill no ejecuta hooks ni garantiza guardar tras cierre brusco.
- Contratos, ejemplos y control de calidad de ejecutores: [contexto operativo](references/contexto-operativo.md).

## Excepción: autorización de catalogación, resguardo y distribución

Lectura y recuperación permitidas. Para hitos, documentos, inventarios, checkpoints o copias relativos a habilidades/herramientas, pedir **autorización expresa específica previa** para catalogar, respaldar, registrar o publicar. Indicar elementos, destino y coste/cuota; una autorización de desarrollo no incluye esas fases. No repetir la pregunta si el mismo lote ya está autorizado. Sin permiso, informar RESGUARDO_PENDIENTE_AUTORIZACION o CATALOGACION_PENDIENTE_AUTORIZACION sin registrar esos estados ni crear respaldos anticipados; continuar trabajo permitido. Aplicar [protocolo de autorización](../inventariar-skills/references/autorizacion_catalogacion_y_resguardo.md). Esta excepción no elimina el registro proactivo de proyectos ordinarios, sujeto a sus permisos.

## Contexto compacto y continuidad

- [Contexto operativo](references/contexto-operativo.md): compact_context con ID exacto, budget_chars 500–30000, referencias por defecto; include_text:true solo lectura local autorizada. Mantener restricciones y pendientes esenciales; revisar omisiones, truncamiento y revisión. Caracteres no son tokens. Un resumen no es memoria completa.
- [Ciclo de vida](references/ciclo-vida-contexto.md): índice breve, recuperación activa, caducidad y referencias. No borrar históricos, retirar restricciones ni instalar política de purga sin autorización.
- [Traspaso seguro](references/traspaso-seguro.md): usar traspaso_seguro.py o context_handoff/context_reconcile según contrato vivo. Reconciliar destino, revisión y alcance antes de repetir una escritura; los recibos no delegan permisos ni acreditan identidad, recepción o activación.
- [Interpretación y continuidad](references/interpretacion-y-continuidad.md): contrastar hechos, contradicciones e hipótesis; no cerrar pendientes por coincidencias superficiales. Conservar alternativas autorizadas del laboratorio, sin inferir permisos ni exportar datos privados.
