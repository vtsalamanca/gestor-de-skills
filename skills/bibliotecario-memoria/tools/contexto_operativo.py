"""Compact, scoped Bibliotecario packets. Read-only; no new memory store or delegated authority."""
from contextlib import closing
import hashlib,json,re,sqlite3
from pathlib import Path

ID=re.compile(r"^[a-zA-Z0-9_.-]{1,100}$")
SENSITIVE=re.compile(r"(?i)(?:sk-(?:proj-|live-)?[\w-]{8,}|ghp_[\w-]{10,}|bearer\s+\S+|(?:password|contrase[nñ]a|api[_-]?key|cookie|(?:access[_-]?)?token|secret)\s*[:=]\s*\S+|[\w.+-]+@[\w.-]+\.[a-z]{2,})")
PRIORITY={"constraint":0,"blocked":1,"open":2,"decision":3,"verified_result":4,"failure":5}
AGENTS={"chatgpt","codex","goose","igor","work","github_actions"}

def digest(obj):
    return hashlib.sha256(json.dumps(obj,sort_keys=True,ensure_ascii=False,separators=(",",":"),allow_nan=False).encode()).hexdigest()

def size(obj):
    return len(json.dumps(obj,ensure_ascii=False,separators=(",",":"),allow_nan=False))

def snapshot(db_path, work, pending_reader):
    if not isinstance(work,str) or not ID.fullmatch(work):
        raise ValueError("invalid_work")
    db_path=Path(db_path)
    if db_path.is_symlink() or not db_path.is_file():
        raise ValueError("invalid_database")
    # Current pending state is queried through the canonical resolver; compare twice.
    before=pending_reader(db_path,work,limit=100)
    if before.get("status")=="not_found":
        raise ValueError("unknown_work")
    with closing(sqlite3.connect(db_path.resolve().as_uri()+"?mode=ro",uri=True,timeout=5)) as c:
        c.execute("PRAGMA query_only=ON")
        c.execute("BEGIN")
        job=c.execute("SELECT revision FROM jobs WHERE id=?",(work,)).fetchone()
        if not job or type(job[0]) is not int or job[0]<1:
            raise ValueError("unknown_revision")
        rev=job[0]
        rows=c.execute("SELECT revision,content FROM checkpoints WHERE job_id=? ORDER BY revision",(work,)).fetchall()
        if len(rows)>10000:
            raise ValueError("checkpoint_limit")
    after=pending_reader(db_path,work,limit=100)
    if before!=after or after.get("work")!=work or after.get("latest_revision")!=rev:
        raise ValueError("snapshot_changed")
    pending={}
    for a in after.get("pending_actions",[]):
        if a.get("status") in ("open","blocked"):
            pending[(a["revision"],a["ordinal"])]=a
    found=set()
    records=[]
    for n,raw in rows:
        entries=json.loads(raw)
        if type(n) is not int or not 1<=n<=rev or not isinstance(entries,list):
            raise ValueError("invalid_checkpoint")
        for ordinal,e in enumerate(entries):
            if not isinstance(e,dict) or not isinstance(e.get("text"),str):
                raise ValueError("invalid_entry")
            k=e.get("kind")
            if (n,ordinal) in pending:
                a=pending[n,ordinal]
                if k!="next_action" or e["text"]!=a["text"]:
                    raise ValueError("pending_mismatch")
                k=a["status"]
                found.add((n,ordinal))
            if k not in PRIORITY:
                continue
            records.append({"revision":n,"ordinal":ordinal,"kind":k,"sha256":digest(e),"text":e["text"]})
    if found!=set(pending):
        raise ValueError("missing_pending_reference")
    return {"work":work,"revision":rev,"records":records,"pending_truncated":after.get("truncated") is not False,
            "historical_unreviewed":after.get("historical_unreviewed_count")}

def compact(snap,budget=6000,include_text=False):
    if type(budget) is not int or not 500<=budget<=30000 or type(include_text) is not bool:
        raise ValueError("invalid_budget")
    records=sorted(snap["records"],key=lambda r:(PRIORITY[r["kind"]],-r["revision"],r["ordinal"]))
    out={"schema":1,"work":snap["work"],"revision":snap["revision"],"mode":"local_text" if include_text else "references",
         "records":[],"budget_chars":budget,"omitted":0,"essential_omitted":0,"redacted":0,
         "pending_truncated":snap["pending_truncated"],"historical_unreviewed":snap["historical_unreviewed"],
         "requires_current_permission_check":True,"historical_constraints_need_review":True,"state":"incomplete"}
    for r in records:
        essential=r["kind"] in ("constraint","open","blocked")
        ref={k:v for k,v in r.items() if k!="text"}
        if include_text:
            if SENSITIVE.search(r["text"]) or len(r["text"])>10000:
                out["redacted"]+=1;out["omitted"]+=1;out["essential_omitted"]+=int(essential)
                continue
            ref["text"]=r["text"]
        out["records"].append(ref)
        # Reserve characters for omission counters and state changes.
        if size(out)+80>budget:
            out["records"].pop();out["omitted"]+=1;out["essential_omitted"]+=int(essential)
    out["state"]="incomplete" if out["essential_omitted"] or out["pending_truncated"] or out["historical_unreviewed"] else "ready_for_review"
    if size(out)>budget:raise ValueError("budget_exceeded")
    return out

def handoff(packet,sender,recipient):
    fields={"schema","work","revision","mode","records","budget_chars","omitted","essential_omitted","redacted","pending_truncated","historical_unreviewed","requires_current_permission_check","historical_constraints_need_review","state"}
    if not isinstance(packet,dict) or set(packet)!=fields or sender not in AGENTS or recipient not in AGENTS or packet["mode"]!="references" or packet["requires_current_permission_check"] is not True:
        raise ValueError("reference_only_handoff")
    if packet["schema"]!=1 or not isinstance(packet["work"],str) or not ID.fullmatch(packet["work"]) or type(packet["revision"]) is not int or packet["revision"]<1:
        raise ValueError("invalid_reference_identity")
    if type(packet["budget_chars"]) is not int or not 500<=packet["budget_chars"]<=30000 or any(type(packet[k]) is not int or packet[k]<0 for k in ("omitted","essential_omitted","redacted","historical_unreviewed")):
        raise ValueError("invalid_reference_budget")
    if type(packet["pending_truncated"]) is not bool or packet["historical_constraints_need_review"] is not True or packet["state"] not in ("incomplete","ready_for_review") or not isinstance(packet["records"],list) or size(packet)>packet["budget_chars"]:
        raise ValueError("invalid_reference_packet")
    seen=set()
    for r in packet["records"]:
        if not isinstance(r,dict) or set(r)!={"revision","ordinal","kind","sha256"} or type(r["revision"]) is not int or not 1<=r["revision"]<=packet["revision"] or type(r["ordinal"]) is not int or r["ordinal"]<0 or r["kind"] not in PRIORITY or not isinstance(r["sha256"],str) or not re.fullmatch(r"[a-f0-9]{64}",r["sha256"]):
            raise ValueError("invalid_reference")
        key=r["revision"],r["ordinal"]
        if key in seen:raise ValueError("duplicate_reference")
        seen.add(key)
    body={"packet":packet,"sender":sender,"recipient":recipient}
    return {"body":body,"sha256":digest(body)}

def reconcile(envelope,snap,recipient):
    if not isinstance(envelope,dict) or set(envelope)!={"body","sha256"} or digest(envelope["body"])!=envelope["sha256"]:
        raise ValueError("invalid_envelope")
    body=envelope["body"]
    if set(body)!={"packet","sender","recipient"} or body["recipient"]!=recipient or recipient not in AGENTS:
        raise ValueError("wrong_recipient")
    packet=body["packet"]
    handoff(packet,body["sender"],recipient)
    if packet["work"]!=snap["work"]:
        raise ValueError("wrong_work")
    current={(r["revision"],r["ordinal"],r["kind"],r["sha256"]) for r in snap["records"]}
    unmatched=sum((r["revision"],r["ordinal"],r["kind"],r["sha256"]) not in current for r in packet["records"])
    stale=packet["revision"]!=snap["revision"]
    expected=compact(snap,packet["budget_chars"],False)
    incomplete=expected["state"]!="ready_for_review" or packet!=expected
    return {"state":"recovery_required" if stale or unmatched or incomplete else "references_match",
            "stale":stale,"unmatched":unmatched,"incomplete":incomplete,"permissions_transferred":False,"writes":0}

def headings(text):
    """Explicit local summary, never guessed from legacy free text."""
    lines=text.splitlines()
    labels=("Título: ","Subtítulo: ","Resumen: ")
    limits=(80,120,300)
    if len(lines)<4 or lines[3]!="":
        return None
    values=[]
    for line,label,limit in zip(lines,labels,limits):
        if not line.startswith(label):return None
        value=line[len(label):].strip()
        if not 1<=len(value)<=limit or not value.isprintable() or SENSITIVE.search(value):
            return None
        values.append(value)
    return dict(zip(("title","subtitle","summary"),values))


def preview(snap,budget=2000):
    """Local orientation only; never handoff, execution or full history."""
    out=compact(snap,budget,False)
    out["mode"]="preview"
    out["state"]="orientation_only"
    index={(r["revision"],r["ordinal"],r["sha256"]):r for r in snap["records"]}
    for ref in out["records"]:
        key=(ref["revision"],ref["ordinal"],ref["sha256"])
        head=headings(index[key]["text"])
        if head:
            ref["heading"]=head
            if size(out)>budget:del ref["heading"]
    if size(out)>budget:raise ValueError("budget_exceeded")
    return out
