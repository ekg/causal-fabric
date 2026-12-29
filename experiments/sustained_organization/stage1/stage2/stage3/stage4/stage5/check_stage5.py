#!/usr/bin/env python3
import argparse,ast,csv,hashlib,json,re,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[7]; BASE='c50be234'
LANE=ROOT/'experiments/sustained_organization/stage1/stage2/stage3/stage4/stage5'
NOTES=ROOT/'notes/sustained_organization/stage1/stage2/stage3/stage4/stage5'
LEAN=LANE/'Stage5GeneralMonotonicity.lean'
ALLOWED=('experiments/sustained_organization/','notes/sustained_organization/','NECESSARY_ORGANIZATION_PROGRAM_II.md','manuscript_sustained_organization.md','.pi/dialectic/runs/d-20261229T130319-f74ba1fa/discoveries/stage-5.md')
THM=['stage5_full_enumeration','stage5_failure_prevents_monotone','stage5_condition_refutations','stage5_support_invariance','stage5_probability_separation_witness','stage5_async_schedule_separation','stage5_noise_function_invariance','stage5_randomized_query_nonidentifiability','stage5_intervention_separation_witness','stage5_partial_control_witness','stage5_bsc_lower_bound_min_budget','stage5_concrete_randomized_distribution_invariance','stage5_observation_perturbation_witness']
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
    if res.get('ok') is not True or res.get('stage')!=5 or res.get('baseline')!=BASE: errs.append('header')
    if 'bridge' in res or 'bridge' in res.get('full_enumeration',{}): errs.append('old_bridge')
    s2={'library_count':256,'restoring_all_masks':[1,2,4,64,128],'condition_count':25,
        'condition_status_counts':{'counterexample':21,'open':2,'theorem':2},
        'condition_category_counts':{'async_schedule':7,'rule_library':8,'separated_bandwidth':3,'stochastic_kernel':2,'topology_communication':5},
        'stochastic_total_kernels':50625,'stochastic_support_invariance_failures':0,
        'async_relation_total':50625,'async_schedule_systems':32128,'async_schedule_point_count':13,'async_schedule_restriction_count':5,
        'full_enumeration_world_count':18688,'full_enumeration_class_count':12,'full_enumeration_encoding_invariant':True,'full_enumeration_orbit_count':2287,
        'adaptive_case_count':36,'adaptive_main_cases':18,'adaptive_adversarial_cases':18,
        'adaptive_structural_class_counts':{'unique-terminal-scc':20,'unique-terminal-scc-unreachable-states':8,'multiple-terminal-scc-unreachable':7,'multiple-terminal-scc-reachable':1},
        'adaptive_structural_class_count':4,
        'adaptive_control_constraint_counts':{'all_words':12,'no_11':12,'no_00':12},
        'adaptive_n7_n8_case_ids':['s4_n7_multiple_reachable','s4_n7_unique_cycle','s4_n8_multiple_unreachable','s4_n8_unique_unreachable'],
        'randomized_policy_count':2,'interventional_policy_count':1,'noisy_policy_count':1,
        'adaptive_zero_in_class_wrong_all':True,'noise_ambiguous_cells':483,'noise_empty_cells':0,'noise_unambiguous_cells':93,
        'noise_tradeoff_caps':6,'noise_error_lower_bound_budgets':30,'noise_min_budget_error_le_1_100':19,
        'noise_zero_distance_pair_present':True,'noise_positive_distance_pair_dmax':1,'noise_tradeoff_scope':'exact sequential decision rule observing only the marginal final output bit of a target query under BSC eps=1/4; not a full-trace guarantee',
        'nonidentifiability_pairs_certified':4,'intervention_certificates_separating':4,
        'partial_control_certificate_ok':True,'intervention_2v3_witness':True,'query_lower_bound_min_interventions':1}
    for k,v in s2.items():
        if s.get(k)!=v: errs.append('summary:'+k)
    exp_pc={'distinction_closed':6442,'static_viable':13418,'periodic_viable':6650,'repairable':9690,'generative':10286,'role_replaceability':8484}
    if s.get('full_enumeration_property_counts')!=exp_pc: errs.append('full_props')
    if s.get('stochastic_property_counts')!={'distinction_closed':2025,'static_viable':6525,'periodic_viable':900,'repairable':43200,'generative':4864,'role_replaceability':735}: errs.append('stoch_counts')
    if s.get('async_relation_property_counts')!={'distinction_closed':2025,'static_viable':6525,'periodic_viable':14400,'repairable':43200,'generative':4864,'role_replaceability':735}: errs.append('async_counts')
    if s.get('async_schedule_failure_counts')!={'distinction_closed':65,'static_viable':65,'periodic_viable':34,'repairable':65,'generative':46,'role_replaceability':56}: errs.append('sched_fail')
    if any(x not in s.get('condition_ids',[]) for x in ['separated_shared_only_components_le_2','stochastic_support_five_properties_characterization','stochastic_role_probability_sensitivity']) or 'stochastic_support_characterization' in s.get('condition_ids',[]): errs.append('condition_ids')
    if s.get('stochastic_weighted_property_counts',{}).get('role_replaceability')!=99 or s.get('stochastic_property_difference_counts',{}).get('role_replaceability')!=636 or s.get('stochastic_role_sensitivity_count')!=636: errs.append('stoch_role')
    if s.get('multi_edge_certificate_exercises_two') is not True: errs.append('multi_edge')
    ad=res.get('adaptive_lab',{}); tr=ad.get('noise_tradeoff',{}); fl=tr.get('full_trace_pair_lower_bound',{})
    if fl.get('certified_positive_distance_pair',{}).get('max_allowed_query_hamming')!=1 or fl.get('certified_zero_distance_pair',{}).get('max_allowed_query_hamming')!=0: errs.append('full_trace_pair_cert')
    if fl.get('min_budget_error_le_1_100')!=19 or len(tr.get('full_trace_pair_lower_bound_by_budget',[]))!=30: errs.append('full_trace_pair_bound')
    if ad.get('multi_edge_certificate',{}).get('baseline_reachable_states')!=[0,1,2]: errs.append('multi_baseline_reach')
    op=ad.get('intervention_certificates',[{}])[0].get('observation_perturbation',{})
    if op.get('target_state_b_only_separates') is not False or op.get('reachable_state_b_only_separates') is not True: errs.append('obs_perturbation')
    # independent visual metadata semantics check
    try:
        sg=json.loads(re.search(r'<metadata>(.*?)</metadata>',(NOTES/'visualizations'/'general_conditions.svg').read_text()).group(1))
        sa=json.loads(re.search(r'<metadata>(.*?)</metadata>',(NOTES/'visualizations'/'adaptive5_partial_noise_interventions.svg').read_text()).group(1))
        ss=json.loads(re.search(r'<metadata>(.*?)</metadata>',(NOTES/'visualizations'/'stochastic_async_general.svg').read_text()).group(1))
        if sg.get('condition_count')!=25 or sa.get('policies')!=6 or sa.get('cases')!=36 or sa.get('zero_distance_pair_present') is not True or ss.get('role_sensitivity_count')!=636 or ss.get('support_invariance_failures')!=0: errs.append('visual_meta_semantics')
    except Exception as e: errs.append('visual_meta_read')
    pm=s.get('adaptive_policy_metrics',{})
    expm={'deterministic_partial_budget4':(29,0,5,0,12,62,0),'generalized_interventional_budget1':(14,15,0,0,33,0,36),
          'noisy_partial_budget4':(1,27,1,0,16,137,0),'passive_partial':(1,29,0,0,13,0,0),
          'randomized_partial_top2_budget5':(29,0,4,0,16,67,0),'randomized_partial_top3_budget4':(29,0,4,0,11,66,0)}
    for p,vals in expm.items():
        q=pm.get(p,{})
        got=(q.get('unique_recovery_cases'),q.get('compatible_set_ambiguity_cases'),q.get('abstention_cases'),q.get('in_class_wrong_cells'),q.get('out_of_class_wrong_cells'),q.get('total_queries_used'),q.get('total_intervention_queries_used'))
        if got!=vals: errs.append('policy:'+p)
    if len(list((NOTES/'visualizations').glob('*.svg')))<3: errs.append('visualizations')
    try:
        sys.path.insert(0,str(ROOT))
        from experiments.sustained_organization.stage1.stage2.stage3.stage4.stage5 import verifier
        tree=ast.parse((LANE/'verifier.py').read_text()); imports=[]
        for n in ast.walk(tree):
            if isinstance(n,ast.Import): imports += [a.name for a in n.names]
            elif isinstance(n,ast.ImportFrom): imports.append(n.module or '')
        bad=[m for m in imports if any(x in m for x in ['general_monotonicity','adaptive5_core','adaptive5_observer','run_adaptive5','run_all','stage5.core','stage5.visualize'])]
        if bad: errs.append('verifier_imports:'+','.join(bad))
        ok,info=verifier.verify_package(res)
        if not ok: errs.append('verifier:'+','.join(info.get('errors',[])[:5]))
        tam=verifier.verify_tamper_set(res)
        if not tam.get('all_rejected') or tam.get('count',0)<60 or tam.get('unique_count')!=tam.get('count'): errs.append('tamper')
        det['tamper_probes']=tam.get('count',0)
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
        for m in re.finditer(r"'([^']+)' depends on axioms:\s*\[(.*?)\]",out,flags=re.S):
            if {x.strip() for x in m.group(2).split(',') if x.strip()}-{'propext','Classical.choice','choice','Quot.sound'}: errs.append('bad_axioms')
    rb=subprocess.run([sys.executable,str(ROOT/'experiments/sustained_organization/stage1/stage2/stage3/stage4/check_stage4.py'),'--json'],cwd=str(ROOT),capture_output=True,text=True)
    if rb.returncode!=0: errs.append('stage4_checker')
    rows=list(csv.DictReader((NOTES/'claims.tsv').open(),delimiter='\t'))
    if len(rows)!=14 or [r['id'] for r in rows]!=[f'ORG5-{i:02d}' for i in range(1,15)]: errs.append('claims_meta')
    if any(r.get('stage')!='5' for r in rows): errs.append('claims_stage')
    req=[f'{NOTES}/ASSUMPTIONS.md',f'{NOTES}/report.md',f'{NOTES}/STATUS.md',f'{NOTES}/theorem_map.tsv',f'{NOTES}/discoveries.md',
         f'{NOTES}/approaches/general_monotonicity_and_adaptive5.md',f'{NOTES}/audit/adversarial_review.md',f'{NOTES}/prior_art/stage5_source_verification.md',
         'manuscript_sustained_organization.md','notes/sustained_organization/ROSTER.md','NECESSARY_ORGANIZATION_PROGRAM_II.md',
         '.pi/dialectic/runs/d-20261229T130319-f74ba1fa/discoveries/stage-5.md']
    for p in req:
        if not (ROOT/p).exists(): errs.append('missing:'+p)
    for d in [NOTES/'discoveries.md',ROOT/'.pi/dialectic/runs/d-20261229T130319-f74ba1fa/discoveries/stage-5.md']:
        if d.exists():
            t=d.read_text()
            for h in ['## Findings','## Surprises','## Open questions']:
                if h not in t: errs.append('discoveries_section:'+h)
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
    det.update({'worlds':18688,'conditions':25,'restoring_masks':5,'stochastic_kernels':50625,'async_relations':50625,'async_schedule_systems':32128,'adaptive_cases':36,'structural_classes':4,'claims':len(rows),'lean_theorems':len(THM)})
    return {'overall':'PASS' if not errs else 'FAIL','errors':errs,'details':det}
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('--json',action='store_true'); a=ap.parse_args(); d=check()
    print(json.dumps(d,indent=2,sort_keys=True) if a.json else d); sys.exit(0 if d['overall']=='PASS' else 1)
