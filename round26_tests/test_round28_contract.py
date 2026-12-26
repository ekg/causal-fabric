"""Round-28 distributed realization contract: exact lab values, independent controls, preserved gates."""
import json,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def _run(args):
 r=subprocess.run([sys.executable,*args],cwd=str(ROOT),capture_output=True,text=True)
 assert r.returncode==0,(args,r.stdout[-2500:],r.stderr[-2500:])
 return r
def test_round28_lab_values():
 _run(['-m','experiments.round26_round28.run_all'])
 r=json.loads((ROOT/'experiments/round26_round28/data/results.json').read_text())
 assert r['summary']=={'check_count':8,'checks_passed':8,'failed_checks':[]}
 c=r['checks']
 ps=c['parity_separation']
 assert ps['ok'] and ps['witness_profile']==[2,2] and ps['witness_bits']==[1,1]
 assert ps['pareto_state_profiles']==[[[2,2],[1,1]]]
 assert ps['all_candidates_profile_2_2']['feasible_candidates']==2
 assert ps['all_candidates_profile_2_2']['direct_quotient_candidates']==0
 assert ps['all_candidates_profile_2_2']['refinement_candidates']==2
 assert ps['all_candidates_profile_2_2']['min_reachable_configs']==4
 assert all(e['checked']==e['candidate_count'] and len(e['digest'])==64 for e in ps['exclusion_certificates'])
 pc=c['protocol_comparison']; by={x['protocol']:x for x in pc['variants']}
 assert pc['ok'] and by['availability']['spec_residual_classes']==4 and by['parity']['spec_residual_classes']==2 and by['silent']['spec_residual_classes']==1
 assert by['availability']['pareto_bits']==[1,1] and by['parity']['pareto_bits']==[1,1] and by['silent']['pareto_bits']==[0,0]
 assert by['parity']['witness_rho_injective'] is False and by['silent']['witness_reachable_configs']==1
 lf=c['locality_family']; assert lf['ok'] and len(lf['rows'])==6
 names={row['name']:row for row in lf['rows']}
 assert names['PrivateToggleBits']['pareto_state_profiles']==[[2,2]]
 assert sorted(names['SharedToggleParity']['pareto_state_profiles'])==[[1,2],[2,1]]
 assert names['PrivateCoordImpossible']['feasible_profiles']==[] and len(names['PrivateCoordImpossible']['infeasible_exclusions'])==4
 assert names['SharedCoordFeasible']['pareto_state_profiles']==[[2,1]]
 ic=c['independent_crosscheck']; assert ic['ok'] and all(x['ok'] for x in ic['crosscheck_rows'])
 assert ic['criterion_candidate_control']['candidates']==1296 and ic['criterion_candidate_control']['mismatches']==0
 hp=c['heldout_prediction']; assert hp['ok'] and hp['generated_all_ok'] and hp['heldout_all_match']
 assert hp['heldout_cases']==4 and all(x['match'] for x in hp['heldout_prediction_rows'])
 assert [x['observed_reachable_configs'] for x in hp['heldout_prediction_rows']]==[2,4,8,4]
 rc=c['round27_composition_crosscheck']; assert rc['ok'] and rc['round28_constant_parity_composition']['pareto_profile']==[1,1]
 adv=c['adversarial_counterexamples']; assert adv['ok'] and len(adv['rows'])==4
 ad={x['id']:x for x in adv['rows']}
 assert ad['C1']['ok'] and ad['C1']['feasible_profiles']==[]
 assert ad['C2']['ok'] and ad['C2']['profile_3_1']['feasible'] and not ad['C2']['profile_2_2']['feasible']
 assert ad['E4']['ok'] and ad['E4']['feasible_profiles']==[]
 assert ad['E5']['ok'] and ad['E5']['reachable_configs']==2 and ad['E5']['product_states']==4
 assert [x['spec_residual_classes'] for x in hp['generated_rows']]==[2,2,2,2,4,2]
 assert ps.get('witness_network') and all(x.get('network') for x in lf['rows'][0]['witness_machines'])
 se=c['six_event_crosscheck']; assert se['ok'] and se['local_profile']==[7,7] and se['downsets']==12 and se['reachable_global_configs']==12
 assert se['protocol_residual_classes']=={'availability':12,'outputs':12,'parity':12,'silent':1}
 assert se['behavior_equivalent_to_downset_spec'] and se['criterion_passed'] and se.get('local_witness_network')
def test_round28_checker_and_preserved_gates():
 out=_run(['tools/check_round26_round28.py','--json']); d=json.loads(out.stdout)
 assert d['overall']=='PASS',d
 _run(['tools/check_round26_round27.py']); _run(['tools/check_round26_all.py']); _run(['tools/check_round26_lean.py'])
