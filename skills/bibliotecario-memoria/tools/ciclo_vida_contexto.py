"""Derived context views and retention proposals; no database or history writes."""
from datetime import datetime, timedelta, timezone
from pathlib import Path
from contextlib import closing
import argparse
import json
import re
import sqlite3

from contexto_operativo import size, headings, SENSITIVE, snapshot
from knowledge_status import pending

ESSENTIAL = {"constraint", "open", "blocked"}
REF_FIELDS = ("revision", "ordinal", "kind", "sha256")
def ref(r):
    return {k:r[k] for k in REF_FIELDS}

def identity(r):
    return (r["revision"], r["ordinal"], r["sha256"])

def retirement(snap, reviews):
    """Explicit, revision-bound proposals; never infer semantic supersession."""
    if reviews is None:
        return set()
    if not isinstance(reviews,dict) or set(reviews)!={"work","revision","retire"} or reviews["work"]!=snap["work"] or reviews["revision"]!=snap["revision"] or not isinstance(reviews["retire"],list):
        raise ValueError("review_scope_or_revision")
    index={identity(r):r for r in snap["records"]}
    retired=set()
    for pair in reviews["retire"]:
        if set(pair)!={"source","replacement"}:
            raise ValueError("invalid_review")
        a,b=pair["source"],pair["replacement"]
        x,y=index.get(identity(a)),index.get(identity(b))
        if x is None or y is None or ref(x)!=a or ref(y)!=b:
            raise ValueError("review_reference_mismatch")
        if x["kind"] not in {"constraint","decision"} or y["kind"]!=x["kind"] or y["revision"]<=x["revision"]:
            raise ValueError("invalid_supersession")
        if identity(x) in retired:
            raise ValueError("duplicate_retirement")
        retired.add(identity(x))
    # Do not hide a chain or a source with no surviving replacement.
    for pair in reviews["retire"]:
        if identity(pair["replacement"]) in retired:
            raise ValueError("retirement_chain_requires_consolidation")
    return retired

def select(snap, reviews=None):
    retired=retirement(snap,reviews)
    # Exact repeated constraints in the same project need not be repeated in context.
    ordered=sorted(snap["records"],key=lambda r:(-r["revision"],r["ordinal"]))
    seen=set(); required=[]; detail=[]; archive=0; duplicates=0
    for r in ordered:
        if identity(r) in retired:
            archive+=1;continue
        k=r["kind"]
        if k=="constraint":
            signature=(k,r["text"])
            if signature in seen:
                duplicates+=1;continue
            seen.add(signature)
        if k in ESSENTIAL or k=="decision":
            required.append(r)
        elif r["revision"]==snap["revision"]:
            detail.append(r)
        else:
            archive+=1
    required.sort(key=lambda r:(0 if r["kind"] in {"open","blocked"} else 1 if r["revision"]==snap["revision"] else 2 if r["kind"]=="constraint" else 3,-r["revision"],r["ordinal"]))
    return required,detail,archive,duplicates

def active(snap,budget=6000,reviews=None):
    if type(budget) is not int or not 1000<=budget<=30000:
        raise ValueError("invalid_budget")
    required,detail,archive,duplicates=select(snap,reviews)
    out={"schema":1,"work":snap["work"],"revision":snap["revision"],
         "mode":"active_review","budget_chars":budget,"state":"incomplete",
         "records":[],"required_count":len(required),"required_missing":0,
         "detail_omitted":0,"archive_count":archive,"exact_duplicates":duplicates,
         "pending_truncated":bool(snap["pending_truncated"]),
         "historical_unreviewed":snap["historical_unreviewed"],
         "requires_current_permission_check":True,"authorization_granted":False}
    # Current phase orientation precedes unreviewed historical conditions.
    current=[r for r in required if r["kind"] in {"open","blocked"} or r["revision"]==snap["revision"]]
    historical=[r for r in required if r not in current]
    for r in current+detail+historical:
        essential= r["kind"] in ESSENTIAL or r["kind"]=="decision"
        row=ref(r)
        t=r["text"]
        # Never substitute a short summary for a required full constraint.
        if SENSITIVE.search(t) or len(t)>10000:
            out["required_missing" if essential else "detail_omitted"]+=1
            continue
        if essential:row["text"]=t
        elif headings(t):row["heading"]=headings(t)
        out["records"].append(row)
        if size(out)+120>budget:
            out["records"].pop()
            out["required_missing" if essential else "detail_omitted"]+=1
    if not out["required_missing"] and not out["pending_truncated"] and not out["historical_unreviewed"]:
        out["state"]="ready_for_review"
    if size(out)>budget:raise ValueError("budget_exceeded")
    return out

def essential_page(snap, offset=0, limit=10, reviews=None):
    if type(offset) is not int or offset<0 or type(limit) is not int or not 1<=limit<=30:
        raise ValueError("invalid_page")
    required,_,_,_=select(snap,reviews)
    rows=[ref(r) for r in required[offset:offset+limit]]
    return {"work":snap["work"],"revision":snap["revision"],"total":len(required),
            "records":rows,"next_offset":offset+len(rows) if offset+len(rows)<len(required) and rows else None,
            "authorization_granted":False}

def record_detail(snap,revision,ordinal,sha256):
    """Expand one exact reference from the same current snapshot."""
    matches=[r for r in snap["records"] if identity(r)==(revision,ordinal,sha256)]
    if len(matches)!=1:raise ValueError("unknown_or_changed_reference")
    r=matches[0]
    if SENSITIVE.search(r["text"]) or len(r["text"])>10000:
        return {"work":snap["work"],"current_revision":snap["revision"],"record":ref(r),
                "state":"local_review_required","authorization_granted":False}
    return {"work":snap["work"],"current_revision":snap["revision"],"record":{**ref(r),"text":r["text"]},
            "state":"reference_expanded","authorization_granted":False}

def timestamp(s):
    v=datetime.fromisoformat(s)
    if v.tzinfo is None:raise ValueError("timezone_required")
    return v.astimezone(timezone.utc)

def retention(entry,as_of):
    """Classify for review; missing evidence protects, never grants deletion."""
    age=(timestamp(as_of)-timestamp(entry["last_activity"])).total_seconds()/86400
    if age<0:raise ValueError("future_activity")
    kind=entry["class"]
    if kind not in {"volatile","purchase_catalog","temporary","experience","redundant","knowledge","sensitive_knowledge","protected","unclassified"}:
        raise ValueError("invalid_class")
    result={"id":entry["id"],"age_days":int(age),"state":"keep","deletion_authorized":False}
    if entry.get("hold") is not False or kind in {"protected","knowledge"}:
        return result
    if kind=="volatile":
        expiry=entry.get("expires_at")
        if expiry is None:result["state"]="review"
        elif timestamp(as_of)>=timestamp(expiry):result["state"]="exclude_stale_from_active"
        return result
    if kind=="purchase_catalog":
        expiry=entry.get("expires_at")
        if age>=2 or (expiry is not None and timestamp(as_of)>=timestamp(expiry)):
            result["state"]="exclude_stale_from_active"
        return result
    if kind=="sensitive_knowledge":
        verified=entry.get("last_verified_at")
        if entry.get("environment_changed") is True or verified is None or timestamp(as_of)-timestamp(verified)>=timedelta(days=180):
            result["state"]="verify_freshness"
        return result
    days={"temporary":7,"experience":30,"redundant":90,"unclassified":30}[kind]
    if age<days:return result
    result["state"]="review"
    if kind=="unclassified":return result
    # An age threshold only starts a review; it never suffices for removal.
    eligible=(age>=(90 if kind in {"experience","redundant"} else 7)
              and entry.get("reviewed") is True
              and entry.get("no_dependencies") is True
              and entry.get("closed") is True
              and entry.get("no_unique_evidence") is True
              and entry.get("value")=="none"
              and (kind!="temporary" or entry.get("reproducible") is True)
              and (kind!="redundant" or (entry.get("replacement_verified") is True
                   and entry.get("replacement_at") is not None
                   and timestamp(as_of)-timestamp(entry["replacement_at"])>=timedelta(days=90))))
    if eligible:result["state"]="propose_removal_review"
    return result

def retention_inventory(db,as_of):
    p=Path(db)
    if p.is_symlink() or not p.is_file():raise ValueError("invalid_database")
    with closing(sqlite3.connect(p.resolve().as_uri()+"?mode=ro",uri=True)) as c:
        c.execute("PRAGMA query_only=ON")
        rows=c.execute("SELECT m.id,m.last_activity,m.consolidated,j.status FROM memories m JOIN jobs j ON j.id=m.job_id").fetchall()
    # Legacy rows have no reviewed value/dependency evidence; do not assume expendability.
    states=[retention({"id":i,"last_activity":at,"class":"unclassified","hold":status!="closed"},as_of) for i,at,_,status in rows]
    return {"as_of":as_of,"items":states,"deletions_performed":0}

def reference_catalog(root,skill,offset=0,limit=5):
    """Index the selected skill's reference headings, not the manual bodies."""
    if type(offset) is not int or offset<0 or type(limit) is not int or not 1<=limit<=20:
        raise ValueError("invalid_page")
    if not isinstance(skill,str) or not re.fullmatch(r"[a-z0-9_-]+",skill):
        raise ValueError("invalid_skill")
    root=Path(root); directory=root/skill/"references"
    if root.is_symlink() or any(p.is_symlink() for p in (root/skill,directory)) or not directory.is_dir():
        raise ValueError("invalid_reference_directory")
    files=sorted(p for p in directory.glob("*.md") if p.is_file() and not p.is_symlink())
    rows=[]
    for p in files[offset:offset+limit]:
        with p.open(encoding="utf-8") as f:header=f.read(4096)
        intro=re.split(r"(?m)^## ",header,maxsplit=1)[0]
        title=re.search(r"(?m)^# (.+)$",intro)
        subtitle=re.search(r"(?m)^\*\*Subtítulo:\*\* (.+)$",intro)
        summary=re.search(r"(?m)^\*\*Resumen:\*\* (.+)$",intro)
        rows.append({"title":title.group(1)[:80] if title else p.stem,
                     "subtitle":subtitle.group(1)[:120] if subtitle else None,
                     "summary":summary.group(1)[:300] if summary else None,
                     "heading_complete":bool(title and subtitle and summary),
                     "manual":str(p.relative_to(root))})
    end=offset+len(rows)
    return {"items":rows,"total":len(files),"next_offset":end if end<len(files) and rows else None,
            "installed_verified":False}

def catalog(root,offset=0,limit=5):
    """Read only front matter and first heading; no detail payload or copied store."""
    if type(offset) is not int or offset<0 or type(limit) is not int or not 1<=limit<=20:
        raise ValueError("invalid_page")
    root=Path(root)
    if not root.is_dir() or root.is_symlink():raise ValueError("invalid_root")
    files=sorted(p for p in root.glob("*/SKILL.md") if not p.is_symlink() and not p.parent.is_symlink())
    rows=[]
    for p in files[offset:offset+limit]:
        with p.open(encoding="utf-8") as f:header=f.read(4096)
        m=re.match(r"\A---\s*\n(.*?)\n---\s*\n",header,re.S)
        if not m:raise ValueError("missing_frontmatter")
        meta=dict(re.findall(r"(?m)^(name|version|description):\s*([^\n]+)",m.group(1)))
        if meta.get("name")!=p.parent.name or not meta.get("description"):raise ValueError("invalid_metadata")
        body=header[m.end():]
        title=re.search(r"(?m)^# (.+)$",body)
        intro=re.split(r"(?m)^## ",body,maxsplit=1)[0]
        subtitle=re.search(r"(?m)^\*\*Subtítulo:\*\* (.+)$",intro)
        summary=re.search(r"(?m)^\*\*Resumen:\*\* (.+)$",intro)
        desc=summary.group(1) if summary else meta["description"]
        rows.append({"id":meta["name"],"title":(title.group(1) if title else meta["name"])[:80],
                     "subtitle":subtitle.group(1)[:120] if subtitle else None,
                     "summary":desc[:300],"summary_truncated":len(desc)>300,
                     "description":meta["description"][:1000],
                     "description_truncated":len(meta["description"])>1000,
                     "version":meta.get("version"),"manual":str(p.relative_to(root)),"installed_verified":False})
    end=offset+len(rows)
    return {"items":rows,"total":len(files),"next_offset":end if end<len(files) and rows else None}

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="op",required=True)
    a=sub.add_parser("active");a.add_argument("database");a.add_argument("work");a.add_argument("--budget",type=int,default=6000);a.add_argument("--review-file")
    a=sub.add_parser("essentials");a.add_argument("database");a.add_argument("work");a.add_argument("--offset",type=int,default=0);a.add_argument("--review-file")
    a=sub.add_parser("detail");a.add_argument("database");a.add_argument("work");a.add_argument("revision",type=int);a.add_argument("ordinal",type=int);a.add_argument("sha256")
    a=sub.add_parser("retention");a.add_argument("database");a.add_argument("--as-of",required=True)
    a=sub.add_parser("catalog");a.add_argument("root");a.add_argument("--offset",type=int,default=0);a.add_argument("--limit",type=int,default=5);a.add_argument("--skill")
    a=p.parse_args()
    if a.op=="retention":out=retention_inventory(a.database,a.as_of)
    elif a.op=="catalog":out=reference_catalog(a.root,a.skill,a.offset,a.limit) if a.skill else catalog(a.root,a.offset,a.limit)
    else:
        s=snapshot(a.database,a.work,pending)
        reviewed=None
        if getattr(a,"review_file",None):
            rp=Path(a.review_file)
            if rp.is_symlink() or not rp.is_file() or rp.stat().st_size>100000:
                raise ValueError("invalid_review_file")
            reviewed=json.loads(rp.read_text(encoding="utf-8"))
        if a.op=="active":out=active(s,a.budget,reviewed)
        elif a.op=="detail":out=record_detail(s,a.revision,a.ordinal,a.sha256)
        else:out=essential_page(s,a.offset,reviews=reviewed)
    print(json.dumps(out,ensure_ascii=False))
