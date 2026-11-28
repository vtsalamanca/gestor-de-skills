"""Read-only production audit adapter: never opens report messages or dispatches work."""
from datetime import datetime
from pathlib import Path
import hashlib,json
from evaluacion_operativa import audit_ledger

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def housing_summary(report, expected_day):
    if report.get("schema")!="viviendas-daily-1":raise ValueError("unsupported report")
    sources=report.get("sources")
    if not isinstance(sources,dict) or not sources:raise ValueError("missing sources")
    if report.get("source_count")!=len(sources):raise ValueError("source count mismatch")
    observed=datetime.fromisoformat(report["finished"])
    if observed.tzinfo is None:raise ValueError("missing timezone")
    complete={n for n,s in sources.items() if s.get("state")=="COMPLETE"}
    if not isinstance(report.get("completed_sources"),list) or len(report["completed_sources"])!=len(complete) or set(report["completed_sources"])!=complete:raise ValueError("completion mismatch")
    fresh=observed.date().isoformat()==expected_day
    all_complete=len(complete)==len(sources)
    return {"fresh":fresh,"sources":len(sources),"completed":len(complete),
            "pending_or_incomplete":len(sources)-len(complete),
            "housing_count_known":report.get("housing_verified") is not None,
            "state":"ready_for_review" if fresh and all_complete and report.get("status")=="complete" and report.get("housing_verified") is not None else "incomplete",
            "no_changes_verified":False}

def transport_summary(receipt):
    recorded=receipt.get("run_status")=="completed" and receipt.get("result_recorded") is True and receipt.get("failure") is False
    return {"enabled":receipt.get("enabled") is True,"result_recorded":recorded,
            "recipient_confirmation":False,"state":"recorded_unconfirmed" if recorded else "unconfirmed",
            "requires_action":receipt.get("requires_action") is True}

def inspect_housing(report_path, matrix_path, expected_day):
    report_path=Path(report_path);matrix_path=Path(matrix_path)
    if any(p.is_symlink() or not p.is_file() for p in (report_path,matrix_path)):raise ValueError("unsafe report or matrix")
    raw=report_path.read_bytes()
    report=json.loads(raw)
    result=housing_summary(report,expected_day)
    active_raw=matrix_path.read_bytes()
    active=json.loads(active_raw)
    recorded=report.get("matrix",{})
    file=active.get("file")
    if not isinstance(file,str) or Path(file).name!=file:raise ValueError("invalid matrix pointer")
    matrix_file=matrix_path.parent/file
    if matrix_file.is_symlink() or not matrix_file.is_file():raise ValueError("invalid matrix file")
    result["matrix_matches_active"]=recorded.get("file")==file and recorded.get("sha256")==active.get("sha256")==sha(matrix_file)
    if not result["matrix_matches_active"]:result["state"]="incomplete"
    result["report_sha256"]=hashlib.sha256(raw).hexdigest()
    result["snapshot_stable"]=report_path.read_bytes()==raw and matrix_path.read_bytes()==active_raw
    if not result["snapshot_stable"]:result["state"]="incomplete"
    return result


def check_reports(db, jobs, day):
    from contextlib import closing
    import sqlite3
    from supervision_diaria import inspect
    expected=datetime.fromisoformat(day).date()
    summary=audit_ledger(db)
    results=[]
    with closing(sqlite3.connect(Path(db).resolve().as_uri()+"?mode=ro",uri=True,timeout=3)) as c:
        c.execute("PRAGMA query_only=ON")
        for name,cfg in jobs.items():
            row=c.execute("SELECT state,proof_sha,created_at FROM operations WHERE key=?",("daily:"+name+":"+day,)).fetchone()
            observed=None
            report_error=None
            if row:
                state,proof,created=row
                try:
                    when=datetime.fromisoformat(created)
                    if when.tzinfo is not None:observed=inspect(cfg["report"],cfg,expected,int(when.timestamp()*1e9))
                    else:report_error="timestamp_timezone_missing"
                except (OSError,ValueError,TypeError) as exc:report_error=type(exc).__name__
                if observed is None and report_error is None:report_error="report_not_verified"
            results.append({"job":name,"day":day,"ledger_state":row[0] if row else "missing",
                "report_verified":bool(row and row[0]=="succeeded" and observed and observed==row[1]),
                "delivery_confirmed":False,"report_error":report_error})
    return {"ledger":summary,"daily_reports":results}

def main():
    import argparse
    from supervision_diaria import JOBS
    from zoneinfo import ZoneInfo
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--day",default=datetime.now(ZoneInfo("Europe/Madrid")).date().isoformat())
    a=ap.parse_args()
    try:
        if datetime.fromisoformat(a.day).date().isoformat()!=a.day:raise ValueError("day format")
        home=Path.home()
        db=home/".local/state/control-laboratorio/operaciones.sqlite3"
        out=check_reports(db,JOBS,a.day)
        v=home/"proyectos/_gestion/viviendas"
        out["housing"]=inspect_housing(v/"daily-state/latest-report.json",v/"matriz-cobertura-activa.json",a.day)
        out["dispatch_or_recipient_confirmation"]=False
        out["state"]="review_required"
        print(json.dumps(out,ensure_ascii=False));return 0
    except (OSError,ValueError,TypeError,KeyError) as e:
        print(json.dumps({"state":"audit_incomplete","error_type":type(e).__name__}));return 2
if __name__=="__main__":raise SystemExit(main())
