# Aprendizaje operativo acumulativo (2026-12-04)

**Subtítulo:** consolidar conocimiento útil sin saturar el contexto.

**Resumen:** recuperar primero lo fijado, comprobarlo y proponer mejoras tras resolver errores; usar histórico solo como evidencia.
La fuente ordinaria de conocimiento es la habilidad vigente y su referencia consolidada. El histórico conserva evidencias, no dicta el procedimiento de cada operación. Recuperarlo solo ante vacío, contradicción, fallo o necesidad de verificar la vigencia.
## Ciclo de aprendizaje
1. Capturar un resultado verificable: objetivo, capacidad, contexto, mecanismo y versión, condiciones, fecha, resultado y referencia original; excluir secretos y datos privados innecesarios. No inventar campos faltantes.
2. Conservar evidencia original en el Bibliotecario siguiendo su protocolo. Registrar contradicciones y cambios sin borrar éxitos históricos; revisar vigencia antes de generalizar.
3. Consultar primero la referencia consolidada. Si no basta, investigar por capacidad en ámbitos autorizados mediante los procedimientos de recuperación vigentes; no recorrer todos los expedientes por defecto ni confundir una coincidencia con permiso.
4. Leer los registros originales pertinentes y contrastar entorno actual, contrato y permisos. Un resultado histórico no garantiza éxito ni aplicabilidad. Una coincidencia léxica, incluso completa, no demuestra vigencia.
5. Aplicar solo el procedimiento que resulte apropiado y autorizado. Una denegación de seguridad no habilita otro ejecutor. Ante ausencia de evidencia, reconocer incertidumbre y buscar formulaciones alternativas dentro del ámbito permitido.
6. Verificar efecto real, costes y necesidad de intervención. Comparar contra la línea base anterior, registrar el resultado y promover una regla transversal solo tras revisión y evidencia suficiente en casos independientes.
## Evaluación independiente
Separar métricas: cobertura de memoria, recuperación de referencia correcta (top-1/top-3), lectura, selección adecuada, ejecución autorizada, verificación del efecto, tiempo/intervenciones y coste. Medir controles negativos y contradicciones. Una prueba unitaria o un recibo de lectura no acredita la conducta de un chat nuevo.
Usar casos ciegos con paráfrasis y tareas de ámbitos diferentes; comparar versión anterior/nueva con mismo modelo, herramientas y permisos. Conservar conjunto de prueba independiente del usado para ajustar vocabulario. No promocionar aprendizajes con caída en seguridad o calidad. Reutilizar evaluadores L4 y `control_evidencias.py`; no instalar observadores externos por defecto.
## Límites
La recuperación histórica es local y no se usa por defecto. Los experimentos léxicos no sustituyen una búsqueda semántica general ni descubren automáticamente todos los proyectos relevantes. La autorización y disponibilidad se verifican por separado. No crear una segunda base de conocimiento ni exportar registros privados.
Fuentes de diseño: ECC continuous-learning-v2; Anthropic skill-creator; LongMemEval; Agent Workflow Memory (ICML 2025); Microsoft Research Agent Skills Can Be Harmful (2026). Adaptación propia; no se instala código de terceros.

## Iniciativa de aprendizaje al cierre
Ante un error material resuelto y comprobado, detectar por iniciativa propia el conocimiento reutilizable y proponer su incorporación al usuario, sin esperar recordatorio. Distinguir una primera evidencia de una regla general consolidada. No esperar tres incidentes para proponer una mejora.
La propuesta concreta indica qué falló, causa acreditada o incertidumbre, solución y prueba, habilidad existente de destino, regla generalizable y verificación futura. Consultar primero el conocimiento existente para no duplicarlo; si ya estaba documentado, corregir la recuperación o aplicación en vez de añadir otra regla.
Agrupar propuestas relacionadas y distinguir propuesta, aprobación, cambio local, distribución y aplicación real. Mantener el protocolo de autorización de catalogación, resguardo y publicación. No convertir la reflexión en cambios automáticos de permisos, ni interrumpir una tarea aún viable por pedir aprobación de una propuesta.

[Ciclo de vida y condensación selectiva](ciclo-vida-contexto.md): presupuesto, vigencia, retención y evaluación. Consultar solo al condensar o revisar memoria.
