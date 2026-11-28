"""Evidence gates for public web navigation; no network access, no scraping."""
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from urllib.parse import urlsplit
import re

def freshness(headers, observed_at, *, max_age=120, clock_tolerance=180):
    """Return conservative freshness evidence; not a guarantee of live inventory."""
    h={str(k).lower():str(v) for k,v in headers.items()}
    try:
        observed=datetime.fromisoformat(observed_at.replace("Z","+00:00"))
        if observed.tzinfo is None: raise ValueError("timezone required")
        observed=observed.astimezone(timezone.utc)
        age=int(h["age"]) if "age" in h else None
        if age is not None and age<0: raise ValueError("negative age")
        if age is not None and age>max_age:return "STALE_AGE"
        if "date" not in h:return "UNKNOWN_NO_DATE"
        server=parsedate_to_datetime(h["date"])
        if server is None or server.tzinfo is None:raise ValueError("invalid date")
        delta=(observed-server.astimezone(timezone.utc)).total_seconds()
        if delta < -clock_tolerance:return "CLOCK_OR_HEADER_INCONSISTENT"
        if delta > max_age+clock_tolerance:return "STALE_OR_CLOCK_INCONSISTENT"
        cache=" ".join(h.get(k,"") for k in ("x-cache","cf-cache-status","cache-status")).lower()
        if re.search(r"\b(hit|stale|expired|updating)\b",cache) and age is None:return "UNKNOWN_CACHE_HIT"
        if age is not None or re.search(r"\b(miss|dynamic|bypass|uncached|revalidated)\b",cache):
            return "RECENT_HTTP_EVIDENCE"
        return "UNKNOWN_CACHE_AGE"
    except (ValueError,TypeError,OverflowError,AttributeError):
        return "INVALID_TIME_EVIDENCE"

def assess_receipt(receipt):
    """Keep transport, permissions, content, and time evidence independent."""
    state=receipt.get("state","unknown")
    code=receipt.get("http")
    robots=receipt.get("robots_status")
    if code in (401,403,429) or robots in (401,403,429) or state in ("challenge","robots_denied","blocked"):
        transport="STOP_RESTRICTED"
    elif state=="redirect" or receipt.get("robots_location"):
        transport="REDIRECT_NEEDS_VALIDATION"
    elif state=="html_received" and code==200:
        transport="DOCUMENT_RECEIVED"
    else:transport="UNVERIFIED"
    content="NOT_CHECKED"
    if transport=="DOCUMENT_RECEIVED":
        content="HTML_PRESENT" if receipt.get("visible_chars",0)>=100 else "RENDER_OR_CONTENT_CHECK_REQUIRED"
    return {"transport":transport,"content":content,
            "freshness":freshness(receipt.get("headers",{}),receipt.get("at","")) if transport=="DOCUMENT_RECEIVED" else "NOT_CHECKED",
            "permission":"CONFIRMED" if receipt.get("permission_confirmed") is True else "NOT_CONFIRMED"}

def origin(url):
    p=urlsplit(url)
    if p.scheme!="https" or not p.hostname or p.username or p.password:
        raise ValueError("invalid public origin")
    return (p.scheme,p.hostname,p.port or 443)

def traversal(pages, *, scope, total=None):
    """Check a single authorized catalogue chain. Each page carries IDs from actual
    catalogue cards, not recommendations, validated scope, next URL, and terminal proof.
    No network or permission is inferred from the existence of a URL."""
    if not scope or not pages:return {"state":"PARTIAL","reason":"NO_SCOPE_OR_PAGES","unique":0}
    ids=set(); seen=set(); fingerprints=set(); batches=set()
    try:base=origin(pages[0]["url"])
    except (KeyError,ValueError):return {"state":"PARTIAL","reason":"INVALID_ORIGIN","unique":0}
    for i,p in enumerate(pages):
        def fail(reason):return {"state":"PARTIAL","reason":reason,"unique":len(ids)}
        try:
            if origin(p["url"])!=base:return fail("ORIGIN_CHANGED")
        except (ValueError,KeyError):return fail("INVALID_ORIGIN")
        if p["url"] in seen or not p.get("fingerprint") or p["fingerprint"] in fingerprints:return fail("REPEATED_PAGE")
        seen.add(p["url"]);fingerprints.add(p["fingerprint"])
        if p.get("scope")!=scope or p.get("scope_verified") is not True:return fail("SCOPE_NOT_VERIFIED")
        if p.get("permission_confirmed") is not True:return fail("PERMISSION_NOT_CONFIRMED")
        if p.get("content_verified") is not True or p.get("truncated") or p.get("errors"):return fail("PAGE_NOT_VERIFIED")
        if p.get("freshness")!="RECENT_HTTP_EVIDENCE":return fail("FRESHNESS_NOT_VERIFIED")
        if not isinstance(p.get("ids"),list) or any(not isinstance(x,str) or not x for x in p["ids"]):return fail("INVALID_IDENTITIES")
        if not p["ids"] and not p.get("explicit_empty"):return fail("UNEXPLAINED_EMPTY")
        batch=frozenset(p["ids"])
        if batch and batch in batches:return fail("REPEATED_IDENTITY_SET")
        if batch:batches.add(batch)
        ids.update(batch)
        if i+1<len(pages):
            if p.get("next_url")!=pages[i+1].get("url"):return fail("NEXT_NOT_FOLLOWED")
        elif p.get("next_url") or p.get("terminal_verified") is not True:return fail("END_NOT_VERIFIED")
    if total is not None and (not isinstance(total,int) or total<0 or total!=len(ids)):
        return {"state":"PARTIAL","reason":"TOTAL_MISMATCH","unique":len(ids)}
    if total is None:return {"state":"TRAVERSED_KNOWN_CHAIN","reason":"TOTAL_NOT_INDEPENDENTLY_KNOWN","unique":len(ids)}
    return {"state":"CATALOGUE_COVERAGE_VERIFIED","reason":"TOTAL_RECONCILED","unique":len(ids)}


def public_search_receipt(*, http, requested, echoed, total, start, end,
                          rows_seen, terminal_verified, errors=False):
    """Validate observed read-only form results, independent of freshness/permission.
    Scope is supplied from actual result labels by the caller; no POST is sent."""
    if http!=200 or errors:return "RESULT_NOT_VERIFIED"
    if not requested or requested!=echoed:return "FILTERS_NOT_VERIFIED"
    if any(type(v) is not int or v<0 for v in (total,start,end,rows_seen)):
        return "INVALID_COUNTERS"
    if total==0:
        return "EMPTY_RESULT_VERIFIED" if (start,end,rows_seen)==(0,0,0) and terminal_verified else "COUNTER_MISMATCH"
    if not (1<=start<=end<=total) or rows_seen!=end-start+1:return "COUNTER_MISMATCH"
    if start==1 and end==total and terminal_verified:return "RESULT_RANGE_VERIFIED"
    return "PARTIAL_RESULT_RANGE"

def clock_preflight(status):
    """Read-only gate: a locally enabled service is not proof of clock sync."""
    if not isinstance(status,dict):return {"state":"CLOCK_STATUS_UNKNOWN","certify_freshness":False}
    ntp=status.get("NTP")
    synced=status.get("NTPSynchronized")
    if ntp=="yes" and synced=="yes":
        return {"state":"CLOCK_SYNCHRONIZED","certify_freshness":True}
    if synced=="no" and ntp=="no":
        return {"state":"NTP_INACTIVE","certify_freshness":False}
    if synced=="no":
        return {"state":"CLOCK_NOT_SYNCHRONIZED","certify_freshness":False}
    return {"state":"CLOCK_STATUS_UNKNOWN","certify_freshness":False}

def assess_freshness_with_clock(headers, observed_at, clock_status):
    """Never certify freshness from an unsynchronized host clock."""
    gate=clock_preflight(clock_status)
    if not gate["certify_freshness"]:
        return "CLOCK_PREFLIGHT_FAILED"
    return freshness(headers,observed_at)

def browser_transition(*, before_url, after_url, allowed_origins,
                       requested_scope, observed_scope, result_evidence,
                       visible_verified, restricted=False):
    """Evaluate a navigation or in-page search transition, not an action executor.
    The observed scope must come from rendered controls/results, not from the requested input.
    A selection can navigate without a separate submit action."""
    if restricted:return "STOP_RESTRICTED"
    try:
        origins={origin(u) for u in allowed_origins}
        if origin(before_url) not in origins or origin(after_url) not in origins:return "STOP_UNEXPECTED_ORIGIN"
    except (ValueError,TypeError):return "INVALID_ORIGIN"
    if not requested_scope or requested_scope!=observed_scope:return "FILTERS_NOT_VERIFIED"
    if visible_verified is not True:return "RESULT_NOT_RENDERED"
    if result_evidence not in ("catalogue_count","explicit_empty","result_rows"):
        return "RESULT_NOT_VERIFIED"
    return "RESULT_ROUTE_CHANGED" if before_url!=after_url else "RESULT_IN_PAGE"

def reconcile_scope_counts(*, declared_total, observed_ids, suggestion_total=None,
                           explicit_empty=False, terminal_verified=False):
    """Distinguish a catalogue count from preliminary facet/suggestion counts.
    A mismatch must not be interpreted as an empty catalogue.
    IDs must originate from primary cards in the verified scope.
    """
    if type(declared_total) is not int or declared_total<0:
        return "UNKNOWN_TOTAL"
    if suggestion_total is not None:
        if type(suggestion_total) is not int or suggestion_total<0:
            return "INVALID_SUGGESTION_COUNT"
        if suggestion_total!=declared_total:
            return "CONFLICTING_COUNTS"
    if not isinstance(observed_ids,list) or any(not isinstance(x,str) or not x for x in observed_ids):
        return "INVALID_IDENTITIES"
    count=len(set(observed_ids))
    if count>declared_total:return "SCOPE_OR_COUNT_MISMATCH"
    if declared_total==0:
        return "EMPTY_SCOPE_OBSERVED" if explicit_empty and terminal_verified else "EMPTY_NOT_VERIFIED"
    if count==declared_total and terminal_verified:return "SCOPE_COUNT_RECONCILED"
    return "PARTIAL_SCOPE"

def dependent_filter_state(*, parent_verified, child_enabled, option_matches):
    """Guard hierarchical controls before attempting selection."""
    if parent_verified is not True:return "SELECT_PARENT_FIRST"
    if child_enabled is not True:return "CHILD_NOT_ENABLED"
    if type(option_matches) is not int or option_matches!=1:return "OPTION_NOT_UNIQUE"
    return "SELECTION_READY"

def coverage_matrix(expected, observations):
    """Check every explicitly applicable source/scope/category cell independently.
    Evidence is a reference to an actual observation; coverage of a wider scope
    is not automatically projected onto smaller scopes. Reconciled counts are
    not equivalent to verified listings, permission or freshness.
    """
    if not isinstance(expected,list) or not expected:
        raise ValueError("empty expected scope")
    keys=set()
    for key in expected:
        if not isinstance(key,(list,tuple)) or len(key)!=3 or any(not isinstance(v,str) or not v for v in key):
            raise ValueError("invalid cell")
        if tuple(key) in keys:raise ValueError("duplicate expected cell")
        keys.add(tuple(key))
    found={}
    for item in observations:
        key=tuple(item["key"])
        if key not in keys:raise ValueError("unexpected cell")
        if key in found:raise ValueError("duplicate observation")
        if not item.get("evidence"):raise ValueError("missing evidence")
        found[key]=item
    rows=[]
    for key in sorted(keys):
        ob=found.get(key)
        if ob is None:
            rows.append({"key":list(key),"state":"NOT_TESTED","complete":False})
            continue
        complete=all(ob.get(k) is True for k in (
            "scope_verified","terminal_verified","count_verified",
            "details_verified","freshness_verified","permission_confirmed"))
        rows.append({**ob,"key":list(key),"complete":complete})
    return {"expected":len(keys),"observed":len(found),
            "complete":sum(row["complete"] for row in rows),"rows":rows}
