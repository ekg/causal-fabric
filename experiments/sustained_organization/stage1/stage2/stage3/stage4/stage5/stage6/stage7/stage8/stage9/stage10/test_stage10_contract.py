import json,re,shutil,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[12]; sys.path.insert(0,str(ROOT))
from experiments.sustained_organization.stage1.stage2.stage3.stage4.stage5.stage6.stage7.stage8.stage9.stage10 import verifier
DATA=Path(__file__).resolve().parent/'data'
def _res(): return json.loads((DATA/'results.json').read_text())
def test_cap_and_pareto_contract():
    r=_res(); s=r['summary']; of=r['open_frontiers']
    assert s['condition_count']==10 and s['condition_status_counts']=={'counterexample':2,'open':1,'theorem':7}
    assert s['cap_identity_checked_m0_30'] is True and s['cap_strictly_decreasing_m0_30'] is True
    assert s['cap_t13_error']=='407521/16777216'
    assert [x['error'] for x in s['cap_display_t_values']]==['1/4','5/32','53/512','289/4096','6413/131072','35995/1048576','407521/16777216']
    assert s['pareto_growth_m']==[1,2,3,4,5,6] and s['pareto_growth_frontier_sizes']==[3,4,5,6,7,8]
    assert s['pareto_growth_all_prefix_nondominated'] is True
    assert all(x['all_prefix_nondominated'] for x in of['pareto_growth']['rows'])
    assert all(len(row['prefix_points'])==row['frontier_size_lower_bound'] for row in of['pareto_growth']['rows'])
    assert all(c.get('minimal_satisfying_witness') is not None and c.get('minimal_failing_witness') is not None for c in r['conditions'])
def test_controlled_and_ring_k2_contract():
    r=_res(); s=r['summary']; of=r['open_frontiers']
    assert s['controlled_baseline_max']=='1/3' and s['controlled_repair_state1_max']=='1'
    assert s['controlled_threshold']=='2/3' and s['controlled_threshold_separates'] is True and s['controlled_policy_count']==7
    assert s['controlled_closed_trap_counts']=={'baseline':1,'repair_control':1,'repair_state1':1}
    mt=s['minimal_trap2']
    assert mt['naive_determinant']=='0' and mt['naive_singular'] is True and mt['h']=={'0':'0','1':'1'} and mt['harmonic_exact'] is True
    assert s['ring_k2_relation_count']==78 and s['ring_k2_all_local_invariant_allowed'] is True
    bw=s['ring_k2_boundary_witness']
    assert bw=={'actual_rows':[1,3,5,10],'degenerate_modxor_rows':[1,3,5,6],'differ':True,'rules':[6,0],'schedule':[1,1]}
    assert s['audit_refinement_summary']=={'all_typed':True,'condition_count':30,'type_counts':{'complementary_claim_counterexample':4,'scope_demarcation_boundary':16,'true_counterexample':10},'typed_count':30,'untyped_count':0}
    assert all(v.get('verified') is True for v in s['audit_minimality_checks'].values())
    assert s['audit_minimality_checks']['greedy_3state']['smaller_checked']['2']['objects_checked']==256 and s['audit_minimality_checks']['greedy_3state']['smaller_checked']['2']['counterexamples_found']==0
def test_nondeterministic_and_audit_contract():
    r=_res(); s=r['summary']; of=r['open_frontiers']
    assert s['nondet_n2']['machines']==324 and s['nondet_n2']['pairs']==52326 and s['nondet_n2']['max_shortest_distinguishing_length']==2
    d=s['nondet_n3_dfa']
    assert d['machines_total']==5832 and d['symmetry_reps']==996 and d['pair_cases_checked']==496506 and d['max_shortest_length']==4 and d['max_witness']['word']==[1,1,1,1]
    assert s['nondet_n3_subset_pair_cases']=={'count':64,'nonempty_pairs':49}
    nf=s['nondet_n3_nfa_witness']
    assert nf['shortest_length']==7 and nf['word']==[0,0,0,0,0,1,0] and nf['all_shorter_words_equal'] is True
    assert nf['trace_masks_A']==[1,1,3,3,3,3,1,1] and nf['trace_masks_B']==[1,1,3,3,3,3,1,3]
    assert s['nondet_bounds_n3']==[7,7]
    ex=s['nondet_n3_exhaustive_summary']
    assert ex=={'machines_total':941192,'transition_systems':117649,'behavior_equivalence_classes':32850,'depth6_signature_groups':32838,'depth6_split_groups':12,'class_pairs_checked_at_depth6':12,'class_pair_distance_histogram':{'7':12},'depth7_signature_groups':32850,'depth7_split_groups':0,'all_distinct_class_pairs_separated_by_depth7':True,'max_shortest_length':7,'max_witness_pair_count':12}
    exfull=of['nondeterministic']['n3_nfa_exhaustive']
    assert exfull['machines_total']==941192 and exfull['behavior_equivalence_classes']==32850 and exfull['max_shortest_length']==7 and len(exfull['max_witness_pairs'])==12
    assert s['nondet_growth_rows']==[{'n':n,'shortest_length':n-1,'upper_bound':2**(2*n)-1,'word':[1]*(n-1)} for n in range(2,9)]
    au=s['audit_refinement_summary']; assert au['untyped_count']==0 and au['type_counts']['complementary_claim_counterexample']==4
    assert s['audit_witness_count']==30 and of['audit_refinement']['all_rows_have_witness'] is True
    assert all(r.get('witness') is not None for r in of['audit_refinement']['rows'])
    mk=s['audit_minimality_checks']
    assert mk['n3_first_separating']['smaller']['2']['max_shortest_length']==2 and mk['n3_first_separating']['witness']['length']==4
    assert mk['ring_k4_separator']['smaller']['2']['equal_relations'] is True and mk['ring_k4_separator']['smaller']['3']['equal_relations'] is True and mk['ring_k4_separator']['witness']['complete_parity_invariant_on_ring_rows'] is False
    assert mk['repeating_t1']['smaller_objects_checked']==0 and mk['repeating_t1']['witness']['t']==1
def test_verifier_and_tamper_contract():
    r=_res(); ok,info=verifier.verify_package(r); assert ok,info
    tam=verifier.verify_tamper_set(r)
    assert tam['count']>=120 and tam['unique_count']==tam['count'] and tam['all_rejected']
    cov=tam['coverage']; cats=tam['categories']
    assert cov.get('open_frontiers',0)>=30 and cov.get('conditions',0)>=10 and cov.get('summary',0)>=20 and cov.get('visual_metadata',0)>=15 and cov.get('header',0)>=4
    assert all(cats.get(k,0)>=10 for k in ('cap_pareto','ring_k2','controlled_stochastic','nondeterministic_max','audit_typing'))
    assert all(t['rejected'] for t in tam['tests'])
def test_raw_tamper_and_lean_visual_contract(tmp_path,monkeypatch):
    dst=tmp_path/'data'; shutil.copytree(DATA,dst)
    rp=dst/'stage10_raw.json'; raw=json.loads(rp.read_text()); raw['cap_error']['t_display']=[1]
    rp.write_text(json.dumps(raw,indent=2,sort_keys=True)+'\n')
    monkeypatch.setattr(verifier,'DATA_DIR',dst)
    ok,info=verifier.verify_package(_res()); assert not ok
    assert any(e.startswith('raw_') for e in info['errors'])
    txt=(ROOT/'experiments/sustained_organization/stage1/stage2/stage3/stage4/stage5/stage6/stage7/stage8/stage9/stage10/Stage10Closure.lean').read_text()
    names=['stage10_cap_error_closed_form','stage10_pareto_growth_family','stage10_ring_k2_characterization','stage10_ring_k2_boundary_obstruction','stage10_controlled_closed_trap_certificate','stage10_nondeterministic_witnesses','stage10_growth_family_bound','stage10_audit_refinement_witness','stage10_minimality_witnesses']
    for n in names: assert n in txt
    clean=re.sub(r'/-.*?-/', '', txt, flags=re.S); clean=re.sub(r'--[^\n]*','',clean)
    for tok in ['sorry','admit','native_decide','unsafe','axiom']:
        assert not re.search(r'\b'+tok+r'\b',clean)
    out=ROOT/'notes/sustained_organization/stage1/stage2/stage3/stage4/stage5/stage6/stage7/stage8/stage9/stage10/visualizations'
    assert len(list(out.glob('*.svg')))>=4
    m=json.loads(re.search(r'<metadata>(.*?)</metadata>',(out/'ring_k2_nondeterministic.svg').read_text()).group(1).replace('&gt;','>').replace('&lt;','<').replace('&amp;','&'))
    assert m['ring_k2_boundary_witness']['actual_rows']==[1,3,5,10] and m['nondet_n3_nfa_witness']['shortest_length']==7 and m['nondet_n3_exhaustive_summary']['max_shortest_length']==7 and m['nondet_bounds_n3']==[7,7]
