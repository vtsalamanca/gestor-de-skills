---
name: control-laboratorio
description: Coordina el laboratorio con Control Debian, diagnóstico MCP y salud de conexión del host, automatizaciones y recuperación de procedimientos (EducamosCLM, InfoJobs, Buscar Curro, ATE), incluso sin abrir sesión. BrowserLearn, Firefox, LAB-AUTH, GitHub, publicación de skills y agentes Goose/Igor. Contrasta Bibliotecario y especialistas. Apertura de chats ChatGPT, CDC: encargos/respuestas, recuperación verificada.
version: 0.2.29
---

# Control del laboratorio — entrada principal

**Regresión de una capacidad conocida:** aplicar obligatoriamente [recuperación del procedimiento homologado](references/25-recuperar-procedimiento.md) antes de diagnosticar dependencias, cambiar software o pedir intervención. Consultar primero el procedimiento consolidado; acudir al Bibliotecario si falta evidencia o estado vigente. Contrastar contrato y versión activos.

## Entrada y dependencias obligatorias por intención
- Una comprobación operativa de BrowserLearn (por ejemplo, emparejamiento Firefox sin alterar el perfil) requiere leer este manifiesto **y** `acceso_webs`, aunque no se diga Debian; no confundir con una explicación conceptual de Firefox o CAPTCHA.
- Recuperar procedimiento o incidente de un servicio propio: añadir `bibliotecario-memoria`; si es web, añadir `acceso_webs`. Código, regresión o publicación: añadir `ingenieria-fiable`; para distribución del complemento, `integrar-skills`.
- El especialista que inicia la tarea debe completar esas lecturas, no limitarse a citar los nombres. Si un manifiesto no está disponible, declarar dependencia pendiente, sin atribuirse lectura ni inventar permisos.
- Si MCP devuelve "not initialized", aplicar la recuperación segura de la referencia de Control Debian enlazada más abajo. La salud de Debian no demuestra que la sesión del cliente esté inicializada.

## Delegación explícita al recuperar procedimientos
En recuperación de EducamosCLM o InfoJobs abrir [bibliotecario-memoria](../bibliotecario-memoria/SKILL.md); para InfoJobs, Firefox o BrowserLearn abrir también [acceso_webs](../acceso_webs/SKILL.md). Para corrección de código o publicación autorizada abrir [ingenieria-fiable](../ingenieria-fiable/SKILL.md). Leer los manifiestos necesarios antes de actuar; no basta mencionar sus nombres ni inferir permisos. Mantener las demás tareas simples fuera de estas reglas.


**Entrada de recuperación:** leer el [índice operativo y mapa de habilidades](references/20-indice-operativo.md) antes de elegir un procedimiento histórico; usar versiones y pruebas como evidencia, no como promesa de activación automática.

## Conectividad entre dispositivos
Para LocalSend, Tailscale, Taildrop, transferencias con Android y diagnostico de canales, leer [conectividad-local](../conectividad-local/SKILL.md). LAB-CONNECT no sustituye permisos ni CDC.

## Conversaciones ChatGPT
CDC: consultar [07-agentes-y-cdc.md](references/07-agentes-y-cdc.md) y el protocolo local antes de declarar que falta una herramienta específica.
[Abrir chat, enviar consultas y recuperar respuestas de conversaciones ChatGPT](references/22-conversaciones-chatgpt.md). Verificar cada efecto.

## Evaluación operativa y entregas

Para contrastar capacidades, diagnósticos, contratos MCP, agentes y entregas, consultar [evaluación operativa](references/evaluacion-operativa.md). La herramienta local `tools/evaluacion_operativa.py` complementa Doctor y Supervisor con análisis de recibos explícitos; no ejecuta, instala, elimina ni concede permisos. Separar evidencia de cada cliente y confirmación del destinatario.

## Misión, límites y activación
Esta es la **habilidad de coordinación operativa** del laboratorio. Se activa ante referencias al laboratorio, Debian, Control Debian, Igor, Goose, Ollama, Bibliotecario, credenciales del laboratorio, LAB-AUTH, integración entre chats, tareas locales, navegador autenticado, programas, servicios, backups, sincronización GitHub/ChatGPT o diagnóstico de sus herramientas. Para cuestiones externas o triviales no conectadas al laboratorio, no activarla por rutina.

**No es un ejecutor ni una fuente omnisciente.** Una skill no crea herramientas, permisos, sesión, memoria automática, autenticación ni ejecución desatendida. Comprobar todo en la sesión presente. El objetivo es recordar **cómo buscar la verdad operativa**, seleccionar la ruta autorizada, actuar con controles y documentar resultados, nunca repetir una arquitectura histórica sin comprobar.

## Contrato de arranque (siempre que exista trabajo operativo)

Consultar primero el procedimiento consolidado del [índice operativo](references/20-indice-operativo.md). Recuperar histórico solo ante vacío, duda o fallo. Verificar contrato y permisos actuales.
1. **Recuperar el objetivo real:** conservar restricciones, permisos ya concedidos, proyectos, resultados anteriores, coste máximo 0 € adicional; no hacer repetir decisiones ni reabrir asuntos resueltos. Identificar el expediente correcto del Bibliotecario por título, recuperar últimas revisiones y distinguir hechos probados, hipótesis, caducidad y pendientes.
2. **Verificar entorno actual:** descubrir las herramientas MCP y plugins realmente disponibles; verificar conexión, usuario, host, perfil, repositorio, servicio y alcance de permisos. Control Debian — Sustituto independiente es la vía preferente de Debian; no asumir que todas sus herramientas históricas se encuentran hoy en el catálogo. Un diagnóstico aislado de túnel no invalida otro canal que sí responde.
3. **Consultar fuente canónica local antes de intervenir:** proyecto Debian y su procedimiento más reciente; Biblioteca de manuales y catálogo como índices, no como autoridad sobre un estado vivo. Leer código, servicios, documentos y estado Git cuando importen. Identificar las rutas usando las referencias; no buscar indiscriminadamente secretos o todo el HOME.
4. **Elegir el procedimiento de menor coste y mayor fiabilidad:** reutilizar adaptadores, pruebas y herramientas homologadas; plan de cambios y reversión para mutaciones. Seguir el orden de la tabla de enrutamiento más abajo.
5. **Ejecutar por lotes proporcionados:** operaciones autorizadas y acotadas; pruebas estáticas/sintéticas antes de pruebas reales. No usar Desktop Commander cuando Control Debian cubre el caso. No abrir veinte navegadores o ventanas; identificar los recursos propios de la prueba y cerrarlos al terminar, sin cerrar sesiones del usuario.
6. **Validar extremo a extremo:** distinguir que el comando salió bien de que el objetivo se cumplió; leer resultado, contrastar datos y detectar efectos colaterales, estado de servicios, integridad Git y residuos. No equiparar sesión válida con mensajes extraídos, ni temporizador activo con notificación entregada.
7. **Registrar con garantía y cerrar:** si la operación lo justifica, hito idempotente en expediente correcto del Bibliotecario y relectura; al modificar skills/herramientas, aplicar las autorizaciones de catalogación/resguardo según las habilidades existentes (la orden explícita actual cubre el lote aprobado, no proyectos futuros). Documentar fuente, versión, prueba, coste, incertidumbre, siguiente acción y rollback; no declarar finalizado lo no demostrado.

## Recuperación por capas y pruebas de continuidad (23/11/2026)
- Diagnóstico MCP **sin reiniciar servicios**: [mcp_sesion_diagnostico.py](tools/mcp_sesion_diagnostico.py). Un error `Session terminated` con servidor systemd activo justifica sospecha de cliente/transporte, pero NO identifica la capa exacta. Registrar error del chat por separado y no repetir escrituras dudosas.
- Cierre histórico de errores: la misma revisión admite --close-proven-failures si systemd acredita inequívocamente el error y no hay justificante válido. El estado terminal failed_effects_unknown significa servicio fallido, efectos parciales desconocidos, sin reintento. No equivale a not_applied.
- Revisión de operaciones inciertas: [supervisor_revision.py](tools/supervisor_revision.py). Solo reconcilia automáticamente la operación **aplicada** si `supervision_diaria.inspect` prueba fecha, hora, propiedad, permisos, estado y SHA del justificante. La falta de justificante histórico NO demuestra `not_applied` y deja `unknown` sin nuevos efectos.
- Ejercicio no destructivo de restauración: [ensayo_restauracion.py](tools/ensayo_restauracion.py). Una copia SQLite recuperada y `PRAGMA integrity_check=ok` es evidencia acotada a bases; **nunca** declarar restaurada una VM, Firefox ni llaveros sin prueba aislada adicional en el anfitrión.
- Resultados y protocolo de la segunda auditoría: [21-mejoras-revision-20261123.md](references/21-mejoras-revision-20261123.md).
- Evaluación L4: [eval_skill_routing.py](tools/eval_skill_routing.py) y [casos positivos/negativos](references/eval_cases.jsonl); requiere observaciones reales con evidencia y versión pertinente; los informes aportados por el usuario no son trazas observadas. La puntuación offline sintética no certifica activación universal.

## Enrutamiento de herramientas

Consultar [capacidades y enrutamiento detallado](references/15-herramientas-y-capacidades.md) antes de elegir ejecutor.
- Control Debian: preferir operación tipada autorizada, recoger tickets [02](references/02-control-debian.md); Bibliotecario: expediente exacto, lectura posterior [03](references/03-bibliotecario.md).
- Autenticación: comprobar sesión, LAB-AUTH, puente TPM2 y colección correcta antes de pedir desbloqueo; [04](references/04-lab-auth.md). BrowserLearn solo para recorridos consentidos [16](references/16-procedimientos-especializados.md).
- Automatizaciones: no repetir colector por fallo de entrega [05](references/05-automatizaciones.md); GUI y mantenimiento [06](references/06-escritorio-y-mantenimiento.md); Igor, Goose, Ollama y CDC [07](references/07-agentes-y-cdc.md).
- Código, publicación y recuperación: [08](references/08-git-y-skills.md), [09](references/09-rutas-y-fuentes.md), [12](references/12-recuperacion.md).
- Incidencias y permisos [10](references/10-incidencias-y-seguridad.md); Doctor, Supervisor y reconciliación [18](references/18-fiabilidad-y-recuperacion.md); agentes y gasto [19](references/19-controles-agentes.md).

## Relación con las diez skills originales
No sustituirlas ni copiar sus manuales: **organizaciondeltrabajo** coordina fases y presupuesto; **ingenieria-fiable** especifica pruebas, diagnósticos y regresiones; **acceso_webs** gestiona modalidades de navegación y autenticación; **bibliotecario-memoria** impone recuperación y registro; **buscar-comparar-productos** resuelve compras sin construir históricos propios; **descubrir-skills**, **auditar-skills**, **crear-skills**, **integrar-skills** e **inventariar-skills** gestionan el ciclo de vida de capacidades. Esta habilidad actúa como **enrutador y manual de integración**, no como una undécima versión de las otras.

Aplicar primero [01-arquitectura.md](references/01-arquitectura.md) y [09-rutas-y-fuentes.md](references/09-rutas-y-fuentes.md) para localizar el componente y su documento real. Aplicar [11-pruebas-y-aceptacion.md](references/11-pruebas-y-aceptacion.md) a toda modificación sustancial.
Para el **inventario individual MCP**, leer [17-inventario-operativo.md](references/17-inventario-operativo.md), comprobar la captura local y contrastarla con el catálogo efectivo de este chat. Para analizar eficiencia y posibles redundancias, usar `tools/eficiencia_mcp.py` sobre el inventario observado, sin atribuir a su proxy textual un coste real de tokens y sin desconectar herramientas automáticamente. La visibilidad de una función NO es una prueba de operación. Consultar también [15-herramientas-y-capacidades.md](references/15-herramientas-y-capacidades.md) para seleccionar funciones del conector y [16-procedimientos-especializados.md](references/16-procedimientos-especializados.md) para operaciones de impresión, multimedia, Windows, navegación y periféricos. Consultar además [13-lecciones-reutilizables.md](references/13-lecciones-reutilizables.md) para incidentes históricos y [14-guia-rapida.md](references/14-guia-rapida.md) como checklist de entrada y cierre.

## Salvaguardas inderogables
- Coste marginal **0 €** por defecto: no llamar a APIs de pago por uso, saldo promocional, runners facturables ni herramientas externas de coste desconocido sin estimación fiable y consentimiento específico.
- Secreto significa secreto **también en un chat, log, commit, ZIP, pantalla o reporte de diagnóstico**: nunca exportar contraseñas, cookies, tokens OAuth, OTP, perfiles de navegador, llaveros, correo escolar o currículum a un repositorio público/plugin. Leer metadatos seguros en vez de volcados.
- No elevar privilegios, desactivar sandbox, editar políticas MCP, manipular permisos generales o evadir CAPTCHA/anti-bot por conveniencia. Ante rechazo: localizar si es permiso local, MCP, plataforma, red, sitio o autenticación; corregir dentro del alcance permitido.
- Nunca borrar perfiles, resguardos, procesos ajenos, bases privadas o ramas con cambios sin inventario, autorización específica y rollback verificado. Respetar las ventanas y sesiones abiertas por el titular.
- No confundir PROBADO LOCALMENTE, VALIDADO E2E, PROGRAMADO, ENTREGADO, PUBLICADO o CARGADO EN CHAT NUEVO. Ante evidencia insuficiente, mantener explícitamente pendiente y ofrecer el paso comprobable.

- [LAB-HOOKS](references/23-lab-hooks.md) y [LAB-OPS](references/24-lab-ops.md).

**Incidente de tunel 401 y productividad:** [procedimiento](references/26-recuperacion-tunel.md).

### Salud temporal y administración
Consultar [mantenimiento del reloj](references/06-escritorio-y-mantenimiento.md#reloj-fiable-y-administración-autorizada). El Doctor verifica NTP; antes de tareas sensibles comprobar hora y autorización. Si se requiere privilegio del sistema, el titular usa su sesión propia; no convertir la autorización de comandos no privilegiados en acceso root.

**Gestión de ventanas X11:** [WMCTRL](references/wmctrl-x11.md).
