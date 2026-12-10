---
name: integrar-skills
description: Comprueba la versión efectiva, caché, marketplace, disponibilidad y lectura de skills en Codex y ChatGPT; planifica integración en agentes y GitHub Actions, compatibilidad, permisos y pruebas. No instala ni distribuye sin autorización.
version: 0.1.3
---
# Integrar skills por entorno

## Ruta de integración
1. Identifica el destino real y comprueba si ya existe la capacidad. Distingue siempre ChatGPT (plugin privado/skills disponibles), Codex, agentes CLI locales y repositorios/workflows de GitHub.
2. Revisa previamente con `auditar-skills`; si el riesgo es alto o faltan archivos críticos, detener la instalación.
3. Identifica la variante más simple: instrucciones en una skill sin scripts; skill + referencias; plugin privado con varias skills; agente local; automatización GitHub Actions separada del archivo SKILL.md.
4. Prepara un plan en pasos con dependencias, permisos, ruta de configuración, pruebas sin coste y rollback. No prometas que Skills.sh se instala automáticamente en ChatGPT.
5. Antes de cambiar archivos, publicar, instalar, habilitar tareas, crear tokens, conectar cuentas o ejecutar instaladores, solicita aprobación explícita. Si la autorización ya está clara en el contexto, reutilízala solo dentro del alcance concedido.
6. Tras un cambio autorizado, verifica presencia de archivos, identificación de versión, capacidad de lectura, prueba mínima inofensiva y comportamiento de retorno a versión anterior.

## Publicación del Gestor de Skills: procedimiento obligatorio
Cuando el objetivo sea actualizar nuestras skills en el plugin privado existente, **antes de generar, transferir o publicar un ZIP**, leer primero `skills/ingenieria-fiable/references/publicacion-autonoma-complemento.md` y después `skills/ingenieria-fiable/references/actualizar-skills.md` en GitHub (versión canónica). **No pedir que el usuario copie, transporte, descargue o adjunte archivos ZIP como paso habitual:** el 23/11/2026 se actualizó directamente el complemento privado 0.4.54 desde ChatGPT. Reutilizar esa ruta validada y comprobar sus precondiciones actuales; solo escalar al usuario si todas las alternativas autorizadas fallan y se acredita el bloqueo.

Especialmente: (1) leer versión, commit y release activos; (2) ejecutar el empaquetador del **commit actual**, no una copia local obsoleta; (3) distinguir ruta de Windows vía Desktop Commander de archivo que realmente pueda cargar Plugin Creator; (4) usar una vía de transferencia soportada, comprobando hash; (5) `update_plugin` del **mismo** plugin con `expected_release_id` vigente; (6) verificar por lectura los archivos de la nueva release, Codex y la carga en sesiones nuevas por separado. No repetir intentos idénticos tras un error.

No asumir que un error de transferencia indica que el empaquetador falla, ni que un plugin con versión igual ya contiene todos los cambios: cotejar archivos relevantes. Mantener la release anterior disponible para recuperación. Presupuesto adicional 0 €.

## Perfiles
**ChatGPT:** si se tiene permiso para editar el plugin existente, conserva ID, nombre, estructura y controles, modifica solo lo necesario, actualiza versión y verifica con lectura de archivos. No afirmes que ejecutar `npx skills add` añade una habilidad al plugin de ChatGPT.

**Codex/agentes locales:** verificar documentación del cliente, sistema operativo y ubicación correcta antes de ofrecer un comando. Inspeccionar primero y no ejecutar por defecto.

**GitHub Actions:** un `SKILL.md` por sí solo no ejecuta una tarea programada. La integración requiere workflow, código y mecanismo de entrega; credenciales siempre en secretos del repositorio. En público, runners estándar pueden estar incluidos; en privado hay cuotas y el uso adicional puede ser facturable. Runners grandes o APIs de terceros pueden generar cargos incluso en repositorio público. No iniciar trabajos si no está acreditado coste 0 para la operación.

## Auditoría de portabilidad antes de distribuir

En paquetes para ChatGPT, Codex, Windows y Debian, ejecutar cuando corresponda la herramienta propia `tools/portabilidad_agentes.py` y leer [portabilidad-agentes.md](references/portabilidad-agentes.md). Valida coherencia de manifiestos, referencias locales y patrones de rutas fijas. Las advertencias son heurísticas y no demuestran compatibilidad real ni autorizan instalar dependencias. La verificación en cada entorno sigue siendo obligatoria.

## Entregables
Compatibilidad por entorno (confirmada / pendiente / incompatible), requisitos, arquitectura, pasos de instalación con aprobación pendiente, pruebas, coste marginal esperado y rollback. No repetir preguntas resueltas.

## Ruta de publicación del plugin privado comprobada
Tras modificar una skill del Gestor de Skills, aplicar el procedimiento de `ingenieria-fiable/references/actualizar-skills.md` **en el mismo encargo**. La ruta preferente demostrada el 22-10-2026 es ZIP reproducible → adjunto del chat montado en ruta verificada → `Plugin Creator.update_plugin` sobre ID existente con `expected_release_id` → relectura de archivos. No confundir archivo remoto de Windows/Debian con adjunto accesible al publicador. Preferir una carga directa solo si queda comprobada; si no, solicitar al usuario únicamente adjuntar el ZIP y continuar sin otra orden. Verificar la publicación, preservar privacidad y release anterior, y diferenciarla de la carga efectiva en otra conversación.


## Puente binario verificado: GitHub Actions → Plugin Creator (23-10-2026)

El [caso histórico del puente binario](references/publicacion-historica.md) documenta la prueba original de octubre (ocho skills entonces), **no es el procedimiento vigente**. Usar el runbook canónico de publicación anterior, con el inventario canónico vigente, permisos explícitos, hash y control de release. No repetir rutas antiguas ni activar publicación automática.
