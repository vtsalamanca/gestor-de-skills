"""Candidate read-only MCP adapter over the original Bibliotecario catalog.

Not installed or attached by importing this module. No shell, writes or new store.
"""
import json
import re
from recuperacion_capacidades import catalog_query, _DECLARED_FUNCTIONS

NAME = "debian_bibliotecario_catalog_search"
KINDS = ("all", "manual", "tool")
SOURCES = ("canonical_skill", "mcp_inventory", "local_catalog")
FIELDS = ("kind", "id", "title", "ref", "source", "version", "group", "score",
          "related_manual_refs", "manual_ref", "captured_at", "contract_sha256",
          "read_only_hint", "skill_uri", "plugin", "client_observed", "observed_at", "observed_version")
MAX_RESPONSE = 16000


def declaration():
    return {
        "name": NAME,
        "description": ("Read-only candidate search across original skill and tool indexes. "
                        "Returns references, not executable commands or permissions."),
        "inputSchema": {"type": "object", "additionalProperties": False,
                        "required": ["query"],
                        "properties": {
                            "query": {"type": "string", "minLength": 1, "maxLength": 200},
                            "kind": {"type": "string", "enum": list(KINDS), "default": "all"},
                            "limit": {"type": "integer", "minimum": 1, "maximum": 5, "default": 3},
                            "group": {"type": "string", "minLength": 1, "maxLength": 64},
                            "source": {"type": "string", "enum": list(SOURCES)}}},
        "annotations": {"readOnlyHint": True, "destructiveHint": False,
                        "idempotentHint": True, "openWorldHint": False},
    }


_CANONICAL_REF = re.compile(r"[a-z0-9_-]+/(?:SKILL\.md|references/[a-z0-9_-]+\.md)(?::[1-9][0-9]{0,5})?")

def _project_row(row):
    out={k:row[k] for k in FIELDS if k in row}
    if type(row.get("client_announced")) is bool:out["client_announced"]=row["client_announced"]
    if row.get("functional_type") in ("general_skill","project_manual","unclassified_manual","tool")+_DECLARED_FUNCTIONS:
        out["functional_type"]=row["functional_type"]
    if row.get("functional_type") in _DECLARED_FUNCTIONS and row.get("functional_basis")=="advertised_description":
        out["functional_basis"]="advertised_description"
    ref=row.get("project_ref")
    if row.get("functional_type")=="project_manual" and isinstance(ref,dict) and set(ref)=={"label","index_state"}:
        label=ref["label"]
        if isinstance(label,str) and 1<=len(label)<=100 and all(c.isalnum() or c in " -_" for c in label) and ref["index_state"] in ("indexed","scope_only","not_currently_indexed"):
            out["project_ref"]={"label":label,"index_state":ref["index_state"]}
    if row.get("kind")=="manual" and row.get("source")=="observed_skill" and row.get("plugin")=="user":
        out["native_read_state"]="observed_only"
        export=row.get("private_export")
        if isinstance(export,dict) and set(export)=={"ref","manual_sha256","archive_sha256"}:
            ref=export.get("ref")
            if (isinstance(ref,str) and re.fullmatch(r"manuales-personales/[a-z0-9_-]{1,100}/SKILL\.md",ref)
                and ref=="manuales-personales/"+row["id"].rsplit("/",1)[-1]+"/SKILL.md"
                and all(isinstance(export.get(k),str) and re.fullmatch(r"[a-f0-9]{64}",export[k])
                        for k in ("manual_sha256","archive_sha256"))):
                out["private_export"]={**export,"source":"verified_owner_export","base":"bibliotecario-piloto","live_verified":False}
        refs=row.get("fallback_refs",[])
        if isinstance(refs,list):
            out["fallback_refs"]=list(dict.fromkeys(r for r in refs[:20] if isinstance(r,str)
                       and len(r)<=200 and _CANONICAL_REF.fullmatch(r)))[:4]
    if row.get("kind")=="manual" and row.get("source")=="canonical_skill":
        for key in ("routing_refs","procedure_refs","caution_refs"):
            refs=row.get(key)
            if isinstance(refs,list):
                out[key]=list(dict.fromkeys(r for r in refs[:20] if isinstance(r,str)
                           and len(r)<=200 and _CANONICAL_REF.fullmatch(r)))[:4]
        for key in ("context_suggestion","procedure_scan_truncated"):
            if type(row.get(key)) is bool:out[key]=row[key]
        if row.get("procedure_state") in ("candidate_links","no_specific_link","unavailable"):
            out["procedure_state"]=row["procedure_state"]
    return {**out,"live_verified":False,"authorization_granted":False}

def _section(section):
    out={"results":[_project_row(row) for row in section["results"]],
         "candidate_count":section["candidate_count"],"scope":section["scope"],
         "execution":"disabled","authorization_granted":False}
    if section.get("catalog_engine") in ("routing-v2","routing-v3"):
        out["catalog_engine"]=section["catalog_engine"]
    if section.get("routing_hint") in ("conceptual_only","candidate_reference"):
        out["routing_hint"]=section["routing_hint"]
    return out


def search(args):
    if type(args) is not dict or set(args) - {"query","kind","limit","group","source"}:
        raise ValueError("invalid_arguments")
    q = args.get("query")
    kind = args.get("kind", "all")
    limit = args.get("limit", 3)
    group = args.get("group")
    source = args.get("source")
    if type(q) is not str or not q.strip() or len(q)>200 or any(ord(c)<32 for c in q):
        raise ValueError("invalid_query")
    if kind not in KINDS or type(limit) is not int or not 1<=limit<=5:
        raise ValueError("invalid_scope_or_limit")
    if "group" in args and (type(group) is not str or not group.strip() or len(group)>64 or kind=="manual"):
        raise ValueError("invalid_group")
    if "source" in args and source not in SOURCES:
        raise ValueError("invalid_source")
    if (kind=="manual" and source not in (None,"canonical_skill")) or (kind=="tool" and source=="canonical_skill"):
        raise ValueError("incompatible_source")
    result = catalog_query(q, kind, limit, group, source)
    out = {k:result[k] for k in ("coverage","counts","complete_selected_sources","sources")}
    if "client_catalog" in result:
        out["client_catalog"]=result["client_catalog"]
    for key in ("functional_counts","classification"):
        if key in result:out[key]=result[key]
    if kind=="all":
        out.update(manuals=_section(result["manuals"]), tools=_section(result["tools"]))
    else:
        out.update(_section(result))
    out.update(authorization_granted=False, execution="disabled",
               limitation="Candidate references only; verify live contract and permissions.")
    # No local catalog descriptions, historical content or command strings returned.
    if len(json.dumps(out,ensure_ascii=False).encode("utf-8"))>MAX_RESPONSE:
        raise ValueError("response_limit")
    return out


# Offline dynamic-discovery pilot. No attachment, call-through, or changes to
# the production tools/list. Each exact descriptor requires separate review.
PILOT_NAMES=frozenset((
    "debian_host_connection_health","debian_host_desktop_status",
    "debian_host_runtime_config","debian_host_uptime_reviewed",
    "debian_lab_hooks_estado","debian_bibliotecario_resumen",
))
_PILOT_NAME=re.compile(r"[a-z][a-z0-9_]{1,99}")
_PILOT_SHA=re.compile(r"[a-f0-9]{64}")


def descriptor_digest(descriptor):
    """Digest this full JSON descriptor, not the historical TSV digest."""
    import hashlib
    raw=json.dumps(descriptor,ensure_ascii=False,sort_keys=True,
                   separators=(",",":"),allow_nan=False).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def _pilot_index(tools,reviewed,complete):
    if complete is not True or type(tools) is not list or not 1<=len(tools)<=500:
        raise ValueError("complete_catalog_required")
    if type(reviewed) is not dict or not reviewed or not set(reviewed)<=PILOT_NAMES:
        raise ValueError("explicit_review_scope_required")
    if any(type(h) is not str or not _PILOT_SHA.fullmatch(h) for h in reviewed.values()):
        raise ValueError("invalid_review_digest")
    index={}
    for t in tools:
        if type(t) is not dict or type(t.get("name")) is not str or not _PILOT_NAME.fullmatch(t["name"]) or t["name"] in index:
            raise ValueError("invalid_or_duplicate_descriptor")
        index[t["name"]]=t
    allowed={};held=[]
    for name,digest in sorted(reviewed.items()):
        t=index.get(name)
        if t is None:
            held.append(name);continue
        a=t.get("annotations")
        s=t.get("inputSchema")
        if (type(a) is not dict or a.get("readOnlyHint") is not True
            or a.get("destructiveHint") is not False or a.get("openWorldHint") is not False
            or type(s) is not dict or s.get("type")!="object"
            or s.get("additionalProperties") is not False
            or type(t.get("description")) is not str
            or len(json.dumps(t,ensure_ascii=False,allow_nan=False).encode("utf-8"))>8192
            or descriptor_digest(t)!=digest):
            held.append(name);continue
        allowed[name]=t
    return allowed,held


def dynamic_search(query,tools,reviewed,limit=3,*,complete=False):
    """Rank explicitly reviewed descriptors using the existing catalog engine.
    The input is an observation supplied by the caller, not an authenticated
    session or a permission grant. No model-facing execution gateway.
    """
    from recuperacion_capacidades import discover_catalog
    if (type(query) is not str or not query.strip() or len(query)>200
        or any(ord(c)<32 for c in query) or type(limit) is not int or not 1<=limit<=5):
        raise ValueError("invalid_query_or_limit")
    allowed,held=_pilot_index(tools,reviewed,complete)
    rows=[{"kind":"tool","id":name,"title":name,
           "description":t["description"],"source":"observed_descriptor",
           "ref":name} for name,t in allowed.items()]
    # Exact identifiers never silently fall back to another tool.
    exact=query.strip()
    if "_" in exact and _PILOT_NAME.fullmatch(exact):
        rows=[r for r in rows if r["id"]==exact]
    result=discover_catalog(query,rows,"tool",limit)
    return {"results":[{"name":r["id"],"descriptor_sha256":reviewed[r["id"]],
                        "score":r["score"]} for r in result["results"]],
            "review_required":held,"reviewed_scope":len(reviewed),
            "available_candidates":len(allowed),"authorization_granted":False,
            "execution_enabled":False,"live_verified":False}


def dynamic_contract(name,expected_sha256,tools,reviewed,*,complete=False):
    """Return one exact reviewed descriptor after a second observation check."""
    import copy
    allowed,_=_pilot_index(tools,reviewed,complete)
    if type(name) is not str or name not in allowed or expected_sha256!=reviewed[name]:
        raise ValueError("contract_not_reviewed_or_changed")
    return {"descriptor":copy.deepcopy(allowed[name]),
            "descriptor_sha256":reviewed[name],"authorization_granted":False,
            "execution_enabled":False,"live_verified":False}


def dynamic_declarations():
    """Only for measuring a hypothetical discovery/describe kernel. Not registered."""
    annotation={"readOnlyHint":True,"destructiveHint":False,"openWorldHint":False}
    return [
        {"name":"pilot_discover_readonly",
         "description":"Find candidate names in the explicitly reviewed read-only scope. No execution or permission.",
         "inputSchema":{"type":"object","properties":{
             "query":{"type":"string","minLength":1,"maxLength":200},
             "limit":{"type":"integer","minimum":1,"maximum":5}},
             "required":["query"],"additionalProperties":False},
         "annotations":annotation.copy()},
        {"name":"pilot_describe_readonly",
         "description":"Read one exact candidate descriptor with its reviewed hash. No execution or permission.",
         "inputSchema":{"type":"object","properties":{
             "name":{"type":"string","enum":sorted(PILOT_NAMES)},
             "expected_sha256":{"type":"string","pattern":"^[a-f0-9]{64}$"}},
             "required":["name","expected_sha256"],"additionalProperties":False},
         "annotations":annotation.copy()},
    ]


def attach(composer):
    """Explicit composition only; integration and distribution require separate review."""
    original = composer.dispatch
    def dispatch(message):
        if type(message) is not dict or message.get("jsonrpc")!="2.0":
            return original(message)
        method=message.get("method")
        if method=="tools/list":
            response=original(message)
            if type(response) is dict and "result" in response:
                tools=response["result"].get("tools")
                if isinstance(tools,list) and not any(t.get("name")==NAME for t in tools):
                    response={**response,"result":{**response["result"],"tools":[*tools,declaration()]}}
            return response
        params=message.get("params")
        if method!="tools/call" or type(params) is not dict or params.get("name")!=NAME:
            return original(message)
        rid=message.get("id")
        try:
            if not composer.ready or rid is None or set(params)-{"name","arguments","_meta"}:
                raise ValueError("invalid_request")
            value=search(params.get("arguments"))
            result={"isError":False,"structuredContent":value,
                    "content":[{"type":"text","text":json.dumps(value,ensure_ascii=False)}]}
        except (ValueError,TypeError,KeyError,OSError):
            result={"isError":True,"content":[{"type":"text","text":"Catalog request invalid or unavailable."}]}
        return {"jsonrpc":"2.0","id":rid,"result":result}
    composer.dispatch=dispatch
    return composer
