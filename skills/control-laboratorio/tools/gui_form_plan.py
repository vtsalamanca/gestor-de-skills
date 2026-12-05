"""Prepare and verify non-sensitive form drafts. Never controls a browser or grants permission."""
import datetime
import re
FIELD=re.compile(r"^[A-Za-z][A-Za-z0-9_.-]{0,63}$")
def _value(kind,v):
    if kind in ("text","select"):
        if type(v) is not str or len(v)>12000 or "\x00" in v:
            raise ValueError("invalid text")
        return v
    if kind=="attachment" and type(v) is dict and set(v)=={"name","size","sha256"}:
        if type(v["name"]) is str and FIELD.fullmatch(v["name"]) and type(v["size"]) is int and v["size"]>=0 and type(v["sha256"]) is str and re.fullmatch(r"[a-f0-9]{64}",v["sha256"]):return dict(v)
    if kind=="checkbox" and type(v) is bool:return v
    if kind=="date" and type(v) is str:
        if datetime.date.fromisoformat(v).isoformat()==v:return v
    raise ValueError("invalid field type or value")
def prepare(fields):
    """Only non-sensitive data; do not pass passwords, OTP or tokens."""
    if type(fields) is not list or not 1<=len(fields)<=100:raise ValueError("invalid fields")
    result={}
    for f in fields:
        if type(f) is not dict or set(f)!={"id","kind","value","sensitive"}:
            raise ValueError("invalid field")
        key=f["id"]
        if type(key) is not str or not FIELD.fullmatch(key) or key in result:
            raise ValueError("invalid field id")
        if f["sensitive"] is not False:raise ValueError("sensitive field excluded")
        result[key]=_value(f["kind"],f["value"])
    return result
def _same(a,b):
    if type(a) is not type(b):return False
    if type(a) is dict:return a.keys()==b.keys() and all(_same(a[k],b[k]) for k in a)
    return a==b
def verify(expected,observed):
    if type(expected) is not dict or type(observed) is not dict:raise ValueError("invalid readback")
    missing=sorted(set(expected)-set(observed))
    extra=sorted(set(observed)-set(expected))
    mismatch=sorted(k for k in expected.keys()&observed.keys() if not _same(expected[k],observed[k]))
    return {"missing":missing,"extra":extra,"mismatch":mismatch,
            "verified":not (missing or extra or mismatch),"submitted":False,
            "authorization_granted":False}
def review_outcome(*,transport,contract,permission,effect,readback):
    """Classify observed evidence only; never retry or choose another executor."""
    if transport not in ("ok","failed","unknown") or contract not in ("valid","invalid","unknown","unsupported"):
        raise ValueError("invalid evidence")
    if permission not in ("allowed","denied","unknown") or effect not in ("none","possible","confirmed"):
        raise ValueError("invalid evidence")
    if readback not in ("verified","mismatch","unknown"):raise ValueError("invalid evidence")
    if permission=="denied":state="security_denied"
    elif effect in ("possible","confirmed") and readback!="verified":state="reconcile"
    elif transport!="ok":state="transport_unverified"
    elif contract=="invalid":state="invalid_contract"
    elif contract=="unsupported":state="unsupported"
    elif contract=="unknown":state="contract_unverified"
    elif permission!="allowed":state="authorization_unverified"
    elif effect=="confirmed" and readback=="verified":state="verified_effect"
    else:state="not_verified"
    return {"state":state,"automatic_retry":False,"authorization_granted":False}
