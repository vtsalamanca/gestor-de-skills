"""Read-only retrieval of cross-project evidence; never infers permissions or live availability."""
import argparse
import json
import re
import unicodedata
from contexto_operativo import snapshot
from knowledge_status import pending

GROUPS=(
    ("escribir","escritura","introducir","introduccion","rellenar","texto","textos","redactar","redaccion","pegado"),
    ("unicode","tildes","acentos","enes","caracteres"),
    ("verificar","verificacion","verificado","verificada","verificadas","confirmar","confirmacion","comprobar"),
    ("guardar","guardado","guardados","persistencia","almacenar","almacenamiento"),
    ("restaurar","restauracion","recuperar","recuperacion"),
    ("copia","copias","respaldo","backup"),
    ("enviar","envio","enviado","entrega","entregado","recepcion"),
    ("buscar","busqueda","localizar","localizacion"),
    ("formulario","formularios","campo","campos"),
    ("documento","documentos","fichero","archivo","archivos"),
)
STOP=set("a al de del el la las los en y con por para que se un una como quiero necesito puedo puedes".split())
def tokens(s):
    if type(s) is not str:raise ValueError("invalid_query")
    norm="".join(c for c in unicodedata.normalize("NFKD",s.casefold()) if not unicodedata.combining(c))
    return set(re.findall(r"[^\W_]+",norm))-STOP

def concepts(query):
    if type(query) is not str or len(query)>500:raise ValueError("invalid_query")
    q=tokens(query)
    if not q:raise ValueError("empty_query")
    groups=[]
    for group in GROUPS:
        g=set(group)
        if g&q:
            groups.append((g,q&g));q-=g
    groups.extend(({t},{t}) for t in sorted(q))
    return groups

def _rank(record,groups):
    t=tokens(record["text"])
    matched=sum(bool(t&g) for g,_ in groups)
    exact=sum(bool(t&q) for _,q in groups)
    return matched,exact

def retrieve(query,snapshots,allowed,limit=8):
    """Match individual source entries. Scope is explicit, never delegated."""
    if type(allowed) is not set or not allowed or not all(type(w) is str and w for w in allowed):
        raise ValueError("explicit_scope_required")
    if type(limit) is not int or not 1<=limit<=30:raise ValueError("invalid_limit")
    groups=concepts(query)
    if len(groups)>20:raise ValueError("too_many_concepts")
    seen=set();rows=[];warnings=[]
    for s in snapshots:
        w=s["work"]
        if w not in allowed:continue
        if w in seen:raise ValueError("duplicate_scope")
        seen.add(w)
        if s.get("pending_truncated"):warnings.append({"work":w,"reason":"pending_truncated"})
        for r in s["records"]:
            matched,exact=_rank(r,groups)
            if matched<min(2,len(groups)):continue
            ref={k:r[k] for k in ("revision","ordinal","kind","sha256")}
            ref.update(work=w,current_revision=s["revision"],matched=matched,
                       exact=exact,concepts=len(groups),complete_match=matched==len(groups))
            rows.append(ref)
    if seen!=allowed:raise ValueError("missing_scope")
    rows.sort(key=lambda r:(-r["matched"],-r["exact"],r["work"],-r["revision"],r["ordinal"]))
    support=[r for r in rows if r["kind"]=="verified_result"]
    cautions=[r for r in rows if r["kind"] in ("failure","constraint","blocked","decision","open")]
    return {"scope":sorted(allowed),"result_refs":support[:limit],"cautions":cautions[:limit],
            "result_count":len(support),"caution_count":len(cautions),"warnings":warnings,
            "truncated":len(support)>limit or len(cautions)>limit,
            "current_capability_verified":False,"authorization_granted":False,
            "limitation":"Lexical candidate references, not proof of applicability, success or current permission."}

def search(db,query,works,limit=8):
    if type(works) is not list or not works or len(works)>30 or len(set(works))!=len(works):
        raise ValueError("invalid_scope")
    return retrieve(query,[snapshot(db,w,pending) for w in works],set(works),limit)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("database");p.add_argument("query");p.add_argument("works",nargs="+")
    p.add_argument("--limit",type=int,default=8)
    a=p.parse_args()
    print(json.dumps(search(a.database,a.query,a.works,a.limit),ensure_ascii=False))

# Derived search over the original manual and tool indexes.
# No execution, permissions, installation or persistent index.
CATALOG_LEX={'abiertos': 'open list',
 'abrir': 'open',
 'activo': 'active',
 'aislada': 'sandbox',
 'alto': 'height geometry',
 'ancho': 'width geometry',
 'archivo': 'archivos fichero ficheros file files',
 'archivos': 'archivo fichero ficheros file files',
 'arrancar': 'start',
 'aspiradora': 'vacuum',
 'bateria': 'battery',
 'busca': 'search find',
 'buscar': 'search find',
 'capacidad': 'capability',
 'capacidades': 'capabilities',
 'captura': 'capture preview',
 'carpeta': 'directory workspace',
 'cerrar': 'close stop',
 'codigo': 'source code',
 'comprobar': 'check verify',
 'conectividad': 'connection',
 'conexion': 'connection',
 'consumo': 'usage',
 'contenido': 'content read',
 'crear': 'create',
 'detener': 'stop',
 'diagnostico': 'diagnostic doctor',
 'dimensiones': 'geometry',
 'editar': 'edit',
 'encendido': 'uptime running',
 'enviar': 'envio mandar transferir send upload',
 'envio': 'enviar mandar transferir send upload',
 'mandar': 'enviar envio transferir send',
 'escribir': 'write',
 'escritorio': 'desktop',
 'espacio': 'workspace',
 'estadisticas': 'statistics stats',
 'estado': 'status state health',
 'fichero': 'file',
 'ficheros': 'files file',
 'foco': 'focus',
 'fuente': 'source',
 'funciona': 'health status',
 'funcionando': 'health status',
 'geometria': 'geometry',
 'guardado': 'saved',
 'herramientas': 'tool tools',
 'hito': 'hito checkpoint',
 'informacion': 'info',
 'inspeccion': 'inspect',
 'lectura': 'read',
 'leer': 'read',
 'lineas': 'lines',
 'lista': 'list',
 'listar': 'list reviewed',
 'llamadas': 'calls',
 'mide': 'measure geometry',
 'monitor': 'monitor status',
 'mover': 'move',
 'nativo': 'native',
 'ordenador': 'computer host',
 'pantalla': 'screen desktop window',
 'permisos': 'permissions',
 'proceso': 'process',
 'procesos': 'processes process',
 'programas': 'applications apps windows',
 'proyecto': 'project',
 'recibo': 'ticket',
 'reciente': 'recent',
 'registrar': 'register registrar',
 'registro': 'record checkpoint',
 'remoto': 'remote host',
 'resultado': 'result',
 'resumen': 'summary resumen',
 'revisar': 'review inspect',
 'revision': 'revision',
 'salida': 'output',
 'salud': 'health',
 'seleccionada': 'selected',
 'seleccionado': 'selected',
 'sesiones': 'sessions',
 'terminal': 'terminal',
 'texto': 'text',
 'tiempo': 'uptime time',
 'tunel': 'tunnel connection',
 'ultimas': 'recent',
 'ultimos': 'recent',
 'uso': 'usage',
 'varios': 'multiple',
 'ventana': 'window',
 'ventanas': 'windows window',
 'verificar': 'verify',
 'version': 'version',
 'vigente': 'current',
 'vista': 'preview'}
CATALOG_STOP=set('a al de del el la los las un una unos unas y o con sin para por en me mi mis que como cual quiero dame comprueba consulta consultar obtener muestra ver cual es se esta este eso tool tools debian'.split())
def catalog_tokens(s):
    s=unicodedata.normalize('NFKD',s.lower())
    s=''.join(c for c in s if not unicodedata.combining(c))
    return set(re.findall(r'[a-z0-9]+',s))-CATALOG_STOP
def catalog_rows(skill_root,inventory,tool_catalogs=()):
    from pathlib import Path
    from ciclo_vida_contexto import catalog
    import hashlib
    rows=[];meta={}
    if skill_root is not None:
        offset=0
        while offset is not None:
            page=catalog(skill_root,offset,20)
            rows.extend({"kind":"manual","id":r["id"],"title":r["title"],
              "description":r["summary"],"activation_description":r.get("description",""),
              "subtitle":r.get("subtitle"),"version":r["version"],
              "ref":r["manual"],"source":"canonical_skill"}
              for r in page["items"])
            offset=page["next_offset"]
    if inventory is not None:
        raw=Path(inventory).read_bytes();data=json.loads(raw)
        tools=data["tools"];names=[r["name"] for r in tools]
        if not names or len(names)!=data["total"] or len(set(names))!=len(names):
            raise ValueError("invalid_tool_index")
        for r in tools:
            rows.append({"kind":"tool","id":r["name"],"title":r["name"],
                "description":r["description"],"group":r.get("group"),
                "source":"mcp_inventory","ref":r["name"],
                "manual_ref":"control-laboratorio/references/17-inventario-operativo.md",
                "captured_at":data.get("captured_at"),
                "contract_sha256":r.get("descriptor_sha256"),
                "read_only_hint":r.get("read_only_declared") is True
                    and r.get("effect")!="accion_potencial"})
        meta.update(inventory_sha256=hashlib.sha256(raw).hexdigest(),inventory_captured_at=data.get("captured_at"))
    for path in tool_catalogs:
        path=Path(path)
        raw=path.read_bytes()
        meta[path.name+"_sha256"]=hashlib.sha256(raw).hexdigest()
        for n,line in enumerate(raw.decode("utf-8").splitlines(),1):
            if line.startswith("| "):
                cells=[s.strip() for s in line.strip("|").split("|")]
            elif re.match(r"^[-*] [^|]+\s+\|\s+[^|]+\s+\|\s+[^|]+$",line):
                # Structured maintenance entries in the original Markdown catalog.
                cells=[s.strip() for s in line[2:].split("|")]
            else:
                continue
            if len(cells)<2 or cells[0] in ("Herramienta","Programa") or set(cells[0])<={"-",":"," "}:continue
            title=re.sub(r"\[([^]]+)\]\([^)]*\)",r"\1",cells[0]).strip("* ")
            if not title:continue
            rows.append({"kind":"tool","id":path.name+":"+str(n),
                "title":title,"description":" ".join(cells[1:]),
                "source":"local_catalog","ref":path.name+":"+str(n)})
    return rows,meta

def discover_catalog(query,rows,kind="all",limit=5,group=None,source=None):
    import math
    from collections import Counter
    if kind not in ("manual","tool","all") or type(limit) is not int or not 1<=limit<=10:
        raise ValueError("invalid_catalog_scope_or_limit")
    if type(query) is not str or len(query)>500:raise ValueError("invalid_query")
    if group is not None and type(group) is not str:raise ValueError("invalid_group")
    if source not in (None,"canonical_skill","mcp_inventory","local_catalog"):raise ValueError("invalid_source")
    q=catalog_tokens(query)
    if len(query)>500 or not q:raise ValueError("invalid_query")
    query_concepts=[{x}|set(CATALOG_LEX.get(x,"").split()) for x in sorted(q)]
    expanded=set().union(*query_concepts)
    def searchable(r):
        return " ".join((r["description"],r.get("activation_description") or "",
                         r.get("subtitle") or ""))
    manuals={r["id"]:r for r in rows if r["kind"]=="manual"
             and r.get("source")=="canonical_skill"}
    docs=[]
    for r in rows:
        if kind!="all" and r["kind"]!=kind:continue
        if group is not None and r.get("group")!=group:continue
        if source is not None and r.get("source")!=source:continue
        a=catalog_tokens(r["title"]+" "+r["id"])
        b=catalog_tokens(searchable(r))
        c=set()
        if r.get("source")=="local_catalog":
            # Use explicit existing references only; no guessed tool-to-skill mapping.
            linked=[m for name,m in manuals.items() if
                    re.search(r"(?<![\w-])"+re.escape(name)+r"(?![\w-])",r["description"],re.I)]
            if linked:
                c=set().union(*(catalog_tokens(searchable(m)+" "+m["id"]) for m in linked))
                r={**r,"related_manual_refs":[m["ref"] for m in linked]}
        docs.append((r,a,b,c))
    df=Counter(w for r,a,b,c in docs for w in a|b|c)
    hits=[]
    for r,a,b,c in docs:
        score=sum(math.log(1+(len(docs)-df[w]+.5)/(df[w]+.5))*
          (3 if w in a else 1 if w in b else .65)
          for w in expanded&(a|b|c))
        # Prefer coverage of distinct query terms over many aliases of a generic word.
        covered=sum(bool(group_words&(a|b|c)) for group_words in query_concepts)
        score*= (covered/len(query_concepts))**1.5
        if query.strip()==r["id"]:score+=1000
        if score>0:hits.append((score,r))
    hits.sort(key=lambda x:(-x[0],x[1]["id"]))
    out=[]
    for score,r in hits[:limit]:
        item={k:v for k,v in r.items() if k not in ("description","activation_description","subtitle")}
        item.update(score=round(score,3),summary=r["description"][:220],
            live_verified=False,authorization_granted=False)
        out.append(item)
    return {"results":out,"candidate_count":len(hits),"scope":kind,
        "group":group,"source":source,"authorization_granted":False,"execution":"disabled",
        "limitation":"Candidate references only; verify live contract and permission."}

def catalog_query(query,kind="all",limit=5,group=None,source=None):
    from pathlib import Path
    home=Path.home()
    util=home/"utilidades"
    if kind not in ("manual","tool","all") or source not in (None,"canonical_skill","mcp_inventory","local_catalog"):
        raise ValueError("invalid_catalog_scope")
    if (kind=="manual" and source not in (None,"canonical_skill")) or (kind=="tool" and source=="canonical_skill"):
        raise ValueError("incompatible_catalog_scope")
    sources=[]
    if kind in ("manual","all") and source in (None,"canonical_skill"):
        sources.append(("canonical_skill",home/"proyectos/gestor-de-skills/skills",None,()))
    if kind in ("tool","all") and source in (None,"mcp_inventory"):
        sources.append(("mcp_inventory",None,util/"control-laboratorio/inventario-mcp.json",()))
    if kind in ("tool","all") and source in (None,"local_catalog"):
        for name in ("CATALOGO - Herramientas del laboratorio.md","CATALOGO - Programas del Bibliotecario.md"):
            sources.append((name,None,None,(util/name,)))
    rows=[];meta={};coverage={}
    for name,root,inventory,paths in sources:
        try:
            entries,details=catalog_rows(root,inventory,paths)
        except (OSError,ValueError,TypeError,KeyError,AttributeError) as err:
            coverage[name]={"status":"unavailable","error":type(err).__name__}
        else:
            rows.extend(entries);meta.update(details)
            coverage[name]={"status":"read","entries":len(entries)}
    if kind=="all":
        result={"manuals":discover_catalog(query,rows,"manual",limit,None,source),
            "tools":discover_catalog(query,rows,"tool",limit,group,source),
            "authorization_granted":False,"execution":"disabled"}
    else:result=discover_catalog(query,rows,kind,limit,group,source)
    result["sources"]=meta
    result["coverage"]=coverage
    result["complete_selected_sources"]=all(v["status"]=="read" for v in coverage.values())
    result["counts"]={k:sum(r["kind"]==k for r in rows) for k in ("manual","tool")}
    return result
