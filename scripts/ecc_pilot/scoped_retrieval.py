"""Scoped lexical retrieval with curated concept expansion; not embeddings."""
import re,unicodedata,math,collections
STOP=set("a al de del el en la las los por para que se un una y con como sobre cual cuales necesito quiero".split())
CONCEPTS=[
 ("aprendizaje","aprender","lecciones","conocimiento","experiencia"),
 ("memoria","contexto","recuerdo","recuperacion","bibliotecario"),
 ("entrega","recepcion","envio","notificacion","correo"),
 ("fiabilidad","calidad","verificacion","validacion","homologacion","pruebas"),
 ("coste","costo","precio","presupuesto","gasto"),
 ("empleo","trabajo","curro","vacante","oferta"),
 ("vivienda","inmobiliaria","inmueble","casa","piso"),
 ("navegacion","navegador","web","portal"),
 ("seguridad","permisos","autorizacion","proteccion"),
 ("continuidad","continuacion","retomar","reanudar","pendientes"),
 ("habilidades","skills","skill","procedimientos"),
 ("fallo","fallos","error","errores","incidencia","defecto"),
 ("auditoria","auditar","revision","revisar","examinar"),
 ("automatizacion","automatizaciones","tarea","programacion"),
 ("version","release","publicacion","distribucion"),
]
def tokens(text):
 if not isinstance(text,str):raise ValueError("text required")
 s="".join(c for c in unicodedata.normalize("NFKD",text.casefold()) if not unicodedata.combining(c))
 return [x for x in re.findall(r"[a-z0-9_]+",s) if x not in STOP and len(x)>1]
def retrieve(query,docs,allowed_ids,limit=5):
 if not isinstance(allowed_ids,(set,frozenset)) or not allowed_ids or not all(isinstance(x,str) and x for x in allowed_ids):raise ValueError("explicit confirmed scope required")
 if type(limit) is not int or not 1<=limit<=20 or not isinstance(query,str) or len(query)>500:raise ValueError("invalid query/limit")
 q=list(dict.fromkeys(tokens(query)))
 if not q:return []
 expansion={t:set().union(*(set(g) for g in CONCEPTS if t in g))-{t} for t in q}
 scope=[d for d in docs if d.get("id") in allowed_ids]
 if len(scope)>5000:raise ValueError("scope too large")
 seen=set(); prepared=[]
 for d in scope:
  if d["id"] in seen:raise ValueError("duplicate id")
  seen.add(d["id"])
  title=set(tokens(d["title"])); body=set(tokens(" ".join(d["records"])))
  prepared.append((d,title,body))
 df=collections.Counter(t for _,a,b in prepared for t in a|b)
 def weight(t):return 1+math.log((len(prepared)+1)/(df[t]+1))
 result=[]
 for d,a,b in prepared:
  exact=set(q)&(a|b)
  indirect={t for t in q if t not in exact and expansion[t]&(a|b)}
  if not exact and not indirect:continue
  # One expansion per query term, no positive score for unrelated words.
  score=sum(weight(t)*(4 if t in a else 2) for t in exact)+sum(max((weight(v)*(0.8 if v in a else 0.4) for v in expansion[t]&(a|b)),default=0) for t in indirect)
  result.append({"id":d["id"],"revision":d["revision"],"exact_terms":len(exact),"expanded_terms":len(indirect),"score":round(score,6),"method":"lexical" if not indirect else "curated_expansion","title_exact":tokens(d["title"])==q})
 return sorted(result,key=lambda x:(-x["title_exact"],-x["exact_terms"],-x["score"],x["id"]))[:limit]

def conservative_merge(baseline,expanded,allowed_ids,limit=5):
 """Preserve exact FTS ranking; add scoped concept matches only as fallback.
 Inputs must be produced by trusted retrieval paths; ranks are not facts.
 """
 if not isinstance(allowed_ids,(set,frozenset)) or not allowed_ids or type(limit) is not int or not 1<=limit<=20:raise ValueError("scope and limit required")
 out=[];seen=set()
 for method,items in (("fts5_exact",baseline),("hybrid_fallback",expanded)):
  for row in items:
   if not isinstance(row,dict) or row.get("id") not in allowed_ids:raise ValueError("out-of-scope candidate")
   if row["id"] not in seen:
    seen.add(row["id"]);out.append({**row,"route":method})
 return out[:limit]
