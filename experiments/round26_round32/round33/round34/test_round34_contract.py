import json,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[4]
def _run(a):
 r=subprocess.run([sys.executable,*a],cwd=str(ROOT),capture_output=True,text=True)
 assert r.returncode==0,(a,r.stdout[-3000:],r.stderr[-3000:]); return r
def test_round34_classification():
 _run(['-m','experiments.round26_round32.round33.round34.run_all'])
 r=json.loads((ROOT/'experiments/round26_round32/round33/round34/data/results.json').read_text())
 assert r['round']==34 and r['prefix']=='R34MEM' and r['summary']=={'check_count':4,'checks_passed':4,'failed_checks':[]}
 c=r['synthesis_detail']['certificate']; assert c['ok'] and c['budget_row_count']==91
 assert c['unrestricted']['componentwise_minimal_budgets']==[[3,3]] and c['lossless']['componentwise_minimal_budgets']==[[6,3],[3,6]]
 assert c['unrestricted']['min_peak']==3 and c['unrestricted']['min_total']==6 and c['lossless']['min_peak']==6 and c['lossless']['min_total']==9
 assert c['correlation_elimination_premium']['peak_states']==3 and c['correlation_elimination_premium']['total_states']==3
 assert c['complete_search_regression']['ok'] and c['complete_search_regression']['found_seen']==6 and c['complete_search_regression']['found_branches']==28
 assert c['excluded_lossless_certificate']['ok'] and len(c['excluded_lossless_certificate']['profiles'])==9
 assert c['lossless']['witness_6_3']['loss_count']==0 and c['lossless']['witness_3_6']['loss_count']==0 and c['lossless']['witness_7_7']['verified']
 t=r['checks']['certificate_verifier']['tamper_tests']; assert t['all_rejected'] and t['count']==14
 w=json.loads((ROOT/'experiments/round26_round32/round33/round34/data/worker_results.json').read_text())
 assert w['classification_ok'] and w['verifier_ok'] and w['tamper_all_rejected'] and w['tamper_count']==14
def test_round34_checker():
 d=json.loads(_run(['experiments/round26_round32/round33/round34/check_round26_round34.py','--json']).stdout)
 assert d['overall']=='PASS',d
 assert d['details']['lean_theorems']==3 and d['details']['claims']==8 and d['details']['sources']==11 and d['details']['budget_rows']==91
