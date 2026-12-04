# Comparación y contraste técnico transversal (todas las tiendas)

Aplicar en toda búsqueda de compra, incluida una tienda no soportada por el recolector. La skill orquesta la búsqueda y el contraste; el recolector solo accede a sus dominios comerciales autorizados y extrae datos. No convertir una búsqueda de una tienda concreta en una comparación de precios de otras tiendas sin permiso.

## Selección y revisión
1. Definir todos los requisitos obligatorios, preferencias y presupuesto antes de buscar; distinguirlos. Pasar todos los obligatorios al ejecutor. Revisar la cobertura real de listados de cada fuente, eliminar duplicados de la misma variante y conservar los candidatos dudosos. No equiparar una página con el catálogo entero.
2. Priorizar tipo de producto, incompatibilidades comprobadas, indicios de los requisitos diferenciadores, presupuesto orientativo y coincidencias. Comparar precio, valoraciones y volumen de opiniones. El código aplica bandas de precio del 5 % del presupuesto (mínimo 1 €) y valoración moderada por el número de opiniones; una puntuación sin muestra no aporta ventaja. La marca no prueba calidad: valorar soporte oficial, documentación, experiencia de pruebas independientes y garantías acreditadas cuando sean relevantes. No penalizar por desconocimiento de marca.
3. Abrir cinco candidatos de mayor interés por defecto (hasta diez si se justifica); sustituir incompatibles o agotados hasta el objetivo o el límite acreditado. El ejecutor Amazon paginado tiene cuotas propias; los adaptadores antiguos no acreditan paginación completa, ni debe afirmarse que sus cuotas equivalen a cinco resultados verificados.
4. Extraer de la ficha exacta precio y stock, descripción técnica principal, viñetas, tablas y Product JSON-LD inequívoco; conservar referencia, marca, GTIN/MPN/modelo cuando exista. No utilizar recomendaciones, variantes no seleccionadas, datos ocultos o texto de opiniones como características acreditadas. Si falta evidencia, no certificar.
5. Tras cada resultado, actualizar clasificación y sustituir descartados. Reordenar de nuevo después del contraste técnico externo. Los candidatos más prometedores pendientes por falta de ficha o atributos se muestran aparte; preservar el resto en el registro. No aumentar las cuotas para eludir restricciones.

## Contraste técnico externo obligatorio cuando sea material
Antes de responder, leer `contraste_tecnico_pendiente` y `pendientes_destacados` del JSON (o reconstruir las tareas si se usa otra tienda o búsqueda manual). Cuando la ficha de tienda no acredite una característica obligatoria, sea inaccesible, exista contradicción o haya duda de calidad relevante, investigar los finalistas prometedores usando herramientas web gratuitas disponibles:
- Primero fabricante oficial por marca + referencia exacta + variante, EAN/GTIN/MPN y región. Abrir su ficha o manual original, no basta el índice. Registrar identidad y prueba por atributo. El ASIN por sí solo no enlaza una referencia del fabricante. No trasladar especificaciones de un modelo similar; por ejemplo, H22s no acredita HE32.
- Si no hay fuente oficial suficiente, distribuidores técnicos especializados del modelo exacto; distinguir si reproducen la misma ficha comercial. Dos fuentes independientes coincidentes pueden corroborar un atributo si su procedencia e independencia están acreditadas; no confundirlo con confirmación oficial.
- Análisis independientes, pruebas reales y opiniones útiles para calidad, ergonomía o funcionamiento. Separar experiencia de usuario de especificación del fabricante; no convertir una reseña en prueba universal.
- Un agregador/afiliado o texto de índice es un indicio, no prueba independiente. No trasladar su precio/stock al comercio pedido.
- Respetar denegaciones, no sortear CAPTCHAs ni volver a consultar una tienda bloqueada mediante otro método. Consultar un fabricante público independiente no acredita acceso a dicha tienda. No instalar servicios ni contratar APIs.
- Limitar investigación a atributos relevantes y finalistas, reutilizar la misma fuente para varios campos y evitar repetir modelo. Si no se logra identidad o evidencia, registrar motivo. No finalizar como verificado solo porque el ejecutor terminó. Si herramientas no disponibles, declarar contraste no ejecutado.

## Registro y reevaluación
Para cada atributo registrar fuente directa HTTPS, tipo (tienda, fabricante, manual oficial, distribuidor especializado, análisis independiente o indicio secundario), referencia/variante exacta, extracto breve de evidencia, fecha de consulta y resultado cumple/incumple. Si hay contradicción, estado CONFLICTO; ninguna fuente se impone automáticamente. No inferir disponibilidad, precio actual, envío, devolución o garantía del vendedor a partir de fabricante u otro comercio.

El módulo `tools/evidencia_tecnica.py` extrae características del PDP y genera tareas de contraste en todos los adaptadores que entregan HTML. El acceso visual Amazon que solo entrega oferta/título no lee necesariamente especificaciones. El módulo **no hace búsquedas externas autónomas**; el agente realiza las consultas y valida fuentes e identidad. El ejecutor registra lo pendiente; la skill obliga a continuar el contraste antes de responder si es material y posible.

Para reconciliar las evidencias ya leídas, sin red ni alterar el informe original:

```bash
python3 tools/evidencia_tecnica.py --informe /ruta/result.json --evidencias /ruta/evidencias.json --salida /ruta/revision.json
```

Formato de evidencias: lista de objetos, uno por URL comercial del informe:
```json
[
  {
    "url_tienda": "https://example.com/producto",
    "identidad": "Marca Modelo variante ES",
    "identidad_comprobada": true,
    "base_identidad": "Referencia y variante coincidentes en ambas fichas",
    "atributos": ["receptor compartido"],
    "fuentes": [
      {
        "url": "https://manufacturer.example.com/modelo",
        "identidad": "Marca Modelo variante ES",
        "atributo": "receptor compartido",
        "tipo": "fabricante",
        "resultado": "cumple",
        "evidencia": "El manual indica un receptor para ambos dispositivos.",
        "consultado_utc": "2026-12-03T22:00:00+00:00"
      }
    ]
  }
]
```
Ejemplo ficticio. Para fuentes secundarias especializadas/independientes, indicar además `origen_independiente` solo si se verificó la procedencia; no asignar IDs diferentes a copias sindicadas. El reconciliador comprueba coincidencia de identidades, estructura y contradicciones, no autentica por sí mismo la página ni la lectura del revisor. La salida `revision_tecnica_externa` reordena candidatos con evidencias aportadas; conserva intactos los datos comerciales originales. No promociona automáticamente ofertas: el agente debe reevaluar todos los requisitos y la vigencia de los datos comerciales en esta consulta. Para un candidato originalmente verificado que contradiga otra fuente, suspender recomendación hasta resolver la discrepancia. Una confirmación técnica de un fabricante nunca convierte una oferta inaccesible en comprable.

## Control de salida (obligatorio)
Antes de responder, verificar cada finalista atributo por atributo. Si falta un dato decisivo, abrir las fuentes externas por orden y buscar sustitutos. Precio y stock no bastan. Una ficha pendiente nunca cuenta entre las recomendaciones. Si no se alcanza el objetivo, declarar comparación incompleta.

## Entrega
Distinguir ofertas con requisitos técnicos acreditados + precio y stock actuales de tienda, pendientes técnicos, pendientes comerciales, incompatibles demostrados y conflictos. Citar fuentes técnicas y enlaces directos de tienda, no enlaces de búsqueda. Mostrar fecha y cobertura. Una búsqueda que no alcanza el objetivo de cinco no se declara completa. No pedir al usuario que compruebe por defecto lo que las herramientas disponibles pueden comprobar. Presupuesto adicional 0 €.
