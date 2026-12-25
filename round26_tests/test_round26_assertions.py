import csv,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def _res(lane): return json.loads((ROOT/'experiments'/lane/'data/results.json').read_text())
def test_reconcile_vacuity():
 r=_res('round26_reconcile')
 assert r['summary']['failed_checks']==[]
 assert r['checks']['baseline_and_history']['ok'] and r['checks']['baseline_and_history']['root_claims_byte_preserved']
 assert r['checks']['vacuity_and_remediation']['ok']
 assert r['checks']['vacuity_and_remediation']['historical_file_preserved'] is True
 assert len(r['checks']['vacuity_and_remediation']['round25_affected_files'])==2
def test_lab_results():
 r=_res('round26_lab')['checks']
 for k in ['rigidity_matrix','cumulative_recoding','prefix_law','transition_graph_enumeration','resource_counterexample','causal_interval_transfer','inverse_reconstruction','lean_nonvacuity_audit','causal_geometry_profile','prefix_design_analysis','transition_graph_structure','stability_nonlinear_search','distributed_cadence_network','recoding_hierarchy','machine_library']:
  assert r[k]['ok'],k
 # explicit values
 row=[x for x in r['rigidity_matrix']['rows'] if x['q']==2 and x['D']==2][0]
 assert row['A_pow_D_is_J'] and row['P_pow_D_uniform'] and row['states']==16
 assert r['transition_graph_enumeration']['rows'][2]['binary_solutions_A2_J']==12
 assert r['resource_counterexample']['rows'][0]['exact_square_violation'] is True
 assert r['resource_counterexample']['rows'][0]['frontier']==[[1,3],[2,5],[4,6]]
 assert r['prefix_law']['rows'][0]['expected']==2
 assert any('cumulative_D1_binary_recoding' in x.get('family','') and x['fixed_input_conjugacy_witness'] is None for x in r['cumulative_recoding']['rows'])
def test_sources_and_audit():
 s=_res('round26_sources')['checks']
 assert s['primary_source_validation']['ok'] and s['primary_source_validation']['checked']==29
 assert s['novelty_matrix']['ok']
 a=_res('round26_adversarial_audit')['checks']
 assert a['baseline_history']['ok'] and a['lane_manifests']['ok'] and a['independent_recomputations']['ok']
 assert a['claim_consistency']['ok'] and a['discrepancy_ledger']['ok']
 rows=list(csv.DictReader((ROOT/'claims_round26.tsv').open(newline='',encoding='utf-8'),delimiter='\t'))
 assert len(rows)==39 and all(r['status'] in {'proved','independently reproduced','conjectural','refuted'} for r in rows)

def test_deep_round26_checks():
    r=_res('round26_lab')['checks']
    assert r['prefix_design_analysis']['oa_rows'][0]['pair_balance_ok']
    assert r['transition_graph_structure']['central_rows'][-1]['all_are_central_groupoids']
    assert r['transition_graph_structure']['line_digraph_rows'][0]['line_adjacency_equals_deBruijn_D2']
    assert r['stability_nonlinear_search']['balanced_partition_q3']['nonlinear_extremizer_exists']
    assert r['stability_nonlinear_search']['balanced_partition_q3']['max_families_with_nonaffine']==839
    assert r['stability_nonlinear_search']['balanced_partition_q3']['max_family_count']==840
    assert r['distributed_cadence_network']['message_order_ok_all_extensions']
    assert r['distributed_cadence_network']['refinement_primitive_reach_preserved']
    assert r['distributed_cadence_network']['downsets']==19
    assert r['distributed_cadence_network']['boundary_residual_states']==19
    assert r['distributed_cadence_network']['negative_non_downset_cut_rejected'] is True
    assert r['distributed_cadence_network']['distributed_saturation_product']['product_streams']==36
    assert r['recoding_hierarchy']['ok'] and r['machine_library']['ok']
