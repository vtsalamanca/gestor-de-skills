#!/usr/bin/env python3
"""Diagnóstico por capas MCP, solo lectura, sin reinicios ni credenciales."""
from __future__ import annotations
import argparse
import json
import re
import subprocess
from datetime import datetime, timezone

SERVICE="control-debian-sustituto.service"
PATTERNS={
 "session":r"session terminat|session expired|session close",
 "initialization":r"not initialized|initialization failed|invalid_initialize_result|notifications/initialized",
 "transport":r"connection reset|connection closed|transport error|broken pipe",
 "service_error":r"traceback|exception|error|failed",
 "reconnect":r"reconnect|tunnel.*connect",
}
def run(args,timeout=8):
    try:
        p=subprocess.run(args,capture_output=True,text=True,timeout=timeout,check=False)
        return p.returncode,p.stdout
    except (OSError,subprocess.TimeoutExpired):
        return 124,""

def classify(active,observed_error):
    if active is False:return "server_unavailable"
    if active is None:return "insufficient_evidence"
    if observed_error in ("session-terminated","timeout","not-initialized"):
        return "client_or_transport_suspected"
    return "service_running_no_end_to_end_proof"

def recovery_decision(observed_error,health="unknown",operation="unknown",effect="unknown",attempts=0):
    """Pure recommendation; never dispatches, replays or grants permission."""
    if observed_error not in ("none","not-initialized","session-terminated","timeout","denied"):raise ValueError("invalid error")
    if health not in ("unknown","returned","unavailable") or operation not in ("read_only","effectful","unknown") or effect not in ("unknown","confirmed","not_applied") or type(attempts) is not int or attempts<0:raise ValueError("invalid recovery evidence")
    if effect=="confirmed":decision="effect_confirmed_do_not_replay"
    elif observed_error=="denied":decision="review_scope_no_retry"
    elif observed_error=="none":decision="no_recovery_needed"
    elif health=="unknown":decision="probe_health_once"
    elif health=="unavailable":decision="client_transport_blocked"
    elif operation!="read_only":decision="reconcile_effect_no_automatic_replay"
    elif attempts>=1:decision="retry_limit_reached"
    else:decision="retry_verified_read_once"
    return {"decision":decision,"automatic_execution":False,"automatic_write_retry":False,
            "health_is_end_to_end_proof":False,"requires_current_scope":True}

def diagnose(observed_error="none",runner=run):
    _,txt=runner(["systemctl","--user","show",SERVICE,
        "-p","ActiveState","-p","SubState","-p","NRestarts","-p","MainPID"])
    info=dict(x.split("=",1) for x in txt.splitlines() if "=" in x and x.split("=",1)[0] in
              {"ActiveState","SubState","NRestarts","MainPID"})
    active={"active":True,"inactive":False,"failed":False}.get(info.get("ActiveState"))
    rc,journal=runner(["journalctl","--user","-u",SERVICE,"--since","-24h","--no-pager","-o","cat"])
    counts={k:len(re.findall(pattern,journal,re.I)) for k,pattern in PATTERNS.items()} if rc==0 else None
    return {"checked_at":datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "service":SERVICE,"active":active,"service_substate":info.get("SubState","unknown"),
            "restart_count":info.get("NRestarts","unknown"),
            "observed_client_error":observed_error,
            "diagnosis":classify(active,observed_error),
            "journal_pattern_counts":counts,
            "note":"Sin credenciales, líneas del journal ni reinicios. Estado servidor no certifica sesión MCP."}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--observed-error",choices=("none","session-terminated","timeout","not-initialized","denied"),default="none")
    p.add_argument("--health",choices=("unknown","returned","unavailable"),default="unknown")
    p.add_argument("--operation",choices=("read_only","effectful","unknown"),default="unknown")
    p.add_argument("--effect",choices=("unknown","confirmed","not_applied"),default="unknown")
    p.add_argument("--attempts",type=int,default=0)
    args=p.parse_args()
    result=diagnose(args.observed_error);result["recovery"]=recovery_decision(args.observed_error,args.health,args.operation,args.effect,args.attempts)
    print(json.dumps(result,ensure_ascii=False,indent=2))
if __name__=="__main__":main()
