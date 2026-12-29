import hashlib,json,re,shutil,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[5]
sys.path.insert(0,str(ROOT))
from experiments.sustained_organization.stage1.stage2.stage3 import verifier
DATA=Path(__file__).resolve().parent/'data'
def _res(): return json.loads((DATA/'results.json').read_text())
def test_tradeoff_atlas_contract():
    r=_res(); a=r['atlas']; s=r['summary']
    assert s['family_worlds']==18688 and s['family_orbits']==2287 and s['resource_points']==14
    assert s['world_instances_total']==18690 and s['property_count']==6
    assert 'necessary_lower_bound' not in json.dumps(r)
    assert a['point_count']==14 and len(a['atlas'])==6
    exp={'distinction_closed':['centralized_1site_2bit','ring_k2_d1'],'static_viable':['centralized_1site_2bit','ring_k2_d1'],'periodic_viable':['ring_k2_d1'],'repairable':['centralized_1site_2bit','ring_k2_d1'],'generative':['centralized_1site_2bit','ring_k2_d1'],'role_replaceability':['ring_k2_d1']}
    for p,f in exp.items():
        x=a['atlas'][p]
        assert x['pareto_frontier']==f
        assert all(k in x['frontier_by_dimension'] for k in ['components','memory_bits','communication_degree','causal_depth','shared_organization'])
        assert x['minimal_satisfying_witness'] and x['points'][f[0]]['classification']['sufficient'] is True
        assert all('classification' in d and 'satisfying_witness' in d and 'failing_witness' in d for d in x['points'].values())
def test_adaptive_policy_and_certificate_contract():
    r=_res(); s=r['summary']; pol=r['adaptive_lab']['summary']['policies']
    assert s['all_policies_zero_in_class_wrong'] is True
    for p in pol.values(): assert p['in_class_wrong_cells']==0
    assert s['variable_cell_compatible']<s['stage2_policy_cell_compatible'] and s['variable_out_wrong']<s['stage2_policy_out_wrong']
    assert s['multistep_cell_compatible']<s['stage2_policy_cell_compatible'] and s['multistep_out_wrong']<s['stage2_policy_out_wrong']
    assert s['improved_policy_count']==2 and s['unreachable_pair_count']==4
    assert s['all_unreachable_pairs_certified'] is True
    pairs=r['adaptive_lab']['unreachable_pairs']
    assert len(pairs)==4 and all(x['no_bounded_query_resolves_class'] and x['same_full_traces_up_to_6'] for x in pairs)
    for pol_name in ['passive','stage2_len3_budget3','variable_depth_budget4','multistep_budget5']:
        assert (DATA/f'adaptive3_{pol_name}_predictions.json').exists()
        assert (DATA/f'adaptive3_{pol_name}_transcript.json').exists()
        assert (DATA/f'adaptive3_{pol_name}_budgets.json').exists()
def test_independent_verifier_and_tamper_contract():
    r=_res(); ok,info=verifier.verify_package(r)
    assert ok, info
    tam=verifier.verify_tamper_set(r)
    assert tam['count']>=40 and tam['all_rejected']
    assert all(t['rejected'] for t in tam['tests'])
def test_verifier_rejects_raw_hidden_tampering_with_refreshed_manifest(tmp_path,monkeypatch):
    src=DATA; dst=tmp_path/'data'; shutil.copytree(src,dst)
    hp=dst/'adaptive3_combined_hidden.json'; hid=json.loads(hp.read_text())
    cid=next(iter(hid['cases'])); hid['cases'][cid]['terminal_scc_count']=99
    hp.write_text(json.dumps(hid,indent=2,sort_keys=True)+'\n')
    sp=dst/'adaptive3_summary.json'; ad=json.loads(sp.read_text())
    ad['manifest']['raw_file_sha256']['adaptive3_combined_hidden.json']=hashlib.sha256(hp.read_bytes()).hexdigest()
    sp.write_text(json.dumps(ad,indent=2,sort_keys=True)+'\n')
    monkeypatch.setattr(verifier,'DATA_DIR',dst)
    ok,info=verifier.verify_package(_res())
    assert not ok
    assert any(e.startswith('hidden_derived:') for e in info['errors'])
def test_boundary_visualization_and_lean_contract():
    bp=ROOT/'notes/sustained_organization/stage1/stage2/visualizations/boundary_table.svg'
    bs=bp.read_text()
    meta=json.loads(re.search(r'<metadata>(.*?)</metadata>',bs).group(1))
    assert meta['denominator']==18688 and meta['corrected'] is True and meta['max_bar_width']==560
    ws=[int(x) for x in re.findall(r'<rect x="285" y="\d+" width="(\d+)" height="30"',bs)]
    assert len(ws)==6 and max(ws)<=560
    assert '18688 exact instances' in bs
    assert len(list((ROOT/'notes/sustained_organization/stage1/stage2/stage3/visualizations').glob('*.svg')))>=3
    lean=ROOT/'experiments/sustained_organization/stage1/stage2/stage3/Stage3Tradeoff.lean'
    txt=lean.read_text()
    for name in ['frontier_lower_bound_characterization','adaptive_query_nonidentifiability','concrete_nonidentifiability','demo_classification']:
        assert name in txt
    clean=re.sub(r'/-.*?-/', '', txt, flags=re.S); clean=re.sub(r'--[^\n]*','',clean)
    for tok in ['sorry','admit','native_decide','unsafe','axiom']:
        assert not re.search(r'\b'+tok+r'\b',clean)
