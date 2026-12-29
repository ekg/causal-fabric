import hashlib,json,re,shutil,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[6]
sys.path.insert(0,str(ROOT))
from experiments.sustained_organization.stage1.stage2.stage3.stage4 import verifier
DATA=Path(__file__).resolve().parent/'data'
def _res(): return json.loads((DATA/'results.json').read_text())
def test_monotonicity_and_bridge_contract():
    r=_res(); s=r['summary']; m=r['monotonicity']
    assert s['stage2_world_total']==18688 and s['stage2_class_count']==12 and r['bridge']['formula_ok'] and r['bridge']['coverage_ok']
    assert len(m['point_tables']['base'])==20 and len(m['point_tables']['bandwidth'])==13 and len(m['point_tables']['stochastic'])==2 and len(m['point_tables']['async'])==4
    assert s['base_failure_pair_counts']=={'distinction_closed':134,'static_viable':134,'periodic_viable':105,'repairable':134,'generative':134,'role_replaceability':126}
    assert s['base_restriction_status_counts']=={'necessary':6,'sufficient':0,'open':60}
    for fam in ['base','bandwidth','stochastic','async']:
        for rid,rec in m[fam]['restrictions'].items():
            for p,d in rec['properties'].items():
                assert d['status'] in ('necessary','sufficient','open')
                assert ('failure_pairs' in d and 'minimal_satisfying_witness' in d and 'minimal_failing_witness' in d)
    assert all(x in m['raw_definitions']['rule_names'] for x in ['const0','const1','self','not_self','parity','self_xor_parity','self_and_parity','self_or_parity'])
def test_adaptive4_classes_randomization_interventions_contract():
    r=_res(); s=r['summary']; ad=r['adaptive_lab']; pol=s['adaptive_policy_metrics']
    assert s['adaptive_case_count']==36 and s['adaptive_structural_class_count']>=3
    assert set(s['adaptive_n7_n8_case_ids'])=={'s4_n7_multiple_reachable','s4_n7_unique_cycle','s4_n8_multiple_unreachable','s4_n8_unique_unreachable'}
    assert s['randomized_policy_count']==2 and s['interventional_policy_count']==1
    assert s['adaptive_zero_in_class_wrong_all'] is True
    assert all(pol[p]['in_class_wrong_cells']==0 for p in pol)
    assert all(c['no_bounded_query_resolves_class'] for c in ad['nonidentifiability_pairs'])
    assert any(c['is_2_vs_3_witness'] and c['intervention_separates_machines'] for c in ad['intervention_certificates'])
    assert len(list(DATA.glob('adaptive4_*_abstention_sets.json')))==5
    assert len(list(DATA.glob('adaptive4_*_predictions.json')))==5
    assert len(list(DATA.glob('adaptive4_*_intervention_transcript.json')))==5
def test_independent_verifier_and_tamper_contract():
    r=_res(); ok,info=verifier.verify_package(r); assert ok,info
    tam=verifier.verify_tamper_set(r)
    assert tam['count']>=40 and tam['unique_count']==tam['count'] and tam['all_rejected']
    assert all(t['rejected'] for t in tam['tests'])
def test_verifier_rejects_raw_hidden_tampering_with_refreshed_manifest(tmp_path,monkeypatch):
    src=DATA; dst=tmp_path/'data'; shutil.copytree(src,dst)
    hp=dst/'adaptive4_combined_hidden.json'; hid=json.loads(hp.read_text())
    cid=next(iter(hid['cases'])); hid['cases'][cid]['structural_class']='wrong-class'
    hp.write_text(json.dumps(hid,indent=2,sort_keys=True)+'\n')
    sp=dst/'adaptive4_summary.json'; ad=json.loads(sp.read_text())
    ad['manifest']['raw_file_sha256']['adaptive4_combined_hidden.json']=hashlib.sha256(hp.read_bytes()).hexdigest()
    sp.write_text(json.dumps(ad,indent=2,sort_keys=True)+'\n')
    monkeypatch.setattr(verifier,'DATA_DIR',dst)
    ok,info=verifier.verify_package(_res())
    assert not ok
    assert any(e.startswith('hidden_derived:') for e in info['errors'])
def test_lean_bridge_and_visual_contract():
    lean=ROOT/'experiments/sustained_organization/stage1/stage2/stage3/stage4/Stage4Monotonicity.lean'
    txt=lean.read_text()
    for name in ['restriction_restoration_characterization','randomized_query_nonidentifiability','intervention_probe_separates_witness','stage4_bridge_certificate','stage2_bridge_world_total']:
        assert name in txt
    clean=re.sub(r'/-.*?-/', '', txt, flags=re.S); clean=re.sub(r'--[^\n]*','',clean)
    for tok in ['sorry','admit','native_decide','unsafe','axiom']:
        assert not re.search(r'\b'+tok+r'\b',clean)
    assert len(list((ROOT/'notes/sustained_organization/stage1/stage2/stage3/stage4/visualizations').glob('*.svg')))>=3
    bp=ROOT/'notes/sustained_organization/stage1/stage2/visualizations/boundary_table.svg'; bs=bp.read_text()
    meta=json.loads(re.search(r'<metadata>(.*?)</metadata>',bs).group(1))
    assert meta['denominator']==18688 and meta['corrected'] is True
