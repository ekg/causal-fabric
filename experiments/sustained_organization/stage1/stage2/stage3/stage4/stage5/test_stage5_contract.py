import hashlib,json,re,shutil,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[7]; sys.path.insert(0,str(ROOT))
from experiments.sustained_organization.stage1.stage2.stage3.stage4.stage5 import verifier
DATA=Path(__file__).resolve().parent/'data'
def _res(): return json.loads((DATA/'results.json').read_text())
def test_general_conditions_stochastic_async_contract():
    r=_res(); s=r['summary']; g=r['general']
    assert s['library_count']==256 and s['restoring_all_masks']==[1,2,4,64,128]
    assert s['condition_count']==25 and s['condition_status_counts']=={'counterexample':21,'open':2,'theorem':2}
    assert len(g['library']['mask_table'])==256
    assert all(c.get('minimal_satisfying_witness') is not None for c in g['conditions']) and all(c.get('minimal_failing_witness') is not None for c in g['conditions'])
    assert s['stochastic_total_kernels']==50625 and s['stochastic_support_invariance_failures']==0
    assert s['stochastic_weighted_property_counts']['role_replaceability']==99 and s['stochastic_property_difference_counts']['role_replaceability']==636 and s['stochastic_role_sensitivity_count']==636
    assert s['async_relation_total']==50625 and s['async_schedule_systems']==32128 and s['async_schedule_failure_counts']=={'distinction_closed':65,'static_viable':65,'periodic_viable':34,'repairable':65,'generative':46,'role_replaceability':56}
    assert s['full_enumeration_world_count']==18688 and s['full_enumeration_class_count']==12
    assert s['full_enumeration_property_counts']=={'distinction_closed':6442,'static_viable':13418,'periodic_viable':6650,'repairable':9690,'generative':10286,'role_replaceability':8484}
    assert 'bridge' not in r
def test_adaptive5_partial_noise_tradeoff_certificates_contract():
    r=_res(); s=r['summary']; ad=r['adaptive_lab']
    assert s['adaptive_case_count']==36 and s['adaptive_structural_class_count']==4 and s['adaptive_control_constraint_counts']=={'all_words':12,'no_11':12,'no_00':12}
    assert s['randomized_policy_count']==2 and s['noisy_policy_count']==1 and s['interventional_policy_count']==1
    assert s['adaptive_zero_in_class_wrong_all'] is True
    assert all(v['in_class_wrong_cells']==0 for v in s['adaptive_policy_metrics'].values())
    assert s['noise_ambiguous_cells']==483 and s['noise_min_budget_error_le_1_100']==19 and len(ad['noise_tradeoff']['tradeoff_by_cap'])==6
    assert 'not a full-trace guarantee' in ad['noise_tradeoff']['tradeoff_scope']
    fl=ad['noise_tradeoff']['full_trace_pair_lower_bound']
    assert fl['certified_positive_distance_pair']['max_allowed_query_hamming']==1
    assert fl['certified_zero_distance_pair']['max_allowed_query_hamming']==0
    assert fl['min_budget_error_le_1_100']==19 and len(ad['noise_tradeoff']['full_trace_pair_lower_bound_by_budget'])==30
    assert ad['multi_edge_certificate']['baseline_reachable_states']==[0,1,2]
    assert s['multi_edge_certificate_exercises_two'] is True and ad['multi_edge_certificate']['min_repairs']==2 and not ad['multi_edge_certificate']['one_repair_suffices']
    assert ad['intervention_certificates'][0]['observation_perturbation']['target_state_b_only_separates'] is False
    assert ad['intervention_certificates'][0]['observation_perturbation']['reachable_state_b_only_separates'] is True
    assert all(c['no_bounded_query_resolves_class'] for c in ad['nonidentifiability_pairs'])
    assert all(c['intervention_separates_machines'] for c in ad['intervention_certificates'])
    assert any(c['is_2_vs_3_witness'] for c in ad['intervention_certificates'])
    assert ad['partial_control_certificate']['allowed_actions_0_only']['nonidentifiable_under_partial_control']
    assert ad['partial_control_certificate']['allowed_actions_0_1']['partial_control_breaks_indistinguishability']
    assert len(list(DATA.glob('adaptive5_*_predictions.json')))==6 and len(list(DATA.glob('adaptive5_*_abstention_sets.json')))==6
def test_verifier_and_tamper_contract():
    r=_res(); ok,info=verifier.verify_package(r); assert ok,info
    tam=verifier.verify_tamper_set(r)
    assert tam['count']>=60 and tam['unique_count']==tam['count'] and tam['all_rejected']
    assert all(t['rejected'] for t in tam['tests'])
def test_verifier_rejects_raw_hidden_tampering_with_refreshed_manifest(tmp_path,monkeypatch):
    dst=tmp_path/'data'; shutil.copytree(DATA,dst)
    hp=dst/'adaptive5_combined_hidden.json'; hid=json.loads(hp.read_text())
    cid=next(iter(hid['cases'])); hid['cases'][cid]['structural_class']='wrong-class'
    hp.write_text(json.dumps(hid,indent=2,sort_keys=True)+'\n')
    sp=dst/'adaptive5_summary.json'; ad=json.loads(sp.read_text())
    ad['manifest']['raw_file_sha256']['adaptive5_combined_hidden.json']=hashlib.sha256(hp.read_bytes()).hexdigest()
    sp.write_text(json.dumps(ad,indent=2,sort_keys=True)+'\n')
    monkeypatch.setattr(verifier,'DATA_DIR',dst)
    ok,info=verifier.verify_package(_res()); assert not ok
    assert any(e.startswith('hidden_derived:') for e in info['errors'])
def test_lean_enumeration_and_visual_contract():
    txt=(ROOT/'experiments/sustained_organization/stage1/stage2/stage3/stage4/stage5/Stage5GeneralMonotonicity.lean').read_text()
    for n in ['stage5_full_enumeration','stage5_condition_refutations','stage5_support_invariance','stage5_randomized_query_nonidentifiability','stage5_intervention_separation_witness','stage5_partial_control_witness','stage5_bsc_lower_bound_min_budget']:
        assert n in txt
    clean=re.sub(r'/-.*?-/', '', txt, flags=re.S); clean=re.sub(r'--[^\n]*','',clean)
    for tok in ['sorry','admit','native_decide','unsafe','axiom']:
        assert not re.search(r'\b'+tok+r'\b',clean)
    assert len(list((ROOT/'notes/sustained_organization/stage1/stage2/stage3/stage4/stage5/visualizations').glob('*.svg')))>=3
    bp=ROOT/'notes/sustained_organization/stage1/stage2/visualizations/boundary_table.svg'; bs=bp.read_text()
    meta=json.loads(re.search(r'<metadata>(.*?)</metadata>',bs).group(1)); assert meta['denominator']==18688 and meta['corrected'] is True
