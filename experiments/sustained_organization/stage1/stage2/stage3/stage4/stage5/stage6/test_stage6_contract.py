import hashlib,json,re,shutil,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[8]; sys.path.insert(0,str(ROOT))
from experiments.sustained_organization.stage1.stage2.stage3.stage4.stage5.stage6 import verifier
DATA=Path(__file__).resolve().parent/'data'
def _res(): return json.loads((DATA/'results.json').read_text())
def test_library_stochastic_hitting_async_contract():
    r=_res(); s=r['summary']; g=r['general']
    assert s['library_count']==256 and s['restoring_all_masks']==[0,1,2,4,64,128] and s['nonempty_restoring_masks']==[1,2,4,64,128]
    assert s['library_failure_certificates']==250 and len(g['library']['failure_certificates'])==250
    assert all(c['lower_satisfies_property'] and c['upper_fails_property'] and c['resource_le'] for c in g['library']['failure_certificates'])
    assert s['condition_count']==37 and s['condition_status_counts']=={'counterexample':17,'open':5,'theorem':15}
    assert all(c.get('minimal_satisfying_witness') is not None and c.get('minimal_failing_witness') is not None for c in g['conditions'])
    assert s['stochastic_total_kernels']==50625 and s['stochastic_support_invariance_failures']==0
    assert s['stochastic_weighted_property_counts']['role_replaceability']==99 and s['stochastic_property_difference_counts']['role_replaceability']==636
    assert s['hitting_exact_value_count']==303750 and s['hitting_mass_conservation_all'] is True
    assert s['hitting_threshold_support_separation_counts']=={'1':{'1/4':0,'1/2':6750,'3/4':3375,'1':0},'2':{'1/4':450,'1/2':2025,'3/4':3825,'1':0},'3':{'1/4':0,'1/2':2925,'3/4':4050,'1':0}}
    assert s['async_schedule_systems']==130432 and s['async_schedule_point_count']==18 and s['async_schedule_restriction_count']==6
    assert s['async_schedule_failure_counts']=={'distinction_closed':120,'static_viable':120,'periodic_viable':75,'repairable':120,'generative':93,'role_replaceability':93}
    assert s['async_relation_total']==50625 and s['async_schedule_canonical_preserved'] is True
    assert s['async_schedule_canonical_status_counts']=={'distinction_closed':5,'static_viable':5,'periodic_viable':5,'repairable':5,'generative':5,'role_replaceability':5}
    assert s['full_enumeration_world_count']==18688 and s['full_enumeration_orbit_count']==2287
    lib_statuses={c['id']:c['status'] for c in g['conditions'] if c['category']=='rule_library'}
    assert lib_statuses['singleton_constant_general_k']=='open' and lib_statuses['singleton_identity_general_k']=='open' and lib_statuses['singleton_self_or_parity_general_k']=='open' and lib_statuses['singleton_self_and_parity_general_k']=='counterexample'
    assert s['schedule_site_fairness_round_robin_all_k'] is True
def test_strategy_partial_adaptive6_contract():
    r=_res(); s=r['summary']; ad=r['adaptive_lab']
    assert s['strategy_frontier_sizes']=={'1':6,'2':47} and s['strategy_optimality_gap']==0
    assert s['strategy_adaptive_dominates_sequential'] is True and s['strategy_adaptive_scalar_improves'] is True
    assert s['strategy_bayes_min_budget_error_le_1_100']==19
    assert s['adaptive_case_count']==40 and s['adaptive_main_cases']==18 and s['adaptive_adversarial_cases']==22
    assert s['adaptive_control_pattern_counts']=={'all':20,'parity':20} and s['adaptive_max_n_states']==12
    assert s['adaptive_n9_n12_case_ids']==['s6_n10_multiple_reachable','s6_n11_unique_unreachable','s6_n12_multiple_unreachable','s6_n9_unique_cycle']
    assert s['adaptive_zero_in_class_wrong_all'] is True and all(v['in_class_wrong_cells']==0 for v in s['adaptive_policy_metrics'].values())
    assert s['partial_control_hides_distinction'] is True and s['partial_control_full_control_reveals'] is True
    assert s['partial_control_intervention_reset_reaches'] is True and s['partial_control_intervention_redirect_reaches'] is True
    assert s['multi_edge_certificate_exercises_two'] is True and s['multi_edge_baseline_reachable_states']==[0,1,2]
    assert s['large_strategy_machine_count']==8 and s['large_strategy_n_states']==[9,10,11,12] and s['large_strategy_overall_optimality_gap']==0
    lf=s['large_strategy_facts']; assert lf['all_variant_minimax_depth']==2 and lf['parity_variant_minimax_depth'] is None and lf['parity_variant_unidentifiable'] is True and lf['noisy_all_budget2_frontier_size']==12 and lf['noisy_parity_zero_distance'] is True
    assert s['large_strategy_optimality_certificate']['overall_gap']==0 and s['large_strategy_optimality_certificate']['all_subcertificates_ok'] is True
    assert ad['multi_edge_certificate']['min_repairs']==2 and not ad['multi_edge_certificate']['one_repair_suffices']
    pc=ad['partial_control_certificate']; assert pc['control_patterns']['parity']['traces_equal_up_to_6'] and not pc['control_patterns']['parity']['target_state_reached_b_blocked'] and not pc['control_patterns']['all']['traces_equal_up_to_6']
    assert len(list(DATA.glob('adaptive6_*_predictions.json')))==5 and len(list(DATA.glob('adaptive6_*_abstention_sets.json')))==5
def test_verifier_and_tamper_contract():
    r=_res(); ok,info=verifier.verify_package(r); assert ok,info
    tam=verifier.verify_tamper_set(r)
    assert tam['count']>=90 and tam['unique_count']==tam['count'] and tam['all_rejected']
    assert all(t['rejected'] for t in tam['tests'])
def test_verifier_rejects_raw_hidden_tampering_with_refreshed_manifest(tmp_path,monkeypatch):
    dst=tmp_path/'data'; shutil.copytree(DATA,dst)
    hp=dst/'adaptive6_combined_hidden.json'; hid=json.loads(hp.read_text())
    cid=next(iter(hid['cases'])); hid['cases'][cid]['structural_class']='wrong-class'
    hp.write_text(json.dumps(hid,indent=2,sort_keys=True)+'\n')
    sp=dst/'adaptive6_summary.json'; ad=json.loads(sp.read_text())
    ad['manifest']['raw_file_sha256']['adaptive6_combined_hidden.json']=hashlib.sha256(hp.read_bytes()).hexdigest()
    sp.write_text(json.dumps(ad,indent=2,sort_keys=True)+'\n')
    monkeypatch.setattr(verifier,'DATA_DIR',dst)
    ok,info=verifier.verify_package(_res()); assert not ok
    assert any(e.startswith('hidden_fields:') for e in info['errors'])
def test_lean_and_visual_contract():
    txt=(ROOT/'experiments/sustained_organization/stage1/stage2/stage3/stage4/stage5/stage6/Stage6AlgebraicGeneral.lean').read_text()
    for n in ['stage6_library_mask_classification','stage6_kernel_relation_enumeration','stage6_support_profile_weight_invariance','stage6_role_probability_separation','stage6_schedule_support_upward_closed','stage6_hitting_support_plus_probability_witness','stage6_bayes_equal_prior_budget_bound','stage6_async_relation_characterization','stage6_selected_adaptive5_runs']:
        assert n in txt
    clean=re.sub(r'/-.*?-/', '', txt, flags=re.S); clean=re.sub(r'--[^\n]*','',clean)
    for tok in ['sorry','admit','native_decide','unsafe','axiom']:
        assert not re.search(r'\b'+tok+r'\b',clean)
    out=ROOT/'notes/sustained_organization/stage1/stage2/stage3/stage4/stage5/stage6/visualizations'
    assert len(list(out.glob('*.svg')))>=4
    m=json.loads(re.search(r'<metadata>(.*?)</metadata>',(out/'algebraic_masks_support.svg').read_text()).group(1))
    assert m['condition_count']==37 and m['stochastic_total']==50625 and m['role_sensitivity_count']==636
    m4=json.loads(re.search(r'<metadata>(.*?)</metadata>',(out/'large_class_strategy_frontiers.svg').read_text()).group(1))
    assert m4['machines']==8 and m4['all_variant_minimax_depth']==2 and m4['parity_variant_unidentifiable'] is True and m4['noisy_parity_zero_distance'] is True
