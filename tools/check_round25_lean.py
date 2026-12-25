#!/usr/bin/env python3
"""Check Round-25 Lean modules, axioms, forbidden tokens, statements and theorem-map coverage."""
import argparse,csv,json,re,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; PROJ=ROOT/'proofs/lean_mathlib'
LIB=PROJ/'NecessaryOrganizationMathlib/Round25'; META=PROJ/'round25_metadata'
EXPECTED=['CausalOperational','CausalOperationalGeneral','CausalOperationalCollision','CausalProjectiveOperational','CausalTimeVarying','CausalCadenceOperational','CausalNetworkTrace','CausalNetworkTradeoff']
ALLOWED={'propext','Classical.choice','Quot.sound'}; FORBIDDEN=['sorry','admit','native_decide','unsafe','axiom']
def strip_comments(t):
 t=re.sub(r'/-.*?-/','',t,flags=re.S); return re.sub(r'--[^\n]*','',t)
def check():
 errs=[]; details={}
 files=sorted(LIB.glob('*.lean'))
 vendor_files=sorted((LIB/'CadenceVendor').rglob('*.lean'))
 for m in EXPECTED:
  if not (LIB/f'{m}.lean').exists(): errs.append('missing_module:'+m)
 for p in files+vendor_files:
  src=strip_comments(p.read_text())
  for tok in FORBIDDEN:
   if tok in src: errs.append(f'forbidden:{p.name}:{tok}')
 targets=['NecessaryOrganizationMathlib.Round25.'+m for m in EXPECTED]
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
 probe='\n'.join('import NecessaryOrganizationMathlib.Round25.'+m for m in EXPECTED)+'\n\n'+'\n'.join(f'#check @{n}' for n in names)+'\n\n'+'\n'.join(f'#print axioms {n}' for n in names)+'\n'
 Path('/tmp/round25_probe.lean').write_text(probe)
 r2=subprocess.run(['lake','env','lean','/tmp/round25_probe.lean'],cwd=str(PROJ),capture_output=True,text=True)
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
  if row['owner']!='necessary-organization-mathlib' or row['round']!='25': errs.append(f'bad_claim_meta:{row["id"]}')
 # statement-level expectations for central operational theorems
 exp={
  'NecessaryOrganizationMathlib.Round25.CausalOperational.memory_lower_bound_D1':['q ^ 2 ≤ Fintype.card','Saturated enc'],
  'NecessaryOrganizationMathlib.Round25.CausalOperationalGeneral.memory_lower_bound_general':['q ^ (2 * D) ≤ Fintype.card','SaturatedD enc D'],
  'NecessaryOrganizationMathlib.Round25.CausalCadenceOperational.step_fires_by_bound':['st.passCount + 1 ≥ B','.2.isSome = true'],
  'NecessaryOrganizationMathlib.Round25.CausalCadenceOperational.run_passCount_eq_passEvents':['run','passEvents','st.passCount +'],
  'NecessaryOrganizationMathlib.Round25.CausalCadenceOperational.passEvents_trace_causal_refinement':['passEvents','chainPrefixCut','MaximalFrontier'],
  'NecessaryOrganizationMathlib.Round25.CausalCadenceOperational.run_trace_local_chain_refines':['passEvents','Pairwise','length ≤ k'],
  'NecessaryOrganizationMathlib.Round25.CausalNetworkTrace.independent_trace_commutation':['.Perm','[a, b]','[b, a]'],
  'NecessaryOrganizationMathlib.Round25.CausalNetworkTrace.charged_order_alphabet_card':['Fintype.card','q * q * k'],
  'NecessaryOrganizationMathlib.Round25.CausalNetworkTrace.cut_residual_state_injective':['CutResidualCompatible','Function.Injective'],
  'NecessaryOrganizationMathlib.Round25.CausalOperationalCollision.collision_recurrence':['Decodes','C enc (D + 1)','avgE'],
  'NecessaryOrganizationMathlib.Round25.CausalOperationalCollision.stream_bound':['m ≤','(q + 1) * q ^ D'],
  'NecessaryOrganizationMathlib.Round25.CausalOperationalCollision.saturation_of_stream_equality':['SaturatedD','Decodes','(q + 1) * q ^ D'],
  'NecessaryOrganizationMathlib.Round25.CausalOperationalCollision.operational_memory_lower_bound':['q ^ (2 * D) ≤ Fintype.card','Decodes','(q + 1) * q ^ D'],
  'NecessaryOrganizationMathlib.Round25.CausalCadenceOperational.mirror_step_eq_actual_cadence':['Cadence.step','cadenceStateOfMirror'],
  'NecessaryOrganizationMathlib.Round25.CausalCadenceOperational.actual_run_passCount_eq_passEvents':['Cadence.run','actualPassEvents'],
  'NecessaryOrganizationMathlib.Round25.CausalCadenceOperational.actual_passEvents_trace_causal_refinement':['actualPassEvents','chainPrefixCut','MaximalFrontier'],
  'NecessaryOrganizationMathlib.Round25.CausalCadenceOperational.actual_two_node_message_consumption_causal':['ndA.commit','s.obs','actualPassEvents'],
  'NecessaryOrganizationMathlib.Round25.CausalCadenceOperational.actual_two_node_send_before_receive_event':['twoNodeEventStructure','STRUCT.prec','msg.src','s.obs deliver base (p + 1)'],
  'NecessaryOrganizationMathlib.Round25.CausalTimeVarying.phased_memory_lower_bound':['q ^ (2 * D)','e.phase s = D','Decodes e.enc D'],
  'NecessaryOrganizationMathlib.Round25.CausalTimeVarying.phase_applyList':['e.phase','applyList','l.length'],
  'NecessaryOrganizationMathlib.Round25.CausalNetworkTradeoff.observed_message_injective_bound':['Fintype.card H','q ^ k'],
  'NecessaryOrganizationMathlib.Round25.CausalNetworkTradeoff.cut_residual_memory_lower_bound':['CutResidualCompatible','Fintype.card H','Fintype.card S'],
  'NecessaryOrganizationMathlib.Round25.CausalNetworkTradeoff.ordered_schedule_charge':['k.factorial','Fintype.card A'],
  'NecessaryOrganizationMathlib.Round25.CausalNetworkTradeoff.phased_resource_tradeoff':['q ^ (2 * D)','e.phase s = D','Fintype.card e.enc.State','Decodes e.enc D'],
  'NecessaryOrganizationMathlib.Round25.CausalProjectiveOperational.projective_decodes':['Decodes','projectiveEncoder','D'],
  'NecessaryOrganizationMathlib.Round25.CausalProjectiveOperational.projective_end_to_end_memory_theorem':['projectiveEncoder','PairWordDecoder','Q F ^ (2 * D)','State F D'],
  'NecessaryOrganizationMathlib.Round25.CausalProjectiveOperational.projective_inverse_decoder_bridge':['PairWordDecoder','detPS','transferMat'],
  'NecessaryOrganizationMathlib.Round25.CausalProjectiveOperational.equality_history_state_bijection':['Function.Bijective','applyList','Fintype.card enc.State','q ^ (2 * D)'],
 }
 for th,toks in exp.items():
  blk_start=pout.find(th)
  blk=pout[blk_start:blk_start+3000] if blk_start>=0 else ''
  for tok in toks:
   if tok not in blk: errs.append(f'statement_mismatch:{th}:{tok}')
 details['statement_correspondence_checked']=len(exp)
 return {'overall':'PASS' if not errs else 'FAIL','errors':errs,'modules':len(files),'theorems':details.get('theorem_count'),'details':details}
def main():
 ap=argparse.ArgumentParser(); ap.add_argument('--json',action='store_true'); a=ap.parse_args()
 out=check(); print(json.dumps(out,indent=2) if a.json else (out['overall']+' modules='+str(out['modules'])+' theorems='+str(out['theorems'])+' '+'; '.join(out['errors'][:5])))
 return 0 if out['overall']=='PASS' else 1
if __name__=='__main__': sys.exit(main())
