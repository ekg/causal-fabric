#!/usr/bin/env python3
import argparse,csv,hashlib,json,re,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; PROJ=ROOT/'proofs/lean_mathlib'
LANE=ROOT/'experiments/round26_round31'
LEAN='proofs/lean_mathlib/round26_metadata/Round31/CausalCanonicalViewSupport.lean'
BASE='141badebba4cd7309f5813a6e07a44137e552f8e'
ALLOWED_AXIOMS={'propext','Classical.choice','Quot.sound'}
FORBIDDEN=['sorry','admit','native_decide','unsafe','axiom']
P='NecessaryOrganizationMathlib.Round31.CanonicalViewSupport.'
KEY={
 P+'exactSupport_viewSet':['exactSupport C i (','viewSet C i f) ='],
 P+'exactSupport_self_iff':['exactSupport C i X = X ↔ (∃ f,','viewSet C i f = X) ∨ X = ∅'],
 P+'exactSupport_injOn_range':['exactSupport C i X =','exactSupport C i Y → X = Y'],
 P+'C3_exactSupport_nontrivial':['exactSupport','C3 false','St.q0} =','St.q1,','St.q2}'],
 P+'singleConfiguration_collapse':["∀ (q q' : R), q = q'"],
 P+'two_residuals_force_two_configurations':["q ≠ q' →",'∃ c c\', c ∈ reach ∧ c\' ∈ reach ∧ c ≠ c\''],
 P+'pareto_frontier_eq_of_dominated_subset':['F30 ⊆ F28','∀ p ∈ F28, ∃ q ∈ F30, q ≤ p'],
 P+'candidate_support_card_bound':['Fintype.card (Finset R) = 2 ^ Fintype.card R'],
 P+'singleConfiguration_mask_constant':['mask a q = mask a q\''],
 P+'nextPair_mem':['nextPair C F p a','F.F0','F.F1'],
 P+'runPair_mem_from':['runPair C F p w','F.F0'],
 P+'runPair_mem':['runPair C F (F.X0, F.X1) w','F.F0'],
 P+'gc_product_mask_correct':['C.mask a q = true ↔','enabledPair C','runPair C F (F.X0, F.X1) w'],
 P+'gc_product_realization':['∃ rho, rho (F.X0, F.X1) = C.q0','C.obs false (rho','enabledPair C','C.nxt a (rho'],
 P+'dfs_leaf_bound':['∏ i, p i ^ (p i * d i)','2 ^ (A * k * R * 2 ^ R)'],
}
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def strip(t):
 t=re.sub(r'/-.*?-/','',t,flags=re.S); return re.sub(r'--[^\n]*','',t)
def names(src):
 t=strip(src); ns=[]; out=[]
 for line in t.splitlines():
  line=line.strip(); m=re.match(r'namespace\s+([A-Za-z0-9_.]+)',line)
  if m: ns.append(m.group(1)); continue
  m=re.match(r'end\s+([A-Za-z0-9_.]+)?',line)
  if m:
   if m.group(1) and ns and ns[-1]==m.group(1): ns.pop()
   elif not m.group(1) and ns: ns.pop()
   continue
  m=re.match(r'(?:@\[[^\]]*\]\s*)?(?:theorem|lemma)\s+([A-Za-z0-9_.\']+)',line)
  if m and not line.startswith('private '): out.append('.'.join(ns+[m.group(1)]))
 return out
def check():
 errs=[]; det={}
 mp=LANE/'manifest.json'
 if not mp.exists(): return {'overall':'FAIL','errors':['manifest_missing'],'details':{}}
 man=json.loads(mp.read_text()); rp=LANE/'data/results.json'
 if not rp.exists() or sha(rp)!=man.get('results_sha256') or rp.stat().st_size!=man.get('results_bytes'): errs.append('results_hash')
 res=json.loads(rp.read_text()); ch=res.get('checks',{}); summ=res.get('summary',{})
 if summ.get('failed_checks') or summ.get('check_count')!=4 or summ.get('checks_passed')!=4 or len(ch)!=4 or man.get('check_count')!=4: errs.append('lane_checks')
 if res.get('prefix')!='R31REF' or res.get('round')!=31 or res.get('lane')!='round26_round31' or res.get('owner')!='round31-refinement': errs.append('lane_meta')
 if not all(v.get('ok') is True for v in ch.values()): errs.append('lane_ok_flags')
 g=ch.get('guard_criterion',{}); eg=g.get('exhaustive_r2',{})
 if not g.get('ok') or eg.get('spec_count')!=6012 or eg.get('marginal_specs')!=3052 or eg.get('gc_true')!=2760 or eg.get('joint_true')!=2760 or eg.get('mismatch_count')!=0 or eg.get('m1_specs')!=400 or eg.get('m1_corollary_ok')!=400: errs.append('guard_exhaustive')
 if g.get('generated_heldout',{}).get('cases')!=60 or g.get('generated_heldout',{}).get('mismatches')!=0 or g.get('positive_certificate_verified') is not True: errs.append('guard_gen')
 if not all(v.get('ok') for v in g.get('known_cases',{}).values()): errs.append('guard_known')
 cm=ch.get('complexity_measurements',{})
 if not cm.get('ok') or cm.get('candidate_tightness',{}).get('R3',{}).get('candidate_counts')!=[7,7] or cm.get('candidate_tightness',{}).get('R4',{}).get('candidate_counts')!=[15,15]: errs.append('complexity_tight')
 if len(cm.get('measurements',[]))!=7 or not all(x.get('ok') for x in cm.get('verifier_rows',[])): errs.append('complexity_rows')
 hs=cm.get('heldout_suite',{})
 if hs.get('cases')!=16 or hs.get('distinct_specs')!=16 or hs.get('distinct_metric_signatures',0)<12 or hs.get('max_candidate_count',0)<4 or not hs.get('all_verified'): errs.append('complexity_heldout')
 bd=ch.get('duplicate_boundary',{})
 if not bd.get('ok'): errs.append('boundary_ok')
 sb=bd.get('strict_boundary_case',{}); cg=bd.get('congruent_case',{}); dd=bd.get('dead_state_divergence',{})
 if sb.get('original_profile')!=[2,3] or sb.get('view_profile')!=[2,2] or not sb.get('congruent_hypothesis_fails') or not sb.get('other_budget_unchanged'): errs.append('strict_boundary')
 if cg.get('original_profile')!=[2,1] or cg.get('quotient_profile')!=[1,1]: errs.append('congruent_boundary')
 if not dd.get('frontiers_equal') or len(dd.get('mismatches',[]))!=1 or dd['mismatches'][0].get('profile')!=[2,2] or dd['mismatches'][0].get('round28') is not True or dd['mismatches'][0].get('round30') is not False: errs.append('dead_state')
 cv=ch.get('certificate_verifier',{})
 if not cv.get('ok') or not cv.get('guard_ok') or not cv.get('complexity_ok') or not cv.get('boundary_ok') or len(cv.get('rejections',{}))!=16 or not all(cv.get('rejections',{}).values()): errs.append('certificate_verifier')
 cp=LANE/'claims.tsv'; rows=list(csv.DictReader(cp.open(newline='',encoding='utf-8'),delimiter='\t'))
 if len(rows)!=9 or man.get('claim_count')!=9 or sha(cp)!=man.get('claim_sha256'): errs.append('claims_meta')
 if [r['id'] for r in rows]!=[f'R31REF-{i:02d}' for i in range(1,10)]: errs.append('claims_ids')
 if any(r.get('owner')!='round31-refinement' or r.get('round')!='31' or r.get('status') not in {'proved','conjectural'} for r in rows): errs.append('claims_meta_rows')
 union=ROOT/'notes/round26_round31_claims_union.tsv'
 if not union.exists() or union.read_bytes()!=cp.read_bytes(): errs.append('claims_union')
 lp=ROOT/LEAN
 if not lp.exists(): errs.append('lean_missing')
 else:
  src=lp.read_text(); clean=strip(src)
  for tok in FORBIDDEN:
   if re.search(r'\b'+tok+r'\b',clean): errs.append('forbidden:'+tok)
  ns=names(src); det['lean_theorems']=len(ns)
  if len(ns)!=63: errs.append('lean_count:'+str(len(ns)))
  tm_rows=list(csv.DictReader((ROOT/'notes/round26_round31_theorem_map.tsv').open(newline='',encoding='utf-8'),delimiter='\t'))
  tm=set(r['theorem'] for r in tm_rows)
  if any(n not in tm for n in ns) or len(tm)!=63: errs.append('theorem_map_missing')
  if len(KEY)!=15 or not set(KEY)<=set(ns): errs.append('key_map_mismatch')
  for tok in ['structure Ctx','def viewSet','def exactSupport','def C3','theorem exactSupport_viewSet']:
   if tok not in src: errs.append('lean_note:'+tok)
  rb=subprocess.run(['lake','env','lean',str(lp)],cwd=str(PROJ),capture_output=True,text=True)
  if rb.returncode!=0 or 'error:' in rb.stdout+rb.stderr: errs.append('lean_compile')
  probe=src+'\n\n'+'\n'.join(f'#check @{n}\n#print axioms {n}' for n in ns)+'\n'
  pp=Path('/tmp/round31_probe_checker.lean'); pp.write_text(probe)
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
   cands=[x for x in (nxt,ax) if x>0]; end=min(cands) if cands else min(len(pout),pos+3500)
   nb=' '.join(pout[pos:end].split()); good=True
   for t in toks:
    if ' '.join(t.split()) not in nb: good=False; errs.append(f'stmt:{n}:{t}')
   if good: okc+=1
  det['lean_statement_checks']=okc
  if okc!=15: errs.append('statement_check_count:'+str(okc)+'/15')
 sp=ROOT/'sources/round26/round31/source_validation.json'; sd=json.loads(sp.read_text()); recs=sd.get('records',[])
 if len(recs)!=19: errs.append('source_count')
 if not {'R31-HANSEN-1980','R31-DIAKONIKOLAS-YANNAKAKIS-2009','R31-BAUDRU-MORIN-2006','R31-GASTIN-SZNAJDER-2013','R31-MUSCHOLL-2015','R31-SCHEWE-FINKBEINER'}<=set(r.get('id') for r in recs): errs.append('source_new_ids')
 if len(sd.get('novelty_matrix',[]))!=5: errs.append('novelty_matrix')
 docs=['manuscript_round26_round31_refinement.md','notes/round26_round31_report.md','notes/round26_round31_STATUS.md','notes/round26_round31_workers.md','notes/round26_round31_round30_errata.md','notes/round26_round31_audit.md','notes/round26_round31_theorem_map.tsv','notes/round26_round31_claims_union.tsv','sources/round26/round31/source_validation.json','round26_tests/test_round31_contract.py','tools/check_round26_round31.py']
 dh=man.get('docs_sha256',{})
 for d in docs:
  if not (ROOT/d).exists(): errs.append('doc_missing:'+d)
  elif d not in dh or sha(ROOT/d)!=dh[d]: errs.append('doc_hash:'+d)
 for rel,want in man.get('source_sha256',{}).items():
  if not (ROOT/rel).exists() or sha(ROOT/rel)!=want: errs.append('source_hash:'+rel)
 try:
  if (ROOT/'claims.tsv').read_bytes()!=subprocess.check_output(['git','show',BASE+':claims.tsv'],cwd=str(ROOT)): errs.append('root_claims')
  subprocess.check_call(['git','merge-base','--is-ancestor',BASE,'HEAD'],cwd=str(ROOT),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
  diff=subprocess.check_output(['git','diff','--name-status',BASE,'--'],cwd=str(ROOT),text=True).splitlines()
  allowed=('experiments/round26_','round26_tests/','notes/round26_','manuscript_round26_','sources/round26/','tools/check_round26_','proofs/lean_mathlib/round26_metadata/')
  for ln in diff:
   p=ln.split('\t')[-1]
   if not any(p.startswith(a) for a in allowed): errs.append('bad_diff:'+p)
  unt=subprocess.check_output(['git','ls-files','--others','--exclude-standard'],cwd=str(ROOT),text=True).splitlines()
  for p in unt:
   if not any(p.startswith(a) for a in allowed): errs.append('bad_untracked:'+p)
  det['diff_paths']=len(diff); det['untracked_paths']=len(unt)
 except Exception as e: errs.append('preservation:'+str(e))
 det['lane_checks']=len(ch); det['claims']=len(rows); det['sources']=len(recs)
 return {'overall':'PASS' if not errs else 'FAIL','errors':errs,'details':det}
def main():
 ap=argparse.ArgumentParser(); ap.add_argument('--json',action='store_true'); a=ap.parse_args()
 o=check(); print(json.dumps(o,indent=2) if a.json else ('PASS '+json.dumps(o['details'],sort_keys=True) if o['overall']=='PASS' else 'FAIL '+'; '.join(o['errors'][:20])))
 return 0 if o['overall']=='PASS' else 1
if __name__=='__main__': sys.exit(main())
