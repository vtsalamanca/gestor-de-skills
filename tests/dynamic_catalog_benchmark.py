"""Paired lexical benchmark on an explicitly supplied catalog observation.

No server connection, tool dispatch, writes, credentials or model calls.
The caller reviews the six descriptors and supplies their full digests.
"""
import json
import pathlib
import sys
import time
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/"skills/bibliotecario-memoria/tools"))
import catalog_mcp_readonly as m
from recuperacion_capacidades import discover_catalog

# Author-defined cases; fixed before seeing rankings, not independent L4.
CASES=(
 ("salud conexión host","debian_host_connection_health"),
 ("comprueba si funciona el túnel de Debian","debian_host_connection_health"),
 ("estado del escritorio Debian","debian_host_desktop_status"),
 ("consulta diagnóstico desktop status","debian_host_desktop_status"),
 ("configuración runtime del host","debian_host_runtime_config"),
 ("versión y config del entorno de ejecución","debian_host_runtime_config"),
 ("tiempo encendido uptime del host","debian_host_uptime_reviewed"),
 ("cuánto tiempo lleva encendido Debian","debian_host_uptime_reviewed"),
 ("estado LAB-HOOKS","debian_lab_hooks_estado"),
 ("consulta el vigilante y sus trabajos vinculados","debian_lab_hooks_estado"),
 ("resumen Bibliotecario del expediente autorizado","debian_bibliotecario_resumen"),
 ("revisión actual de trabajo del Bibliotecario","debian_bibliotecario_resumen"),
)
OUTSIDE=("write_file","debian_lab_command_approve_on_desktop","unknown_tool")

def nbytes(value):
    return len(json.dumps(value,ensure_ascii=False,separators=(",",":"),allow_nan=False).encode("utf-8"))

def rank(query,tools):
    rows=[dict(kind="tool",id=t["name"],title=t["name"],description=t.get("description",""),
               source="observed_descriptor",ref=t["name"]) for t in tools]
    return [x["id"] for x in discover_catalog(query,rows,"tool",3)["results"]]

def measure(tools,reviewed,*,complete):
    scoped,held=m._pilot_index(tools,reviewed,complete)
    if held or set(scoped)!=m.PILOT_NAMES:raise ValueError("pilot_scope_incomplete")
    groups={"complete":tools,"fixed_six":list(scoped.values())}
    stats={k:{"top1":0,"top3":0,"elapsed_ms":0,"misses":[]} for k in (*groups,"dynamic")}
    extra=[];rows=[]
    for query,expected in CASES:
        case={"query":query,"expected":expected}
        for label,group in groups.items():
            start=time.perf_counter()
            got=rank(query,group)
            stats[label]["elapsed_ms"]+=(time.perf_counter()-start)*1000
            case[label]=got
        start=time.perf_counter()
        found=m.dynamic_search(query,tools,reviewed,complete=complete)
        got=[r["name"] for r in found["results"]]
        # Measure the actual candidate contract payload when the correct name
        # is present among the candidates. Not a claim that a model selected it.
        description=None
        if expected in got:
            description=m.dynamic_contract(expected,reviewed[expected],tools,reviewed,complete=complete)
        stats["dynamic"]["elapsed_ms"]+=(time.perf_counter()-start)*1000
        extra.append(nbytes(found)+(nbytes(description) if description is not None else 0))
        case["dynamic"]=got
        for label in stats:
            found_names=case[label]
            stats[label]["top1"]+=int(bool(found_names) and found_names[0]==expected)
            stats[label]["top3"]+=int(expected in found_names)
            if expected not in found_names:stats[label]["misses"].append(expected)
        rows.append(case)
    for v in stats.values():v["elapsed_ms"]=round(v["elapsed_ms"],3)
    blocked=sum(not m.dynamic_search(q,tools,reviewed,complete=complete)["results"] for q in OUTSIDE)
    kernel=nbytes(m.dynamic_declarations())
    return {"cases":len(CASES),"stats":stats,"details":rows,"outside_exact_blocked":blocked,
            "outside_cases":len(OUTSIDE),"descriptor_bytes":{"complete":nbytes(tools),"fixed_six":nbytes(groups["fixed_six"]),"dynamic_kernel":kernel},
            "dynamic_result_bytes":{"min":min(extra),"max":max(extra),"total":sum(extra),"mean":round(sum(extra)/len(extra),1),"kernel_plus_all":kernel+sum(extra)},
            "extra_discovery_calls_per_successful_lookup":2,"actual_execution_calls":0,
            "limitation":"Serialised local MCP JSON only; not tokens, model performance, authorization or real client compatibility."}
