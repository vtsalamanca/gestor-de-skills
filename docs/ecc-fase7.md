# Fase 7 — publicación, canarios y control del proyecto

Pilotos 31–36, no desplegados.

- 31: verificador offline de archivo ZIP, manifest, miembros y SHA-256. Empaquetador existente ejecutado dos veces contra commit 83cfb2c; ambos ZIP idénticos, 106 archivos verificados por manifest, sin módulos experimentales. No es una publicación ni acredita autenticidad remota.
- 32: contrato de canarios distingue fixture de producción. Fallo sintético detectado; comprobación de salud MCP real, integridad de paquete local y entrega de producción pendiente. No ejecuta rollback ni envía avisos.
- 33: panel HTML local de estados declarados del catálogo, distingue piloto, integrado y homologado. No convierte estados en evidencias.
- 34: selección de especialistas con capacidades explícitas, disponibilidad, revisión y presupuesto. Se reutiliza acceso_webs, consultada en esta sesión, como candidato de documentación; ejecución no acreditada. Proveedor externo de ejemplo retenido.
- 35: presupuesto de CPU/memoria usando datos locales: 2 CPU y unos 4.438 MiB disponibles en la muestra. El perfil hipotético de 8 GiB y 4 workers se bloquea; no se ha medido el pico de un modelo ni arrancado servicios.
- 36: plan con dependencias y criterios de evidencia, cinco fases de integración y diez criterios requeridos; no acredita ejecución.

234 pruebas piloto acumuladas y 402 pruebas conjuntas. Datos y recibos privados fuera de Git. Se conserva la rama principal; no se activan hooks, tareas ni permisos ni se publica el complemento. Quedan revisión manual completa de ECC, L4, comparación multiagente, integraciones y homologaciones reales.
