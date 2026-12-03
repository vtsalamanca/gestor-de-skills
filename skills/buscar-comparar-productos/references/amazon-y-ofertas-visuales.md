# Procedimientos de carga progresiva

Consultar cuando SKILL.md lo indique. Los procedimientos históricos no sustituyen el runbook vigente.

## Recuperación de Amazon con acceso_webs y BrowserLearn (v0.3.7, 22/11/2026)

1. Mantener M20_HTTP_PUBLICO como primera vía. Ante HTTP 403/503, desafío, agotamiento del tiempo o catálogo no verificable, usar --visual-fallback (activado por defecto) para comprobar Amazon con tools/amazon_visual.py mediante AT-SPI. No repetir la petición bloqueada.
2. En Firefox se comprueban identidad del proceso del usuario, ventana activa, dominio HTTPS, URL real del navegador, ASIN y coincidencia de modelo/tamaño. Se espera a que el documento y la tarjeta estén cargados; no se depende de xclip ni de copiar HTML.
3. El precio del listado es **solo orientativo** (precio_indice_eur). La ficha usa únicamente una variante del tamaño solicitado marcada como seleccionada o una opción de compra inequívoca. Extraer vendedor en el bloque de compra; dejar stock, transporte, garantía y coste total como desconocidos cuando falte evidencia. Nunca inferir el precio de un producto de una recomendación patrocinada o de otra diagonal.
4. Limitar a dos fichas visuales por consulta; cerrar solo pestañas que el propio comparador haya abierto, siempre verificando la URL. No añadir artículos a la cesta, efectuar pagos ni manipular credenciales. Una comprobación visual no prueba una compra posible en todos los códigos postales.
5. **BrowserLearn (M45):** útil para aprender nuevos recorridos cuando cambie una tienda y los métodos habituales no basten. No se ejecuta ni graba automáticamente en una comparación. Su Chromium separado y su extensión de permisos amplios requieren revisión, consentimiento y grabación deliberada Record/Stop; usar un entorno público o sintético, sanear y probar la exportación antes de integrar. No transferir cookies, capturas privadas ni datos de Amazon a GitHub o al plugin.
6. Errores como URL_DISTINTA, DOCUMENTO_NO_VISIBLE, MODELO_NO_COINCIDE o SIN_OFERTA_PRINCIPAL quedan como **pendientes**, no precios confirmados. La mejora local no equivale a una actualización del plugin distribuido.

Pruebas de regresión en tests/test_amazon_visual.py: identidad y tamaño, enlaces Amazon válidos, separación entre listado y ficha, selección de variante, vendedor, fallos de navegador e integración con el comparador. La consulta en vivo del 22/11 acreditó una variante 55″ con 449 € y vendedor Amazon; entrega al domicilio y garantía siguen pendientes.


## Extractor de ofertas visual genérico (0.3.9, 24/11/2026)

- No se presupone categoría, lista de pulgadas ni formato concreto de variante. En la ficha cuyo dominio, ASIN y título han sido comprobados, priorizar el formulario de compra asociado al panel de vendedor y a un botón de compra. Leer importes completos en euros de elementos de texto hoja, sin pulsar el botón.
- Fuente complementaria: opción marcada en un grupo de selección, con etiqueta compatible con el título exacto y un único importe distinto. Normalizar espacios, unidades y signos. No leer precios de opciones no seleccionadas ni radios de recomendaciones.
- Si hay varios importes distintos dentro del formulario o discrepancia con la opción marcada, no acreditar un precio principal. Un diálogo de otras ofertas solo acredita precio separado cuando identifica inequívocamente un importe, vendedor y condición nueva. No inferir disponibilidad, envío, garantía ni coste total de esos importes.
- Los procesos gráficos pueden necesitar más de 15 s: emplear el ejecutor autorizado con salida recuperable, comprobar finalización y cerrar únicamente pestañas propias. Un timeout de la herramienta no demuestra que el comercio sea inaccesible.
- Regresión local: 75 pruebas del comparador, incluidas 10 nuevas de variantes de capacidad/color, coincidencia, opciones no marcadas, radios ajenos, formulario sin variante, precios históricos/portes, conflicto e importes de cuatro cifras. Prueba visual real 24/11: Kingston NV3 1 TB 146,95 EUR; Lexar NQ790 2 TB 265,99 EUR; TCL 55T8D 449 EUR. Precios y existencias de esas tres fichas recuperados por el formulario principal; entrega al destino y garantía no verificadas. No es una homologación exhaustiva de categorías ni de otras tiendas.

## Inicio Firefox y cierre (0.3.11)
Arranque explícito con perfil ESR comprobado; `LAB_FIREFOX_PROFILE` permite seleccionar otro perfil autorizado. Cerrar solo la pestaña nueva identificada por PID, ruta AT-SPI y URL.

## Ejecución acotada en MCP

Una búsqueda en tienda concreta usa `--tienda Amazon` y máximo 2 fichas inicialmente. Si la llamada MCP solo admite 15 s, no lanzar el comparador síncrono ni repetir un timeout. Usar ejecución local autorizada, acotada por `timeout`, con directorio nuevo por consulta, código de salida e informe. Recogerlos en el mismo turno; no prometer resultados posteriores ni usar informes de otra consulta.
```bash
d=$(mktemp -d /tmp/amazon-search.XXXXXX)
nohup sh -c 'timeout -k 5s 180s python3 -u tools/buscar.py --tienda Amazon --perfil general --producto "$2" --presupuesto "$3" --max-fichas-por-tienda 2 --salida "$1/result" >"$1/log" 2>&1; echo $? >"$1/exit"' sh "$d" 'hub USB 3.0 4 puertos' 15 </dev/null >/dev/null 2>&1 &
echo "$d PID=$!"
```
Consultar `exit` y `log` tras intervalos razonables; solo código 0 y `result.json` recién creado permiten leer `ofertas_actuales_verificadas`. Un límite local devuelve 124 y no autoriza reintento automático. Citar solo coincidencias completas; precio y stock no prueban todas las especificaciones ni envío. No interpolar texto no confiable como código shell. No iniciar otro navegador si hay sesión en uso.

## Falsos positivos en la detección de protección (0.3.14)
No clasificar una ficha como protegida por la mera aparición de captcha en el HTML bruto. El detector compartido de acceso_webs distingue código inactivo de formularios, rutas, títulos y mensajes de desafío. Si existe denegación explícita, desafío confirmado o HTML indeterminado, parar las nuevas solicitudes de Amazon y no cambiar de método para eludirlo. La navegación normal autorizada solo procede ante transporte fallido o extracción incompleta sin señales de restricción; respetar límites y detenerse si el navegador muestra un desafío. Verificar identidad, precio y stock aun cuando el HTTP sea 200. Las incidencias antiguas sin HTML conservado no pueden reclasificarse retrospectivamente.

## Selección antes de consumir consultas y diagnóstico de alcance
Filtrar incompatibilidades explícitas del listado antes de ordenar por precio y gastar la cuota de fichas. Para hubs, no confundir cuatro puertos totales con cuatro USB 3.0: un título 1XUSB3.0+3XUSB2.0 contradice cuatro puertos USB 3.0. Si falta evidencia, mantener pendiente; no certificar con el precio de índice. Priorizar coincidencias acreditadas frente a ambiguas. Registrar código HTTP, señal estructural y alcance (catálogo/ficha) de la restricción sin HTML bruto ni secretos. La parada de una consulta por seguridad no demuestra un bloqueo de toda la tienda. Separar fichas seleccionadas no consultadas de fichas realmente leídas. No retirar la parada ante restricciones ni repetir para sortearlas. Contrastar regresiones con informes anteriores y fixtures antes de declarar recuperación del acceso real.
