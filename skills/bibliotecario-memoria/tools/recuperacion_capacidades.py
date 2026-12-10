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
 'despliega': 'deploy deployment deployments',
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
# Manual-only vocabulary normalization. Do not change tool-name matching.
MANUAL_FORMS=(
    ("skill","skills","habilidad","habilidades"),
    ("inventario","inventaria","inventariar","inventariado","inventariadas"),
    ("auditoria","audita","auditar","auditada","auditadas"),
    ("instalado","instalada","instalados","instaladas","instalacion"),
    ("version","versiones"),
    ("recupera","recuperar","recuperacion"),
    ("retoma","retomar","continuar","continua","continuidad"),
    ("publica","publicar","publicacion","publicado"),
    ("distribuye","distribuir","distribucion"),
    ("actualiza","actualizar","actualizacion","actualizado"),
    ("comprueba","comprobar","comprobacion","compruebe"),
    ("verifica","verificar","verificacion"),
    ("diagnostica","diagnosticar","diagnostico"),
    ("repara","reparar","reparacion"),
    ("corrige","corregir","correccion"),
    ("busca","buscar","busqueda"),
    ("compara","comparar","comparacion"),
    ("oferta","ofertas"),
    ("precio","precios"),
    ("prueba","pruebas"),
    ("dependencia","dependencias"),
    ("licencia","licencias"),
    ("permiso","permisos"),
    ("riesgo","riesgos"),
    ("procedimiento","procedimientos"),
    ("conversacion","conversaciones"),
    ("abre","abrir","apertura"),
    ("chat","chats"),
    ("otro","otra","otros","otras"),
    ("coordina","coordinar","coordinacion"),
    ("buzon","buzones"),
    ("despliega","desplegar","despliegue"),
    ("respuesta","respuestas"),
    ("criterio","criterios"),
    ("expediente","expedientes"),
    ("hito","hitos"),
    ("conector","conectores"),
    ("archivo","archivos","fichero","ficheros"),
    ("envia","enviar","envio","manda","mandar","transferir","transferencia","transferencias"),
)
MANUAL_NORMAL={word:group[0] for group in MANUAL_FORMS for word in group}
def manual_tokens(s):
    norm="".join(c for c in unicodedata.normalize("NFKD",s.casefold()) if not unicodedata.combining(c))
    words=set(re.findall(r"[a-z0-9]+",norm))-(CATALOG_STOP-{"debian","comprueba","consulta","consultar"})
    return {MANUAL_NORMAL.get(w,w) for w in words}

def add_route_examples(root,rows):
    """Derive examples and explicit links from the canonical operational index."""
    from pathlib import Path
    root=Path(root)
    rel="control-laboratorio/references/20-indice-operativo.md"
    path=root/rel
    if not path.is_file() or path.is_symlink() or path.resolve()!=root.resolve()/rel:
        return
    with path.open(encoding="utf-8") as f:raw=f.read(65537)
    if len(raw)>65536:raise ValueError("routing_index_limit")
    by_id={r["id"]:r for r in rows if r["kind"]=="manual"}
    in_section=False
    for line_no,line in enumerate(raw.splitlines(),1):
        if line.startswith("## "):
            in_section=line.startswith("## Enrutamiento obligatorio por intención")
        if not in_section or not line.startswith("| "):continue
        cells=[c.strip() for c in line.strip("|").split("|")]
        if len(cells)!=3:continue
        primary=re.fullmatch(r"\x60([a-z0-9_-]+(?:/[a-z0-9_-]+)?)\x60",cells[1])
        if primary is None or primary[1] not in by_id:continue
        ids=[primary[1]]
        # Conditional references are suggestions only, never automatic obligations.
        ids.extend(n for n in re.findall(r"\x60([a-z0-9_-]+(?:/[a-z0-9_-]+)?)\x60",cells[2]) if n in by_id and n not in ids)
        for i,n in enumerate(ids):
            by_id[n].setdefault("routing_examples",[]).append(
                {"example":cells[0],"role":"primary" if i==0 else "related",
                 "ref":rel+":"+str(line_no)})

def add_context_refs(root,rows):
    """Tie contextual suggestions to the existing policy text, not a copied catalog."""
    from pathlib import Path
    root=Path(root)
    policy="organizaciondeltrabajo/SKILL.md"
    p=root/policy
    if not p.is_file() or p.is_symlink() or p.resolve()!=root.resolve()/policy:return
    with p.open(encoding="utf-8") as f:raw=f.read(16385)
    if len(raw)>16384:raw=raw[:16384].rsplit("\n",1)[0]
    for i,line in enumerate(raw.splitlines(),1):
        if line.startswith("**Laboratorio Debian:**"):
            for row in rows:
                if row["id"] in ("control-laboratorio","bibliotecario-memoria","acceso_webs","ingenieria-fiable") and row["id"] in line:
                    row["lab_context_ref"]=policy+":"+str(i)
                    # Verify named examples actually exist in the source.
                    row["lab_context_examples"]=[n for n in ("debian","infojobs","educamosclm","firefox","browserlearn","lab-auth") if n in line.casefold()]
        if line.startswith("Aplicar proactivamente al iniciar, retomar o cambiar"):
            for row in rows:
                if row["id"]=="organizaciondeltrabajo":
                    row["coordination_ref"]=policy+":"+str(i)

def clearly_conceptual(query):
    norm="".join(c for c in unicodedata.normalize("NFKD",query.casefold()) if not unicodedata.combining(c))
    norm=norm.strip(" ¿?¡!.,")
    # Explicit search for a manual is never suppressed. Nor a mixed action request.
    if re.search(r"\b(?:manual|procedimiento|catalogo|skill|habilidad)\b",norm):
        return False
    if re.search(r"(?:\by\b|[;.])\s*(?:abre|ejecuta|repara|corrige|instala|comprueba|verifica|busca|compara|diagnostica|envia|recupera)\b",norm):
        return False
    return bool(re.match(r"^(?:(?:explicame\s+)?que (?:es|significa|hace)|cuanto (?:es|son)|en que ano|traduce\b|inventa\b|corrige las faltas\b|(?:explica|explicame) la diferencia entre\b)",norm))

def contextual_manual_refs(query,rows):
    """Propose roles from documented operational context, not proof of intent or permission."""
    q=manual_tokens(query)
    repair={"repara","corrige","diagnostico","regresion"}
    complex_action=repair|{"publica","distribuye","actualiza","retoma","recupera"}
    inspect={"comprueba","consulta","consultar","inspecciona","verifica","estado"}
    tech={"laboratorio","debian","mcp","codigo","python","software","script","servicio","automatizacion","complemento","plugin","regresion","error"}
    risk={"riesgo","permiso","dependencia","licencia","seguridad"}
    commerce={"precio","oferta","producto","productos","historico","historicos","stock"}
    anchors=set()
    for r in rows:
        anchors.update(w for name in r.get("lab_context_examples",[]) for w in manual_tokens(name))
    named=anchors&q
    operational=bool(q&(complex_action|inspect|{"acceso","entra","empareja","emparejamiento"}))
    lab=bool(q&{"laboratorio","debian","mcp"} or named&{"infojobs","educamosclm","browserlearn"} or ("firefox" in named and q&{"laboratorio","debian","browserlearn"}))
    coordinating=bool((q&complex_action and (q&tech or lab)) or
        (q&{"auditoria","revisar","revisa"} and q&risk) or
        (q&{"busca","compara","investiga"} and (q&commerce or ("skill" in q and q&{"nueva","nuevas","alternativa","alternativas","licencia"}))))
    out={}
    for r in rows:
        n=r["id"]
        ref=r.get("lab_context_ref")
        if n=="organizaciondeltrabajo" and coordinating and r.get("coordination_ref"):
            out[n]=r["coordination_ref"]
        elif ref and operational and lab:
            if n=="control-laboratorio":out[n]=ref
            elif n=="acceso_webs" and named&{"infojobs","firefox","browserlearn"}:out[n]=ref
            elif n=="bibliotecario-memoria" and q&{"retoma","recupera"}:out[n]=ref
            elif n=="ingenieria-fiable" and q&(repair|{"publica","distribuye","actualiza"}) and q&tech:out[n]=ref
    return out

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
              "ref":r["manual"],"source":"canonical_skill",
              "_skill_root":str(Path(skill_root).resolve())}
              for r in page["items"])
            offset=page["next_offset"]
        add_route_examples(skill_root,rows)
        add_context_refs(skill_root,rows)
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

# Bounded discovery from headings of directly linked canonical references.
# No private exports, historical corpus, unlinked files, body text or commands.
_REFERENCE_GENERIC=set("manual referencia guia detalle procedimiento operativo operativa actual estado consulta consultar comprueba busca recupera localiza encuentra lee leer revisa verifica prueba skill herramienta herramientas sistema laboratorio debian mcp version seguridad uso casos ejemplo ejemplos paso pasos general".split())

def reference_heading_hits(query,rows):
    """High-coverage lexical evidence; one distinctive word only if one owner.

    Read the same canonical files as the existing locator, not a second index.
    Explicit IDs, ordinary explanations and structured IDs skip this pass.
    """
    from pathlib import Path
    if clearly_conceptual(query):return {}
    clauses=[manual_tokens(s)-_REFERENCE_GENERIC for s in re.split(r"\by\b|[;\n]",query,flags=re.I)]
    clauses=[q for q in clauses if q]
    if not clauses:return {}
    single=len(clauses)==1 and len(clauses[0])==1
    if single and len(next(iter(clauses[0])))<5:return {}
    matches={}
    for row in rows:
        if row.get("source")!="canonical_skill" or not row.get("_skill_root"):continue
        sid=row["id"]
        if not re.fullmatch(r"[a-z0-9_-]+",sid):continue
        root=Path(row["_skill_root"])
        manual=root/sid/"SKILL.md"
        if manual.resolve()!=manual or manual.is_symlink() or not manual.is_file():continue
        try:
            with manual.open(encoding="utf-8") as f:raw=f.read(32769)
            if len(raw)>32768:raw=raw[:32768].rsplit("\n",1)[0]
            names=list(dict.fromkeys(re.findall(r"\]\(references/([a-z0-9_-]+\.md)(?:#[^)\s]+)?\)",raw)))[:64]
            for name in names:
                if re.search(r"histor(?:ico|ica|icos|icas)|obsolete|obsolet|archive|archivado",name):continue
                path=root/sid/"references"/name
                if path.resolve()!=path or path.is_symlink() or not path.is_file():continue
                with path.open(encoding="utf-8") as f:body=f.read(12289)
                if len(body)>12288:body=body[:12288].rsplit("\n",1)[0]
                fence=None
                for n,line in enumerate(body.splitlines(),1):
                    mark=re.match(r"^\s*(`{3,}|~{3,})",line)
                    if mark:
                        if fence is None:fence=mark[1][0]
                        elif mark[1][0]==fence:fence=None
                        continue
                    if fence is not None:continue
                    heading=re.match(r"^#{1,4}\s+(.{1,220})$",line)
                    if not heading:continue
                    words=manual_tokens(heading[1])-_REFERENCE_GENERIC
                    for clause in clauses:
                        common=clause&words
                        if not ((single and common==clause) or
                                (len(common)>=2 and len(common)/len(clause)>=.75)):continue
                        score=10+min(len(common),4)
                        ref=str(path.relative_to(root))
                        matches.setdefault(sid,[]).append((score,ref,ref+":"+str(n)))
        except (OSError,ValueError,TypeError):
            continue
    if single and len(matches)!=1:return {}
    return {sid:sorted(set(hits),key=lambda x:(-x[0],x[1],x[2]))[:4] for sid,hits in matches.items()}

def procedure_candidates(query,row):
    """Resolve only references explicitly linked by a selected canonical manual.
    Return bounded locators, not executable text or inferred instructions.
    """
    from pathlib import Path
    if row.get("source")!="canonical_skill" or not row.get("_skill_root"):
        return {}
    root=Path(row["_skill_root"]); sid=row["id"]
    if not re.fullmatch(r"[a-z0-9_-]+",sid):return {}
    manual=root/sid/"SKILL.md"
    if manual.resolve()!=manual or manual.is_symlink() or not manual.is_file():
        return {}
    q=manual_tokens(re.sub(r"\blocal\s+send\b","localsend",query,flags=re.I))
    with manual.open(encoding="utf-8") as f:raw=f.read(32769)
    truncated=len(raw)>32768
    if truncated:raw=raw[:32768].rsplit("\n",1)[0]
    scores={}
    for line in raw.splitlines():
        # Restrict to direct references of this manual, no arbitrary URLs or traversal.
        for m in re.finditer(r"\[([^\]\n]{1,180})\]\(references/([a-z0-9_-]+\.md)(?:#[^)\s]+)?\)",line):
            path=root/sid/"references"/m[2]
            if path.resolve()!=path or not path.is_file() or path.is_symlink():continue
            direct=manual_tokens(m[1]+" "+m[2].removesuffix(".md"))
            common=q&direct
            if not common:continue
            # One specific link term suffices; common structural words do not.
            generic={"procedimiento","manual","referencia","guia","detalle","operativo","actual","herramienta","estado","consulta","debian","laboratorio","comprueba"}
            specific=common-generic
            if not specific:continue
            score=4*len(specific)+len(common)
            ref=str(path.relative_to(root))
            scores[ref]=max(scores.get(ref,0),score)
    ranked=sorted(scores,key=lambda x:(-scores[x],x))
    refs=list(dict.fromkeys([*row.get("_heading_refs",[]),*ranked]))[:2]
    cautions=[]
    for ref in refs:
        with (root/ref).open(encoding="utf-8") as f:body=f.read(12289)
        if len(body)>12288:
            truncated=True;body=body[:12288].rsplit("\n",1)[0]
        for n,line in enumerate(body.splitlines(),1):
            if re.match(r"^#{2,4}\s+",line) and re.search(
                r"diagn[oó]stic|riesg|fall[oa]|error|seguridad|l[ií]mit|reintent|restricci|salvaguard",line,re.I):
                cautions.append(ref+":"+str(n))
                break
    return {"procedure_refs":refs,"caution_refs":cautions,
            "procedure_scan_truncated":truncated,
            "procedure_state":"candidate_links" if refs else "no_specific_link"}

def chat_only_route(query,rows):
    """Narrow boundary, supported by the canonical conversation route.
    Never exclude explicit manual requests or mixed device transfers.
    """
    q=manual_tokens(query)
    chat=bool(q&{"chat","chats","chatgpt","conversacion"})
    action=bool(q&{"recupera","respuesta","encargo","comunicacion","envia","literal","cdc"})
    device=bool(q&{"localsend","local","taildrop","tailscale","movil","telefono","portatil","ordenador","dispositivo","dispositivos","red","lan","wifi","archivo","fichero","foto","fotos","conectividad"})
    policy=any(r["id"]=="control-laboratorio" and any(
        e.get("role")=="primary" and {"conversacion","chatgpt","respuesta"}<=manual_tokens(e["example"])
        for e in r.get("routing_examples",[])) for r in rows)
    return chat and action and not device and policy

def discover_catalog(query,rows,kind="all",limit=5,group=None,source=None):
    import math
    from collections import Counter
    if kind not in ("manual","tool","all") or type(limit) is not int or not 1<=limit<=10:
        raise ValueError("invalid_catalog_scope_or_limit")
    if type(query) is not str or len(query)>500:raise ValueError("invalid_query")
    if group is not None and type(group) is not str:raise ValueError("invalid_group")
    if source not in (None,"canonical_skill","mcp_inventory","local_catalog"):raise ValueError("invalid_source")
    tokenizer=manual_tokens if kind=="manual" else catalog_tokens
    q=tokenizer(query)
    if len(query)>500 or not q:raise ValueError("invalid_query")
    query_concepts=[{x}|(manual_tokens(CATALOG_LEX.get(x,"")) if kind=="manual"
                       else set(CATALOG_LEX.get(x,"").split())) for x in sorted(q)]
    expanded=set().union(*query_concepts)
    def searchable(r):
        return " ".join((r["description"],r.get("activation_description") or "",
                         r.get("subtitle") or ""))
    manuals={r["id"]:r for r in rows if r["kind"]=="manual"
             and r.get("source")=="canonical_skill"}
    context_refs=contextual_manual_refs(query,rows) if kind=="manual" else {}
    conceptual=kind=="manual" and any(r.get("coordination_ref") for r in rows) and clearly_conceptual(query)
    route_supported=kind=="manual" and any(
        len(q&manual_tokens(e["example"]))>=2 and
        len(q&manual_tokens(e["example"]))/max(1,len(manual_tokens(e["example"])))>=.60
        for r in rows if r["id"]!="buscar-comparar-productos"
        for e in r.get("routing_examples",[]))
    chat_route=kind=="manual" and chat_only_route(query,rows)
    exact=query.strip().casefold()
    identifier_like=bool(re.fullmatch(r"[a-z0-9]+(?:[-_][a-z0-9]+)+",exact) and any(c.isdigit() for c in exact))
    exact_known=any(exact==str(r.get("id","")).casefold() or exact==str(r.get("skill_uri","")).casefold()
                    for r in rows)
    heading_hits=(reference_heading_hits(query,rows)
                  if kind=="manual" and not conceptual and not exact_known and not identifier_like else {})
    exact_primary_ids={r["id"] for r in rows for e in r.get("routing_examples",[])
                   if e["role"]=="primary" and manual_tokens(e["example"])==q} if kind=="manual" else set()
    docs=[]
    for r in rows:
        if kind!="all" and r["kind"]!=kind:continue
        if group is not None and r.get("group")!=group:continue
        if source is not None and r.get("source")!=source:continue
        a=tokenizer(r["title"]+" "+r["id"])
        b=tokenizer(searchable(r))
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
        # Structured identifiers are not loose bag-of-words queries: a fragment
        # of an unknown ID cannot authorize a candidate, even with aliases.
        if identifier_like and exact!=r["id"].casefold() and not q<=(a|b|c):continue
        if chat_route and r["id"]=="conectividad-local" and query.strip()!=r["id"]:continue
        # A context-supported operational query can incidentally match the shopping
        # manual via generic terms. Preserve explicit/mixed shopping requests.
        if kind=="manual" and (context_refs or route_supported or heading_hits) and r["id"]=="buscar-comparar-productos":
            shopping={"compra","comprar","precio","oferta","producto","productos","stock","tienda","amazon","chollo","presupuesto","vendedor","comprame","adquirir","coste","cuesta","barato","barata","baratos","baratas","cable","cargador","portatil","aspiradora","recomienda","recomiendame","recomendacion","mejor","mejores","compara","comparativa","marca","modelo"}
            if not q&shopping and query.strip()!=r["id"]:continue
        score=sum(math.log(1+(len(docs)-df[w]+.5)/(df[w]+.5))*
          (3 if w in a else 1 if w in b else .65)
          for w in expanded&(a|b|c))
        # Prefer coverage of distinct query terms over many aliases of a generic word.
        covered=sum(bool(group_words&(a|b|c)) for group_words in query_concepts)
        score*= (covered/len(query_concepts))**1.5
        if kind=="manual":
            if conceptual and query.strip()!=r["id"]:continue
            matched=[]
            for e in r.get("routing_examples",[]):
                terms=manual_tokens(e["example"])
                common=terms&q
                if terms==q or (len(common)>=2 and len(common)/len(terms)>=.60):
                    weight=1.0 if e["role"]=="primary" else .70
                    # Fully covered, sufficiently specific primary phrases keep their
                    # weight inside longer requests. Partial matches stay weaker.
                    covered_primary=e["role"]=="primary" and (terms==q or (len(terms)>=4 and terms<=q))
                    matched.append((weight*len(common)/len(terms)*(15 if covered_primary else 5),e["ref"]))
            if matched:
                score+=max(x[0] for x in matched)
                r={**r,"routing_refs":sorted({x[1] for x in matched})}
            if r["id"] in heading_hits:
                evidence=heading_hits[r["id"]]
                # The canonical explicit route has priority over indirect heading evidence.
                if not exact_primary_ids or r["id"] in exact_primary_ids:score+=evidence[0][0]
                r={**r,"_heading_refs":list(dict.fromkeys(x[1] for x in evidence))[:2],
                   "routing_refs":sorted(set(r.get("routing_refs",[]))|{x[2] for x in evidence})}
            if r["id"] in context_refs:
                score+=6
                r={**r,"routing_refs":sorted(set(r.get("routing_refs",[]))|{context_refs[r["id"]]}),
                   "context_suggestion":True}
        exact=query.strip().casefold()
        if exact==r["id"].casefold() or exact==str(r.get("skill_uri","")).casefold():score+=1000
        elif r.get("functional_type")=="project_manual" and exact==r["project_ref"]["label"].casefold():score+=950
        elif r.get("source")=="observed_skill" and exact==r["id"].rsplit("/",1)[-1].casefold():score+=900
        elif exact=="cdc" and r.get("skill_uri")=="skills://plugins/cdc-laboratorio/comunicacion-chats":score+=1000
        if score>0:hits.append((score,r))
    hits.sort(key=lambda x:(-x[0],x[1]["id"]))
    out=[]
    for score,r in hits[:limit]:
        item={k:v for k,v in r.items() if k not in ("description","activation_description","subtitle","routing_examples","lab_context_ref","lab_context_examples","coordination_ref","_skill_root","_heading_refs")}
        if r["kind"]=="manual":
            try:item.update(procedure_candidates(query,r))
            except (OSError,ValueError,TypeError):
                item.update(procedure_state="unavailable",procedure_refs=[],caution_refs=[])
        item.update(score=round(score,3),summary=r["description"][:220],
            live_verified=False,authorization_granted=False)
        out.append(item)
    return {"results":out,"candidate_count":len(hits),"scope":kind,
        "group":group,"source":source,"authorization_granted":False,"execution":"disabled",
        "catalog_engine":"routing-v3",
        "routing_hint":"conceptual_only" if conceptual else "candidate_reference",
        "limitation":"Candidate references only; contextual suggestions are not verified activation, contract or permission."}

_SKILL_URI=re.compile(r"skills://plugins/([a-z0-9_-]+)/([a-z0-9_-]+)")

def personal_procedure_fallback(skill):
    """Existing canonical references, never a copy or native read of a personal skill."""
    from pathlib import Path
    terms=set(skill.split("-"))
    if terms & {"educamos", "educamosclm", "empleo", "infojobs"}:
        refs=("control-laboratorio/SKILL.md",
              "control-laboratorio/references/16-procedimientos-especializados.md",
              "control-laboratorio/references/09-rutas-y-fuentes.md")
    elif terms & {"autentificarse", "autenticarse", "autenticacion"}:
        refs=("acceso_webs/SKILL.md",
              "control-laboratorio/references/04-lab-auth.md",
              "acceso_webs/references/lab-auth.md")
    else:
        refs=()
    root=(Path.home()/"proyectos/gestor-de-skills/skills").resolve()
    return [ref for ref in refs if (root/ref).is_file()
            and (root/ref).resolve().is_relative_to(root)]

def personal_export_reference(skill):
    """Metadata for an owner-exported private snapshot; never return its contents."""
    import hashlib, os, stat, zipfile
    from pathlib import Path
    if not re.fullmatch(r"[a-z0-9_-]{1,100}", skill):
        return None
    root=Path.home()/"bibliotecario-piloto"/"manuales-personales"
    folder=root/skill
    archive=folder/"original.zip"
    manual=folder/"SKILL.md"
    meta=folder/"manifest.json"
    try:
        for directory in (root,folder):
            s=directory.lstat()
            if not stat.S_ISDIR(s.st_mode) or s.st_uid!=os.getuid() or s.st_mode&0o077:
                return None
        for path,cap in ((archive,2_000_000),(manual,32768),(meta,65536)):
            s=path.lstat()
            if not stat.S_ISREG(s.st_mode) or s.st_uid!=os.getuid() or s.st_mode&0o077 or s.st_size>cap or s.st_nlink!=1:
                return None
        d=json.loads(meta.read_bytes())
        raw=archive.read_bytes()
        b=manual.read_bytes()
        digest=hashlib.sha256(b).hexdigest()
        archive_digest=hashlib.sha256(raw).hexdigest()
        if d["schema"]!=1 or d["name"]!=skill or d["source"]!="official_user_export" or d["files"]["SKILL.md"]!=digest or d["archive_sha256"]!=archive_digest:
            return None
        import io
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            m=z.getinfo(skill+"/SKILL.md")
            if m.file_size>32768 or z.read(m)!=b:
                return None
        return {"ref":"manuales-personales/"+skill+"/SKILL.md",
                "manual_sha256":digest,"archive_sha256":archive_digest}
    except (OSError,ValueError,TypeError,KeyError,AttributeError,zipfile.BadZipFile):
        return None


_DECLARED_FUNCTIONS=("external_reusable","artifact_template","explicit_router","project_candidate")

def merge_client_skills(rows, path):
    """Merge a bounded observation of the client's advertised skills into the existing index.
    Metadata only: no execution, permission, installation or activation inferred.
    Preserve local versions independently of observed versions and namespace external IDs.
    """
    import hashlib
    from datetime import date as calendar_date
    if path.is_symlink() or not path.is_file() or path.stat().st_size>1000000:
        raise ValueError("invalid_client_skill_snapshot")
    raw=path.read_bytes()
    data=json.loads(raw)
    if type(data) is not dict or set(data)!={"scope","observed_at","skills"} or data["scope"]!="single_client_observation":
        raise ValueError("invalid_snapshot_scope")
    date=data["observed_at"]
    skills=data["skills"]
    if type(date) is not str or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}",date):
        raise ValueError("invalid_observation_date")
    calendar_date.fromisoformat(date)
    if type(skills) is not list or not 1<=len(skills)<=1000:
        raise ValueError("invalid_snapshot_size")
    seen=set(); validated=[]
    for item in skills:
        if type(item) is not dict or not {"uri","description"}<=set(item) or set(item)-{"uri","description","version","observed_at","announced","declared_function"}:
            raise ValueError("invalid_skill_entry")
        uri=item["uri"]; desc=item["description"]; version=item.get("version")
        m=_SKILL_URI.fullmatch(uri) if isinstance(uri,str) and len(uri)<=240 else None
        if not m and isinstance(uri,str) and len(uri)<=240:
            m=re.fullmatch(r"skill://(user)/[a-f0-9]{32}/([a-z0-9_-]+)/SKILL[.]md",uri)
        if not m or uri in seen or not isinstance(desc,str) or not 1<=len(desc)<=4000 or any(ord(x)<32 and x not in "\\n\\t" for x in desc):
            raise ValueError("invalid_or_duplicate_skill")
        if version is not None and (not isinstance(version,str) or not re.fullmatch(r"[0-9A-Za-z.+_-]{1,60}",version)):
            raise ValueError("invalid_observed_version")
        seen_at=item.get("observed_at",date)
        announced=item.get("announced",True)
        if (type(announced) is not bool or not isinstance(seen_at,str)
            or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}",seen_at)
            or calendar_date.fromisoformat(seen_at)>calendar_date.fromisoformat(date)
            or (announced and seen_at!=date)):
            raise ValueError("invalid_entry_observation")
        declared=item.get("declared_function")
        if declared is not None:
            if (not isinstance(declared,dict) or set(declared)!={"type","description_sha256"}
                or declared["type"] not in _DECLARED_FUNCTIONS
                or declared["description_sha256"]!=hashlib.sha256(desc.encode()).hexdigest()):
                raise ValueError("invalid_declared_function")
        seen.add(uri); validated.append((uri,m[1],m[2],desc,version,seen_at,announced,declared))
    local={r["skill_uri"]:r for r in rows if r.get("skill_uri")}
    added=matched=0
    for uri,plugin,skill,desc,version,seen_at,announced,declared in validated:
        if uri in local:
            row=local[uri]; matched+=1
        else:
            row={"kind":"manual","id":plugin+"/"+skill,"title":skill,
                 "description":desc[:300],"activation_description":desc,
                 "version":None,"ref":uri,"source":"observed_skill",
                 "skill_uri":uri,"plugin":plugin}
            if plugin=="user":
                row["native_read_state"]="observed_only"
                row["fallback_refs"]=personal_procedure_fallback(skill)
                export=personal_export_reference(skill)
                if export is not None:row["private_export"]=export
            rows.append(row);added+=1
        row.update(client_observed=True,client_announced=announced,observed_at=seen_at,observed_version=version)
        if declared is not None:row["declared_function"]=declared["type"]
    current=[x for x in validated if x[6]]
    return {"status":"read","scope":data["scope"],"observed_at":date,
            "observed_count":len(current),"retained_count":len(seen)-len(current),"indexed_count":len(seen),"plugin_count":len({x[1] for x in current}),
            "matched_local":matched,"entries":added,
            "sha256":hashlib.sha256(raw).hexdigest(),
            "live_verified":False,"authorization_granted":False}

_PROJECT_BINDINGS_SCHEMA="""CREATE TABLE IF NOT EXISTS manual_project_bindings (
    uri TEXT PRIMARY KEY, project_label TEXT NOT NULL, indexed_project TEXT,
    source TEXT NOT NULL CHECK(source='owner_confirmed'))"""

def _binding_valid(uri,label,indexed):
    return (isinstance(uri,str) and len(uri)<=240
            and bool(_SKILL_URI.fullmatch(uri) or re.fullmatch(r"skill://user/[a-f0-9]{32}/[a-z0-9_-]+/SKILL[.]md",uri))
            and isinstance(label,str) and 1<=len(label)<=100 and label==label.strip()
            and all(c.isalnum() or c in " -_" for c in label)
            and (indexed is None or indexed==label))

def bind_project_manuals(path,bindings):
    """Explicit owner-confirmed links in the existing project index. No automatic migration."""
    import sqlite3
    from contextlib import closing
    from pathlib import Path
    p=Path(path)
    if p.is_symlink() or not p.is_file():raise ValueError("project_index_required")
    if type(bindings) is not list or not 1<=len(bindings)<=100:raise ValueError("invalid_bindings")
    seen=set()
    for b in bindings:
        if type(b) is not dict or set(b)!={"uri","project_label","indexed_project"} or not _binding_valid(b["uri"],b["project_label"],b["indexed_project"]) or b["uri"] in seen:
            raise ValueError("invalid_binding")
        seen.add(b["uri"])
    with closing(sqlite3.connect(p.resolve().as_uri()+"?mode=rw",uri=True,timeout=10)) as db,db:
        db.execute("BEGIN IMMEDIATE")
        db.execute(_PROJECT_BINDINGS_SCHEMA)
        count=0
        for b in bindings:
            u,l,i=b["uri"],b["project_label"],b["indexed_project"]
            if i is not None and not db.execute("SELECT 1 FROM files WHERE project=? LIMIT 1",(i,)).fetchone():
                raise ValueError("project_not_indexed")
            old=db.execute("SELECT project_label,indexed_project,source FROM manual_project_bindings WHERE uri=?",(u,)).fetchone()
            if old is not None:
                if old!=(l,i,"owner_confirmed"):raise ValueError("binding_conflict")
                continue
            db.execute("INSERT INTO manual_project_bindings VALUES (?,?,?,'owner_confirmed')",(u,l,i))
            count+=1
        return count

def project_manual_bindings(path):
    """Read only confirmed relationships; never expose files or project contents."""
    import sqlite3
    from contextlib import closing
    from pathlib import Path
    p=Path(path)
    if p.is_symlink() or not p.is_file():raise ValueError("project_index_required")
    with closing(sqlite3.connect(p.resolve().as_uri()+"?mode=ro",uri=True,timeout=3)) as db:
        db.execute("BEGIN")
        if not db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='manual_project_bindings'").fetchone():return None
        rows=db.execute("SELECT uri,project_label,indexed_project,source FROM manual_project_bindings LIMIT 1001").fetchall()
        if len(rows)>1000:raise ValueError("binding_limit")
        out={}
        for u,l,i,s in rows:
            if s!="owner_confirmed" or not _binding_valid(u,l,i) or u in out:raise ValueError("invalid_binding")
            state="scope_only" if i is None else ("indexed" if db.execute("SELECT 1 FROM files WHERE project=? LIMIT 1",(i,)).fetchone() else "not_currently_indexed")
            out[u]={"label":l,"index_state":state}
        return out

def classify_catalog_rows(rows,path):
    import sqlite3
    try:
        bindings=project_manual_bindings(path)
        state="read" if bindings is not None else "not_configured"
    except (OSError,ValueError,TypeError,sqlite3.Error):
        state="unavailable" if path.exists() or path.is_symlink() else "not_configured"
        bindings=None
    bindings=bindings or {}
    for row in rows:
        binding=bindings.get(row.get("skill_uri"))
        if row["kind"]=="tool":row["functional_type"]="tool"
        elif binding:
            row.update(functional_type="project_manual",project_ref=binding)
        elif row["source"]=="canonical_skill" and row.get("plugin") in ("gestor-de-skills","cdc-laboratorio"):
            row["functional_type"]="general_skill"
        elif row["source"]=="observed_skill" and row.get("declared_function") in _DECLARED_FUNCTIONS:
            row.update(functional_type=row["declared_function"],functional_basis="advertised_description")
        else:row["functional_type"]="unclassified_manual"
    counts={k:sum(r["functional_type"]==k for r in rows) for k in ("general_skill","project_manual","unclassified_manual","tool")}
    for k in _DECLARED_FUNCTIONS:
        count=sum(r["functional_type"]==k for r in rows)
        if count:counts[k]=count
    return counts,{"state":state,"scope":"selected_manual_sources","confirmed_project_manuals":counts["project_manual"],"distinct_project_labels":len({r["project_ref"]["label"] for r in rows if r["functional_type"]=="project_manual"}),"authorization_granted":False}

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
        cdc_root=home/"proyectos/comunicacion-chats/skills"
        if cdc_root.is_dir():
            sources.append(("cdc_local_skill",cdc_root,None,()))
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
            if name in ("canonical_skill","cdc_local_skill"):
                plugin="gestor-de-skills" if name=="canonical_skill" else "cdc-laboratorio"
                if name=="cdc_local_skill":
                    # The coordinator local copy is not part of the tracked canonical source.
                    # Its advertised client metadata is still discoverable below.
                    entries=[r for r in entries if r["id"]=="comunicacion-chats"]
                for r in entries:
                    r.update(plugin=plugin,skill_uri="skills://plugins/"+plugin+"/"+r["id"])
                    if r["id"]=="comunicacion-chats" and plugin=="cdc-laboratorio":
                        r["related_manual_refs"]=["control-laboratorio/references/22-conversaciones-chatgpt.md",
                                                  "control-laboratorio/references/07-agentes-y-cdc.md"]
            rows.extend(entries);meta.update(details)
            coverage[name]={"status":"read","entries":len(entries)}
    client_catalog={"status":"not_configured","scope":"single_client_observation","live_verified":False}
    if kind in ("manual","all") and source is None:
        observation=home/"bibliotecario-piloto/skills_cliente_observadas.json"
        if observation.exists() or observation.is_symlink():
            try:
                client_catalog=merge_client_skills(rows,observation)
            except (OSError,ValueError,TypeError,KeyError) as err:
                client_catalog={"status":"unavailable","error":type(err).__name__,"live_verified":False}
            coverage["client_skill_snapshot"]=client_catalog
    if kind in ("manual","all") and source in (None,"canonical_skill"):
        # Resolve cross-plugin routing references only after all selected sources are merged.
        for row in rows:
            row.pop("routing_examples",None)
        add_route_examples(home/"proyectos/gestor-de-skills/skills",rows)
    functional_counts,classification=classify_catalog_rows(rows,home/"bibliotecario-piloto/proyectos_indice.sqlite3")
    if kind=="all":
        result={"manuals":discover_catalog(query,rows,"manual",limit,None,source),
            "tools":discover_catalog(query,rows,"tool",limit,group,source),
            "authorization_granted":False,"execution":"disabled"}
    else:result=discover_catalog(query,rows,kind,limit,group,source)
    result["sources"]=meta
    result["client_catalog"]=client_catalog
    result["coverage"]=coverage
    result["complete_selected_sources"]=all(v["status"]=="read" for v in coverage.values())
    result["counts"]={k:sum(r["kind"]==k for r in rows) for k in ("manual","tool")}
    result["functional_counts"]=functional_counts
    result["classification"]=classification
    return result


def recover_operation(db,query,works,limit=5):
    """Local reference-only packet, scoped history plus existing sanitized catalog.
    Caller must independently authorize the exact works. No new MCP scope.
    """
    if (type(works) is not list or not 1<=len(works)<=30
        or any(type(w) is not str or not re.fullmatch(r"[a-zA-Z0-9_.-]{1,100}",w) for w in works)
        or len(set(works))!=len(works) or type(limit) is not int or not 1<=limit<=5
        or type(query) is not str or not 1<=len(query)<=200 or not query.strip()
        or any(ord(c)<32 for c in query)):
        raise ValueError("explicit_scope_and_valid_query_required")
    experience=search(db,query,works,limit)
    from catalog_mcp_readonly import search as catalog_readonly
    catalog=catalog_readonly({"query":query,"kind":"all","limit":limit})
    return {"schema":1,"catalog":catalog,"experience":experience,
            "execution_ready":False,"authorization_granted":False,
            "limitation":"Candidate procedures and historical references only. Verify current scope, version, pitfalls, prerequisites, permission and evidence separately."}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("database");p.add_argument("query");p.add_argument("works",nargs="+")
    p.add_argument("--limit",type=int)
    p.add_argument("--operational",action="store_true",help="Local scoped catalog and experience references")
    a=p.parse_args()
    if a.operational:
        result=recover_operation(a.database,a.query,a.works,5 if a.limit is None else a.limit)
    else:
        result=search(a.database,a.query,a.works,8 if a.limit is None else a.limit)
    print(json.dumps(result,ensure_ascii=False))
