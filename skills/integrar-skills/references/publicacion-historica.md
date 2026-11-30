# Procedimientos de carga progresiva

Consultar cuando SKILL.md lo indique. Los procedimientos históricos no sustituyen el runbook vigente.

# Histórico: prueba original, no ejecutar como procedimiento vigente

## Puente binario verificado: GitHub Actions → Plugin Creator (23-10-2026)
**Ruta preferente** para cambios en las ocho skills: GitHub `vtsalamanca/gestor-de-skills` es fuente canónica. Cada push a `main` que cambia `skills/**`, manifiesto, pruebas, empaquetador o workflow dispara `.github/workflows/prueba-puente-plugin.yml` en runner estándar `ubuntu-latest`, timeout 5 minutos, y genera un artefacto ZIP SIN DOBLE ENVOLTURA mediante `actions/upload-artifact@v7` y `archive: false`, retención 1 día.
1. Confirmar permiso/autorización de publicación, repo público y runner estándar; presupuesto extra 0 €. No crear runners grandes, endpoints de pago ni secretos. El workflow solo **empaqueta**, nunca publica automáticamente sobre el plugin.
2. Confirmar ejecución concluida y satisfactoria. Obtener ID de ejecución y de artefacto con conector GitHub `fetch_workflow_run_artifacts`. El ZIP se denomina según la versión del manifiesto. Confirmar que el SHA del artefacto coincide con el hash esperado del empaquetado canónico; que haya ocho skills, sin claves ni datos sensibles.
3. `download_workflow_artifact` devuelve referencia binaria y crea archivo montado en ChatGPT. Usar la ruta **exacta anunciada por la herramienta en la sesión activa**, jamás inventarla. No pasar ruta de Debian directamente a Plugin Creator ni tratar una URL de Drive como ZIP.
4. Obtener release actual con `Plugin_Creator.get_plugin_metadata`. `Plugin_Creator.update_plugin` con `plugin_id=plugins_6add39166308819193bc271cfa0af302`, `archive` apuntando a archivo montado comprobado y `expected_release_id` vigente. No crear plugin adicional.
5. Leer `get_plugin_files` después: versión correcta, ocho skills, soporte y manifiesto; distinguir publicación verificada de recarga efectiva de otras sesiones. Anotar nuevo release ID y mantener rollback. Si falla, preservar release vigente e informar `PUBLICACION_BLOQUEADA`.
6. Sin workflow concluido o sin referencia registrada, detener publicación, no probar rutas remotas repetidamente. No activar publicación automática sin control de cambios y de permisos.
**Prueba real:** workflow run `39876898171`; artifact `12467699397`; hash `af8a2ef92e7d9a2e03bf057a69411550de1720b88166e77aa1f18d841b28bf09`; Plugin Creator confirmó release `pluginrel_6adaa70f636881918703ea77cc60d33f` versión 0.4.22, 23 ficheros. Se mantiene la publicación como acción explícitamente autorizada, mientras que la creación del artefacto queda automatizada.
