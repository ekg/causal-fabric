"""Round-27 inverse realization contract: exact lab values, own checker, and historical bridge."""
import hashlib,json,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def _run(args):
    r=subprocess.run([sys.executable,*args],cwd=str(ROOT),capture_output=True,text=True)
    assert r.returncode==0,(args,r.stdout[-2500:],r.stderr[-2500:])
    return r

def test_round27_lab_exact_values():
    _run(['-m','experiments.round26_round27.run_all'])
    r=json.loads((ROOT/'experiments/round26_round27/data/results.json').read_text())
    assert r['summary']=={'check_count':11,'checks_passed':11,'failed_checks':[]}
    c=r['checks']
    assert c['synthesis_prediction']['ok'] and len(c['synthesis_prediction']['rows'])==6
    assert all(x['predictions_match'] for x in c['synthesis_prediction']['rows'])
    assert c['generated_prediction']['ok'] and c['generated_prediction']['all_minimal_states_match']
    assert len(c['generated_prediction']['rows'])==12
    assert c['partial_identifiability']['ok'] and c['partial_identifiability']['first_mismatch_length']==2
    assert c['resource_synthesis']['ok']
    assert all(x['residual_lower_bound_certificates']==x['minimal_states']*(x['minimal_states']-1)//2 for x in c['resource_synthesis']['rows'])
    assert c['linear_hankel_tensor']['ok'] and len(c['linear_hankel_tensor']['rows'])==7
    assert c['hankel_rank_gap']['ok'] and c['hankel_rank_gap']['gf2_hankel_rank']==2 and c['hankel_rank_gap']['rational_hankel_rank']==3
    assert c['composition_nonmonotonicity']['composition_minimal']==1 and c['composition_nonmonotonicity']['parallel_product_minimal']==4
    assert c['experiment_alphabet']['full_alphabet_classes']==3 and c['experiment_alphabet']['restricted_input1_classes']==1
    assert c['recoding_equivalence']['ok'] and len(c['recoding_equivalence']['rows'])==7
    rec=c['recoding_equivalence']['rows']
    assert rec[2]['explicit_pi_bijection_for_all_states'] is True
    assert rec[3]['recoder_states']==4 and rec[3]['inverse_states']==4 and rec[3]['words_checked']==1364
    assert rec[4]['extra_machine_states']==0 and rec[4]['charged_input_label_table_entries']==16
    assert rec[5]['transition_incidence_J4'] is True and rec[5]['one_step_row_sum']==4
    assert rec[6]['holds'] is False and rec[6]['shift_zero_resynchronizes'] is True and rec[6]['cumulative_zero_is_identity'] is True
    assert c['fixed_state_uniqueness']['ok'] and c['fixed_state_uniqueness']['fixed_state_isomorphisms']==[]
    assert c['async_causal_network']['ok'] and c['async_causal_network']['downsets']==12 and c['async_causal_network']['minimal_causal_cut_predictor_states']==12 and c['async_causal_network']['disabled_event_self_loop_convention'] is True

def test_round27_checker_and_round26_bridge():
    out=_run(['tools/check_round26_round27.py','--json'])
    d=json.loads(out.stdout)
    assert d['overall']=='PASS',d
    _run(['tools/check_round26_lean.py'])
    _run(['tools/check_round26_all.py'])
