import json,re,shutil,sys,subprocess
from pathlib import Path
ROOT=next(p for p in Path(__file__).resolve().parents if (p/'.git').exists()); sys.path.insert(0,str(ROOT))
from experiments.necessary_causal_geometry.stage3 import verifier
DATA=Path(__file__).resolve().parent/'data'
def _res(): return json.loads((DATA/'results.json').read_text())
def test_symbolic_stochastic_nondet_contract():
    r=_res(); s=r['summary']; wa=r['open_frontiers']['world_analysis']; st=r['open_frontiers']['stochastic_birthdeath']; nd=r['open_frontiers']['nondeterministic_repair']
    assert s['condition_count']==10 and s['condition_status_counts']=={'counterexample':3,'open':1,'theorem':6}
    assert s['world_count']==42 and s['world_sizes']==[3,4,5,6] and s['all_formula_matches'] is True and s['formula_check_count']==42
    assert s['dead_shortcut_gaps']==[1,2,3,4]
    assert s['parameter_variant_count']==12 and s['parameter_sweep_count']==1680 and s['all_n_and_s_conditions_match'] is True and s['parameter_sweep_all_match'] is True and s['all_valid_class_members_not_detected'] is True and s['public_observation_schema'] is True
    assert wa['dead_shortcut_chain_n4']['all_equal'] is False and wa['copy_chain_full_n4']['all_equal'] is True and wa['guarded_slice_chain_n4']['all_equal'] is False
    # dead shortcut n5 pair witness
    m=[x for x in wa['dead_shortcut_chain_n5']['mismatch_pairs'] if x['pair']==[0,4]][0]
    assert m['supplied']==1 and m['operational']==4 and m['dependency']==4 and m['op_witness']==['1','2','3','4']
    assert len(st)==13 and all(x['formula_matches_exact'] for x in st)
    assert {x['id']:x['h1'] for x in st}['bd_m2_r1/2_q1/4']=='6/7' and {x['id']:x['h1'] for x in st}['bd_m1_r1/3_q1/3']=='1/2'
    assert len(nd)==18 and s['nondet_guaranteed_count']==6 and {x['id']:x['guaranteed_eventual_repair'] for x in nd}['nd_m1_nodamage'] is True and {x['id']:x['guaranteed_eventual_repair'] for x in nd}['nd_m1_both'] is False
def test_continuous_blinded_contract():
    r=_res(); s=r['summary']; ic=s['blinded_in_class']; hf=s['blinded_heldout_family']; cal=s['calibration_table']
    assert ic=={'abstained_cells':21,'behavioral_membership_certified_cases':10,'cases':10,'continuum_version_spaces':7,'correct_cells':19,'predicted_cells':19,'singleton_version_spaces':3,'total_cells':40,'unique_hitting_predictions':10,'wrong_cells':0}
    assert hf=={'abstained_cells':16,'cases':4,'correct_cells':0,'out_of_class_detected_cases':4,'predicted_cells':0,'total_cells':16,'undetected_out_of_class_confident_cases':0,'wrong_cells':0}
    assert cal=={'false_positive_in_class':0,'heldout_detected':4,'heldout_exact_membership_false':0,'heldout_valid_support_detected':2,'in_class_certified':10,'in_class_matched':10}
    assert s['out_of_class_detection_rate']=='4/4' and s['zero_confident_wrong_heldout'] is True and s['undetected_out_of_class_confident_predictions']==0 and s['all_behaviorally_out_of_class_disclosed_or_abstained'] is True and s['heldout_behaviorally_distinct_families'] is True
    assert s['commitment']['infinite_or_continuous'] is True and s['commitment']['committed_before_heldout_generation'] is True and s['generation_log_steps']==['commit_continuous_hypothesis_class','generate_heldout_continuous_lab_cases']
    assert s['nonidentifiability_certificate']['exact_same_hitting_law_different_scale'] is True and s['nonidentifiability_certificate']['ratios']==['2','2']
    assert len(s['heldout_membership_certificates'])==4 and all(x['out_of_class_detected'] and x['confident_predictions']==0 for x in s['heldout_membership_certificates']) and sum(1 for x in s['heldout_membership_certificates'] if x.get('support_edges_valid_bd') is True and x['out_of_class_detected'])==2
def test_verifier_and_tamper_contract():
    r=_res(); ok,info=verifier.verify_package(r); assert ok,info
    tam=verifier.verify_tamper_set(r)
    assert tam['count']>=180 and tam['unique_count']==tam['count'] and tam['all_rejected']
    cov=tam['coverage']; cats=tam['categories']
    assert cov.get('open_frontiers',0)>=50 and cov.get('conditions',0)>=15 and cov.get('summary',0)>=25 and cov.get('visual_metadata',0)>=15 and cov.get('header',0)>=4
    assert cats.get('all_n_formula',0)>=20 and cats.get('stochastic',0)>=4 and cats.get('nondet',0)>=4 and cats.get('blinded_lab',0)>=15 and cats.get('commitment',0)>=3 and cats.get('errata',0)>=2
    assert all(t['rejected'] for t in tam['tests'])
def test_raw_tamper_lean_visual_contract(tmp_path,monkeypatch):
    dst=tmp_path/'data'; shutil.copytree(DATA,dst)
    rp=dst/'raw.json'; raw=json.loads(rp.read_text()); raw['symbolic_formulas']['copy_chain_full']='tamper'; rp.write_text(json.dumps(raw,indent=2,sort_keys=True)+'\n')
    monkeypatch.setattr(verifier,'DATA_DIR',dst)
    ok,info=verifier.verify_package(_res()); assert not ok
    txt=(ROOT/'experiments/necessary_causal_geometry/stage3/NecessaryCausalGeometryStage3.lean').read_text()
    for n in ['op_distance_lower_bound','supplied_graph_quantitative_gap','no_dep_path_no_operational_access','unbounded_class_nonrecoverability','operational_accessible_role_invariant']: assert n in txt
    clean=re.sub(r'/-.*?-/', '', txt, flags=re.S); clean=re.sub(r'--[^\n]*','',clean)
    for tok in ['sorry','admit','native_decide','unsafe','axiom']:
        assert not re.search(r'\b'+tok+r'\b',clean)
    out=ROOT/'notes/necessary_causal_geometry/stage3/visualizations'
    assert len(list(out.glob('*.svg')))>=3
    m=json.loads(re.search(r'<metadata>(.*?)</metadata>',(out/'continuous_blinded_coverage.svg').read_text()).group(1).replace('&gt;','>').replace('&lt;','<').replace('&amp;','&'))
    assert m['calibration_table']['heldout_detected']==4 and m['calibration_table']['in_class_matched']==10 and m['zero_confident_wrong_heldout'] is True
def test_claims_and_preservation_contract():
    import csv
    rows=list(csv.DictReader(open(ROOT/'notes/necessary_causal_geometry/stage3/claims.tsv'),delimiter='\t'))
    assert len(rows)==10 and [r['id'] for r in rows]==[f'NRG3-{i:02d}' for i in range(1,11)]
    for col in ['condition_id','minimal_satisfying_witness','minimal_failing_witness','witness_minimality','status','claim']:
        assert col in rows[0]
    res=json.loads((Path(__file__).resolve().parent/'data/results.json').read_text()); cmap={c['id']:c for c in res['conditions']}
    for r in rows:
        c=cmap[r['condition_id']]
        assert json.loads(r['minimal_satisfying_witness'])==c['minimal_satisfying_witness']
        assert json.loads(r['minimal_failing_witness'])==c['minimal_failing_witness']
        assert r['status']==c['status'] and r['witness_minimality']==c['witness_minimality']
    # frozen Stage1/2 manifests and root claims bytes preserved
    for p in ['experiments/necessary_causal_geometry/stage1/manifest.json','experiments/necessary_causal_geometry/stage2/manifest.json','claims.tsv']:
        assert subprocess.run(['git','show','89ac7ec5:'+p],cwd=str(ROOT),capture_output=True).stdout==(ROOT/p).read_bytes()
    liv=(ROOT/'manuscript_necessary_causal_geometry.md').read_text()+(ROOT/'NECESSARY_CAUSAL_GEOMETRY_PROGRAM.md').read_text()
    assert 'Stage-3' in liv and '259' in liv
