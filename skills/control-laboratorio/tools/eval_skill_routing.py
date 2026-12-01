#!/usr/bin/env python3
"""Evaluador L4 offline. Nunca inventa llamadas reales del modelo.

Formato observaciones (JSONL): {"id":"...", "selected_skills":["..."],
 "evidence":"identificadores o transcripción verificable"}.
Si no se entregan observaciones, solo valida el banco; NO declara aprobado L4.
"""
from __future__ import annotations
import argparse
import json
import hashlib
import re
from pathlib import Path
from collections import Counter

SKILL_RESOURCE = re.compile(
    r"(?:skill://plugins_6add39166308819193bc271cfa0af302/([a-z0-9_-]+)/SKILL\.md"
    r"|skills://plugins/gestor-de-skills/([a-z0-9_-]+)/skill\.md)"
)

def load_cases(path):
    cases=[]
    known=set()
    for lineno,line in enumerate(Path(path).read_text().splitlines(),1):
        if not line.strip():continue
        item=json.loads(line)
        if not isinstance(item,dict) or not isinstance(item.get("id"),str) or not item["id"].strip():
            raise ValueError(f"invalid_id_{lineno}")
        if item["id"] in known:raise ValueError("duplicate_case")
        if not isinstance(item.get("prompt"),str) or not item["prompt"].strip():
            raise ValueError("invalid_prompt")
        if not isinstance(item.get("expected_skills"),list) or not all(isinstance(x,str) for x in item["expected_skills"]):
            raise ValueError("invalid_expectation")
        if len(set(item["expected_skills"]))!=len(item["expected_skills"]):
            raise ValueError("duplicate_expectation")
        optional=item.get("optional_skills",[])
        if (not isinstance(optional,list) or not all(isinstance(x,str) and x.strip() for x in optional)
                or len(set(optional))!=len(optional) or set(optional)&set(item["expected_skills"])):
            raise ValueError("invalid_optional_expectation")
        if not item["expected_skills"] and optional:raise ValueError("negative_case_optional")
        known.add(item["id"]);cases.append(item)
    if not cases:raise ValueError("empty_case_bank")
    return cases

def validate_trace(root, row):
    """Check supplied JSONL records and checksum, not merely a claimed hash.

    The caller must independently establish that the file really came from a
    ChatGPT execution; filesystem checksum alone does not attest provenance.
    """
    root=Path(root).resolve()
    rel=row.get("trace_path")
    if not isinstance(rel,str) or not rel.strip() or Path(rel).is_absolute():
        raise ValueError("trace_path_required")
    candidate=(root/rel).resolve()
    if not candidate.is_relative_to(root) or not candidate.is_file() or candidate.is_symlink():
        raise ValueError("unsafe_or_missing_trace")
    raw=candidate.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=row["trace_sha256"]:
        raise ValueError("trace_hash_mismatch")
    if not raw.strip():
        raise ValueError("empty_trace")
    skills=set()
    for line in raw.splitlines():
        if not line.strip():continue
        event=json.loads(line)
        if not isinstance(event, dict):
            raise ValueError("invalid_trace_event")
        if event.get("conversation_ref")!=row.get("conversation_ref"):
            raise ValueError("wrong_conversation_trace")
        if event.get("plugin_version")!=row.get("plugin_version"):
            raise ValueError("wrong_plugin_version_trace")
        if event.get("tool_name") not in ("skills__read","tools.skills__read"):
            continue
        uri=event.get("uri","")
        if not isinstance(uri, str):
            raise ValueError("invalid_skill_resource_uri")
        match=SKILL_RESOURCE.fullmatch(uri)
        if match:
            skills.add(match.group(1) or match.group(2))
    if skills!=set(row["selected_skills"]):
        raise ValueError("selected_skills_mismatch_with_trace")
    return True

def score(cases,observations,expected_version=None,trace_root=None):
    expected={case['id']:set(case['expected_skills']) for case in cases}
    optional={case["id"]:set(case.get("optional_skills",[])) for case in cases}
    if any(optional[k]&expected[k] or (optional[k] and not expected[k]) for k in expected):raise ValueError("invalid_optional_expectation")
    found={}
    blocked=set()
    seen_conversations=set()
    provenance=Counter()
    versions=Counter()
    version_mismatches=[]
    for row in observations:
        key=row.get("id")
        if key not in expected:raise ValueError("unknown_observation")
        if key in found:raise ValueError("duplicate_observation")
        if not isinstance(row.get("selected_skills"),list) or not all(isinstance(x,str) for x in row["selected_skills"]):
            raise ValueError("invalid_observation")
        if not isinstance(row.get("evidence"),str) or not row['evidence'].strip():
            raise ValueError("observation_requires_evidence")
        kind=row.get("observation_kind","unverified")
        if kind not in ("user_report","verified_tool_trace","unverified"):
            raise ValueError("invalid_evidence_kind")
        version=row.get("plugin_version","unknown")
        if not isinstance(version,str) or not version.strip():
            raise ValueError("invalid_version")
        conversation_ref=row.get("conversation_ref")
        if kind=="verified_tool_trace":
            if not isinstance(conversation_ref,str) or not conversation_ref.strip():
                raise ValueError("verified_trace_requires_conversation")
            if conversation_ref in seen_conversations:
                raise ValueError("not_independent_conversations")
            if not isinstance(row.get("trace_sha256"),str) or len(row["trace_sha256"])!=64 or any(c not in '0123456789abcdef' for c in row["trace_sha256"]):
                raise ValueError("verified_trace_requires_sha256")
            if trace_root is None:
                raise ValueError("verified_trace_requires_local_evidence_root")
            validate_trace(trace_root,row)
            seen_conversations.add(conversation_ref)
        provenance[kind]+=1
        versions[version]+=1
        if expected_version and version!=expected_version:
            version_mismatches.append(key)
        state=row.get("transport_state","not_reported")
        if state not in ("not_reported","operational","blocked"):raise ValueError("invalid_transport_state")
        if state=="blocked":blocked.add(key)
        found[key]=set(row["selected_skills"])
    tp=fp=fn=optional_hits=unexpected=0
    details=[]
    for case in cases:
        key=case['id']
        if key not in found:continue
        selected=found[key];want=expected[key]
        allowed=optional[key]
        tp+=len(want&selected);fp+=len(selected-want);fn+=len(want-selected)
        optional_hits+=len(selected&allowed);unexpected+=len(selected-want-allowed)
        details.append({"id":key,"true_positive":sorted(want&selected),
          "false_positive":sorted(selected-want),"false_negative":sorted(want-selected),
          "optional_selected":sorted(selected&allowed),"unexpected_selected":sorted(selected-want-allowed),
          "transport_blocked":key in blocked})
    all_observed=len(found)==len(cases)
    independently_verified=(provenance.get("verified_tool_trace",0)==len(cases)
                           and len(cases)>0 and not version_mismatches and not blocked)
    status=("not_evaluated" if not found else
            "measured" if independently_verified else
            "reported_partial" if not provenance.get("verified_tool_trace",0) else
            "partial")
    return {"total_cases":len(cases),"observed":len(found),
      "provenance":dict(provenance),"plugin_versions":dict(versions),
      "expected_version":expected_version,
      "version_mismatches":version_mismatches,
      "independent_l4_validated":independently_verified,
      "attestation_note":"The trace source must be independently trusted; a matching SHA256 alone cannot attest ChatGPT provenance.",
      "unobserved":sorted(set(expected)-set(found)),
      "TP":tp,"FP":fp,"FN":fn,
      "role_aware":{"required_observed":tp,"required_missing":fn,"optional_selected":optional_hits,
                    "unexpected_selected":unexpected,"precision":round((tp+optional_hits)/(tp+optional_hits+unexpected),3) if tp+optional_hits+unexpected else None,
                    "recall":round(tp/(tp+fn),3) if tp+fn else None,
                    "transport_blocked_cases":sorted(blocked),"blocked_expected_missing":sum(len(expected[k]-found[k]) for k in blocked)},
      "precision":round(tp/(tp+fp),3) if tp+fp else None,
      "recall":round(tp/(tp+fn),3) if tp+fn else None,
      "all_cases_observed":all_observed,
      "status":status,
      "case_details":details}

def score_marker_receipts(cases,submissions,receipts):
    """Score observations after a separate private receipt verifier checks them.
    This pure function cannot attest input provenance or prove no skill read.
    The historical scorer stays independent of this receipt-only measure.
    """
    required={c["id"]:set(c["expected_skills"]) for c in cases}
    optional={c["id"]:set(c.get("optional_skills",[])) for c in cases}
    if not cases or len(required)!=len(cases) or any(required[k]&optional[k] or (optional[k] and not required[k]) for k in required):
        raise ValueError("invalid receipt bank")
    ids=set();refs=set();observations=[];states={}
    for s in submissions:
        key=s["id"];ref=s["conversation"]
        if key not in required or key in ids or not isinstance(ref,str) or not re.fullmatch(r"[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12}",ref) or ref in refs:
            raise ValueError("nonindependent receipt submission")
        if s.get("protocol")!="explicit_receipt":raise ValueError("nonuniform receipt protocol")
        state=s["state"]
        if state not in ("response_completed","response_completed_partial","submitted_generating"):
            raise ValueError("invalid receipt response state")
        transport=s.get("transport_state","not_reported")
        if transport not in ("not_reported","operational","blocked"):raise ValueError("invalid transport_state")
        selected=receipts.get(key,[])
        if not isinstance(selected,list) or not all(isinstance(n,str) and n.strip() for n in selected) or len(set(selected))!=len(selected):
            raise ValueError("invalid receipt set")
        observations.append({"id":key,"selected_skills":selected,"evidence":"receipt input; provenance checked separately","observation_kind":"unverified","transport_state":transport})
        states[key]=state;ids.add(key);refs.add(ref)
    if not set(receipts)<=ids:raise ValueError("unreconciled receipt")
    report=score(cases,observations)
    role=report["role_aware"]
    total=sum(map(len,required.values()))
    observed=role["required_observed"]
    role["required_total_bank"]=total
    role["required_not_observed_in_bank"]=total-observed
    role["coverage_against_bank"]=round(observed/total,3) if total else None
    return {"state":"receipt_observations_only","cases":len(cases),"submitted":len(ids),
            "completed":sum(v.startswith("response_completed") for v in states.values()),
            "remaining":len(cases)-len(ids),"total_receipts":sum(len(v) for v in receipts.values()),
            "role_aware":role,"case_details":report["case_details"],
            "unsubmitted":sorted(set(required)-ids),
            "negative_submissions":sum(not required[k] for k in ids),
            "negative_with_receipts":sum(not required[k] and bool(receipts.get(k)) for k in ids),
            "native_activation_verified":False,
            "note":"Receipt input only; absence is not proof of no read, transport blocks remain in denominator."}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--cases",type=Path,default=Path(__file__).resolve().parents[1]/'references/eval_cases.jsonl')
    p.add_argument("--observations",type=Path,help="Trazas verificadas o informes etiquetados.")
    p.add_argument("--version",help="Versión de plugin para validación L4; datos de otra versión no cuentan.")
    p.add_argument("--trace-root",type=Path,help="Carpeta privada de trazas JSONL exportadas y comprobables.")
    args=p.parse_args()
    cases=load_cases(args.cases)
    obs=[json.loads(line) for line in args.observations.read_text().splitlines() if line.strip()] if args.observations else []
    if args.version:
        version=args.version
    else:
        version=json.loads((Path(__file__).resolve().parents[3]/'.codex-plugin/plugin.json').read_text())['version']
    print(json.dumps(score(cases,obs,expected_version=version,trace_root=args.trace_root),ensure_ascii=False,indent=2))
if __name__=="__main__":main()
