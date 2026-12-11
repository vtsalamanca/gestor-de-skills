"""Structured plan, retry, policy and accounting review. No execution or grant of permissions."""

import re, json, argparse

from pathlib import Path

ID=re.compile(r"^[a-zA-Z0-9][a-zA-Z0-9_.-]{0,79}$")

def valid_id(s):return isinstance(s,str) and bool(ID.fullmatch(s))

def next_steps(phases,states):
 if not isinstance(phases,list) or not phases or not isinstance(states,dict): raise ValueError("invalid plan")
 deps={}
 for phase in phases:
  if not isinstance(phase,dict) or not valid_id(phase.get("id")) or phase["id"] in deps: raise ValueError("duplicate/invalid phase")
  ds=phase.get("depends_on")
  if not isinstance(ds,list) or any(not valid_id(d) for d in ds) or len(set(ds))!=len(ds): raise ValueError("invalid dependencies")
  deps[phase["id"]]=ds
 if any(d not in deps for ds in deps.values() for d in ds): raise ValueError("unknown dependency")
 visiting=set();done=set()
 def visit(k):
  if k in visiting:raise ValueError("dependency cycle")
  if k in done:return
  visiting.add(k)
  for d in deps[k]:visit(d)
  visiting.remove(k);done.add(k)
 for k in deps:visit(k)
 allowed=("pending","passed","failed","blocked","unknown","running")
 if any(k not in deps or v not in allowed for k,v in states.items()):raise ValueError("invalid state")
 s={k:states.get(k,"pending") for k in deps}
 if any(s[k] in ("passed","running") and any(s[d]!="passed" for d in deps[k]) for k in deps):raise ValueError("active or passed phase with unmet dependency")
 ready=[k for k in deps if s[k]=="pending" and all(s[d]=="passed" for d in deps[k])]
 return {"ready":ready,"reconcile":[k for k in deps if s[k]=="unknown"],"blocked":[k for k in deps if s[k] in ("blocked","failed")],"running":[k for k in deps if s[k]=="running"],"waiting":[k for k in deps if s[k]=="pending" and k not in ready],"all_passed":all(v=="passed" for v in s.values())}
def closure(phases,states,receipts,stops):
 """Review a proposed end of turn using declared phase evidence, not model intent."""
 plan=next_steps(phases,states)
 ids={p["id"] for p in phases}
 reasons={"user_action","permission","tool_unavailable","safety","external_dependency","execution_limit"}
 if type(receipts) is not dict or type(stops) is not dict:raise ValueError("invalid closure evidence")
 if any(k not in ids or not isinstance(v,str) or not re.fullmatch(r"[a-f0-9]{64}",v) for k,v in receipts.items()):raise ValueError("invalid receipt")
 if any(k not in plan["blocked"] or v not in reasons for k,v in stops.items()):raise ValueError("invalid stop reason")
 missing=sorted(k for k in ids if states.get(k) in ("passed","blocked","failed") and k not in receipts)
 unexplained=sorted(k for k in plan["blocked"] if k not in stops)
 if plan["reconcile"]:decision="reconcile"
 elif plan["ready"]:decision="continue"
 elif plan["running"]:decision="await_result"
 elif missing or unexplained:decision="review_evidence"
 elif plan["all_passed"]:decision="complete_for_review"
 else:decision="blocked_for_review"
 return {**plan,"decision":decision,"missing_receipts":missing,"unexplained_stops":unexplained,
         "closure_candidate":decision in ("complete_for_review","blocked_for_review"),
         "evidence_verified":False,"automatic_execution":False,
         "limitation":"Declared plan and receipt hashes only; verify coverage, provenance and stop reasons. Cannot intercept or resume a chat."}

def metrics(events):
 if not isinstance(events,list):raise ValueError("invalid events")
 seen={}; totals={}; unknown_cost=0; unknown_duration=0
 for e in events:
  if not isinstance(e,dict) or set(e)!={"id","tool","outcome","duration_ms","cost_micros"} or not valid_id(e["id"]) or not valid_id(e["tool"]):raise ValueError("invalid event")
  if e["outcome"] not in ("passed","failed","blocked","unknown"):raise ValueError("invalid outcome")
  for k in ("duration_ms","cost_micros"):
   v=e[k]
   if v is not None and (type(v) is not int or v<0):raise ValueError("invalid measurement")
  if e["id"] in seen:
   if seen[e["id"]]!=e:raise ValueError("event conflict")
   continue
  seen[e["id"]]=e
  t=totals.setdefault(e["tool"],{"attempts":0,"outcomes":{},"measured_ms":0,"cost_micros_known":0,"unknown_cost":0,"unknown_duration":0})
  t["attempts"]+=1;t["outcomes"][e["outcome"]]=t["outcomes"].get(e["outcome"],0)+1
  if e["duration_ms"] is None:t["unknown_duration"]+=1;unknown_duration+=1
  else:t["measured_ms"]+=e["duration_ms"]
  if e["cost_micros"] is None:t["unknown_cost"]+=1;unknown_cost+=1
  else:t["cost_micros_known"]+=e["cost_micros"]
 return {"tools":totals,"events":len(seen),"unknown_cost":unknown_cost,"unknown_duration":unknown_duration,"cost_complete":unknown_cost==0}

def decide(attempts, hypothesis, max_attempts=3):
 if not valid_id(hypothesis) or type(max_attempts) is not int or not 1<=max_attempts<=10:raise ValueError("invalid policy")
 seen=set()
 for a in attempts:
  if set(a)!={"id","hypothesis","state","reconciled"} or not valid_id(a["id"]) or a["id"] in seen or not valid_id(a["hypothesis"]) or a["state"] not in ("failed","unknown","passed","blocked") or type(a["reconciled"]) is not bool:raise ValueError("invalid attempt")
  seen.add(a["id"])
 if any(a["state"]=="unknown" and not a["reconciled"] for a in attempts):return "reconcile"
 if any(a["state"]=="passed" for a in attempts):return "already_passed"
 if any(a["state"]=="blocked" for a in attempts):return "blocked"
 if len(attempts)>=max_attempts:return "budget_exhausted"
 if any(a["hypothesis"]==hypothesis for a in attempts):return "new_hypothesis_required"
 return "eligible_for_review"

def assess(action,policy):
 if not isinstance(action,dict) or set(action)!={"kind","scope","effect","cost"} or not valid_id(action["kind"]) or not valid_id(action["scope"]) or action["effect"] not in ("read","write","destructive","external") or action["cost"] not in ("zero","included","unknown","paid"):raise ValueError("invalid action")
 if action["cost"] not in ("zero","included"):return "cost_blocked"
 if action["effect"] in ("destructive","external"):return "explicit_authorization_required"
 if (action["kind"],action["scope"],action["effect"]) not in policy:return "not_allowlisted"
 return "eligible_for_review"

def batch(tasks,states,capacity):
 if type(capacity) is not int or not 1<=capacity<=16:raise ValueError("invalid capacity")
 by={}
 for t in tasks:
  if set(t)!={"id","depends_on","resource","effect"} or not valid_id(t["id"]) or t["id"] in by or not valid_id(t["resource"]) or t["effect"] not in ("read","write","external"):raise ValueError("invalid task")
  by[t["id"]]=t
 f=next_steps([{"id":t["id"],"depends_on":t["depends_on"]} for t in tasks],states)
 running=f["running"];used={by[k]["resource"] for k in running+f["reconcile"]}
 if any(by[k]["effect"]!="read" for k in running):return {"selected":[],"state":"wait_exclusive","executed":False}
 selected=[]
 for k in f["ready"]:
  t=by[k]
  if t["effect"]!="read":continue
  if t["resource"] in used or len(running)+len(selected)>=capacity:continue
  used.add(t["resource"]);selected.append(k)
 return {"selected":selected,"manual_mutations":[k for k in f["ready"] if by[k]["effect"]!="read" and by[k]["resource"] not in used],"held_mutations":[k for k in f["ready"] if by[k]["effect"]!="read" and by[k]["resource"] in used],"reconcile":f["reconcile"],"state":"ready" if selected else "no_parallel_read","executed":False}

def validate(phases):
 if not isinstance(phases,list) or not phases:raise ValueError("empty plan")
 criteria=set()
 for p in phases:
  if set(p)!={"id","depends_on","criteria"} or not valid_id(p["id"]) or not isinstance(p["criteria"],list) or not p["criteria"]:raise ValueError("phase without criteria")
  for c in p["criteria"]:
   if set(c)!={"id","evidence_type","required"} or not valid_id(c["id"]) or c["id"] in criteria or c["evidence_type"] not in ("test","readback","external_confirmation","review") or type(c["required"]) is not bool:raise ValueError("invalid criterion")
   criteria.add(c["id"])
  if not any(c["required"] for c in p["criteria"]):raise ValueError("no required criterion")
 flow=next_steps([{"id":p["id"],"depends_on":p["depends_on"]} for p in phases],{})
 return {"phases":len(phases),"criteria":len(criteria),"initial_ready":flow["ready"],"state":"plan_valid_for_review","completed":False}


def coverage(requirements,phases,links):
 """Check explicit requirement-to-criterion links; no inferred satisfaction."""
 graph=validate(phases)
 if type(requirements) is not list or not 1<=len(requirements)<=500 or type(links) is not list or len(links)>5000:raise ValueError("invalid requirements or links")
 req={}
 for r in requirements:
  if type(r) is not dict or set(r)!={"id","required"} or not valid_id(r["id"]) or r["id"] in req or type(r["required"]) is not bool:raise ValueError("invalid requirement")
  req[r["id"]]=r["required"]
 criteria={c["id"]:(p["id"],c["required"]) for p in phases for c in p["criteria"]}
 pairs=set(); mapped={k:set() for k in req}
 for link in links:
  if type(link) is not dict or set(link)!={"requirement","criterion"}:raise ValueError("invalid link")
  a,c=link["requirement"],link["criterion"]
  if not valid_id(a) or not valid_id(c) or a not in req or c not in criteria or (a,c) in pairs:raise ValueError("unknown or duplicate link")
  pairs.add((a,c));mapped[a].add(c)
 used={c for _,c in pairs}
 missing=sorted(k for k,v in req.items() if v and not any(criteria[c][1] for c in mapped[k]))
 optional=sorted(k for k,v in req.items() if not v and not mapped[k])
 unmapped=sorted(c for c,(_,required) in criteria.items() if required and c not in used)
 phases_unmapped=sorted(p["id"] for p in phases if not any(c["id"] in used for c in p["criteria"]))
 return {"state":"gaps" if missing or unmapped or phases_unmapped else "ready_for_review",
         "requirements":len(req),"criteria":graph["criteria"],"links":len(pairs),
         "missing_required":missing,"unmapped_optional":optional,
         "unmapped_required_criteria":unmapped,"unmapped_phases":phases_unmapped,
         "completed":False,"evidence_verified":False,"authorization_granted":False,
         "limitation":"Explicit structural coverage only; semantic alignment and receipts need independent review."}

def main():
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument("action",choices=("next","metrics","retry","policy","parallel","validate","coverage","closure"))
 ap.add_argument("--input",type=Path,required=True)
 a=ap.parse_args()
 try:
  if a.input.is_symlink() or not a.input.is_file() or a.input.stat().st_size>2_000_000:raise ValueError("invalid input")
  d=json.loads(a.input.read_text())
  expected={"closure":{"phases","states","receipts","stops"},"next":{"phases","states"},"metrics":{"events"},"retry":{"attempts","hypothesis","max_attempts"},"policy":{"action","policy"},"parallel":{"tasks","states","capacity"},"validate":{"phases"},"coverage":{"requirements","phases","links"}}
  if not isinstance(d,dict) or set(d)!=expected[a.action]:raise ValueError("invalid request")
  if a.action=="closure":r=closure(**d)
  elif a.action=="next":r=next_steps(**d)
  elif a.action=="metrics":r=metrics(**d)
  elif a.action=="retry":r={"state":decide(**d),"automatic_retry":False}
  elif a.action=="policy":
   if not isinstance(d["policy"],list) or any(not isinstance(x,list) or len(x)!=3 or not valid_id(x[0]) or not valid_id(x[1]) or x[2] not in ("read","write") for x in d["policy"]):raise ValueError("invalid policy")
   r={"state":assess(d["action"],{tuple(x) for x in d["policy"]}),"authorization_granted":False}
  elif a.action=="parallel":r=batch(**d)
  elif a.action=="coverage":r=coverage(**d)
  else:r=validate(**d)
  print(json.dumps(r,ensure_ascii=False));return 0
 except (ValueError,TypeError,KeyError,OSError) as exc:
  print(json.dumps({"state":"invalid_request","error_type":type(exc).__name__}));return 2
if __name__=="__main__":raise SystemExit(main())
