#!/usr/bin/env python3
import argparse,ast,csv,hashlib,json,re,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[12]; BASE='83bc395e'
LANE=ROOT/'experiments/sustained_organization/stage1/stage2/stage3/stage4/stage5/stage6/stage7/stage8/stage9/stage10'
NOTES=ROOT/'notes/sustained_organization/stage1/stage2/stage3/stage4/stage5/stage6/stage7/stage8/stage9/stage10'
LEAN=LANE/'Stage10Closure.lean'
ALLOWED=('experiments/sustained_organization/','notes/sustained_organization/','NECESSARY_ORGANIZATION_PROGRAM_II.md','manuscript_sustained_organization.md','.pi/dialectic/runs/d-20261229T130319-f74ba1fa/discoveries/stage-10.md')
THM=['stage10_cap_error_closed_form','stage10_pareto_growth_family','stage10_ring_k2_characterization','stage10_ring_k2_boundary_obstruction','stage10_controlled_closed_trap_certificate','stage10_nondeterministic_witnesses','stage10_growth_family_bound','stage10_audit_refinement_witness','stage10_minimality_witnesses']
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
    if res.get('ok') is not True or res.get('stage')!=10 or res.get('baseline')!=BASE: errs.append('header')
    s2={'condition_count':10,'condition_status_counts':{'counterexample':2,'open':1,'theorem':7},
      'condition_category_counts':{'audit':2,'cap_pareto':3,'controlled_stochastic':2,'nondeterministic':2,'ring_k2':1},
      'cap_identity_checked_m0_30':True,'cap_strictly_decreasing_m0_30':True,'cap_t13_error':'407521/16777216',
      'pareto_growth_m':[1,2,3,4,5,6],'pareto_growth_frontier_sizes':[3,4,5,6,7,8],
      'pareto_growth_all_prefix_nondominated':True,
      'controlled_baseline_max':'1/3','controlled_repair_state1_max':'1','controlled_threshold':'2/3',
      'controlled_threshold_separates':True,'controlled_policy_count':7,
      'controlled_closed_trap_counts':{'baseline':1,'repair_control':1,'repair_state1':1},
      'ring_k2_relation_count':78,'ring_k2_all_local_invariant_allowed':True,
      'ring_k2_boundary_witness':{'actual_rows':[1,3,5,10],'degenerate_modxor_rows':[1,3,5,6],'differ':True,'rules':[6,0],'schedule':[1,1]},
      'nondet_n2':{'deterministic_pair_bound':8,'distinguishable_pairs':44172,'machines':324,'max_shortest_distinguishing_length':2,'pairs':52326,'subset_product_bound':16,'trace_equivalent_pairs':8154},
      'nondet_n3_dfa':{'distinguishable_pairs':420071,'machines_total':5832,'max_shortest_length':4,'max_witness':{'length':4,'machine_A':{'out':2,'tr':[[0,1],[0,2],[0,0]]},'machine_B':{'out':2,'tr':[[0,1],[0,2],[0,2]]},'word':[1,1,1,1]},'pair_cases_checked':496506,'symmetry_reps':996,'trace_equivalent_pairs':76435},
      'nondet_n3_subset_pair_cases':{'count':64,'nonempty_pairs':49},
      'nondet_n3_nfa_witness':{'all_shorter_words_equal':True,'final_output_mask_A':1,'final_output_mask_B':3,'note':'explicit multi-target n3 NFA pair attains exhaustive exact maximum7 (> deterministic/singleton max4 and n2 max2)','pair':{'A':{'out':4,'tr':[[2,5,4],[2,1,1]]},'B':{'out':2,'tr':[[4,6,3],[4,1,1]]},'alphabet':[0,1],'n_states':3},'shortest_length':7,'trace_masks_A':[1,1,3,3,3,3,1,1],'trace_masks_B':[1,1,3,3,3,3,1,3],'word':[0,0,0,0,0,1,0]},
      'nondet_bounds_n3':[7,7],
      'nondet_n3_exhaustive_summary':{'all_distinct_class_pairs_separated_by_depth7':True,'behavior_equivalence_classes':32850,'class_pair_distance_histogram':{'7':12},'class_pairs_checked_at_depth6':12,'depth6_signature_groups':32838,'depth6_split_groups':12,'depth7_signature_groups':32850,'depth7_split_groups':0,'machines_total':941192,'max_shortest_length':7,'max_witness_pair_count':12,'transition_systems':117649},
      'audit_witness_count':30,
      'audit_refinement_summary':{'all_typed':True,'condition_count':30,'type_counts':{'complementary_claim_counterexample':4,'scope_demarcation_boundary':16,'true_counterexample':10},'typed_count':30,'untyped_count':0}}
    for k,v in s2.items():
        if s.get(k)!=v: errs.append('summary:'+k)
    if s.get('lean_theorem_checks')!=THM: errs.append('summary:lean_theorem_checks')
    if s.get('nondet_growth_rows')!=[{'n':n,'shortest_length':n-1,'upper_bound':2**(2*n)-1,'word':[1]*(n-1)} for n in range(2,9)]: errs.append('summary:nondet_growth_rows')
    if s.get('minimal_trap2',{}).get('naive_determinant')!='0' or s.get('minimal_trap2',{}).get('h')!={'0':'0','1':'1'}: errs.append('summary:minimal_trap2')
    if not all(v.get('verified') is True for v in s.get('audit_minimality_checks',{}).values()): errs.append('summary:audit_minimality_checks')
    au=res.get('open_frontiers',{}).get('audit_refinement',{})
    if au.get('witness_count')!=30 or au.get('all_rows_have_witness') is not True or len(au.get('rows',[]))!=30 or not all(r.get('witness') is not None for r in au.get('rows',[])): errs.append('audit_rows_witnesses')
    ex=res.get('open_frontiers',{}).get('nondeterministic',{}).get('n3_nfa_exhaustive',{})
    if ex.get('machines_total')!=941192 or ex.get('behavior_equivalence_classes')!=32850 or ex.get('depth7_split_groups')!=0 or ex.get('max_shortest_length')!=7 or len(ex.get('max_witness_pairs',[]))!=12: errs.append('n3_exhaustive_facts')
    if len(s.get('cap_display_t_values',[]))!=7 or s['cap_display_t_values'][0]['error']!='1/4': errs.append('summary:cap_display_t_values')
    try:
        v0=NOTES/'visualizations'; meta={}
        for fn in ['cap_error_pareto_growth.svg','controlled_closed_traps.svg','ring_k2_nondeterministic.svg','audit_refinement_minimality.svg']:
            t=(v0/fn).read_text(); meta[fn]=json.loads(re.sub(r'&gt;','>',re.sub(r'&lt;','<',re.sub(r'&amp;','&',re.search(r'<metadata>(.*?)</metadata>',t).group(1)))))
        if meta['cap_error_pareto_growth.svg'].get('cap_t13_error')!='407521/16777216' or meta['cap_error_pareto_growth.svg'].get('pareto_growth_all_prefix_nondominated') is not True: errs.append('visual_meta_cap')
        if meta['controlled_closed_traps.svg'].get('controlled_baseline_max')!='1/3' or meta['controlled_closed_traps.svg'].get('controlled_threshold_separates') is not True: errs.append('visual_meta_controlled')
        if meta['ring_k2_nondeterministic.svg'].get('ring_k2_boundary_witness',{}).get('actual_rows')!=[1,3,5,10] or meta['ring_k2_nondeterministic.svg'].get('nondet_n3_nfa_witness',{}).get('shortest_length')!=7 or meta['ring_k2_nondeterministic.svg'].get('nondet_bounds_n3')!=[7,7] or meta['ring_k2_nondeterministic.svg'].get('nondet_n3_exhaustive_summary',{}).get('max_shortest_length')!=7: errs.append('visual_meta_nd')
        if meta['audit_refinement_minimality.svg'].get('audit_refinement_summary',{}).get('untyped_count')!=0 or meta['audit_refinement_minimality.svg'].get('audit_refinement_summary',{}).get('type_counts',{}).get('complementary_claim_counterexample')!=4 or meta['audit_refinement_minimality.svg'].get('audit_witness_count')!=30: errs.append('visual_meta_audit')
    except Exception: errs.append('visual_meta_read')
    if len(list((NOTES/'visualizations').glob('*.svg')))<4: errs.append('visualizations')
    try:
        sys.path.insert(0,str(ROOT))
        from experiments.sustained_organization.stage1.stage2.stage3.stage4.stage5.stage6.stage7.stage8.stage9.stage10 import verifier
        tree=ast.parse((LANE/'verifier.py').read_text()); imports=[]
        for n in ast.walk(tree):
            if isinstance(n,ast.Import): imports += [a.name for a in n.names]
            elif isinstance(n,ast.ImportFrom): imports.append(n.module or '')
        bad=[m for m in imports if any(x in m for x in ['closure','stage10.core','stage10.visualize','run_all','observer','open_frontiers'])]
        if bad: errs.append('verifier_imports:'+','.join(bad))
        ok,info=verifier.verify_package(res)
        if not ok: errs.append('verifier:'+','.join(info.get('errors',[])[:5]))
        tam=verifier.verify_tamper_set(res)
        if not tam.get('all_rejected') or tam.get('count',0)<120 or tam.get('unique_count')!=tam.get('count'): errs.append('tamper')
        cov=tam.get('coverage',{}); cats=tam.get('categories',{})
        if not (cov.get('open_frontiers',0)>=30 and cov.get('conditions',0)>=10 and cov.get('summary',0)>=20 and cov.get('visual_metadata',0)>=15 and cov.get('header',0)>=4): errs.append('tamper_coverage:'+str(cov))
        if not all(cats.get(k,0)>=10 for k in ('cap_pareto','ring_k2','controlled_stochastic','nondeterministic_max','audit_typing')): errs.append('tamper_categories:'+str(cats))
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
    rb=subprocess.run([sys.executable,str(ROOT/'experiments/sustained_organization/stage1/stage2/stage3/stage4/stage5/stage6/stage7/stage8/stage9/check_stage9.py'),'--json'],cwd=str(ROOT),capture_output=True,text=True)
    if rb.returncode!=0: errs.append('stage9_checker')
    rows=list(csv.DictReader((NOTES/'claims.tsv').open(),delimiter='\t'))
    if len(rows)!=12 or [r['id'] for r in rows]!=[f'ORG10-{i:02d}' for i in range(1,13)]: errs.append('claims_meta')
    if any(r.get('stage')!='10' for r in rows): errs.append('claims_stage')
    req=[f'{NOTES}/ASSUMPTIONS.md',f'{NOTES}/report.md',f'{NOTES}/STATUS.md',f'{NOTES}/theorem_map.tsv',f'{NOTES}/discoveries.md',
         f'{NOTES}/approaches/stage10_closure.md',f'{NOTES}/audit/adversarial_review.md',f'{NOTES}/prior_art/stage10_source_verification.md',
         'manuscript_sustained_organization.md','notes/sustained_organization/ROSTER.md','NECESSARY_ORGANIZATION_PROGRAM_II.md',
         '.pi/dialectic/runs/d-20261229T130319-f74ba1fa/discoveries/stage-10.md']
    for p in req:
        if not (ROOT/p).exists(): errs.append('missing:'+p)
    for d in [NOTES/'discoveries.md',ROOT/'.pi/dialectic/runs/d-20261229T130319-f74ba1fa/discoveries/stage-10.md']:
        if d.exists():
            t=d.read_text()
            for h in ['## Findings','## Surprises','## Open questions']:
                if h not in t: errs.append('discoveries_section:'+h)
    living={'NECESSARY_ORGANIZATION_PROGRAM_II.md','manuscript_sustained_organization.md','notes/sustained_organization/ROSTER.md'}
    anc=['experiments/sustained_organization/stage1/manifest.json','experiments/sustained_organization/stage1/stage2/manifest.json','experiments/sustained_organization/stage1/stage2/stage3/manifest.json','experiments/sustained_organization/stage1/stage2/stage3/stage4/manifest.json','experiments/sustained_organization/stage1/stage2/stage3/stage4/stage5/manifest.json','experiments/sustained_organization/stage1/stage2/stage3/stage4/stage5/stage6/manifest.json','experiments/sustained_organization/stage1/stage2/stage3/stage4/stage5/stage6/stage7/manifest.json','experiments/sustained_organization/stage1/stage2/stage3/stage4/stage5/stage6/stage7/stage8/manifest.json','experiments/sustained_organization/stage1/stage2/stage3/stage4/stage5/stage6/stage7/stage8/stage9/manifest.json']
    for rel in anc:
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
    det.update({'conditions':10,'claims':len(rows),'lean_theorems':len(THM),'n3_exhaustive_max':7,'n3_behavior_classes':32850,'audit_witness_count':30})
    return {'overall':'PASS' if not errs else 'FAIL','errors':errs,'details':det}
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('--json',action='store_true'); a=ap.parse_args(); d=check()
    print(json.dumps(d,indent=2,sort_keys=True) if a.json else d); sys.exit(0 if d['overall']=='PASS' else 1)
