import json,re,shutil,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[11]; sys.path.insert(0,str(ROOT))
from experiments.sustained_organization.stage1.stage2.stage3.stage4.stage5.stage6.stage7.stage8.stage9 import verifier
DATA=Path(__file__).resolve().parent/'data'
def _res(): return json.loads((DATA/'results.json').read_text())
def test_fixed_invariants_and_audit_contract():
    r=_res(); s=r['summary']; of=r['open_frontiers']
    assert s['condition_count']==14 and s['condition_status_counts']=={'counterexample':4,'open':2,'theorem':8}
    assert s['fixed_library_relation_counts']=={'k2_complete':78,'k2_ring':78,'k3_complete':680,'k3_ring':680,'k4_complete':5790,'k4_ring':5542}
    assert s['fixed_library_ring_only_k4']==5112 and s['fixed_library_k4_intersection']==430
    assert s['fixed_library_separator_rows']==[1,2,9,8,16,32,192,160,768,512,1280,2048,12288,8192,16384,40960]
    assert s['fixed_library_separator_complete_invariant_holds'] is False and s['fixed_library_separator_ring_invariant_holds'] is True
    assert s['fixed_library_all_ring_invariant'] is True and s['fixed_library_all_complete_invariant'] is True
    assert s['fixed_library_k5_sample_checked']==64 and s['fixed_library_k5_parity_ok'] is True
    assert s['fixed_library_infinite_family_edges']=={'2':4,'3':12,'4':32,'5':80}
    assert s['fixed_library_ring_rule6_k3_rows']==[1,1,4,8,16,32,64,64] and s['fixed_library_ring_rule6_flip_table']==[0,0,1,0]
    assert s['fixed_library_ring_rule6_allowed_ring'] is True and s['fixed_library_ring_rule6_allowed_complete'] is False
    assert [0,0,1,0] in s['fixed_library_ring_allowed_tables'] and [0,0,1,0] not in s['fixed_library_complete_allowed_tables']
    au=s['conditions_audit_summary']
    assert au=={'all_typed':True,'condition_count':16,'scope_demarcation_boundary_count':8,'true_counterexample_count':8,'untyped_count':0}
    assert all(c.get('minimal_satisfying_witness') is not None and c.get('minimal_failing_witness') is not None for c in r['conditions'])
def test_corrected_simulator_and_generalized_contract():
    r=_res(); s=r['summary']; of=r['open_frontiers']
    w=s['corrected_word10']
    assert w['tv_corrected']=='1/2' and w['tv_old']=='1/4' and w['old_model_wrong'] is True
    assert w['A_corrected']=={'000':'1/2','011':'1/2'} and w['B_corrected']=={'000':'3/4','010':'1/4'} and w['B_old_absorbing']=={'000':'3/4','011':'1/4'}
    thr=s['corrected_threshold_certificate']
    assert thr['support_only_cannot_separate_word1'] is True and thr['probability_threshold_separates_word1'] is True
    assert s['corrected_trace_certificate_count']==36
    assert s['corrected_policy_missing_action_costs']['partial_to_full']['min_repairs']==2
    assert s['corrected_repair_cost_summary']=={'enabled_edge_repair':{'A':0,'B':0},'full':{'A':0,'B':0},'partial':{'A':1,'B':1}}
    assert s['rational_trap_h']=={'0':'1/3','1':'0','2':'2/3','3':'1'} and s['rational_trap_repaired_h']=={'0':'1','1':'1','2':'1','3':'1'}
    assert s['rational_naive_det']=='0' and s['rational_naive_singular'] is True
    assert s['rational_repair_threshold_certificate']['threshold']=='2/3' and s['rational_repair_threshold_certificate']['threshold_separates'] is True
    assert s['nd_n2']['machines']==324 and s['nd_n2']['pairs']==52326 and s['nd_n2']['trace_equivalent_pairs']==8154 and s['nd_n2']['distinguishable_pairs']==44172
    assert s['nd_n2']['max_shortest_distinguishing_length']==2 and s['nd_n2']['subset_product_bound']==16
    assert s['nd_n3_shortest_length']==4 and s['nd_n3_witness_word']==[0,1,0,1] and s['nd_n3_bound']==64 and s['nd_n3_partition_bound']==63
    assert s['repair_greedy']['min_cost']==0 and s['repair_greedy']['path_word']==[1,0] and s['repair_gadget_A_partial']['min_cost']==1
def test_policy_pareto_caps_contract():
    r=_res(); s=r['summary']
    pa=s['policy_attainment']
    assert pa['expected_queries']=='1' and pa['error_probability']=='1/4' and pa['abstention_probability']=='0' and pa['scalar_cost']=='7/2' and pa['policy_verified_equal_dp'] is True
    assert s['strategy_scalar_dp_count']==12 and s['strategy_scalar_dp_all_verified'] is True and s['strategy_loss_sweep_all_verified'] is True
    assert len(s['pareto_full_trace_two_outcome_H2'])==7 and s['pareto_final_output_H2_count']==23
    caps=s['noncandidate_caps']
    assert [c['t'] for c in caps]==[1,3,5,7,9,11,13] and caps[0]['error']=='1/4' and caps[-1]['error']=='407521/16777216'
    assert s['conditions_audit_types']['complete_topology_flip_function_characterization']=='scope_demarcation_boundary'
    assert s['conditions_audit_types']['stochastic_repair_probability_threshold']=='true_counterexample'
    assert s['conditions_audit_types']['general_bellman_horizon_loss_theorem']=='scope_demarcation_boundary'
    assert s['conditions_audit_types']['loss_weight_sweep_verification']=='scope_demarcation_boundary'
def test_verifier_and_tamper_contract():
    r=_res(); ok,info=verifier.verify_package(r); assert ok,info
    tam=verifier.verify_tamper_set(r)
    assert tam['count']>=120 and tam['unique_count']==tam['count'] and tam['all_rejected']
    cov=tam['coverage']; cats=tam['categories']
    assert cov.get('open_frontiers',0)>=30 and cov.get('conditions',0)>=10 and cov.get('summary',0)>=20 and cov.get('visual_metadata',0)>=15 and cov.get('header',0)>=4
    assert cats.get('corrected_simulator',0)>=10 and cats.get('scope_typing',0)>=10
    assert all(t['rejected'] for t in tam['tests'])
def test_raw_tamper_and_lean_visual_contract(tmp_path,monkeypatch):
    dst=tmp_path/'data'; shutil.copytree(DATA,dst)
    rp=dst/'stage9_raw.json'; raw=json.loads(rp.read_text()); raw['stochastic_corrected']['words']=['0']
    rp.write_text(json.dumps(raw,indent=2,sort_keys=True)+'\n')
    monkeypatch.setattr(verifier,'DATA_DIR',dst)
    ok,info=verifier.verify_package(_res()); assert not ok
    assert any(e.startswith('raw_') for e in info['errors'])
    txt=(ROOT/'experiments/sustained_organization/stage1/stage2/stage3/stage4/stage5/stage6/stage7/stage8/stage9/Stage9Closure.lean').read_text()
    names=['stage9_complete_topology_invariant_characterization','stage9_ring_topology_local_characterization','stage9_ring_local_parity_invariance','stage9_separator_invariant_witness','stage9_infinite_family_witness','stage9_ring_rule6_semantics_witness','stage9_corrected_multisymbol_word10_distribution','stage9_corrected_threshold_and_repair_costs','stage9_trap_chain_harmonic_certificate','stage9_nondeterministic_product_bound','stage9_nondeterministic_n3_separating_witness','stage9_potential_path_lower_bound','stage9_potential_path_exact_optimum','stage9_zero_one_repair_witness','stage9_policy_tree_attained','stage9_policy_tree_lower_bound','stage9_arbitrary_loss_tree_optimal','stage9_conditions_audit_witness']
    for n in names: assert n in txt
    clean=re.sub(r'/-.*?-/', '', txt, flags=re.S); clean=re.sub(r'--[^\n]*','',clean)
    for tok in ['sorry','admit','native_decide','unsafe','axiom']:
        assert not re.search(r'\b'+tok+r'\b',clean)
    out=ROOT/'notes/sustained_organization/stage1/stage2/stage3/stage4/stage5/stage6/stage7/stage8/stage9/visualizations'
    assert len(list(out.glob('*.svg')))>=4
    m=json.loads(re.search(r'<metadata>(.*?)</metadata>',(out/'corrected_simulator_multisymbol.svg').read_text()).group(1))
    assert m['corrected_word10']['tv_corrected']=='1/2' and m['corrected_policy_missing_action_costs']['partial_to_full']['min_repairs']==2
