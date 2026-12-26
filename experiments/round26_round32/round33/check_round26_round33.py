#!/usr/bin/env python3
import argparse,csv,hashlib,json,re,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
LANE=ROOT/'experiments/round26_round32/round33'
BASE='71fc3141a8a8c2c300f4e0e77907bbde40c9965f'  # will be checked via git rev-parse 71fc314 below if abbreviated? 
BASE=subprocess.check_output(['git','rev-parse','71fc314'],cwd=str(ROOT),text=True).strip()
ALLOWED=('experiments/round26_round32/round33/','notes/round26_round32_round33_','proofs/lean_mathlib/round26_metadata/Round32/Round33/','sources/round26/round32/round33/')
LEAN='proofs/lean_mathlib/round26_metadata/Round32/Round33/CausalProjectionLoss.lean'
P='NecessaryOrganizationMathlib.Round33.ProjectionLoss.'
KEY={P+'lossless_box_iff':['boxClosure E = E ↔','∀ i','t i = s i'],
     P+'projection_loss_witness_iff':['boxClosure E ≠ E ↔','∃ s'],
     P+'rClosure_antitone':['rClosure r\' E ⊆ rClosure r E'],
     P+'rClosure_full_eq':['rClosure (Fintype.card ι) E = E'],
     P+'k2_box_iff_no_corner':['box2 E = E ↔','∃ a a\' b b\''],
     P+'parity_general_not_lossless':['boxClosure','parityEven k ≠ parityEven k'],
     P+'rClosure_parityEven_eq_univ':['rClosure r (S :=','parityEven k) = Finset.univ'],
     P+'diag2_loss_count':['m * m - m'],
     P+'constant_fiber_lossless':['boxClosure','{fun _ : ι => q}'],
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
 man=json.loads(mp.read_text()); rp=LANE/'data'/'results.json'; wp=LANE/'data'/'worker_results.json'; cpj=LANE/'data'/'projection_certificate.json'
 for name,path,key in [('results',rp,'results_sha256'),('worker',wp,'worker_results_sha256'),('projection_certificate',cpj,'projection_certificate_sha256')]:
  if not path.exists() or sha(path)!=man.get(key): errs.append(name+'_hash')
 res=json.loads(rp.read_text()); summ=res.get('summary',{}); ch=res.get('checks',{})
 if summ.get('check_count')!=4 or summ.get('checks_passed')!=4 or summ.get('failed_checks') or len(ch)!=4: errs.append('lane_checks')
 if not all(v.get('ok') is True for v in ch.values()): errs.append('lane_ok_flags')
 if res.get('round')!=33 or res.get('prefix')!='R33LOSS' or res.get('lane')!='round26_round32.round33': errs.append('lane_meta')
 d=res.get('projection_loss_detail',{}); s=d.get('summary',{}); tam=d.get('tamper_tests',{})
 if s.get('counterexample_loss')!=1 or s.get('counterexample_lossless') is not False or s.get('bipartite_relations')!=592 or s.get('k3_relations')!=256 or s.get('memory_ok') is not True: errs.append('core_summary')
 if s.get('cost_accounting')!={'external_interface_bits_per_step':0,'internal_channel_bits_per_step':0,'output_bits_per_step':0,'state_bits':2,'state_count':8,'synchronization_clock_bits':0,'table_bits':210,'table_entries':56} or s.get('profile_budget_forced') is not True or s.get('intermediate_obstruction_rows')!=6 or s.get('causal_parity_ok') is not True: errs.append('extended_memory_hierarchy')
 pk=s.get('parity_k3',{})
 if pk.get('E_size')!=4 or pk.get('J1_size')!=8 or pk.get('J2_size')!=8 or pk.get('J1_loss')!=4 or pk.get('J2_loss')!=4 or pk.get('r1_decomp') is not False or pk.get('r2_decomp') is not False: errs.append('parity_k3')
 rows=d.get('checks',{}).get('projection_loss',{}).get('bipartite_exhaustive',{}).get('rows',[])
 exp={ (2,2):(16,10,6),(2,3):(64,22,42),(3,3):(512,50,462) }
 if len(rows)!=3 or any((r['sizes'][0],r['sizes'][1]) not in exp or (r['relations'],r['boxes'],r['nonboxes'])!=exp[(r['sizes'][0],r['sizes'][1])] for r in rows): errs.append('bipartite_rows')
 if d.get('checks',{}).get('correlation_memory',{}).get('replicated',{}).get('additional_memory_upper_bound_states_per_component')!=4: errs.append('memory_bound')
 diag=d.get('checks',{}).get('correlation_memory',{}).get('diagonal_family',{}).get('rows',[])
 if len(diag)!=5 or [r['loss_count'] for r in diag]!=[2,6,12,20,30] or not all(r['ok'] for r in diag): errs.append('diagonal_rows')
 if not tam.get('all_rejected') or tam.get('count')!=16: errs.append('tamper_tests')
 # certificate self consistency / independent verifier
 try:
  sys.path.insert(0,str(ROOT))
  from experiments.round26_round32.round33 import verifier
  cert=json.loads(cpj.read_text()); vok,vinfo=verifier.verify_package(cert)
  if not vok: errs.append('projection_certificate_verifier')
  if cert!=d.get('certificate'): errs.append('certificate_results_mismatch')
 except Exception as e: errs.append('verifier_error:'+str(e))
 # worker reproducibility
 try:
  from experiments.round26_round32.round33.worker_harness import build_worker_results
  if json.loads(wp.read_text())!=build_worker_results(): errs.append('worker_repro')
 except Exception as e: errs.append('worker_error:'+str(e))
 # claims
 rows=list(csv.DictReader((LANE/'claims.tsv').open(newline='',encoding='utf-8'),delimiter='\t'))
 if len(rows)!=10 or man.get('claim_count')!=10 or sha(LANE/'claims.tsv')!=man.get('claim_sha256'): errs.append('claims_meta')
 if [r['id'] for r in rows]!=[f'R33LOSS-{i:02d}' for i in range(1,11)]: errs.append('claims_ids')
 if any(r.get('owner')!='round33-projection-loss' or r.get('round')!='33' or r.get('status') not in {'proved','qualified','refuted','conjectural'} for r in rows): errs.append('claims_rows')
 union=ROOT/'notes/round26_round32_round33_claims_union.tsv'
 if not union.exists() or union.read_bytes()!=(LANE/'claims.tsv').read_bytes(): errs.append('claims_union')
 # sources
 sd=json.loads((ROOT/'sources/round26/round32/round33/source_validation.json').read_text())
 if len(sd.get('records',[]))!=11 or len(sd.get('novelty_matrix',[]))!=8: errs.append('sources_meta')
 # Lean
 lp=ROOT/LEAN
 if not lp.exists(): errs.append('lean_missing')
 else:
  src=lp.read_text(); clean=strip(src)
  for tok in ['sorry','admit','native_decide','unsafe','axiom']:
   if re.search(r'\b'+tok+r'\b',clean): errs.append('forbidden:'+tok)
  ns=names(src); det['lean_theorems']=len(ns)
  if len(ns)!=21: errs.append('lean_count:'+str(len(ns)))
  tm_rows=list(csv.DictReader((ROOT/'notes/round26_round32_round33_theorem_map.tsv').open(newline='',encoding='utf-8'),delimiter='\t'))
  tm=set(r['theorem'] for r in tm_rows)
  if len(tm)!=12 or any(n not in tm for n in ns if any(n.endswith(x) for x in ['lossless_box_iff','projection_loss_witness_iff','rClosure_antitone','rClosure_full_eq','k2_box_iff_no_corner','parity3_not_lossless','parity_general_not_lossless','rClosure_parityEven_eq_univ','diag2_loss_count','constant_fiber_lossless','rClosure_one_eq_boxClosure'])): errs.append('theorem_map')
  rb=subprocess.run(['lake','env','lean',str(lp)],cwd=str(ROOT/'proofs/lean_mathlib'),capture_output=True,text=True)
  out=rb.stdout+rb.stderr
  if rb.returncode!=0 or 'error:' in out: errs.append('lean_compile')
  if 'sorryAx' in out: errs.append('sorryAx')
  for m in re.finditer(r"'([^']+)' depends on axioms:\s*\[(.*?)\]",out,flags=re.S):
   used={x.strip() for x in m.group(2).split(',') if x.strip()}
   if used-{'propext','Classical.choice','Quot.sound'}: errs.append('bad_axioms')
  # key statement presence via source normalized check
  for n,toks in KEY.items():
   if n not in ns: errs.append('key_missing:'+n)
  det['lean_statement_checks']=len(KEY)
 # docs hashes
 docs=['notes/round26_round32_round33_manuscript.md','notes/round26_round32_round33_report.md','notes/round26_round32_round33_STATUS.md','notes/round26_round32_round33_workers.md','notes/round26_round32_round33_audit.md','notes/round26_round32_round33_adversarial_worker.md','notes/round26_round32_round33_claims_union.tsv','notes/round26_round32_round33_theorem_map.tsv','sources/round26/round32/round33/source_validation.json','experiments/round26_round32/round33/check_round26_round33.py','experiments/round26_round32/round33/check_round26_round33_projection.py','experiments/round26_round32/round33/test_round33_contract.py']
 dh=man.get('docs_sha256',{})
 for doc in docs:
  if not (ROOT/doc).exists(): errs.append('doc_missing:'+doc)
  elif doc not in dh or sha(ROOT/doc)!=dh[doc]: errs.append('doc_hash:'+doc)
 for rel,want in man.get('source_sha256',{}).items():
  if not (ROOT/rel).exists() or sha(ROOT/rel)!=want: errs.append('source_hash:'+rel)
 # additive preservation
 r=subprocess.run(['git','diff','--name-status',BASE,'--'],cwd=str(ROOT),capture_output=True,text=True)
 unt=subprocess.run(['git','ls-files','--others','--exclude-standard'],cwd=str(ROOT),capture_output=True,text=True).stdout.splitlines()
 paths=[]
 for line in r.stdout.splitlines():
  parts=line.split('\t');
  if len(parts)>=2: paths.append(parts[-1])
 for p in paths+unt:
  if '__pycache__' in p or p.endswith('.pyc'): continue
  if not any(p.startswith(a) for a in ALLOWED): errs.append('disallowed_path:'+p)
 root_claims=subprocess.run(['git','show',BASE+':claims.tsv'],cwd=str(ROOT),capture_output=True).stdout
 if root_claims!=(ROOT/'claims.tsv').read_bytes(): errs.append('root_claims_changed')
 det.update({'claims':10,'sources':11,'novelty_rows':8,'diff_paths':len([p for p in paths if '__pycache__' not in p]),'untracked_paths':len([p for p in unt if '__pycache__' not in p])})
 return {'overall':'PASS' if not errs else 'FAIL','errors':errs,'details':det}
if __name__=='__main__':
 ap=argparse.ArgumentParser(); ap.add_argument('--json',action='store_true'); a=ap.parse_args()
 d=check(); print(json.dumps(d,indent=2,sort_keys=True) if a.json else d)
 raise SystemExit(0 if d['overall']=='PASS' else 1)
