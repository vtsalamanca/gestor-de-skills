"""Compare normalized source snapshots; disappearance requires full comparable coverage."""
import re
ID=re.compile(r'^[a-zA-Z0-9][a-zA-Z0-9_.-]{0,79}$')
def valid_id(s):return isinstance(s,str) and bool(ID.fullmatch(s))
import hashlib,json
from datetime import datetime
def digest(record):return hashlib.sha256(json.dumps(record,ensure_ascii=False,sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()
def delta(old,new):
 for x in (old,new):
  if set(x)!={"source","scope","schema","coverage","items","captured_at"} or not all(valid_id(x[k]) for k in ("source","scope","schema")) or x["coverage"] not in ("complete","partial","unknown") or not isinstance(x["items"],dict) or not all(valid_id(k) for k in x["items"]):raise ValueError("invalid snapshot")
 if any(old[k]!=new[k] for k in ("source","scope","schema")):raise ValueError("incomparable snapshots")
 times=[datetime.fromisoformat(x["captured_at"]) for x in (old,new)]
 if any(t.tzinfo is None for t in times) or times[1]<=times[0]:raise ValueError("snapshots not chronologically comparable")
 a,b=old["items"],new["items"]
 comparable=old["coverage"]==new["coverage"]=="complete"
 added=sorted(b.keys()-a.keys());changed=sorted(k for k in a.keys()&b.keys() if digest(a[k])!=digest(b[k]))
 missing=sorted(a.keys()-b.keys())
 return {"added":added,"changed":changed,"absent_in_complete_snapshot":missing if comparable else [],"unconfirmed_absence":[] if comparable else missing,"coverage_complete":comparable,"no_changes_verified":comparable and not (added or changed or missing)}

def main():
 import argparse
 from pathlib import Path
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument("--input",type=Path,required=True)
 args=p.parse_args()
 try:
  if args.input.is_symlink() or not args.input.is_file() or args.input.stat().st_size>20_000_000:raise ValueError("invalid input")
  d=json.loads(args.input.read_text())
  if set(d)!={"old","new"}:raise ValueError("invalid request")
  result=delta(d["old"],d["new"])
  result["no_changes_under_declared_coverage"]=result.pop("no_changes_verified")
  result["source_coverage_independently_verified"]=False
  result["state"]="comparison_only"
  print(json.dumps(result,ensure_ascii=False));return 0
 except (OSError,ValueError,TypeError,KeyError) as exc:
  print(json.dumps({"state":"invalid_request","error_type":type(exc).__name__}));return 2
if __name__=="__main__":raise SystemExit(main())
