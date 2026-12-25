#!/usr/bin/env python3
import hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 bad=[]; count=0
 for mp in sorted(ROOT.glob('experiments/round24_*/manifest.json')):
  base=mp.parent; m=json.loads(mp.read_text())
  def resolve(name):
   for c in (base/name,base/'data'/name,ROOT/name):
    if c.exists(): return c
   return None
  if 'results_sha256' in m:
   rp=resolve(m.get('results_file','results.json'))
   if not rp or sha(rp)!=m['results_sha256']: bad.append(f'{base.name}:results')
   count+=1
  for k in ('source_sha256','owned_source_sha256','source_files'):
   g=m.get(k)
   if isinstance(g,dict):
    for name,meta in g.items():
     want=meta.get('sha256') if isinstance(meta,dict) else meta
     p=resolve(name)
     if not p or sha(p)!=want: bad.append(f'{base.name}:{name}')
     count+=1
 print(('PASS ' if not bad else 'FAIL ')+f'{count} Round-24 manifest hashes verified' + ('' if not bad else '; '+'; '.join(bad[:5])))
 return 0 if not bad else 1
if __name__=='__main__': sys.exit(main())
