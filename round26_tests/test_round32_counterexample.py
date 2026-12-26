import json,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def _run(a):
 r=subprocess.run([sys.executable,*a],cwd=str(ROOT),capture_output=True,text=True)
 assert r.returncode==0,(a,r.stdout[-3000:],r.stderr[-3000:]); return r
def test_round32_counterexample_verified():
 c=json.loads((ROOT/'experiments/round26_round32/data/counterexample_certificate.json').read_text())
 assert c['ok'] is True and c['errors']==[]
 assert c['R']==7 and c['A']==7 and c['k']==2 and c['q0']==0
 assert c['marginal_minima']==[3,3]
 assert c['marginal_option_counts']==[2,2]
 assert c['marginal_option_masks']==[[[25,36,98],[25,98,100]],[[7,40,112],[7,104,112]]]
 assert c['pair_count']==4 and c['gc_pairs']==0
 assert c['joint_feasible'] is True and c['order_ok'] is False and c['factorization_ok'] is False
 assert c['reason']=='joint_feasible_without_gc_family'
 assert c['reachable_configs']==9 and c['network_verifier_ok'] and c['direct_verifier_ok']
 from experiments.round26_round32.counterexample import verify_direct
 d=verify_direct(); assert d['ok'] and d['errors']==[]
 # diagnostic early-return regression
 from experiments.round26_round32 import core
 from experiments.round26_round32.counterexample import counterexample_spec
 diag=core.factorization_diagnostics(counterexample_spec())
 assert diag['gc_pairs']==0 and diag['joint'] is True and diag['factorization_ok'] is False
def test_round32_counterexample_lean_and_claims():
 lean=ROOT/'proofs/lean_mathlib/round26_metadata/Round32/CausalCounterexample.lean'
 assert lean.exists()
 src=lean.read_text()
 assert 'complete_separation' in src and 'no_small_comp0' in src and 'no_gc_at_marginal_minima' in src
 assert 'sorry' not in src and 'native_decide' not in src
 # checker validates standalone cert + Lean module + corrected claims
 r=_run(['tools/check_round26_round32.py','--json'])
 d=json.loads(r.stdout); assert d['overall']=='PASS',d
