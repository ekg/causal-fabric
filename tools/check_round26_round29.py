#!/usr/bin/env python3
import argparse,csv,hashlib,json,re,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; PROJ=ROOT/'proofs/lean_mathlib'
LANE=ROOT/'experiments/round26_round29'
LEAN='proofs/lean_mathlib/round26_metadata/Round29/CausalAvailabilityRealization.lean'
BASE='29b4bd08b512757b45bec5749a9828008a99b7d5'
ALLOWED_AXIOMS={'propext','Classical.choice','Quot.sound'}
FORBIDDEN=['sorry','admit','native_decide','unsafe','axiom']
P='NecessaryOrganizationMathlib.Round29.CausalAvailabilityRealization.'
KEY={P+'viewSet_subset':['viewSet','Finset.univ'],P+'local_state_space_card':['Fintype.card (Finset R)','2 ^ Fintype.card R'],P+'successful_mem_viewSet':['Successful','viewSet'],P+'outLocal_view':['outLocal','C.obs'],P+'viewCriterion_realizes':['netObs','specObs'],P+'netRun_view':['netRun','viewSet'],P+'shared_mask0_collective_refusal':['C3.mask','ready']}

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def strip(t):
 t=re.sub(r'/-.*?-/','',t,flags=re.S); return re.sub(r'--[^\n]*','',t)
def names(src):
 t=strip(src); ns=[]; out=[]
 for line in t.splitlines():
  line=line.strip()
  m=re.match(r'namespace\s+([A-Za-z0-9_.]+)',line)
  if m: ns.append(m.group(1)); continue
  m=re.match(r'end\s+([A-Za-z0-9_.]+)?',line)
  if m:
   if m.group(1) and ns and ns[-1]==m.group(1): ns.pop()
   elif not m.group(1) and ns: ns.pop()
   continue
  m=re.match(r'(?:@\[[^\]]*\]\s*)?(?:theorem|lemma)\s+([A-Za-z0-9_\']+)',line)
  if m and not line.startswith('private '): out.append('.'.join(ns+[m.group(1)]))
 return out
def check():
 errs=[]; det={}
 mp=LANE/'manifest.json'
 if not mp.exists(): return {'overall':'FAIL','errors':['manifest_missing'],'details':{}}
 man=json.loads(mp.read_text()); rp=LANE/'data/results.json'
 if not rp.exists() or sha(rp)!=man.get('results_sha256') or rp.stat().st_size!=man.get('results_bytes'): errs.append('results_hash')
 res=json.loads(rp.read_text())
 if res['summary']['failed_checks'] or len(res['checks'])!=man.get('check_count'): errs.append('lane_checks')
 for rel,want in man.get('source_sha256',{}).items():
  if not (ROOT/rel).exists() or sha(ROOT/rel)!=want: errs.append('source_hash:'+rel)
 cp=LANE/'claims.tsv'; rows=list(csv.DictReader(cp.open(newline='',encoding='utf-8'),delimiter='\t'))
 if len(rows)!=man.get('claim_count') or sha(cp)!=man.get('claim_sha256'): errs.append('claims_meta')
 union=ROOT/'notes/round26_round29_claims_union.tsv'
 if not union.exists() or union.read_bytes()!=cp.read_bytes(): errs.append('claims_union')
 lp=ROOT/LEAN
 if not lp.exists(): errs.append('lean_missing')
 else:
  src=lp.read_text(); clean=strip(src)
  for tok in FORBIDDEN:
   if re.search(r'\b'+tok+r'\b',clean): errs.append('forbidden:'+tok)
  ns=names(src); det['lean_theorems']=len(ns)
  if len(ns)!=7: errs.append('lean_count:'+str(len(ns)))
  tm=set(r['theorem'] for r in csv.DictReader((ROOT/'notes/round26_round29_theorem_map.tsv').open(newline='',encoding='utf-8'),delimiter='\t'))
  if any(n not in tm for n in ns): errs.append('theorem_map_missing')
  rb=subprocess.run(['lake','env','lean',str(lp)],cwd=str(PROJ),capture_output=True,text=True)
  if rb.returncode!=0 or 'error:' in rb.stdout+rb.stderr: errs.append('lean_compile')
  probe=src+'\n\n'+'\n'.join(f'#check @{n}\n#print axioms {n}' for n in ns)+'\n'
  pp=Path('/tmp/round29_probe.lean'); pp.write_text(probe)
  rr=subprocess.run(['lake','env','lean',str(pp)],cwd=str(PROJ),capture_output=True,text=True); pout=rr.stdout+rr.stderr
  if rr.returncode!=0: errs.append('lean_probe')
  if 'sorryAx' in pout: errs.append('sorryAx')
  for m in re.finditer(r"'([^']+)' depends on axioms:\s*\[(.*?)\]",pout,flags=re.S):
   used={x.strip() for x in m.group(2).split(',') if x.strip()}
   if used-ALLOWED_AXIOMS: errs.append('bad_axioms')
  okc=0
  for n,toks in KEY.items():
   pos=pout.find('@'+n+' :'); pos=pos if pos>=0 else pout.find(n+' :')
   if pos<0: errs.append('stmt_missing:'+n); continue
   nxt=pout.find('\n@',pos+1); ax=pout.find("'"+n+"' depends",pos+1)
   cands=[x for x in (nxt,ax) if x>0]; end=min(cands) if cands else min(len(pout),pos+2500)
   nb=' '.join(pout[pos:end].split()); good=True
   for t in toks:
    if ' '.join(t.split()) not in nb: good=False; errs.append(f'stmt:{n}:{t}')
   if good: okc+=1
  det['lean_statement_checks']=okc
  if okc!=len(ns): errs.append('statement_check_count:'+str(okc)+'/'+str(len(ns)))
 sp=ROOT/'sources/round26/round29/source_validation.json'; sd=json.loads(sp.read_text())
 if len(sd.get('records',[]))!=12: errs.append('source_count')
 if not any(r.get('id')=='R29-L28-S4' and r.get('quote_sha256') for r in sd.get('records',[])): errs.append('source_quote')
 docs=['manuscript_round26_round29_availability.md','notes/round26_round29_report.md','notes/round26_round29_sources.md','notes/round26_round29_STATUS.md','notes/round26_round29_audit.md','notes/round26_round29_audit_worker.md','notes/round26_round29_workers.md','notes/round26_round29_theorem_map.tsv','notes/round26_round29_claims_union.tsv','sources/round26/round29/source_validation.json','round26_tests/test_round29_contract.py']
 dh=man.get('docs_sha256',{})
 for d in docs:
  if not (ROOT/d).exists(): errs.append('doc_missing:'+d)
  elif d not in dh or sha(ROOT/d)!=dh[d]: errs.append('doc_hash:'+d)
 # preservation
 try:
  if (ROOT/'claims.tsv').read_bytes()!=subprocess.check_output(['git','show',BASE+':claims.tsv'],cwd=str(ROOT)): errs.append('root_claims')
  subprocess.check_call(['git','merge-base','--is-ancestor',BASE,'HEAD'],cwd=str(ROOT),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
  diff=subprocess.check_output(['git','diff','--name-status',BASE,'--'],cwd=str(ROOT),text=True).splitlines()
  allowed=('experiments/round26_','round26_tests/','notes/round26_','manuscript_round26_','sources/round26/','tools/check_round26_','proofs/lean_mathlib/round26_metadata/')
  for ln in diff:
   p=ln.split('\t')[-1]
   if not any(p.startswith(a) for a in allowed): errs.append('bad_diff:'+p)
  det['diff_paths']=len(diff)
 except Exception as e: errs.append('preservation:'+str(e))
 det['lane_checks']=len(res['checks']); det['claims']=len(rows); det['sources']=len(sd.get('records',[]))
 return {'overall':'PASS' if not errs else 'FAIL','errors':errs,'details':det}
def main():
 ap=argparse.ArgumentParser(); ap.add_argument('--json',action='store_true'); a=ap.parse_args()
 o=check(); print(json.dumps(o,indent=2) if a.json else ('PASS '+json.dumps(o['details'],sort_keys=True) if o['overall']=='PASS' else 'FAIL '+'; '.join(o['errors'][:10])))
 return 0 if o['overall']=='PASS' else 1
if __name__=='__main__': sys.exit(main())
