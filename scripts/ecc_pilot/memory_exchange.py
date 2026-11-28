"""Federated memory envelope: references to canonical reviewed knowledge, not a second DB."""
import hashlib,json,re
from .quality_gate import valid_id
KINDS={"constraint","decision","verified_result","open","blocked"}
AGENTS={"chatgpt","codex","goose","igor","work","github_actions"}
SHA=re.compile(r"^[0-9a-f]{64}$")
def digest(d):
 return hashlib.sha256(json.dumps(d,sort_keys=True,ensure_ascii=False,separators=(",",":")).encode()).hexdigest()
def validate_body(body):
 if not isinstance(body,dict) or set(body)!={"schema","project","revision","sender","recipient","records","requires_current_permissions"}:raise ValueError("invalid envelope")
 if type(body["schema"]) is not int or body["schema"]!=1 or not valid_id(body["project"]) or type(body["revision"]) is not int or body["revision"]<1:raise ValueError("invalid identity")
 if body["sender"] not in AGENTS or body["recipient"] not in AGENTS or body["requires_current_permissions"] is not True:raise ValueError("invalid routing or permissions")
 rows=body["records"]
 if not isinstance(rows,list) or len(rows)>100:raise ValueError("invalid records")
 seen=set()
 for r in rows:
  if not isinstance(r,dict) or set(r)!={"revision","ordinal","kind","sha256"}:raise ValueError("only canonical references allowed")
  if type(r["revision"]) is not int or not 1<=r["revision"]<=body["revision"] or type(r["ordinal"]) is not int or r["ordinal"]<0 or r["kind"] not in KINDS or not isinstance(r["sha256"],str) or not SHA.fullmatch(r["sha256"]):raise ValueError("bad reference")
  k=(r["revision"],r["ordinal"])
  if k in seen:raise ValueError("duplicate reference")
  seen.add(k)
 return body
def make(project,revision,sender,recipient,records):
 body=validate_body({"schema":1,"project":project,"revision":revision,"sender":sender,"recipient":recipient,"records":records,"requires_current_permissions":True})
 return {"body":body,"sha256":digest(body)}
def reconcile(envelope,project,recipient,current_revision,canonical_refs):
 """Compare against independently retrieved refs; never import text or permissions."""
 if not isinstance(envelope,dict) or set(envelope)!={"body","sha256"}:raise ValueError("invalid envelope")
 b=validate_body(envelope["body"])
 if digest(b)!=envelope["sha256"]:raise ValueError("integrity mismatch")
 if b["project"]!=project or b["recipient"]!=recipient:raise ValueError("wrong scope or destination")
 if type(current_revision) is not int or current_revision<b["revision"]:raise ValueError("future revision")
 known={(x["revision"],x["ordinal"],x["kind"],x["sha256"]) for x in canonical_refs}
 missing=[{"revision":r["revision"],"ordinal":r["ordinal"]} for r in b["records"] if (r["revision"],r["ordinal"],r["kind"],r["sha256"]) not in known]
 stale=b["revision"]!=current_revision
 return {"state":"recovery_required" if missing or stale else "references_match","stale":stale,"unmatched":missing,"record_count":len(b["records"]),"permissions_transferred":False,"writes":0,"limitation":"Digest is not a signature; canonical authorization and current pending status must be checked."}
