"""Local operational evidence assessment; no action execution or permission grants."""

import re,json,argparse

from pathlib import Path

ID=re.compile(r"^[a-zA-Z0-9][a-zA-Z0-9_.-]{0,79}$")

def valid_id(s):return isinstance(s,str) and bool(ID.fullmatch(s))

"""Correlate allowlisted metadata, without prompts or tool payloads."""
import re
AGENT_DIAGNOSTICS_SHA=re.compile(r"^[a-f0-9]{64}$")
AGENT_DIAGNOSTICS_LAYERS=("connection","authorization","capability","execution","verification","delivery")
AGENT_DIAGNOSTICS_STATES=("passed","failed","blocked","unknown")
def diagnose(events,run):
 if not valid_id(run) or not isinstance(events,list):raise ValueError("invalid run")
 observed={};seen={}
 for e in events:
  if not isinstance(e,dict) or set(e)!={"run","id","layer","state","evidence_sha256"}:raise ValueError("invalid event")
  if e["run"]!=run or not valid_id(e["id"]) or e["layer"] not in AGENT_DIAGNOSTICS_LAYERS or e["state"] not in AGENT_DIAGNOSTICS_STATES or not isinstance(e["evidence_sha256"],str) or not AGENT_DIAGNOSTICS_SHA.fullmatch(e["evidence_sha256"]):raise ValueError("invalid event identity")
  if e["id"] in seen:
   if seen[e["id"]]!=e:raise ValueError("event conflict")
   continue
  seen[e["id"]]=e
  observed.setdefault(e["layer"],set()).add(e["state"])
 rows=[]
 for layer in AGENT_DIAGNOSTICS_LAYERS:
  vals=observed.get(layer,set())
  status="missing" if not vals else next(iter(vals)) if len(vals)==1 else "conflicting"
  rows.append({"layer":layer,"state":status})
 first=next((r for r in rows if r["state"]!="passed"),None)
 return {"run":run,"layers":rows,"first_unresolved":first,"state":"ready_for_review" if first is None else "unresolved","automatic_retry":False,"limitation":"Order of unresolved layers is not proof of root cause."}

"""Deterministic candidate routing; never grants permissions or launches tools."""
AGENT_ROUTER_LEVEL={"unknown":0,"discovered":1,"tested":2,"validated_e2e":3}
def select(requirements,agents):
 if not isinstance(requirements,dict) or set(requirements)!={"capabilities","permissions","minimum","zero_extra_cost"} or requirements["minimum"] not in ("tested","validated_e2e") or requirements["zero_extra_cost"] is not True:raise ValueError("invalid requirements")
 caps,perms=requirements["capabilities"],requirements["permissions"]
 if not isinstance(caps,list) or not caps or not isinstance(perms,list) or not all(valid_id(x) for x in caps+perms):raise ValueError("invalid capability/permission")
 candidates=[];rejected={};seen=set()
 for a in agents:
  if not isinstance(a,dict) or set(a)!={"id","availability","cost","capabilities","permissions","measured_ms"} or not valid_id(a["id"]) or a["id"] in seen:raise ValueError("invalid agent")
  seen.add(a["id"]);why=[]
  if a["availability"]!="available":why.append("availability_unverified")
  if a["cost"] not in ("zero","included"):why.append("cost_unverified_or_paid")
  if not isinstance(a["capabilities"],dict) or any(v not in AGENT_ROUTER_LEVEL for v in a["capabilities"].values()) or not isinstance(a["permissions"],list):raise ValueError("invalid capability inventory")
  if any(AGENT_ROUTER_LEVEL[a["capabilities"].get(c,"unknown")]<AGENT_ROUTER_LEVEL[requirements["minimum"]] for c in caps):why.append("capability_unverified")
  if not set(perms)<=set(a["permissions"]):why.append("permission_missing")
  ms=a["measured_ms"]
  if ms is not None and (type(ms) is not int or ms<0):raise ValueError("invalid latency")
  if why:rejected[a["id"]]=why
  else:candidates.append((ms is None,ms or 0,a["id"]))
 candidates.sort()
 return {"candidates":[x[2] for x in candidates],"rejected":rejected,"state":"candidate_available" if candidates else "blocked","requires_current_permission_check":True,"executed":False}

"""Capability contract: discovery is not execution, and quota is not cost."""
import re
CAPABILITY_MATRIX_LEVELS=("unverified","discovered","configured","tested","validated_e2e")
CAPABILITY_MATRIX_SHA=re.compile(r"^[a-f0-9]{64}$")
def capabilities(requirements,observations):
 if not isinstance(requirements,list) or not isinstance(observations,list):raise ValueError("invalid input")
 required={}
 for r in requirements:
  k=(r.get("surface"),r.get("capability"))
  if not all(isinstance(x,str) and x for x in k) or k in required or r.get("minimum") not in CAPABILITY_MATRIX_LEVELS[1:]:raise ValueError("invalid requirement")
  required[k]=r
 seen={}
 for o in observations:
  k=(o.get("surface"),o.get("capability"))
  if k not in required or k in seen or o.get("level") not in CAPABILITY_MATRIX_LEVELS:raise ValueError("unknown or duplicate observation")
  if o["level"]!="unverified" and (not isinstance(o.get("evidence_sha256"),str) or not CAPABILITY_MATRIX_SHA.fullmatch(o["evidence_sha256"])):raise ValueError("missing evidence digest")
  if o.get("cost") not in ("included","zero","unknown","paid"):raise ValueError("unknown cost classification")
  seen[k]=o
 out=[]
 for k,r in required.items():
  o=seen.get(k,{"level":"unverified","cost":"unknown"})
  met=CAPABILITY_MATRIX_LEVELS.index(o["level"])>=CAPABILITY_MATRIX_LEVELS.index(r["minimum"])
  if r.get("requires_zero_cost") and o["cost"] not in ("included","zero"):met=False
  out.append({"surface":k[0],"capability":k[1],"observed":o["level"],"minimum":r["minimum"],"cost":o["cost"],"met":met})
 return {"matrix":out,"met":sum(x["met"] for x in out),"total":len(out),"all_met":all(x["met"] for x in out),"limitation":"Evidence provenance and meaning require independent validation; no surface inherits another's capabilities."}

"""Check one connector operation's discovery, response and readback separately."""
import re
CONNECTOR_CONTRACT_SHA=re.compile(r"^[a-f0-9]{64}$")
def connector(contract,receipt):
 if set(contract)!={"tool","operation","effect","schema_sha"} or not valid_id(contract["tool"]) or not valid_id(contract["operation"]) or contract["effect"] not in ("read","write") or not isinstance(contract["schema_sha"],str) or not CONNECTOR_CONTRACT_SHA.fullmatch(contract["schema_sha"]):raise ValueError("invalid contract")
 if receipt is None:return {"state":"unverified","replay":False}
 if set(receipt)!={"tool","operation","schema_sha","transport","result","readback","evidence"}:raise ValueError("invalid receipt")
 if any(receipt[k]!=contract[k] for k in ("tool","operation","schema_sha")):return {"state":"contract_mismatch","replay":False}
 if not isinstance(receipt["evidence"],str) or not CONNECTOR_CONTRACT_SHA.fullmatch(receipt["evidence"]):raise ValueError("no evidence")
 if receipt["transport"]!="ok" or receipt["result"]!="ok":return {"state":"reconcile" if contract["effect"]=="write" else "unverified","replay":False}
 if receipt["readback"]!="verified":return {"state":"readback_missing","replay":False}
 return {"state":"ready_for_review","replay":False}

"""Choose bounded local resource profiles from measured capacity, not model claims."""
def resources(available_mib,cpus,requested_mib,workers,reserve_mib=512):
 if any(type(x) is not int or x<0 for x in (available_mib,cpus,requested_mib,workers,reserve_mib)) or cpus<1 or workers<1:raise ValueError("invalid resource measurement")
 reasons=[]
 if requested_mib+reserve_mib>available_mib:reasons.append("memory_budget")
 if workers>cpus:reasons.append("cpu_budget")
 return {"state":"candidate_for_review" if not reasons else "blocked","reasons":reasons,"available_mib":available_mib,"cpus":cpus,"started":False,"limitation":"Requested memory is an estimate, not measured model peak."}

"""Exact capability matching, explicit prerequisites and no automatic installation."""
def specialists(needed,inventory):
 if not isinstance(needed,list) or not needed or not all(valid_id(x) for x in needed):raise ValueError("invalid capabilities")
 out=[];seen=set()
 for s in inventory:
  if set(s)!={"id","capabilities","availability","cost","review"} or not valid_id(s["id"]) or s["id"] in seen or not isinstance(s["capabilities"],list) or not all(valid_id(x) for x in s["capabilities"]):raise ValueError("invalid specialist")
  seen.add(s["id"])
  if not set(needed)<=set(s["capabilities"]):continue
  blockers=[]
  if s["availability"]!="available":blockers.append("availability")
  if s["cost"] not in ("zero","included"):blockers.append("cost")
  if s["review"]!="reviewed":blockers.append("review")
  out.append({"id":s["id"],"blockers":blockers,"state":"candidate_for_review" if not blockers else "held"})
 return {"candidates":out,"installed":False,"activation_verified":False}

"""Cross-review contract, with independently sourced artifacts and explicit disagreement."""
import re
AGENT_REVIEW_SHA=re.compile(r"^[a-f0-9]{64}$")
def review(subject_sha,criteria,reviews):
 if not isinstance(subject_sha,str) or not AGENT_REVIEW_SHA.fullmatch(subject_sha) or not isinstance(criteria,list) or not criteria or not all(valid_id(c) for c in criteria) or len(set(criteria))!=len(criteria):raise ValueError("invalid subject or criteria")
 seen=set();artifacts=set();eligible=[]
 for r in reviews:
  if not isinstance(r,dict) or set(r)!={"reviewer","subject_sha256","artifact_sha256","source_group","verdicts"}:raise ValueError("invalid review")
  if not valid_id(r["reviewer"]) or not valid_id(r["source_group"]) or r["reviewer"] in seen or r["subject_sha256"]!=subject_sha or not isinstance(r["artifact_sha256"],str) or not AGENT_REVIEW_SHA.fullmatch(r["artifact_sha256"]):raise ValueError("invalid reviewer or evidence")
  if not isinstance(r["verdicts"],dict) or set(r["verdicts"])!=set(criteria) or any(v not in ("pass","fail","unknown") for v in r["verdicts"].values()):raise ValueError("invalid verdict")
  seen.add(r["reviewer"])
  if r["artifact_sha256"] in artifacts:raise ValueError("duplicate evidence")
  artifacts.add(r["artifact_sha256"]);eligible.append(r)
 groups={r["source_group"] for r in eligible}
 disagreements=[c for c in criteria if len({r["verdicts"][c] for r in eligible})>1]
 unanimous=len(groups)>=2 and not disagreements and all(r["verdicts"][c]=="pass" for r in eligible for c in criteria)
 return {"reviewers":len(eligible),"source_groups":len(groups),"disagreements":disagreements,"state":"ready_for_independent_review" if unanimous else "unresolved","independence_attested":False,"automatic_approval":False}

"""Score fixed cases without treating missing results or costs as zero."""
import re
AGENT_BENCHMARK_SHA=re.compile(r"^[a-f0-9]{64}$")
def benchmark(cases,agents,runs):
 if not isinstance(cases,dict) or not cases or not isinstance(agents,list) or not agents:raise ValueError("empty benchmark")
 if not all(valid_id(i) and isinstance(h,str) and AGENT_BENCHMARK_SHA.fullmatch(h) for i,h in cases.items()):raise ValueError("invalid cases")
 if not all(valid_id(a) for a in agents) or len(set(agents))!=len(agents):raise ValueError("invalid agents")
 seen={}
 for r in runs:
  if not isinstance(r,dict) or set(r)!={"agent","case","fixture_sha256","outcome","duration_ms","cost_micros","evidence_sha256"}:raise ValueError("invalid run")
  a,c=r["agent"],r["case"]
  if a not in agents or c not in cases or r["fixture_sha256"]!=cases[c] or (a,c) in seen:raise ValueError("different fixture or duplicate run")
  if r["outcome"] not in ("pass","fail","timeout","blocked","unscored"):raise ValueError("invalid result")
  if any(v is not None and (type(v) is not int or v<0) for v in (r["duration_ms"],r["cost_micros"])):raise ValueError("invalid measurement")
  if not isinstance(r["evidence_sha256"],str) or not AGENT_BENCHMARK_SHA.fullmatch(r["evidence_sha256"]):raise ValueError("missing evidence")
  seen[a,c]=r
 result=[]
 for a in agents:
  rows=[seen[a,c] for c in cases if (a,c) in seen]
  scored=[r for r in rows if r["outcome"] in ("pass","fail")]
  result.append({"agent":a,"cases":len(cases),"attempts":len(rows),"scored":len(scored),"passed":sum(r["outcome"]=="pass" for r in scored),"coverage":len(scored)/len(cases),"accuracy_scored":sum(r["outcome"]=="pass" for r in scored)/len(scored) if scored else None,"measured_ms":sum(r["duration_ms"] for r in rows if r["duration_ms"] is not None) if any(r["duration_ms"] is not None for r in rows) else None,"unknown_durations":sum(r["duration_ms"] is None for r in rows),"cost_micros":sum(r["cost_micros"] for r in rows if r["cost_micros"] is not None) if any(r["cost_micros"] is not None for r in rows) else None,"unknown_costs":sum(r["cost_micros"] is None for r in rows),"cost_complete":bool(rows) and all(r["cost_micros"] is not None for r in rows),"comparable":len(scored)==len(cases)})
 return {"agents":result,"ranking_ready":all(r["comparable"] for r in result),"limitation":"No inference of grader independence or actual cost from missing metrics."}

"""Read-only assessment of explicit, redacted configuration inventory."""
def configuration(entries,expected):
 seen=set();groups={};issues=[]
 for e in entries:
  if set(e)!={"id","capability","target","enabled","permission","verified"} or not all(valid_id(e[k]) for k in ("id","capability","target")) or e["id"] in seen or type(e["enabled"]) is not bool or type(e["verified"]) is not bool or e["permission"] not in ("read","write","admin","unknown"):raise ValueError("invalid inventory")
  seen.add(e["id"])
  if e["enabled"]:
   groups.setdefault((e["capability"],e["target"]),[]).append(e["id"])
   if not e["verified"]:issues.append((e["id"],"enabled_unverified"))
   if e["permission"] in ("admin","unknown"):issues.append((e["id"],"permission_review"))
 for k,v in groups.items():
  if len(v)>1:issues.append((sorted(v),"possible_duplicate"))
 for k in expected:
  if k not in groups:issues.append((list(k),"missing_enabled_capability"))
 return {"issues":issues,"entries":len(entries),"automatic_removals":0,"limitation":"Shared capability does not prove redundancy."}

"""Evaluate bounded canary observations; never automatically roll back."""
def canary(required,checks):
 if not isinstance(required,list) or not required or len(set(required))!=len(required) or not all(valid_id(x) for x in required):raise ValueError("invalid canaries")
 seen={}
 for c in checks:
  if set(c)!={"id","status","scope"} or c["id"] not in required or c["id"] in seen or c["status"] not in ("pass","fail","unknown") or c["scope"] not in ("fixture","production"):raise ValueError("invalid check")
  seen[c["id"]]=c
 failed=[i for i in required if i in seen and seen[i]["status"]=="fail"]
 pending=[i for i in required if i not in seen or seen[i]["status"]!="pass" or seen[i]["scope"]!="production"]
 return {"state":"investigate_failure" if failed else "insufficient_production_evidence" if pending else "ready_for_review","failed":failed,"pending":pending,"automatic_rollback":False}

"""Inspect Supervisor metadata without reading reports or changing its SQLite DB."""
import os,sqlite3,re
from contextlib import closing
from pathlib import Path
DELIVERY_AUDIT_STATES=frozenset(("running","succeeded","failed","unknown","not_applied","failed_effects_unknown"))
DELIVERY_AUDIT_HEX=re.compile(r"^[a-f0-9]{64}$")
def audit_ledger(path):
 p=Path(path)
 if p.is_symlink() or not p.is_file():raise ValueError("not a regular ledger")
 if p.stat().st_uid!=os.getuid() or p.stat().st_mode&0o077:raise PermissionError("ledger not private")
 with closing(sqlite3.connect(p.resolve().as_uri()+"?mode=ro",uri=True,timeout=3)) as c:
  c.execute("PRAGMA query_only=ON")
  rows=c.execute("SELECT state, proof_sha, attempts FROM operations").fetchall()
 out={"operations":len(rows),"states":{},"successful_with_hash":0,"successful_without_hash":0,"uncertain":0,"retries":0,"delivery_verified":0}
 for state,proof,attempts in rows:
  if state not in DELIVERY_AUDIT_STATES:state="unrecognized"
  out["states"][state]=out["states"].get(state,0)+1
  if state=="succeeded":
   k="successful_with_hash" if isinstance(proof,str) and DELIVERY_AUDIT_HEX.fullmatch(proof) else "successful_without_hash"
   out[k]+=1
  if state in ("unknown","failed_effects_unknown","running","unrecognized"):out["uncertain"]+=1
  if isinstance(attempts,int) and attempts>1:out["retries"]+=attempts-1
 out["limitation"]="A ledger hash does not prove delivery to a recipient; no personal report or message was opened."
 return out
def delivery_state(expected, stages):
 """Require same run identity and distinct evidence classes, not a sent claim."""
 if not isinstance(expected,str) or not expected:raise ValueError("missing run")
 required={"collection":"source_coverage","report":"artifact_readback","dispatch":"transport_receipt","receipt":"recipient_confirmation"}
 valid={}
 for s in stages:
  if not isinstance(s,dict) or s.get("run")!=expected or s.get("stage") not in required:raise ValueError("wrong run or stage")
  k=s["stage"]
  if k in valid:raise ValueError("duplicate stage")
  h=s.get("sha256")
  valid[k]=s.get("status")=="verified" and s.get("kind")==required[k] and isinstance(h,str) and bool(DELIVERY_AUDIT_HEX.fullmatch(h))
 missing=[k for k in required if not valid.get(k)]
 return {"state":"ready_for_independent_review" if not missing else "unconfirmed","missing":missing,"limitation":"Validate receipt origin and meaning separately; supplied hashes are not independent proof."}


METHOD_CHECKS={"activation","context_recovery","tool_selection","authorization","plan_coverage","execution","verification","delivery","learning"}
METHOD_SOURCES={"native_trace","verified_receipt","artifact","visual","reported"}
def methodology(run,checks,events):
 """Review explicit expected evidence classes; absence is not proof of omission."""
 if not valid_id(run) or type(checks) is not list or not 1<=len(checks)<=len(METHOD_CHECKS) or type(events) is not list or len(events)>1000:raise ValueError("invalid methodology review")
 expected={}
 for x in checks:
  if type(x) is not dict or set(x)!={"check","sources"} or x["check"] not in METHOD_CHECKS or x["check"] in expected or type(x["sources"]) is not list or not x["sources"] or any(s not in METHOD_SOURCES-{"reported"} for s in x["sources"]) or len(set(x["sources"]))!=len(x["sources"]):raise ValueError("invalid expected check")
  expected[x["check"]]=set(x["sources"])
 seen={};observed={k:[] for k in expected}
 for e in events:
  if type(e) is not dict or set(e)!={"run","id","check","state","source","evidence_sha256"} or e["run"]!=run or not valid_id(e["id"]) or e["check"] not in expected or e["state"] not in AGENT_DIAGNOSTICS_STATES or e["source"] not in METHOD_SOURCES or not isinstance(e["evidence_sha256"],str) or not AGENT_DIAGNOSTICS_SHA.fullmatch(e["evidence_sha256"]):raise ValueError("invalid observation")
  if e["id"] in seen:
   if seen[e["id"]]!=e:raise ValueError("event conflict")
   continue
  seen[e["id"]]=e;observed[e["check"]].append(e)
 rows=[]
 for check,allowed in expected.items():
  values=observed[check];eligible=[e for e in values if e["source"] in allowed]
  states={e["state"] for e in eligible}
  status="unobserved" if not values else "insufficient_source" if not eligible else next(iter(states)) if len(states)==1 else "conflicting"
  rows.append({"check":check,"state":status,"eligible_events":[e["id"] for e in eligible],"other_events":len(values)-len(eligible)})
 return {"run":run,"checks":rows,"state":"ready_for_review" if all(r["state"]=="passed" for r in rows) else "unresolved",
         "root_cause_proven":False,"provenance_verified":False,"automatic_retry":False,
         "automatic_approval":False,"authorization_granted":False,
         "limitation":"Declared evidence classes only. Verify provenance and meaning; missing observations are not proof of noncompliance."}

def main():
 ap=argparse.ArgumentParser(description=__doc__)
 actions={"methodology":(methodology,{"run","checks","events"}),"diagnose":(diagnose,{"events","run"}),"route":(select,{"requirements","agents"}),"capabilities":(capabilities,{"requirements","observations"}),"connector":(connector,{"contract","receipt"}),"resources":(resources,{"available_mib","cpus","requested_mib","workers","reserve_mib"}),"specialists":(specialists,{"needed","inventory"}),"review":(review,{"subject_sha","criteria","reviews"}),"benchmark":(benchmark,{"cases","agents","runs"}),"configuration":(configuration,{"entries","expected"}),"canary":(canary,{"required","checks"}),"delivery":(delivery_state,{"expected","stages"})}
 ap.add_argument("action",choices=tuple(actions)+("ledger",))
 ap.add_argument("--input",type=Path,required=True)
 a=ap.parse_args()
 try:
  if a.input.is_symlink() or not a.input.is_file() or a.input.stat().st_size>2_000_000:raise ValueError("invalid input")
  d=json.loads(a.input.read_text())
  if a.action=="ledger":
   if set(d)!={"path"}:raise ValueError("invalid request")
   # Explicit user-authorized path only. The inspector enforces private ownership.
   r=audit_ledger(Path(d["path"]))
  else:
   fn,fields=actions[a.action]
   if not isinstance(d,dict) or set(d)!=fields:raise ValueError("invalid request")
   if a.action=="configuration":d["expected"]=[tuple(x) for x in d["expected"]]
   r=fn(**d)
  print(json.dumps(r,ensure_ascii=False));return 0
 except (ValueError,TypeError,KeyError,OSError) as exc:
  print(json.dumps({"state":"invalid_request","error_type":type(exc).__name__}));return 2
if __name__=="__main__":raise SystemExit(main())
