#!/usr/bin/env python3
"""Verify Round-25 lane manifests, claims union, baseline preservation, docs and Lean module presence."""
import argparse,csv,hashlib,json,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
BASE='e45ff97f39b4ff9ec834b7b3e86499b1cf9c1bc4'
LANES=['round25_reconcile','round25_memory','round25_networks','round25_cadence_refinement','round25_crossdomain','round25_sources','round25_adversarial_audit']
MODS=['CausalOperational','CausalOperationalGeneral','CausalOperationalCollision','CausalProjectiveOperational','CausalTimeVarying','CausalCadenceOperational','CausalNetworkTrace','CausalNetworkTradeoff']
def sh(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def check():
 errs=[]; total_hashes=0; total_claims=0
 for lane in LANES:
  d=ROOT/'experiments'/lane; mp=d/'manifest.json'
  if not mp.exists(): errs.append(f'{lane}:no_manifest'); continue
  m=json.loads(mp.read_text()); rp=d/m['results_file']
  if not rp.exists() or sh(rp)!=m['results_sha256'] or rp.stat().st_size!=m['results_bytes']: errs.append(f'{lane}:results_hash')
  total_hashes+=1
  for rel,want in m.get('source_sha256',{}).items():
   p=ROOT/rel
   if not p.exists() or sh(p)!=want: errs.append(f'{lane}:source:{rel}')
   total_hashes+=1
  rows=list(csv.DictReader((d/'claims.tsv').open(newline='',encoding='utf-8'),delimiter='\t'))
  if len(rows)!=m.get('claim_count'): errs.append(f'{lane}:claim_count')
  total_claims+=len(rows)
  res=json.loads(rp.read_text())
  if res.get('summary',{}).get('failed_checks'): errs.append(f'{lane}:failed_checks')
 merged=[]
 for lane in LANES: merged.extend(list(csv.DictReader((ROOT/'experiments'/lane/'claims.tsv').open(newline='',encoding='utf-8'),delimiter='\t')))
 mm=list(csv.DictReader((ROOT/'proofs/lean_mathlib/round25_metadata/claims.tsv').open(newline='',encoding='utf-8'),delimiter='\t'))
 merged.extend(mm)
 committed=list(csv.DictReader((ROOT/'claims_round25.tsv').open(newline='',encoding='utf-8'),delimiter='\t'))
 norm=lambda rows:[{k:(r.get(k) or '').strip() for k in ['id','claim','status','evidence','source','assumptions','strongest_objection','owner','round']} for r in rows]
 if norm(merged)!=norm(committed): errs.append('claims_round25_union')
 base=subprocess.check_output(['git','show',BASE+':claims.tsv'],cwd=str(ROOT))
 cur=(ROOT/'claims.tsv').read_bytes()
 if cur!=base: errs.append('root_claims_not_byte_identical_baseline')
 if not all((ROOT/'proofs/lean_mathlib/NecessaryOrganizationMathlib/Round25'/f'{m}.lean').exists() for m in MODS): errs.append('lean_modules_missing')
 recres=json.loads((ROOT/'experiments/round25_reconcile/data/results.json').read_text())
 vend=recres.get('checks',{}).get('cadence_operational_snapshot',{}).get('vendored',{})
 if not vend: errs.append('cadence_vendor_missing_results')
 for src_rel,v in vend.items():
  lp=ROOT/v.get('local_path','')
  if not lp.exists() or sh(lp)!=v.get('local_sha256'): errs.append('cadence_vendor_hash:'+src_rel)
 cad=ROOT/'proofs/lean_mathlib/NecessaryOrganizationMathlib/Round25/CausalCadenceOperational.lean'
 ct=cad.read_text() if cad.exists() else ''
 for tok in ['CadenceVendor.Recursion','CadenceVendor.Network.TwoNode','Cadence.step','Cadence.run','Cadence.Network.Node.commit','Cadence.Network.Schedule']:
  if tok not in ct: errs.append('cadence_direct_bridge_missing:'+tok)
 docs=all((ROOT/f).exists() for f in ['manuscript_round25_memory.md','manuscript_necessary_organization_round25.md','report_round25.md','notes/coordinator_round25.md','claims_round25.tsv'])
 if not docs: errs.append('docs_missing')
 return {'overall':'PASS' if not errs else 'FAIL','lanes':LANES,'hashes':total_hashes,'claims':total_claims,'root_rows':max(0,len(cur.splitlines())-1),'docs':docs,'errors':errs}
def main():
 ap=argparse.ArgumentParser(); ap.add_argument('--json',action='store_true'); a=ap.parse_args()
 out=check(); print(json.dumps(out,indent=2) if a.json else ('PASS' if out['overall']=='PASS' else 'FAIL '+'; '.join(out['errors'][:12])))
 return 0 if out['overall']=='PASS' else 1
if __name__=='__main__': sys.exit(main())
