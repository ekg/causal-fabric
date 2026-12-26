import json,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def _run(a):
 r=subprocess.run([sys.executable,*a],cwd=str(ROOT),capture_output=True,text=True)
 assert r.returncode==0,(a,r.stdout[-3000:],r.stderr[-3000:]); return r
def test_round31_values_and_verifier():
 _run(['-m','experiments.round26_round31.run_all'])
 r=json.loads((ROOT/'experiments/round26_round31/data/results.json').read_text())
 assert r['lane']=='round26_round31' and r['prefix']=='R31REF' and r['round']==31
 assert r['summary']=={'check_count':4,'checks_passed':4,'failed_checks':[]}
 g=r['checks']['guard_criterion']; eg=g['exhaustive_r2']
 assert g['ok'] and eg['spec_count']==6012 and eg['marginal_specs']==3052 and eg['gc_true']==2760 and eg['joint_true']==2760 and eg['mismatch_count']==0
 assert eg['m1_specs']==400 and eg['m1_corollary_ok']==400
 assert g['generated_heldout']['cases']==60 and g['generated_heldout']['mismatches']==0
 assert g['positive_certificate_verified'] and all(v['ok'] for v in g['known_cases'].values())
 cm=r['checks']['complexity_measurements']; assert cm['ok'] and cm['candidate_tightness']['R3']['candidate_counts']==[7,7] and cm['candidate_tightness']['R4']['candidate_counts']==[15,15]
 assert len(cm['measurements'])==7 and all(x['ok'] for x in cm['verifier_rows'])
 assert cm['heldout_suite']['cases']==16 and cm['heldout_suite']['distinct_specs']==16 and cm['heldout_suite']['distinct_metric_signatures']>=12 and cm['heldout_suite']['max_candidate_count']>=4 and cm['heldout_suite']['all_verified']
 bd=r['checks']['duplicate_boundary']; assert bd['ok']
 assert bd['strict_boundary_case']['original_profile']==[2,3] and bd['strict_boundary_case']['view_profile']==[2,2] and bd['strict_boundary_case']['congruent_hypothesis_fails'] and bd['strict_boundary_case']['other_budget_unchanged']
 assert bd['congruent_case']['original_profile']==[2,1] and bd['congruent_case']['quotient_profile']==[1,1]
 dd=bd['dead_state_divergence']; assert dd['frontiers_equal'] and len(dd['mismatches'])==1 and dd['mismatches'][0]['profile']==[2,2]
 cv=r['checks']['certificate_verifier']; assert cv['ok'] and cv['guard_ok'] and cv['complexity_ok'] and cv['boundary_ok'] and len(cv['rejections'])==16 and all(cv['rejections'].values())
 # independent verifier tamper recheck
 from experiments.round26_round31 import core, verifier
 from experiments.round26_round30.core import build_context
 from experiments.round26_round31.lab import _gc_positive_spec
 RS=_gc_positive_spec(); ctx=build_context(RS); ms,opts=core.marginal_minima(ctx); gg=core.gc_exists(ctx,ms,opts); F0,F1=gg['families']
 okp,pinfo,N=core.verify_product_from_families(ctx,F0,F1,expected_profile=ms); assert okp
 cert={'m':list(ms),'families':[list(F0),list(F1)],'pair_count':gg['pair_count'],'gc_pairs':gg['gc_pairs'],'product_profile':list(ms),'product_network':__import__('experiments.round26_round28.core',fromlist=['network_to_json']).network_to_json(N)}
 vok,_=verifier.verify_guard_certificate(RS.orig,RS.parts,cert); assert vok
 bad=json.loads(json.dumps(cert)); bad['gc_pairs']=0
 vbad,_=verifier.verify_guard_certificate(RS.orig,RS.parts,bad); assert not vbad
def test_round31_checker():
 d=json.loads(_run(['tools/check_round26_round31.py','--json']).stdout)
 assert d['overall']=='PASS',d
 assert d['details']['lean_theorems']==53 and d['details']['lean_statement_checks']==13
 assert d['details']['claims']==9 and d['details']['sources']==19
