import json,re,shutil,sys
from pathlib import Path
ROOT=next(p for p in Path(__file__).resolve().parents if (p/'.git').exists()); sys.path.insert(0,str(ROOT))
from experiments.necessary_causal_geometry.stage2 import verifier
DATA=Path(__file__).resolve().parent/'data'
def _res(): return json.loads((DATA/'results.json').read_text())
def test_parametric_and_stochastic_contract():
    r=_res(); s=r['summary']; wa=r['open_frontiers']['world_analysis']; st=s['stochastic_summary']
    assert s['condition_count']==11 and s['condition_status_counts']=={'counterexample':4,'open':1,'theorem':6}
    assert s['world_count']==25 and s['world_sizes']==[3,4,5] and s['coincidence_count']==11 and s['counterexample_count']==14
    assert wa['chain_full_n3']['all_equal'] is True and wa['cycle_full_n4']['all_equal'] is True and wa['star_full_n5']['all_equal'] is True
    assert wa['hidden_edge_n4']['all_equal'] is False and wa['dead_shortcut_n4']['all_equal'] is False and wa['guarded_slice_n4']['all_equal'] is False and wa['restricted_access_n4']['all_equal'] is False
    d4=[x for x in wa['dead_shortcut_n4']['mismatch_pairs'] if x['u']==0 and x['v']==3][0]
    assert d4['supplied']==1 and d4['operational']==3 and d4['dependency']==3 and d4['op_witness']==['1','2','3']
    assert st['sto_repair_p1_2']['start_probability']=='6/7' and st['sto_repair_p1_2']['traps']==[[3]]
    assert st['sto_repair_p2_3']['start_probability']=='12/13' and st['sto_repair_p1']['start_probability']=='1'
def test_blinded_commitment_and_errata_contract():
    r=_res(); s=r['summary']; ic=s['blinded_in_class']; hf=s['blinded_heldout_family']; cal=s['calibration_table']
    assert ic=={'abstained_cells':0,'ambiguous_class_cases':7,'cases':9,'class_withheld_cases':7,'correct_cells':6912,'predicted_cells':6912,'total_cells':6912,'unique_class_cases':2,'wrong_cells':0}
    assert hf['cases']==2 and hf['total_cells']==1536 and hf['predicted_cells']==768 and hf['abstained_cells']==768 and hf['wrong_cells']==0 and hf['out_of_class_detected_cases']==1
    assert cal=={'exact_match_in_class':9,'exact_match_heldout':1,'no_match_in_class':0,'no_match_heldout':1}
    assert s['zero_confident_wrong_heldout'] is True and s['out_of_class_detection_rate']=='1/2' and s['leakage_all_pass'] is True
    assert s['commitment']['committed_before_heldout_generation'] is True and s['generation_log_steps']==['commit_observer_hypothesis_class','generate_heldout_parametric_families']
    assert len(s['nonidentifiability_certificates'])==2 and all(c['all_query_behavior_equal'] for c in s['nonidentifiability_certificates']) and all(not c['supplied_edges_equal'] for c in s['nonidentifiability_certificates'])
    assert s['stage1_errata']['140_vs_150'].startswith('corrected')
    txt=(ROOT/'notes/necessary_causal_geometry/stage2/stage1_errata.md').read_text()
    assert '15-world' in txt and '150' in txt and 'u02' in txt and 'confident wrong' in txt
def test_verifier_and_tamper_contract():
    r=_res(); ok,info=verifier.verify_package(r); assert ok,info
    tam=verifier.verify_tamper_set(r)
    assert tam['count']>=120 and tam['unique_count']==tam['count'] and tam['all_rejected']
    cov=tam['coverage']; cats=tam['categories']
    assert cov.get('open_frontiers',0)>=40 and cov.get('conditions',0)>=10 and cov.get('summary',0)>=20 and cov.get('visual_metadata',0)>=10 and cov.get('header',0)>=4
    assert all(cats.get(k,0)>=3 for k in ('parametric_deviation','stochastic_repair','controls','blinded_lab','commitment'))
    assert all(t['rejected'] for t in tam['tests'])
def test_raw_tamper_lean_visual_contract(tmp_path,monkeypatch):
    dst=tmp_path/'data'; shutil.copytree(DATA,dst)
    rp=dst/'raw.json'; raw=json.loads(rp.read_text()); raw['params'][0]['n']=99; rp.write_text(json.dumps(raw,indent=2,sort_keys=True)+'\n')
    monkeypatch.setattr(verifier,'DATA_DIR',dst)
    ok,info=verifier.verify_package(_res()); assert not ok
    txt=(ROOT/'experiments/necessary_causal_geometry/stage2/NecessaryCausalGeometryStage2.lean').read_text()
    for n in ['op_distance_lower_bound','operational_accessible_role_invariant','no_dep_path_no_operational_access','supplied_not_recoverable','observer_equiv_refl']: assert n in txt
    clean=re.sub(r'/-.*?-/', '', txt, flags=re.S); clean=re.sub(r'--[^\n]*','',clean)
    for tok in ['sorry','admit','native_decide','unsafe','axiom']:
        assert not re.search(r'\b'+tok+r'\b',clean)
    out=ROOT/'notes/necessary_causal_geometry/stage2/visualizations'
    assert len(list(out.glob('*.svg')))>=3
    m=json.loads(re.search(r'<metadata>(.*?)</metadata>',(out/'blinded_commitment_calibration.svg').read_text()).group(1).replace('&gt;','>').replace('&lt;','<').replace('&amp;','&'))
    assert m['zero_confident_wrong_heldout'] is True and m['calibration_table']['exact_match_in_class']==9
def test_stage1_frozen_byte_identity_and_living_errata():
    # frozen Stage1 manifest and root claims bytes preserved; living docs carry errata in force
    import subprocess
    r=subprocess.run(['git','show','771167a4:experiments/necessary_causal_geometry/stage1/manifest.json'],cwd=str(ROOT),capture_output=True).stdout
    assert r==(ROOT/'experiments/necessary_causal_geometry/stage1/manifest.json').read_bytes()
    assert subprocess.run(['git','show','771167a4:claims.tsv'],cwd=str(ROOT),capture_output=True).stdout==(ROOT/'claims.tsv').read_bytes()
    liv=(ROOT/'manuscript_necessary_causal_geometry.md').read_text()+(ROOT/'NECESSARY_CAUSAL_GEOMETRY_PROGRAM.md').read_text()
    for x in ['15 worlds','150 tamper','u02','confident wrong']: assert x in liv
