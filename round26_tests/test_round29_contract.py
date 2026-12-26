import json,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def _run(a):
 r=subprocess.run([sys.executable,*a],cwd=str(ROOT),capture_output=True,text=True); assert r.returncode==0,(a,r.stdout[-2000:],r.stderr[-2000:]); return r
def test_round29_values_and_criterion():
 _run(['-m','experiments.round26_round29.run_all'])
 r=json.loads((ROOT/'experiments/round26_round29/data/results.json').read_text())
 assert r['summary']=={'check_count':8,'checks_passed':8,'failed_checks':[]}
 c=r['checks']
 sc=c['six_event_characterization']; assert sc['ok'] and sc['local_set_counts']=={'0':7,'1':7} and sc['cutoff_holds'] and sc['reachable_tuple_states']==12
 pe=c['six_event_exact_pareto']; assert pe['ok'] and pe['min_profile']==[6,6] and pe['pareto_state_profiles']==[[6,6]] and pe['pareto_bit_profiles']==[[3,3]] and pe['witness_verification']['product_bfs_equal'] and pe['lower_bound_certificate']['local_partitions_below_6']==[0,0]
 assert pe['partition_stats'][0]['all_partitions']==877 and pe['feasible_profiles']==[[6,6],[6,7],[7,6],[7,7]]
 bc=c['availability_bounded_crosscheck']; assert bc['ok'] and all(x['ok'] for x in bc['rows'])
 cp=c['coarser_protocol']; assert cp['ok'] and cp['availability_failure_kinds']==['disabled_not_stutter'] and cp['outputs_only_E4_residual_classes']==1 and cp['outputs_only_trivial_profile']==[1,1]
 cr=c['component_replacement']; assert cr['ok'] and cr['oversized_reachable_state_count']==8 and cr['replaced_component_states']==2 and cr['other_component_before_states']==2 and cr['other_component_after_states']==2 and cr['other_component_table_unchanged']
 cl=c['six_event_cover_lower_bound']; assert cl['ok'] and all(cl['components'][k]['candidate_subsets']==26 and cl['components'][k]['min_family_size']==6 and cl['components'][k]['valid_families_by_size']['5']==0 for k in ['0','1'])
 gc=c['generated_availability_crosscheck']; assert gc['ok'] and gc['generated_cases']==6 and gc['infeasible_cases']==3 and gc['k3_generated_cases']==2 and len(gc['rows'])==12
 assert gc['rows'][0]['A_ready_at_mask0_residual1'] and not gc['rows'][0]['B_ready_at_mask0_residual1']
 assert cr['oversized_reachable_state_count']==8
 assert c['parametric_parity']['ok']
def test_round29_checker_and_preserved_gates():
 _run(['tools/check_round26_round29_cover.py'])
 d=json.loads(_run(['tools/check_round26_round29.py','--json']).stdout); assert d['overall']=='PASS',d
 _run(['tools/check_round26_round28.py']); _run(['tools/check_round26_round27.py']); _run(['tools/check_round26_all.py']); _run(['tools/check_round26_lean.py'])
