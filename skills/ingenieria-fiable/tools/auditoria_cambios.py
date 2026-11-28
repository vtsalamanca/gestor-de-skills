"""Offline audit operations, no code execution, extraction or publication."""
import re,json,argparse,importlib.util
from pathlib import Path
_spec=importlib.util.spec_from_file_location("_audit_evidence",Path(__file__).resolve().with_name("control_evidencias.py"))
_module=importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_module)
file_sha=_module.file_sha
valid_id=_module.valid_id


"""Static signal screening; no matched values or code execution."""
import re
RULES={k:re.compile(v,re.I|re.M) for k,v in {
 "download_execute":r"(?:curl|wget)[^\n]{0,500}\|\s*(?:ba)?sh\b|\bnpx\s+(?:-y|--yes)\b",
 "privilege":r"\bsudo\b|\bchmod\s+(?:777|a\+rwx)\b|--privileged",
 "destructive":r"\brm\s+-[a-z]*r[a-z]*f|\bgit\s+(?:reset\s+--hard|clean\s+-[a-z]*f)|\bshutil\.rmtree\s*\(",
 "shell_execution":r"\b(?:eval|exec)\s*\(|shell\s*=\s*True|child_process|subprocess\.",
 "external_network":r"\b(?:fetch|requests\.(?:get|post)|urllib\.request|curl|wget)\b|https?://",
 "secret_handling":r"\b(?:api[_ -]?key|access[_ -]?token|credentials?|password|private[_ -]?key|cookie)\b",
 "permission_override":r"dangerously-skip-permissions|bypassPermissions|--no-sandbox|approval_policy\s*[:=]",
 "external_paid_service":r"api\.anthropic\.com|api\.openai\.com|api\.groq\.com|api\.exa\.ai|api\.stripe\.com|api\.firecrawl\.dev",
 "persistence":r"\b(?:crontab|systemctl|launchctl|schtasks)\b|SessionStart|PreToolUse|PostToolUse|Stop\s*[\"']?\s*:",
}.items()}
def scan(data):
 if b"\0" in data[:8192]: return "binary",{}
 try: s=data.decode("utf-8")
 except UnicodeDecodeError: return "binary",{}
 # Record counts and first 8 line positions only; never emit matched content.
 signals={}
 for name,pattern in RULES.items():
  count=0; lines=[]
  for m in pattern.finditer(s):
   count+=1
   if len(lines)<8: lines.append(s.count("\n",0,m.start())+1)
  if count: signals[name]={"count":count,"lines":lines}
 return "text",signals

"""Offline manifest comparison: exact pins and actual file digests; no installs."""
import re
from pathlib import Path
SUPPLY_CHAIN_SHA=re.compile(r"^[a-f0-9]{64}$")
SUPPLY_CHAIN_COMMIT=re.compile(r"^[a-f0-9]{40}$")
def verify_supply(entries,root):
 seen=set();out=[]
 for e in entries:
  if set(e)!={"id","origin","commit","artifact","sha256"} or not valid_id(e["id"]) or e["id"] in seen:raise ValueError("invalid entry")
  seen.add(e["id"])
  status="verified"
  if not isinstance(e["origin"],str) or not e["origin"].startswith("https://") or not isinstance(e["commit"],str) or not SUPPLY_CHAIN_COMMIT.fullmatch(e["commit"]) or not isinstance(e["sha256"],str) or not SUPPLY_CHAIN_SHA.fullmatch(e["sha256"]):status="unpinned"
  else:
   try:
    if file_sha(root,e["artifact"])!=e["sha256"]:status="digest_mismatch"
   except (OSError,ValueError,TypeError):status="artifact_unavailable"
  out.append({"id":e["id"],"state":status})
 return {"entries":out,"integrity_complete":bool(out) and all(x["state"]=="verified" for x in out),"trust_established":False}
def compare_supply(old,new):
 def index(rows):
  result={}
  for r in rows:
   if r["id"] in result:raise ValueError("duplicate")
   result[r["id"]]=r
  return result
 a,b=index(old),index(new)
 return {"added":sorted(b.keys()-a.keys()),"removed":sorted(a.keys()-b.keys()),"changed":sorted(k for k in a.keys()&b.keys() if a[k]!=b[k]),"origin_changed":sorted(k for k in a.keys()&b.keys() if a[k]["origin"]!=b[k]["origin"])}

"""Static Python import impact using supplied source text. Dynamic imports are uncertain."""
import ast
def impact(sources,changed):
 if not set(changed)<=set(sources):raise ValueError("unknown changed module")
 edges={};uncertain=[]
 for name,source in sources.items():
  tree=ast.parse(source);deps=set()
  for n in ast.walk(tree):
   if isinstance(n,ast.Import):deps.update(x.name for x in n.names)
   elif isinstance(n,ast.ImportFrom):
    if n.level:
     parent=name.split(".")[:-n.level]
     prefix=".".join(parent+([n.module] if n.module else []))
    else:prefix=n.module or ""
    if prefix:deps.add(prefix)
    deps.update(".".join(filter(None,(prefix,x.name))) for x in n.names)
   elif isinstance(n,ast.Call) and ((isinstance(n.func,ast.Name) and n.func.id in ("__import__","import_module","exec","eval")) or (isinstance(n.func,ast.Attribute) and n.func.attr=="import_module")):uncertain.append(name)
  edges[name]={d for d in sources if any(x==d or x.startswith(d+".") for x in deps)}
 affected=set(changed)
 while True:
  more={k for k,v in edges.items() if v&affected}
  if more<=affected:break
  affected|=more
 return {"affected":sorted(affected),"dynamic_uncertainty":sorted(set(uncertain)),"complete":False}

"""Check explicit provenance, supersession, and referenced versions; never delete knowledge."""
import datetime
def freshness(records,versions,today):
 day=datetime.date.fromisoformat(today);seen={};out=[]
 for r in records:
  if set(r)!={"id","component","version","review_by","superseded_by"} or r["id"] in seen:raise ValueError("invalid or duplicate record")
  seen[r["id"]]=r
 for i,r in seen.items():
  reasons=[]
  if r["component"] not in versions:reasons.append("current_version_unknown")
  elif versions[r["component"]]!=r["version"]:reasons.append("version_differs")
  if r["review_by"] is not None and datetime.date.fromisoformat(r["review_by"])<day:reasons.append("review_overdue")
  if r["superseded_by"] is not None:
   target=seen.get(r["superseded_by"])
   reasons.append("supersession_review" if target and target["component"]==r["component"] and target["id"]!=i else "invalid_supersession")
  out.append({"id":i,"signals":reasons,"state":"review_required" if reasons else "no_signal","automatic_invalidation":False})
 return out

"""Assess red/green mutation receipts; no execution or forged proof."""
import re
REGRESSION_EVIDENCE_SHA=re.compile(r"^[a-f0-9]{64}$")
def regressions(baseline,mutants):
 if not isinstance(baseline,dict) or set(baseline)!={"suite_sha","source_sha","outcome"} or not all(isinstance(baseline[k],str) and REGRESSION_EVIDENCE_SHA.fullmatch(baseline[k]) for k in ("suite_sha","source_sha")) or baseline["outcome"] not in ("pass","fail","unknown"):raise ValueError("invalid baseline")
 rows=[];seen=set()
 for m in mutants:
  if set(m)!={"id","suite_sha","source_sha","outcome"} or m["id"] in seen or m["suite_sha"]!=baseline["suite_sha"] or not isinstance(m["source_sha"],str) or not REGRESSION_EVIDENCE_SHA.fullmatch(m["source_sha"]) or m["source_sha"]==baseline["source_sha"] or m["outcome"] not in ("pass","fail","timeout","invalid"):raise ValueError("invalid mutant")
  seen.add(m["id"])
  rows.append({"id":m["id"],"state":"detected" if baseline["outcome"]=="pass" and m["outcome"]=="fail" else "survived" if baseline["outcome"]=="pass" and m["outcome"]=="pass" else "unscored"})
 return {"baseline":baseline["outcome"],"mutants":rows,"detected":sum(r["state"]=="detected" for r in rows),"total":len(rows),"independent_proof":False}

"""Track search hypotheses, distinct source evidence and coverage without browsing."""
import re
RESEARCH_PLAN_SHA=re.compile(r"^[a-f0-9]{64}$")
def research(required,observations):
 if not isinstance(required,list) or not required or len(set(required))!=len(required) or not all(valid_id(x) for x in required):raise ValueError("invalid objectives")
 seen=set();out={k:[] for k in required}
 for r in observations:
  if set(r)!={"objective","source","method","evidence","state"} or r["objective"] not in out or not valid_id(r["source"]) or not valid_id(r["method"]) or r["state"] not in ("confirmed","partial","blocked","unknown") or not isinstance(r["evidence"],str) or not RESEARCH_PLAN_SHA.fullmatch(r["evidence"]):raise ValueError("invalid observation")
  k=(r["objective"],r["source"],r["method"])
  if k in seen:raise ValueError("duplicate observation")
  seen.add(k);out[r["objective"]].append(r)
 rows=[{"objective":k,"confirmed_sources":len({r["source"] for r in v if r["state"]=="confirmed"}),"state":"evidence_present" if any(r["state"]=="confirmed" for r in v) else "unresolved"} for k,v in out.items()]
 return {"objectives":rows,"all_have_evidence":all(r["state"]=="evidence_present" for r in rows),"truth_certified":False}

"""Offline verification of a ZIP and its explicit build manifest."""
import hashlib,re,zipfile
from pathlib import PurePosixPath
RELEASE_MANIFEST_SHA=re.compile(r"^[a-f0-9]{64}$")
def sha(b):return hashlib.sha256(b).hexdigest()
def verify_release(path,manifest):
 if not isinstance(manifest,dict) or not isinstance(manifest.get("files"),dict) or not re.fullmatch(r"[a-f0-9]{40}",str(manifest.get("commit",""))):raise ValueError("invalid manifest")
 expected=manifest["files"];issues=[]
 if any(not isinstance(k,str) or not isinstance(v,str) or not RELEASE_MANIFEST_SHA.fullmatch(v) for k,v in expected.items()):raise ValueError("invalid file map")
 import io
 if path.is_symlink() or not path.is_file():raise ValueError("unsafe archive")
 with path.open("rb") as f:raw=f.read(100_000_001)
 if len(raw)>100_000_000:raise ValueError("archive too large")
 if sha(raw)!=manifest.get("archive",{}).get("sha256"):issues.append("archive_digest")
 # Verify members from the same bytes used for the archive hash.
 with zipfile.ZipFile(io.BytesIO(raw)) as z:
  seen=set();total=0
  for i in z.infolist():
   n=i.filename;pos=PurePosixPath(n)
   if n in seen or pos.is_absolute() or ".." in pos.parts or "\\" in n or re.match(r"^[A-Za-z]:",n) or i.is_dir() or ((i.external_attr>>16)&0o170000) not in (0,0o100000):issues.append("unsafe_or_duplicate_member");continue
   seen.add(n);total+=i.file_size
   if i.file_size>10_000_000 or total>100_000_000:raise ValueError("uncompressed limit")
   if n not in expected or sha(z.read(i))!=expected[n]:issues.append("file_digest")
  if seen!=set(expected) or len(seen)!=manifest.get("file_count"):issues.append("file_set")
 return {"state":"integrity_verified" if not issues else "invalid","files":len(seen),"issues":sorted(set(issues)),"published":False,"authenticity_verified":False}

"""Render an evidence-aware offline portfolio summary, no personal data."""
from html import escape
from collections import Counter
def summarize(rows):
 seen=set();clean=[]
 for r in rows:
  i=r.get("id");status=r.get("status")
  if not valid_id(i) or i in seen or status not in ("pending","pilot_tested","pilot_partial","integrated","homologated"):raise ValueError("invalid roadmap")
  seen.add(i)
  name=r.get("name")
  if not isinstance(name,str) or not name or len(name)>200:raise ValueError("invalid name")
  clean.append({"id":i,"name":name,"status":status})
 return {"total":len(clean),"counts":dict(Counter(r["status"] for r in clean)),"items":clean,"all_homologated":bool(clean) and all(r["status"]=="homologated" for r in clean)}
def render(data):
 rows="".join("<tr><td>"+escape(r["id"])+"</td><td>"+escape(r["name"])+"</td><td>"+escape(r["status"])+"</td></tr>" for r in data["items"])
 return '<!doctype html><html lang="es"><meta charset="utf-8"><title>ECC — estado local</title><style>body{font:16px system-ui;margin:2rem;max-width:1000px}table{border-collapse:collapse;width:100%}td,th{padding:.65rem;border-bottom:1px solid #bbb;text-align:left}</style><h1>ECC — estado local</h1><p>Un prototipo probado no equivale a homologación.</p><table><thead><tr><th>ID</th><th>Mejora</th><th>Estado declarado</th></tr></thead><tbody>'+rows+'</tbody></table></html>'


def main():
 ap=argparse.ArgumentParser(description=__doc__)
 actions={"impact":(impact,{"sources","changed"}),"freshness":(freshness,{"records","versions","today"}),"regressions":(regressions,{"baseline","mutants"}),"research":(research,{"required","observations"}),"compare_supply":(compare_supply,{"old","new"}),"dashboard":(summarize,{"rows"})}
 ap.add_argument("action",choices=tuple(actions)+("scan","verify_supply","release","html"))
 ap.add_argument("--input",type=Path,required=True)
 ap.add_argument("--root",type=Path)
 a=ap.parse_args()
 try:
  if a.input.is_symlink() or not a.input.is_file() or a.input.stat().st_size>20_000_000:raise ValueError("invalid input")
  d=json.loads(a.input.read_text())
  if not isinstance(d,dict):raise ValueError("invalid request")
  if a.action=="scan":
   if set(d)!={"sources"} or not isinstance(d["sources"],dict):raise ValueError("invalid scan request")
   if any(not valid_id(k) or not isinstance(v,str) for k,v in d["sources"].items()):raise ValueError("invalid sources")
   r={k:{"type":t,"signals":s} for k,v in d["sources"].items() for t,s in [scan(v.encode())]}
  elif a.action=="verify_supply":
   if set(d)!={"entries"} or a.root is None:raise ValueError("missing root")
   r=verify_supply(d["entries"],a.root)
  elif a.action=="release":
   if set(d)!={"path","manifest"} or a.root is None:raise ValueError("invalid release request")
   rel=Path(d["path"])
   if rel.is_absolute() or ".." in rel.parts:raise ValueError("unsafe path")
   path=a.root/rel
   if any((a.root.joinpath(*rel.parts[:i])).is_symlink() for i in range(1,len(rel.parts)+1)) or not path.is_file():raise ValueError("unsafe archive")
   r=verify_release(path,d["manifest"])
  elif a.action=="html":
   if set(d)!={"rows"}:raise ValueError("invalid request")
   print(render(summarize(d["rows"])));return 0
  else:
   fn,fields=actions[a.action]
   if set(d)!=fields:raise ValueError("invalid request")
   r=fn(**d)
  print(json.dumps(r,ensure_ascii=False));return 0
 except (ValueError,TypeError,KeyError,OSError,SyntaxError,zipfile.BadZipFile) as exc:
  print(json.dumps({"state":"invalid_request","error_type":type(exc).__name__}));return 2
if __name__=="__main__":raise SystemExit(main())
