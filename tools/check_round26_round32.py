#!/usr/bin/env python3
import argparse,csv,hashlib,json,re,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
LANE=ROOT/'experiments/round26_round32'
BASE='f9b69d03939bfda0c1faed57b4fc21f2844bb084'
ALLOWED=('experiments/round26_round32/','manuscript_round26_round32_refinement.md',
 'proofs/lean_mathlib/round26_metadata/Round32/','notes/round26_round32_',
 'sources/round26/round32/','round26_tests/test_round32_contract.py',
 'round26_tests/test_round32_counterexample.py','tools/check_round26_round32.py',
 'tools/check_round26_round32_counterexample.py')
LEAN='proofs/lean_mathlib/round26_metadata/Round32/CausalRound32Refinement.lean'
P='NecessaryOrganizationMathlib.Round32.Refinement.'
KEY={P+'gc_of_reachable_singletons':['PairGC E F0 F1','Reach X Y','ready E X'],
     P+'pairwise_projection_not_sufficient':['pair01','pair02','pair12','False'],
     P+'cutoff_arithmetic_tight':['2 ^ R','n = 8','n > R']}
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
 man=json.loads(mp.read_text()); rp=LANE/'data/results.json'; wp=LANE/'data/worker_results.json'
 if not rp.exists() or sha(rp)!=man.get('results_sha256') or rp.stat().st_size!=man.get('results_bytes'): errs.append('results_hash')
 if not wp.exists() or sha(wp)!=man.get('worker_results_sha256'): errs.append('worker_hash')
 cep=LANE/'data/counterexample_certificate.json'
 if not cep.exists() or sha(cep)!=man.get('counterexample_certificate_sha256'): errs.append('counterexample_certificate_hash')
 else:
  ce=json.loads(cep.read_text())
  if not (ce.get('ok') is True and ce.get('errors')==[] and ce.get('R')==7 and ce.get('A')==7 and ce.get('marginal_minima')==[3,3] and ce.get('marginal_option_counts')==[2,2] and ce.get('pair_count')==4 and ce.get('gc_pairs')==0 and ce.get('joint_feasible') is True and ce.get('order_ok') is False and ce.get('factorization_ok') is False and ce.get('reason')=='joint_feasible_without_gc_family' and ce.get('reachable_configs')==9 and ce.get('network_verifier_ok') and ce.get('direct_verifier_ok')): errs.append('counterexample_certificate_values')
 res=json.loads(rp.read_text()); ch=res.get('checks',{}); summ=res.get('summary',{})
 if summ.get('failed_checks') or summ.get('check_count')!=4 or summ.get('checks_passed')!=4 or len(ch)!=4 or man.get('check_count')!=4: errs.append('lane_checks')
 if res.get('round')!=32 or res.get('prefix')!='R32REF' or res.get('lane')!='round26_round32' or res.get('owner')!='round32-refinement': errs.append('lane_meta')
 if not all(v.get('ok') is True for v in ch.values()): errs.append('lane_ok_flags')
 f=ch.get('factorization',{}); ex=f.get('exhaustive_r2',{}); gen=f.get('generated_heldout',{})
 if ex.get('spec_count')!=6012 or ex.get('marginal_specs')!=3052 or ex.get('gc_true')!=2760 or ex.get('joint_true')!=2760 or ex.get('mismatch_count')!=0 or ex.get('factorization_checked')!=2760 or ex.get('factorization_violations')!=0: errs.append('factor_exhaustive')
 if gen.get('cases')!=120 or gen.get('mismatch_count')!=0 or gen.get('factorization_violations')!=0 or f.get('positive_verifier') is not True: errs.append('factor_generated')
 pr=ch.get('projection_hierarchy',{}); neg=pr.get('negative',{}); pos=pr.get('positive',{})
 if not pr.get('ok') or neg.get('R')!=2 or neg.get('A')!=2 or neg.get('profile')!=[2,2,2] or neg.get('full_feasible') is not False or not all(v.get('ok') for v in neg.get('pair_gc',{}).values()) or len(neg.get('pair_gc',{}))!=3: errs.append('projection_negative')
 if pos.get('profile')!=[1,1,2] or pos.get('feasible') is not True or pr.get('certificate_verifier') is not True: errs.append('projection_positive')
 ct=ch.get('cutoff_tightness',{}); cert=ct.get('certificate',{})
 if not ct.get('ok') or cert.get('R')!=3 or cert.get('cutoff_per_component')!=8 or cert.get('multiset_profile')!=[8,1] or cert.get('distinct_profile')!=[3,1]: errs.append('cutoff_dims')
 if cert.get('cutoff_attained') is not False or cert.get('cutoff_tightness_established') is not False or cert.get('dominated_by_distinct') is not True or cert.get('n_le_R_refuted_multiset') is not False or cert.get('n_le_R_refuted_distinct') is not False: errs.append('cutoff_flags')
 if cert.get('multiset_reachable_count')!=8 or cert.get('distinct_reachable')!=3 or cert.get('candidate_counts')!=[4,3]: errs.append('cutoff_counts')
 gap=ct.get('complexity_gap',{})
 if not gap.get('ok') or not gap.get('cutoff_2R',{}).get('cutoff_tightness_established') is False or not gap.get('candidate_count_lower_bound',{}).get('verified') or not all(gap.get('explicit_enumeration_lower_bound',{}).get('rows',{}).get(r,{}).get('ok') for r in ('3','4')) or not gap.get('n_le_R',{}).get('feasible_distinct_profile_refuted') or gap.get('n_le_R',{}).get('frontier_claim') is not False: errs.append('complexity_gap')
 cv=ch.get('certificate_verifier',{})
 if not cv.get('ok') or cv.get('rejection_count')!=36 or len(cv.get('rejections',{}))!=36 or not all(cv.get('rejections',{}).values()): errs.append('certificate_verifier')
 wd=json.loads(wp.read_text())
 if wd.get('exhaustive_r2_counts')!=ex: errs.append('worker_exhaustive')
 sp=wd.get('independent_spot_check',{})
 if sp.get('cases')!=80 or sp.get('gc_true')!=73 or sp.get('joint_true')!=73 or sp.get('mismatches')!=0: errs.append('worker_spot')
 if wd.get('cutoff_spec_reproduced') is not True or wd.get('k3_witness_reproduced') is not True: errs.append('worker_repro')
 cp=LANE/'claims.tsv'; rows=list(csv.DictReader(cp.open(newline='',encoding='utf-8'),delimiter='\t'))
 if len(rows)!=9 or man.get('claim_count')!=9 or sha(cp)!=man.get('claim_sha256'): errs.append('claims_meta')
 if [r['id'] for r in rows]!=[f'R32REF-{i:02d}' for i in range(1,10)]: errs.append('claims_ids')
 if any(r.get('owner')!='round32-refinement' or r.get('round')!='32' or r.get('status') not in {'proved','qualified','refuted'} for r in rows): errs.append('claims_rows')
 union=ROOT/'notes/round26_round32_claims_union.tsv'
 if not union.exists() or union.read_bytes()!=cp.read_bytes(): errs.append('claims_union')
 sd=json.loads((ROOT/'sources/round26/round32/source_validation.json').read_text())
 if len(sd.get('records',[]))!=19 or len(sd.get('novelty_matrix',[]))!=5: errs.append('sources_meta')
 lp=ROOT/LEAN
 if not lp.exists(): errs.append('lean_missing')
 else:
  src=lp.read_text(); clean=strip(src)
  for tok in ['sorry','admit','native_decide','unsafe','axiom']:
   if re.search(r'\b'+tok+r'\b',clean): errs.append('forbidden:'+tok)
  ns=names(src); det['lean_theorems']=len(ns)
  if len(ns)!=3: errs.append('lean_count:'+str(len(ns)))
  tm_rows=list(csv.DictReader((ROOT/'notes/round26_round32_theorem_map.tsv').open(newline='',encoding='utf-8'),delimiter='\t'))
  tm=set(r['theorem'] for r in tm_rows)
  if any(n not in tm for n in ns) or len(tm)!=10: errs.append('theorem_map_missing')
  if len(KEY)!=3 or not set(KEY)<=set(ns): errs.append('key_map_mismatch')
  rb=subprocess.run(['lake','env','lean',str(lp)],cwd=str(ROOT/'proofs/lean_mathlib'),capture_output=True,text=True)
  if rb.returncode!=0 or 'error:' in rb.stdout+rb.stderr: errs.append('lean_compile')
  probe=src+'\n\n'+'\n'.join(f'#check @{n}\n#print axioms {n}' for n in ns)+'\n'
  pp=Path('/tmp/round32_probe_checker.lean'); pp.write_text(probe)
  rr=subprocess.run(['lake','env','lean',str(pp)],cwd=str(ROOT/'proofs/lean_mathlib'),capture_output=True,text=True); pout=rr.stdout+rr.stderr
  if rr.returncode!=0: errs.append('lean_probe')
  if 'sorryAx' in pout: errs.append('sorryAx')
  for m in re.finditer(r"'([^']+)' depends on axioms:\s*\[(.*?)\]",pout,flags=re.S):
   used={x.strip() for x in m.group(2).split(',') if x.strip()}
   if used-{'propext','Classical.choice','Quot.sound'}: errs.append('bad_axioms')
  okc=0
  for n,toks in KEY.items():
   pos=pout.find('@'+n+' :'); pos=pos if pos>=0 else pout.find(n+' :')
   if pos<0: errs.append('stmt_missing:'+n); continue
   nxt=pout.find('\n@',pos+1); ax=pout.find("'"+n+"' depends",pos+1)
   cands=[x for x in (nxt,ax) if x>0]; end=min(cands) if cands else min(len(pout),pos+3500)
   nb=' '.join(pout[pos:end].split()); good=all(' '.join(t.split()) in nb for t in toks)
   if not good: errs.append('stmt:'+n)
   else: okc+=1
  det['lean_statement_checks']=okc
  if okc!=3: errs.append('statement_check_count:'+str(okc)+'/3')
 docs=['manuscript_round26_round32_refinement.md','notes/round26_round32_report.md','notes/round26_round32_STATUS.md','notes/round26_round32_workers.md','notes/round26_round32_audit.md','notes/round26_round32_round31_errata.md','notes/round26_round32_counterexample_errata.md','notes/round26_round32_diagnostic_audit.md','notes/round26_round32_claims_corrected.tsv','notes/round26_round32_next_objective.md','notes/round26_round32_theorem_map.tsv','notes/round26_round32_claims_union.tsv','sources/round26/round32/source_validation.json','round26_tests/test_round32_contract.py','round26_tests/test_round32_counterexample.py','tools/check_round26_round32.py','tools/check_round26_round32_counterexample.py']
 dh=man.get('docs_sha256',{})
 for d in docs:
  if not (ROOT/d).exists(): errs.append('doc_missing:'+d)
  elif d not in dh or sha(ROOT/d)!=dh[d]: errs.append('doc_hash:'+d)
 for rel,want in man.get('source_sha256',{}).items():
  if not (ROOT/rel).exists() or sha(ROOT/rel)!=want: errs.append('source_hash:'+rel)
 # Round32 counterexample Lean formalization
 celp=ROOT/'proofs/lean_mathlib/round26_metadata/Round32/CausalCounterexample.lean'
 if not celp.exists(): errs.append('counterexample_lean_missing')
 else:
  csrc=celp.read_text(); cclean=strip(csrc)
  for tok in ['sorry','admit','native_decide','unsafe','axiom']:
   if re.search(r'\b'+tok+r'\b',cclean): errs.append('counterexample_forbidden:'+tok)
  for n in ['no_small_comp0','no_small_comp1','marginal_options_exact','no_gc_at_marginal_minima','network_realizes_spec','all_nine_reachable','complete_separation']:
   if ('theorem '+n) not in csrc: errs.append('counterexample_lean_missing:'+n)
  crb=subprocess.run(['lake','env','lean',str(celp)],cwd=str(ROOT/'proofs/lean_mathlib'),capture_output=True,text=True)
  cout=crb.stdout+crb.stderr
  if crb.returncode!=0 or 'error:' in cout: errs.append('counterexample_lean_compile')
  if 'sorryAx' in cout: errs.append('counterexample_lean_axioms')
  for m in re.finditer(r"'([^']+)' depends on axioms:\s*\[(.*?)\]",cout,flags=re.S):
   used={x.strip() for x in m.group(2).split(',') if x.strip()}
   if used-{'propext','Classical.choice','Quot.sound'}: errs.append('counterexample_bad_axioms')
  det['counterexample_lean_ok']=bool(crb.returncode==0 and 'sorryAx' not in cout)
 ccl=ROOT/'notes/round26_round32_claims_corrected.tsv'
 if not ccl.exists(): errs.append('corrected_claims_missing')
 # additive preservation
 r=subprocess.run(['git','diff','--name-status',BASE,'--'],cwd=str(ROOT),capture_output=True,text=True)
 unt=subprocess.run(['git','ls-files','--others','--exclude-standard'],cwd=str(ROOT),capture_output=True,text=True).stdout.splitlines()
 paths=[]
 for line in r.stdout.splitlines():
  parts=line.split('\t');
  if len(parts)>=2: paths.append(parts[-1])
 for p in paths+unt:
  if p.startswith('experiments/round26_round32/__pycache__') or '/__pycache__/' in p or p.endswith('.pyc'): continue
  if not any(p.startswith(a) for a in ALLOWED): errs.append('disallowed_path:'+p)
 root_claims=subprocess.run(['git','show',BASE+':claims.tsv'],cwd=str(ROOT),capture_output=True).stdout
 if root_claims!=(ROOT/'claims.tsv').read_bytes(): errs.append('root_claims_changed')
 det.update({'lane_checks':4,'claims':9,'sources':19,'novelty_rows':5,'diff_paths':len([p for p in paths if '__pycache__' not in p]),'untracked_paths':len([p for p in unt if '__pycache__' not in p])})
 return {'overall':'PASS' if not errs else 'FAIL','errors':errs,'details':det}
if __name__=='__main__':
 ap=argparse.ArgumentParser(); ap.add_argument('--json',action='store_true'); a=ap.parse_args()
 d=check(); print(json.dumps(d,indent=2,sort_keys=True) if a.json else d)
 raise SystemExit(0 if d['overall']=='PASS' else 1)
