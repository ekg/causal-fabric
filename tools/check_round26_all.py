#!/usr/bin/env python3
"""Verify Round-26 lanes/manifests/claims, baseline preservation, docs and Lean modules."""
import argparse,csv,hashlib,json,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; BASE='d025a7bd7d15ce5ed11d2f71bb25efc9901465da'
LANES=['round26_reconcile','round26_lab','round26_sources','round26_adversarial_audit']
MODS=['CausalTimeVaryingRemediation','CausalRigidity','CausalRecoding','CausalPrefixDesigns']
def sh(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def check():
 errs=[]; total_hashes=0; total_claims=0
 for lane in LANES:
  d=ROOT/'experiments'/lane; mp=d/'manifest.json'
  if not mp.exists(): errs.append(lane+':no_manifest'); continue
  m=json.loads(mp.read_text()); rp=d/m['results_file']
  if not rp.exists() or sh(rp)!=m['results_sha256'] or rp.stat().st_size!=m['results_bytes']: errs.append(lane+':results_hash')
  total_hashes+=1
  for rel,want in m.get('source_sha256',{}).items():
   p=ROOT/rel
   if not p.exists() or sh(p)!=want: errs.append(lane+':source:'+rel)
   total_hashes+=1
  rows=list(csv.DictReader((d/'claims.tsv').open(newline='',encoding='utf-8'),delimiter='\t'))
  if len(rows)!=m.get('claim_count'): errs.append(lane+':claim_count')
  total_claims+=len(rows)
  res=json.loads(rp.read_text())
  if res.get('summary',{}).get('failed_checks'): errs.append(lane+':failed_checks')
 merged=[]
 for lane in LANES: merged.extend(list(csv.DictReader((ROOT/'experiments'/lane/'claims.tsv').open(newline='',encoding='utf-8'),delimiter='\t')))
 mm=list(csv.DictReader((ROOT/'proofs/lean_mathlib/round26_metadata/claims.tsv').open(newline='',encoding='utf-8'),delimiter='\t'))
 merged.extend(mm)
 committed=list(csv.DictReader((ROOT/'claims_round26.tsv').open(newline='',encoding='utf-8'),delimiter='\t'))
 norm=lambda rows:[{k:(r.get(k) or '').strip() for k in ['id','claim','status','evidence','source','assumptions','strongest_objection','owner','round']} for r in rows]
 if norm(merged)!=norm(committed): errs.append('claims_round26_union')
 base=subprocess.check_output(['git','show',BASE+':claims.tsv'],cwd=str(ROOT)); cur=(ROOT/'claims.tsv').read_bytes()
 if cur!=base: errs.append('root_claims_not_byte_identical_baseline')
 # historical preservation: allowed new prefixes and runner
 allowed=('proofs/lean_mathlib/NecessaryOrganizationMathlib/Round26/','experiments/round26_','round26_tests/',
          'proofs/lean_mathlib/round26_metadata/','tools/check_round26_','tools/build_claims_round26.py',
          'tools/verify_round26_manifests.py','sources/round26/','notes/coordinator_round26.md',
          'notes/round26_nonvacuity_audit.md','notes/independent_round26','manuscript_round26_',
          'report_round26.md','claims_round26.tsv','tools/run_tests_parallel.py')
 try:
  diff=subprocess.check_output(['git','diff','--name-status',BASE,'--'],cwd=str(ROOT),text=True).splitlines()
  for ln in diff:
   path=ln.split('\t')[-1]
   if not any(path.startswith(p) for p in allowed): errs.append('historical_modified:'+path)
 except Exception as e: errs.append('diff_error:'+str(e))
 hv=ROOT/'proofs/lean_mathlib/NecessaryOrganizationMathlib/Round25/CausalTimeVarying.lean'
 try:
  if hv.read_bytes()!=subprocess.check_output(['git','show',f'{BASE}:proofs/lean_mathlib/NecessaryOrganizationMathlib/Round25/CausalTimeVarying.lean'],cwd=str(ROOT)): errs.append('historical_timevarying_modified')
 except Exception as e: errs.append('historical_timevarying_error')
 if not all((ROOT/'proofs/lean_mathlib/NecessaryOrganizationMathlib/Round26'/f'{m}.lean').exists() for m in MODS): errs.append('lean_modules_missing')
 docs=all((ROOT/f).exists() for f in ['manuscript_round26_rigidity.md','manuscript_round26_inverse.md','report_round26.md','notes/coordinator_round26.md','notes/round26_nonvacuity_audit.md','notes/round26_affected_claims_classification.md','notes/independent_round26_audit.md','claims_round26.tsv'])
 if not docs: errs.append('docs_missing')
 return {'overall':'PASS' if not errs else 'FAIL','lanes':LANES,'hashes':total_hashes,'claims':total_claims,'root_rows':max(0,len(cur.splitlines())-1),'docs':docs,'errors':errs}
def main():
 ap=argparse.ArgumentParser(); ap.add_argument('--json',action='store_true'); a=ap.parse_args()
 out=check(); print(json.dumps(out,indent=2) if a.json else ('PASS' if out['overall']=='PASS' else 'FAIL '+'; '.join(out['errors'][:12])))
 return 0 if out['overall']=='PASS' else 1
if __name__=='__main__': sys.exit(main())
