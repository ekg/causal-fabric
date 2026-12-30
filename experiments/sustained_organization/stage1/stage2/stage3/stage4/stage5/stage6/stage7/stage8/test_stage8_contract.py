import json,re,shutil,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[10]; sys.path.insert(0,str(ROOT))
from experiments.sustained_organization.stage1.stage2.stage3.stage4.stage5.stage6.stage7.stage8 import verifier
DATA=Path(__file__).resolve().parent/'data'
def _res(): return json.loads((DATA/'results.json').read_text())
def test_fixed_library_and_rational_contract():
    r=_res(); s=r['summary']; of=r['open_frontiers']
    assert s['condition_count']==16 and s['condition_status_counts']=={'counterexample':5,'open':3,'theorem':8}
    assert all(c.get('minimal_satisfying_witness') is not None and c.get('minimal_failing_witness') is not None for c in r['conditions'])
    assert s['fixed_library_relation_counts']=={'k2_ring':78,'k2_complete':78,'k3_ring':680,'k3_complete':680,'k4_ring':5542,'k4_complete':5790}
    assert s['fixed_library_separator_k']==4 and s['fixed_library_separator_rules']==[7,6,0,0] and s['fixed_library_separator_schedule']==[1,1,0,0]
    assert s['fixed_library_ring_only_k4']==5112 and s['fixed_library_all_single_bit'] is True and s['fixed_library_complete_formula_checked'] is True
    assert s['fixed_library_flip_function_classes']==8 and s['fixed_library_infinite_family_k']==[2,3,4,5]
    assert s['fixed_library_separator_complete_invariant_holds'] is False
    assert s['fixed_library_infinite_family_rows']['2']=={'self':[1,2,4,8],'const0':[1,3,5,6]}
    assert s['rational_example_L']==10 and s['rational_example_scaled_weights']==[[6,4],[5,5]]
    assert s['rational_example_row_sums_equal'] is True and s['rational_example_cross_mul'] is True
    assert s['rational_example_hits']==['2/5','16/25','98/125'] and s['rational_enumeration_kernels']==81 and s['rational_enumeration_checks']==243
    assert s['rational_enumeration_hash']=='0d222d1f8663b38aaaa212875b9bef590d2f81c41e9d21ff231ca64911ae597a'
    assert s['rational_clearing_common_denominator_D']==96 and s['rational_clearing_cleared_weights']==[[48,32],[24,24]]
    assert s['rational_clearing_row_sums']==[80,48] and s['rational_clearing_L']==3840
    assert s['rational_clearing_normalized_scaled_weights']==[[2304,1536],[1920,1920]]
    assert all(s['rational_clearing_identities'].values())
def test_strategy_and_stochastic_contract():
    r=_res(); s=r['summary']; of=r['open_frontiers']
    assert len(s['strategy_horizon_summary'])==8 and s['strategy_loss_sweep_cases']==10 and s['strategy_loss_sweep_all_verified'] is True
    assert all(v['all_policy_verified'] for v in s['strategy_horizon_summary'].values())
    assert s['non_candidate_family_t']==[1,3,5,7,9,11] and s['non_candidate_family_errors']==['1/4','5/32','53/512','289/4096','6413/131072','35995/1048576']
    assert s['non_candidate_strictly_decreasing'] is True and s['non_candidate_infimum']=='0'
    assert s['stochastic_gadget_verified'] is True and s['stochastic_partial_word1_equal'] is True and s['stochastic_repair_word1_tv']=='1/4'
    assert s['stochastic_repair_word1_supports_equal'] is True and s['stochastic_full_word2_tv']=='1' and s['stochastic_full_word2_supports_equal'] is False
    assert s['stochastic_repair_threshold']['repair_A']=='1/2' and s['stochastic_repair_threshold']['repair_B']=='1/4' and s['stochastic_repair_threshold']['threshold']=='1/3'
    nd=s['stochastic_nondeterministic_subset_study']
    assert (nd['machines'],nd['pairs'],nd['trace_equivalent_pairs'],nd['distinguishable_pairs'])==(324,52326,8154,44172)
    assert nd['max_shortest_distinguishing_length']==2 and nd['subset_product_bound']==16
    ab=s['stochastic_absorbing_linear_certificates']
    assert ab['repair_action1_A']['prob_from_start']=='1/2' and ab['repair_action1_B']['prob_from_start']=='1/4'
    assert ab['full_action2_A']['prob_from_start']=='1' and ab['full_action2_B']['prob_from_start']=='0'
    assert ab['partial_action0_A']['prob_from_start']=='0' and ab['partial_action0_B']['prob_from_start']=='0'
    rc=s['stochastic_repair_shortest_path_certificates']
    assert rc['partial_to_repair']['min_repairs']==1 and rc['partial_to_full']['min_repairs']==2 and rc['repair_to_full']['min_repairs']==1
    assert rc['one_step_target_repair']['partial']['A']['min_repairs']==1 and rc['one_step_target_repair']['enabled_edge_repair']['A']['min_repairs']==0
    assert s['stochastic_repair_threshold']['support_only_separates_repair_A_B'] is False
    assert s['stochastic_repair_threshold']['probability_threshold_separates_repair_A_B'] is True
def test_verifier_and_tamper_contract():
    r=_res(); ok,info=verifier.verify_package(r); assert ok,info
    tam=verifier.verify_tamper_set(r)
    assert tam['count']>=120 and tam['unique_count']==tam['count'] and tam['all_rejected']
    cov=tam['coverage']
    assert cov.get('open_frontiers',0)>=20 and cov.get('conditions',0)>=10 and cov.get('summary',0)>=20 and cov.get('visual_metadata',0)>=15 and cov.get('header',0)>=4
    assert all(t['rejected'] for t in tam['tests'])
def test_verifier_rejects_raw_tampering(tmp_path,monkeypatch):
    dst=tmp_path/'data'; shutil.copytree(DATA,dst)
    rp=dst/'stage8_raw.json'; raw=json.loads(rp.read_text()); raw['fixed_library_k_values']=[2,3]
    rp.write_text(json.dumps(raw,indent=2,sort_keys=True)+'\n')
    monkeypatch.setattr(verifier,'DATA_DIR',dst)
    ok,info=verifier.verify_package(_res()); assert not ok
    assert any(e.startswith('raw_') for e in info['errors'])
def test_lean_and_visual_contract():
    txt=(ROOT/'experiments/sustained_organization/stage1/stage2/stage3/stage4/stage5/stage6/stage7/stage8/Stage8OpenFrontiers.lean').read_text()
    for n in ['stage8_nat_scaling','stage8_rational_clearing_and_scaling','hit_miss_complement','stage8_flip_function_table_distinct','stage8_complete_topology_flip_characterization','stage8_separator_not_complete_generated','stage8_ring_separator_rows_derived','stage8_infinite_family_actual_async_rows','stage8_repeating_query_actual_trace_derivation','stage8_repeating_query_error_chain_derived','stage8_stochastic_gadget_exact_trace_weights','stage8_stochastic_gadget_probability_and_support','stage8_nondeterministic_subset_bound_witness','stage8_closed_invariant_equivalence_sound','stage8_bellman_general_optimality','stage8_nondeterministic_subset_equal_all_words','stage8_nondeterministic_subset_product_bound_witness','stage8_repair_availability_witness','evalPol8_lower_bound']:
        assert n in txt
    clean=re.sub(r'/-.*?-/', '', txt, flags=re.S); clean=re.sub(r'--[^\n]*','',clean)
    for tok in ['sorry','admit','native_decide','unsafe','axiom']:
        assert not re.search(r'\b'+tok+r'\b',clean)
    out=ROOT/'notes/sustained_organization/stage1/stage2/stage3/stage4/stage5/stage6/stage7/stage8/visualizations'
    assert len(list(out.glob('*.svg')))>=4
    m=json.loads(re.search(r'<metadata>(.*?)</metadata>',(out/'fixed_library_async.svg').read_text()).group(1))
    assert m['fixed_library_separator_k']==4 and m['fixed_library_ring_only_k4']==5112 and m['fixed_library_separator_complete_invariant_holds'] is False
    m4=json.loads(re.search(r'<metadata>(.*?)</metadata>',(out/'stochastic_gadget_modes.svg').read_text()).group(1))
    assert m4['stochastic_gadget_verified'] is True and m4['stochastic_repair_word1_tv']=='1/4' and m4['nondeterministic_subset_study']['machines']==324
