#!/usr/bin/env python3
"""Verify Round-28 distributed realization lane: results, claims, Lean,
sources, docs, historical preservation and additive diff."""
from __future__ import annotations
import argparse,csv,hashlib,json,re,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; PROJ=ROOT/'proofs/lean_mathlib'
LANE=ROOT/'experiments/round26_round28'
LEAN_REL='proofs/lean_mathlib/round26_metadata/Round28/CausalDistributedRealization.lean'
BASE='ea1768829859116946d449eb31ac07afbc99b9aa'
ALLOWED_AXIOMS={'propext','Classical.choice','Quot.sound'}
FORBIDDEN=['sorry','admit','native_decide','unsafe','axiom']
EXPECTED_THEOREMS=41
P='NecessaryOrganizationMathlib.Round28.CausalDistributedRealization.'
KEY_STATEMENTS={
 P+'RefinementProofs.realizes_of_refinement':['IsRefinementMap S N ρ','Realizes S N'],
 P+'RefinementProofs.refinementMap_of_realizes':['Realizes S N','IsRefinementMap S N','rhoOfRealizes'],
 P+'RefinementProofs.rhoReach_surjective':['Function.Surjective','rhoReach'],
 P+'RefinementProofs.card_reachClass_le_reach':['Fintype.card','ReachClass S','≤ Fintype.card N.Reach'],
 P+'RefinementProofs.card_reach_le_product':['Fintype.card N.Reach ≤ Fintype.card S0 * Fintype.card S1'],
 P+'ParityInstance.N_realizes_S':['Realizes','ParityInstance.S','ParityInstance.N'],
 P+'ParityInstance.rho_not_injective':['¬Function.Injective','ParityInstance.rho'],
}
def sha(p:Path)->str: return hashlib.sha256(p.read_bytes()).hexdigest()
def strip_comments(t):
 t=re.sub(r'/-.*?-/','',t,flags=re.S); return re.sub(r'--[^\n]*','',t)
def theorem_names(text):
 t=strip_comments(text); ns=[]; names=[]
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
  if m and not line.startswith('private '): names.append('.'.join(ns+[m.group(1)]))
 return names

def check_lean(errs,details):
 p=ROOT/LEAN_REL
 if not p.exists(): errs.append('lean_missing'); return
 src=p.read_text(); clean=strip_comments(src)
 for tok in FORBIDDEN:
  if re.search(r'\b'+re.escape(tok)+r'\b',clean): errs.append('lean_forbidden:'+tok)
 names=theorem_names(src); details['lean_theorems']=len(names)
 if len(names)!=EXPECTED_THEOREMS: errs.append('lean_theorem_count:'+str(len(names)))
 tm=set()
 tp=ROOT/'notes/round26_round28_theorem_map.tsv'
 if tp.exists():
  for row in csv.DictReader(tp.open(newline='',encoding='utf-8'),delimiter='\t'): tm.add(row['theorem'])
 else: errs.append('theorem_map_missing')
 miss=[n for n in names if n not in tm]
 if miss: errs.append('theorem_map_missing_names:'+','.join(miss[:3]))
 rb=subprocess.run(['lake','env','lean',str(p)],cwd=str(PROJ),capture_output=True,text=True)
 if rb.returncode!=0 or 'error:' in (rb.stdout+rb.stderr):
  errs.append('lean_compile_failed'); details['lean_tail']=(rb.stdout+rb.stderr)[-800:]
 probe=src+'\n\n'+'\n'.join(f'#check @{n}\n#print axioms {n}' for n in names)+'\n'
 pp=Path('/tmp/round28_probe.lean'); pp.write_text(probe)
 rp=subprocess.run(['lake','env','lean',str(pp)],cwd=str(PROJ),capture_output=True,text=True)
 pout=rp.stdout+rp.stderr
 if rp.returncode!=0: errs.append('lean_probe_failed:'+str(rp.returncode))
 if 'sorryAx' in pout: errs.append('lean_sorryAx')
 ax={}
 for m in re.finditer(r"'([^']+)' depends on axioms:\s*\[(.*?)\]",pout,flags=re.S):
  ax[m.group(1)]={x.strip() for x in m.group(2).split(',') if x.strip()}
 for n in names:
  if n not in ax and n not in pout: errs.append('lean_probe_missing:'+n)
 bad=[(n,sorted(u-ALLOWED_AXIOMS)) for n,u in ax.items() if u-ALLOWED_AXIOMS]
 if bad: errs.append('lean_bad_axioms:'+json.dumps(bad[:3]))
 okc=0
 for n,toks in KEY_STATEMENTS.items():
  mm=re.search(r'(?:^|\n)@?'+re.escape(n)+r'\s*:',pout)
  if mm is None: errs.append('lean_statement_missing_decl:'+n); continue
  pos=mm.start()
  nxt=re.search(r'\n@',pout[pos+1:]); axl=re.search(r"\n'"+re.escape(n)+r"' depends",pout[pos+1:])
  cands=[]
  if nxt: cands.append(pos+1+nxt.start())
  if axl: cands.append(pos+1+axl.start())
  end=min(cands) if cands else min(len(pout),pos+4000)
  nb=' '.join(pout[pos:end].split()); ok=True
  for tok in toks:
   if ' '.join(tok.split()) not in nb: ok=False; errs.append(f'lean_statement:{n}:missing:{tok}')
  if ok: okc+=1
 details['lean_statement_checks']=okc
 for tok in ['ParityInstance.N_realizes_S','ParityInstance.rho_not_injective','RefinementProofs.card_reachClass_le_reach']:
  if tok not in pout: errs.append('lean_nonvacuity_missing:'+tok)

def check_lane(errs,details):
 mp=LANE/'manifest.json'
 if not mp.exists(): errs.append('lane_manifest_missing'); return
 man=json.loads(mp.read_text()); rp=LANE/man.get('results_file','data/results.json')
 if not rp.exists(): errs.append('lane_results_missing'); return
 if sha(rp)!=man.get('results_sha256') or rp.stat().st_size!=man.get('results_bytes'): errs.append('lane_results_hash')
 res=json.loads(rp.read_text())
 if res.get('summary',{}).get('failed_checks') or res.get('summary',{}).get('checks_passed')!=res.get('summary',{}).get('check_count'): errs.append('lane_checks_failed')
 for k,v in res.get('checks',{}).items():
  if not v.get('ok',False): errs.append('lane_check_failed:'+k)
 if len(res.get('checks',{}))!=8: errs.append('lane_check_count')
 for rel,want in man.get('source_sha256',{}).items():
  p=ROOT/rel
  if not p.exists() or sha(p)!=want: errs.append('lane_source_hash:'+rel)
 cp=LANE/'claims.tsv'
 if not cp.exists(): errs.append('lane_claims_missing'); return
 if sha(cp)!=man.get('claim_sha256'): errs.append('lane_claim_hash')
 rows=list(csv.DictReader(cp.open(newline='',encoding='utf-8'),delimiter='\t'))
 if len(rows)!=man.get('claim_count'): errs.append('lane_claim_count')
 ids=[r['id'] for r in rows]
 if len(ids)!=len(set(ids)): errs.append('lane_claim_ids_duplicate')
 for r in rows:
  if r.get('owner')!='round28-distributed' or r.get('round')!='28': errs.append('lane_claim_meta:'+r.get('id',''))
  if r.get('status') not in {'proved','independently reproduced','conjectural','refuted'}: errs.append('lane_claim_status:'+r.get('id',''))
 union=ROOT/'notes/round26_round28_claims_union.tsv'
 if not union.exists(): errs.append('claims_union_missing')
 else:
  urows=list(csv.DictReader(union.open(newline='',encoding='utf-8'),delimiter='\t'))
  norm=lambda rs:[{k:(r.get(k) or '').strip() for k in ['id','claim','status','evidence','source','assumptions','strongest_objection','owner','round']} for r in rs]
  if norm(urows)!=norm(rows): errs.append('claims_union_mismatch')
 details['lane_checks']=len(res.get('checks',{})); details['lane_claims']=len(rows)

def check_sources(errs,details):
 sp=ROOT/'sources/round26/round28/source_validation.json'
 if not sp.exists(): errs.append('source_validation_missing'); return
 d=json.loads(sp.read_text()); recs=d.get('records',[])
 if len(recs)!=15: errs.append('source_record_count:'+str(len(recs)))
 for r in recs:
  for k in ['id','citation','doi','url','verified_by','supports','caveat']:
   if not r.get(k): errs.append('source_field:'+str(r.get('id',r))+':'+k)
 for qid in ['L28-S4','L28-S11']:
  q=next((r for r in recs if r.get('id')==qid),None)
  if not q or hashlib.sha256(q.get('quote','').encode()).hexdigest()!=q.get('quote_sha256'): errs.append('source_quote_hash:'+qid)
 if 'my3ocigyf4ofq2' not in json.dumps(d) or 'my3ocu9zc328jx' not in json.dumps(d): errs.append('source_web_ids_missing')
 details['source_records']=len(recs)

def check_preservation(errs,details):
 try: subprocess.check_call(['git','merge-base','--is-ancestor',BASE,'HEAD'],cwd=str(ROOT),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
 except Exception: errs.append('baseline_not_ancestor')
 try:
  cur=(ROOT/'claims.tsv').read_bytes(); base=subprocess.check_output(['git','show',BASE+':claims.tsv'],cwd=str(ROOT))
  if cur!=base: errs.append('root_claims_modified')
  details['root_claim_rows']=max(0,len(cur.splitlines())-1)
 except Exception as e: errs.append('root_claims_error:'+str(e))
 try: diff=subprocess.check_output(['git','diff','--name-status',BASE,'--'],cwd=str(ROOT),text=True).splitlines()
 except Exception as e: errs.append('diff_error:'+str(e)); diff=[]
 allowed=('proofs/lean_mathlib/NecessaryOrganizationMathlib/Round26/','experiments/round26_','round26_tests/',
          'proofs/lean_mathlib/round26_metadata/','tools/check_round26_','tools/build_claims_round26.py',
          'tools/verify_round26_manifests.py','sources/round26/','notes/coordinator_round26.md',
          'notes/round26_','notes/independent_round26','manuscript_round26_',
          'report_round26.md','claims_round26.tsv','tools/run_tests_parallel.py')
 bad=[]
 for ln in diff:
  path=ln.split('\t')[-1]
  if not any(path.startswith(a) for a in allowed): bad.append(path)
 if bad: errs.append('historical_modified:'+','.join(bad[:5]))
 details['diff_paths']=len(diff)

def check_docs(errs,details):
 docs=['manuscript_round26_round28_distributed.md','notes/round26_round28_report.md',
       'notes/round26_round28_sources.md','notes/round26_round28_STATUS.md',
       'notes/round26_round28_audit.md','notes/round26_round28_adversarial.md','notes/round26_round28_theorem_map.tsv',
       'notes/round26_round28_claims_union.tsv','sources/round26/round28/source_validation.json',
       'round26_tests/test_round28_contract.py']
 miss=[d for d in docs if not (ROOT/d).exists()]
 if miss: errs.append('docs_missing:'+','.join(miss))
 mp=LANE/'manifest.json'
 if mp.exists():
  man=json.loads(mp.read_text()); dh=man.get('docs_sha256',{})
  if not dh: errs.append('docs_sha256_missing')
  for rel,want in dh.items():
   p=ROOT/rel
   if not p.exists() or sha(p)!=want: errs.append('docs_hash:'+rel)
  for d in docs:
   if d not in dh: errs.append('docs_not_hashed:'+d)
 details['docs_checked']=len(docs)

def check():
 errs=[]; details={}
 check_lane(errs,details); check_sources(errs,details); check_lean(errs,details)
 check_preservation(errs,details); check_docs(errs,details)
 return {'overall':'PASS' if not errs else 'FAIL','errors':errs,'details':details}
def main():
 ap=argparse.ArgumentParser(); ap.add_argument('--json',action='store_true'); a=ap.parse_args()
 out=check(); print(json.dumps(out,indent=2) if a.json else ('PASS '+json.dumps(out['details'],sort_keys=True) if out['overall']=='PASS' else 'FAIL '+'; '.join(out['errors'][:15])))
 return 0 if out['overall']=='PASS' else 1
if __name__=='__main__': sys.exit(main())
