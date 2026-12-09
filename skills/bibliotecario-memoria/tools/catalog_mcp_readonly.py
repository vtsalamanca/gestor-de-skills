"""Candidate read-only MCP adapter over the original Bibliotecario catalog.

Not installed or attached by importing this module. No shell, writes or new store.
"""
import json
from recuperacion_capacidades import catalog_query

NAME = "debian_bibliotecario_catalog_search"
KINDS = ("all", "manual", "tool")
SOURCES = ("canonical_skill", "mcp_inventory", "local_catalog")
FIELDS = ("kind", "id", "title", "ref", "source", "version", "group", "score",
          "related_manual_refs", "manual_ref", "captured_at", "contract_sha256",
          "read_only_hint")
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


def _section(section):
    return {"results": [
        {**{k: row[k] for k in FIELDS if k in row},
         "live_verified": False, "authorization_granted": False}
        for row in section["results"]
    ], "candidate_count": section["candidate_count"],
        "scope": section["scope"], "execution": "disabled",
        "authorization_granted": False}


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
