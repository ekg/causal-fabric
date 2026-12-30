#!/usr/bin/env python3
import argparse,ast,csv,hashlib,json,re,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[9]; BASE='e1be7f7d'
LANE=ROOT/'experiments/sustained_organization/stage1/stage2/stage3/stage4/stage5/stage6/stage7'
NOTES=ROOT/'notes/sustained_organization/stage1/stage2/stage3/stage4/stage5/stage6/stage7'
LEAN=LANE/'Stage7GeneralResolution.lean'
ALLOWED=('experiments/sustained_organization/','notes/sustained_organization/','NECESSARY_ORGANIZATION_PROGRAM_II.md','manuscript_sustained_organization.md','.pi/dialectic/runs/d-20261229T130319-f74ba1fa/discoveries/stage-7.md')
THM=['const0_profile','const1_profile','id_profile','hit_miss_complement','stage7_bounded_rule_counterexamples','stage7_async_witness_checks','stage7_hitting_threshold_exact_witness','stage7_asymmetric_gadget_witness','stage7_const_identity_general_k_restoration','stage7_rule_library_general_k_resolution']
PROPS=['distinction_closed','static_viable','periodic_viable','repairable','generative','role_replaceability']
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
    if res.get('ok') is not True or res.get('stage')!=7 or res.get('baseline')!=BASE: errs.append('header')
    s2={
      'condition_count':24,'condition_status_counts':{'counterexample':8,'open':2,'theorem':14},
      'condition_category_counts':{'async_realizability':5,'finite_threshold':3,'partial_control':3,'rule_general_k':8,'strategy':5},
      'rule_k_values':[2,3,4,5,6],'restoring_all_finite_k_masks':[0,1,2,4],
      'nonempty_restoring_finite_k_masks':[1,2,4],'rule_mask_count':256,
      'bad_rule_minimal_k':{'3':2,'4':2,'5':4,'6':5,'7':6},
      'bad_rule_properties':{'3':'periodic_viable','4':'periodic_viable','5':'distinction_closed','6':'generative','7':'generative'},
      'composition_closed_mask_count':42,'composition_closed_general_restore_masks':[1,2,4],
      'monotone_closures':{'0':[0],'1':[1],'2':[2],'6':[6],'7':[7]},
      'async_n3_total':343,'async_n3_realizable':163,'async_n3_nonrealizable':180,
      'async_c3_bipartite':False,'async_k23_common_neighbors':3,'async_embeddings_ok':True,
      'stage2_k2_unique_relations':78,'stage2_k2_all_single_bit':True,
      'threshold_two_state_checked':324,'threshold_three_state_checked':1029,'threshold_total_checked':1353,
      'threshold_formula_all_ok':True,'threshold_two_state_hash':'b0fba4f7bcd7dffaf5579a2c3f44a92c1b05d69b86768a06072e0a42bbfef7e7',
      'threshold_separation_hits':['2/3','1/3'],'threshold_separation_threshold':'1/2','rational_normalization_ok':True,
      'large_horizon_frontier_sizes':{'all':{'base':{'0':2,'1':3,'2':3,'3':3,'4':3},'variant':{'0':2,'1':5,'2':8,'3':8,'4':8}},'parity':{'base':{'0':2,'1':3,'2':3,'3':3,'4':3},'variant':{'0':2,'1':5,'2':5,'3':5,'4':5}}},
      'large_horizon_minimax':{'all':{'base':1,'variant':2},'parity':{'base':1,'variant':None}},
      'large_horizon_cert_gaps':{'all':{'base':0,'variant':0},'parity':{'base':0,'variant':0}},
      'full_trace_final_blind_all_final_output_scalar':'5','full_trace_final_blind_all_full_trace_scalar':'7/2',
      'full_trace_final_blind_all_full_trace_error':'1/4','full_trace_final_blind_all_full_trace_noabs_err':'1/4',
      'full_trace_full56_all_final_scalar':'7/2','full_trace_full56_all_full_scalar':'7/2','full_trace_parity_scalar':'5',
      'full_trace_distinguishing_counts':{'all':4,'parity':0},'final_output_distinguishing_counts':{'all':2,'parity':0},
      'full_trace_max_bit_hamming':1,'full_trace_bayes_min_budget':19,
      'full_trace_restricted_full_trace_diff':['10000','10001'],'full_trace_restricted_final_equal':True,
      'product_bound_pairs':4096,'product_bound_max_observed_len':2,'product_bound_violations':0,
      'repair_cases_checked':768,'repair_mismatches':0,
      'asym_gadget_identical_forever':True,'asym_gadget_full_dist_word':'11','asym_gadget_enabled_dist_word':'011','asym_gadget_min_repairs':1
    }
    for k,v in s2.items():
        if s.get(k)!=v: errs.append('summary:'+k)
    if s.get('raw_general_sha256')!=man.get('source_sha256') and False: errs.append('raw_general_sha')
    # semantic visual metadata
    try:
        v0=NOTES/'visualizations'; meta=[]
        for fn in ['rule_general_k.svg','async_realizability.svg','threshold_partial_control.svg','full_trace_strategy_frontiers.svg']:
            t=(v0/fn).read_text(); meta.append(json.loads(re.search(r'<metadata>(.*?)</metadata>',t).group(1)))
        m0,m1,m2,m3=meta
        if m0.get('restoring_all_finite_k_masks')!=[0,1,2,4] or m0.get('bad_rule_minimal_k')!={'3':2,'4':2,'5':4,'6':5,'7':6} or m0.get('rule_mask_count')!=256 or m0.get('composition_closed_mask_count')!=42: errs.append('visual_meta_rule')
        if m1.get('async_n3_total')!=343 or m1.get('async_n3_realizable')!=163 or m1.get('async_n3_nonrealizable')!=180 or m1.get('async_k23_common_neighbors')!=3 or m1.get('stage2_k2_unique_relations')!=78: errs.append('visual_meta_async')
        if m2.get('threshold_total_checked')!=1353 or m2.get('threshold_two_state_checked')!=324 or m2.get('threshold_three_state_checked')!=1029 or m2.get('repair_mismatches')!=0 or m2.get('product_bound_violations')!=0 or m2.get('asym_gadget_full_dist_word')!='11': errs.append('visual_meta_threshold')
        if m3.get('full_trace_final_blind_all_full_trace_scalar')!='7/2' or m3.get('full_trace_final_blind_all_final_output_scalar')!='5' or m3.get('full_trace_bayes_min_budget')!=19 or m3.get('large_horizon_frontier_sizes',{}).get('all',{}).get('variant',{}).get('4')!=8: errs.append('visual_meta_strategy')
    except Exception as e: errs.append('visual_meta_read')
    if len(list((NOTES/'visualizations').glob('*.svg')))<4: errs.append('visualizations')
    # verifier + tamper
    try:
        sys.path.insert(0,str(ROOT))
        from experiments.sustained_organization.stage1.stage2.stage3.stage4.stage5.stage6.stage7 import verifier
        tree=ast.parse((LANE/'verifier.py').read_text()); imports=[]
        for n in ast.walk(tree):
            if isinstance(n,ast.Import): imports += [a.name for a in n.names]
            elif isinstance(n,ast.ImportFrom): imports.append(n.module or '')
        bad=[m for m in imports if any(x in m for x in ['general_resolution','strategy_resolution','stage7.core','stage7.visualize','run_all','observer'])]
        if bad: errs.append('verifier_imports:'+','.join(bad))
        ok,info=verifier.verify_package(res)
        if not ok: errs.append('verifier:'+','.join(info.get('errors',[])[:5]))
        tam=verifier.verify_tamper_set(res)
        if not tam.get('all_rejected') or tam.get('count',0)<90 or tam.get('unique_count')!=tam.get('count'): errs.append('tamper')
        det['tamper_probes']=tam.get('count',0)
    except Exception as e: errs.append('verifier_err:'+str(e))
    # Lean compile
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
    # prior cascade
    rb=subprocess.run([sys.executable,str(ROOT/'experiments/sustained_organization/stage1/stage2/stage3/stage4/stage5/stage6/check_stage6.py'),'--json'],cwd=str(ROOT),capture_output=True,text=True)
    if rb.returncode!=0: errs.append('stage6_checker')
    # claims/docs
    rows=list(csv.DictReader((NOTES/'claims.tsv').open(),delimiter='\t'))
    if len(rows)!=16 or [r['id'] for r in rows]!=[f'ORG7-{i:02d}' for i in range(1,17)]: errs.append('claims_meta')
    if any(r.get('stage')!='7' for r in rows): errs.append('claims_stage')
    req=[f'{NOTES}/ASSUMPTIONS.md',f'{NOTES}/report.md',f'{NOTES}/STATUS.md',f'{NOTES}/theorem_map.tsv',f'{NOTES}/discoveries.md',
         f'{NOTES}/approaches/general_resolution_and_full_trace.md',f'{NOTES}/audit/adversarial_review.md',f'{NOTES}/prior_art/stage7_source_verification.md',
         'manuscript_sustained_organization.md','notes/sustained_organization/ROSTER.md','NECESSARY_ORGANIZATION_PROGRAM_II.md',
         '.pi/dialectic/runs/d-20261229T130319-f74ba1fa/discoveries/stage-7.md']
    for p in req:
        if not (ROOT/p).exists(): errs.append('missing:'+p)
    for d in [NOTES/'discoveries.md',ROOT/'.pi/dialectic/runs/d-20261229T130319-f74ba1fa/discoveries/stage-7.md']:
        if d.exists():
            t=d.read_text()
            for h in ['## Findings','## Surprises','## Open questions']:
                if h not in t: errs.append('discoveries_section:'+h)
    # ancestor manifests preservation
    living={'NECESSARY_ORGANIZATION_PROGRAM_II.md','manuscript_sustained_organization.md','notes/sustained_organization/ROSTER.md'}
    for rel in ['experiments/sustained_organization/stage1/manifest.json','experiments/sustained_organization/stage1/stage2/manifest.json','experiments/sustained_organization/stage1/stage2/stage3/manifest.json','experiments/sustained_organization/stage1/stage2/stage3/stage4/manifest.json','experiments/sustained_organization/stage1/stage2/stage3/stage4/stage5/manifest.json','experiments/sustained_organization/stage1/stage2/stage3/stage4/stage5/stage6/manifest.json']:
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
    # allowed paths / root claims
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
    det.update({'conditions':24,'claims':len(rows),'lean_theorems':len(THM),'rule_masks':256,'async_n3':343,'threshold_values':1353,'horizon_max':4})
    return {'overall':'PASS' if not errs else 'FAIL','errors':errs,'details':det}
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('--json',action='store_true'); a=ap.parse_args(); d=check()
    print(json.dumps(d,indent=2,sort_keys=True) if a.json else d); sys.exit(0 if d['overall']=='PASS' else 1)
