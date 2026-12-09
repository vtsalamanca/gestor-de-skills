# LAB-OPS — operaciones y mantenimiento del laboratorio

## Entrada y limites
Para trabajos duraderos del laboratorio, consultar el estado real de LAB-HOOKS y LAB-OPS. Si esta disponible la herramienta `debian_lab_hooks_estado`, la consulta sin argumentos devuelve el campo operations: panel agregado, expedientes, regresion, archivo, propuestas y alertas. Para una tarea vinculada usar task_id y, si procede, include_context. No asumir que todos los chats exponen esa herramienta ni que el informe esta actualizado; comprobar su antiguedad. No confundir la respuesta MCP con el resultado semantico de un trabajo.

## Vinculacion explicita
Recuperar primero el expediente exacto del Bibliotecario y crear un plan de criterios y recibos verificables cuando corresponda. En el workspace operativo de Control Debian:
`python3 -B lab_ops_v1.py submit ID EXPEDIENTE RUTA_RELATIVA`.
Requiere plan.json existente bajo proyectos y un expediente identificado. El vigilante procesa la declaracion, verifica el hash del plan y conserva la vinculacion; no deduce identidades ni otorga permisos. Maximo ocho trabajos activos. Consultar el estado antes de repetir una declaracion. No crear un expediente ni una tarea para consultas triviales. LAB-GATE verifica receipts.json; el cierre sigue sujeto a revision y evidencia.

## Panel y aprendizaje
El panel privado se actualiza al terminar el vigilante, aproximadamente cada dos minutos, mientras Debian y sus servicios estan activos. La revision diaria consulta el conjunto de expedientes con paginacion y declara cobertura y errores. Las alertas generan candidatos de aprendizaje, no instrucciones aprobadas. El analisis de incidentes revisados emplea control_evidencias y exige artefactos, identidad, hashes y contraste con reglas existentes. Puede detectar duplicados; no modifica skills, permisos ni politicas automaticamente. Reconciliar postcondiciones antes de repetir operaciones inciertas.

## Seleccion de agentes
`python3 -B lab_ops_v1.py recommend deterministic|review|development|research|browser|model_local`.
Es una recomendacion, no un lanzador. Operaciones deterministas: scripts; revision: Igor o scripts con operaciones permitidas; investigacion: Chat; desarrollo: Codex solo con cuota incluida confirmada y autorizacion; inferencia local: Goose solo con modelo local disponible y autorizado; navegador: acceso autorizado. Si el proveedor o coste es desconocido, no invocarlo.

## Regresion y evidencias
El servicio local lab-ops-daily y su temporizador ejecutan la regresion sin red a las 04:30 hora local, si Debian esta operativo (temporizador persistente). Protegen el repositorio real y usan copia temporal escribible cuando las pruebas lo requieren. Revisar resultado, antiguedad, huellas y cobertura; no afirmar que detecta todas las regresiones. Un cambio legitimo de codigo o HEAD exige revisar las huellas y renovar deliberadamente la linea base tras pruebas. No autoaprobar cambios.
El archivo local usa copias SQLite verificadas, con umbral del 75% de capacidad y limite agregado de 64 MiB. No purga registros activos ni libera por si mismo su espacio. Al alcanzar un limite, revisar retencion autorizada. No exportar registros privados, prompts, argumentos, credenciales ni respuestas. Los hashes locales no garantizan inmutabilidad frente al mismo usuario del sistema.

## Operacion y recuperacion
Consultar el estado del servicio y del panel a traves de Control Debian autorizado. Las utilidades LAB-OPS ya estan desplegadas en el laboratorio; este documento no las instala. Mantener el vigilante original y la reversibilidad del lanzador MCP; no cambiar permisos, servicios o lineas base sin autorizacion aplicable. Consultar el expediente vigente para el procedimiento exacto de reversión. No confundir programado, ejecutado, homologado y cargado en un cliente.

## Panel unificado y consultas agrupadas
Si el despliegue local está disponible, usar `lab_ops_workflows_v1.py` en el workspace autorizado de Control Debian, por ejemplo `python3 -B lab_ops_workflows_v1.py overview`. Objetivos permitidos: overview, automations, efficiency, project (requiere --work con ID exacto), release, regression, workspace, recovery y agents. Son consultas de solo lectura: no recolectan portales, no reintentan, no publican ni cierran tareas. El panel agrega Doctor, Supervisor y recibos, con vigencia explícita. Si el despliegue ofrece `publication_observation`, contrasta resguardos privados existentes, identidad y hashes de la versión; `observed_archive_match` significa coincidencia de archivos en una observación fechada, no publicación remota actual. Comprobar `age_seconds`, servicio y manifiestos de integridad; ante un cambio autorizado, revisar únicamente las huellas afectadas con resguardo y regresión, nunca desactivar los controles. Distinguir cobertura y recepción, latencia de operación e inferencia. El MCP existente devuelve alertas agregadas; no presupone que todo el detalle esté expuesto. Verificar instalación y permisos antes de usarlo.
