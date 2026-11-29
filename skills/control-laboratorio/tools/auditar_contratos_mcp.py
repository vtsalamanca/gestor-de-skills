"""Compare explicit MCP descriptor digest captures, not live permissions."""
import argparse,datetime as dt,hashlib,json,pathlib,re
NAME=re.compile(r'^[a-z][a-z0-9_]{1,99}$');SHA=re.compile(r'^[0-9a-f]{64}$')
def load(path):
 p=pathlib.Path(path)
 if p.is_symlink() or not p.is_file() or p.stat().st_size>100000:raise ValueError('invalid capture')
 data=p.read_bytes();rows={}
 for line in data.decode('utf8').splitlines():
  fields=line.split('\t')
  if len(fields)!=2:raise ValueError('invalid row')
  n,h=fields
  if not NAME.fullmatch(n) or not SHA.fullmatch(h) or n in rows:raise ValueError('invalid name/hash or duplicate')
  rows[n]=h
 if not 1<=len(rows)<=500:raise ValueError('capture count')
 return rows,hashlib.sha256(data).hexdigest()
def compare(old,new):
 added=sorted(new.keys()-old.keys());removed=sorted(old.keys()-new.keys());changed=sorted(k for k in old.keys()&new.keys() if old[k]!=new[k])
 return {'added':added,'removed':removed,'descriptor_changed':changed,'unchanged':len(old.keys()&new.keys())-len(changed),'review_required':bool(added or removed or changed),'operational_verified':False,'authorization_granted':False}
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('baseline');p.add_argument('observed');p.add_argument('--expected-count',type=int,required=True);a=p.parse_args()
 old,h1=load(a.baseline);new,h2=load(a.observed)
 if len(new)!=a.expected_count:raise ValueError('incomplete observed catalog')
 r=compare(old,new);r.update(baseline_sha256=h1,observed_sha256=h2,observed_count=len(new));print(json.dumps(r,ensure_ascii=False));return 1 if r['review_required'] else 0
if __name__=='__main__':raise SystemExit(main())
