#!/usr/bin/env python3
"""Búsqueda real de portátiles desde Debian, con fuentes verificables y sin compras.
Python stdlib + requests (instalado); nunca usa credenciales ni servicios de pago.
"""
from __future__ import annotations
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from html import unescape
import json
import re
import time
from pathlib import Path
from urllib.parse import urljoin, urlsplit, urlencode
import requests

HEADERS = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64; rv:128.0) Gecko/20100101 Firefox/128.0",
    "Accept-Language": "es-ES,es;q=0.9",
}
HOSTS = {"www.amazon.es": "Amazon", "www.elcorteingles.es": "El Corte Inglés",
         "www.pccomponentes.com": "PcComponentes", "www.mediamarkt.es": "MediaMarkt",
         "www.fnac.es": "Fnac"}
import sys
_shared = Path(__file__).resolve().parents[2] / "acceso_webs" / "tools"
if str(_shared) not in sys.path:
    sys.path.insert(0, str(_shared))
from detector_desafios import challenge_evidence, challenge_url
GPU_RE = re.compile(r"\bRTX[\s™®]*(4060|5050|5060)\b", re.I)

def plain(value):
    return unescape(re.sub(r"<[^>]*>", " ", value or "")).strip()

def normalize(s):
    return re.sub(r"\s+", " ", unescape(s or "")).strip()

def money(raw):
    """Convierte formato europeo de euros a Decimal, sin redondear precios desconocidos."""
    value = re.sub(r"[^0-9,.]", "", normalize(raw))
    if not value:
        return None
    if "," in value:
        value = value.replace(".", "").replace(",", ".")
    elif value.count(".") > 1 or re.fullmatch(r"\d{1,3}\.\d{3}", value):
        value = value.replace(".", "")
    try:
        return Decimal(value)
    except InvalidOperation:
        return None

def as_number(title, field):
    t = normalize(title)
    if field == "ram":
        pats = [r"(?<!\d)(\d{1,3})\s*GB\s*(?:de\s+)?RAM\b",
                r"\bRAM\s*(?:de\s*)?(\d{1,3})\s*GB\b"]
    else:
        pats = [r"(?<!\d)(\d+(?:[,.]\d+)?)\s*(TB|GB)\s*(?:de\s*)?(?:SSD|NVME)\b",
                r"\b(?:SSD|NVME)\s*(?:de\s*)?(\d+(?:[,.]\d+)?)\s*(TB|GB)\b"]
    for p in pats:
        m = re.search(p, t, re.I)
        if m:
            if field == "ram":
                return int(m.group(1))
            n = float(m.group(1).replace(",", "."))
            return int(n * (1024 if m.group(2).upper() == "TB" else 1))
    if field == "ram":
        # Las fichas españolas suelen escribir "16GB, 512GB SSD" sin la palabra RAM.
        # Nunca inferir RAM del bloque de VRAM adyacente a "RTX 5050 8GB".
        for m in re.finditer(r"(?<!\d)(\d{1,3})\s*GB\b", t, re.I):
            before=t[max(0,m.start()-16):m.start()]
            after=t[m.end():m.end()+18]
            if re.search(r"\bRTX\s*\d{4}\s*$",before,re.I) or re.search(r"^\s*(?:SSD|NVME|GDDR|VRAM)\b",after,re.I):
                continue
            value=int(m.group(1))
            if 8<=value<=128:
                return value
    return None

def features(title):
    title = normalize(title)
    gpu = GPU_RE.search(title)
    hz = re.search(r"(?<!\d)(\d{2,3})\s*Hz\b", title, re.I)
    keyboard = bool(re.search(r"(QWERTY\s*espa[nñ]ol|teclado\s*(?:ES|espa[nñ]ol))", title, re.I))
    return {
        "gpu": "RTX " + gpu.group(1) if gpu else None,
        "ram_gb": as_number(title, "ram"),
        "ssd_gb": as_number(title, "ssd"),
        "hz": int(hz.group(1)) if hz else None,
        "teclado_es_explicito": keyboard,
    }

def card(src, name, url, require_gpu=True, **extras):
    if urlsplit(url).hostname not in HOSTS:
        return None
    if require_gpu and not GPU_RE.search(name):
        return None
    return {"tienda": src, "nombre": normalize(name), "url": url, **features(name), **extras}

def parse_amazon_results(html, require_gpu=True):
    matches = list(re.finditer(r'<div\b(?=[^>]*data-asin="([A-Z0-9]{10})")(?=[^>]*data-component-type="s-search-result")[^>]*>', html, re.I))
    out = []
    seen = set()
    for i, m in enumerate(matches):
        asin = m.group(1)
        if asin in seen:
            continue
        seg = html[m.start():matches[i+1].start() if i+1 < len(matches) else m.start()+35000]
        h = re.search(r"<h2\b[^>]*aria-label=\"([^\"]+)\"", seg, re.I|re.S)
        if h:
            name = unescape(h.group(1))
        else:
            h = re.search(r"<h2\b[^>]*>(.*?)</h2>", seg, re.I|re.S)
            if not h:
                continue
            name = normalize(plain(h.group(1)))
        if not name:
            continue
        sponsored = bool(re.search(r"^Anuncio patrocinado:", name, re.I))
        name = re.sub(r"^Anuncio patrocinado:\s*", "", name, flags=re.I)
        # Precio del índice solo ayuda a decidir qué ficha visitar: nunca confirma la oferta.
        tail = seg[h.end():h.end()+16000]
        pm = re.search(r'class="a-offscreen"[^>]*>\s*([0-9.,]+\s*€)', tail, re.I)
        idxprice = money(pm.group(1)) if pm else None
        rating = re.search(r"(\d[.,]\d)\s+de\s+5\s+estrellas",plain(tail),re.I)
        reviews = re.search(r'aria-label="([\d.]+)\s+(?:valoraciones|opiniones)"',tail,re.I)
        item = card("Amazon", name, "https://www.amazon.es/dp/" + asin,
                    fuente_descubrimiento="busqueda_merchant", id_producto=asin,
                    require_gpu=require_gpu, patrocinado=sponsored,
                    precio_indice_eur=float(idxprice) if idxprice is not None else None,
                    valoracion_indice=float(rating.group(1).replace(",",".")) if rating else None,
                    opiniones_indice=int(reviews.group(1).replace(".","")) if reviews else None)
        if item:
            seen.add(asin)
            out.append(item)
    return out

def parse_eci_results(html, require_gpu=True):
    out = []
    for segment in re.findall(r"<article\b[^>]*>.*?</article>", html, re.I|re.S):
        m = re.search(r'class="product_preview-title[^"]*"[^>]*title="([^"]+)"[^>]*href="([^"]+)"', segment, re.I|re.S)
        if not m:
            continue
        url = urljoin("https://www.elcorteingles.es", unescape(m.group(2)))
        item = card("El Corte Inglés", m.group(1), url, require_gpu=require_gpu, fuente_descubrimiento="busqueda_merchant")
        if item:
            out.append(item)
    return out

def parse_media_results(html, require_gpu=True):
    """MediaMarkt: el listado usa schema.org ItemList en HTML público."""
    out = []
    for m in re.finditer(r'<script\b[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', html, re.I|re.S):
        try:
            obj=json.loads(m.group(1))
        except json.JSONDecodeError:
            continue
        if not isinstance(obj,dict) or obj.get("@type")!="ItemList":
            continue
        for entry in obj.get("itemListElement", []):
            p=entry.get("item",{})
            if not isinstance(p,dict) or p.get("@type")!="Product":
                continue
            offer=p.get("offers",{})
            if isinstance(offer,list):
                offer=offer[0] if offer else {}
            price=money(str(offer.get("price",""))) if offer.get("priceCurrency")=="EUR" else None
            row=card("MediaMarkt",p.get("name",""),p.get("url",""),
                     require_gpu=require_gpu, fuente_descubrimiento="schema_itemlist",
                     precio_indice_eur=float(price) if price is not None else None)
            if row:
                rating=p.get("aggregateRating",{})
                if isinstance(rating,dict):
                    try:
                        value=float(rating.get("ratingValue"))
                        count=int(rating.get("reviewCount") or rating.get("ratingCount") or 0)
                        if 0<value<=5 and count>0:
                            row.update(valoracion_indice=value,opiniones_indice=count)
                    except (TypeError,ValueError,OverflowError):pass
                out.append(row)
    return out

def media_detail(html):
    """MediaMarkt: la ficha usa JSON-LD BuyAction.object.Product, no Product raíz."""
    product=None
    for m in re.finditer(r'<script\b[^>]*type="application/ld\+json"[^>]*>(.*?)</script>',html,re.I|re.S):
        try:
            obj=json.loads(m.group(1))
        except json.JSONDecodeError:
            continue
        if not isinstance(obj,dict):
            continue
        candidate=obj.get("object") if obj.get("@type")=="BuyAction" else obj
        if isinstance(candidate,dict) and candidate.get("@type")=="Product":
            product=candidate
            break
    if not product:
        return {"nombre_ficha":None,"precio_eur":None,"stock":None,"error_detalle":"MEDIA_SIN_PRODUCTO"}
    offer=product.get("offers",{})
    if isinstance(offer,list):
        offer=offer[0] if offer else {}
    price=money(str(offer.get("price",""))) if offer.get("priceCurrency")=="EUR" else None
    availability=offer.get("availability","")
    if not isinstance(availability,str):
        availability=""
    details=offer.get("shippingDetails",{})
    if isinstance(details,list):details=details[0] if details else {}
    if not isinstance(details,dict):details={}
    shipping=details.get("shippingRate",{})
    if not isinstance(shipping,dict):shipping={}
    raw_rate=shipping.get("value")
    free_generic=(raw_rate==0 or raw_rate=="0" or
                  re.search(r'IVA incl\. Con env[ií]o gratis',html,re.I) is not None)
    # Especificaciones del producto de la ficha, no del buscador ni de un anuncio.
    # Solo usar un dato si todas las apariciones del campo coinciden: los SSR pueden
    # contener recomendaciones y referencias a otros artículos en la caché GraphQL.
    hz_values={int(x) for x in re.findall(
        r'"name":"Frecuencia de actualización","type":null,"unit":"Hz","value":"(\d{2,3})"',html)}
    kb_values=set(re.findall(
        r'"name":"Tipo de teclado","type":null,"unit":null,"value":"([^"]{1,160})"',html))
    country_values=set(re.findall(
        r'"name":"Distribución del teclado \(por país\)","type":null,"unit":null,"value":"([A-Z]{2})"',html))
    hz_verified=next(iter(hz_values)) if len(hz_values)==1 else None
    kb_verified=(len(kb_values)==1 and any(re.search(r'espa[nñ]ol',x,re.I) for x in kb_values)
                 or country_values=={"ES"})
    return {"nombre_ficha":normalize(product.get("name","")),
            "especificaciones_ficha":{"hz":hz_verified,"teclado_es_explicito":bool(kb_verified)},
            "fuente_especificaciones":"caracteristicas_media_ssr_si_univocas",
            "precio_eur":float(price) if price is not None else None,
            "stock":True if "InStock" in availability else (False if "OutOfStock" in availability else None),
            "stock_texto":availability,
            "condicion":offer.get("itemCondition"),
            "envio_general_gratis_indicio":bool(free_generic),
            "envio_a_destino_verificado":False,
            "garantia_verificada":False}

def classify_empty_result(shop, html):
    """Un HTML accesible sin productos extraídos no acredita búsqueda vacía."""
    hint={"Amazon":'data-component-type="s-search-result"',
          "El Corte Inglés":'class="product_preview-title',
          "MediaMarkt":'"@type":"ItemList"'}[shop]
    if hint in html:
        return "EXTRACCION_FALLIDA_CON_TARJETAS"
    if re.search(r'no se han encontrado resultados|no hay resultados|0 resultados',html,re.I):
        return "SIN_RESULTADOS_DECLARADOS"
    return "RESPUESTA_SIN_CATALOGO_VERIFICABLE"

def access_stop(code):
    """Do not retry or switch access methods after positive or uncertain restrictions."""
    return code in {"PROTECCION_WEB", "PROTECCION_NO_CONCLUYENTE", "HTTP_403",
                    "HTTP_429", "HTTP_401", "HTTP_451", "DOMINIO_NO_AUTORIZADO",
                    "REDIRECCION_NO_AUTORIZADA", "DESAFIO_INTERACTIVO",
                    "ERROR_CERTIFICADO_TITULAR",
                    "BLOQUEADO_VISUAL_DESAFIO_INTERACTIVO",
                    "BLOQUEADO_VISUAL_PROTECCION_NO_CONCLUYENTE",
                    "BLOQUEADO_VISUAL_ERROR_CERTIFICADO_TITULAR"}

def get(session, url, timeout=13, diagnostic=None):
    if diagnostic is None:
        diagnostic = {}
    allowed = urlsplit(url).hostname
    if allowed not in HOSTS:
        return None, "DOMINIO_NO_AUTORIZADO"
    try:
        response = session.get(url, timeout=timeout, allow_redirects=True)
    except requests.RequestException as e:
        return None, "RED:" + type(e).__name__
    diagnostic["http_status"] = response.status_code
    if urlsplit(response.url).hostname not in HOSTS:
        return None, "REDIRECCION_NO_AUTORIZADA"
    if response.status_code != 200:
        return None, "HTTP_" + str(response.status_code)
    if challenge_url(response.url):
        diagnostic["senal"] = "RUTA_DESAFIO"
        return None, "PROTECCION_WEB"
    evidence = challenge_evidence(response.text)
    if evidence:
        diagnostic["senal"] = evidence
    if evidence == "HTML_INDETERMINADO":
        return None, "PROTECCION_NO_CONCLUYENTE"
    if evidence:
        return None, "PROTECCION_WEB"
    return response, None

def amazon_detail(html):
    name = re.search(r'<meta\s+name="title"\s+content="([^"]+)"', html, re.I)
    if not name:
        name = re.search(r"<title>(.*?)</title>", html, re.S|re.I)
    name = normalize(name.group(1).split(" : Amazon.es")[0]) if name else None
    price_segment = re.search(r'class="[^"]*apex-pricetopay-value[^"]*"[^>]*>(.{0,650})', html, re.I|re.S)
    pm = re.search(r'class="a-offscreen"[^>]*>\s*([^<]+)', price_segment.group(1), re.I) if price_segment else None
    price = money(pm.group(1)) if pm else None
    availability = re.search(r'id="availability"[^>]*>(.{0,1000})', html, re.I|re.S)
    atext = normalize(plain(availability.group(1)))[:160] if availability else ""
    in_stock = bool(re.search(r"\bEn stock\b", atext, re.I))
    sold_out = bool(re.search(r"no disponible|agotado|sin existencias", atext, re.I))
    delivery = re.search(r'data-csa-c-delivery-price="([^"]+)"', html, re.I)
    return {"nombre_ficha": name, "precio_eur": float(price) if price is not None else None,
            "stock": True if in_stock else (False if sold_out else None),
            "stock_texto": atext, "envio_general_gratis_indicio": bool(delivery and delivery.group(1).upper()=="GRATIS"),
            "envio_a_destino_verificado": False, "garantia_verificada": False}

def eci_detail(html):
    match = re.search(r'<script\b[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', html, re.I|re.S)
    product = None
    for m in re.finditer(r'<script\b[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', html, re.I|re.S):
        try:
            obj = json.loads(m.group(1))
        except json.JSONDecodeError:
            continue
        objs = obj if isinstance(obj, list) else [obj]
        for p in objs:
            if isinstance(p, dict) and (p.get("@type") == "Product" or "Product" in p.get("@type", [])):
                product = p
                break
        if product:
            break
    if not product:
        return {"nombre_ficha": None, "precio_eur": None, "stock": None, "error_detalle": "JSON_LD_SIN_PRODUCTO"}
    offers = product.get("offers", {})
    if isinstance(offers, list):
        offers = offers[0] if offers else {}
    price = money(str(offers.get("price", ""))) if offers.get("priceCurrency")=="EUR" else None
    stock = offers.get("availability", "")
    return {"nombre_ficha": normalize(product.get("name", "")),
            "precio_eur": float(price) if price is not None else None,
            "stock": True if "InStock" in stock else (False if "OutOfStock" in stock else None),
            "stock_texto": stock, "envio_general_gratis_indicio": False,
            "envio_a_destino_verificado": False, "garantia_verificada": False}

def assess(item, budget, min_ram=16, min_ssd=512, min_hz=144, require_keyboard=True, profile="portatil-gaming", product_query="", must=()):
    # A failed or untrusted detail is not evidence against the product.
    # Do not inherit stock, prices or characteristics from the wrong/stale page.
    if item.get("error_detalle"):
        item.update(features(item.get("nombre") or ""))
        item.update(nombre_ficha=None,precio_eur=None,stock=None,caracteristicas_ficha=[],identidad_tecnica={},
                    envio_a_destino_verificado=False,garantia_verificada=False,
                    oferta_actual_verificada=False,incumplimientos=[],
                    pendientes=["FICHA_NO_VERIFICADA","PRECIO","STOCK","COMPATIBILIDAD",
                                "ENVIO_DESTINO_Y_COSTE_TOTAL","GARANTIA"],
                    estado="CANDIDATO_PENDIENTE")
        return item
    title = item.get("nombre_ficha") or item.get("nombre", "")
    values = features(title)
    direct = item.get("especificaciones_ficha", {})
    for field in ("hz","teclado_es_explicito"):
        verified=direct.get(field)
        if verified is not None and verified is not False:
            if values[field] not in (None, False, verified):
                # La ficha contradice el nombre: tratar como desconocido.
                values[field]=None if field=="hz" else False
                item["conflicto_especificaciones"]=field
            else:
                values[field]=verified
    item.update(values)
    reasons = []
    unknown = []
    if profile == "portatil-gaming":
        if not values["gpu"]: reasons.append("GPU_INCOMPATIBLE")
        if values["ram_gb"] is None: unknown.append("RAM")
        elif values["ram_gb"] < min_ram: reasons.append("RAM_INSUFICIENTE")
        if values["ssd_gb"] is None: unknown.append("SSD")
        elif values["ssd_gb"] < min_ssd: reasons.append("SSD_INSUFICIENTE")
        if values["hz"] is None: unknown.append("HZ")
        elif values["hz"] < min_hz: reasons.append("HZ_INSUFICIENTES")
        if require_keyboard and not values["teclado_es_explicito"]: unknown.append("TECLADO_ES")
    else:
        text = normalize(title).lower()
        terms = [w.lower() for w in re.findall(r"[a-záéíóúüñ0-9]+",product_query,re.I)
                 if len(w)>3 and w.lower() not in {"para","gaming","con","de","color","negro"}]
        if requested_hub_ports(product_query) is not None:
            match = hub_usb3_ports_match(product_query, title)
            specs = [hub_usb3_ports_match(product_query,line) for line in item.get("caracteristicas_ficha",[])]
            if match is False or False in specs:
                reasons.append("PUERTOS_USB3_INSUFICIENTES")
            elif match is not True and True not in specs:
                unknown.append("NUMERO_PUERTOS_USB3_NO_VERIFICADO")
        elif terms and sum(t in text for t in terms)*2<len(terms):
            unknown.append("COINCIDENCIA_BUSQUEDA_NO_ACREDITADA")
        spec_text=" ".join([text]+[normalize(line).lower() for line in item.get("caracteristicas_ficha",[])])
        for required in must:
            if required.lower() not in spec_text: unknown.append("REQUISITO_NO_VERIFICADO:"+required)
    if profile=="general" and not storage_candidate_matches(product_query,title):
        reasons.append("ACCESORIO_O_TIPO_INCORRECTO")
    if item.get("stock") is False: reasons.append("AGOTADO")
    elif item.get("stock") is None: unknown.append("STOCK")
    price = item.get("precio_eur")
    if price is None: unknown.append("PRECIO")
    elif price > budget: reasons.append("FUERA_DE_PRESUPUESTO")
    if not item.get("envio_a_destino_verificado"): unknown.append("ENVIO_DESTINO_Y_COSTE_TOTAL")
    if not item.get("garantia_verificada"): unknown.append("GARANTIA")
    item["oferta_actual_verificada"] = bool(item.get("nombre_ficha") and item.get("precio_eur") is not None and item.get("stock") is True and not item.get("error_detalle") and not reasons and not (set(unknown) - {"ENVIO_DESTINO_Y_COSTE_TOTAL", "GARANTIA"}))
    item["incumplimientos"] = reasons
    item["pendientes"] = unknown
    item["estado"] = "DESCARTADO" if reasons else ("COMPRABLE_VERIFICADO" if not unknown else "CANDIDATO_PENDIENTE")
    return item

def selection_rank(item,args):
    from amazon_comparar import rank_candidate
    query=args.producto or ""
    if args.perfil=="portatil-gaming":
        title=item.get("nombre","")
        v=features(title)
        incompatible=sum(v[k] is not None and v[k]<minimum for k,minimum in
                         (("ram_gb",16),("ssd_gb",512),("hz",args.min_hz)))
        unknown=sum(v[k] is None for k in ("ram_gb","ssd_gb","hz"))
        if args.teclado_es and not v["teclado_es_explicito"]:unknown+=1
        return (incompatible,unknown,*rank_candidate(item,query,args.presupuesto,sys.modules[__name__],args.debe_contener))
    return rank_candidate(item,query,args.presupuesto,sys.modules[__name__],args.debe_contener)

def pccomponentes_por_acceso_webs(queries, args):
    """Fallback real 403 → Firefox ESR en X11, utilizando la skill compartida acceso_webs.
    Una sola pestaña de navegador y páginas renderizadas; nada de cookies externas.
    """
    import sys
    from urllib.parse import quote
    shared=Path(__file__).resolve().parents[2]/"acceso_webs"/"tools"
    if str(shared) not in sys.path:
        sys.path.insert(0,str(shared))
    from navegador_visual import FirefoxVisual, AccesoVisualError
    from pccomponentes_adapter import search_cards, detail as detail_pc

    rows=[]
    candidates=[]
    checked=[]
    try:
        with FirefoxVisual(allowed_hosts=("www.pccomponentes.com","pccomponentes.com")) as browser:
            for query in queries:
                url="https://www.pccomponentes.com/search/?query="+quote(query)
                row={"tienda":"PcComponentes","consulta":query,"url":url,"resultado":"PENDIENTE"}
                try:
                    page=browser.read(url,expected=lambda t: 'data-product-list="Search results /' in t or
                                       re.search(r'no hay resultados|0 artículos',t,re.I) is not None)
                    items=search_cards(page["html"])
                    new=[]
                    for item in items:
                        raw=money(item.get("price_text") or "")
                        c=card("PcComponentes",item["name"],item["url"],
                               require_gpu=args.perfil=="portatil-gaming",
                               fuente_descubrimiento="firefox_esr_x11_html_renderizado",
                               id_producto=item.get("product_id"),
                               vendedor=item.get("seller"),
                               condicion_listado=item.get("condition"),
                               precio_indice_eur=float(raw) if raw is not None else None)
                        if c:new.append(c)
                    candidates.extend(new)
                    row.update(resultado="EXTRACCION_GUI_VERIFICADA" if new else "SIN_ARTICULOS_COMPATIBLES",
                               encontrados=len(new),metodo=page["metodo"])
                except AccesoVisualError as e:
                    row.update(resultado="BLOQUEADO_VISUAL_"+e.code,encontrados=0)
                rows.append(row)
            # Cupo proporcional: una ficha por GPU, después ofertas de menor precio.
            # Evitar decenas de navegaciones y no usar precios de índice como actuales.
            chosen=[]
            if args.perfil=="portatil-gaming":
                for g in args.gpus:
                    options=[x for x in candidates if x["gpu"]=="RTX "+g]
                    if options:
                        options.sort(key=lambda x:selection_rank(x,args))
                        if options[0]["url"] not in {z["url"] for z in chosen}:
                            chosen.append(options[0])
            rest=sorted(candidates,key=lambda x:selection_rank(x,args))
            for it in rest:
                if len(chosen)>=min(args.max_fichas_por_tienda,5):break
                if it["url"] not in {z["url"] for z in chosen}:chosen.append(it)
            for it in chosen:
                clone=it.copy()
                clone["consultado_utc"]=datetime.now(timezone.utc).isoformat(timespec="seconds")
                try:
                    page=browser.read(it["url"],expected=lambda t:'pdp-price-current-integer' in t)
                    clone.update(detail_pc(page["html"]))
                    from evidencia_tecnica import extract
                    clone.update(extract(page["html"],clone.get("nombre_ficha")))
                    clone["metodo_detalle"]=page["metodo"]
                    clone["url_ficha_final"]=page["url"]
                    if clone["nombre_ficha"] and it.get("id_producto") and not it["url"].endswith(urlsplit(page["url"]).path.split("/")[-1]):
                        clone["error_detalle"]="IDENTIDAD_URL_NO_COINCIDE"
                        clone["precio_eur"]=None
                    # Ningún atributo de recomendaciones o accesorios acredita stock del artículo.
                except AccesoVisualError as e:
                    clone.update(error_detalle="BLOQUEADO_VISUAL_"+e.code,
                                 nombre_ficha=None,precio_eur=None,stock=None,
                                 envio_a_destino_verificado=False,garantia_verificada=False)
                checked.append(assess(clone,args.presupuesto,min_hz=args.min_hz,
                                     require_keyboard=args.teclado_es,profile=args.perfil,
                                     product_query=args.producto,must=args.debe_contener))
    except AccesoVisualError as e:
        if not rows:
            rows=[{"tienda":"PcComponentes","consulta":q,
                   "resultado":"BLOQUEADO_VISUAL_"+e.code,"encontrados":0} for q in queries]
    return rows,candidates,checked

def elegir_modalidad_publica(senal, visual_disponible):
    """Consulta el catálogo genérico de acceso_webs, no reglas ad hoc por comercio."""
    import sys
    compartido=Path(__file__).resolve().parents[2]/"acceso_webs"/"tools"
    if str(compartido) not in sys.path:sys.path.insert(0,str(compartido))
    from selector_metodos import recomendar
    return recomendar(senal,{"navegador_visual":bool(visual_disponible)})

def pccomponentes_por_http(session, url, response, args):
    """Solo si el HTTP público contiene productos reales; costes menores que Firefox."""
    from pccomponentes_adapter import search_cards, detail as detail_pc
    items=search_cards(response.text)
    parsed=[]
    for item in items:
        price=money(item.get("price_text") or "")
        c=card("PcComponentes",item["name"],item["url"],
               require_gpu=args.perfil=="portatil-gaming",
               fuente_descubrimiento="http_publico_html",
               vendedor=item.get("seller"),id_producto=item.get("product_id"),
               condicion_listado=item.get("condition"),
               precio_indice_eur=float(price) if price is not None else None)
        if c:parsed.append(c)
    by_url={r["url"]:r for r in parsed}
    chosen=sorted(by_url.values(),key=lambda v:selection_rank(v,args))[:min(args.max_fichas_por_tienda,5)]
    verified=[]
    for item in chosen:
        r=item.copy()
        r["consultado_utc"]=datetime.now(timezone.utc).isoformat(timespec="seconds")
        page,err=get(session,item["url"])
        if page and "pdp-price-current-integer" in page.text:
            r.update(detail_pc(page.text))
            from evidencia_tecnica import extract
            r.update(extract(page.text,r.get("nombre_ficha")))
            r["metodo_detalle"]="http_publico_html"
        else:
            r.update(nombre_ficha=None,precio_eur=None,stock=None,
                     error_detalle=err or "SIN_PRECIO_PDP",
                     envio_a_destino_verificado=False,garantia_verificada=False)
        verified.append(assess(r,args.presupuesto,min_hz=args.min_hz,
                             require_keyboard=args.teclado_es,profile=args.perfil,
                             product_query=args.producto,must=args.debe_contener))
    row={"tienda":"PcComponentes","consulta":args.producto if args.perfil=="general" else "portatil rtx 5050",
         "url":url,"resultado":"HTTP_PUBLICO_EXTRAIDO","encontrados":len(by_url),
         "metodo":"M20_HTTP_PUBLICO"}
    return [row],list(by_url.values()),verified

def amazon_verificar_ficha_visual(item, args, factory=None):
    """Solo ficha exacta, incluso cuando el listado HTTP funcionó."""
    if factory is None:
        from amazon_visual import AmazonVisual
        factory=AmazonVisual
    browser=None
    started=time.monotonic()
    clone=item.copy()
    clone["consultado_utc"]=datetime.now(timezone.utc).isoformat(timespec="seconds")
    try:
        browser=factory()
        clone.update(browser.detail(item["url"],item["nombre"]))
    except Exception as e:
        clone.update(precio_eur=None,stock=None,
                     error_detalle="BLOQUEADO_VISUAL_"+getattr(e,"code",type(e).__name__))
    finally:
        if browser is not None:
            browser.close_own_tab()
    clone["duracion_visual_segundos"]=round(time.monotonic()-started,3)
    return assess(clone,args.presupuesto,min_hz=args.min_hz,
                  require_keyboard=args.teclado_es,profile=args.perfil,
                  product_query=args.producto,must=args.debe_contener)




_USB3 = r"usb(?:\s*[- ]?\s*a)?\s*3(?:[.,][012])?\b"
_USB_A = r"usb\s*[- ]?\s*a\b"
_PORTS = r"(?:puertos?|ports?)\b"

def requested_hub_ports(query):
    q = normalize(query or "").lower()
    if not re.search(r"\b(?:hub|concentrador)\b", q) or not re.search(_USB3, q):
        return None
    m = re.search(r"\b(\d+)\s*[- ]?\s*" + _PORTS, q)
    return int(m.group(1)) if m else None

def hub_usb3_ports_match(query, title):
    """True: count explicit; False: contradiction; None: no evidence."""
    count = requested_hub_ports(query)
    if count is None:
        return None
    t = normalize(title or "").lower()
    patterns = (
        r"\b(\d+)\s*(?:x|×)\s*" + _USB3,
        r"\b(\d+)\s*[- ]?\s*(?:" + _PORTS + r"\s+)?"+_USB3,
        _USB3 + r"\s*(?:de\s+|with\s+|x\s*|×\s*)?(\d+)\s*[- ]?\s*" + _PORTS,
        _USB3 + r"\s*(?:x|×)\s*(\d+)\b",
    )
    numbers = {int(n) for p in patterns for n in re.findall(p, t)}
    explicit_mixed=re.findall(r"\b(\d+)\s*(?:x|×|\*)?\s*(?:"+_PORTS+r"\s+(?:de\s+)?)?usb(?:\s*[- ]?\s*a)?\s*2(?:[.,]0)?\b",t)
    mixed_fast=re.findall(r"\b(\d+)\s*(?:x|×|\*)?\s*(?:"+_PORTS+r"\s+(?:de\s+)?)?"+_USB3,t)
    if explicit_mixed and mixed_fast and min(map(int,mixed_fast))<count:
        return False
    if explicit_mixed and re.search(r"\b(?:un|uno|one|1)\s+(?:"+_PORTS+r"\s+(?:de\s+)?)?"+_USB3,t) and count>1:
        return False
    if numbers and not all(n >= count for n in numbers):
        return False
    if re.search(_USB_A, normalize(query or "").lower()):
        a_counts = {int(n) for n in re.findall(
            r"\b(\d+)\s*(?:x|×|-)?\s*(?:" + _PORTS + r"\s+)?" + _USB_A, t)}
        a_counts.update(int(n) for n in re.findall(
            r"\b(\d+)\s*(?:x|×|-)?\s*(?:" + _PORTS + r"\s+)?"+_USB3+r"\s*(?:tipo|type)\s*[- ]?a\b",t))
        if a_counts and min(a_counts) < count:
            return False
        if not a_counts:
            return None
    return True if numbers else None

def product_candidate_matches(query, title):
    return storage_candidate_matches(query, title) and hub_usb3_ports_match(query, title) is not False

def storage_candidate_matches(query, title):
    """Evita confundir un disco interno SATA con accesorios y carcasas.
    Para otros productos la selección previa no cambia.
    """
    q=normalize(query).lower()
    t=normalize(title or "").lower()
    if not re.search(r"\b(?:ssd|hdd|disco(?:s)?\s+duro(?:s)?)\b",q):
        return True
    if re.search(r"\b(?:carcasa|caja|adaptador|cable|bandeja|soporte|funda|dock|enclosure|duplicador|usb.?sata)\b",t):
        return False
    if re.search(r"\b(?:externo|externa|portátil usb|portable usb)\b",t):
        return False
    if re.search(r"\busb\s*[23](?:[.,]\d+)?\b",t):
        return False
    if re.search(r"(?<!\d)3[.,]5(?=\s|\"|$)",t):
        return False
    if re.search(r"(?<!\d)2[.,]5(?=\s|$)",q) and not re.search(r"(?<!\d)2[.,]5(?=\s|\"|$)",t):
        return False
    if re.search(r"\bssd\b",q) and not re.search(r"\bssd\b|estado sólido|solid state",t):
        return False
    if re.search(r"\bhdd\b",q) and not re.search(r"\bhdd\b|disco duro",t):
        return False
    requested=re.search(r"(?<!\d)(\d{1,4})\s*(gb|tb)\b",q)
    if requested:
        wanted=int(requested.group(1))*(1000 if requested.group(2)=="tb" else 1)
        observed=[int(n)*(1000 if unit=="tb" else 1) for n,unit in
                  re.findall(r"(?<!\d)(\d{1,4})\s*(gb|tb)\b(?!\s*/\s*s)",t)]
        group=({480,500,512} if wanted==500 else
               {960,1000,1024} if wanted==1000 else {wanted})
        # Ninguna variante de otra capacidad puede hacerse pasar por la solicitada.
        if not observed or not all(x in group for x in observed):
            return False
    return True

def amazon_por_acceso_webs(queries, args, factory=None):
    """Sólo tras fallo HTTP: listado es descubrimiento; precio exige ficha."""
    if factory is None:
        from amazon_visual import AmazonVisual
        factory=AmazonVisual
    rows=[]; found=[]; verified=[]
    for query in queries[:3]:
        browser=None
        started=time.monotonic()
        try:
            browser=factory()
            candidates=browser.search(query)
            unique={c["id_producto"]:c for c in candidates}
            for c in unique.values():
                item=card("Amazon",c["nombre"],c["url"],
                          require_gpu=args.perfil=="portatil-gaming",
                          fuente_descubrimiento="amazon_firefox_atspi",
                          id_producto=c["id_producto"],
                          precio_indice_eur=c["precio_indice_eur"])
                if item and product_candidate_matches(query,item["nombre"]):
                    found.append(item)
            rows.append({"tienda":"Amazon","consulta":query,
                         "resultado":"VISUAL_CANDIDATOS_PENDIENTES" if unique else
                                     "VISUAL_SIN_FICHAS_IDENTIFICABLES",
                         "encontrados":len(unique),"metodo":"M50_NAVEGADOR_VISUAL","adaptador":"amazon_firefox_atspi",
                         "duracion_segundos":round(time.monotonic()-started,3)})
        except Exception as e:
            rows.append({"tienda":"Amazon","consulta":query,
                         "resultado":"BLOQUEADO_VISUAL_"+getattr(e,"code",type(e).__name__),
                         "encontrados":0})
            if access_stop(rows[-1]["resultado"]):
                return rows,found,verified
        finally:
            if browser is not None:browser.close_own_tab()
    chosen=sorted({c["url"]:c for c in found}.values(),
                  key=lambda x:selection_rank(x,args))
    for item in chosen[:min(2,args.max_fichas_por_tienda)]:
        verified.append(amazon_verificar_ficha_visual(item,args,factory=factory))
        if access_stop(verified[-1].get("error_detalle")):
            break
    return rows,found,verified



def run(args, transport=None):
    if getattr(args,"comparacion_amazon",False) and getattr(args,"tienda",None)=="Amazon" and args.perfil=="general":
        from amazon_comparar import run as compare
        return compare(args,sys.modules[__name__],transport)
    started=time.monotonic()
    session = transport or requests.Session()
    session.headers.update(HEADERS)
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    raw = []
    searches = []
    only=getattr(args,"tienda",None)
    shops=(only,) if only else ("Amazon","El Corte Inglés","MediaMarkt","PcComponentes","Fnac")
    primary_shops=tuple(x for x in shops if x not in ("PcComponentes","Fnac"))
    queries = [f"portatil gaming rtx {gpu}" for gpu in args.gpus] if args.perfil=="portatil-gaming" else [args.producto]
    for shop in primary_shops:
        for query in queries:
            url = ("https://www.amazon.es/s?" + urlencode({"k":query}) if shop=="Amazon" else
                   "https://www.elcorteingles.es/search/?" + urlencode({"s":query}) if shop=="El Corte Inglés" else
                   "https://www.mediamarkt.es/es/search.html?" + urlencode({"query":query}))
            diagnostic = {}
            response, err = get(session, url, diagnostic=diagnostic)
            row = {"tienda":shop,"consulta":query,"url":url,"resultado":"OK" if response else err,
                   "diagnostico_acceso":diagnostic}
            if response:
                found = (parse_amazon_results(response.text,require_gpu=args.perfil=="portatil-gaming") if shop=="Amazon"
                         else parse_eci_results(response.text,require_gpu=args.perfil=="portatil-gaming") if shop=="El Corte Inglés"
                         else parse_media_results(response.text,require_gpu=args.perfil=="portatil-gaming"))
                row["encontrados"] = len(found)
                if not found:
                    # HTTP 200 no significa que un catálogo se haya extraído.
                    row["resultado"] = classify_empty_result(shop,response.text)
                raw.extend(found)
            searches.append(row)
            if shop == "Amazon" and access_stop(err):
                break
    amazon_visual_checked=[]
    amazon_stopped=any(x["tienda"]=="Amazon" and access_stop(x["resultado"]) for x in searches)
    if args.visual_fallback and transport is None and not amazon_stopped and any(x["tienda"]=="Amazon" and x["resultado"]!="OK" for x in searches):
        r,c,amazon_visual_checked=amazon_por_acceso_webs(queries,args)
        searches.extend(r)
        raw.extend(c)
        amazon_stopped=any(access_stop(x["resultado"]) for x in r) or any(access_stop(x.get("error_detalle")) for x in amazon_visual_checked)
    # PcComponentes: primero HTTP directo; ante 403 no repetir peticiones.
    # De manera predeterminada, se activa la recuperación visual documentada en acceso_webs.
    pc_verified=[]
    from urllib.parse import quote
    probe = args.producto if args.perfil=="general" else "portatil rtx 5050"
    if "PcComponentes" in shops:
        pc_url="https://www.pccomponentes.com/search/?query="+quote(probe)
        pc_response,pc_err=get(session,pc_url,timeout=9)
        from pccomponentes_adapter import search_cards
        http_extraible=bool(pc_response and search_cards(pc_response.text))
        senal=("HTTP_200_CON_DATOS" if http_extraible else
               "HTTP_403_DESAFIO" if pc_err=="HTTP_403" else
               "HTTP_200_SIN_DATOS" if pc_response else
               "TRANSPORTE_FALLIDO")
        plan=elegir_modalidad_publica(senal,args.visual_fallback)
        if plan["metodo"]=="M20_HTTP_PUBLICO" and http_extraible:
            pc_rows,pc_items,pc_verified=pccomponentes_por_http(session,pc_url,pc_response,args)
            searches.extend(pc_rows)
            raw.extend(pc_items)
        elif plan["metodo"]=="M50_NAVEGADOR_VISUAL":
            pc_rows,pc_items,pc_verified=pccomponentes_por_acceso_webs(queries,args)
            for row in pc_rows:row["metodo_seleccionado"]="M50_NAVEGADOR_VISUAL"
            searches.extend(pc_rows)
            raw.extend(pc_items)
        else:
            searches.append({"tienda":"PcComponentes","consulta":probe,"url":pc_url,
                             "resultado":pc_err or "EXTRACCION_NO_DEMOSTRADA",
                             "metodo_seleccionado":plan.get("metodo"),
                             "detalle_seleccion":plan["estado"]})
    if "Fnac" in shops:
        fnac_url="https://www.fnac.es/SearchResult/ResultList.aspx?Search="+quote(probe)
        fnac_response,fnac_err=get(session,fnac_url,timeout=9)
        searches.append({"tienda":"Fnac","consulta":probe,"url":fnac_url,
                         "resultado":"RESPONDE_SIN_ADAPTADOR" if fnac_response else fnac_err})
    unique={}
    for item in raw:
        unique.setdefault(item["url"], item)
    found=list(unique.values())
    # Cuotas de descubrimiento por GPU y tienda: evita explorar solo RTX 5060 caras.
    selected=[]
    for shop in primary_shops:
        pool=[x for x in found if x["tienda"]==shop and
              product_candidate_matches(args.producto or "",x.get("nombre_ficha") or x["nombre"])]
        quota=args.max_fichas_por_tienda
        selected_shop=[]
        for j,gpu in enumerate(args.gpus if args.perfil=="portatil-gaming" else ["general"]):
            group=[x for x in pool if x["gpu"]=="RTX "+gpu] if args.perfil=="portatil-gaming" else pool
            group.sort(key=lambda x:selection_rank(x,args))
            remaining=quota-len(selected_shop)
            groups=len(args.gpus) if args.perfil=="portatil-gaming" else 1
            slots=max(1,quota//groups) if j<groups-1 else remaining
            selected_shop.extend(x for x in group[:max(0,min(slots,remaining))] if x["url"] not in {z["url"] for z in selected_shop})
        if len(selected_shop)<quota:
            selected_shop.extend(x for x in sorted(pool,key=lambda x:selection_rank(x,args)) if x["url"] not in {z["url"] for z in selected_shop})
        selected.extend(selected_shop[:quota])
    visual_urls={x["url"] for x in amazon_visual_checked}
    selected=[x for x in selected if x["url"] not in visual_urls]
    def detail(item):
        clone=item.copy()
        diagnostic={}
        response,err=get(session,clone["url"],diagnostic=diagnostic)
        clone["diagnostico_acceso"]=diagnostic
        clone["consultado_utc"]=datetime.now(timezone.utc).isoformat(timespec="seconds")
        clone["fecha_http"]=response.headers.get("Date") if response else None
        if err:
            clone.update({"error_detalle":err,"precio_eur":None,"stock":None,
                          "envio_a_destino_verificado":False,"garantia_verificada":False})
        else:
            clone.update(amazon_detail(response.text) if clone["tienda"]=="Amazon" else
                         eci_detail(response.text) if clone["tienda"]=="El Corte Inglés" else media_detail(response.text))
            from evidencia_tecnica import extract
            clone.update(extract(response.text,clone.get("nombre_ficha")))
            # La fecha de respuesta HTTP es una comprobación mínima, nunca prueba de frescura de todo el catálogo.
            # Si el servidor entrega explícitamente una respuesta antigua, no certificar precio ni stock.
            from email.utils import parsedate_to_datetime
            try:
                age = (datetime.now(timezone.utc)-parsedate_to_datetime(response.headers["Date"])).total_seconds()
            except (KeyError, ValueError, TypeError):
                age = None
            clone["antiguedad_http_segundos"] = int(age) if age is not None else None
            if age is not None and age > 86400:
                clone["error_detalle"]="RESPUESTA_HTTP_ANTIGUA"
                clone["precio_eur"]=None
                clone["stock"]=None
            name=clone.get("nombre_ficha","")
            if name and ((args.perfil=="portatil-gaming" and not GPU_RE.search(name)) or
                         (clone.get("id_producto") and clone["id_producto"] not in response.url)):
                clone["error_detalle"]="IDENTIDAD_DUDOSA"
                clone["stock"]=None
        return assess(clone,args.presupuesto,min_hz=args.min_hz,require_keyboard=args.teclado_es,
                      profile=args.perfil,product_query=args.producto,must=args.debe_contener)
    checked=list(pc_verified)+list(amazon_visual_checked)
    # Amazon sequentially: stop scheduling more requests once a restriction is observed.
    for item in (x for x in selected if x["tienda"]=="Amazon"):
        if amazon_stopped:
            break
        checked.append(detail(item))
        amazon_stopped=access_stop(checked[-1].get("error_detalle"))
    with ThreadPoolExecutor(max_workers=3) as pool:
        pending=[pool.submit(detail, x) for x in selected if x["tienda"]!="Amazon"]
        for future in as_completed(pending):
            checked.append(future.result())
    if args.visual_fallback and transport is None and not amazon_stopped:
        rechecked=len(amazon_visual_checked)
        for i,x in enumerate(checked):
            if rechecked>=2:break
            if x["tienda"]=="Amazon" and x["url"] not in visual_urls and x["estado"]!="DESCARTADO" and not access_stop(x.get("error_detalle")) and (x.get("precio_eur") is None or x.get("stock") is None or not x.get("nombre_ficha")):
                checked[i]=amazon_verificar_ficha_visual(x,args)
                rechecked+=1
                if access_stop(checked[i].get("error_detalle")):break
    from evidencia_tecnica import review_tasks, final_rank
    checked.sort(key=lambda x:final_rank(x,args.presupuesto))
    technical_tasks=review_tasks(checked,getattr(args,"finalistas_amazon",5))
    inspected={x["url"]:x for x in checked}
    pending_rows=[]
    for item in sorted(found,key=lambda x:selection_rank(x,args)):
        row=inspected.get(item["url"])
        if row and (row["oferta_actual_verificada"] or row["estado"]=="DESCARTADO"):continue
        if not product_candidate_matches(args.producto or "",item["nombre"]):continue
        pending_rows.append({"url":item["url"],"nombre":item["nombre"],"tienda":item["tienda"],
            "estado":"CANDIDATO_PENDIENTE","ficha_intentada":row is not None,
            "motivo_revision":(row.get("error_detalle") or "DATOS_INSUFICIENTES") if row else "FICHA_NO_CONSULTADA",
            "pendientes":row.get("pendientes",[]) if row else ["FICHA_NO_CONSULTADA"]})
    highlights=[x for x in pending_rows if x["ficha_intentada"]]+[x for x in pending_rows if not x["ficha_intentada"]][:getattr(args,"finalistas_amazon",5)]
    from historial_web import incorporar
    historial=incorporar(checked,verificar=getattr(args,"consultar_historico_web",False),max_comprobaciones=2)
    restricciones_amazon = [
        {"alcance":"catalogo","url":x.get("url"),"codigo":x["resultado"],"evidencia":x.get("diagnostico_acceso",{})}
        for x in searches if x["tienda"]=="Amazon" and access_stop(x["resultado"])
    ] + [
        {"alcance":"ficha","url":x["url"],"codigo":x["error_detalle"],"evidencia":x.get("diagnostico_acceso",{})}
        for x in checked if x["tienda"]=="Amazon" and access_stop(x.get("error_detalle"))
    ]
    summary={
        "diagnostico_amazon":{"restricciones_observadas":restricciones_amazon,
            "bloqueo_general_no_demostrado":True,
            "fichas_seleccionadas_sin_consultar":sum(1 for x in selected if x["tienda"]=="Amazon" and x["url"] not in {y["url"] for y in checked})},
        "duracion_segundos":round(time.monotonic()-started,3),
        "fecha_utc":now,"entorno":"Debian labgestor", "presupuesto_total_eur":args.presupuesto,
        "destino":args.destino,"perfil":args.perfil,"producto":args.producto,"consultas":queries,
        "candidatos_en_listados":len(found),"fichas_directas_comprobadas":len(checked),
        "comprables_verificados":sum(x["estado"]=="COMPRABLE_VERIFICADO" for x in checked),
        "candidatos_pendientes":sum(x["estado"]=="CANDIDATO_PENDIENTE" for x in checked),
        "descartados":sum(x["estado"]=="DESCARTADO" for x in checked),
        "limitaciones":"No se simula carrito/checkout ni se deduce envío al destino; disponibilidad y precios sujetos a cambios.",
        "cobertura_tiendas":searches,"ofertas":checked,"ofertas_actuales_verificadas":[x for x in checked if x["oferta_actual_verificada"]],"historico":historial,
        "contraste_tecnico_pendiente":technical_tasks,"candidatos_pendientes_revision":pending_rows,"pendientes_destacados":highlights,
    }
    return summary

def md(report):
    def cell(value):
        return normalize(str(value)).replace("|", r"\|").replace("[", r"\[").replace("]", r"\]")
    out=["# Búsqueda automática desde Debian",
         "",f"Consulta UTC: {report['fecha_utc']} · Presupuesto total: {report['presupuesto_total_eur']:.2f} € · Destino: {report['destino']}",
         "",f"Listados: {report['candidatos_en_listados']} · Fichas leídas: {report['fichas_directas_comprobadas']} · Comprables íntegramente verificados: {report['comprables_verificados']}",
         "","## Cobertura real",
         "| Tienda | Consulta | Resultado | Productos |","|---|---|---|---:|"]
    for x in report["cobertura_tiendas"]:
        out.append(f"| {x['tienda']} | {x['consulta']} | {x['resultado']} | {x.get('encontrados','—')} |")
    coverage=report.get("cobertura_comparacion")
    if coverage:
        out+=["","## Cobertura de comparación",
            f"Páginas extraídas: {coverage['paginas_extraidas']}; fin: {coverage['fin_catalogo']}.",
            f"Productos únicos: {coverage['productos_unicos']}; descartados por listado: {coverage['descartados_listado']}.",
            f"Fichas intentadas: {coverage['fichas_intentadas']}; leídas: {coverage['fichas_leidas']}; verificadas: {coverage['finalistas_verificados']}/{coverage['objetivo_finalistas']}.",
            f"Candidatos no consultados: {coverage['fichas_no_consultadas_compatibles_o_dudosas']}.",
            "COMPARACIÓN COMPLETA SEGÚN EL CRITERIO" if coverage["comparacion_completa"] else "COMPARACIÓN INCOMPLETA"]
    diagnosis=report.get("diagnostico_amazon",{})
    if diagnosis.get("restricciones_observadas"):
        out+=["","## Restricciones observadas (no prueban bloqueo general)"]
        for x in diagnosis["restricciones_observadas"]:
            out.append("- %s: %s; evidencia: %s"%(x["alcance"],x["codigo"],x.get("evidencia",{})))
        out.append("Fichas seleccionadas sin consultar: "+str(diagnosis["fichas_seleccionadas_sin_consultar"]))
    out+=["","## Comparación de fichas"]
    if report.get("perfil","portatil-gaming")=="general":
        out+=["| Artículo | Tienda | Precio observado | Stock | Estado |","|---|---|---:|---|---|"]
        comparison_rows=report["ofertas_actuales_verificadas"] if coverage else report["ofertas"]
        for x in comparison_rows:
            out.append(f"| [{cell(x.get('nombre_ficha') or x['nombre'])}]({x['url']}) | {x['tienda']} | {str(x.get('precio_eur'))+' €' if x.get('precio_eur') is not None else 'Sin verificar'} | {x.get('stock')} | {x['estado']} |")
    else:
        out+=["| Artículo | Tienda | Precio | GPU | RAM | SSD | Hz | Estado |","|---|---:|---|---:|---:|---:|---|"]
        for x in report["ofertas"]:
            out.append(f"| [{cell(x.get('nombre_ficha') or x['nombre'])}]({x['url']}) | {x['tienda']} | {str(x.get('precio_eur'))+' €' if x.get('precio_eur') is not None else 'Sin verificar'} | {x.get('gpu') or '?'} | {x.get('ram_gb') or '?'} | {x.get('ssd_gb') or '?'} | {x.get('hz') or '?'} | {x['estado']} |")
    if "candidatos_pendientes_revision" in report:
        out+=["","## Pendientes de verificación (no descartados ni recomendados)",
            "Los enlaces proceden del listado de la tienda; no acreditan acceso a la ficha, precio vigente, stock ni compatibilidad.",
            "| Candidato | Ficha individual | Motivo de revisión | Datos pendientes |",
            "|---|---|---|---|"]
        for x in report.get("pendientes_destacados",[]):
            out.append(f"| [{cell(x['nombre'])}]({x['url']}) | {'Intentada' if x['ficha_intentada'] else 'No consultada'} | {cell(x['motivo_revision'])} | {cell(', '.join(x['pendientes']))} |")
        out.append(f"Pendientes totales: {len(report['candidatos_pendientes_revision'])}; destacados: {len(report.get('pendientes_destacados',[]))}. Todos se conservan en el JSON, separados de los descartes y las ofertas verificadas.")
    if report.get("contraste_tecnico_pendiente"):
        out+=["","## Contraste técnico externo pendiente (no ejecutado por el recolector)"]
        for t in report["contraste_tecnico_pendiente"]:
            out.append("- "+cell(t["nombre"])+": "+cell(", ".join(t["atributos_pendientes"]))+"; comprobar fabricante, referencia y variante exacta.")
    out+=["","## Histórico de precios"]
    for x in report["ofertas"]:
        h=x.get("historico_web",{})
        fuentes=" | ".join("[%s](%s)"%(f["fuente"],f["url"]) for f in h.get("enlaces",[]))
        out.append("- %s: %s; minimo_anual_externo=%s; fuente=%s; alertas=%s"%(x["nombre"][:45],h.get("estado"),h.get("minimo_anual_eur"),h.get("fuente_url"),h.get("aviso")))
        if fuentes:out.append("  Fuentes: "+fuentes)
    out+=["","## Verificacion del descuento publicitado", "> Black Friday, Gran oferta, PVP tachado y porcentajes del vendedor NO prueban ahorro.", "> Sin precio anterior fechado y comparable del mismo modelo, el descuento historico queda NO VERIFICADO; comparar los precios actuales de alternativas."]
    for x in report["ofertas"]:
        nombre=cell(x.get("nombre_ficha") or x.get("nombre") or "Sin nombre")
        estado="PRECIO_ACTUAL_NO_VERIFICADO" if x.get("precio_eur") is None else "DESCUENTO_HISTORICO_NO_VERIFICADO"
        out.append("- %s: %s"%(nombre,estado))
    out+=["","## Incidencias por oferta"]
    for x in report["ofertas"]:
        out.append(f"- **{x['tienda']}: {x.get('id_producto') or x['url'].split('/')[-2][:28]}**: incumple {', '.join(x['incumplimientos']) or 'ningún criterio acreditado'}; pendiente {', '.join(x['pendientes']) or 'nada'}; error {x.get('error_detalle','ninguno')}")
    out+=["","> No hay precio final verificable para Toledo sin costes de envío confirmados. Una ficha accesible no implica autorización de compra.",""]
    return "\n".join(out)

def main(argv=None):
    p=argparse.ArgumentParser(description="Búsqueda autónoma de productos con comparación verificable, sin compra")
    p.add_argument("--perfil",choices=["portatil-gaming","general"],default="portatil-gaming")
    p.add_argument("--tienda",choices=["Amazon","El Corte Inglés","MediaMarkt","PcComponentes","Fnac"],default=None,help="Limitar consultas al comercio solicitado")
    p.add_argument("--producto",default="portatil gaming",help="Necesario para perfil general")
    p.add_argument("--visual-fallback",action=argparse.BooleanOptionalAction,default=True,
                   help="Recuperar Amazon por AT-SPI y PcComponentes por Firefox ante bloqueo HTTP")
    p.add_argument("--debe-contener",default="",help="Atributos separados por coma que deben comprobarse en la ficha")
    p.add_argument("--consultar-historico-web","--verificar-descuento",action="store_true",help="Solo finalistas; máximo 2 consultas HTTP a un histórico externo")
    p.add_argument("--presupuesto",type=float,default=900)
    p.add_argument("--destino",default="Toledo, España")
    p.add_argument("--gpus",default="5060,5050,4060",help="GPU separadas por coma")
    p.add_argument("--min-hz",type=int,default=144)
    p.add_argument("--max-fichas-por-tienda",type=int,default=3,help="Cuota antigua para otras tiendas/perfiles")
    p.add_argument("--comparacion-amazon",action=argparse.BooleanOptionalAction,default=True)
    p.add_argument("--finalistas-amazon",type=int,default=5,help="Cinco por defecto; hasta diez si se solicita")
    p.add_argument("--max-paginas-amazon",type=int,default=20)
    p.add_argument("--max-intentos-amazon",type=int,default=20)
    p.add_argument("--max-segundos-amazon",type=int,default=240)
    p.add_argument("--reanudar-amazon",default=None,help="Base de informe reciente, catálogo completo y sin restricciones")
    p.add_argument("--teclado-es",action=argparse.BooleanOptionalAction,default=True)
    p.add_argument("--salida",default=None)
    a=p.parse_args(argv)
    a.gpus=[x.strip() for x in a.gpus.split(",") if x.strip() in {"4060","5050","5060"}]
    a.debe_contener=[x.strip() for x in a.debe_contener.split(",") if x.strip()]
    if (a.perfil=="portatil-gaming" and not a.gpus) or (a.perfil=="general" and not a.producto.strip()) or not (0<a.presupuesto<100000) or not(1<=a.max_fichas_por_tienda<=15):
        p.error("Consulta, GPU, presupuesto o máximo de fichas inválidos")
    a.progreso_amazon=True
    if not (1<=a.finalistas_amazon<=10 and a.finalistas_amazon<=a.max_intentos_amazon<=30 and 1<=a.max_paginas_amazon<=30 and 30<=a.max_segundos_amazon<=600):
        p.error("Límites de comparación Amazon inválidos")
    dest=Path(a.salida or Path(__file__).resolve().parent.parent/"reports"/datetime.now(timezone.utc).strftime("busqueda-%Y%m%d-%H%M%S"))
    dest.parent.mkdir(parents=True,exist_ok=True)
    a.salida=str(dest)
    from retencion_informes import purge_expired, expiry_fields
    root=Path(__file__).resolve().parent.parent/'reports'
    removed=[]
    if dest.resolve().is_relative_to(root.resolve()):
        removed=purge_expired(root,protected=[dest.parent],apply=True)
    report=run(a)
    report.update(expiry_fields(report['fecha_utc']))
    report['artefactos_caducados_retirados']=len(removed)
    dest.with_suffix(".json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    dest.with_suffix(".md").write_text(md(report),encoding="utf-8")
    print(json.dumps({"resumen":{k:v for k,v in report.items() if k not in ("ofertas","cobertura_tiendas","candidatos_pendientes_revision","pendientes_destacados")},
                      "resultado_json":str(dest.with_suffix(".json")),
                      "resultado_md":str(dest.with_suffix(".md")),
                      "pendientes_destacados":[{"nombre":x["nombre"],"url":x["url"],
                          "estado":x["estado"],"ficha_intentada":x["ficha_intentada"],
                          "motivo_revision":x["motivo_revision"],"pendientes":x["pendientes"]}
                          for x in report.get("pendientes_destacados",[])],
                      "ofertas_relevantes":[{"nombre":x["nombre"][:95],"tienda":x["tienda"],"precio_eur":x.get("precio_eur"),"estado":x["estado"],"pendientes":x["pendientes"],"url":x["url"]} for x in (report["ofertas_actuales_verificadas"] if "cobertura_comparacion" in report else report["ofertas"])[:10]]},
                     ensure_ascii=False,indent=2))
if __name__=="__main__":
    main()
