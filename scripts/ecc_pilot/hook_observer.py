"""Opt-in local hook observer. Store only pseudonymized metadata, never contents.
No tool decisions, model requests, transcript reads, or automatic hook trust.
"""
import argparse,fcntl,json,os,stat,sys
from pathlib import Path
from .codex_events import parse
LIMIT=10_000_000
def private_dir(path,create=False):
 p=Path(path)
 if not p.is_absolute():raise ValueError("absolute private path required")
 if create:p.mkdir(mode=0o700,parents=False,exist_ok=True)
 if p.is_symlink() or not p.is_dir() or p.resolve()!=p:raise PermissionError("unsafe directory")
 st=p.stat()
 if st.st_uid!=os.getuid() or st.st_mode&0o077:raise PermissionError("private directory required")
 return p
def fd_private(path,flags):
 fd=os.open(path,flags|os.O_NOFOLLOW,0o600)
 st=os.fstat(fd)
 if not stat.S_ISREG(st.st_mode) or st.st_uid!=os.getuid() or st.st_mode&0o077 or st.st_nlink!=1:
  os.close(fd);raise PermissionError("unsafe state file")
 return fd
def init(path):
 p=private_dir(path,True)
 fd=fd_private(p/"observer.key",os.O_WRONLY|os.O_CREAT|os.O_EXCL)
 with os.fdopen(fd,"wb") as f:f.write(os.urandom(32));f.flush();os.fsync(f.fileno())
def observe(path,raw):
 p=private_dir(path)
 with os.fdopen(fd_private(p/"observer.key",os.O_RDONLY),"rb") as f:key=f.read(33)
 if len(key)!=32:raise ValueError("invalid key")
 result=parse(raw,key)
 line=(json.dumps(result,sort_keys=True)+"\n").encode()
 with os.fdopen(fd_private(p/"events.jsonl",os.O_WRONLY|os.O_CREAT|os.O_APPEND),"ab") as f:
  fcntl.flock(f,fcntl.LOCK_EX)
  if os.fstat(f.fileno()).st_size+len(line)>LIMIT:raise ValueError("observer quota exceeded")
  f.write(line);f.flush();os.fsync(f.fileno())
 return result
def main():
 ap=argparse.ArgumentParser();ap.add_argument("mode",choices=("init","observe"));ap.add_argument("state");a=ap.parse_args()
 try:
  if a.mode=="init":init(a.state)
  else:observe(a.state,sys.stdin.buffer.read(1_000_001))
 except (OSError,ValueError,TypeError,UnicodeError):
  print("ECC observer: event not recorded",file=sys.stderr)
  # Observer failure must not override existing policy or force continuation.
  return 1
 if a.mode=="observe":print("{}")
 return 0
if __name__=="__main__":raise SystemExit(main())
