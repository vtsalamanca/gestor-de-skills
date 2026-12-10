#!/usr/bin/env python3
"""Despliegue idempotente y conservador de extensiones del Bibliotecario.

Por defecto solo previsualiza, --apply requiere aprobación del lote. Crea
copias privadas antes de tocar módulos locales, sin reiniciar servicios.
"""
from __future__ import annotations
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import stat

MAPPING={
 "recuperacion_capacidades.py":"recuperacion_capacidades.py",
 "resguardo_manual_personal.py":"importar_manual_personal.py",
 "catalog_mcp_readonly.py":"catalog_mcp_readonly.py",
 "busqueda_fts5.py":"busqueda.py",
 "knowledge_status.py":"knowledge_status.py",
 "vinculos_contexto.py":"vinculos_contexto.py",
 "contexto_operativo.py":"contexto_operativo.py",
 "ciclo_vida_contexto.py":"ciclo_vida_contexto.py",
}

def patch_interface(text):
    if 'if action=="knowledge_transition":' in text:
        old='return knowledge_status.pending(b.DB,req["work"],limit=req.get("limit",10))'
        new='return knowledge_status.pending(b.DB,req["work"],limit=req.get("limit",10),review_offset=req.get("review_offset",0))'
        if text.count(old)==1:return text.replace(old,new,1)
        if text.count(new)==1:return text
        raise ValueError("pending_interface_conflict")
    needle=' if action=="resume":'
    if text.count(needle)!=1:raise ValueError("interface_unknown_version")
    text=text.replace('import sys,json,uuid','import sys,json,uuid\nimport knowledge_status',1)
    return text.replace(needle,''' if action=="knowledge_pending":
  return knowledge_status.pending(b.DB,req["work"],limit=req.get("limit",10),review_offset=req.get("review_offset",0))
 if action=="knowledge_transition":
  return knowledge_status.transition(b.DB,req["work"],req["source_revision"],req["source_ordinal"],
                                    req["status"],req["evidence_revision"],req["evidence_ordinal"],
                                    req["operation_id"])
'''+needle,1)

def patch_context_interface(text):
    text=patch_interface(text)
    block=''' if action in ("compact_context","context_handoff","context_reconcile"):
  import contexto_operativo as co
  snap=co.snapshot(b.DB,req["work"],knowledge_status.pending)
  if action=="compact_context":
   return co.compact(snap,req.get("budget_chars",6000),req.get("include_text",False))
  if action=="context_handoff":
   return co.handoff(co.compact(snap,req.get("budget_chars",6000),False),req["sender"],req["recipient"])
  return co.reconcile(req["envelope"],snap,req["recipient"])
'''
    if block in text:return text
    if any(x in text for x in ("compact_context","context_handoff","context_reconcile")):
        raise ValueError("context_interface_conflict")
    needle=' if action=="resume":'
    if text.count(needle)!=1:raise ValueError("interface_unknown_version")
    return text.replace(needle,block+needle,1)

def patch_lifecycle_interface(text):
    text=patch_context_interface(text)
    block=''' if action in ("active_context","context_essentials","context_detail","context_preview","retention_preview"):
  import ciclo_vida_contexto as lc
  if action=="retention_preview":
   return lc.retention_inventory(b.DB,req["as_of"])
  snap=lc.snapshot(b.DB,req["work"],knowledge_status.pending)
  if action=="active_context":
   return lc.active(snap,req.get("budget_chars",6000))
  if action=="context_preview":
   return co_preview(snap,req.get("budget_chars",2000))
  if action=="context_essentials":
   return lc.essential_page(snap,req.get("offset",0),req.get("limit",10))
  return lc.record_detail(snap,req["revision"],req["ordinal"],req["sha256"])
'''
    # Resolve preview by its existing implementation, no duplicate logic.
    block=block.replace('return co_preview(', 'from contexto_operativo import preview\n   return preview(')
    if block in text:return text
    if any(x in text for x in ("active_context","context_essentials","context_detail","context_preview","retention_preview")):
        raise ValueError("lifecycle_interface_conflict")
    needle=' if action=="resume":'
    if text.count(needle)!=1:raise ValueError("interface_unknown_version")
    return text.replace(needle,block+needle,1)

def patch_brief(text):
    if '"pending_knowledge":' in text:return text
    if text.count('"latest_revision":info["job"]["revision"]}')!=1:raise ValueError("brief_unknown_version")
    text=text.replace('import recuperar_contexto','import recuperar_contexto\nimport knowledge_status\nimport bibliotecario as b',1)
    return text.replace('"latest_revision":info["job"]["revision"]}',
     '"latest_revision":info["job"]["revision"],\n         "pending_knowledge":knowledge_status.pending(b.DB,work,limit=10)}',1)

def patch_catalog_interface(text):
    text=patch_lifecycle_interface(text)
    block=''' if action=="catalog_search":
  from recuperacion_capacidades import catalog_query
  return catalog_query(req["query"],req.get("kind","all"),req.get("limit",5),req.get("group"),req.get("source"))
'''
    if block in text:return text
    if "catalog_search" in text:raise ValueError("catalog_interface_conflict")
    needle=' if action=="resume":'
    if text.count(needle)!=1:raise ValueError("interface_unknown_version")
    return text.replace(needle,block+needle,1)

def patch_action_writer(text, kind):
    """Integrate durable new actions in the two existing atomic writers."""
    if kind=="direct":
        needle='  db.execute("UPDATE jobs SET revision=?,updated=? WHERE id=?",(revision,now,work))'
        line='  knowledge_status.declare_checkpoint_actions(db,operation_id)'
    elif kind=="session":
        needle='  db.execute("UPDATE jobs SET revision=?,updated=? WHERE id=?",(revision+1,b.now(),job))'
        line='  knowledge_status.declare_checkpoint_actions(db,opid)'
    else:raise ValueError("unknown_writer")
    if text.count(needle)!=1:raise ValueError("writer_conflict")
    if line in text:
        if 'import knowledge_status' not in text:raise ValueError("writer_import_conflict")
        return text
    if "declare_checkpoint_actions" in text:raise ValueError("writer_conflict")
    if text.count("import bibliotecario as b")!=1:raise ValueError("writer_import_conflict")
    text=text.replace("import bibliotecario as b","import bibliotecario as b\nimport knowledge_status",1)
    return text.replace(needle,line+"\n"+needle,1)

def plan(source_dir,target_dir):
    source_dir=Path(source_dir);target_dir=Path(target_dir)
    if not target_dir.is_dir() or target_dir.is_symlink():
        raise ValueError("invalid_target")
    changes={}
    for source,target in MAPPING.items():
        raw=(source_dir/source).read_bytes()
        path=target_dir/target
        if path.is_symlink():raise ValueError("symlink_destination")
        if not path.exists() or path.read_bytes()!=raw:changes[target]=raw
    for name,transform in [('interfaz_chat.py',patch_catalog_interface),('resumen_trabajo.py',patch_brief)]:
        path=target_dir/name
        if not path.is_file() or path.is_symlink():raise ValueError("unsafe_existing_module")
        old=path.read_text()
        new=transform(old)
        if new!=old:changes[name]=new.encode()
    # Existing deployments contain both writers; reject partial installations.
    writers=(("registro_directo.py","direct"),("sesiones.py","session"))
    present=[(name,kind) for name,kind in writers if (target_dir/name).exists()]
    if present and len(present)!=len(writers):raise ValueError("partial_writers")
    for name,kind in present:
        path=target_dir/name
        if not path.is_file() or path.is_symlink():raise ValueError("unsafe_writer")
        old=path.read_text();new=patch_action_writer(old,kind)
        if old!=new:changes[name]=new.encode()
    return changes

def apply(source_dir,target_dir,backup_root):
    target_dir=Path(target_dir)
    changes=plan(source_dir,target_dir)
    if not changes:return {"status":"already_current","files":0}
    backup_root=Path(backup_root)
    if backup_root.is_symlink():raise ValueError("unsafe_backup")
    backup_root.mkdir(mode=0o700,parents=True,exist_ok=True)
    os.chmod(backup_root,0o700)
    bundle=backup_root/("bibliotecario-"+datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S"))
    if bundle.exists():raise FileExistsError("backup_collision")
    bundle.mkdir(mode=0o700)
    originals={};modes={}
    for name,raw in changes.items():
        compile(raw,name,'exec')
        existing=target_dir/name
        if existing.is_symlink():raise ValueError("symlink_destination")
        originals[name]=existing.read_bytes() if existing.exists() else None
        modes[name]=stat.S_IMODE(existing.stat().st_mode) if existing.exists() else 0o600
        if originals[name] is not None:
            (bundle/name).write_bytes(originals[name])
            (bundle/name).chmod(0o600)
    manifest={name:{"before":hashlib.sha256(old).hexdigest() if old is not None else None,
                    "after":hashlib.sha256(changes[name]).hexdigest(),"mode":modes[name]} for name,old in originals.items()}
    (bundle/"manifest.json").write_text(json.dumps(manifest,sort_keys=True))
    (bundle/"manifest.json").chmod(0o600)
    staged={};applied=[]
    def stage(name,raw,suffix):
        tmp=target_dir/(name+suffix)
        flags=os.O_WRONLY|os.O_CREAT|os.O_EXCL|getattr(os,'O_NOFOLLOW',0)
        fd=os.open(tmp,flags,0o600)
        try:
            with os.fdopen(fd,'wb') as f:
                f.write(raw);f.flush();os.fchmod(f.fileno(),modes[name]);os.fsync(f.fileno())
        except Exception:
            tmp.unlink(missing_ok=True)
            raise
        return tmp
    try:
        # Prepare every candidate before replacing any target.
        for name,raw in changes.items():
            staged[name]=stage(name,raw,".new-ext")
        for name,tmp in staged.items():
            target=target_dir/name
            if target.is_symlink() or (target.read_bytes() if target.exists() else None)!=originals[name]:
                raise RuntimeError("destination_changed")
            os.replace(tmp,target)
            applied.append(name)
        if any((target_dir/name).read_bytes()!=raw for name,raw in changes.items()):
            raise RuntimeError("postflight_mismatch")
    except Exception as exc:
        # Restore only files installed by this attempt. A crash still requires
        # explicit reconciliation with the private backup manifest.
        try:
            for name in reversed(applied):
                target=target_dir/name
                if target.is_symlink() or target.read_bytes()!=changes[name]:
                    raise RuntimeError("rollback_destination_changed")
                if originals[name] is None:target.unlink()
                else:os.replace(stage(name,originals[name],".restore-ext"),target)
        except Exception as failure:
            raise RuntimeError("rollback_failed; inspect backup "+str(bundle)) from failure
        raise RuntimeError("deployment_failed_rolled_back") from exc
    finally:
        for tmp in staged.values():
            if tmp.exists():tmp.unlink()
    return {"status":"applied","files":len(changes),"backup_dir":str(bundle)}

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--target',type=Path,default=Path.home()/'bibliotecario-piloto')
    p.add_argument('--backup-root',type=Path,default=Path.home()/'.local/state/control-laboratorio/backup-bibliotecario')
    p.add_argument('--apply',action='store_true')
    args=p.parse_args()
    source=Path(__file__).resolve().parent
    if args.apply:
        outcome=apply(source,args.target,args.backup_root)
    else:
        outcome={"status":"dry_run","would_change":sorted(plan(source,args.target))}
    print(json.dumps(outcome,ensure_ascii=False))
if __name__=='__main__':main()
