import json,re,shutil,sys
from pathlib import Path
ROOT=next(p for p in Path(__file__).resolve().parents if (p/'.git').exists()); sys.path.insert(0,str(ROOT))
from experiments.necessary_causal_geometry.stage1 import verifier
DATA=Path(__file__).resolve().parent/'data'
def _res(): return json.loads((DATA/'results.json').read_text())
def test_lab_and_controls():
    r=_res(); s=r['summary']; wa=r['open_frontiers']['world_analysis']
    assert s['world_count']==15 and s['hypothesis_world_count']==9 and s['control_world_count']==3 and s['unseen_world_count']==3
    assert s['all_worlds_operational_equals_dependency'] is True
    assert wa['h08_static_identity_c4']['persistent'] is True and wa['h08_static_identity_c4']['generative'] is False and wa['h08_static_identity_c4']['repairable'] is False
    assert wa['h09_noisy_flip_c4']['persistent'] is False and wa['h09_noisy_flip_c4']['repairable'] is True
    assert wa['h10_centralized_const_c4']['persistent'] is True and wa['h10_centralized_const_c4']['generative'] is False
    assert wa['c03_broadcast_c4']['operational_dist'][0][1]==1 and wa['c03_broadcast_c4']['role_classes']==[[0],[1,2,3]]
def test_supplied_metric_and_low_diameter():
    r=_res(); s=r['summary']; b=s['supplied_metric_baseline']
    assert b['supplied_graph_distance']==1 and b['operational_distance']==3 and b['operational_witness']==['1','2','3']
    assert b['supplied_metric_prediction_wrong'] is True
    low=s['low_diameter_mimicry']
    assert low['mimics_declared_subset'] is True and 'role_class_count' in low['differing_features'] and 'operational_distance_histogram' in low['differing_features']
    assert r['open_frontiers']['world_analysis']['h06_dead_shortcut_c4']['role_classes']==[[0],[1],[2],[3]]
    assert r['open_frontiers']['world_analysis']['h07_no_shortcut_c4']['role_classes']==[[0,1,2,3]]
def test_blinded_lab_contract():
    r=_res(); s=r['summary']; l=r['open_frontiers']['lab_evaluation']
    m=s['lab_metrics']; ic=m['in_class']; un=m['unseen_family_test']
    assert ic['cases']==9 and ic['total_cells']==6912 and ic['predicted_cells']==6606 and ic['abstained_cells']==306 and ic['correct_cells']==6606 and ic['wrong_cells']==0
    assert ic['unique_recovery_cases']==4 and ic['compatible_set_ambiguity_cases']==5 and ic['observer_abstention_cases']==0 and ic['class_prediction_withheld_cases']==5
    assert un['cases']==3 and un['total_cells']==2304 and un['wrong_cells']==123 and un['wrong_predictions_cases']==2 and un['all_abstained_cases']==1
    assert m['unique_geometry_recovery_cases']==6 and m['geometry_compatible_ambiguity_cases']==1 and m['geometry_abstention_cases']==5
    assert s['lab_leakage_all_pass'] is True and l['leakage']['allowed_heldout_query_disjoint'] is True
    c1=s['indistinguishable_pair_certificate']; assert c1['all_behavioral_queries_equal'] is True and c1['roles_differ'] is True and c1['supplied_edges_equal'] is False
    c2=s['separating_group_certificate']; assert c2['public_signature_equal'] is True and c2['heldout_differing_cells']==102 and c2['first_separating_certificate'] is not None
    assert c2['world_class']=={'h03_ring_majority_c4':'ring_local','h05_star_oneway_c4':'low_diameter_star','h10_centralized_const_c4':'centralized_control'}
def test_verifier_and_tamper_contract():
    r=_res(); ok,info=verifier.verify_package(r); assert ok,info
    tam=verifier.verify_tamper_set(r)
    assert tam['count']>=80 and tam['unique_count']==tam['count'] and tam['all_rejected']
    cov=tam['coverage']; cats=tam['categories']
    assert cov.get('open_frontiers',0)>=30 and cov.get('conditions',0)>=10 and cov.get('summary',0)>=20 and cov.get('visual_metadata',0)>=10 and cov.get('header',0)>=4
    assert all(cats.get(k,0)>=5 for k in ('causal_accessibility','supplied_metric','controls','low_diameter','blinded_lab','roles','geometry_definitions'))
def test_raw_tamper_lean_visual_contract(tmp_path,monkeypatch):
    dst=tmp_path/'data'; shutil.copytree(DATA,dst)
    # copy lab artifacts required by verifier into tmp data? verifier uses HERE/data not DATA_DIR; raw_path direct uses DATA_DIR/raw; artifacts read HERE/data/lab.
    rp=dst/'raw.json'; raw=json.loads(rp.read_text()); raw['heldout_queries']=raw['heldout_queries'][:-1]
    rp.write_text(json.dumps(raw,indent=2,sort_keys=True)+'\n')
    monkeypatch.setattr(verifier,'DATA_DIR',dst)
    ok,info=verifier.verify_package(_res()); assert not ok
    txt=(ROOT/'experiments/necessary_causal_geometry/stage1/NecessaryCausalGeometry.lean').read_text()
    for n in ['op_cone_lower_bound','observer_equiv_refl','dead_edge_operational_separation','ring_star_role_separation','finite_catalog_controls','supplied_not_recoverable']: assert n in txt
    clean=re.sub(r'/-.*?-/', '', txt, flags=re.S); clean=re.sub(r'--[^\n]*','',clean)
    for tok in ['sorry','admit','native_decide','unsafe','axiom']:
        assert not re.search(r'\b'+tok+r'\b',clean)
    out=ROOT/'notes/necessary_causal_geometry/stage1/visualizations'
    assert len(list(out.glob('*.svg')))>=3
    m=json.loads(re.search(r'<metadata>(.*?)</metadata>',(out/'blinded_lab_identifiability.svg').read_text()).group(1).replace('&gt;','>').replace('&lt;','<').replace('&amp;','&'))
    assert m['lab_metrics']['in_class']['wrong_cells']==0 and m['indistinguishable_pair_certificate']['roles_differ'] is True
