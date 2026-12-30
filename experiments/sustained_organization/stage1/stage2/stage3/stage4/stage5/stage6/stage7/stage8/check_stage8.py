#!/usr/bin/env python3
import argparse,ast,csv,hashlib,json,re,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[10]; BASE='38deba2a'
LANE=ROOT/'experiments/sustained_organization/stage1/stage2/stage3/stage4/stage5/stage6/stage7/stage8'
NOTES=ROOT/'notes/sustained_organization/stage1/stage2/stage3/stage4/stage5/stage6/stage7/stage8'
LEAN=LANE/'Stage8OpenFrontiers.lean'
ALLOWED=('experiments/sustained_organization/','notes/sustained_organization/','NECESSARY_ORGANIZATION_PROGRAM_II.md','manuscript_sustained_organization.md','.pi/dialectic/runs/d-20261229T130319-f74ba1fa/discoveries/stage-8.md')
THM=['stage8_nat_scaling','stage8_rational_clearing_and_scaling','hit_miss_complement','stage8_flip_function_table_distinct','stage8_complete_topology_flip_characterization','stage8_separator_not_complete_generated','stage8_ring_separator_rows_derived','stage8_infinite_family_actual_async_rows','stage8_repeating_query_actual_trace_derivation','stage8_repeating_query_error_chain_derived','stage8_stochastic_gadget_exact_trace_weights','stage8_stochastic_gadget_probability_and_support','stage8_nondeterministic_subset_bound_witness','stage8_closed_invariant_equivalence_sound','stage8_bellman_general_optimality','stage8_nondeterministic_subset_equal_all_words','stage8_nondeterministic_subset_product_bound_witness','stage8_repair_availability_witness','evalPol8_lower_bound']
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def check():
    errs=[]; det={}; mp=LANE/'manifest.json'
    if not mp.exists(): return {'overall':'FAIL','errors':['manifest_missing'],'details':{}}
    man=json.loads(mp.read_text())
    for d,w in man.get('doc_hashes',{}).items():
        if not (ROOT/d).exists() or sha(ROOT/d)!=w: errs.append('doc_hash:'+d)
    for p,w in man.get('source_sha256',{}).items():
        if not (ROOT/p).exists() or sha(ROOT/p)!=w: errs.append('source_hash:'+p)
    if man.get('claim_sha256')!=sha(NOTES/'claims.tsv'): errs.append('claim_hash')
    rp=LANE/'data/results.json'
    if not rp.exists(): return {'overall':'FAIL','errors':errs+['results_missing'],'details':det}
    res=json.loads(rp.read_text()); s=res.get('summary',{})
    if res.get('ok') is not True or res.get('stage')!=8 or res.get('baseline')!=BASE: errs.append('header')
    s2={'condition_count':16,'condition_status_counts':{'counterexample':5,'open':3,'theorem':8},
      'condition_category_counts':{'fixed_library_async':5,'rational_threshold':3,'stochastic_partial_control':5,'strategy_general':3},
      'fixed_library_relation_counts':{'k2_ring':78,'k2_complete':78,'k3_ring':680,'k3_complete':680,'k4_ring':5542,'k4_complete':5790},
      'fixed_library_all_single_bit':True,'fixed_library_edge_checks':314448,'fixed_library_separator_k':4,
      'fixed_library_separator_rules':[7,6,0,0],'fixed_library_separator_schedule':[1,1,0,0],'fixed_library_ring_only_k4':5112,
      'fixed_library_complete_formula_checked':True,'fixed_library_flip_function_classes':8,'fixed_library_infinite_family_k':[2,3,4,5],
      'fixed_library_separator_complete_invariant_holds':False,
      'rational_example_L':10,'rational_example_scaled_weights':[[6,4],[5,5]],'rational_example_row_sums_equal':True,
      'rational_example_cross_mul':True,'rational_example_hits':['2/5','16/25','98/125'],'rational_enumeration_kernels':81,
      'rational_enumeration_checks':243,'rational_enumeration_hash':'0d222d1f8663b38aaaa212875b9bef590d2f81c41e9d21ff231ca64911ae597a',
      'rational_clearing_common_denominator_D':96,'rational_clearing_cleared_weights':[[48,32],[24,24]],
      'rational_clearing_row_sums':[80,48],'rational_clearing_L':3840,
      'rational_clearing_normalized_scaled_weights':[[2304,1536],[1920,1920]],
      'rational_clearing_identities':{'cleared_cross_identity_all':True,'normalized_row_sums_equal_L':True,'normalized_cross_identity_all':True,'hitting_probabilities_equal':True},
      'strategy_loss_sweep_cases':10,'strategy_loss_sweep_all_verified':True,
      'non_candidate_family_t':[1,3,5,7,9,11],
      'non_candidate_family_errors':['1/4','5/32','53/512','289/4096','6413/131072','35995/1048576'],
      'non_candidate_strictly_decreasing':True,'non_candidate_infimum':'0',
      'stochastic_gadget_verified':True,'stochastic_partial_word1_equal':True,'stochastic_repair_word1_tv':'1/4',
      'stochastic_repair_word1_supports_equal':True,'stochastic_full_word2_tv':'1','stochastic_full_word2_supports_equal':False,
      'stochastic_repair_threshold':{'full_action2_A':'1','full_action2_B':'0','partial_A':'0','partial_B':'0','policy_dependent':True,'probability_threshold_separates_repair_A_B':True,'repair_A':'1/2','repair_B':'1/4','support_only_separates_repair_A_B':False,'threshold':'1/3'}}
    for k,v in s2.items():
        if s.get(k)!=v: errs.append('summary:'+k)
    if len(s.get('strategy_horizon_summary',{}))!=8 or not all(v.get('all_policy_verified') for v in s.get('strategy_horizon_summary',{}).values()): errs.append('strategy_horizon_summary')
    nd=s.get('stochastic_nondeterministic_subset_study',{})
    if nd.get('machines')!=324 or nd.get('pairs')!=52326 or nd.get('trace_equivalent_pairs')!=8154 or nd.get('distinguishable_pairs')!=44172 or nd.get('max_shortest_distinguishing_length')!=2 or nd.get('subset_product_bound')!=16: errs.append('summary:nondeterministic_subset_study')
    ab=s.get('stochastic_absorbing_linear_certificates',{})
    if ab.get('repair_action1_A',{}).get('prob_from_start')!='1/2' or ab.get('repair_action1_B',{}).get('prob_from_start')!='1/4' or ab.get('full_action2_A',{}).get('prob_from_start')!='1' or ab.get('full_action2_B',{}).get('prob_from_start')!='0': errs.append('summary:absorbing_linear_system_certificates')
    rc=s.get('stochastic_repair_shortest_path_certificates',{})
    if rc.get('partial_to_repair',{}).get('min_repairs')!=1 or rc.get('partial_to_full',{}).get('min_repairs')!=2 or rc.get('repair_to_full',{}).get('min_repairs')!=1: errs.append('summary:repair_shortest_path_certificates')
    if rc.get('one_step_target_repair',{}).get('partial',{}).get('A',{}).get('min_repairs')!=1 or rc.get('one_step_target_repair',{}).get('enabled_edge_repair',{}).get('A',{}).get('min_repairs')!=0: errs.append('summary:one_step_target_repair')
    if s.get('stochastic_repair_threshold',{}).get('support_only_separates_repair_A_B') is not False or s.get('stochastic_repair_threshold',{}).get('probability_threshold_separates_repair_A_B') is not True: errs.append('summary:threshold_separation')
    if s.get('lean_theorem_checks')!=THM: errs.append('summary:lean_theorem_checks')
    try:
        v0=NOTES/'visualizations'; meta=[]
        for fn in ['fixed_library_async.svg','rational_normalization.svg','strategy_general_dp.svg','stochastic_gadget_modes.svg']:
            t=(v0/fn).read_text(); meta.append(json.loads(re.search(r'<metadata>(.*?)</metadata>',t).group(1)))
        m0,m1,m2,m3=meta
        if m0.get('fixed_library_relation_counts')!=s['fixed_library_relation_counts'] or m0.get('fixed_library_separator_rules')!=[7,6,0,0] or m0.get('fixed_library_ring_only_k4')!=5112 or m0.get('fixed_library_separator_complete_invariant_holds') is not False: errs.append('visual_meta_fixed')
        if m1.get('rational_example_L')!=10 or m1.get('rational_example_scaled_weights')!=[[6,4],[5,5]] or m1.get('rational_enumeration_checks')!=243 or m1.get('rational_clearing_common_denominator_D')!=96 or m1.get('rational_clearing_L')!=3840: errs.append('visual_meta_rational')
        if m2.get('non_candidate_family_errors')!=s['non_candidate_family_errors'] or m2.get('non_candidate_strictly_decreasing') is not True or m2.get('strategy_loss_sweep_cases')!=10 or m2.get('lean_bellman_theorem')!='stage8_bellman_general_optimality': errs.append('visual_meta_strategy')
        if m3.get('stochastic_gadget_verified') is not True or m3.get('stochastic_repair_word1_tv')!='1/4' or m3.get('stochastic_full_word2_tv')!='1' or m3.get('nondeterministic_subset_study',{}).get('machines')!=324 or m3.get('repair_shortest_path_certificates',{}).get('partial_to_full',{}).get('min_repairs')!=2: errs.append('visual_meta_stochastic')
    except Exception: errs.append('visual_meta_read')
    if len(list((NOTES/'visualizations').glob('*.svg')))<4: errs.append('visualizations')
    try:
        sys.path.insert(0,str(ROOT))
        from experiments.sustained_organization.stage1.stage2.stage3.stage4.stage5.stage6.stage7.stage8 import verifier
        tree=ast.parse((LANE/'verifier.py').read_text()); imports=[]
        for n in ast.walk(tree):
            if isinstance(n,ast.Import): imports += [a.name for a in n.names]
            elif isinstance(n,ast.ImportFrom): imports.append(n.module or '')
        bad=[m for m in imports if any(x in m for x in ['open_frontiers','stage8.core','stage8.visualize','run_all','observer'])]
        if bad: errs.append('verifier_imports:'+','.join(bad))
        ok,info=verifier.verify_package(res)
        if not ok: errs.append('verifier:'+','.join(info.get('errors',[])[:5]))
        tam=verifier.verify_tamper_set(res)
        if not tam.get('all_rejected') or tam.get('count',0)<120 or tam.get('unique_count')!=tam.get('count'): errs.append('tamper')
        cov=tam.get('coverage',{})
        if not (cov.get('open_frontiers',0)>=20 and cov.get('conditions',0)>=10 and cov.get('summary',0)>=20 and cov.get('visual_metadata',0)>=15 and cov.get('header',0)>=4): errs.append('tamper_coverage:'+str(cov))
        det['tamper_probes']=tam.get('count',0); det['tamper_coverage']=cov
    except Exception as e: errs.append('verifier_err:'+str(e))
    if not LEAN.exists(): errs.append('lean_missing')
    else:
        src=LEAN.read_text(); clean=re.sub(r'/-.*?-/', '', src, flags=re.S); clean=re.sub(r'--[^\n]*','',clean)
        for tok in ['sorry','admit','native_decide','unsafe','axiom']:
            if re.search(r'\b'+tok+r'\b',clean): errs.append('forbidden:'+tok)
        for thm in THM:
            if thm not in src: errs.append('lean_missing:'+thm)
        rb=subprocess.run(['lake','env','lean',str(LEAN)],cwd=str(ROOT/'proofs/lean_mathlib'),capture_output=True,text=True)
        out=rb.stdout+rb.stderr
        if rb.returncode!=0 or 'error:' in out: errs.append('lean_compile')
        if 'sorryAx' in out: errs.append('sorryAx')
        found={}
        for m in re.finditer(r"'([^']+)' (?:depends on axioms:\s*\[(.*?)\]|does not depend on any axioms)",out,flags=re.S):
            found[m.group(1)]=set() if m.group(2) is None else {x.strip() for x in m.group(2).split(',') if x.strip()}
            if found[m.group(1)]-{'propext','Classical.choice','choice','Quot.sound'}: errs.append('bad_axioms:'+m.group(1))
        for thm in THM:
            if not any(k.endswith(thm) for k in found): errs.append('lean_axiom_missing:'+thm)
    rb=subprocess.run([sys.executable,str(ROOT/'experiments/sustained_organization/stage1/stage2/stage3/stage4/stage5/stage6/stage7/check_stage7.py'),'--json'],cwd=str(ROOT),capture_output=True,text=True)
    if rb.returncode!=0: errs.append('stage7_checker')
    rows=list(csv.DictReader((NOTES/'claims.tsv').open(),delimiter='\t'))
    if len(rows)!=12 or [r['id'] for r in rows]!=[f'ORG8-{i:02d}' for i in range(1,13)]: errs.append('claims_meta')
    if any(r.get('stage')!='8' for r in rows): errs.append('claims_stage')
    req=[f'{NOTES}/ASSUMPTIONS.md',f'{NOTES}/report.md',f'{NOTES}/STATUS.md',f'{NOTES}/theorem_map.tsv',f'{NOTES}/discoveries.md',
         f'{NOTES}/approaches/open_frontiers.md',f'{NOTES}/audit/adversarial_review.md',f'{NOTES}/prior_art/stage8_source_verification.md',
         'manuscript_sustained_organization.md','notes/sustained_organization/ROSTER.md','NECESSARY_ORGANIZATION_PROGRAM_II.md',
         '.pi/dialectic/runs/d-20261229T130319-f74ba1fa/discoveries/stage-8.md']
    for p in req:
        if not (ROOT/p).exists(): errs.append('missing:'+p)
    for d in [NOTES/'discoveries.md',ROOT/'.pi/dialectic/runs/d-20261229T130319-f74ba1fa/discoveries/stage-8.md']:
        if d.exists():
            t=d.read_text()
            for h in ['## Findings','## Surprises','## Open questions']:
                if h not in t: errs.append('discoveries_section:'+h)
    living={'NECESSARY_ORGANIZATION_PROGRAM_II.md','manuscript_sustained_organization.md','notes/sustained_organization/ROSTER.md'}
    for rel in ['experiments/sustained_organization/stage1/manifest.json','experiments/sustained_organization/stage1/stage2/manifest.json','experiments/sustained_organization/stage1/stage2/stage3/manifest.json','experiments/sustained_organization/stage1/stage2/stage3/stage4/manifest.json','experiments/sustained_organization/stage1/stage2/stage3/stage4/stage5/manifest.json','experiments/sustained_organization/stage1/stage2/stage3/stage4/stage5/stage6/manifest.json','experiments/sustained_organization/stage1/stage2/stage3/stage4/stage5/stage6/stage7/manifest.json']:
        oldraw=subprocess.run(['git','show',BASE+':'+rel],cwd=str(ROOT),capture_output=True).stdout
        if not oldraw: errs.append('ancestor_manifest_missing:'+rel); continue
        old=json.loads(oldraw); cur=json.loads((ROOT/rel).read_text())
        for k in set(old)|set(cur):
            if k not in ('doc_hashes','source_sha256') and old.get(k)!=cur.get(k): errs.append('ancestor_manifest_field:'+rel+':'+k)
        for fld in ('doc_hashes','source_sha256'):
            oldf=old.get(fld,{}); curf=cur.get(fld,{})
            if set(oldf)!=set(curf): errs.append('ancestor_manifest_keys:'+rel+':'+fld); continue
            for p in oldf:
                if oldf[p]!=curf[p] and p not in living: errs.append('ancestor_manifest_refresh:'+rel+':'+fld+':'+p)
    r=subprocess.run(['git','diff','--name-status',BASE,'--'],cwd=str(ROOT),capture_output=True,text=True)
    unt=subprocess.run(['git','ls-files','--others','--exclude-standard'],cwd=str(ROOT),capture_output=True,text=True).stdout.splitlines()
    paths=[]
    for line in r.stdout.splitlines():
        parts=line.split('\t'); paths.extend(parts[1:])
    for p in paths+unt:
        if '__pycache__' in p or p.endswith('.pyc') or '.pytest_cache' in p: continue
        if not any(p.startswith(a) or p==a for a in ALLOWED): errs.append('disallowed_path:'+p)
    root_claims=subprocess.run(['git','show',BASE+':claims.tsv'],cwd=str(ROOT),capture_output=True).stdout
    if root_claims!=(ROOT/'claims.tsv').read_bytes(): errs.append('root_claims_changed')
    det.update({'conditions':16,'claims':len(rows),'lean_theorems':len(THM),'fixed_masks':256,'strategy_horizons':5})
    return {'overall':'PASS' if not errs else 'FAIL','errors':errs,'details':det}
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('--json',action='store_true'); a=ap.parse_args(); d=check()
    print(json.dumps(d,indent=2,sort_keys=True) if a.json else d); sys.exit(0 if d['overall']=='PASS' else 1)
