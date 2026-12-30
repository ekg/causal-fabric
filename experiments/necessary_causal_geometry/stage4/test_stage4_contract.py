import csv,json,re,subprocess,sys
from pathlib import Path
ROOT=next(p for p in Path(__file__).resolve().parents if (p/'.git').exists()); sys.path.insert(0,str(ROOT))
from experiments.necessary_causal_geometry.stage4 import verifier
DATA=Path(__file__).resolve().parent/'data'
def _res(): return json.loads((DATA/'results.json').read_text())
def test_general_network_boundary():
    r=_res(); s=r['summary']; g=r['open_frontiers']['general']
    assert s['general_world_count']==10 and s['positive_control_count']==7 and s['conflict_world_count']==3
    assert s['general_cone_all_hold'] is True and s['general_structural_ns_refuted'] is True
    for c in g['conflict_refutations']:
        assert c['n'] in (4,5,6) and c['supplied']==3 and c['dependency']==3 and c['operational']==4
        assert c['witness']==['1','2','3','3'] and c['supplied_eq_dep'] and c['access_all'] and c['cone_lower_bound_holds']
    # verify witness word actually distinguishes 0->3 from pair BFS in raw network
    w=[x for x in r['open_frontiers']['general']['worlds'] if x['id']=='conflict_gate_network_n4'][0]
    a=g['analysis']['conflict_gate_network_n4']; assert a['operational_dist'][0][3]==4 and a['dependency_dist'][0][3]==3
    pair=[m for m in a['mismatch_pairs'] if m['pair']==[0,3]][0]; assert pair['witness']==['1','2','3','3']
def test_generic_calibration_theorem():
    r=_res(); s=r['summary']; c=r['open_frontiers']['calibration']
    ic=s['calibration_in_class']; hf=s['calibration_heldout']; cal=s['calibration_table']
    assert ic=={'abstained_cells':12,'behavioral_membership_certified_cases':6,'cases':6,'continuum_version_spaces':4,'correct_cells':12,'predicted_cells':12,'singleton_version_spaces':2,'total_cells':24,'wrong_cells':0}
    assert hf=={'abstained_cells':16,'cases':4,'correct_cells':0,'out_of_class_detected_cases':4,'predicted_cells':0,'total_cells':16,'undetected_out_of_class_confident_cases':0,'wrong_cells':0}
    assert cal=={'false_positive_in_class':0,'heldout_detected':4,'heldout_exact_membership_false':0,'heldout_valid_support_detected':2,'in_class_certified':6,'in_class_matched':6}
    assert s['out_of_class_detection_rate']=='4/4' and s['zero_confident_wrong_heldout_predictions'] is True and s['undetected_out_of_class_confident_predictions']==0 and s['all_behaviorally_out_of_class_disclosed_or_abstained'] is True
    assert s['all_membership_probes_certified'] is True and s['heldout_behaviorally_distinct_families'] is True
    cert=s['nonidentifiability_certificate']; assert cert['public_observations_equal'] and cert['hitting_truth_equal'] and cert['exact_same_hitting_law_different_scale'] and cert['leave_truth_differ']==['3/4','1/2']
    reasons={x['kind']:x['reason'] for x in s['heldout_membership_certificates']}
    assert reasons['valid_support_profile_nonbd']=='conditional_action_profile_not_constant'
    assert reasons['valid_support_rate_nonbd']=='leave_rate_profile_not_uniform'
    assert c['metrics']['abstract_calibration_theorem']['verified'] is True
def test_physical_lift_scope():
    r=_res(); s=r['summary']; p=r['open_frontiers']['physical']
    assert s['physical_operational_pair_equal'] is True and s['physical_supplied_diff_pair'] is True
    assert s['physical_scale_same_causal_order'] is True and s['physical_scale_diff_interval'] is True
    assert s['physical_no_operational_function'] is True and s['physical_required_axioms_count']==7
    assert 'SCOPED_NOT_CLAIMED' in s['physical_disposition']
    assert p['observational_equivalence_pair']['supplied_dist_clean_0_3']==3 and p['observational_equivalence_pair']['supplied_dist_dead_0_3']==1
    assert p['metric_scale_pair']['lift_a']['interval_0_3']=='3' and p['metric_scale_pair']['lift_b']['interval_0_3']=='6'
    assert len(p['required_extra_axioms'])==7
    disp=s['dispositions']; assert disp['physical_quantum_gravity_lifts']['status']=='explicitly_scoped_unresolved'
    assert disp['general_all_parameter_geometry_beyond_templates']['status']=='partially_resolved_and_scoped'
    assert disp['general_unbounded_hypothesis_class_calibration']['status']=='resolved_with_general_theorem_and_instantiation'
def test_verifier_lean_visual_contract():
    r=_res(); ok,info=verifier.verify_package(r); assert ok,info
    tam=verifier.verify_tamper_set(r)
    assert tam['count']>=160 and tam['unique_count']==tam['count'] and tam['all_rejected']
    cov=tam['coverage']; cats=tam['categories']
    assert cov['header']>=4 and cov['open_frontiers']>=60 and cov['conditions']>=15 and cov['summary']>=20 and cov['visual_metadata']>=2
    assert cats['general_network']>=40 and cats['calibration']>=30 and cats['physical']>=10 and cats['scope']>=5 and cats['errata']>=1 and cats['lean']>=1
    txt=(ROOT/'experiments/necessary_causal_geometry/stage4/NecessaryCausalGeometryStage4.lean').read_text()
    for n in ['general_cone_bound','calibration_soundness','physical_lift_no_operational_identifiability']: assert n in txt
    clean=re.sub(r'/-.*?-/', '', txt, flags=re.S); clean=re.sub(r'--[^\n]*','',clean)
    for tok in ['sorry','admit','native_decide','unsafe','axiom']:
        assert not re.search(r'\b'+tok+r'\b',clean)
    out=ROOT/'notes/necessary_causal_geometry/stage4/visualizations'; assert len(list(out.glob('*.svg')))>=3
def test_claims_preservation_discoveries_contract():
    rows=list(csv.DictReader(open(ROOT/'notes/necessary_causal_geometry/stage4/claims.tsv'),delimiter='\t'))
    assert len(rows)==6 and [r['id'] for r in rows]==[f'NRG4-{i:02d}' for i in range(1,7)]
    for col in ['condition_id','minimal_satisfying_witness','minimal_failing_witness','witness_minimality','status','claim']: assert col in rows[0]
    res=_res(); cmap={c['id']:c for c in res['conditions']}
    for r in rows:
        c=cmap[r['condition_id']]
        assert json.loads(r['minimal_satisfying_witness'])==c['minimal_satisfying_witness']
        assert json.loads(r['minimal_failing_witness'])==c['minimal_failing_witness']
        assert r['status']==c['status'] and r['witness_minimality']==c['witness_minimality']
    for p in ['experiments/necessary_causal_geometry/stage1/manifest.json','experiments/necessary_causal_geometry/stage2/manifest.json','experiments/necessary_causal_geometry/stage3/manifest.json','claims.tsv']:
        assert subprocess.run(['git','show','ca2aa467:'+p],cwd=str(ROOT),capture_output=True).stdout==(ROOT/p).read_bytes()
    liv=(ROOT/'manuscript_necessary_causal_geometry.md').read_text()+(ROOT/'NECESSARY_CAUSAL_GEOMETRY_PROGRAM.md').read_text()
    assert 'Stage-4' in liv and '190' in liv
    disc=(ROOT/'.pi/dialectic/runs/d-20261230T115933-f4a8f192/discoveries/stage-4.md').read_text()
    for h in ['## Findings','## Surprises','## Open questions']: assert h in disc
