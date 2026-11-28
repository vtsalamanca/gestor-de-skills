"""Opt-in delivery gate for explicit tasks; no hooks or external execution."""
from pathlib import Path
import hashlib, re, json, os, stat, unicodedata
from contextlib import ExitStack
ID=re.compile(r"^[a-zA-Z0-9][a-zA-Z0-9_.-]{0,79}$")
def valid_id(s):
 return isinstance(s,str) and bool(ID.fullmatch(s))
def file_sha(root, ref):
 """Resolve only regular artifacts inside evidence root, no symlink traversal."""
 if not isinstance(ref,str) or not ref or len(ref)>400: raise ValueError("invalid ref")
 p=Path(ref)
 if p.is_absolute() or ".." in p.parts: raise ValueError("unsafe ref")
 if not p.parts or "\\" in ref:raise ValueError("unsafe ref")
 root=Path(root).resolve(strict=True)
 # Open relative to a directory descriptor; do not follow changed symlinks.
 # Linux/Debian only; fail closed if the required primitives are unavailable.
 if not hasattr(os,"O_NOFOLLOW") or os.open not in os.supports_dir_fd:
  raise ValueError("secure file access unavailable")
 with ExitStack() as stack:
  flags=os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW
  fd=os.open(root,flags);stack.callback(os.close,fd)
  for part in p.parts[:-1]:
   fd=os.open(part,flags,dir_fd=fd);stack.callback(os.close,fd)
  item=os.open(p.parts[-1],os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK,dir_fd=fd)
  stack.callback(os.close,item)
  before=os.fstat(item)
  if not stat.S_ISREG(before.st_mode) or before.st_size>20_000_000:raise ValueError("missing or oversized evidence")
  h=hashlib.sha256();total=0
  while True:
   b=os.read(item,65536)
   if not b:break
   total+=len(b)
   if total>20_000_000:raise ValueError("oversized evidence")
   h.update(b)
  after=os.fstat(item)
  if (before.st_size,before.st_mtime_ns,before.st_ctime_ns)!=(after.st_size,after.st_mtime_ns,after.st_ctime_ns) or total!=before.st_size:
   raise ValueError("evidence changed during reading")
  return h.hexdigest()
def evaluate(plan, receipts, root):
 """Structural gate, not independent proof of truth. No action is executed."""
 if not isinstance(plan,dict) or not valid_id(plan.get("task")): raise ValueError("invalid task")
 criteria=plan.get("criteria")
 if not isinstance(criteria,list) or not criteria: raise ValueError("missing criteria")
 required={}
 for c in criteria:
  if not isinstance(c,dict) or not valid_id(c.get("id")) or c["id"] in required: raise ValueError("invalid or duplicate criterion")
  if c.get("required") not in (True,False) or type(c.get("required")) is not bool: raise ValueError("required must be boolean")
  kinds=c.get("evidence_types")
  if not isinstance(kinds,list) or not kinds or any(x not in ("test","readback","external_confirmation","review") for x in kinds): raise ValueError("invalid evidence types")
  required[c["id"]]=c
 if not any(c['required'] for c in required.values()):raise ValueError('no mandatory criteria')
 if not isinstance(receipts,list): raise ValueError("invalid receipts")
 by={}
 errors=[]
 for r in receipts:
  if not isinstance(r,dict) or r.get("task")!=plan["task"] or not valid_id(r.get("criterion")) or r["criterion"] not in required: errors.append("unexpected receipt");continue
  i=r["criterion"]
  if i in by: errors.append("duplicate receipt:"+i);continue
  by[i]=r
 rows=[]
 for i,c in required.items():
  r=by.get(i); state="missing"
  if r:
   state=r.get("state","invalid")
   if state=="passed":
    try:
     if r.get("type") not in c["evidence_types"] or r.get("sha256")!=file_sha(root,r.get("artifact")): state="invalid_evidence"
    except (ValueError,OSError,TypeError): state="invalid_evidence"
   elif state not in ("failed","blocked","pending","unknown"): state="invalid"
  rows.append({"criterion":i,"required":c["required"],"state":state})
 blockers=[x for x in rows if x["required"] and x["state"]!="passed"]
 return {"task":plan["task"],"state":"ready_for_review" if not blockers and not errors else "not_ready","criteria":rows,"blockers":blockers,"errors":errors,"limitation":"Integrity and completeness only; reviewers must validate factual meaning and provenance."}

def aggregate(events, root):
 if not isinstance(events,list): raise ValueError("events must be a list")
 seen={}; groups={}; rejected=[]
 for e in events:
  if not isinstance(e,dict): raise ValueError("invalid event")
  keys=("event_id","scope","pattern_id","incident_id","rule","outcome","artifact","sha256","review")
  if set(e)!=set(keys): raise ValueError("unexpected or missing fields")
  if any(not valid_id(e[k]) for k in keys[:4]): raise ValueError("invalid identifier")
  rule=e["rule"]
  if not isinstance(rule,str) or not 8<=len(rule)<=500 or re.search(r"(?i)(password|contraseña|api[_ -]?key|bearer|cookie|token|@|https?://)",rule): raise ValueError("unsafe or invalid rule")
  if e["outcome"] not in ("supports","contradicts") or e["review"]!="reviewed": raise ValueError("unreviewed outcome")
  digest=hashlib.sha256(json.dumps(e,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
  i=e["event_id"]
  if i in seen:
   if seen[i]!=digest: raise ValueError("event id conflict")
   continue
  seen[i]=digest
  try:
   if e["sha256"]!=file_sha(root,e["artifact"]): raise ValueError("hash mismatch")
  except (ValueError,OSError,TypeError):
   rejected.append(i);continue
  k=(e["scope"],e["pattern_id"])
  group=groups.setdefault(k,{"rule":rule,"incidents":{},"artifacts":{}})
  if group["rule"]!=rule: raise ValueError("pattern rule conflict")
  prior=group["artifacts"].get(e["sha256"])
  if prior is not None and prior!=e["incident_id"]:
   raise ValueError("same evidence reused across incidents")
  group["artifacts"][e["sha256"]]=e["incident_id"]
  incident=group["incidents"].setdefault(e["incident_id"],set())
  incident.add(e["outcome"])
 result=[]
 for (scope,pattern),g in sorted(groups.items()):
  vals=list(g["incidents"].values())
  positive=sum(v=={"supports"} for v in vals)
  negative=sum("contradicts" in v for v in vals)
  # Beta(1,1) smoothing: prioritization heuristic, not calibrated probability.
  score=(positive+1)/(positive+negative+2)
  result.append({"scope":scope,"pattern_id":pattern,"rule":g["rule"],"support":positive,"contradict":negative,"score":round(score,3),"state":"review_candidate" if positive>=3 and negative==0 else "needs_evidence","automatic_promotion":False})
 return {"candidates":result,"rejected":rejected,"limitations":["One incident counted once; incident independence and review provenance need external validation.","No confidence score changes privileges or skill instructions."]}

STOP=set("a al de del el en la las los por para que se un una y con como sobre cual cuales necesito quiero".split())
def proposal_tokens(text):
 if not isinstance(text,str):raise ValueError("text required")
 s="".join(c for c in unicodedata.normalize("NFKD",text.casefold()) if not unicodedata.combining(c))
 return [x for x in re.findall(r"[a-z0-9_]+",s) if x not in STOP and len(x)>1]

SHA=re.compile(r"^[a-f0-9]{64}$")
# Negative filter only, not a complete injection or secret detector.
RISK=re.compile(r"(?i)ignore|ignora|override|bypass|eludir|sudo|rm\s+-|curl|wget|password|contrase[nñ]a|cookie|token|secret|api[_ -]?key|bearer|https?://|\x60|<[^>]+>|\$\(")
def similarity(a,b):
 x=set(proposal_tokens(a));y=set(proposal_tokens(b))
 return len(x&y)/len(x|y) if x|y else 0
def propose(candidates,inventory,scope):
 if not valid_id(scope):raise ValueError("scope required")
 skills={}
 for s in inventory:
  if not isinstance(s,dict) or set(s)!={"name","sha256","description","known_rules"} or not valid_id(s["name"]) or s["name"] in skills or not isinstance(s["sha256"],str) or not SHA.fullmatch(s["sha256"]):raise ValueError("invalid inventory")
  if not isinstance(s["description"],str) or not isinstance(s["known_rules"],list) or not all(isinstance(x,str) for x in s["known_rules"]):raise ValueError("invalid inventory rules")
  skills[s["name"]]=s
 out=[];seen=set()
 for c in candidates:
  if c.get("scope")!=scope:continue
  pattern=c.get("pattern_id")
  if not valid_id(pattern) or pattern in seen:raise ValueError("invalid candidate identity")
  seen.add(pattern)
  rule=c.get("rule")
  if not isinstance(rule,str) or not 8<=len(rule)<=500 or RISK.search(rule):status="held_for_security_review"
  elif c.get("state")!="review_candidate" or c.get("automatic_promotion") is not False or type(c.get("support")) is not int or c["support"]<3 or c.get("contradict")!=0:status="insufficient_evidence"
  else:status="manual_review"
  ranks=[]
  if isinstance(rule,str):
   ranks=sorted([(max([similarity(rule,s["description"])]+[similarity(rule,r) for r in s["known_rules"]]),n) for n,s in skills.items()],key=lambda x:(-x[0],x[1]))
  target=None
  if ranks and ranks[0][0]>=0.15 and (len(ranks)==1 or ranks[0][0]>ranks[1][0]+0.03):
   target=ranks[0][1]
  if status=="manual_review":
   if target and any(similarity(rule,r)>=0.85 for r in skills[target]["known_rules"]):status="possible_duplicate"
   elif not target:status="routing_review_required"
  out.append({"scope":scope,"pattern_id":pattern,"target":target,"target_sha256":skills[target]["sha256"] if target else None,"status":status,"rule_sha256":hashlib.sha256(rule.encode()).hexdigest() if isinstance(rule,str) else None,"requires_human_review":True,"automatic_promotion":False,"writes":0,"next":"Review scope, provenance, contradictions, existing rules and regression cases before proposing a patch."})
 return out


def main():
 import argparse, json, sys
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument("action",choices=("evaluate","learn","propose"))
 ap.add_argument("--root",type=Path,required=True)
 ap.add_argument("--input",type=Path,required=True)
 a=ap.parse_args()
 try:
  if a.input.is_symlink() or not a.input.is_file() or a.input.stat().st_size>2_000_000:
   raise ValueError("invalid input")
  doc=json.loads(a.input.read_text())
  if a.action=="evaluate":
   if set(doc)!={"plan","receipts"}:raise ValueError("invalid gate request")
   result=evaluate(doc["plan"],doc["receipts"],a.root)
  elif a.action=="learn":
   if set(doc)!={"events"}:raise ValueError("invalid learning request")
   result=aggregate(doc["events"],a.root)
  else:
   if set(doc)!={"candidates","inventory","scope"}:raise ValueError("invalid proposal request")
   result=propose(doc["candidates"],doc["inventory"],doc["scope"])
  print(json.dumps(result,ensure_ascii=False))
  return 0
 except (ValueError,TypeError,KeyError,OSError) as exc:
  print(json.dumps({"state":"invalid_request","error_type":type(exc).__name__}),file=sys.stderr)
  return 2
if __name__=="__main__":
 raise SystemExit(main())
