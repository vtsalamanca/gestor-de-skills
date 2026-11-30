# Procedimientos de carga progresiva

Consultar cuando SKILL.md lo indique. Los procedimientos históricos no sustituyen el runbook vigente.

## Distribución de trabajo
- **Chat:** coordinación, contexto, investigación, análisis, decisiones, documentación y consultas mediante conectores disponibles; opción inicial.
- **Análisis local:** inspección, pruebas estáticas, fixtures sintéticos, extracción de datos y depuración sin servicios externos cuando estén disponibles. No prometer acceso a PC si no está autorizado.
- **Codex:** implementación, refactorización y pruebas que justifiquen su cuota; agrupar un encargo coherente.
- **Work:** flujos UI/navegador y operaciones complejas que no tengan alternativa suficiente; no usar por rutina ni cambiar de modo sin intervención del usuario.
- **GitHub:** código, historial, fuente de verdad, integraciones y automatización definitiva; CI puntual tras validación local. GitHub público no significa que los datos escolares, credenciales o logs deban ser públicos. Secreto en repositorio público requiere revisar el código ejecutado y limitar permisos.


## Desarrollo local primero y validación remota selectiva
Cuando exista acceso local autorizado, inspeccionar estado de Git, rama y commit antes de editar; no sobrescribir cambios locales y preferir una única copia enlazada al repositorio. Implementar y probar primero localmente con linters, tests, fixtures, mocks y simulaciones reutilizables. Reservar GitHub Actions u otros runners para evidencia que no pueda obtenerse localmente —entorno, red, permisos, persistencia o integración— y evitar reejecuciones idénticas sin una hipótesis nueva. Registrar qué verificó cada prueba local y remota. La operación diaria definitiva puede seguir en un runner incluido si ése es el diseño acordado; no introducir llamadas a modelos, credenciales, cron ni gasto sin autorización. El trabajo local reduce iteraciones y minutos remotos, pero no implica por sí mismo menor cuota de Codex.


## Actualización bajo demanda al modificar una skill
**Único disparador ordinario:** una modificación autorizada de alguna skill del Gestor de Skills. No consultar versiones, GitHub o metadata del plugin al abrir cada conversación ni en consultas que simplemente usen las skills. Al modificar una habilidad, verificar en ese mismo trabajo fuente canónica, manifestos, release privada y, si procede, marketplace Codex, sin consultas repetitivas. Usar MCP local autorizado para edición, pruebas y empaquetado; la publicación se hará sobre el complemento existente mediante Plugin Creator cuando el ZIP pueda transferirse por una vía admitida, preservando release ID y presupuesto cero.
- Si están alineadas, continuar con el trabajo sin interrumpir al usuario.
- Si GitHub es más reciente, **proponer** la sincronización y, cuando afecte a catalogación, resguardo o difusión de esos registros, pedir autorización previa específica antes de publicar. Tras recibirla, emplear Plugin Creator conservando identidad, permisos y control de release.
- Si falta acceso, el coste no está acreditado, la publicación falla o las sesiones requieren recarga, continuar con la versión disponible cuando sea seguro y comunicar claramente el estado pendiente.
- No actualizar a ciegas ni entrar en bucles autorreferenciales: tras publicar, **una sola verificación** de la release; si falla, detener reintentos hasta obtener una hipótesis nueva.
- No hacer una comprobación remota en tareas triviales ni cuando el usuario prohíba consultas externas. No activar tareas programadas, GitHub Actions ni gastar créditos de Work/Codex para esta revisión.
Esta regla es una instrucción para el asistente que **carga** la skill: no constituye un servicio en segundo plano, no garantiza ejecución en chats donde la skill no esté disponible y no puede hacer que una caché se actualice por sí sola.

**Antes de toda publicación, consultar el runbook canónico** `skills/ingenieria-fiable/references/actualizar-skills.md`, incluidos casos de ruta Windows ≠ host del publicador, empaquetador obsoleto, mecanismo de transferencia comprobado y control `expected_release_id`. No derivar a Work por inercia ni repetir intentos fallidos sin cambiar hipótesis. Conservar evidencia del método que realmente funcionó.


## Tres conversaciones por proyecto cuando ayuden
`01 · CHAT — Dirección`; `02 · CODEX — Desarrollo`; `03 · WORK — Operaciones`. Al transferir tareas llevar ID, objetivo, estado, rutas, límites, autorizaciones y pruebas; al volver actualizar estado maestro. No es obligación crear hilos nuevos si solo añade fricción.


## Caso aprendido: Educamos, octubre 2026
Se realizaron demasiados ciclos manuales de editar Python en GitHub → commit → GitHub Actions → log para localizar partes de JavaScript. Antes de repetir ese patrón: recuperar el APK/código y JS disponible, analizar estáticamente/localmente, agrupar hipótesis y pruebas, reservar GitHub Actions para verificar integración y funcionamiento diario. Considerar tiempo y clics del usuario como recurso; evitar optimizar minutos gratis a costa de esfuerzo humano.
