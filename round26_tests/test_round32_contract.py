import json,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def _run(a):
 r=subprocess.run([sys.executable,*a],cwd=str(ROOT),capture_output=True,text=True)
 assert r.returncode==0,(a,r.stdout[-3000:],r.stderr[-3000:]); return r
def test_round32_lane_and_verifier():
 _run(['-m','experiments.round26_round32.run_all'])
 r=json.loads((ROOT/'experiments/round26_round32/data/results.json').read_text())
 assert r['round']==32 and r['prefix']=='R32REF' and r['summary']=={'check_count':4,'checks_passed':4,'failed_checks':[]}
 f=r['checks']['factorization']; ex=f['exhaustive_r2']
 assert f['ok'] and ex['spec_count']==6012 and ex['marginal_specs']==3052 and ex['gc_true']==2760 and ex['joint_true']==2760 and ex['mismatch_count']==0 and ex['factorization_checked']==2760 and ex['factorization_violations']==0
 assert f['generated_heldout']['cases']==120 and f['generated_heldout']['mismatch_count']==0 and f['positive_verifier']
 p=r['checks']['projection_hierarchy']; assert p['ok'] and p['negative']['full_feasible'] is False and all(x['ok'] for x in p['negative']['pair_gc'].values()) and p['positive']['profile']==[1,1,2] and p['certificate_verifier']
 c=r['checks']['cutoff_tightness']; assert c['ok']; ce=c['certificate']; assert ce['multiset_profile']==[8,1] and ce['distinct_profile']==[3,1] and ce['cutoff_per_component']==8 and not ce['cutoff_attained'] and not ce['cutoff_tightness_established'] and ce['dominated_by_distinct'] and ce['multiset_profile_hits_2R'] and ce['multiset_reachable_count']==8 and ce['distinct_reachable']==3; g=c['complexity_gap']; assert g['ok'] and g['candidate_count_lower_bound']['verified'] and g['n_le_R']['feasible_distinct_profile_refuted'] and not g['n_le_R']['frontier_claim']
 v=r['checks']['certificate_verifier']; assert v['ok'] and v['rejection_count']==37 and all(v['rejections'].values())
 w=json.loads((ROOT/'experiments/round26_round32/data/worker_results.json').read_text()); assert w['exhaustive_r2_counts']==ex and w['independent_spot_check']['mismatches']==0 and w['independent_spot_check']['cases']==80 and w['cutoff_spec_reproduced'] and w['k3_witness_reproduced']
def test_round32_checker():
 d=json.loads(_run(['tools/check_round26_round32.py','--json']).stdout)
 assert d['overall']=='PASS',d
 assert d['details']['lean_theorems']==3 and d['details']['lean_statement_checks']==3 and d['details']['claims']==9 and d['details']['sources']==19
