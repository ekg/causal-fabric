#!/usr/bin/env python3
import argparse,csv,hashlib,json,re,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; PROJ=ROOT/'proofs/lean_mathlib'
LANE=ROOT/'experiments/round26_round30'
LEAN='proofs/lean_mathlib/round26_metadata/Round30/CausalJointCover.lean'
BASE='71970a56bcbf562932b95a81a8696ef1a38ad443'
ALLOWED_AXIOMS={'propext','Classical.choice','Quot.sound'}
FORBIDDEN=['sorry','admit','native_decide','unsafe','axiom']
P='NecessaryOrganizationMathlib.Round30.CausalJointCover.'
def K(n): return P+n
KEY={
 K('Ctx.run_nil'):['C.run q [] = q'],
 K('Ctx.run_cons'):['C.run q (a :: l) = C.run (C.nxt a q) l'],
 K('Network.localNext_eq_of_some'):['N.step i s a = some t → N.localNext i s a = t'],
 K('Network.fire_of_enabled'):['N.fire c a = fun i => if C.part a i = true then N.localNext i (c i) a else c i'],
 K('Network.fire_of_not_enabled'):['¬N.enabled c a → N.fire c a = c'],
 K('Network.fire_apply_enabled_part'):['C.part a i = true → N.fire c a i = N.localNext i (c i) a'],
 K('Network.fire_apply_not_part'):['C.part a i = false → N.fire c a i = c i'],
 K('Network.run_nil'):['N.run c [] = c'],
 K('Network.run_cons'):['N.run c (a :: l) = N.run (N.fire c a) l'],
 K('Network.run_append'):['N.run c (u ++ v) = N.run (N.run c u) v'],
 K('Network.init_reach'):['N.Reach N.init'],
 K('Network.fire_reach'):['N.Reach c → ∀ (a : C.A), N.Reach (N.fire c a)'],
 K('Network.run_reach'):['N.Reach (N.run N.init w)'],
 K('Network.mem_supp_iff'):['q ∈ N.supp rho i s ↔ ∃ c, N.Reach c ∧ c i = s ∧ rho c = q'],
 K('Network.mem_supp_of_reach'):['N.Reach c → ∀ (i : C.ι), rho c ∈ N.supp rho i (c i)'],
 K('Network.support_output_const'):['q1 ∈ N.supp rho i s','q2 ∈ N.supp rho i s','C.obs i q1 = C.obs i q2'],
 K('Network.support_refusal_iff'):["C.mask a (rho c) = true ↔ ∀ (i : C.ι), C.part a i = true → ∃ q' ∈ N.supp rho i (c i), C.mask a q' = true"],
 K('Network.support_transition_containment'):["C.part a i = true → ∀ {q' : C.R}, q' ∈ N.supp rho i s → C.mask a q' = true → C.nxt a q' ∈ N.supp rho i (N.localNext i s a)"],
 K('Network.support_nonparticipant_closure'):["C.part a i = false → ∀ {q' : C.R}, q' ∈ N.supp rho i s → C.nxt a q' ∈ N.supp rho i s"],
 K('Network.run_rho_from'):['rho (N.run c w) = C.run (rho c) w'],
 K('Network.run_rho_eq'):['rho (N.run N.init w) = C.run C.q0 w'],
 K('Network.realizes_availability'):['N.out i (N.run N.init w i) = C.obs i (C.run C.q0 w)','C.mask a (C.run C.q0 w) = true ↔ N.enabled (N.run N.init w) a'],
 K('chainStep_false_false'):['chainStep false false () = some true'],
 K('chainStep_false_true'):['chainStep false true () = none'],
 K('chainStep_true'):['chainStep true s () = some false'],
 K('chain_enabled_iff'):['chainNet.enabled c () ↔ c false = false'],
 K('chain_refines'):['chainNet.Refines','chainRho'],
 K('chain_fire_preserves_true_false'):['c true = false → ∀ (a :','chainNet.fire c a true = false'],
 K('chain_run_true_false_from'):['c true = false → ∀ (w : List','chainNet.run c w true = false'],
 K('chain_run_true_false'):['chainNet.run','w true = false'],
 K('chain_collective_refusal'):['chainCtx.mask ()','= false ∧','chainNet.supp','chainRho true','chainRho false','¬∃'],
}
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
 ch=res.get('checks',{}); summ=res.get('summary',{})
 if summ.get('failed_checks') or summ.get('check_count')!=7 or summ.get('checks_passed')!=7 or len(ch)!=7 or man.get('check_count')!=7: errs.append('lane_checks')
 if res.get('prefix')!='R30JNT' or res.get('round')!=30 or res.get('lane')!='round26_round30' or res.get('owner')!='round30-joint-cover': errs.append('lane_meta')
 # exact structured results
 if not all(v.get('ok') is True for v in ch.values()): errs.append('lane_ok_flags')
 sc=ch.get('support_characterization',{})
 if not sc.get('ok') or set(sc.get('cases',{}))!={'shared_chain_L2_k2','shared_chain_L3_k2','seed51_shared_L3','seed8_private_shared','collective_C3_shared_private','pure_guard_R3_A1'} or not all(c.get('ok') for c in sc.get('cases',{}).values()): errs.append('support_characterization')
 uf=ch.get('unrestricted_frontier',{}); rows=uf.get('rows',[])
 exp_frontiers={'chain_L2_k2':[[1,2],[2,1]],'chain_L3_k2':[[1,3],[3,1]],'chain_L2_k3':[[1,1,2],[1,2,1],[2,1,1]],'chain_L3_k3':[[1,1,3],[1,3,1],[3,1,1]],'seed51':[[2,3],[3,1]],'seed8':[[2,1]]}
 if not uf.get('ok') or len(rows)!=6: errs.append('unrestricted_rows')
 else:
  by={r.get('name'):r for r in rows}
  meta={'chain_L2_k2':(3,0,3,[[0,1],[1,0]]),'chain_L3_k2':(6,4,5,[[0,2],[2,0]]),
        'chain_L2_k3':(4,0,4,[[0,0,1],[0,1,0],[1,0,0]]),'chain_L3_k3':(11,24,7,[[0,0,2],[0,2,0],[2,0,0]]),
        'seed51':(12,31,10,[[1,2],[2,0]]),'seed8':(5,8,6,[[1,0]])}
  for n,fr in exp_frontiers.items():
   r=by.get(n)
   if not r or r.get('frontier_state_profiles')!=fr or not r.get('independent_frontier_verification') or not r.get('ok'): errs.append('frontier:'+n); continue
   pc,ds,sw,bits=meta[n]
   if r.get('profiles_checked')!=pc or r.get('dominated_skipped')!=ds or r.get('stopped_at_total_weight')!=sw or r.get('frontier_bit_profiles')!=bits: errs.append('frontier_meta:'+n)
   if not r.get('verifier_detail',{}).get('completeness_verified'): errs.append('frontier_complete:'+n)
 six=ch.get('six_event_optimum',{})
 if not six.get('ok') or six.get('R')!=12 or six.get('candidate_support_counts')!=[26,26] or six.get('cover_lower_bound') is None: errs.append('six_event')
 else:
  lbs=six['cover_lower_bound']
  if [c.get('min_local_family_size') for c in lbs]!=[6,6] or [c.get('candidate_count') for c in lbs]!=[26,26]: errs.append('six_cover_min')
  if [c.get('valid_families_by_size',{}).get('6') for c in lbs]!=[5,5] or [c.get('valid_families_by_size',{}).get('5') for c in lbs]!=[0,0]: errs.append('six_cover_valid6')
  if six.get('independent_cover_verification')!=[True,True] or six.get('round29_witness_verified') is not True or six.get('witness_profile')!=[6,6] or six.get('witness_reachable_configs')!=12 or six.get('round29_stored_frontier')!=[[6,6]]: errs.append('six_witness')
 pc=ch.get('parametric_chain',{})
 if not pc.get('ok') or len(pc.get('rows',[]))!=4 or any(not r.get('ok') or r.get('marginal_component_min')!=1 for r in pc.get('rows',[])): errs.append('parametric_chain')
 rc=ch.get('round28_crosscheck',{})
 if not rc.get('ok') or rc.get('generated_cases')!=6 or len(rc.get('rows',[]))!=10 or any(r.get('mismatches') or not r.get('ok') for r in rc.get('rows',[])): errs.append('round28_crosscheck')
 cv=ch.get('certificate_verifier',{})
 if not cv.get('ok') or cv.get('frontier_ok') is not True or cv.get('completeness_certificate_verified') is not True or len(cv.get('rejections',{}))!=18 or not all(cv.get('rejections',{}).values()): errs.append('certificate_verifier')
 dsc=ch.get('duplicate_support_scope',{})
 if not dsc.get('ok') or len(dsc.get('calibration',[]))!=7 or not all(x.get('ok') for x in dsc.get('calibration',[])): errs.append('duplicate_support_calibration')
 r2=dsc.get('exhaustive_r2_all_outputs',{})
 if (r2.get('result')!='no_essential_duplicate_found' or r2.get('unique_quotient_specs')!=6012 or r2.get('quotient_R_counts')!={'1':108,'2':5904} or r2.get('profiles_checked')!=63296 or r2.get('specs_with_duplicate_local_options')!=144 or r2.get('multiset_only_profiles_observed')!=0 or r2.get('status_counts')!={'ok':6012,'found':0,'cap':0} or r2.get('counterexamples') or r2.get('layout_caps')): errs.append('duplicate_support_r2')
 # claims
 cp=LANE/'claims.tsv'; rows=list(csv.DictReader(cp.open(newline='',encoding='utf-8'),delimiter='\t'))
 if len(rows)!=12 or man.get('claim_count')!=12 or sha(cp)!=man.get('claim_sha256'): errs.append('claims_meta')
 if [r['id'] for r in rows]!=[f'R30JNT-{i:02d}' for i in range(1,13)]: errs.append('claims_ids')
 if any(r.get('owner')!='round30-joint-cover' or r.get('round')!='30' for r in rows): errs.append('claims_owner_round')
 if any(r.get('status') not in {'proved','conjectural'} for r in rows): errs.append('claims_status_vocab')
 if rows[3].get('status')!='proved' or 'duplicate_support_scope' not in rows[3].get('evidence','') or 'Theorem 4' not in rows[3].get('claim',''): errs.append('dup_claim_scope')
 union=ROOT/'notes/round26_round30_claims_union.tsv'
 if not union.exists() or union.read_bytes()!=cp.read_bytes(): errs.append('claims_union')
 # Lean
 lp=ROOT/LEAN
 if not lp.exists(): errs.append('lean_missing')
 else:
  src=lp.read_text(); clean=strip(src)
  for tok in FORBIDDEN:
   if re.search(r'\b'+tok+r'\b',clean): errs.append('forbidden:'+tok)
  ns=names(src); det['lean_theorems']=len(ns)
  if len(ns)!=31: errs.append('lean_count:'+str(len(ns)))
  tm_rows=list(csv.DictReader((ROOT/'notes/round26_round30_theorem_map.tsv').open(newline='',encoding='utf-8'),delimiter='\t'))
  tm=set(r['theorem'] for r in tm_rows)
  if any(n not in tm for n in ns) or len(tm)!=31: errs.append('theorem_map_missing')
  if any('supporting finite' in r.get('statement_correspondence','') for r in tm_rows): errs.append('theorem_map_generic')
  if len(KEY)!=31 or set(KEY)!=set(ns): errs.append('key_map_mismatch')
  # nonvacuity structure/definition tokens
  for tok in ['structure Ctx','structure Network','abbrev chainCtx','abbrev chainNet','def chainRho','C.mask a (rho c) = true']:
   if tok not in src: errs.append('lean_note:'+tok)
  rb=subprocess.run(['lake','env','lean',str(lp)],cwd=str(PROJ),capture_output=True,text=True)
  if rb.returncode!=0 or 'error:' in rb.stdout+rb.stderr: errs.append('lean_compile')
  probe=src+'\n\n'+'\n'.join(f'#check @{n}\n#print axioms {n}' for n in ns)+'\n'
  pp=Path('/tmp/round30_probe.lean'); pp.write_text(probe)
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
   cands=[x for x in (nxt,ax) if x>0]; end=min(cands) if cands else min(len(pout),pos+4000)
   nb=' '.join(pout[pos:end].split()); good=True
   for t in toks:
    if ' '.join(t.split()) not in nb: good=False; errs.append(f'stmt:{n}:{t}')
   if good: okc+=1
  det['lean_statement_checks']=okc
  if okc!=31: errs.append('statement_check_count:'+str(okc)+'/31')
 # sources
 sp=ROOT/'sources/round26/round30/source_validation.json'; sd=json.loads(sp.read_text())
 recs=sd.get('records',[])
 if len(recs)!=13: errs.append('source_count')
 ids={r.get('id') for r in recs}
 if not {'R30-BAUDRU-MORIN-2005','R30-BRUSCHI-PIGHIZZINI-SABADINI-1988','R30-BAUDRU-2011'}<=ids: errs.append('source_new_ids')
 for r in recs:
  if r.get('quote_sha256') and hashlib.sha256(r.get('quote','').encode()).hexdigest()!=r['quote_sha256']: errs.append('source_quote_hash:'+r.get('id',''))
 bps=[r for r in recs if r.get('id')=='R30-BRUSCHI-PIGHIZZINI-SABADINI-1988']
 if not bps or '1988' not in bps[0].get('citation','') or 'STACS 88' not in bps[0].get('citation','') or 'full text not re-read' not in bps[0].get('caveat',''): errs.append('source_bps_metadata')
 if not any('10.1007/bfb0035857' in (r.get('doi','')+r.get('citation','')) for r in recs): errs.append('source_doi')
 if len(sd.get('novelty_matrix',[]))!=6: errs.append('novelty_matrix')
 # docs hashes
 docs=['manuscript_round26_round30_joint_cover.md','notes/round26_round30_report.md','notes/round26_round30_sources.md','notes/round26_round30_STATUS.md','notes/round26_round30_adversarial.md','notes/round26_round30_audit.md','notes/round26_round30_round29_errata.md','notes/round26_round30_theorem_map.tsv','notes/round26_round30_claims_union.tsv','notes/round26_round30_duplicate_worker.md','notes/round26_round30_exploration_notes.md','notes/round26_round30_final_audit_worker.md','sources/round26/round30/source_validation.json','round26_tests/test_round30_contract.py','tools/check_round26_round30.py']
 dh=man.get('docs_sha256',{})
 for d in docs:
  if not (ROOT/d).exists(): errs.append('doc_missing:'+d)
  elif d not in dh or sha(ROOT/d)!=dh[d]: errs.append('doc_hash:'+d)
 for rel,want in man.get('source_sha256',{}).items():
  if not (ROOT/rel).exists() or sha(ROOT/rel)!=want: errs.append('source_hash:'+rel)
 # preservation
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
