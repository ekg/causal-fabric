import hashlib,json,re,shutil,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[9]; sys.path.insert(0,str(ROOT))
from experiments.sustained_organization.stage1.stage2.stage3.stage4.stage5.stage6.stage7 import verifier
DATA=Path(__file__).resolve().parent/'data'
def _res(): return json.loads((DATA/'results.json').read_text())
def test_rule_async_threshold_contract():
    r=_res(); s=r['summary']; g=r['general_resolution']
    assert s['condition_count']==24 and s['condition_status_counts']=={'counterexample':8,'open':2,'theorem':14}
    assert all(c.get('minimal_satisfying_witness') is not None and c.get('minimal_failing_witness') is not None for c in r['conditions'])
    assert s['restoring_all_finite_k_masks']==[0,1,2,4] and s['nonempty_restoring_finite_k_masks']==[1,2,4]
    assert s['bad_rule_minimal_k']=={'3':2,'4':2,'5':4,'6':5,'7':6}
    assert s['composition_closed_mask_count']==42 and s['composition_closed_general_restore_masks']==[1,2,4]
    assert s['async_n3_total']==343 and s['async_n3_realizable']==163 and s['async_n3_nonrealizable']==180
    assert s['async_c3_bipartite'] is False and s['async_k23_common_neighbors']==3 and s['async_embeddings_ok'] is True
    assert s['threshold_total_checked']==1353 and s['threshold_two_state_checked']==324 and s['threshold_three_state_checked']==1029
    assert s['threshold_formula_all_ok'] is True and s['threshold_separation_hits']==['2/3','1/3'] and s['rational_normalization_ok'] is True
    assert g['rule_general_k']['restoring_all_finite_k_masks']==[0,1,2,4]
def test_strategy_partial_contract():
    r=_res(); s=r['summary']; st=r['strategy_resolution']; pc=r['general_resolution']['partial_control']
    assert s['large_horizon_frontier_sizes']['all']['variant']['4']==8 and s['large_horizon_frontier_sizes']['parity']['variant']['4']==5
    assert s['large_horizon_minimax']=={'all':{'base':1,'variant':2},'parity':{'base':1,'variant':None}}
    assert s['large_horizon_cert_gaps']=={'all':{'base':0,'variant':0},'parity':{'base':0,'variant':0}}
    assert s['full_trace_final_blind_all_final_output_scalar']=='5' and s['full_trace_final_blind_all_full_trace_scalar']=='7/2'
    assert s['full_trace_final_blind_all_full_trace_error']=='1/4' and s['full_trace_full56_all_final_scalar']=='7/2'
    assert s['full_trace_distinguishing_counts']=={'all':4,'parity':0} and s['final_output_distinguishing_counts']=={'all':2,'parity':0}
    assert s['full_trace_restricted_full_trace_diff']==['10000','10001'] and s['full_trace_restricted_final_equal'] is True
    assert s['full_trace_max_bit_hamming']==1 and s['full_trace_bayes_min_budget']==19
    assert s['product_bound_pairs']==4096 and s['product_bound_violations']==0 and s['product_bound_max_observed_len']==2
    assert s['repair_cases_checked']==768 and s['repair_mismatches']==0
    assert s['asym_gadget_identical_forever'] is True and s['asym_gadget_full_dist_word']=='11' and s['asym_gadget_enabled_dist_word']=='011' and s['asym_gadget_min_repairs']==1
    assert pc['asymmetric_gadget']['asym_all_words_up_to_4_equal'] is True
def test_verifier_and_tamper_contract():
    r=_res(); ok,info=verifier.verify_package(r); assert ok,info
    tam=verifier.verify_tamper_set(r)
    assert tam['count']>=90 and tam['unique_count']==tam['count'] and tam['all_rejected']
    assert all(t['rejected'] for t in tam['tests'])
def test_verifier_rejects_raw_tampering(tmp_path,monkeypatch):
    dst=tmp_path/'data'; shutil.copytree(DATA,dst)
    sp=dst/'stage7_strategy_raw.json'; raw=json.loads(sp.read_text())
    cid=next(iter(raw['machines'])); raw['machines'][cid]['n_states']=99
    sp.write_text(json.dumps(raw,indent=2,sort_keys=True)+'\n')
    gp=dst/'stage7_general_raw.json'; graw=json.loads(gp.read_text()); graw['rule_k_values']=[2,3]
    gp.write_text(json.dumps(graw,indent=2,sort_keys=True)+'\n')
    monkeypatch.setattr(verifier,'DATA_DIR',dst)
    ok,info=verifier.verify_package(_res()); assert not ok
    assert any(e.startswith('raw_') for e in info['errors'])
def test_lean_and_visual_contract():
    txt=(ROOT/'experiments/sustained_organization/stage1/stage2/stage3/stage4/stage5/stage6/stage7/Stage7GeneralResolution.lean').read_text()
    for n in ['const0_profile','const1_profile','id_profile','hit_miss_complement','stage7_bounded_rule_counterexamples','stage7_async_witness_checks','stage7_hitting_threshold_exact_witness','stage7_asymmetric_gadget_witness','stage7_const_identity_general_k_restoration','stage7_rule_library_general_k_resolution']:
        assert n in txt
    clean=re.sub(r'/-.*?-/', '', txt, flags=re.S); clean=re.sub(r'--[^\n]*','',clean)
    for tok in ['sorry','admit','native_decide','unsafe','axiom']:
        assert not re.search(r'\b'+tok+r'\b',clean)
    out=ROOT/'notes/sustained_organization/stage1/stage2/stage3/stage4/stage5/stage6/stage7/visualizations'
    assert len(list(out.glob('*.svg')))>=4
    m=json.loads(re.search(r'<metadata>(.*?)</metadata>',(out/'rule_general_k.svg').read_text()).group(1))
    assert m['restoring_all_finite_k_masks']==[0,1,2,4] and m['bad_rule_minimal_k']=={'3':2,'4':2,'5':4,'6':5,'7':6}
    m4=json.loads(re.search(r'<metadata>(.*?)</metadata>',(out/'full_trace_strategy_frontiers.svg').read_text()).group(1))
    assert m4['full_trace_final_blind_all_full_trace_scalar']=='7/2' and m4['full_trace_bayes_min_budget']==19
