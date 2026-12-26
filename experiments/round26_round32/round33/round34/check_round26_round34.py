#!/usr/bin/env python3
import argparse,csv,hashlib,json,re,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[4]
LANE=ROOT/'experiments/round26_round32/round33/round34'
BASE=subprocess.check_output(['git','rev-parse','afe39ec'],cwd=str(ROOT),text=True).strip()
ALLOWED=('experiments/round26_round32/round33/round34/','notes/round26_round32_round33_round34_','proofs/lean_mathlib/round26_metadata/Round32/Round33/Round34/','sources/round26/round32/round33/round34/')
LEAN='proofs/lean_mathlib/round26_metadata/Round32/Round33/Round34/CausalLosslessMemory.lean'
P='NecessaryOrganizationMathlib.Round34.LosslessMemory.'
KEY={P+'lossless_pairIntersectionsLeOne':['∀ s t, (X s ∩ Y t).card ≤ 1'],
     P+'lossless_initial_intersection_singleton':['X s0 ∩ Y t0 = {q0}'],
     P+'lossless_implies_pairGC':['PairGC Ea X Y']}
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
 man=json.loads(mp.read_text()); rp=LANE/'data/results.json'; cpj=LANE/'data/synthesis_certificate.json'; wp=LANE/'data/worker_results.json'
 for name,path,key in [('results',rp,'results_sha256'),('certificate',cpj,'certificate_sha256'),('worker',wp,'worker_results_sha256')]:
  if not path.exists() or sha(path)!=man.get(key): errs.append(name+'_hash')
 res=json.loads(rp.read_text()); summ=res.get('summary',{}); ch=res.get('checks',{})
 if summ.get('check_count')!=4 or summ.get('checks_passed')!=4 or summ.get('failed_checks') or len(ch)!=4: errs.append('lane_checks')
 if not all(v.get('ok') is True for v in ch.values()): errs.append('lane_ok_flags')
 if res.get('round')!=34 or res.get('prefix')!='R34MEM' or res.get('lane')!='round26_round32.round33.round34': errs.append('lane_meta')
 cert=json.loads(cpj.read_text())
 if cert.get('ok') is not True or cert.get('budget_row_count')!=91 or len(cert.get('budget_rows',[]))!=91: errs.append('budget_count')
 if cert.get('unrestricted',{}).get('componentwise_minimal_budgets')!=[[3,3]] or cert.get('lossless',{}).get('componentwise_minimal_budgets')!=[[6,3],[3,6]]: errs.append('min_budgets')
 if [cert['unrestricted'].get('min_peak'),cert['unrestricted'].get('min_total'),cert['lossless'].get('min_peak'),cert['lossless'].get('min_total')]!=[3,6,6,9]: errs.append('scalar_optima')
 if cert.get('correlation_elimination_premium',{}).get('peak_states')!=3 or cert.get('correlation_elimination_premium',{}).get('total_states')!=3: errs.append('premium')
 if cert.get('complete_search_regression',{}).get('ok') is not True or cert.get('complete_search_regression',{}).get('found_branches')!=28 or cert.get('complete_search_regression',{}).get('found_seen')!=6: errs.append('complete_search_regression')
 ex=cert.get('excluded_lossless_certificate',{})
 if ex.get('ok') is not True or len(ex.get('profiles',[]))!=9 or any(r.get('filtered_count')!=0 for r in ex.get('profiles',[])): errs.append('excluded_profiles')
 exp_net={'unrestricted_3_3':(6,4,42,84),'lossless_6_3':(9,5,63,168),'lossless_3_6':(9,5,63,168),'replicated_7_7':(14,6,98,294)}
 costs=cert.get('separated_cost_reports',{})
 for k,(sc,sb,te,tb) in exp_net.items():
  t=costs.get(k,{}).get('totals',{})
  if [t.get('state_count'),t.get('state_bits'),t.get('table_entries'),t.get('table_bits')]!=[sc,sb,te,tb] or t.get('output_bits_per_step')!=2 or t.get('internal_channel_bits_per_step')!=0 or t.get('synchronization_clock_bits')!=0: errs.append('cost_'+k)
 # independent verifier & worker
 try:
  sys.path.insert(0,str(ROOT))
  from experiments.round26_round32.round33.round34 import verifier,worker_harness
  if cert!=res['synthesis_detail']['certificate']: errs.append('cert_results_mismatch')
  ok,info=verifier.verify_package(cert)
  if not ok: errs.append('verifier:'+','.join(info.get('errors',[])))
  tam=verifier.verify_tamper_set(cert)
  if not (tam['all_rejected'] and tam['count']==15): errs.append('tamper')
  if json.loads(wp.read_text())!=json.loads(json.dumps(worker_harness.build_worker_results(),sort_keys=True)): errs.append('worker_repro')
 except Exception as e: errs.append('verifier_error:'+str(e))
 # claims/sources
 rows=list(csv.DictReader((LANE/'claims.tsv').open(encoding='utf-8'),delimiter='\t'))
 if len(rows)!=8 or man.get('claim_count')!=8 or sha(LANE/'claims.tsv')!=man.get('claim_sha256'): errs.append('claims_meta')
 if [r['id'] for r in rows]!=[f'R34MEM-{i:02d}' for i in range(1,9)]: errs.append('claims_ids')
 if any(r.get('owner')!='round34-lossless-memory' or r.get('round')!='34' or r.get('status') not in {'proved','qualified','refuted'} for r in rows): errs.append('claims_rows')
 union=ROOT/'notes/round26_round32_round33_round34_claims_union.tsv'
 if not union.exists() or union.read_bytes()!=(LANE/'claims.tsv').read_bytes(): errs.append('claims_union')
 sd=json.loads((ROOT/'sources/round26/round32/round33/round34/source_validation.json').read_text())
 if len(sd.get('records',[]))!=11 or len(sd.get('novelty_matrix',[]))!=9: errs.append('sources_meta')
 # Lean
 lp=ROOT/LEAN
 if not lp.exists(): errs.append('lean_missing')
 else:
  src=lp.read_text(); clean=strip(src)
  for tok in ['sorry','admit','native_decide','unsafe','axiom']:
   if re.search(r'\b'+tok+r'\b',clean): errs.append('forbidden:'+tok)
  ns=names(src); det['lean_theorems']=len(ns)
  if len(ns)!=3: errs.append('lean_count:'+str(len(ns)))
  tm_rows=list(csv.DictReader((ROOT/'notes/round26_round32_round33_round34_theorem_map.tsv').open(encoding='utf-8'),delimiter='\t'))
  tm=set(r['theorem'] for r in tm_rows)
  if any(n not in tm for n in ns) or len(tm)!=3: errs.append('theorem_map')
  if set(KEY)!=set(ns): errs.append('key_map')
  okc=0
  norm=lambda s:' '.join(s.split())
  src_norm=norm(strip(src))
  for n,toks in KEY.items():
   pos=src_norm.find(n.split('.')[-1])
   if pos<0: errs.append('lean_stmt_name:'+n); continue
   # check each token appears anywhere in cleaned source
   if all(norm(t) in src_norm for t in toks): okc += 1
   else: errs.append('lean_stmt_tokens:'+n)
  det['lean_statement_checks']=okc
  if okc!=3: errs.append('lean_statement_check_count:'+str(okc))
  rb=subprocess.run(['lake','env','lean',str(lp)],cwd=str(ROOT/'proofs/lean_mathlib'),capture_output=True,text=True)
  out=rb.stdout+rb.stderr
  if rb.returncode!=0 or 'error:' in out: errs.append('lean_compile')
  if 'sorryAx' in out: errs.append('sorryAx')
  for m in re.finditer(r"'([^']+)' depends on axioms:\s*\[(.*?)\]",out,flags=re.S):
   used={x.strip() for x in m.group(2).split(',') if x.strip()}
   if used-{'propext','Classical.choice','Quot.sound'}: errs.append('bad_axioms')
 # docs/source hashes
 docs=['notes/round26_round32_round33_round34_manuscript.md','notes/round26_round32_round33_round34_report.md','notes/round26_round32_round33_round34_STATUS.md','notes/round26_round32_round33_round34_workers.md','notes/round26_round32_round33_round34_audit.md','notes/round26_round32_round33_round34_adversarial_worker.md','notes/round26_round32_round33_round34_adversarial_worker_final.md','notes/round26_round32_round33_round34_adversarial_worker_final2.md','notes/round26_round32_round33_round34_round33_errata.md','notes/round26_round32_round33_round34_claims_union.tsv','notes/round26_round32_round33_round34_theorem_map.tsv','sources/round26/round32/round33/round34/source_validation.json','experiments/round26_round32/round33/round34/check_round26_round34.py','experiments/round26_round32/round33/round34/test_round34_contract.py']
 dh=man.get('docs_sha256',{})
 for d in docs:
  if not (ROOT/d).exists(): errs.append('doc_missing:'+d)
  elif d not in dh or sha(ROOT/d)!=dh[d]: errs.append('doc_hash:'+d)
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
 det.update({'claims':8,'sources':11,'novelty_rows':9,'budget_rows':91,'diff_paths':len([p for p in paths if '__pycache__' not in p]),'untracked_paths':len([p for p in unt if '__pycache__' not in p])})
 return {'overall':'PASS' if not errs else 'FAIL','errors':errs,'details':det}
if __name__=='__main__':
 ap=argparse.ArgumentParser(); ap.add_argument('--json',action='store_true'); a=ap.parse_args()
 d=check(); print(json.dumps(d,indent=2,sort_keys=True) if a.json else d)
 raise SystemExit(0 if d['overall']=='PASS' else 1)
