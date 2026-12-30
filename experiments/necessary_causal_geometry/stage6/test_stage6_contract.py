import csv,json,re,shutil,subprocess,sys
from pathlib import Path
ROOT=next(p for p in Path(__file__).resolve().parents if (p/'.git').exists()); sys.path.insert(0,str(ROOT))
from experiments.necessary_causal_geometry.stage6 import verifier
DATA=Path(__file__).resolve().parent/'data'
def _res(): return json.loads((DATA/'results.json').read_text())
def test_structural_criterion_and_sweep():
    r=_res(); s=r['summary']; st=r['open_frontiers']['structural']; bc=s['boundary_counterexamples']
    assert s['structural_world_count']==60 and s['fragment_world_count']==16 and s['outside_fragment_world_count']==44
    assert s['fragment_criterion_exact_all'] is True and s['nonbroadcast_cone_holds_all'] is True
    assert s['control_centralized_count']==16 and s['small_n_count']==13 and s['broadcast_world_count']==10 and s['minimal_failure_witness_count']==92
    assert bc['broadcast_shortcut']['d_dep']==2 and bc['broadcast_shortcut']['d_op']==1 and bc['broadcast_shortcut']['witness']==['B'] and bc['broadcast_shortcut']['in_fragment'] is False
    assert bc['gate_conflict_delay']['d_dep']==3 and bc['gate_conflict_delay']['d_op']==4 and bc['gate_conflict_delay']['witness']==['1','2','3','3'] and bc['gate_conflict_delay']['in_fragment'] is False
    assert bc['outside_fragment_tight']['d_dep']==2 and bc['outside_fragment_tight']['d_op']==2 and bc['outside_fragment_tight']['in_fragment'] is False and bc['outside_fragment_tight']['witness']==['0','2']
    # all fragment worlds criterion exact; all nonbroadcast cone
    for c in st['criteria']:
        if c['in_fragment']: assert c['fragment_criterion_exact'] is True
        if c['nonbroadcast']: assert c['cone_bound_holds'] is True
def test_adversarial_calibration_regimes():
    r=_res(); s=r['summary']; adv=r['open_frontiers']['adversarial_calibration']; m=adv['summary']
    assert s['signed_in_class']=={'abstained_cells':17,'behavioral_membership_certified_cases':5,'cases':6,'continuum_version_spaces':3,'correct_cells':13,'predicted_cells':13,'rejected_uncertified_cases':1,'singleton_version_spaces':2,'total_cells':30,'wrong_cells':0}
    assert s['signed_heldout']=={'abstained_cells':45,'cases':9,'correct_cells':0,'out_of_class_detected_cases':9,'predicted_cells':0,'total_cells':45,'undetected_out_of_class_confident_cases':0,'wrong_cells':0}
    assert s['signed_zero_wrong'] is True and s['signed_zero_undetected'] is True
    assert s['naive_heldout']=={'abstained_cells':10,'cases':5,'correct_cells':11,'out_of_class_detected_cases':2,'predicted_cells':15,'total_cells':25,'undetected_out_of_class_confident_cases':3,'wrong_cells':4}
    assert s['naive_wrong_total']==4 and s['naive_zero_wrong'] is False and s['naive_undetected'] is False
    assert s['abstain_heldout']=={'abstained_cells':25,'cases':5,'correct_cells':0,'out_of_class_detected_cases':0,'predicted_cells':0,'total_cells':25,'undetected_out_of_class_confident_cases':0,'wrong_cells':0}
    assert s['abstain_zero_wrong'] is True and s['abstain_zero_undetected_confident'] is True
    pairs=s['impossibility_pairs']; assert len(pairs)==2 and all(p['same_public_observation'] and p['same_supplied_certificate'] and 'leave_probability_state2' in p['differing_queries'] for p in pairs)
    assert len(s['trust_assumptions'])==3
    assert len(adv['regimes']['naive_content_only']['cases'])==5 and len(adv['raw']['adversarial_cases'])==6
def test_verifier_tamper_lean_visual_contract():
    r=_res(); ok,info=verifier.verify_package(r); assert ok,info
    tam=verifier.verify_tamper_set(r)
    assert tam['count']>=450 and tam['unique_count']==tam['count'] and tam['all_rejected']
    cov=tam['coverage']; cats=tam['categories']
    assert cov['header']>=4 and cov['open_frontiers']>=200 and cov['conditions']>=20 and cov['summary']>=40 and cov['visual_metadata']>=2
    assert cats['structural']>=100 and cats['criterion']>=5 and cats['boundary']>=15 and cats['centralized_small_n']>=2 and cats['adversarial']>=80 and cats['forged']>=20 and cats['withheld']>=10 and cats['signed']>=20 and cats['naive_abstain']>=20 and cats['disposition']>=5 and cats['physical']>=2 and cats['errata']>=1 and cats['lean']>=2
    txt=(ROOT/'experiments/necessary_causal_geometry/stage6/NecessaryCausalGeometryStage6.lean').read_text()
    for n in ['criterion_exact_fragment','fragment_edge_count_bound','pair_state_search_space_bound','untrusted_certificate_impossibility','untrusted_certificate_requires_abstention','authenticated_certificate_regime_soundness','authenticated_out_of_class_rejected','multi_input_not_fragment']: assert n in txt
    clean=re.sub(r'/-.*?-/', '', txt, flags=re.S); clean=re.sub(r'--[^\n]*','',clean)
    for tok in ['sorry','admit','native_decide','unsafe','axiom']:
        assert not re.search(r'\b'+tok+r'\b',clean)
    out=ROOT/'notes/necessary_causal_geometry/stage6/visualizations'; assert len(list(out.glob('*.svg')))>=3
def test_claims_preservation_dispositions_discoveries():
    rows=list(csv.DictReader(open(ROOT/'notes/necessary_causal_geometry/stage6/claims.tsv'),delimiter='\t'))
    assert len(rows)==6 and [r['id'] for r in rows]==[f'NRG6-{i:02d}' for i in range(1,7)]
    res=_res(); cmap={c['id']:c for c in res['conditions']}
    for r in rows:
        c=cmap[r['condition_id']]
        assert json.loads(r['minimal_satisfying_witness'])==c['minimal_satisfying_witness']
        assert json.loads(r['minimal_failing_witness'])==c['minimal_failing_witness']
        assert r['status']==c['status'] and r['witness_minimality']==c['witness_minimality']
    for p in ['experiments/necessary_causal_geometry/stage1/manifest.json','experiments/necessary_causal_geometry/stage2/manifest.json','experiments/necessary_causal_geometry/stage3/manifest.json','experiments/necessary_causal_geometry/stage4/manifest.json','experiments/necessary_causal_geometry/stage5/manifest.json','claims.tsv']:
        assert subprocess.run(['git','show','013d7984:'+p],cwd=str(ROOT),capture_output=True).stdout==(ROOT/p).read_bytes()
    liv=(ROOT/'manuscript_necessary_causal_geometry.md').read_text()+(ROOT/'NECESSARY_CAUSAL_GEOMETRY_PROGRAM.md').read_text()
    assert 'Stage-6' in liv and '560' in liv
    disc=(ROOT/'.pi/dialectic/runs/d-20261230T115933-f4a8f192/discoveries/stage-6.md').read_text()
    for h in ['## Findings','## Surprises','## Open questions']: assert h in disc
    dt=(ROOT/'notes/necessary_causal_geometry/stage6/dispositions.md').read_text().lower()
    for k in ['closed-form structural','unfaithful certificates','physical/quantum/gravity','stage1-5 artifacts']: assert k in dt
    assert res['summary']['physical_lifts_status']=='UNCLAIMED_PRESERVED_STAGE5_SCOPE'
    assert (ROOT/'experiments/necessary_causal_geometry/stage6/evidence_record.md').exists() and (ROOT/'experiments/necessary_causal_geometry/stage6/dispositions.md').exists()

def test_boundary_witnesses_and_lean_theorem_contract():
    r=_res(); s=r['summary']; bc=s['boundary_counterexamples']
    assert bc['broadcast_shortcut']['fragment_reasons']==['nonlocal_event:broadcast_copy']
    assert bc['gate_conflict_delay']['fragment_reasons']==['multi_external_dependency:2:[1, 3]','self_dependency:3']
    assert bc['outside_fragment_tight']['fragment_reasons']==['multi_external_dependency:0:[1, 2]']
    for k in ['broadcast_shortcut','gate_conflict_delay','outside_fragment_tight']:
        assert bc[k]['witness_minimal'] is True and bc[k]['in_fragment'] is False
    for n in ['criterion_exact_fragment','fragment_edge_count_bound','pair_state_search_space_bound','untrusted_certificate_impossibility','untrusted_certificate_requires_abstention','authenticated_certificate_regime_soundness','authenticated_out_of_class_rejected','multi_input_not_fragment']:
        assert n in s['lean_theorem_checks']
    assert s['search_space_bound']['field'].find('2^(2n)')>=0
