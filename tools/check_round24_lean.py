#!/usr/bin/env python3
"""Check Round-24 CausalOrganization Lean modules, metadata and theorem correspondence."""
import argparse,csv,json,re,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
PROJ=ROOT/'proofs/lean_mathlib'
LIB=PROJ/'NecessaryOrganizationMathlib/CausalOrganization'
META=PROJ/'causal_organization_metadata'
EXPECTED=['CausalEvent','CausalDelay','CausalGraph','CausalMemory','CausalSpatial','CausalRegularization','CausalCommitment','CausalCadenceBridge','CausalBinaryCode','CausalPriority','CausalProjective','CausalGraphDefs','CausalHigherOrder']
ALLOWED={'propext','Classical.choice','Quot.sound'}
FORBIDDEN=['sorry','admit','native_decide','unsafe','axiom']
def strip_comments(t):
 t=re.sub(r'/-.*?-/','',t,flags=re.S); return re.sub(r'--[^\n]*','',t)
def check():
 errs=[]; details={}
 files=sorted(LIB.glob('*.lean'))
 for m in EXPECTED:
  if not (LIB/f'{m}.lean').exists(): errs.append(f'missing_module:{m}')
 for p in files:
  src=strip_comments(p.read_text())
  for tok in FORBIDDEN:
   if tok in src: errs.append(f'forbidden:{p.name}:{tok}')
 # build nested modules first (so the umbrella check works on a clean checkout)
 targets=['NecessaryOrganizationMathlib.CausalOrganization.'+m for m in EXPECTED]
 rb=subprocess.run(['lake','build',*targets],cwd=str(PROJ),capture_output=True,text=True)
 if rb.returncode!=0 or 'error:' in (rb.stdout+rb.stderr):
  errs.append('nested_lake_build_failed')
 # build/probe via lean on umbrella
 umb=PROJ/'CausalOrganizationMathlib.lean'
 if not umb.exists(): errs.append('missing_umbrella')
 else:
  r=subprocess.run(['lake','env','lean','CausalOrganizationMathlib.lean'],cwd=str(PROJ),capture_output=True,text=True)
  out=r.stdout+r.stderr
  details['build_tail']=out[-1200:]
  if r.returncode!=0 or 'error:' in out: errs.append('lean_build_failed')
  # gather theorem names declared in nested lib
  names=[]
  for p in files:
   txt=strip_comments(p.read_text())
   ns=[]; mod='NecessaryOrganizationMathlib.CausalOrganization.'+p.stem
   for line in txt.splitlines():
    line=line.strip()
    m=re.match(r'namespace\s+([A-Za-z0-9_.]+)',line)
    if m: ns.append(m.group(1)); continue
    m=re.match(r'end\s+([A-Za-z0-9_.]+)?',line)
    if m and line.startswith('end '):
     if m.group(1) and ns and ns[-1]==m.group(1): ns.pop()
     elif not m.group(1) and ns: ns.pop()
     continue
    m=re.match(r'theorem\s+([A-Za-z0-9_\']+)',line)
    if m and not line.startswith('private '):
     names.append('.'.join(ns+[m.group(1)]))
  details['theorem_count']=len(names)
  probe='\n'.join('import NecessaryOrganizationMathlib.CausalOrganization.'+m for m in EXPECTED)+'\n\n'+'\n'.join(f'#check @{n}' for n in names)+'\n\n'+'\n'.join(f'#print axioms {n}' for n in names)+'\n'
  Path('/tmp/causal_probe.lean').write_text(probe)
  r2=subprocess.run(['lake','env','lean','/tmp/causal_probe.lean'],cwd=str(PROJ),capture_output=True,text=True)
  pout=r2.stdout+r2.stderr
  missing=[n for n in names if n not in pout]
  if r2.returncode!=0 or missing: errs.append(f'probe_failed:missing={missing[:3]} rc={r2.returncode}')
  bad=[]
  for m in re.finditer(r"'([^']+)' depends on axioms: \[(.*?)\]",pout,flags=re.S):
   used={a.strip() for a in m.group(2).split(',') if a.strip()}
   if used-ALLOWED: bad.append((m.group(1),sorted(used-ALLOWED)))
  if bad: errs.append(f'bad_axioms:{bad[:3]}')
  if 'sorryAx' in pout: errs.append('sorryAx')
  # theorem map coverage
  tm=(META/'theorem_map.tsv').read_text() if (META/'theorem_map.tsv').exists() else ''
  for n in names:
   if n not in tm: errs.append(f'missing_theorem_map:{n}')
  cl=list(csv.DictReader((META/'claims.tsv').open(newline='',encoding='utf-8'),delimiter='\t')) if (META/'claims.tsv').exists() else []
  for row in cl:
   if row['status'] not in {'proved','independently reproduced','conjectural','refuted'}: errs.append(f'bad_claim_status:{row["id"]}')
   if row['owner']!='necessary-organization-mathlib' or row['round']!='24': errs.append(f'bad_claim_meta:{row["id"]}')
 return {'overall':'PASS' if not errs else 'FAIL','errors':errs,'modules':len(files),'theorems':details.get('theorem_count'),'details':details}
def main():
 ap=argparse.ArgumentParser(); ap.add_argument('--json',action='store_true'); a=ap.parse_args()
 out=check(); print(json.dumps(out,indent=2) if a.json else (out['overall']+' modules='+str(out['modules'])+' theorems='+str(out['theorems'])+' '+'; '.join(out['errors'][:5])))
 return 0 if out['overall']=='PASS' else 1
if __name__=='__main__': sys.exit(main())
