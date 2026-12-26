import json,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def _run(a):
 r=subprocess.run([sys.executable,*a],cwd=str(ROOT),capture_output=True,text=True)
 assert r.returncode==0,(a,r.stdout[-3000:],r.stderr[-3000:])
 return r
def test_round30_joint_cover_values_and_verifier():
 _run(['-m','experiments.round26_round30.run_all'])
 r=json.loads((ROOT/'experiments/round26_round30/data/results.json').read_text())
 assert r['lane']=='round26_round30' and r['prefix']=='R30JNT' and r['round']==30
 assert r['summary']=={'check_count':7,'checks_passed':7,'failed_checks':[]}
 c=r['checks']
 sc=c['support_characterization']; assert sc['ok'] and set(sc['cases'])=={'shared_chain_L2_k2','shared_chain_L3_k2','seed51_shared_L3','seed8_private_shared','collective_C3_shared_private','pure_guard_R3_A1'} and all(x['ok'] for x in sc['cases'].values())
 assert any(any(r['marginal_feasible'] and not r['joint_feasible'] for r in x['rows']) for x in sc['cases'].values())
 pg={tuple(r['profile']):r for r in sc['cases']['pure_guard_R3_A1']['rows']}
 assert pg[(2,2)]['marginal_feasible'] and not pg[(2,2)]['joint_feasible'] and pg[(2,3)]['joint_feasible'] and pg[(3,2)]['joint_feasible']
 uf=c['unrestricted_frontier']; assert uf['ok'] and all(x['ok'] and x['independent_frontier_verification'] and x['verifier_detail'].get('completeness_verified') for x in uf['rows'])
 rows={x['name']:x for x in uf['rows']}
 exp={'chain_L2_k2':([[1,2],[2,1]],[[0,1],[1,0]],3,0,3),'chain_L3_k2':([[1,3],[3,1]],[[0,2],[2,0]],6,4,5),
      'chain_L2_k3':([[1,1,2],[1,2,1],[2,1,1]],[[0,0,1],[0,1,0],[1,0,0]],4,0,4),
      'chain_L3_k3':([[1,1,3],[1,3,1],[3,1,1]],[[0,0,2],[0,2,0],[2,0,0]],11,24,7),
      'seed51':([[2,3],[3,1]],[[1,2],[2,0]],12,31,10),'seed8':([[2,1]],[[1,0]],5,8,6)}
 for name,(front,bits,pc,ds,sw) in exp.items():
  x=rows[name]
  assert x['frontier_state_profiles']==front and x['frontier_bit_profiles']==bits
  assert x['profiles_checked']==pc and x['dominated_skipped']==ds and x['stopped_at_total_weight']==sw
 six=c['six_event_optimum']; assert six['ok'] and six['R']==12 and six['candidate_support_counts']==[26,26]
 assert six['witness_profile']==[6,6] and six['witness_reachable_configs']==12 and six['round29_witness_verified'] and six['round29_stored_frontier']==[[6,6]]
 assert [x['min_local_family_size'] for x in six['cover_lower_bound']]==[6,6]
 assert six['independent_cover_verification']==[True,True]
 for x in six['cover_lower_bound']:
  assert x['candidate_count']==26 and x['families_checked_by_size']['5']==65780 and x['valid_families_by_size']['5']==0 and x['valid_families_by_size']['6']==5
 rc=c['round28_crosscheck']; assert rc['ok'] and rc['generated_cases']==6 and len(rc['rows'])==10
 assert all(x['ok'] and x['mismatches']==[] for x in rc['rows'])
 held=[x['description'] for x in rc['rows'] if x['name'].startswith('heldout')]
 assert len(held)==6 and len({json.dumps(h,sort_keys=True) for h in held})==6
 cv=c['certificate_verifier']; assert cv['ok'] and cv['frontier_ok'] and cv['completeness_certificate_verified'] and len(cv['rejections'])==17 and all(cv['rejections'].values())
 pc=c['parametric_chain']; assert pc['ok'] and len(pc['rows'])==4 and all(x['ok'] and x['marginal_component_min']==1 for x in pc['rows'])
 dsc=c['duplicate_support_scope']; assert dsc['ok'] and len(dsc['calibration'])==7 and all(x['ok'] for x in dsc['calibration'])
 r2=dsc['exhaustive_r2_all_outputs']
 assert r2['result']=='no_essential_duplicate_found' and r2['unique_quotient_specs']==6012 and r2['quotient_R_counts']=={'1':108,'2':5904}
 assert r2['profiles_checked']==63296 and r2['specs_with_duplicate_local_options']==144 and r2['multiset_only_profiles_observed']==0
 assert r2['status_counts']=={'ok':6012,'found':0,'cap':0} and not r2['counterexamples'] and not r2['layout_caps']
 # standalone verifier tamper recheck and completeness checks
 from experiments.round26_round30 import verifier
 from experiments.round26_round30 import core
 RS,_=core.six_event_rs(); ctx=core.build_context(RS); cert=core.local_cover_certificate(ctx,0,6)
 vrs=verifier.residual_from_spec(RS.orig, RS.parts)
 ok,info=verifier.verify_cover_lower_bound(vrs,0,6,expected=cert); assert ok and info['min_local_family_size']==6
 for field,val in [('candidate_masks',[1]),('candidate_subsets',[[9]]),('initial_closure',[9]),('enumeration_digest','0'*64),('example_family_masks_by_size',{'6':[1]}),('note','x')]:
  bad=json.loads(json.dumps(cert)); bad[field]=val
  okb,_=verifier.verify_cover_lower_bound(vrs,0,6,expected=bad); assert not okb,field
 RS2=core.chain_spec(2,2); ctx2=core.build_context(RS2); vrs2=verifier.residual_from_spec(RS2.orig,RS2.parts)
 wits=[]
 for p in [(1,2),(2,1)]:
  ww=core.joint_profile_feasible(ctx2,p)['witness']; wits.append({'profile':list(p),'network':ww['network']})
 ok1,_=verifier.verify_frontier_summary(vrs2,[[1,2],[2,1]],wits,[{'profile':[1,1]}],cutoff_per_component=4,completeness_total_weight=3)
 assert ok1
 okb,_=verifier.verify_frontier_summary(vrs2,[[1,2]],[wits[0]],[{'profile':[1,1]}],cutoff_per_component=4,completeness_total_weight=3)
 assert not okb
 try:
  core.validate_residual_spec(__import__('experiments.round26_round29.core',fromlist=['ResidualSpec']).ResidualSpec(2,1,({'x'},),0,1,((0,),),(0,),((0,0),)))
  bad_core=True
 except Exception:
  bad_core=False
 assert not bad_core
def test_round30_checker():
 d=json.loads(_run(['tools/check_round26_round30.py','--json']).stdout)
 assert d['overall']=='PASS',d
 assert d['details']['lean_theorems']==31 and d['details']['lean_statement_checks']==31
 assert d['details']['claims']==11 and d['details']['sources']==13
