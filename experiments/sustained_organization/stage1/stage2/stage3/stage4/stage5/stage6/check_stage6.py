#!/usr/bin/env python3
import argparse,ast,csv,hashlib,json,re,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[8]; BASE='3f1723d4'
LANE=ROOT/'experiments/sustained_organization/stage1/stage2/stage3/stage4/stage5/stage6'
NOTES=ROOT/'notes/sustained_organization/stage1/stage2/stage3/stage4/stage5/stage6'
LEAN=LANE/'Stage6AlgebraicGeneral.lean'
ALLOWED=('experiments/sustained_organization/','notes/sustained_organization/','NECESSARY_ORGANIZATION_PROGRAM_II.md','manuscript_sustained_organization.md','.pi/dialectic/runs/d-20261229T130319-f74ba1fa/discoveries/stage-6.md')
THM=['stage6_library_mask_classification','stage6_library_witness_table','stage6_kernel_relation_enumeration','stage6_support_profile_weight_invariance','stage6_role_probability_separation','stage6_schedule_support_upward_closed','stage6_site_fairness_characterization','stage6_round_robin_site_fair','stage6_single_site_nonclosure_witness','stage6_hitting_recurrence_step','stage6_hitting_support_plus_probability_witness','stage6_bayes_equal_prior_budget_bound','stage6_async_relation_characterization','stage6_selected_adaptive5_runs']
PROPS=['distinction_closed','static_viable','periodic_viable','repairable','generative','role_replaceability']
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
    if res.get('ok') is not True or res.get('stage')!=6 or res.get('baseline')!=BASE: errs.append('header')
    s2={
      'library_count':256,'restoring_all_masks':[0,1,2,4,64,128],'nonempty_restoring_masks':[1,2,4,64,128],
      'library_failure_certificates':250,'condition_count':37,
      'condition_status_counts':{'counterexample':17,'open':5,'theorem':15},
      'condition_category_counts':{'adaptive_lab':1,'adaptive_strategy':6,'async_schedule':7,'async_schedule_restriction':6,'partial_control':4,'rule_library':8,'stochastic_kernel':2,'stochastic_quantitative':3},
      'stochastic_total_kernels':50625,'stochastic_support_invariance_failures':0,'stochastic_role_sensitivity_count':636,
      'hitting_n_values':[1,2,3],'hitting_thresholds':['1/4','1/2','3/4','1'],
      'hitting_exact_value_count':303750,'hitting_mass_conservation_all':True,
      'hitting_threshold_support_separation_counts':{'1':{'1/4':0,'1/2':6750,'3/4':3375,'1':0},'2':{'1/4':450,'1/2':2025,'3/4':3825,'1':0},'3':{'1/4':0,'1/2':2925,'3/4':4050,'1':0}},
      'async_relation_total':50625,'async_schedule_systems':130432,'async_schedule_point_count':18,
      'async_schedule_full_subset_count':130432,'async_schedule_restriction_count':6,
      'async_schedule_failure_counts':{'distinction_closed':120,'static_viable':120,'periodic_viable':75,'repairable':120,'generative':93,'role_replaceability':93},
      'async_schedule_canonical_preserved':True,
      'async_schedule_canonical_status_counts':{p:5 for p in PROPS},
      'round_robin_fairness_separation_present':True,
      'full_enumeration_world_count':18688,'full_enumeration_class_count':12,'full_enumeration_encoding_invariant':True,'full_enumeration_orbit_count':2287,
      'strategy_frontier_sizes':{'1':6,'2':47},'strategy_adaptive_dominates_sequential':True,'strategy_adaptive_scalar_improves':True,
      'strategy_bayes_min_budget_error_le_1_100':19,'strategy_optimality_gap':0,
      'adaptive_case_count':40,'adaptive_main_cases':18,'adaptive_adversarial_cases':22,
      'adaptive_structural_class_counts':{'unique-terminal-scc':16,'unique-terminal-scc-unreachable-states':14,'multiple-terminal-scc-unreachable':9,'multiple-terminal-scc-reachable':1},
      'adaptive_structural_class_count':4,'adaptive_control_pattern_counts':{'all':20,'parity':20},
      'adaptive_n9_n12_case_ids':['s6_n10_multiple_reachable','s6_n11_unique_unreachable','s6_n12_multiple_unreachable','s6_n9_unique_cycle'],
      'adaptive_max_n_states':12,'randomized_policy_count':1,'interventional_policy_count':1,'noisy_policy_count':1,
      'adaptive_zero_in_class_wrong_all':True,
      'partial_control_hides_distinction':True,'partial_control_full_control_reveals':True,
      'partial_control_intervention_reset_reaches':True,'partial_control_intervention_redirect_reaches':True,
      'multi_edge_certificate_exercises_two':True,'multi_edge_baseline_reachable_states':[0,1,2],
      'selected_adaptive5_run_count':2,'selected_adaptive5_compatible_counts':{'s4_n7_multiple_reachable':8,'s4out_02_n5':24},
      'large_strategy_machine_count':8,'large_strategy_n_states':[9,10,11,12],'large_strategy_overall_optimality_gap':0,
      'large_strategy_facts':{'all_base_minimax_depth':1,'parity_base_minimax_depth':1,'all_variant_minimax_depth':2,'parity_variant_minimax_depth':None,'parity_variant_indistinguishable_pairs':[['n10_v0','n10_v1'],['n11_v0','n11_v1'],['n12_v0','n12_v1'],['n9_v0','n9_v1']],'parity_variant_unidentifiable':True,'all_variant_budget2_min_abstention':'0','parity_variant_budget2_min_abstention':'1','noisy_all_budget2_frontier_size':12,'noisy_parity_budget2_frontier_size':12,'noisy_parity_zero_distance':True,'noisy_all_final_output_distinguishable_queries':2,'noisy_parity_final_output_distinguishable_queries':0},
      'large_strategy_optimality_certificate':{'all_subcertificates_ok':True,'deterministic_gaps':[0,0,0,0],'minimax_gaps':[0,0,0,0],'noisy_gaps':[0,0],'overall_gap':0},
      'schedule_site_fairness_round_robin_all_k':True
    }
    for k,v in s2.items():
        if s.get(k)!=v: errs.append('summary:'+k)
    if s.get('full_enumeration_property_counts')!={'distinction_closed':6442,'static_viable':13418,'periodic_viable':6650,'repairable':9690,'generative':10286,'role_replaceability':8484}: errs.append('full_props')
    if s.get('stochastic_property_counts')!={'distinction_closed':2025,'static_viable':6525,'periodic_viable':900,'repairable':43200,'generative':4864,'role_replaceability':735}: errs.append('stoch_counts')
    if s.get('stochastic_weighted_property_counts')!={'distinction_closed':2025,'static_viable':6525,'periodic_viable':900,'repairable':43200,'generative':4864,'role_replaceability':99}: errs.append('stoch_wcounts')
    if s.get('stochastic_property_difference_counts')!={'distinction_closed':0,'static_viable':0,'periodic_viable':0,'repairable':0,'generative':0,'role_replaceability':636}: errs.append('stoch_diff')
    if s.get('async_relation_property_counts')!={'distinction_closed':2025,'static_viable':6525,'periodic_viable':14400,'repairable':43200,'generative':4864,'role_replaceability':735}: errs.append('async_counts')
    expm={'deterministic_partial6_budget4':(35,0,2,0,19,43,0,3),'interventional6_budget1':(16,5,19,0,0,0,40,0),
          'noisy_partial6_budget4':(14,21,0,0,26,104,0,5),'passive_partial6':(14,21,0,0,21,0,0,5),
          'randomized_partial6_top3_budget4':(35,0,3,0,12,56,0,2)}
    for p,vals in expm.items():
        q=s.get('adaptive_policy_metrics',{}).get(p,{})
        got=(q.get('unique_recovery_cases'),q.get('compatible_set_ambiguity_cases'),q.get('abstention_cases'),q.get('in_class_wrong_cells'),q.get('out_of_class_wrong_cells'),q.get('total_queries_used'),q.get('total_intervention_queries_used'),q.get('wrong_cases'))
        if got!=vals: errs.append('policy:'+p)
    # semantic visual metadata checks
    try:
        v0=NOTES/'visualizations'
        meta=[]
        for fn in ['algebraic_masks_support.svg','async_full_schedules_fairness.svg','adaptive6_decision_tradeoffs.svg','large_class_strategy_frontiers.svg']:
            t=(v0/fn).read_text(); meta.append(json.loads(re.search(r'<metadata>(.*?)</metadata>',t).group(1)))
        m0,m1,m2,m3=meta
        if m0.get('condition_count')!=37 or m0.get('restoring_all_masks')!=[0,1,2,4,64,128] or m0.get('failure_certificates')!=250 or m0.get('stochastic_total')!=50625 or m0.get('role_sensitivity_count')!=636 or m0.get('hitting_exact_value_count')!=303750: errs.append('visual_meta_masks')
        if m1.get('async_systems')!=130432 or m1.get('async_point_count')!=18 or m1.get('async_restriction_count')!=6 or m1.get('round_robin_separation') is not True or m1.get('schedule_upward_closed') is not True or m1.get('canonical_status_counts')!={p:5 for p in PROPS}: errs.append('visual_meta_async')
        if m2.get('cases')!=40 or m2.get('policies')!=5 or m2.get('max_n_states')!=12 or m2.get('zero_in_class_wrong_all') is not True or m2.get('frontier_sizes')!={'1':6,'2':47} or m2.get('bayes_min_budget')!=19 or m2.get('partial_control_hides') is not True or m2.get('partial_control_reveals') is not True: errs.append('visual_meta_adaptive')
        if m3.get('machines')!=8 or m3.get('n_states')!=[9,10,11,12] or m3.get('all_variant_minimax_depth')!=2 or m3.get('parity_variant_minimax_depth') is not None or m3.get('parity_variant_unidentifiable') is not True or m3.get('noisy_all_budget2_frontier_size')!=12 or m3.get('noisy_parity_zero_distance') is not True or m3.get('overall_optimality_gap')!=0: errs.append('visual_meta_large')
    except Exception as e: errs.append('visual_meta_read')
    if len(list((NOTES/'visualizations').glob('*.svg')))<4: errs.append('visualizations')
    # verifier + tamper
    try:
        sys.path.insert(0,str(ROOT))
        from experiments.sustained_organization.stage1.stage2.stage3.stage4.stage5.stage6 import verifier
        tree=ast.parse((LANE/'verifier.py').read_text()); imports=[]
        for n in ast.walk(tree):
            if isinstance(n,ast.Import): imports += [a.name for a in n.names]
            elif isinstance(n,ast.ImportFrom): imports.append(n.module or '')
        bad=[m for m in imports if any(x in m for x in ['algebraic_general','adaptive6_core','adaptive6_observer','run_adaptive6','run_all','stage6.core','stage6.visualize'])]
        if bad: errs.append('verifier_imports:'+','.join(bad))
        ok,info=verifier.verify_package(res)
        if not ok: errs.append('verifier:'+','.join(info.get('errors',[])[:5]))
        tam=verifier.verify_tamper_set(res)
        if not tam.get('all_rejected') or tam.get('count',0)<90 or tam.get('unique_count')!=tam.get('count'): errs.append('tamper')
        det['tamper_probes']=tam.get('count',0)
    except Exception as e: errs.append('verifier_err:'+str(e))
    # Lean compile + forbidden tokens + axioms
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
            if m.group(2) is None: found[m.group(1)]=set()
            else: found[m.group(1)]={x.strip() for x in m.group(2).split(',') if x.strip()}
            if found[m.group(1)]-{'propext','Classical.choice','choice','Quot.sound'}: errs.append('bad_axioms:'+m.group(1))
        for thm in THM:
            if not any(k.endswith(thm) for k in found): errs.append('lean_axiom_missing:'+thm)
    # prior stage checker cascade
    rb=subprocess.run([sys.executable,str(ROOT/'experiments/sustained_organization/stage1/stage2/stage3/stage4/stage5/check_stage5.py'),'--json'],cwd=str(ROOT),capture_output=True,text=True)
    if rb.returncode!=0: errs.append('stage5_checker')
    # claims/docs
    rows=list(csv.DictReader((NOTES/'claims.tsv').open(),delimiter='\t'))
    if len(rows)!=18 or [r['id'] for r in rows]!=[f'ORG6-{i:02d}' for i in range(1,19)]: errs.append('claims_meta')
    if any(r.get('stage')!='6' for r in rows): errs.append('claims_stage')
    req=[f'{NOTES}/ASSUMPTIONS.md',f'{NOTES}/report.md',f'{NOTES}/STATUS.md',f'{NOTES}/theorem_map.tsv',f'{NOTES}/discoveries.md',
         f'{NOTES}/approaches/algebraic_general_and_adaptive6.md',f'{NOTES}/audit/adversarial_review.md',f'{NOTES}/prior_art/stage6_source_verification.md',
         'manuscript_sustained_organization.md','notes/sustained_organization/ROSTER.md','NECESSARY_ORGANIZATION_PROGRAM_II.md',
         '.pi/dialectic/runs/d-20261229T130319-f74ba1fa/discoveries/stage-6.md']
    for p in req:
        if not (ROOT/p).exists(): errs.append('missing:'+p)
    for d in [NOTES/'discoveries.md',ROOT/'.pi/dialectic/runs/d-20261229T130319-f74ba1fa/discoveries/stage-6.md']:
        if d.exists():
            t=d.read_text()
            for h in ['## Findings','## Surprises','## Open questions']:
                if h not in t: errs.append('discoveries_section:'+h)
    # ancestor manifest preservation: only living-doc hash entries may refresh
    living={'NECESSARY_ORGANIZATION_PROGRAM_II.md','manuscript_sustained_organization.md','notes/sustained_organization/ROSTER.md'}
    for rel in ['experiments/sustained_organization/stage1/manifest.json',
                'experiments/sustained_organization/stage1/stage2/manifest.json',
                'experiments/sustained_organization/stage1/stage2/stage3/manifest.json',
                'experiments/sustained_organization/stage1/stage2/stage3/stage4/manifest.json',
                'experiments/sustained_organization/stage1/stage2/stage3/stage4/stage5/manifest.json']:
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
    # allowed additive paths and root claims preserved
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
    det.update({'worlds':18688,'conditions':37,'restoring_masks':6,'stochastic_kernels':50625,'hitting_values':303750,
      'async_systems':130432,'async_points':18,'async_relations':50625,'adaptive_cases':40,'max_n':12,'structural_classes':4,
      'claims':len(rows),'lean_theorems':len(THM)})
    return {'overall':'PASS' if not errs else 'FAIL','errors':errs,'details':det}
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('--json',action='store_true'); a=ap.parse_args(); d=check()
    print(json.dumps(d,indent=2,sort_keys=True) if a.json else d); sys.exit(0 if d['overall']=='PASS' else 1)
