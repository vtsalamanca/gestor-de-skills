"""Import official user-downloaded skill archives privately. Never execute archive members."""
import hashlib, io, json, os, re, stat, tempfile, zipfile
from pathlib import Path, PurePosixPath
SLUG = re.compile(r"[a-z0-9_-]{1,100}")
def sha(b): return hashlib.sha256(b).hexdigest()
def import_archive(src, root):
    src, root = Path(src), Path(root)
    slug = src.stem
    if not SLUG.fullmatch(slug) or src.is_symlink() or not src.is_file(): raise ValueError("archive")
    if src.stat().st_size>2_000_000: raise ValueError("archive size")
    raw=src.read_bytes()
    if len(raw)>2_000_000: raise ValueError("archive size")
    root.mkdir(mode=0o700,parents=False,exist_ok=True)
    if root.is_symlink() or root.stat().st_uid!=os.getuid() or root.stat().st_mode&0o077: raise ValueError("private root")
    target=root/slug
    if target.exists() or target.is_symlink(): raise FileExistsError(target)
    with zipfile.ZipFile(io.BytesIO(raw)) as z, tempfile.TemporaryDirectory(dir=root) as tmp:
        entries=z.infolist()
        if len(entries)>100 or sum(e.file_size for e in entries)>4_000_000 or len(set(e.filename for e in entries))!=len(entries): raise ValueError("archive inventory")
        base=Path(tmp)/slug; base.mkdir(mode=0o700)
        files={}
        for e in entries:
            q=PurePosixPath(e.filename)
            if q.is_absolute() or ".." in q.parts or "\\" in e.filename or q.parts[0]!=slug or stat.S_ISLNK(e.external_attr>>16): raise ValueError("unsafe member")
            if e.is_dir(): continue
            if len(q.parts)<2: raise ValueError("invalid member")
            b=z.read(e)
            rel=PurePosixPath(*q.parts[1:])
            if str(rel) in files: raise ValueError("duplicate normalized member")
            files[str(rel)]=sha(b)
            if rel.suffix.lower() not in (".md",".yaml",".yml"): continue
            dest=base.joinpath(*rel.parts); dest.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
            dest.write_bytes(b); dest.chmod(0o600)
        content=(base/"SKILL.md").read_bytes()
        header=content.decode("utf-8").split("---",2)
        if len(header)!=3 or not re.search(r"(?m)^name:\s*"+re.escape(slug)+r"\s*$",header[1]): raise ValueError("name mismatch")
        if z.testzip() is not None: raise ValueError("archive CRC")
        version=re.search(r"(?m)^version:\s*([a-zA-Z0-9.+_-]+)\s*$",header[1])
        manifest={"schema":1,"source":"official_user_export","name":slug,"version":version.group(1) if version else None,"archive_sha256":sha(raw),"files":files}
        for path,data in ((base/"original.zip",raw),(base/"manifest.json",(json.dumps(manifest,indent=2,sort_keys=True)+"\n").encode())):
            path.write_bytes(data);path.chmod(0o600)
        os.rename(base,target)
        return {"name":slug,"version":manifest["version"],"archive_sha256":manifest["archive_sha256"],"manual_sha256":files["SKILL.md"],"members":len(files)}
if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("archive",type=Path,nargs="+")
    p.add_argument("--root",type=Path,default=Path.home()/"bibliotecario-piloto"/"manuales-personales")
    args=p.parse_args()
    os.umask(0o077)
    for archive in args.archive:
        print(json.dumps(import_archive(archive,args.root)))
