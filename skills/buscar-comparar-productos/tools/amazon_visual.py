"""Lectura visual acotada de Amazon por AT-SPI, sin portapapeles ni credenciales.
No incluye compras ni grabaciones BrowserLearn. Solo Firefox propio del usuario.
"""
from __future__ import annotations
from datetime import datetime, timezone
import os
import re
import subprocess
import time
from urllib.parse import urlsplit, parse_qsl

ASIN = re.compile(r"/(?:gp/product|dp)/([A-Z0-9]{10})(?:[/?]|$)", re.I)
EURO = re.compile(r"(?<!\d)((?:\d{1,3}(?:\.\d{3})+|\d+),\d{2})\s*€")
import sys
from pathlib import Path
_shared = Path(__file__).resolve().parents[2] / "acceso_webs" / "tools"
if str(_shared) not in sys.path:
    sys.path.insert(0, str(_shared))
from detector_desafios import challenge_title, challenge_url

def firefox_command(url):
    """Use the ESR profile explicitly; do not change Firefox preferences."""
    return ["firefox-esr", "-P", os.environ.get("LAB_FIREFOX_PROFILE", "default-esr"), "--new-tab", url]

def _euro(value):
    m = EURO.search(value or "")
    return float(m.group(1).replace(".", "").replace(",", ".")) if m else None

def match_product(requested, observed):
    """No confundir productos de otras diagonales o referencias."""
    a = re.findall(r"[a-z0-9]+", requested.lower())
    b = (observed or "").lower()
    size=re.search(r"(?<![a-z0-9])(?:43|50|55|65|75|85|98)(?![a-z0-9])",requested.lower())
    if size and not re.search(r"(?<![a-z0-9])"+size.group(0)+r"(?![a-z0-9])",b):
        return False
    codes = [x for x in a if re.search(r"\d", x) and len(x) >= 4]
    if codes:
        return all(x in re.findall(r"[a-z0-9]+", b) for x in codes)
    terms = [x for x in a if len(x) > 2 and x not in {"para","con","televisor","smart","pulgadas","mini","led"}]
    return bool(terms) and sum(x in b for x in terms) >= max(1, len(terms) - 1)

def search_candidate(text, title, url):
    """Un precio de listado nunca equivale a precio verificado de ficha."""
    if not match_product(title, text) or not ASIN.search(url or "") or urlsplit(url).hostname not in ("www.amazon.es","amazon.es"):
        return None
    m = re.search(r"(?:precio, p[aá]gina del producto|producto)\s+([\d.,]+\s*€)", text, re.I)
    price = _euro(m.group(1)) if m else None
    return {"url":"https://www.amazon.es/dp/"+ASIN.search(url).group(1).upper(), "nombre":title, "precio_indice_eur":price,
            "fuente_descubrimiento":"amazon_firefox_atspi",
            "id_producto":ASIN.search(url).group(1).upper()}

def offer_from_text(text, seller=None):
    """Solo un bloque de oferta del artículo exacto; no recomendaciones."""
    t = re.sub(r"\s+", " ", text or "")
    p = _euro(t)
    if p is None:
        return None
    return {"precio_eur":p, "vendedor":seller,
            "stock":None, "envio_a_destino_verificado":False,
            "garantia_verificada":False, "origen_precio":"opcion_compra_amazon_atspi"}

class VisualError(Exception):
    def __init__(self, code):
        self.code = code
        super().__init__(code)

def _walk(root, limit=8500, stats=None):
    stack=[root]
    count=0
    while stack and count<limit:
        node=stack.pop()
        count+=1
        yield node
        try:
            total=node.get_child_count()
            children=min(total,180)
            if stats is not None and total>children:
                stats["truncated"]=True
            stack.extend(node.get_child_at_index(i) for i in range(children-1,-1,-1))
        except Exception:
            if stats is not None:
                stats["read_errors"]=stats.get("read_errors",0)+1
            continue
    if stats is not None and stack:
        stats["truncated"]=True

class AmazonVisual:
    """Abre una pestaña temporal; valida URL y PID antes de leer AT-SPI."""
    def __init__(self, timeout=60):
        import gi
        gi.require_version("Atspi","2.0")
        from gi.repository import Atspi
        self.atspi=Atspi
        self.timeout=timeout
        self.initial_tabs=None
        self.requested=None
        self.launch_process=None
        self.opened_tab=None
        self.initial_tab_ids=set()

    def _current(self):
        env=dict(os.environ)
        env.setdefault("DISPLAY",":0")
        env.setdefault("XAUTHORITY",os.path.expanduser("~/.Xauthority"))
        try:
            active=subprocess.check_output(["xprop","-root","_NET_ACTIVE_WINDOW"],env=env,timeout=3,text=True)
            wid=re.search(r"0x[0-9a-f]+",active)
            if not wid or wid.group(0)=="0x0":
                raise VisualError("SIN_VENTANA_ACTIVA")
            props=subprocess.check_output(["xprop","-id",wid.group(0),"WM_CLASS","_NET_WM_PID"],env=env,timeout=3,text=True)
            pid=re.search(r"_NET_WM_PID.*?=\s*(\d+)",props)
            if not pid or "firefox" not in props.lower():
                raise VisualError("VENTANA_NO_ES_FIREFOX")
            num=int(pid.group(1))
            if os.stat("/proc/"+str(num)).st_uid!=os.getuid():
                raise VisualError("FIREFOX_NO_AUTORIZADO")
            d=self.atspi.get_desktop(0)
            for i in range(d.get_child_count()):
                app=d.get_child_at_index(i)
                if app.get_name()=="Firefox" and app.get_process_id()==num:
                    return app.get_child_at_index(0)
        except VisualError:
            raise
        except Exception as e:
            raise VisualError("VENTANA_NO_VERIFICABLE") from e
        raise VisualError("FIREFOX_ATSPI_NO_DISPONIBLE")

    def _url(self, frame):
        for node in _walk(frame,1000):
            try:
                if node.get_role_name()=="combo box":
                    label=(node.get_name() or "").lower()
                    if "address" in label or "direcci" in label:
                        s=self.atspi.Text.get_text(node,0,-1).strip()
                        if not s.startswith("http"):
                            s="https://"+s
                        return s
            except Exception:
                pass
        raise VisualError("URL_ATSPI_NO_DISPONIBLE")

    def _document(self, frame):
        for node in _walk_frame(frame):
            try:
                if node.get_role_name()=="document web" and node.get_state_set().contains(self.atspi.StateType.SHOWING):
                    title = re.sub(r"^Amazon(?:\.es)?\s*[:\-]?\s+", "", node.get_name() or "", flags=re.I)
                    if challenge_title(title):
                        raise VisualError("DESAFIO_INTERACTIVO")
                    return node
            except VisualError:
                raise
            except Exception:
                pass
        raise VisualError("DOCUMENTO_NO_VISIBLE")

    def _checked_document(self):
        frame=self._current()
        current=self._url(frame)
        if challenge_url(current):
            raise VisualError("DESAFIO_INTERACTIVO")
        if not self.requested or not self._same_url(current,self.requested):
            raise VisualError("URL_CAMBIO_DURANTE_LECTURA")
        return self._document(frame)

    def _tabs(self, frame):
        for node in _walk(frame,300):
            try:
                if node.get_role_name()=="page tab list":
                    return node
            except Exception:
                pass
        return None

    def _selected_tab(self, tabs):
        if tabs:
            for i in range(tabs.get_child_count()):
                tab=tabs.get_child_at_index(i)
                if tab.get_role_name()=="page tab" and tab.get_state_set().contains(self.atspi.StateType.SELECTED):
                    return tab
        return None

    def open(self, url):
        domain=urlsplit(url).hostname
        if domain not in ("www.amazon.es","amazon.es") or urlsplit(url).scheme!="https":
            raise VisualError("DOMINIO_NO_AUTORIZADO")
        self.requested=url
        try:
            frame=self._current()
            tabs=self._tabs(frame)
            self.initial_tabs=tabs.get_child_count() if tabs else None
            self.initial_tab_ids={tabs.get_child_at_index(i).path for i in range(self.initial_tabs or 0)}
        except VisualError:
            self.initial_tabs=None
        self.launch_process=subprocess.Popen(firefox_command(url),stdin=subprocess.DEVNULL,
                         stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,start_new_session=True,
                         env={**os.environ,"DISPLAY":os.getenv("DISPLAY") or ":0",
                              "XAUTHORITY":os.getenv("XAUTHORITY") or os.path.expanduser("~/.Xauthority")})
        until=time.monotonic()+self.timeout
        last="NAVEGACION_NO_CONFIRMADA"
        while time.monotonic()<until:
            time.sleep(.7)
            try:
                frame=self._current()
                target=self._url(frame)
                if challenge_url(target):
                    raise VisualError("DESAFIO_INTERACTIVO")
                if not self._same_url(target,url):
                    last="URL_DISTINTA"
                    continue
                tab=self._selected_tab(self._tabs(frame))
                if tab and tab.path not in self.initial_tab_ids and (self.initial_tabs is not None or frame.get_process_id()==self.launch_process.pid):
                    self.opened_tab=(frame.get_process_id(),tab.path)
                doc=self._document(frame)
                if doc.get_child_count() > 0:
                    return frame,doc
            except VisualError as e:
                if e.code in ("DESAFIO_INTERACTIVO","DOMINIO_NO_AUTORIZADO"):
                    raise
                last=e.code
        raise VisualError(last)

    @staticmethod
    def _same_url(actual,requested):
        a,b=urlsplit(actual),urlsplit(requested)
        if a.hostname!=b.hostname or a.scheme!="https":
            return False
        x,y=ASIN.search(a.path),ASIN.search(b.path)
        if x or y:
            return bool(x and y and x.group(1).upper()==y.group(1).upper())
        return (a.path.rstrip("/")==b.path.rstrip("/") and
                sorted(parse_qsl(a.query))==sorted(parse_qsl(b.query)))

    def close_own_tab(self):
        try:
            frame=self._current()
            if not self._same_url(self._url(frame),self.requested):
                return False
            tabs=self._tabs(frame)
            tab=self._selected_tab(tabs)
            if not tab or self.opened_tab!=(frame.get_process_id(),tab.path):
                return False
            for i in range(tabs.get_child_count()):
                tab=tabs.get_child_at_index(i)
                if tab.get_role_name()=="page tab" and tab.get_state_set().contains(self.atspi.StateType.SELECTED):
                    for j in range(tab.get_child_count()):
                        button=tab.get_child_at_index(j)
                        if button.get_name() in ("Close tab","Cerrar pestaña"):
                            return bool(button.do_action(0))
        except Exception:
            pass
        return False

    def search(self, query):
        from urllib.parse import urlencode
        _,doc=self.open("https://www.amazon.es/s?"+urlencode({"k":query}))
        # Reutilizar la primera lectura que produce tarjetas válidas.
        # No recorrer dos veces el mismo árbol remoto para comprobar carga.
        for attempt in range(12):
            results=self._search_document(doc,query)
            if results:
                self._checked_document()
                return results
            if attempt < 11:
                time.sleep(.8)
                doc=self._checked_document()
        return []

    def search_page(self, url, query):
        from amazon_comparar import valid_next
        _, doc=self.open(url)
        unresolved=None
        for attempt in range(12):
            meta={"links":set(),"end":False,"truncated":False,"read_errors":0}
            results=self._search_document(doc,query,meta)
            self.last_page_stats={"truncated":meta["truncated"],"read_errors":meta["read_errors"]}
            if results:
                self._checked_document()
                if len(meta["links"])==1 and not meta["end"]:
                    nxt=valid_next(url,next(iter(meta["links"])),query)
                    if nxt:
                        return results,nxt,"SIGUIENTE"
                if meta["end"] and not meta["links"]:
                    return results,None,"ULTIMA_PAGINA_ACREDITADA"
                if unresolved is not None or attempt==11:
                    return results,None,"PAGINACION_NO_ACREDITADA"
                unresolved=(results,self.last_page_stats)
            elif unresolved is not None:
                results,self.last_page_stats=unresolved
                return results,None,"PAGINACION_NO_ACREDITADA"
            if attempt<11:
                time.sleep(.8)
                doc=self._checked_document()
        return [],None,"PAGINACION_NO_ACREDITADA"

    def _search_document(self, doc, query, pagination=None):
        results=[]
        seen=set()
        for item in _walk(doc,stats=pagination):
            try:
                role=item.get_role_name()
                if pagination is not None and role in ("link","button"):
                    label=(item.get_name() or "").strip().casefold()
                    if re.match(r"^(?:siguiente|página siguiente|ir a la página siguiente|next(?: page)?)(?:$|[ ,:])",label):
                        link=item.get_hyperlink() if role=="link" else None
                        href=link.get_uri(0) if link else None
                        if href:
                            pagination["links"].add(href)
                        elif (not item.get_state_set().contains(self.atspi.StateType.ENABLED)
                            and any(re.search(r"paginaci[oó]n|pagination",a.get_name() or "",re.I) for a in _ancestors(item))):
                            pagination["end"]=True
                if role!="list item":
                    continue
                name=(item.get_name() or "")[:1250]
                if pagination is None and not match_product(query,name):
                    continue
                title=None
                url=None
                for ch in _walk(item,95):
                    if ch.get_role_name()=="heading":
                        title=ch.get_name() or ""
                    if ch.get_role_name()=="link":
                        h=ch.get_hyperlink()
                        if h:
                            candidate=h.get_uri(0)
                            if candidate and ASIN.search(urlsplit(candidate).path) and urlsplit(candidate).hostname in ("www.amazon.es","amazon.es"):
                                url=candidate
                    if title and url:
                        break
                c=search_candidate(name,title or name,url) if title or pagination is None else None
                if c and c["id_producto"] not in seen:
                    seen.add(c["id_producto"])
                    results.append(c)
            except Exception:
                continue
        return results

    def detail(self, url, title):
        _,doc=self.open(url)
        for _ in range(12):
            observed=doc.get_name() or ""
            if match_product(title,observed):break
            time.sleep(.8)
            doc=self._checked_document()
        else:raise VisualError("MODELO_NO_COINCIDE")
        result={"nombre_ficha":observed,"precio_eur":None,"stock":None,
                "envio_a_destino_verificado":False,"garantia_verificada":False,
                "metodo_detalle":"amazon_firefox_atspi","error_detalle":"SIN_OFERTA_PRINCIPAL"}
        for _ in range(12):
            buybox=_buybox_from_doc(doc,self.atspi,observed)
            if buybox:
                self._checked_document()
                result.update(buybox)
                result["error_detalle"]=None
                return result
            time.sleep(.6)
            doc=self._checked_document()
        # Solo botón 'Ver todas las opciones de compra': no se añade a la cesta.
        for node in _walk(doc):
            try:
                if node.get_role_name()=="link" and (node.get_name() or "")=="Ver todas las opciones de compra":
                    if node.get_n_actions():
                        node.do_action(0)
                        time.sleep(.8)
                    break
            except Exception:
                pass
        # El cuadro lateral de opciones prevalece sobre precios de recomendaciones.
        doc=self._checked_document()
        for node in _walk(doc):
            try:
                if node.get_role_name()=="dialog":
                    lines=[(n.get_role_name(),(n.get_name() or "")[:300]) for n in _walk(node,400)]
                    joined=" ".join(v for _,v in lines)
                    if "opciones" not in joined.lower():
                        continue
                    # Do not treat the first amount in a multi-offer dialog as the product price.
                    amounts=set()
                    sellers=set()
                    for i,(role,label) in enumerate(lines):
                        clean=label.strip()
                        if role in ("static","text","section") and EURO.fullmatch(clean):
                            amounts.update(_price_values(clean))
                        if clean.lower() in ("vendedor","vendido por") and i+1<len(lines):
                            value=lines[i+1][1].strip()
                            if value and not _euro(value):
                                sellers.add(value)
                    if len(amounts)==1 and len(sellers)==1 and re.search(r"\bnuevo\b",joined,re.I):
                        result.update(offer_from_text(f"{next(iter(amounts)):.2f}".replace(".",",")+" €",next(iter(sellers))))
                        result["error_detalle"]=None
                        return result
            except Exception:
                pass
        buybox=_buybox_from_doc(doc,self.atspi,observed)
        if buybox:
            result.update(buybox)
            result["error_detalle"]=None
        return result


def _walk_frame(root):
    queue=[(root,0)]
    n=0
    while queue and n<500:
        node,depth=queue.pop(0)
        n+=1
        yield node
        if depth>=6 or node.get_role_name()=="document web":
            continue
        try:
            for i in range(min(node.get_child_count(),60)):
                queue.append((node.get_child_at_index(i),depth+1))
        except Exception:
            continue


def _node_text(node, atspi):
    """Accessible text only, not copied page contents."""
    try:
        if node.get_character_count():
            return atspi.Text.get_text(node,0,-1).replace("\ufffc","").strip()
    except Exception:
        pass
    return (node.get_name() or "").replace("\ufffc","").strip()

def _option_key(text):
    # Normalize units and spelling without a product-category whitelist.
    import unicodedata
    t=unicodedata.normalize("NFKC",text).casefold().replace("″",'"')
    t=re.sub(r'(?<=\d)\s*(?:pulgadas|")', ' in ', t)
    t=re.sub(r'(?<=\d)\s+(?=[a-z])', '', t)
    return " ".join(re.findall(r"\w+",t))

def _variant_matches(label,title):
    key=_option_key(label)
    return bool(key) and (" "+key+" ") in (" "+_option_key(title)+" ")

def _ancestors(node, limit=9):
    for _ in range(limit):
        try:
            node=node.get_parent()
        except Exception:
            return
        if node is None:
            return
        yield node

def _price_values(text):
    return {float(m.group(1).replace(".","").replace(",",".")) for m in EURO.finditer(text or "")}

def _seller_from_heading(node,atspi):
    try:
        parent=node.get_parent()
        for child in _walk(parent,35):
            if child is node or child.get_role_name() not in ("section","link"):
                continue
            value=_node_text(child,atspi)
            if (1<=len(value)<=80 and "\n" not in value and not re.search(
                r"remitente|vendedor|vendido por|envío|devoluciones|€|en stock",value,re.I)
                and child.get_child_count()==0):
                return value
    except Exception:
        pass
    return None

def _buybox_from_doc(doc, atspi, title):
    """Generic selected variant / primary purchase form; ambiguity fails closed."""
    variants=set()
    variant_stock=False
    primary=set()
    primary_stock=False
    seller=None
    seen_forms=set()
    for node in _walk(doc,11000):
        try:
            role=node.get_role_name()
            if role not in ("radio button","heading","panel"):
                continue
            if role=="radio button" and not node.get_state_set().contains(atspi.StateType.CHECKED):
                continue
            name=(node.get_name() or "").strip()
            if role=="radio button":
                m=EURO.search(name)
                if m and _variant_matches(name[:m.start()].strip(),title) and any(
                    a.get_role_name() in ("panel","section","group") and re.search(r"selecciona|selección de|elige",a.get_name() or "",re.I) for a in _ancestors(node)):
                    if re.search(r"desde|precio anterior|precio de lista|usado|reacondicionado|/mes|cuota",name,re.I):
                        continue
                    values=_price_values(name)
                    if len(values)==1:
                        variants.update(values)
                        variant_stock |= bool(re.search(r"\ben stock\b",name,re.I))
                    elif values:
                        return None
            if role=="heading" and name in ("Remitente / Vendedor","Vendido por"):
                seller=_seller_from_heading(node,atspi) or seller
            if role=="panel" and name.startswith("Información del vendedor, el envío y las opciones de compra"):
                for form in _ancestors(node):
                    if form.get_role_name()!="form":
                        continue
                    # AT-SPI wrappers can differ by identity; only accept a single anchored form.
                    if id(form) in seen_forms:
                        break
                    seen_forms.add(id(form))
                    children=list(_walk(form,1800))
                    if not any(n.get_role_name()=="button" and (n.get_name() or "").strip() in
                               ("Añadir a la cesta","Comprar ya","Comprar ahora") for n in children):
                        break
                    for part in children:
                        if part.get_role_name() not in ("section","static","text") or part.get_child_count():
                            continue
                        label=_node_text(part,atspi)
                        if EURO.fullmatch(label):
                            primary.update(_price_values(label))
                        elif re.fullmatch(r"En stock",label,re.I):
                            primary_stock=True
                    break
        except Exception:
            continue
    # The document can contain unrelated recommendations, crossed-out prices and other variants.
    # Only an unambiguous price from the two verified sources is eligible.
    if len(primary)>1 or len(variants)>1 or (primary and variants and primary!=variants):
        return None
    values=primary or variants
    if not values:
        return None
    return {"precio_eur":next(iter(values)),"vendedor":seller,
            "stock":True if primary_stock or variant_stock else None,
            "envio_a_destino_verificado":False,"garantia_verificada":False,
            "origen_precio":"amazon_formulario_compra_atspi" if primary else "amazon_variante_marcada_atspi"}
