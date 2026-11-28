"""Validate a bounded traversal against a known page count and distinct stable IDs."""
from .quality_gate import valid_id
import re
SHA=re.compile(r"^[a-f0-9]{64}$")
def coverage(expected_pages,expected_count,pages):
 if type(expected_pages) is not int or not 1<=expected_pages<=10000 or type(expected_count) is not int or expected_count<0:raise ValueError("invalid expected counts")
 seen=set();ids=set();issues=[]
 for p in pages:
  if set(p)!={"page","state","ids","evidence"} or type(p["page"]) is not int or not 1<=p["page"]<=expected_pages or p["page"] in seen or p["state"] not in ("verified","partial","blocked","error") or not isinstance(p["ids"],list) or not all(valid_id(x) for x in p["ids"]) or not isinstance(p["evidence"],str) or not SHA.fullmatch(p["evidence"]):raise ValueError("invalid page")
  seen.add(p["page"])
  if p["state"]!="verified":issues.append("unverified_page:"+str(p["page"]))
  for i in p["ids"]:
   if i in ids:issues.append("duplicate_id:"+i)
   ids.add(i)
 missing=sorted(set(range(1,expected_pages+1))-seen)
 if missing:issues.append("missing_pages")
 if len(ids)!=expected_count:issues.append("count_mismatch")
 return {"state":"ready_for_coverage_review" if not issues else "incomplete","unique_ids":len(ids),"missing_pages":missing,"issues":issues,"source_truth_certified":False}
