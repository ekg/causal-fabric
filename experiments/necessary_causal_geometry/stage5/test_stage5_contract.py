import csv,json,re,shutil,subprocess,sys
from pathlib import Path
ROOT=next(p for p in Path(__file__).resolve().parents if (p/'.git').exists()); sys.path.insert(0,str(ROOT))
from experiments.necessary_causal_geometry.stage5 import verifier
DATA=Path(__file__).resolve().parent/'data'
def _res(): return json.loads((DATA/'results.json').read_text())
def test_exact_operator_and_conflict_family():
    r=_res(); s=r['summary']; g=r['open_frontiers']['general']
    assert s['general_world_count']==35 and s['conflict_world_count']==3 and s['parameter_sweep_count']==32
    assert s['conflict_reproduced'] is True and s['all_cone_bounds_hold'] is True and s['all_graph_exact'] is True
    assert len(s['operators_parameters'] if 'operators_parameters' in s else s['operator_parameters'])==13
    for c in g['conflict_facts']:
        assert c['n'] in (4,5,6) and c['d_supplied']==3 and c['d_dependency']==3 and c['d_operational']==4 and c['d_graph']==4
        assert c['status']=='delayed' and c['witness']==['1','2','3','3'] and c['cone_lower_bound_holds'] and c['graph_abstraction_exact']
    assert s['broadcast_world_count']==8 and len(s['broadcast_shortcut_worlds'])==8
    # pair records/status/minimal witness in sweep present
    w=g['parameter_sweep'][0]; assert all('pair_safety_status' in p and 'minimal_witness' in p for p in w['pair_records'])
def test_structural_abstraction_and_lean_names():
    r=_res(); s=r['summary']; g=r['open_frontiers']['general']
    assert s['structural_abstraction_name']=='toggle_gate_reachability_graph'
    assert 'all admissible finite local Boolean networks' in s['structural_abstraction_exact_class']
    assert all(w['graph_abstraction_exact'] for w in g['conflict_networks'])
    assert all(x['graph_abstraction_exact'] for x in g['parameter_sweep_summary'])
    for n in ['toggle_gate_reachability_exact','toggle_gate_reachability_sound_and_complete','certificate_calibration_soundness','certificate_out_of_class_rejected']:
        assert n in s['lean_theorem_checks']
def test_certificate_calibration_broader():
    r=_res(); s=r['summary']; c=r['open_frontiers']['calibration']; m=c['metrics']
    ic=s['calibration_in_class']; hf=s['calibration_heldout']; cal=s['calibration_table']
    assert ic=={'abstained_cells':12,'behavioral_membership_certified_cases':5,'cases':5,'continuum_version_spaces':3,'correct_cells':13,'predicted_cells':13,'singleton_version_spaces':2,'total_cells':25,'wrong_cells':0}
    assert hf=={'abstained_cells':20,'cases':4,'correct_cells':0,'out_of_class_detected_cases':4,'predicted_cells':0,'total_cells':20,'undetected_out_of_class_confident_cases':0,'wrong_cells':0}
    assert cal=={'false_positive_in_class':0,'heldout_detected':4,'heldout_exact_membership_false':0,'heldout_valid_support_detected':4,'in_class_certified':5,'in_class_matched':5}
    assert s['out_of_class_detection_rate']=='4/4' and s['zero_confident_wrong_heldout_predictions'] is True and s['undetected_out_of_class_confident_predictions']==0 and s['all_behaviorally_out_of_class_disclosed_or_abstained'] is True
    assert s['all_membership_probes_certified'] is True and s['heldout_behaviorally_distinct_families'] is True
    cert=s['nonidentifiability_certificate']
    assert cert['public_observations_equal'] and cert['certificates_equal'] and cert['hitting_truth_equal'] and cert['exact_same_public_and_certificate_different_scale'] and cert['leave_truth_differ']==['3/4','1/2']
    nonobs=s['not_observation_sound_evidence']
    assert len(nonobs)==2 and all(x['public_observations_equal'] is True and x['heldout_out_of_class_detected'] is True and x['reason']=='scale_profile_prior_mismatch' for x in nonobs)
    reasons={x['case']:x['reason'] for x in s['heldout_membership_certificates']}
    assert reasons['ho_scale_valid_support_wrong_scale']=='scale_profile_prior_mismatch'
    assert reasons['ho_scale_valid_support_wrong_weights']=='conditional_weights_prior_mismatch'
    assert reasons['ho_reset_valid_support_wrong_scale']=='scale_profile_prior_mismatch'
    assert reasons['ho_reset_valid_support_wrong_weights']=='conditional_weights_prior_mismatch'
    assert s['certificate_calibration_theorem']['verified'] is True
    assert len(c['cases'])==9
def test_verifier_tamper_lean_visual_contract():
    r=_res(); ok,info=verifier.verify_package(r); assert ok,info
    tam=verifier.verify_tamper_set(r)
    assert tam['count']>=300 and tam['unique_count']==tam['count'] and tam['all_rejected']
    cov=tam['coverage']; cats=tam['categories']
    assert cov['header']>=4 and cov['open_frontiers']>=100 and cov['conditions']>=20 and cov['summary']>=30 and cov['visual_metadata']>=2
    assert cats['general_exact']>=80 and cats['conflict']>=50 and cats['calibration']>=50 and cats['graph_abstraction']>=20 and cats['valid_support']>=20 and cats['certificate']>=10 and cats['disposition']>=5 and cats['physical']>=2 and cats['errata']>=1 and cats['lean']>=1
    txt=(ROOT/'experiments/necessary_causal_geometry/stage5/NecessaryCausalGeometryStage5.lean').read_text()
    for n in ['toggle_gate_reachability_exact','toggle_gate_reachability_sound_and_complete','certificate_calibration_soundness','certificate_out_of_class_rejected']: assert n in txt
    clean=re.sub(r'/-.*?-/', '', txt, flags=re.S); clean=re.sub(r'--[^\n]*','',clean)
    for tok in ['sorry','admit','native_decide','unsafe','axiom']:
        assert not re.search(r'\b'+tok+r'\b',clean)
    out=ROOT/'notes/necessary_causal_geometry/stage5/visualizations'; assert len(list(out.glob('*.svg')))>=3
def test_claims_preservation_dispositions_discoveries():
    rows=list(csv.DictReader(open(ROOT/'notes/necessary_causal_geometry/stage5/claims.tsv'),delimiter='\t'))
    assert len(rows)==5 and [r['id'] for r in rows]==[f'NRG5-{i:02d}' for i in range(1,6)]
    res=_res(); cmap={c['id']:c for c in res['conditions']}
    for r in rows:
        c=cmap[r['condition_id']]
        assert json.loads(r['minimal_satisfying_witness'])==c['minimal_satisfying_witness']
        assert json.loads(r['minimal_failing_witness'])==c['minimal_failing_witness']
        assert r['status']==c['status'] and r['witness_minimality']==c['witness_minimality']
    for p in ['experiments/necessary_causal_geometry/stage1/manifest.json','experiments/necessary_causal_geometry/stage2/manifest.json','experiments/necessary_causal_geometry/stage3/manifest.json','experiments/necessary_causal_geometry/stage4/manifest.json','claims.tsv']:
        assert subprocess.run(['git','show','6e810963:'+p],cwd=str(ROOT),capture_output=True).stdout==(ROOT/p).read_bytes()
    liv=(ROOT/'manuscript_necessary_causal_geometry.md').read_text()+(ROOT/'NECESSARY_CAUSAL_GEOMETRY_PROGRAM.md').read_text()
    assert 'Stage-5' in liv and '340' in liv
    disc=(ROOT/'.pi/dialectic/runs/d-20261230T115933-f4a8f192/discoveries/stage-5.md').read_text()
    for h in ['## Findings','## Surprises','## Open questions']: assert h in disc
    disp=(ROOT/'notes/necessary_causal_geometry/stage5/dispositions.md').read_text().lower()
    for k in ['general operational reachability','calibration beyond observation-sound','physical/quantum/gravity','closed-form structural']: assert k in disp
    assert res['summary']['physical_lifts_status']=='UNCLAIMED_PRESERVED_STAGE4_SCOPE'
