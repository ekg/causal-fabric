#!/usr/bin/env python3
"""Check Round-26 Lean modules, axioms, forbidden tokens, statements, nonvacuity and theorem-map coverage."""
import argparse,csv,hashlib,json,re,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; PROJ=ROOT/'proofs/lean_mathlib'
LIB=PROJ/'NecessaryOrganizationMathlib/Round26'; META=PROJ/'round26_metadata'
BASE='d025a7bd7d15ce5ed11d2f71bb25efc9901465da'
EXPECTED=['CausalTimeVaryingRemediation','CausalRigidity','CausalRecoding','CausalPrefixDesigns']
ALLOWED={'propext','Classical.choice','Quot.sound'}; FORBIDDEN=['sorry','admit','native_decide','unsafe','axiom']
def strip_comments(t):
 t=re.sub(r'/-.*?-/','',t,flags=re.S); return re.sub(r'--[^\n]*','',t)
def check():
 errs=[]; details={}
 files=sorted(LIB.glob('*.lean'))
 for m in EXPECTED:
  if not (LIB/f'{m}.lean').exists(): errs.append('missing_module:'+m)
 for p in files:
  src=strip_comments(p.read_text())
  for tok in FORBIDDEN:
   if tok in src: errs.append(f'forbidden:{p.name}:{tok}')
 targets=['NecessaryOrganizationMathlib.Round26.'+m for m in EXPECTED]
 rb=subprocess.run(['lake','build',*targets],cwd=str(PROJ),capture_output=True,text=True)
 if rb.returncode!=0 or 'error:' in (rb.stdout+rb.stderr): errs.append('lake_build_failed')
 names=[]
 for p in files:
  txt=strip_comments(p.read_text()); ns=[]
  for line in txt.splitlines():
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
 details['theorem_count']=len(names)
 probe='\n'.join('import NecessaryOrganizationMathlib.Round26.'+m for m in EXPECTED)+'\n\n'+'\n'.join(f'#check @{n}' for n in names)+'\n\n'+'\n'.join(f'#print axioms {n}' for n in names)+'\n'
 Path('/tmp/round26_probe.lean').write_text(probe)
 r2=subprocess.run(['lake','env','lean','/tmp/round26_probe.lean'],cwd=str(PROJ),capture_output=True,text=True)
 pout=r2.stdout+r2.stderr
 missing=[n for n in names if n not in pout]
 if r2.returncode!=0 or missing: errs.append(f'probe_failed:{missing[:3]} rc={r2.returncode}')
 bad=[]
 for m in re.finditer(r"'([^']+)' depends on axioms: \[(.*?)\]",pout,flags=re.S):
  used={a.strip() for a in m.group(2).split(',') if a.strip()}
  if used-ALLOWED: bad.append((m.group(1),sorted(used-ALLOWED)))
 if bad: errs.append(f'bad_axioms:{bad[:3]}')
 if 'sorryAx' in pout: errs.append('sorryAx')
 tm=(META/'theorem_map.tsv').read_text()
 for n in names:
  if n not in tm: errs.append(f'missing_theorem_map:{n}')
 cl=list(csv.DictReader((META/'claims.tsv').open(newline='',encoding='utf-8'),delimiter='\t'))
 for row in cl:
  if row['status'] not in {'proved','independently reproduced','conjectural','refuted'}: errs.append(f'bad_claim_status:{row["id"]}')
  if row['owner']!='necessary-organization-mathlib' or row['round']!='26': errs.append(f'bad_claim_meta:{row["id"]}')
 exp={
  'NecessaryOrganizationMathlib.Round26.CausalTimeVaryingRemediation.phasedCausalEncoder_impossible':['IsEmpty','PhasedCausalEncoder'],
  'NecessaryOrganizationMathlib.Round26.CausalTimeVaryingRemediation.historical_phased_memory_lower_bound_vacuous':['¬Nonempty','PhasedCausalEncoder'],
  'NecessaryOrganizationMathlib.Round26.CausalTimeVaryingRemediation.trivialSliceEncoder_inhabited':['Nonempty','ReachableSliceEncoder'],
  'NecessaryOrganizationMathlib.Round26.CausalTimeVaryingRemediation.reachableSlice_memory_lower_bound':['q ^ (2 * D)','Fintype.card','e.phase s = D'],
  'NecessaryOrganizationMathlib.Round26.CausalTimeVaryingRemediation.unitSaturatedEncoder_saturated':['RSSaturatedD','unitSaturatedEncoder'],
  'NecessaryOrganizationMathlib.Round26.CausalTimeVaryingRemediation.binaryD1ProjectiveSlice_memory_bound':['CausalProjectiveOperational.Q','binaryD1ProjectiveSlice'],
  'NecessaryOrganizationMathlib.Round26.CausalRigidity.allState_hist_bijection':['Function.Bijective','applyList','enc.State'],
  'NecessaryOrganizationMathlib.Round26.CausalRigidity.pathCard_eq_one':['pathCard','= 1'],
  'NecessaryOrganizationMathlib.Round26.CausalRigidity.transitionMatrix_pow_eq_one':['transitionMatrix enc ^ D = fun'],
  'NecessaryOrganizationMathlib.Round26.CausalRecoding.cumulative_not_fixed_input_conjugate':['¬∃ φ','cumulativeStep','shiftRegisterStep'],
  'NecessaryOrganizationMathlib.Round26.CausalPrefixDesigns.prefix_count_law':['Finset.filter agree Finset.univ','(Finset.filter agree Finset.univ).card = k'],
  'NecessaryOrganizationMathlib.Round26.CausalPrefixDesigns.prefix_collision_law':['q ^ (2 * k)','(Finset.filter agree Finset.univ).card = q ^ k'],
 }
 for th,toks in exp.items():
  blk_start=pout.find(th); blk=pout[blk_start:blk_start+2600] if blk_start>=0 else ''
  for tok in toks:
   if tok not in blk: errs.append(f'statement_mismatch:{th}:{tok}')
 details['statement_correspondence_checked']=len(exp)
 # Nonvacuity semantic audit: historical file preserved; no new impossible PCE model
 r25=ROOT/'proofs/lean_mathlib/NecessaryOrganizationMathlib/Round25/CausalTimeVarying.lean'
 try:
  old=subprocess.check_output(['git','show',f'{BASE}:proofs/lean_mathlib/NecessaryOrganizationMathlib/Round25/CausalTimeVarying.lean'],cwd=str(ROOT))
  if r25.read_bytes()!=old: errs.append('historical_timevarying_modified')
 except Exception as e: errs.append('historical_hash_error:'+str(e))
 mod=(LIB/'CausalTimeVaryingRemediation.lean').read_text()
 for tok in ['theorem phasedCausalEncoder_impossible','structure ReachableSliceEncoder','finite_slice','trivialSliceEncoder_inhabited','unitSaturatedEncoder_saturated','reachableSlice_memory_lower_bound','binaryD1ProjectiveSlice_memory_bound']:
  if tok not in mod: errs.append('nonvacuity_missing:'+tok)
 if 'structure PhasedCausalEncoder' in mod: errs.append('round26_redefines_impossible_structure')
 return {'overall':'PASS' if not errs else 'FAIL','errors':errs,'modules':len(files),'theorems':details.get('theorem_count'),'details':details}
def main():
 ap=argparse.ArgumentParser(); ap.add_argument('--json',action='store_true'); a=ap.parse_args()
 out=check(); print(json.dumps(out,indent=2) if a.json else (out['overall']+' modules='+str(out['modules'])+' theorems='+str(out['theorems'])+' '+'; '.join(out['errors'][:5])))
 return 0 if out['overall']=='PASS' else 1
if __name__=='__main__': sys.exit(main())
