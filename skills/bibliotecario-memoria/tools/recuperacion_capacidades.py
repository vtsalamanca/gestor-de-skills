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
