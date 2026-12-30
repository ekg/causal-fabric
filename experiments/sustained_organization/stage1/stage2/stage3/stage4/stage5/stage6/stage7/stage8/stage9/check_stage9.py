#!/usr/bin/env python3
import argparse,ast,csv,hashlib,json,re,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[11]; BASE='51d35a5f'
LANE=ROOT/'experiments/sustained_organization/stage1/stage2/stage3/stage4/stage5/stage6/stage7/stage8/stage9'
NOTES=ROOT/'notes/sustained_organization/stage1/stage2/stage3/stage4/stage5/stage6/stage7/stage8/stage9'
LEAN=LANE/'Stage9Closure.lean'
ALLOWED=('experiments/sustained_organization/','notes/sustained_organization/','NECESSARY_ORGANIZATION_PROGRAM_II.md','manuscript_sustained_organization.md','.pi/dialectic/runs/d-20261229T130319-f74ba1fa/discoveries/stage-9.md')
THM=['stage9_complete_topology_invariant_characterization','stage9_ring_topology_local_characterization','stage9_ring_local_parity_invariance','stage9_separator_invariant_witness','stage9_infinite_family_witness','stage9_ring_rule6_semantics_witness','stage9_corrected_multisymbol_word10_distribution','stage9_corrected_threshold_and_repair_costs','stage9_trap_chain_harmonic_certificate','stage9_nondeterministic_product_bound','stage9_nondeterministic_n3_separating_witness','stage9_potential_path_lower_bound','stage9_potential_path_exact_optimum','stage9_zero_one_repair_witness','stage9_policy_tree_attained','stage9_policy_tree_lower_bound','stage9_arbitrary_loss_tree_optimal','stage9_conditions_audit_witness']
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def check():
    errs=[]; det={}; mp=LANE/'manifest.json'
    if not mp.exists(): return {'overall':'FAIL','errors':['manifest_missing'],'details':{}}
    man=json.loads(mp.read_text())
    for d,w in man.get('doc_hashes',{}).items():
        if not (ROOT/d).exists() or sha(ROOT/d)!=w: errs.append('doc_hash:'+d)
    for p,w in man.get('source_sha256',{}).items():
        if not (ROOT/p).exists() or sha(ROOT/p)!=w: errs.append('source_hash:'+p)
    if man.get('claim_sha256')!=sha(NOTES/'claims.tsv'): errs.append('claim_hash')
    rp=LANE/'data/results.json'
    if not rp.exists(): return {'overall':'FAIL','errors':errs+['results_missing'],'details':det}
    res=json.loads(rp.read_text()); s=res.get('summary',{})
    if res.get('ok') is not True or res.get('stage')!=9 or res.get('baseline')!=BASE: errs.append('header')
    s2={'condition_count':14,'condition_status_counts':{'counterexample':4,'open':2,'theorem':8},
      'condition_category_counts':{'audit':1,'corrected_stochastic':2,'fixed_library_async':3,'generalized_criteria':5,'strategy_policy':3},
      'fixed_library_relation_counts':{'k2_complete':78,'k2_ring':78,'k3_complete':680,'k3_ring':680,'k4_complete':5790,'k4_ring':5542},
      'fixed_library_ring_only_k4':5112,'fixed_library_k4_intersection':430,
      'fixed_library_separator_rows':[1,2,9,8,16,32,192,160,768,512,1280,2048,12288,8192,16384,40960],
      'fixed_library_separator_complete_invariant_holds':False,'fixed_library_separator_ring_invariant_holds':True,
      'fixed_library_all_ring_invariant':True,'fixed_library_all_complete_invariant':True,
      'fixed_library_infinite_family_edges':{'2':4,'3':12,'4':32,'5':80},
      'fixed_library_k5_sample_checked':64,'fixed_library_k5_parity_ok':True,
      'rational_clearing_D':96,'rational_clearing_L':3840,
      'rational_trap_h':{'0':'1/3','1':'0','2':'2/3','3':'1'},
      'rational_trap_repaired_h':{'0':'1','1':'1','2':'1','3':'1'},
      'rational_naive_det':'0','rational_naive_singular':True,
      'rational_repair_threshold_certificate':{'base_ge':False,'base_start':'1/3','repair_cost':1,'repair_edge':{'from':1,'to':3},'repaired_ge':True,'repaired_start':'1','threshold':'2/3','threshold_separates':True},
      'corrected_trace_certificate_count':36,
      'corrected_policy_missing_action_costs':{'partial_to_full':{'min_repairs':2,'missing_actions':[[0,1],[0,2]]},'partial_to_repair':{'min_repairs':1,'missing_actions':[[0,1]]},'repair_to_full':{'min_repairs':1,'missing_actions':[[0,2]]}},
      'corrected_repair_cost_summary':{'enabled_edge_repair':{'A':0,'B':0},'full':{'A':0,'B':0},'partial':{'A':1,'B':1}},
      'corrected_word10':{'A_corrected':{'000':'1/2','011':'1/2'},'B_corrected':{'000':'3/4','010':'1/4'},'B_old_absorbing':{'000':'3/4','011':'1/4'},'tv_corrected':'1/2','tv_old':'1/4','corrected_distinguishes_from_old':True,'old_model_wrong':True,'policy':'enabled_edge_repair','word':'10'},
      'corrected_threshold_certificate':{'threshold':'1/3','word1_supports_equal':True,'word1_hitting_A':'1/2','word1_hitting_B':'1/4','support_only_cannot_separate_word1':True,'probability_threshold_separates_word1':True,'corrected_word10_tv':'1/2','old_word10_tv':'1/4','word10_support_separates':True,'word10_probability_separates':True},
      'nd_n2':{'machines':324,'pairs':52326,'trace_equivalent_pairs':8154,'distinguishable_pairs':44172,'max_shortest_distinguishing_length':2,'subset_product_bound':16,'deterministic_pair_bound':8,'max_witness':{'machine_i':[[1,1],[2,1],[0,1]],'machine_j':[[1,1],[2,2],[0,1]],'length':2,'word':[1,1]}},
      'nd_n3_shortest_length':4,'nd_n3_witness_word':[0,1,0,1],'nd_n3_witness_traces':{'trace_A':'00100','trace_B':'00101','word':[0,1,0,1]},'nd_n3_bound':64,'nd_n3_partition_bound':63,
      'fixed_library_ring_rule6_k3_rows':[1,1,4,8,16,32,64,64],'fixed_library_ring_rule6_flip_table':[0,0,1,0],'fixed_library_ring_rule6_allowed_ring':True,'fixed_library_ring_rule6_allowed_complete':False,
      'fixed_library_ring_allowed_tables':[[0,0,0,0],[0,0,1,0],[0,0,1,1],[0,1,0,0],[0,1,0,1],[0,1,1,0],[1,1,0,0],[1,1,1,1]],
      'fixed_library_complete_allowed_tables':[[0,0,0,0],[0,0,0,1],[0,0,1,1],[0,1,0,0],[0,1,0,1],[0,1,1,0],[1,1,0,0],[1,1,1,1]],
      'conditions_audit_summary':{'all_typed':True,'condition_count':16,'scope_demarcation_boundary_count':8,'true_counterexample_count':8,'untyped_count':0}}
    for k,v in s2.items():
        if s.get(k)!=v: errs.append('summary:'+k)
    if len(s.get('lean_theorem_checks',[]))!=18 or s.get('lean_theorem_checks')!=THM: errs.append('summary:lean_theorem_checks')
    if s.get('nd_n2',{}).get('max_witness',{}).get('word')!=[1,1]: errs.append('nd_n2_witness')
    if s.get('repair_greedy',{}).get('min_cost')!=0 or s.get('repair_greedy',{}).get('path_word')!=[1,0] or s.get('repair_greedy',{}).get('potentials_satisfy_lower_bound') is not True: errs.append('repair_greedy')
    if s.get('repair_gadget_A_partial',{}).get('min_cost')!=1 or s.get('repair_gadget_B_partial',{}).get('min_cost')!=1: errs.append('repair_gadgets')
    pa=s.get('policy_attainment',{})
    if pa.get('expected_queries')!='1' or pa.get('error_probability')!='1/4' or pa.get('abstention_probability')!='0' or pa.get('scalar_cost')!='7/2' or pa.get('policy_verified_equal_dp') is not True: errs.append('policy_attainment')
    if s.get('strategy_scalar_dp_count')!=12 or s.get('strategy_scalar_dp_all_verified') is not True or s.get('strategy_loss_sweep_all_verified') is not True: errs.append('strategy_grid')
    if len(s.get('pareto_full_trace_two_outcome_H2',[]))!=7 or s.get('pareto_final_output_H2_count')!=23: errs.append('pareto_counts')
    caps=s.get('noncandidate_caps',[])
    if [x.get('t') for x in caps]!=[1,3,5,7,9,11,13] or caps[-1].get('error')!='407521/16777216': errs.append('caps')
    try:
        v0=NOTES/'visualizations'; meta={}
        for fn in ['fixed_ring_invariants.svg','corrected_simulator_multisymbol.svg','generalized_criteria_certificates.svg','policy_attainment_pareto_caps.svg']:
            t=(v0/fn).read_text(); meta[fn]=json.loads(re.search(r'<metadata>(.*?)</metadata>',t).group(1))
        m0,m1,m2,m3=meta['fixed_ring_invariants.svg'],meta['corrected_simulator_multisymbol.svg'],meta['generalized_criteria_certificates.svg'],meta['policy_attainment_pareto_caps.svg']
        if m0.get('fixed_library_separator_complete_invariant_holds') is not False or m0.get('fixed_library_ring_only_k4')!=5112 or m0.get('fixed_library_k5_parity_ok') is not True or m0.get('fixed_library_ring_rule6_k3_rows')!=[1,1,4,8,16,32,64,64] or m0.get('fixed_library_ring_rule6_allowed_ring') is not True or m0.get('fixed_library_ring_rule6_allowed_complete') is not False: errs.append('visual_meta_fixed')
        if m1.get('corrected_word10',{}).get('tv_corrected')!='1/2' or m1.get('corrected_word10',{}).get('old_model_wrong') is not True or m1.get('corrected_policy_missing_action_costs',{}).get('partial_to_full',{}).get('min_repairs')!=2: errs.append('visual_meta_corrected')
        if m2.get('rational_naive_det')!='0' or m2.get('nd_n3_shortest_length')!=4 or m2.get('repair_gadget_A_partial',{}).get('min_cost')!=1: errs.append('visual_meta_generalized')
        if m3.get('conditions_audit_summary',{}).get('untyped_count')!=0 or m3.get('conditions_audit_summary',{}).get('true_counterexample_count')!=8 or m3.get('conditions_audit_summary',{}).get('scope_demarcation_boundary_count')!=8 or m3.get('strategy_scalar_dp_count')!=12: errs.append('visual_meta_policy')
    except Exception: errs.append('visual_meta_read')
    if len(list((NOTES/'visualizations').glob('*.svg')))<4: errs.append('visualizations')
    try:
        sys.path.insert(0,str(ROOT))
        from experiments.sustained_organization.stage1.stage2.stage3.stage4.stage5.stage6.stage7.stage8.stage9 import verifier
        tree=ast.parse((LANE/'verifier.py').read_text()); imports=[]
        for n in ast.walk(tree):
            if isinstance(n,ast.Import): imports += [a.name for a in n.names]
            elif isinstance(n,ast.ImportFrom): imports.append(n.module or '')
        bad=[m for m in imports if any(x in m for x in ['closure','stage9.core','stage9.visualize','run_all','observer','open_frontiers'])]
        if bad: errs.append('verifier_imports:'+','.join(bad))
        ok,info=verifier.verify_package(res)
        if not ok: errs.append('verifier:'+','.join(info.get('errors',[])[:5]))
        tam=verifier.verify_tamper_set(res)
        if not tam.get('all_rejected') or tam.get('count',0)<120 or tam.get('unique_count')!=tam.get('count'): errs.append('tamper')
        cov=tam.get('coverage',{}); cats=tam.get('categories',{})
        if not (cov.get('open_frontiers',0)>=30 and cov.get('conditions',0)>=10 and cov.get('summary',0)>=20 and cov.get('visual_metadata',0)>=15 and cov.get('header',0)>=4): errs.append('tamper_coverage:'+str(cov))
        if not (cats.get('corrected_simulator',0)>=10 and cats.get('scope_typing',0)>=10): errs.append('tamper_categories:'+str(cats))
        det['tamper_probes']=tam.get('count',0); det['tamper_coverage']=cov; det['tamper_categories']=cats
    except Exception as e: errs.append('verifier_err:'+str(e))
    if not LEAN.exists(): errs.append('lean_missing')
    else:
        src=LEAN.read_text(); clean=re.sub(r'/-.*?-/', '', src, flags=re.S); clean=re.sub(r'--[^\n]*','',clean)
        for tok in ['sorry','admit','native_decide','unsafe','axiom']:
            if re.search(r'\b'+tok+r'\b',clean): errs.append('forbidden:'+tok)
        for thm in THM:
            if thm not in src: errs.append('lean_missing:'+thm)
        rb=subprocess.run(['lake','env','lean',str(LEAN)],cwd=str(ROOT/'proofs/lean_mathlib'),capture_output=True,text=True)
        out=rb.stdout+rb.stderr
        if rb.returncode!=0 or 'error:' in out: errs.append('lean_compile')
        if 'sorryAx' in out: errs.append('sorryAx')
        found={}
        for m in re.finditer(r"'([^']+)' (?:depends on axioms:\s*\[(.*?)\]|does not depend on any axioms)",out,flags=re.S):
            found[m.group(1)]=set() if m.group(2) is None else {x.strip() for x in m.group(2).split(',') if x.strip()}
            if found[m.group(1)]-{'propext','Classical.choice','choice','Quot.sound'}: errs.append('bad_axioms:'+m.group(1))
        for thm in THM:
            if not any(k.endswith(thm) for k in found): errs.append('lean_axiom_missing:'+thm)
    rb=subprocess.run([sys.executable,str(ROOT/'experiments/sustained_organization/stage1/stage2/stage3/stage4/stage5/stage6/stage7/stage8/check_stage8.py'),'--json'],cwd=str(ROOT),capture_output=True,text=True)
    if rb.returncode!=0: errs.append('stage8_checker')
    rows=list(csv.DictReader((NOTES/'claims.tsv').open(),delimiter='\t'))
    if len(rows)!=12 or [r['id'] for r in rows]!=[f'ORG9-{i:02d}' for i in range(1,13)]: errs.append('claims_meta')
    if any(r.get('stage')!='9' for r in rows): errs.append('claims_stage')
    req=[f'{NOTES}/ASSUMPTIONS.md',f'{NOTES}/report.md',f'{NOTES}/STATUS.md',f'{NOTES}/theorem_map.tsv',f'{NOTES}/discoveries.md',
         f'{NOTES}/approaches/stage9_closure.md',f'{NOTES}/audit/adversarial_review.md',f'{NOTES}/prior_art/stage9_source_verification.md',
         'manuscript_sustained_organization.md','notes/sustained_organization/ROSTER.md','NECESSARY_ORGANIZATION_PROGRAM_II.md',
         '.pi/dialectic/runs/d-20261229T130319-f74ba1fa/discoveries/stage-9.md']
    for p in req:
        if not (ROOT/p).exists(): errs.append('missing:'+p)
    for d in [NOTES/'discoveries.md',ROOT/'.pi/dialectic/runs/d-20261229T130319-f74ba1fa/discoveries/stage-9.md']:
        if d.exists():
            t=d.read_text()
            for h in ['## Findings','## Surprises','## Open questions']:
                if h not in t: errs.append('discoveries_section:'+h)
    living={'NECESSARY_ORGANIZATION_PROGRAM_II.md','manuscript_sustained_organization.md','notes/sustained_organization/ROSTER.md'}
    for rel in ['experiments/sustained_organization/stage1/manifest.json','experiments/sustained_organization/stage1/stage2/manifest.json','experiments/sustained_organization/stage1/stage2/stage3/manifest.json','experiments/sustained_organization/stage1/stage2/stage3/stage4/manifest.json','experiments/sustained_organization/stage1/stage2/stage3/stage4/stage5/manifest.json','experiments/sustained_organization/stage1/stage2/stage3/stage4/stage5/stage6/manifest.json','experiments/sustained_organization/stage1/stage2/stage3/stage4/stage5/stage6/stage7/manifest.json','experiments/sustained_organization/stage1/stage2/stage3/stage4/stage5/stage6/stage7/stage8/manifest.json']:
        oldraw=subprocess.run(['git','show',BASE+':'+rel],cwd=str(ROOT),capture_output=True).stdout
        if not oldraw: errs.append('ancestor_manifest_missing:'+rel); continue
        old=json.loads(oldraw); cur=json.loads((ROOT/rel).read_text())
        for k in set(old)|set(cur):
            if k not in ('doc_hashes','source_sha256') and old.get(k)!=cur.get(k): errs.append('ancestor_manifest_field:'+rel+':'+k)
        for fld in ('doc_hashes','source_sha256'):
            oldf=old.get(fld,{}); curf=cur.get(fld,{})
            if set(oldf)!=set(curf): errs.append('ancestor_manifest_keys:'+rel+':'+fld); continue
            for p in oldf:
                if oldf[p]!=curf[p] and p not in living: errs.append('ancestor_manifest_refresh:'+rel+':'+fld+':'+p)
    r=subprocess.run(['git','diff','--name-status',BASE,'--'],cwd=str(ROOT),capture_output=True,text=True)
    unt=subprocess.run(['git','ls-files','--others','--exclude-standard'],cwd=str(ROOT),capture_output=True,text=True).stdout.splitlines()
    paths=[]
    for line in r.stdout.splitlines():
        parts=line.split('\t'); paths.extend(parts[1:])
    for p in paths+unt:
        if '__pycache__' in p or p.endswith('.pyc') or '.pytest_cache' in p: continue
        if not any(p.startswith(a) or p==a for a in ALLOWED): errs.append('disallowed_path:'+p)
    root_claims=subprocess.run(['git','show',BASE+':claims.tsv'],cwd=str(ROOT),capture_output=True).stdout
    if root_claims!=(ROOT/'claims.tsv').read_bytes(): errs.append('root_claims_changed')
    det.update({'conditions':14,'claims':len(rows),'lean_theorems':len(THM),'fixed_masks':256,'strategy_horizons':3})
    return {'overall':'PASS' if not errs else 'FAIL','errors':errs,'details':det}
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('--json',action='store_true'); a=ap.parse_args(); d=check()
    print(json.dumps(d,indent=2,sort_keys=True) if a.json else d); sys.exit(0 if d['overall']=='PASS' else 1)
