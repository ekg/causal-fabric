import json,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
def _run(a):
 r=subprocess.run([sys.executable,*a],cwd=str(ROOT),capture_output=True,text=True)
 assert r.returncode==0,(a,r.stdout[-3000:],r.stderr[-3000:]); return r
def test_round33_lane_and_certificates():
 _run(['-m','experiments.round26_round32.round33.run_all'])
 r=json.loads((ROOT/'experiments/round26_round32/round33/data/results.json').read_text())
 assert r['round']==33 and r['prefix']=='R33LOSS' and r['summary']=={'check_count':4,'checks_passed':4,'failed_checks':[]}
 d=r['projection_loss_detail']; assert d['ok'] and d['certificate_verifier']
 s=d['summary']; assert s['counterexample_loss']==1 and s['counterexample_lossless'] is False and s['bipartite_relations']==592 and s['k3_relations']==256 and s['memory_ok'] and s['profile_budget_forced'] and s['intermediate_obstruction_rows']==6 and s['causal_parity_ok'] and s['cost_accounting']['table_bits']==210
 assert s['parity_k3']['E_size']==4 and s['parity_k3']['J1_size']==8 and s['parity_k3']['J2_size']==8 and s['parity_k3']['J1_loss']==4 and s['parity_k3']['r1_decomp'] is False and s['parity_k3']['r2_decomp'] is False
 assert d['tamper_tests']['all_rejected'] and d['tamper_tests']['count']==16
 assert d['checks']['projection_loss']['bipartite_exhaustive']['ok']
 assert d['checks']['projection_hierarchy']['ok'] and d['checks']['correlation_memory']['ok'] and d['checks']['certificate_verifier']['ok']
 w=json.loads((ROOT/'experiments/round26_round32/round33/data/worker_results.json').read_text())
 assert w['counterexample_loss']==1 and w['counterexample_lossless'] is False and w['bipartite_exhaustive_ok'] and w['k3_exhaustive_ok'] and w['parity_samples_ok'] and w['memory_ok'] and w['diagonal_family_ok']
def test_round33_checker_and_projection():
 d=json.loads(_run(['experiments/round26_round32/round33/check_round26_round33.py','--json']).stdout)
 assert d['overall']=='PASS',d
 assert d['details']['lean_theorems']==21 and d['details']['claims']==10 and d['details']['sources']==11
 p=json.loads(_run(['experiments/round26_round32/round33/check_round26_round33_projection.py']).stdout)
 assert p['ok'] is True
