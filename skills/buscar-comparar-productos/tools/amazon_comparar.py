"""Amazon: descubrimiento paginado, cinco finalistas por defecto y hasta diez."""
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from html.parser import HTMLParser
from pathlib import Path
import json
import re
import sys
import time
from urllib.parse import urljoin, urlsplit, parse_qs, urlencode

HOST = "https://www.amazon.es"
NEXT = "s-pagination-next"

def valid_next(current, href, query):
    """Only follow an actual forward link on the same public search."""
    if not href:
        return None
    target = urljoin(current, href)
    a, b = urlsplit(current), urlsplit(target)
    try:
        p = parse_qs(b.query)
        before = int(parse_qs(a.query).get("page", ["1"])[0])
        after = int(p.get("page", ["1"])[0])
        if (b.scheme == "https" and b.netloc == "www.amazon.es" and b.path == "/s"
                and p.get("k") == [query] and after == before+1):
            return target
    except (ValueError, TypeError):
        pass
    return None

class _Pagination(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.links = []
        self.end = False
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        cls = set((a.get("class") or "").split())
        if NEXT not in cls:
            return
        if "s-pagination-disabled" in cls or a.get("aria-disabled") == "true":
            self.end = True
        elif tag == "a" and a.get("href"):
            self.links.append(a["href"])

def pagination(html, current, query):
    p = _Pagination()
    p.feed(html)
    links = set(p.links)
    if len(links) == 1 and not p.end:
        nxt = valid_next(current, next(iter(links)), query)
        if nxt:
            return nxt, "SIGUIENTE"
    if p.end and not links:
        return None, "ULTIMA_PAGINA_ACREDITADA"
    return None, "PAGINACION_NO_ACREDITADA"

class _PrimaryFeatures(HTMLParser):
    """Only collect product bullet text, not recommendations or reviews."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.depth=0
        self.li=0
        self.buf=[]
        self.lines=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if not self.depth:
            if a.get("id")=="feature-bullets":
                self.depth=1
            return
        if tag in ("area","base","br","col","embed","hr","img","input","link","meta","param","source","track","wbr"):
            return
        self.depth+=1
        if tag=="li" and not self.li:
            self.li=self.depth
            self.buf=[]
    def handle_endtag(self,tag):
        if not self.depth:
            return
        if tag=="li" and self.li==self.depth:
            line=" ".join(" ".join(self.buf).split())
            if line and len(line)<=1500:
                self.lines.append(line)
            self.li=0
            self.buf=[]
        self.depth=max(0,self.depth-1)
    def handle_data(self,data):
        if self.li and len(self.buf)<200:
            self.buf.append(data)

def primary_features(html):
    from evidencia_tecnica import extract
    return extract(html,None)["caracteristicas_ficha"]

def catalog_identity(expected, observed, query):
    try:
        a,b=urlsplit(expected),urlsplit(observed)
        p,q=parse_qs(a.query),parse_qs(b.query)
        return (b.scheme=="https" and b.netloc=="www.amazon.es" and b.path=="/s"
            and q.get("k")==[query] and p.get("page",["1"])==q.get("page",["1"]))
    except ValueError:
        return False

def _fold(value):
    """Normalize accents and punctuation for discovery only, not certification."""
    import unicodedata
    value=unicodedata.normalize("NFKD",str(value or "").casefold())
    value="".join(ch for ch in value if not unicodedata.combining(ch))
    return " ".join(re.sub(r"[^a-z0-9]+"," ",value).split())

_KEYBOARD_RULES={
    "teclado":r"\b(?:teclados?|keyboards?)\b",
    "raton":r"\b(?:raton(?:es)?|mouse|mice)\b",
    "inalambrico":r"\b(?:inalambric[oa]s?|wireless|2\s*4\s*g(?:hz)?)\b",
    "retroiluminado":r"\b(?:retroiluminad[oa]s?|retroiluminacion|backlit|backlight(?:ing)?|iluminad[oa]s?|iluminacion)\b",
    "espanol":r"\b(?:espanol(?:a|es|as)?|spanish|disposicion es|layout es|qwerty es|idioma es|con n)\b",
    "slim":r"\b(?:slim|ultraslim|ultrafino[s]?|ultrafina[s]?|ultradelgad[oa]s?|delgad[oa]s?|perfil bajo|low profile|fino|fin y silencioso)\b",
    "receptor compartido":r"\b(?:(?:un|unico|mismo|solo|compartido|comun|single|shared|one)\s+(?:receptor|receiver|dongle)|(?:receptor|receiver|dongle)\s+(?:unico|compartido|comun)|2 en 1 usb)\b",
    "color fijo":r"\b(?:color fijo|color unico|un solo color|single color|static color|iluminacion fija|luz fija)\b",
}
_KEYBOARD_ALIASES={
    "mouse":"raton","keyboard":"teclado","wireless":"inalambrico",
    "retroiluminacion":"retroiluminado","backlit":"retroiluminado","backlight":"retroiluminado",
    "qwerty espanol":"espanol","distribucion espanola":"espanol","teclado espanol":"espanol",
    "ultrafino":"slim","delgado":"slim","perfil bajo":"slim",
    "receptor unico":"receptor compartido","un unico receptor":"receptor compartido",
    "un solo receptor usb":"receptor compartido","receptor usb compartido":"receptor compartido",
    "un solo color":"color fijo",
}

def _keyboard_combo(query):
    q=_fold(query)
    return bool(re.search(_KEYBOARD_RULES["teclado"],q) and re.search(_KEYBOARD_RULES["raton"],q))

def selection_evidence(c,query,must=()):
    """Visible listing evidence only; unknowns remain in the candidate pool."""
    title=_fold(c.get("nombre"))
    q=_fold(query)
    keyboard=_keyboard_combo(query)
    required=list(dict.fromkeys(_fold(x) for x in must if _fold(x)))
    def match(term):
        term=_KEYBOARD_ALIASES.get(term,term) if keyboard else term
        pattern=_KEYBOARD_RULES.get(term) if keyboard else None
        return bool(re.search(pattern or (r"\b"+re.escape(term)+r"\b"),title))
    if keyboard:
        required=list(dict.fromkeys(_KEYBOARD_ALIASES.get(x,x) for x in required))
        # Recover requirements named in the query, even if --debe-contener
        # was incomplete. A positive title hint is not a verified feature.
        for term,pattern in _KEYBOARD_RULES.items():
            if re.search(pattern,q) and term not in required:
                required.append(term)
    contradicted=set()
    wrong_type=False
    if keyboard:
        wrong_type=bool(re.search(r"\b(?:raton de aire|air mouse|control remoto|raton remoto|remoto de control|mando a distancia|aprendizaje ir|una sola mano|raton tactil|touchpad)\b",title))
        if not match("teclado") or not match("raton"):
            wrong_type=True
        if re.search(r"\b(?:pegatinas|stickers|qwertz|us layout|layout us|disposicion de|distribucion alemana|teclado ingles)\b",title):
            contradicted.add("espanol")
        if re.search(r"\b(?:sin retroiluminacion|no retroiluminado|no backlight|sin iluminacion)\b",title):
            contradicted.add("retroiluminado")
        if re.search(r"\b(?:teclado y raton con cable|teclado raton con cable|combo con cable|wired keyboard and mouse)\b",title):
            contradicted.add("inalambrico")
    for term in required:
        if re.search(r"\b(?:sin|no incluye|without)\s+"+re.escape(term)+r"\b",title):
            contradicted.add(term)
    matched=[term for term in required if term not in contradicted and match(term)]
    # Query words are a weaker clue than explicit mandatory attributes.
    terms=set(re.findall(r"\b[a-z0-9]{3,}\b",q))-{"para","con","del","por","una","los","las","que","the","and","for"}
    hits=sum(match(t) for t in terms)
    return {"requisitos":required,"coincidencias":matched,
            "contradicciones_indicio":sorted(contradicted.intersection(required)),
            "tipo_dudoso":wrong_type,"coincidencias_consulta":hits}

def rank_candidate(c,query,budget,core,must=()):
    """Rank plausible compatibility before price; do not reject index-only hints."""
    title=c["nombre"]
    explicit=core.hub_usb3_ports_match(query,title)
    price=c.get("precio_indice_eur")
    budget_tier=0 if price is not None and price<=budget else 1 if price is None else 2
    if core.requested_hub_ports(query) is not None:
        if explicit is True:
            evidence=0
        else:
            general_query=re.sub(r"usb\s*[- ]?\s*a\b","",query,flags=re.I)
            if not re.search(core._USB3,general_query,re.I):
                general_query+=" USB 3.0"
            general_match=core.hub_usb3_ports_match(general_query,title)
            evidence=1 if general_match is True else 2 if re.search(core._USB3,title,re.I) else 3
        prefix=(budget_tier,evidence)
    else:
        ev=selection_evidence(c,query,must)
        # Unknown price is not a reason to bury a plausible product. The
        # index above budget is a soft last tier, not a definitive exclusion.
        # For this category the requested illumination and wireless combo
        # distinguish it from the much larger ordinary keyboard catalogue.
        anchors={"retroiluminado","inalambrico"}.intersection(ev["requisitos"]) if _keyboard_combo(query) else set()
        missing_anchors=len(anchors-set(ev["coincidencias"]))
        prefix=(bool(ev["tipo_dudoso"]),len(ev["contradicciones_indicio"]),
                budget_tier==2,missing_anchors,-len(ev["coincidencias"]),
                -ev["coincidencias_consulta"],budget_tier)
    from evidencia_tecnica import opinion_score
    # Compare quality signals among similarly priced candidates, not at the
    # expense of requirements. Missing sample size does not confer an advantage.
    band=int(price/max(1.0,budget*.05)) if price is not None else float("inf")
    return (*prefix,band,-opinion_score(c),price if price is not None else float("inf"),
        str(c.get("id_producto") or c.get("url") or ""))

def assess_candidate(row,args,core):
    result=core.assess(row,args.presupuesto,min_hz=args.min_hz,
        require_keyboard=args.teclado_es,profile="general",product_query=args.producto,must=args.debe_contener)
    # Lexical mismatch alone cannot establish that a product is incompatible.
    # Keep it pending; ranking puts it behind stronger matches.
    if "NO_COINCIDE_BUSQUEDA" in result["incumplimientos"]:
        result["incumplimientos"].remove("NO_COINCIDE_BUSQUEDA")
        result["pendientes"].append("COINCIDENCIA_BUSQUEDA_NO_ACREDITADA")
        result["oferta_actual_verificada"]=False
        if not result["incumplimientos"]:
            result["estado"]="CANDIDATO_PENDIENTE"
    return result

def load_resume(source,args,core):
    """Reuse only a completed, recent catalogue from this exact search.
    No resumption after a challenge or an unfinished request.
    """
    base=Path(source)
    report=json.loads(base.with_suffix(".json").read_text(encoding="utf-8"))
    partial=json.loads(base.with_suffix(".partial.json").read_text(encoding="utf-8"))
    now=datetime.now(timezone.utc)
    age=(now-datetime.fromisoformat(report["fecha_utc"])).total_seconds()
    coverage=report["cobertura_comparacion"]
    from retencion_informes import RESUME_MINUTES
    if (not 0<=age<=RESUME_MINUTES*60 or partial.get("fase")!="informe" or partial.get("operacion_en_curso") is not None
        or report["fecha_utc"]!=partial["fecha_utc"]
        or report["producto"]!=args.producto or partial["producto"]!=args.producto
        or report["presupuesto_total_eur"]!=args.presupuesto or report["destino"]!=args.destino
        or report.get("requisitos",[])!=args.debe_contener
        or partial.get("restricciones") or report["diagnostico_amazon"]["restricciones_observadas"]
        or not coverage.get("catalogo_completo_acreditado")
        or partial["fin_catalogo"]!="ULTIMA_PAGINA_ACREDITADA"
        or partial["paginas"]!=report["cobertura_tiendas"]):
        raise ValueError("REANUDACION_NO_ACREDITADA")
    items=partial["candidatos_listado"]
    found={x["id_producto"]:x for x in items}
    if (len(found)!=len(items) or len(found)!=coverage["productos_unicos"]
        or any(not re.fullmatch(r"[A-Z0-9]{10}",k) or x["url"]!=HOST+"/dp/"+k or x["tienda"]!="Amazon" for k,x in found.items())):
        raise ValueError("CATALOGO_REANUDACION_INVALIDO")
    checked=[]
    for row in report["ofertas"]:
        if row.get("id_producto") not in found or row["url"]!=found[row["id_producto"]]["url"] or core.access_stop(row.get("error_detalle")):
            raise ValueError("FICHA_REANUDACION_INVALIDA")
        # Re-evaluate the exact same criteria; don't inherit stale certification flags.
        checked.append(assess_candidate(dict(row),args,core))
    if len(checked)!=len({x["id_producto"] for x in checked}):
        raise ValueError("FICHA_DUPLICADA_REANUDACION")
    # Reuse the catalogue only; new commercial observations are mandatory.
    return report["fecha_utc"],partial["paginas"],found,[]

def run(args, core, transport=None, browser_factory=None):
    """Injected transport/browser for regression tests; no retry on restriction."""
    started=time.monotonic()
    now=datetime.now(timezone.utc).isoformat(timespec="seconds")
    revision_utc=now
    query=args.producto
    target=getattr(args,"finalistas_amazon",5)
    pages_limit=getattr(args,"max_paginas_amazon",20)
    details_limit=getattr(args,"max_intentos_amazon",20)
    deadline=started+getattr(args,"max_segundos_amazon",240)
    session=transport or core.requests.Session()
    session.headers.update(core.HEADERS)
    if browser_factory is None and transport is None and args.visual_fallback:
        from amazon_visual import AmazonVisual
        browser_factory=AmazonVisual
    pages=[]; found={}; checked=[]; excluded=[]; restrictions=[]
    seen_pages=set(); visited=set()
    partial_pages=[]
    mode="HTTP"
    current=HOST+"/s?"+urlencode({"k":query})
    finish="PAGINACION_NO_ACREDITADA"
    stopped=False
    resumed=bool(getattr(args,"reanudar_amazon",None))
    if resumed:
        now,pages,found,checked=load_resume(args.reanudar_amazon,args,core)
        visited={x["url"] for x in pages if x.get("extraida")}
        current=None
        finish="ULTIMA_PAGINA_ACREDITADA"
        mode="VISUAL" if pages and pages[-1].get("metodo")=="VISUAL" else "HTTP"
        if mode=="VISUAL" and browser_factory is None:
            raise ValueError("NAVEGADOR_NO_DISPONIBLE_PARA_REANUDACION")
    def progress(event, **fields):
        if getattr(args,"progreso_amazon",False):
            import json
            print(json.dumps({"fase":event,**fields},ensure_ascii=False),file=sys.stderr,flush=True)
    def checkpoint(stage, active=None):
        # Durable partial evidence only; never labelled as a complete report.
        output=getattr(args,"salida",None)
        if not output:
            return
        dest=Path(output).with_suffix(".partial.json")
        dest.parent.mkdir(parents=True,exist_ok=True)
        data={"estado":"PARCIAL_NO_CERTIFICADO","fase":stage,"operacion_en_curso":active,
            "fecha_utc":now,"fecha_revision_utc":revision_utc,"duracion_segundos":round(time.monotonic()-started,3),
            "producto":query,"paginas":pages,"paginas_intentadas":len(visited),
            "productos_unicos":len(found),"candidatos_listado":list(found.values()),
            "descartes":excluded,"fichas_terminadas":checked,
            "finalistas_verificados":[x for x in checked if x.get("oferta_actual_verificada")],
            "restricciones":restrictions,"fin_catalogo":finish}
        from retencion_informes import expiry_fields
        data.update(expiry_fields(now))
        tmp=dest.with_suffix(".tmp")
        tmp.write_text(json.dumps(data,ensure_ascii=False),encoding="utf-8")
        tmp.replace(dest)
    def is_restriction(code):
        return core.access_stop(code) or code in ("HTTP_503","HTTP_407","BLOQUEADO_VISUAL_DOMINIO_NO_AUTORIZADO")
    def stop(code, scope, url, evidence=None):
        nonlocal stopped
        if is_restriction(code):
            stopped=True
            restrictions.append({"alcance":scope,"url":url,"codigo":code,"evidencia":evidence or {}})
        return stopped
    def assess(row):
        return assess_candidate(row,args,core)
    while current and len(visited)<pages_limit and time.monotonic()<deadline and not stopped:
        if current in visited:
            finish="PAGINA_REPETIDA"; break
        visited.add(current)
        row={"tienda":"Amazon","consulta":query,"url":current,"pagina":len(visited),
             "metodo":mode,"encontrados":0}
        t=time.monotonic()
        checkpoint("catalogo",{"pagina":len(visited),"url":current,"metodo":mode})
        progress("inicio_catalogo",pagina=len(visited),metodo=mode)
        cards=[]; nxt=None; terminal="PAGINACION_NO_ACREDITADA"
        if mode=="HTTP":
            evidence={}
            response,err=core.get(session,current,diagnostic=evidence)
            row["diagnostico_acceso"]=evidence
            if err:
                row["resultado"]=err
                if stop(err,"catalogo",current,evidence):
                    pages.append(row); finish="RESTRICCION"; break
            elif not catalog_identity(current,response.url,query):
                row["resultado"]="IDENTIDAD_CATALOGO_DUDOSA"
            else:
                cards=core.parse_amazon_results(response.text,require_gpu=False)
                declared=set(re.findall(r'<div\b(?=[^>]*data-asin="([A-Z0-9]{10})")(?=[^>]*data-component-type="s-search-result")[^>]*>',response.text,re.I))
                row["tarjetas_declaradas"]=len(declared)
                row["extraccion_parcial"]=len(declared)!=len(cards)
                nxt,terminal=pagination(response.text,current,query)
                row["resultado"]="OK" if cards else "RESPUESTA_SIN_CATALOGO_VERIFICABLE"
            if not cards and browser_factory is not None and not stopped:
                # A non-restricted extraction failure may use ordinary browser.
                pages.append(row)
                progress("catalogo",pagina=len(visited),metodo=mode,resultado=row["resultado"])
                mode="VISUAL"
                visited.remove(current)
                continue
        else:
            browser=None
            try:
                browser=browser_factory()
                cards,nxt,terminal=browser.search_page(current,query)
                stats=getattr(browser,"last_page_stats",None)
                row["estadisticas_extraccion"]=stats
                row["extraccion_parcial"]=stats is None or bool(stats.get("truncated") or stats.get("read_errors"))
                cards=[core.card("Amazon",c["nombre"],c["url"],require_gpu=False,
                    id_producto=c["id_producto"],precio_indice_eur=c.get("precio_indice_eur"),
                    valoracion_indice=c.get("valoracion_indice"),opiniones_indice=c.get("opiniones_indice"),
                    fuente_descubrimiento="amazon_firefox_atspi") for c in cards]
                cards=[c for c in cards if c]
                row["resultado"]="OK" if cards else "VISUAL_SIN_FICHAS_IDENTIFICABLES"
            except Exception as e:
                code="BLOQUEADO_VISUAL_"+getattr(e,"code",type(e).__name__)
                row["resultado"]=code
                stop(code,"catalogo",current)
            finally:
                if browser is not None: browser.close_own_tab()
        row["encontrados"]=len(cards)
        row["duracion_segundos"]=round(time.monotonic()-t,3)
        row["paginacion"]=terminal
        row["extraida"]=bool(cards)
        pages.append(row)
        progress("catalogo",pagina=len(visited),metodo=mode,resultado=row["resultado"],productos=len(cards))
        if row.get("extraccion_parcial"):
            partial_pages.append(current)
        if stopped:
            finish="RESTRICCION"; break
        if not cards:
            finish="CATALOGO_NO_EXTRAIDO"; break
        ids=frozenset(c["id_producto"] for c in cards)
        if ids in seen_pages or not (ids-set(found)):
            row["extraida"]=False; finish="PAGINA_REPETIDA"; break
        seen_pages.add(ids)
        for c in cards:
            found.setdefault(c["id_producto"],c)
        checkpoint("catalogo")
        if terminal=="ULTIMA_PAGINA_ACREDITADA":
            finish=terminal; break
        current=valid_next(current,nxt,query)
        if not current:
            finish="PAGINACION_NO_ACREDITADA"; break
    else:
        if not resumed:
            finish="LIMITE_PAGINAS" if len(visited)>=pages_limit else "LIMITE_TIEMPO"
    def rank(c):
        return rank_candidate(c,query,args.presupuesto,core,args.debe_contener)
    pool=[]
    for c in found.values():
        preliminary=assess(dict(c))
        if preliminary["incumplimientos"]:
            excluded.append({"id_producto":c["id_producto"],"nombre":c["nombre"],
                "motivos":preliminary["incumplimientos"]})
        else:
            pool.append(c)
    pool.sort(key=rank)
    checkpoint("preseleccion")
    def http_detail(item):
        clone=dict(item)
        diagnostic={}
        response,err=core.get(session,item["url"],diagnostic=diagnostic)
        clone.update(diagnostico_acceso=diagnostic,consultado_utc=datetime.now(timezone.utc).isoformat(timespec="seconds"),
            metodo_detalle="http_publico_html")
        if err:
            clone.update(error_detalle=err,precio_eur=None,stock=None)
        else:
            clone.update(core.amazon_detail(response.text))
            from evidencia_tecnica import extract
            clone.update(extract(response.text,clone.get("nombre_ficha")))
            if not re.search(r"/(?:dp|gp/product)/"+re.escape(item["id_producto"])+r"(?:/|$)",urlsplit(response.url).path,re.I):
                clone.update(error_detalle="IDENTIDAD_DUDOSA",stock=None,precio_eur=None)
            try:
                age=(datetime.now(timezone.utc)-parsedate_to_datetime(response.headers["Date"])).total_seconds()
                if age>86400:
                    clone.update(error_detalle="RESPUESTA_HTTP_ANTIGUA",stock=None,precio_eur=None)
            except (KeyError,ValueError,TypeError):
                pass
        return assess(clone)
    previous_ids={x["id_producto"] for x in checked}
    for item in pool:
        if item["id_producto"] in previous_ids:
            continue
        if stopped or len(checked)>=details_limit or time.monotonic()>=deadline:
            break
        if sum(x["oferta_actual_verificada"] for x in checked)>=target:
            break
        t=time.monotonic()
        checkpoint("ficha",{"intento":len(checked)+1,"id_producto":item["id_producto"],"url":item["url"]})
        progress("inicio_ficha",intento=len(checked)+1,metodo=mode)
        if mode=="VISUAL":
            detail=assess(core.amazon_verificar_ficha_visual(item,args,factory=browser_factory))
        else:
            detail=http_detail(item)
            needs_visual=(detail.get("precio_eur") is None or detail.get("stock") is None or not detail.get("nombre_ficha"))
            progress("ficha_http",intento=len(checked)+1,datos_basicos_completos=not needs_visual,error=detail.get("error_detalle"))
            # The visual reader does not establish missing technical attributes.
            # Do not spend a second access on a readable offer solely for that reason.
            if not is_restriction(detail.get("error_detalle")) and needs_visual and not detail["incumplimientos"] and browser_factory is not None and time.monotonic()<deadline:
                checkpoint("ficha_visual",{"intento":len(checked)+1,"id_producto":item["id_producto"],"url":item["url"],"lectura_http":detail})
                detail=assess(core.amazon_verificar_ficha_visual(item,args,factory=browser_factory))
        detail["duracion_segundos"]=round(time.monotonic()-t,3)
        checked.append(detail)
        # Re-evaluate the shortlist after every new observation. Keep chronological
        # checked order for coverage and resume; rank a separate shortlist.
        from evidencia_tecnica import final_rank
        provisional=sorted(checked,key=lambda x:final_rank(x,args.presupuesto))
        progress("clasificacion_revisada",finalistas=[x["id_producto"] for x in provisional if x["oferta_actual_verificada"]][:target])
        progress("ficha",intento=len(checked),verificadas=sum(x["oferta_actual_verificada"] for x in checked),error=detail.get("error_detalle"))
        stop(detail.get("error_detalle"),"ficha",item["url"],detail.get("diagnostico_acceso"))
        checkpoint("ficha")
    checkpoint("informe")
    from evidencia_tecnica import final_rank
    verified=sorted((x for x in checked if x["oferta_actual_verificada"]),key=lambda x:final_rank(x,args.presupuesto))
    remaining=len(pool)-len(checked)
    reason=("RESTRICCION" if stopped else "OBJETIVO_ALCANZADO" if len(verified)>=target
        else "LIMITE_TIEMPO" if time.monotonic()>=deadline else
        "LIMITE_INTENTOS" if len(checked)>=details_limit and remaining else "CANDIDATOS_AGOTADOS")
    # Preserve the entire remaining pool, not just verified offers. An
    # access failure or an unvisited page is uncertainty, not incompatibility.
    inspected={x["id_producto"]:x for x in checked}
    pending=[]
    highlights=[]
    unvisited_highlights=0
    worst_verified=max((rank(x) for x in verified),default=None)
    max_verified_price=max((x["precio_eur"] for x in verified),default=None)
    for position,item in enumerate(pool,1):
        row=inspected.get(item["id_producto"])
        if row is not None and (row["oferta_actual_verificada"] or row["estado"]=="DESCARTADO"):
            continue
        pending_row={
            "id_producto":item["id_producto"],"nombre":item["nombre"],"url":item["url"],
            "tienda":"Amazon","estado":"CANDIDATO_PENDIENTE","posicion_preseleccion":position,
            "indicios_preseleccion":selection_evidence(item,query,args.debe_contener),
            "ficha_intentada":row is not None,"oferta_actual_verificada":False,
            "precio_indice_eur":item.get("precio_indice_eur"),
            "precio_eur":row.get("precio_eur") if row else None,
            "stock":row.get("stock") if row else None,
            "motivo_revision":(row.get("error_detalle") or "DATOS_INSUFICIENTES") if row else reason,
            "pendientes":row.get("pendientes",[]) if row else ["FICHA_NO_CONSULTADA"],
        }
        pending.append(pending_row)
        p=item.get("precio_indice_eur")
        # Show every attempted but unresolved finalist, plus up to target
        # unvisited alternatives in rank order. Keep all other rows in JSON.
        competitive=(len(verified)<target or worst_verified is None or rank(item)<worst_verified
                     or (p is not None and max_verified_price is not None and p<max_verified_price))
        if row is not None or (competitive and unvisited_highlights<target):
            highlights.append(pending_row)
            if row is None:
                unvisited_highlights+=1
    catalog_complete=finish=="ULTIMA_PAGINA_ACREDITADA" and not partial_pages
    completeness=catalog_complete and len(verified)>=target and not stopped
    coverage={"paginas_extraidas":sum(bool(x.get("extraida")) for x in pages),
        "paginas_intentadas":len(visited),"limite_paginas":pages_limit,"fin_catalogo":finish,
        "catalogo_completo_acreditado":catalog_complete,
        "paginas_extraccion_parcial":len(partial_pages),
        "productos_unicos":len(found),"descartados_listado":len(excluded),"motivos_descartes":excluded,
        "candidatos_preseleccionados":len(pool),"fichas_intentadas":len(checked),
        "fichas_leidas":sum(bool(x.get("nombre_ficha")) and not x.get("error_detalle") for x in checked),
        "fichas_no_consultadas_compatibles_o_dudosas":remaining,
        "objetivo_finalistas":target,"finalistas_verificados":len(verified),
        "pendientes_revision_total":len(pending),"pendientes_destacados":len(highlights),
        "pendientes_no_destacados":len(pending)-len(highlights),
        "fin_verificacion":reason,"comparacion_completa":completeness,
        "reanudacion_catalogo":resumed,
        "orden_preseleccion":"tipo de producto, contradicciones, presupuesto orientativo, requisitos diferenciadores y coincidencias, precio y valoraciones; indicios del listado, no certificación"}
    from evidencia_tecnica import review_tasks
    technical_tasks=review_tasks(sorted(checked,key=lambda x:final_rank(x,args.presupuesto)),target)
    from historial_web import incorporar
    history=incorporar(checked,verificar=getattr(args,"consultar_historico_web",False),max_comprobaciones=2)
    return {"fecha_utc":now,"fecha_revision_utc":revision_utc,"duracion_segundos":round(time.monotonic()-started,3),
        "entorno":"Debian labgestor","presupuesto_total_eur":args.presupuesto,"destino":args.destino,
        "perfil":"general","producto":query,"consultas":[query],"requisitos":list(args.debe_contener),"candidatos_en_listados":len(found),
        "fichas_directas_comprobadas":len(checked),"comprables_verificados":sum(x["estado"]=="COMPRABLE_VERIFICADO" for x in checked),
        "candidatos_pendientes":sum(x["estado"]=="CANDIDATO_PENDIENTE" for x in checked),
        "descartados":len(excluded)+sum(x["estado"]=="DESCARTADO" for x in checked),
        "cobertura_comparacion":coverage,"cobertura_tiendas":pages,"ofertas":checked,
        "ofertas_actuales_verificadas":verified,
        "candidatos_pendientes_revision":pending,"pendientes_destacados":highlights,
        "contraste_tecnico_pendiente":technical_tasks,
        "historico":history,
        "diagnostico_amazon":{"restricciones_observadas":restrictions,"bloqueo_general_no_demostrado":True,"fichas_seleccionadas_sin_consultar":remaining},
        "limitaciones":"La cobertura corresponde al listado de la consulta, no a todo Amazon; precio y existencias pueden variar. Envío al destino y garantía no inferidos."}
