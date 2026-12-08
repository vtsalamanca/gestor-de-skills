#!/usr/bin/env python3
"""Diagnóstico privado, de solo lectura, sin red ni reparaciones automáticas."""
from __future__ import annotations
import argparse
from datetime import datetime, timezone, timedelta
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sqlite3
import re
from contextlib import closing
from zoneinfo import ZoneInfo

SERVICES=("control-debian-sustituto.service","control-debian-audit-retention.service")
TIMERS=("buscar-curro-laboratorio.timer","educamos-diario-laboratorio.timer","viviendas-laboratorio.timer")
JOBS=("buscar-curro-laboratorio.service","educamos-diario-laboratorio.service")
AUDIT_JOBS=JOBS+("viviendas-laboratorio.service",)
UID=os.getuid()

def result(status, detail):
    return {"status":status,"detail":detail}

def command(args, timeout=4):
    try:
        r=subprocess.run(args,capture_output=True,text=True,timeout=timeout,check=False)
        return r.returncode,r.stdout.strip()
    except (OSError, subprocess.TimeoutExpired):
        return 127,""

def check_audit(home):
    base=home/"utilidades/control-laboratorio"
    try:
        report=json.loads((base/"auditoria-homologacion.json").read_text())
        data=(base/"evidencias.json").read_bytes()
        evidence=json.loads(data)
        if report["total"]!=len(report["tools"]) or len({x["name"] for x in report["tools"]})!=report["total"]:
            return result("error","audit inventory inconsistent")
        if report["sources"]["evidence_sha256"]!=hashlib.sha256(data).hexdigest():
            return result("error","audit evidence hash mismatch")
        if not isinstance(evidence.get("checks"),dict):
            return result("error","audit evidence schema invalid")
        complete=report["counts"].get("homologada_en_alcance",0)
        other=sum(v for k,v in report["counts"].items() if k!="homologada_en_alcance")
        if complete+other!=report["total"]:
            return result("error","audit count mismatch")
        return result("ok" if other==0 else "warning",
                      f"audit checked {complete}/{report['total']} in documented scopes; checks={len(evidence['checks'])}")
    except (OSError,KeyError,TypeError,ValueError,UnicodeError):
        return result("error","audit unavailable or unreadable")

def check_clock():
    """No network or privileged repair. Synchronization flag is not an offset measurement."""
    rc, body = command(["timedatectl", "show", "-p", "NTP", "-p", "NTPSynchronized"])
    if rc != 0:
        return result("warning", "clock synchronization could not be queried")
    fields = dict(line.split("=", 1) for line in body.splitlines() if "=" in line)
    if any(fields.get(k) not in ("yes", "no") for k in ("NTP", "NTPSynchronized")):
        return result("warning", "clock synchronization state incomplete")
    if fields["NTP"] != "yes" or fields["NTPSynchronized"] != "yes":
        return result("error", "NTP inactive or clock not synchronized; verify time before sensitive operations")
    return result("ok", "NTP active and synchronized; external offset not measured")

def check_services():
    out={}
    for name in SERVICES:
        rc,body=command(["systemctl","--user","is-active",name])
        out[name]=result("ok" if (rc==0 and body=="active") else "error",
                         "active" if rc==0 and body=="active" else "inactive or inaccessible")
    for name in TIMERS:
        rc,body=command(["systemctl","--user","is-active",name])
        out[name]=result("ok" if (rc==0 and body=="active") else "warning",
                         "active" if rc==0 and body=="active" else "timer inactive or inaccessible")
    return out

def check_last_trigger(timer,now=None):
    rc,body=command(["systemctl","--user","show",timer,"-p","LastTriggerUSec","--no-pager"])
    if rc:
        return result("warning","last trigger unavailable")
    raw=body.partition("=")[-1].split()
    if len(raw)<4 or raw[1]=="n/a":
        return result("warning","no recorded last trigger")
    try:
        when=datetime.fromisoformat(raw[1]+"T"+raw[2]).replace(tzinfo=ZoneInfo("Europe/Madrid"))
        age=((now or datetime.now(timezone.utc))-when).total_seconds()
        if age< -120:
            return result("warning","last trigger in the future")
        return result("ok" if age<=48*3600 else "warning",
                      f"last trigger age_hours={max(0,age)/3600:.1f}")
    except (ValueError,IndexError):
        return result("warning","last trigger date not understood")

def check_job_supervision(job):
    rc,body=command(["systemctl","--user","show",job,
                     "-p","ExecStart","-p","DropInPaths","--no-pager"])
    if rc:
        return result("warning","supervision binding unavailable")
    if "supervision_diaria.py" not in body or "10-supervisor.conf" not in body:
        return result("warning","supervised daily job not configured")
    return result("ok","supervisor adapter loaded; no execution implied")

DEPLOYMENT_PATHS=set(['.config/systemd/user/buscar-curro-laboratorio.service.d/30-readonly-audit.conf', '.config/systemd/user/educamos-diario-laboratorio.service.d/30-readonly-audit.conf', '.config/systemd/user/laboratorio-doctor.service', '.config/systemd/user/viviendas-laboratorio.service.d/30-readonly-audit.conf', '.local/libexec/control-laboratorio/agent_review.py', '.local/libexec/control-laboratorio/postflight_daily.py', 'proyectos/gestor-de-skills/deploy/systemd/laboratorio-doctor.service', 'proyectos/gestor-de-skills/skills/acceso_webs/tools/comparar_snapshots.py', 'proyectos/gestor-de-skills/skills/control-laboratorio/tools/evaluacion_operativa.py', 'proyectos/gestor-de-skills/skills/control-laboratorio/tools/laboratorio_doctor.py', 'proyectos/gestor-de-skills/skills/ingenieria-fiable/tools/plan_operativo.py', 'proyectos/goose-laboratorio/.goosehints', 'proyectos/goose-laboratorio/laboratorio_mcp.py', 'proyectos/tutorial-generico/control-debian/sustituto-dc-independiente/workspace/pupilo-qwen/igor/igor_agent_scope.py', 'proyectos/tutorial-generico/control-debian/sustituto-dc-independiente/workspace/pupilo-qwen/igor/igor_agente.py', 'proyectos/tutorial-generico/control-debian/sustituto-dc-independiente/workspace/pupilo-qwen/igor/igor_canal.py', 'utilidades/control-laboratorio/auditar_contratos_mcp.py', 'utilidades/control-laboratorio/contratos-mcp.tsv', 'utilidades/control-laboratorio/evidencias-vigentes.json', 'utilidades/control-laboratorio/herramientas-expuestas.tsv', 'utilidades/control-laboratorio/inventario-mcp.json', 'utilidades/control-laboratorio/inventario-mcp.md'])
def check_deployed_integrity(home):
    import stat
    manifest=home/'utilidades/control-laboratorio/integridad-despliegue.json'
    if not manifest.exists():return result('unknown','deployment integrity baseline not configured')
    def secure_read(p,limit,private=False):
        if p.resolve(strict=True)!=p:raise ValueError('noncanonical path')
        fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK|os.O_CLOEXEC)
        with os.fdopen(fd,'rb') as f:
            s=os.fstat(f.fileno())
            if not stat.S_ISREG(s.st_mode) or s.st_uid!=os.getuid() or s.st_nlink!=1 or s.st_mode&0o022 or (private and s.st_mode&0o077) or s.st_size>limit:raise ValueError('unsafe metadata')
            b=f.read(limit+1)
            if len(b)>limit:raise ValueError('oversized file')
            return b,stat.S_IMODE(s.st_mode)
    try:
        d=json.loads(secure_read(manifest,65536,True)[0]);rows=d['rows']
        if d['schema']!=1 or not isinstance(rows,list) or not 1<=len(rows)<=100:raise ValueError('invalid baseline')
        seen=set();bad=0
        for row in rows:
            if set(row)!={'path','sha256','mode'}:raise ValueError('invalid row')
            rel=Path(row['path'])
            if rel.is_absolute() or '..' in rel.parts or str(rel)!=row['path'] or row['path'] not in DEPLOYMENT_PATHS or row['path'] in seen:raise ValueError('unreviewed path or duplicate')
            seen.add(row['path'])
            if not re.fullmatch(r'[a-f0-9]{64}',row['sha256']) or (row['mode'] is not None and (type(row['mode']) is not int or not 0<=row['mode']<=0o777)):raise ValueError('invalid baseline metadata')
            try:
                raw,mode=secure_read(home/rel,1024*1024)
                if hashlib.sha256(raw).hexdigest()!=row['sha256'] or (row['mode'] is not None and mode!=row['mode']):bad+=1
            except (OSError,ValueError):bad+=1
        if seen!=DEPLOYMENT_PATHS:raise ValueError('incomplete baseline')
        return result('error' if bad else 'ok',f'deployment integrity {len(rows)-bad}/{len(rows)}; same-user baseline, not a security guarantee')
    except (OSError,ValueError,TypeError,KeyError,AttributeError):return result('error','deployment integrity baseline invalid or unavailable')


def check_inventory(home,now=None):
    base=home/'utilidades/control-laboratorio';p=base/'inventario-mcp.json'
    if not p.exists():return result('unknown','current catalog not captured')
    try:
        d=json.loads(p.read_text());names={x['name'] for x in d['tools']}
        raw=(base/'contratos-mcp.tsv').read_bytes();desc=(base/'herramientas-expuestas.tsv').read_bytes()
        if not d.get('contract_capture_sha256'):return result('warning','catalog lacks individual contract digest baseline')
        if hashlib.sha256(raw).hexdigest()!=d['contract_capture_sha256'] or hashlib.sha256(desc).hexdigest()!=d['input_sha256']:return result('error','catalog capture hash mismatch')
        rows=[l.split('\t') for l in raw.decode().splitlines()]
        if any(len(x)!=2 or not re.fullmatch(r'[a-f0-9]{64}',x[1]) for x in rows):return result('error','invalid contract digest row')
        if len(rows)!=d['total'] or len(names)!=d['total'] or {x[0] for x in rows}!=names:return result('error','catalog names or count mismatch')
        when=datetime.fromisoformat(d['captured_at']);age=((now or datetime.now(timezone.utc))-when).total_seconds()
        if age< -120 or age>7*86400:return result('warning','catalog snapshot stale or future; recapture required')
        historic=json.loads((base/'auditoria-homologacion.json').read_text());hn={x['name'] for x in historic['tools']}
        if hn!=names:return result('warning',f'current capture {len(names)} tools; historical audit {len(hn)}; {len(names-hn)} new, {len(hn-names)} removed; review required')
        return result('ok',f'captured {len(names)} descriptors verified; operational authorization not implied')
    except (OSError,KeyError,ValueError,TypeError,UnicodeError):return result('error','current catalog unavailable or invalid')

def historical_completion(job,now):
    rc,body=command(['journalctl','--user','-u',job,'--since','48 hours ago','-o','json','--no-pager','-n','1000'],timeout=5)
    if rc:return result('warning','historical job completion unavailable')
    events=[]
    for line in body.splitlines():
        try:
            e=json.loads(line)
            if e.get('_UID')!=str(UID) or e.get('_EXE')!='/usr/lib/systemd/systemd' or e.get('_COMM')!='systemd' or e.get('_SYSTEMD_USER_UNIT')!='init.scope' or e.get('USER_UNIT')!=job:continue
            if e.get('MESSAGE_ID') not in ('7d4958e842da4a758f6c1cdc7b36dcc5','39f53479d3a045ac8e11786248231fbf','be02cf6855d2428ba40df7e9d022f03d'):continue
            inv=e.get('USER_INVOCATION_ID','');boot=e.get('_BOOT_ID','')
            if not re.fullmatch(r'[a-f0-9]{32}',inv) or not re.fullmatch(r'[a-f0-9]{32}',boot):continue
            ts=datetime.fromtimestamp(int(e['__REALTIME_TIMESTAMP'])/1e6,timezone.utc)
            events.append((ts,e['MESSAGE_ID'],e.get('JOB_RESULT'),boot,inv))
        except (ValueError,KeyError,TypeError,OverflowError,OSError):continue
    if not events:return result('warning','no trusted historical completion')
    ts,mid,job_result,boot,inv=max(events,key=lambda x:x[0])
    age=(now-ts).total_seconds()
    if mid!='39f53479d3a045ac8e11786248231fbf' or job_result!='done' or not 0<=age<=48*3600:return result('warning','latest historical invocation incomplete, failed or stale')
    if not any(m=='7d4958e842da4a758f6c1cdc7b36dcc5' and b==boot and i==inv and t<=ts for t,m,_,b,i in events):return result('warning','missing matching historical start')
    return result('ok',f'journal process success age_hours={age/3600:.1f}; downstream delivery unverified')

def check_postflight(job):
    rc,body=command(['systemctl','--user','show',job,'-p','DropInPaths','-p','ExecStopPost','--no-pager'])
    if rc or '30-readonly-audit.conf' not in body or 'postflight_daily.py' not in body:return result('warning','postflight binding unavailable')
    return result('ok','postflight configured; no delivery implied')


def check_daily_evidence(home,job,now):
    short={'buscar-curro-laboratorio.service':'buscar-curro','educamos-diario-laboratorio.service':'educamos','viviendas-laboratorio.service':'viviendas'}[job]
    p=home/'.local/state/control-laboratorio/daily-audit'/(short+'.json')
    try:
        if p.is_symlink() or not p.is_file() or p.stat().st_mode&0o077 or p.stat().st_uid!=os.getuid() or p.stat().st_size>100000:return result('warning','private receipt unavailable or unsafe')
        d=json.loads(p.read_text());seen=datetime.fromisoformat(d['observed_at']);age=(now-seen).total_seconds()
        if d['job']!=short or d['day']!=seen.astimezone(ZoneInfo('Europe/Madrid')).date().isoformat() or not 0<=age<=48*3600:return result('warning','receipt identity or freshness not established')
        if d['origin']!='systemd_poststop' or d['audit_state']!='observed' or d['service_result']!='success':return result('warning','automatic observed receipt missing')
        a=d['audit'];
        if short=='viviendas':
            h=a['housing'];total=h.get('sources');done=h.get('completed')
            if type(total) is not int or type(done) is not int or not 0<=done<=total or total==0:return result('warning','housing coverage unknown')
            if done!=total or h.get('state')=='incomplete' or h.get('fresh') is not True or h.get('matrix_matches_active') is not True:return result('warning',f'housing coverage {done}/{total}; delivery unverified')
        else:
            rows=[x for x in a['daily_reports'] if x.get('job')==short and x.get('day')==d['day']]
            if len(rows)!=1 or rows[0].get('ledger_state')!='succeeded' or rows[0].get('report_verified') is not True:return result('warning','report readback not verified for run')
        return result('ok',f'report evidence age_hours={age/3600:.1f}; source coverage and delivery separately assessed')
    except (OSError,KeyError,TypeError,ValueError,AttributeError):return result('warning','receipt unreadable or incomplete')


def check_job_completion(job,now=None):
    rc,body=command(["systemctl","--user","show",job,"-p","Result","-p","ExecMainStatus","-p","ExecMainExitTimestamp","-p","ActiveState","--no-pager"])
    if rc:
        return result("warning","job completion unavailable")
    fields=dict(line.split("=",1) for line in body.splitlines() if "=" in line)
    if fields.get("Result")!="success" or fields.get("ExecMainStatus")!="0":
        return result("warning","job last process result not successful")
    if fields.get("ActiveState") in ("active","activating","deactivating","failed"):
        return result("warning","job not idle with successful completion")
    raw=fields.get("ExecMainExitTimestamp","").split()
    if len(raw)<4:
        return historical_completion(job,now or datetime.now(timezone.utc))
    try:
        when=datetime.fromisoformat(raw[1]+"T"+raw[2]).replace(tzinfo=ZoneInfo("Europe/Madrid"))
        age=((now or datetime.now(timezone.utc))-when).total_seconds()
    except (ValueError,IndexError):
        return result("warning","job completion timestamp invalid")
    if age< -120 or age>48*3600:
        return result("warning","job last success missing or stale")
    return result("ok",f"process success age_hours={max(0,age)/3600:.1f}; downstream delivery unverified")

def check_node_process():
    """Linux thread names can say MainThread; inspect cmdline, never print it."""
    root=Path("/proc")
    try:
        for path in root.iterdir():
            if not path.name.isdecimal():
                continue
            try:
                if path.stat().st_uid!=UID:
                    continue
                cmdline=(path/"cmdline").read_bytes()
                if b"sustituto-dc-independiente/node_modules/@wonderwhy-er/desktop-commander/dist/index.js" in cmdline:
                    return result("ok","generic MCP Node.js child present")
            except (OSError,PermissionError,ProcessLookupError):
                continue
    except OSError:
        return result("warning","process table inaccessible")
    return result("error","generic MCP Node.js child absent")

def check_docs(home):
    p=home/"proyectos/gestor-de-skills/skills/bibliotecario-memoria/SKILL.md"
    try:
        text=p.read_text(encoding="utf-8")
    except OSError:
        return result("warning","bibliotecario skill unavailable")
    if "43 herramientas" in text:
        return result("warning","bibliotecario instructions refer to historical 43-tool catalog")
    return result("ok","no detected historical 43-tool reference")

def check_supervisor(home):
    db=home/".local/state/control-laboratorio/operaciones.sqlite3"
    if not db.is_file():
        return result("unknown","daily operations not yet supervised")
    if db.is_symlink() or db.stat().st_mode & 0o077:
        return result("error","supervisor ledger permissions unsafe")
    try:
        with closing(sqlite3.connect(db.resolve().as_uri()+"?mode=ro",uri=True,timeout=3)) as connection:
            rows=connection.execute("SELECT state,COUNT(*) FROM operations GROUP BY state").fetchall()
        counts=dict(rows)
    except (sqlite3.Error,OSError):
        return result("error","supervisor ledger unreadable")
    unsettled=sum(counts.get(s,0) for s in ("unknown","running","failed_effects_unknown"))
    status="warning" if unsettled else "ok"
    detail=(f"operations={sum(counts.values())}, unsettled={unsettled}, "
            f"failed_effects_unknown={counts.get('failed_effects_unknown',0)}; "
            "no replay performed")
    return result(status,detail)

def check_git(home):
    repo=home/"proyectos/gestor-de-skills"
    rc,out=command(["git","-C",str(repo),"status","--porcelain=v1"],timeout=5)
    if rc:
        return result("warning","skills Git status unavailable")
    if out:
        return result("warning",f"skills repository has {len(out.splitlines())} uncommitted paths")
    return result("ok","skills repository clean")

def doctor(home,with_systemd=True):
    now=datetime.now(timezone.utc)
    checks={"audit":check_audit(home),"skills_docs":check_docs(home),"skills_git":check_git(home),"supervisor":check_supervisor(home)}
    checks["deployed_integrity"]=check_deployed_integrity(home)
    checks["catalog_capture"]=check_inventory(home,now)
    if with_systemd:
        checks["clock_sync"]=check_clock()
        checks.update(check_services())
        checks["node_child"]=check_node_process()
        for timer in TIMERS:
            checks["last_"+timer]=check_last_trigger(timer,now)
        for job in AUDIT_JOBS:
            checks["last_success_"+job]=check_job_completion(job,now)
            checks["postflight_"+job]=check_postflight(job)
            checks["report_evidence_"+job]=check_daily_evidence(home,job,now)
        for job in JOBS:
            checks["supervision_"+job]=check_job_supervision(job)
    else:
        checks["live_services"]=result("unknown","not queried in fixture mode")
    checks["full_vm_restore"]=result("unknown","not certified: synthetic SQLite restore is not a full VM restore")
    status=("error" if any(x["status"]=="error" for x in checks.values()) else
            "warning" if any(x["status"]=="warning" for x in checks.values()) else "ok")
    return {"schema_version":1,"checked_at":now.isoformat(timespec="seconds"),
            "status":status,"checks":checks,"automatic_repairs":False}

def save_report(path,body):
    path.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
    if path.is_symlink() or (path.parent.stat().st_mode&0o077):
        raise PermissionError("unsafe doctor report destination")
    tmp=path.with_name(".doctor-ultimo.tmp")
    data=(json.dumps(body,ensure_ascii=False,indent=2)+"\n").encode()
    flags=os.O_CREAT|os.O_WRONLY|os.O_EXCL|getattr(os,"O_NOFOLLOW",0)
    fd=os.open(tmp,flags,0o600)
    try:
        with os.fdopen(fd,"wb") as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp,path)
    finally:
        if tmp.exists():tmp.unlink()

def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("--home",type=Path,default=Path.home())
    a.add_argument("--no-systemd",action="store_true")
    a.add_argument("--save",action="store_true")
    args=a.parse_args()
    report=doctor(args.home,not args.no_systemd)
    if args.save:
        save_report(args.home/".local/state/control-laboratorio/doctor-ultimo.json",report)
    print(json.dumps(report,ensure_ascii=False))
    if report["status"]=="error":
        raise SystemExit(2)
    if report["status"]=="warning":
        raise SystemExit(1)

if __name__=="__main__":
    main()
