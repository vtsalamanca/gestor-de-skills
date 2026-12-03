"""Evidence scoped to the exact product; no network, credentials or paid APIs."""
from html.parser import HTMLParser
from urllib.parse import urlsplit
import json
import re
from datetime import datetime

class _Technical(HTMLParser):
    # Known main PDP containers only. Never accept recommendations/reviews.
    scopes={"feature-bullets","productoverview_feature_div","productDetails_techSpec_section_1",
            "productDetails_techSpec_section_2","productDetails_detailBullets_sections1",
            "detailBullets_feature_div","pdp-specifications","pdp-description"}
    void={"area","base","br","col","embed","hr","img","input","link","meta","param","source","track","wbr"}
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack=[];self.lines=[];self.active=[];self.scripts=[];self.script=None
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        ident=a.get("id","")
        bad=bool(re.search(r"recommend|related|carousel|sponsored|review|similar|cross.sell",ident+" "+a.get("class",""),re.I))
        parent=self.stack[-1] if self.stack else ("",False,False)
        blocked=parent[2] or bad or "hidden" in a or a.get("aria-hidden")=="true" or bool(re.search(r"display\s*:\s*none|visibility\s*:\s*hidden",a.get("style",""),re.I))
        scope=(parent[1] or ident in self.scopes) and not blocked
        if tag in self.void:return
        self.stack.append((tag,scope,blocked or tag in {"script","style","template","noscript"}))
        if tag=="script" and a.get("type")=="application/ld+json" and not blocked:self.script=[]
        if scope and tag in {"li","tr","p","dt","dd"}:self.active.append((len(self.stack),[]))
    def handle_endtag(self,tag):
        if tag=="script" and self.script is not None:
            self.scripts.append("".join(self.script));self.script=None
        i=next((i for i in range(len(self.stack)-1,-1,-1) if self.stack[i][0]==tag),None)
        if i is None:return
        while self.active and self.active[-1][0]>i:
            _,buf=self.active.pop()
            line=" ".join(" ".join(buf).split())
            if 2<len(line)<=1500:self.lines.append(line)
        del self.stack[i:]
    def handle_data(self,data):
        if self.script is not None and sum(map(len,self.script))<200000:self.script.append(data)
        if self.stack and not self.stack[-1][2]:
            for _,buf in self.active:
                if len(buf)<200:buf.append(data)

def extract(html,title):
    """JSON-LD Product must have exactly the selected title; never merge variants."""
    p=_Technical();p.feed(html)
    norm=lambda x:" ".join(str(x or "").casefold().split())
    products=[]
    for script in p.scripts:
        try:obj=json.loads(script)
        except (ValueError,TypeError):continue
        queue=obj if isinstance(obj,list) else [obj]
        for x in queue:
            if isinstance(x,dict) and x.get("@type")=="BuyAction":x=x.get("object")
            if isinstance(x,dict) and x.get("@type")=="Product" and norm(title) and norm(x.get("name"))==norm(title):
                products.append(x)
    lines=list(p.lines)
    identity={}
    if len(products)==1:
        x=products[0]
        for key in ("sku","mpn","gtin","gtin13","gtin14","model","brand"):
            v=x.get(key)
            if isinstance(v,dict):v=v.get("name")
            if isinstance(v,(str,int)) and str(v).strip():identity[key]=str(v)
        props=x.get("additionalProperty",[])
        if isinstance(props,dict):props=[props]
        if isinstance(props,list):
            for prop in props:
                if isinstance(prop,dict) and isinstance(prop.get("name"),str) and isinstance(prop.get("value"),(str,int,float)):
                    lines.append(prop["name"]+": "+str(prop["value"]))
        if isinstance(x.get("description"),str):
            lines.append(re.sub(r"<[^>]*>"," ",x["description"])[:1500])
    # Explicit labels from the main technical table are useful search clues;
    # generic model labels alone are NOT proof of a unique identity.
    labels={"fabricante":"brand","marca":"brand","brand":"brand","manufacturer":"brand",
            "numero de modelo del producto":"model","model number":"model","modelo":"model",
            "referencia del fabricante":"mpn","mpn":"mpn","ean":"gtin13","asin":"asin"}
    import unicodedata
    candidates={}
    for line in lines:
        clean="".join(ch for ch in line if unicodedata.category(ch)!="Cf")
        key,sep,value=clean.partition(":")
        if not sep:continue
        key="".join(ch for ch in unicodedata.normalize("NFKD",key.casefold()) if not unicodedata.combining(ch)).strip()
        field=labels.get(key)
        if field and 0<len(value.strip())<=120:
            candidates.setdefault(field,set()).add(value.strip())
    for field,values in candidates.items():
        if len(values)==1 and field not in identity:identity[field]=next(iter(values))
    return {"caracteristicas_ficha":list(dict.fromkeys(lines))[:60],"identidad_tecnica":identity}

def review_tasks(rows,limit=5):
    """Tasks for the agent to research, not a claim that research occurred."""
    tasks=[]
    for row in rows:
        technical=[v for v in row.get("pendientes",[]) if v.startswith(("REQUISITO_NO_VERIFICADO","NUMERO_PUERTOS","COINCIDENCIA_BUSQUEDA","COMPATIBILIDAD")) or v in {"RAM","SSD","HZ","TECLADO_ES"}]
        if row.get("error_detalle") and not technical:technical=["COMPATIBILIDAD"]
        if not technical or row.get("estado")=="DESCARTADO":continue
        technical=[v.split(":",1)[1] if v.startswith("REQUISITO_NO_VERIFICADO:") else v for v in technical]
        tasks.append({"url_tienda":row["url"],"nombre":row.get("nombre_ficha") or row["nombre"],
            "identidad_tecnica":row.get("identidad_tecnica",{}),"atributos_pendientes":technical,
            "estado":"CONTRASTE_EXTERNO_PENDIENTE"})
        if len(tasks)>=limit:break
    return tasks

def reconcile(required,observations,identity):
    """Pure evidence reconciliation. Source identity/type must be checked by the
    reviewing agent; this function validates the record, not remote authenticity.
    Exact identifiers include variant; evidence is attribute-specific.
    Never modify a merchant price, availability, shipping or warranty here.
    """
    allowed={"tienda","fabricante","manual_oficial","distribuidor_especializado","analisis_independiente","indicio_secundario"}
    exact=str(identity or "").strip().casefold()
    out={}
    for attr in required:
        accepted=[]
        for x in observations:
            if not isinstance(x,dict):continue
            u=urlsplit(str(x.get("url","")))
            if (not exact or str(x.get("identidad","")).strip().casefold()!=exact or x.get("atributo")!=attr
                or x.get("tipo") not in allowed or u.scheme!="https" or not u.hostname or u.username or u.password
                or x.get("resultado") not in ("cumple","incumple") or not str(x.get("evidencia","")).strip()):continue
            try:datetime.fromisoformat(x["consultado_utc"])
            except (ValueError,TypeError,KeyError):continue
            entry={k:x[k] for k in ("url","identidad","atributo","tipo","resultado","evidencia","consultado_utc")}
            if x.get("origen_independiente"):entry["origen_independiente"]=str(x["origen_independiente"])
            accepted.append(entry)
        verdicts={x["resultado"] for x in accepted}
        strong=any(x["tipo"] in {"tienda","fabricante","manual_oficial"} for x in accepted)
        secondary=[x for x in accepted if x["tipo"] in {"distribuidor_especializado","analisis_independiente"} and x.get("origen_independiente")]
        corroborated=(len({x["origen_independiente"] for x in secondary})>=2 and len({urlsplit(x["url"]).hostname for x in secondary})>=2)
        state=("CONFLICTO" if len(verdicts)>1 else next(iter(verdicts)).upper() if strong and verdicts
               else "CORROBORADO_SECUNDARIO_"+next(iter(verdicts)).upper() if corroborated and verdicts else "PENDIENTE")
        out[attr]={"estado":state,"fuentes":accepted}
    return out

def opinion_score(row):
    """Conservative rating signal; no review count means no reliable advantage."""
    try:
        rating=float(row.get("valoracion_indice") or 0)
        count=int(row.get("opiniones_indice") or 0)
    except (ValueError,TypeError,OverflowError):return 0.0
    if not (0<rating<=5 and count>0):return 0.0
    return round((rating*count+3.5*30)/(count+30),4)

def final_rank(row,budget):
    """Actual evidence first, then price bands, ratings with sample size, price.
    A brand name alone is not evidence of quality or compatibility.
    """
    price=row.get("precio_eur")
    width=max(1.0,float(budget)*.05)
    return (row.get("estado")=="DESCARTADO",not row.get("oferta_actual_verificada",False),
            len([x for x in row.get("pendientes",[]) if x not in ("ENVIO_DESTINO_Y_COSTE_TOTAL","GARANTIA")]),
            price is None,int(price/width) if price is not None else float("inf"),
            -opinion_score(row),price if price is not None else float("inf"),row.get("url",""))

def revise_report(report,records):
    """Reorder after human/agent source inspection. Preserve original commercial
    facts and statuses. Never infer freshness or authenticity from a JSON input.
    records are keyed by exact merchant URL, with confirmed identity mapping and
    per-attribute evidence. Output is a review, not a new merchant query.
    """
    from copy import deepcopy
    out=deepcopy(report)
    reviewed=[]
    tasks={x["url_tienda"]:x for x in report.get("contraste_tecnico_pendiente",[])}
    by_url={x["url"]:x for x in report.get("candidatos_pendientes_revision",[])}
    by_url.update({x["url"]:x for x in report.get("ofertas",[])})
    for record in records:
        if not isinstance(record,dict):continue
        url=record.get("url_tienda")
        if url not in by_url and url not in tasks:continue
        row=by_url.get(url,{})
        ident=str(record.get("identidad","")).strip()
        basis=str(record.get("base_identidad","")).strip()
        if not ident or not basis or record.get("identidad_comprobada") is not True:continue
        required=record.get("atributos",[])
        if not isinstance(required,list) or not all(isinstance(x,str) and x for x in required):continue
        original=tasks.get(url,{}).get("atributos_pendientes",[])
        attrs=list(dict.fromkeys(original+required))
        if not attrs:continue
        findings=reconcile(attrs,record.get("fuentes",[]),ident)
        states=[v["estado"] for v in findings.values()]
        status=("CONFLICTO" if "CONFLICTO" in states or (row.get("oferta_actual_verificada") and "INCUMPLE" in states)
                else "INCUMPLE" if "INCUMPLE" in states
                else "CUMPLE_ATRIBUTOS_REVISADOS" if all(x=="CUMPLE" for x in states)
                else "CORROBORADO_SECUNDARIO" if all(x in {"CUMPLE","CORROBORADO_SECUNDARIO_CUMPLE"} for x in states)
                else "PENDIENTE")
        # A manufacturer's evidence never replaces merchant offer evidence.
        reviewed.append({"url_tienda":url,"identidad":ident,"base_identidad":basis,
            "estado_tecnico":status,"atributos":findings,
            "precio_tienda_observado":row.get("precio_eur"),"stock_tienda_observado":row.get("stock"),
            "consulta_tienda_utc":row.get("consultado_utc"),
            "oferta_original_verificada":bool(row.get("oferta_actual_verificada")),
            "requiere_validacion_final":True})
    reviewed.sort(key=lambda x:({"CUMPLE_ATRIBUTOS_REVISADOS":0,"CORROBORADO_SECUNDARIO":1,"PENDIENTE":2,"CONFLICTO":3,"INCUMPLE":4}[x["estado_tecnico"]],
        x["precio_tienda_observado"] is None,x["precio_tienda_observado"] if x["precio_tienda_observado"] is not None else float("inf"),x["url_tienda"]))
    out["revision_tecnica_externa"]=reviewed
    out["aviso_revision_tecnica"]="Evidencia aportada por el revisor, no consulta autónoma. Conservar precio/stock originales; reevaluar vigencia, identidad, requisitos completos y contradicciones antes de recomendar."
    return out

if __name__=="__main__":
    import argparse
    from pathlib import Path
    p=argparse.ArgumentParser(description="Reconciliar evidencia externa de finalistas; no hace peticiones de red")
    p.add_argument("--informe",required=True)
    p.add_argument("--evidencias",required=True)
    p.add_argument("--salida",required=True)
    a=p.parse_args()
    source=Path(a.informe).resolve();dest=Path(a.salida).resolve()
    if source==dest or dest==Path(a.evidencias).resolve():p.error("La revisión no puede sobrescribir entradas")
    report=json.loads(source.read_text());evidence=json.loads(Path(a.evidencias).read_text())
    dest.write_text(json.dumps(revise_report(report,evidence),ensure_ascii=False,indent=2)+"\n")
