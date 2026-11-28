"""Build bounded, project-scoped context from explicit reviewed records.
Character budget is deterministic, not a token estimate. No external I/O.
"""
import re, json
from .quality_gate import valid_id
def build_context(project, revision, records, budget=6000):
 if not valid_id(project) or type(revision) is not int or revision<1: raise ValueError("invalid project/revision")
 if type(budget) is not int or not 500<=budget<=30000: raise ValueError("invalid budget")
 if not isinstance(records,list): raise ValueError("invalid records")
 priority={"constraint":0,"blocked":1,"open":2,"decision":3,"verified_result":4}
 clean={}; excluded=0; excluded_essential=0
 for r in records:
  if not isinstance(r,dict) or r.get("project")!=project: excluded+=1;continue
  if set(r)!={"project","revision","ordinal","kind","text","reviewed"}: raise ValueError("invalid record schema")
  if r["kind"] not in priority or r["reviewed"] is not True:
   excluded+=1
   if r["kind"] in ("constraint","blocked","open"): excluded_essential+=1
   continue
  if type(r["revision"]) is not int or not 1<=r["revision"]<=revision or type(r["ordinal"]) is not int or r["ordinal"]<0: raise ValueError("invalid provenance")
  t=r["text"]
  if not isinstance(t,str) or not t or len(t)>10000: raise ValueError("invalid text")
  if re.search(r"(?i)(?:bearer\s+\S+|(?:password|contraseña|api[_ -]?key|token|cookie)\s*[:=]\s*\S+|[\w.+-]+@[\w.-]+\.[a-z]{2,})",t):
   excluded+=1
   if r["kind"] in ("constraint","blocked","open"): excluded_essential+=1
   continue
  k=(r["revision"],r["ordinal"])
  if k in clean and clean[k]!=r: raise ValueError("source conflict")
  clean[k]=r
 ordered=sorted(clean.values(),key=lambda r:(priority[r["kind"]],-r["revision"],r["ordinal"]))
 # Budget includes serialized output; omissions are explicit, including essential records.
 out={"project":project,"revision":revision,"records":[],"omitted":0,"omitted_essential":0,"excluded":excluded,"excluded_essential":excluded_essential,"budget_chars":budget}
 for r in ordered:
  row={k:r[k] for k in ("revision","ordinal","kind","text")}
  if len(json.dumps({**out,"records":out["records"]+[row]},ensure_ascii=False))+100<=budget: out["records"].append(row)
  else:
   out["omitted"]+=1
   if r["kind"] in ("constraint","blocked","open"): out["omitted_essential"]+=1
 out["state"]="incomplete" if out["omitted_essential"] or out["excluded_essential"] else "bounded_context"
 return out
