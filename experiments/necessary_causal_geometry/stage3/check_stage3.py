#!/usr/bin/env python3
import argparse,ast,csv,hashlib,json,re,subprocess,sys,tempfile,shutil,os
from pathlib import Path
ROOT=next(p for p in Path(__file__).resolve().parents if (p/'.git').exists()); BASE='89ac7ec5'
LANE=ROOT/'experiments/necessary_causal_geometry/stage3'; NOTES=ROOT/'notes/necessary_causal_geometry/stage3'; LEAN=LANE/'NecessaryCausalGeometryStage3.lean'
ALLOWED=('experiments/necessary_causal_geometry/stage3/','notes/necessary_causal_geometry/stage3/','manuscript_necessary_causal_geometry.md','NECESSARY_CAUSAL_GEOMETRY_PROGRAM.md','.pi/dialectic/runs/d-20261230T115933-f4a8f192/discoveries/stage-3.md')
THM=['op_distance_lower_bound','supplied_graph_quantitative_gap','no_dep_path_no_operational_access','unbounded_class_nonrecoverability','operational_accessible_role_invariant']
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
    if res.get('ok') is not True or res.get('stage')!=3 or res.get('baseline')!=BASE: errs.append('header')
    if s.get('condition_count')!=10 or s.get('condition_status_counts')!={'counterexample':3,'open':1,'theorem':6}: errs.append('summary:conditions')
    if s.get('world_count')!=42 or s.get('all_formula_matches') is not True or s.get('formula_check_count')!=42 or s.get('dead_shortcut_gaps')!=[1,2,3,4]: errs.append('summary:formulas')
    if s.get('parameter_variant_count')!=12 or s.get('all_n_and_s_conditions_match') is not True or s.get('parameter_sweep_count')!=1680 or s.get('parameter_sweep_all_match') is not True or s.get('all_valid_class_members_not_detected') is not True: errs.append('summary:ns')
    if s.get('public_observation_schema') is not True: errs.append('summary:public_obs')
    if s.get('stochastic_model_count')!=13 or s.get('stochastic_all_formula_match') is not True or s.get('nondet_model_count')!=18 or s.get('nondet_guaranteed_count')!=6: errs.append('summary:stoch_nondet')
    ic=s.get('blinded_in_class',{}); hf=s.get('blinded_heldout_family',{})
    if ic!={'abstained_cells':21,'behavioral_membership_certified_cases':10,'cases':10,'continuum_version_spaces':7,'correct_cells':19,'predicted_cells':19,'singleton_version_spaces':3,'total_cells':40,'unique_hitting_predictions':10,'wrong_cells':0}: errs.append('summary:in_class')
    if hf!={'abstained_cells':16,'cases':4,'correct_cells':0,'out_of_class_detected_cases':4,'predicted_cells':0,'total_cells':16,'undetected_out_of_class_confident_cases':0,'wrong_cells':0}: errs.append('summary:heldout')
    if s.get('calibration_table')!={'false_positive_in_class':0,'heldout_detected':4,'heldout_exact_membership_false':0,'heldout_valid_support_detected':2,'in_class_certified':10,'in_class_matched':10}: errs.append('summary:calibration')
    if s.get('out_of_class_detection_rate')!='4/4' or s.get('zero_confident_wrong_heldout') is not True or s.get('undetected_out_of_class_confident_predictions')!=0 or s.get('all_behaviorally_out_of_class_disclosed_or_abstained') is not True or s.get('heldout_behaviorally_distinct_families') is not True: errs.append('summary:detection')
    if s.get('leakage_all_pass') is not True: errs.append('summary:leakage')
    cert=s.get('nonidentifiability_certificate',{})
    if cert.get('exact_same_hitting_law_different_scale') is not True or cert.get('ratios')!=['2','2']: errs.append('summary:cert')
    mem=s.get('heldout_membership_certificates',[])
    if len(mem)!=4 or not all(x.get('out_of_class_detected') is True and x.get('confident_predictions')==0 for x in mem) or sum(1 for x in mem if x.get('support_edges_valid_bd') is True and x.get('out_of_class_detected'))!=2: errs.append('summary:mem_cert')
    if s.get('commitment',{}).get('infinite_or_continuous') is not True or s.get('commitment',{}).get('committed_before_heldout_generation') is not True: errs.append('summary:commitment')
    if s.get('generation_log_steps')!=['commit_continuous_hypothesis_class','generate_heldout_continuous_lab_cases']: errs.append('summary:log')
    if s.get('lean_theorem_checks')!=THM: errs.append('summary:lean_names')
    # visuals
    try:
        v0=NOTES/'visualizations'; names=['all_n_distance_families.svg','stochastic_nondet_theorems.svg','continuous_blinded_coverage.svg']
        if len(list(v0.glob('*.svg')))<3: errs.append('visualizations')
        for fn in names:
            t=(v0/fn).read_text()
            if '<title>' not in t or '<desc>' not in t or 'role="img"' not in t or 'aria-label=' not in t: errs.append('svg_accessibility:'+fn)
        def meta(fn): return json.loads(re.sub(r'&gt;','>',re.sub(r'&lt;','<',re.sub(r'&amp;','&',re.search(r'<metadata>(.*?)</metadata>',(v0/fn).read_text()).group(1)))))
        if meta(names[0]).get('dead_shortcut_gaps')!=[1,2,3,4] or meta(names[0]).get('all_formula_matches') is not True: errs.append('visual_meta_formula')
        if meta(names[1]).get('nondet_guaranteed_count')!=6 or meta(names[1]).get('stochastic_model_count')!=13: errs.append('visual_meta_stoch')
        if meta(names[2]).get('calibration_table',{}).get('heldout_detected')!=4 or meta(names[2]).get('calibration_table',{}).get('in_class_matched')!=10 or meta(names[2]).get('zero_confident_wrong_heldout') is not True: errs.append('visual_meta_lab')
    except Exception as e: errs.append('visual_meta_read:'+str(e))
    # verifier
    try:
        sys.path.insert(0,str(ROOT))
        from experiments.necessary_causal_geometry.stage3 import verifier
        tree=ast.parse((LANE/'verifier.py').read_text()); imports=[]
        for n in ast.walk(tree):
            if isinstance(n,ast.Import): imports += [a.name for a in n.names]
            elif isinstance(n,ast.ImportFrom): imports.append(n.module or '')
        bad=[m for m in imports if any(x in m for x in ['families','generator','observer','evaluator','stage3.core','stage3.lab','run_all','visualize'])]
        if bad: errs.append('verifier_imports:'+','.join(bad))
        ok,info=verifier.verify_package(res)
        if not ok: errs.append('verifier:'+','.join(info.get('errors',[])[:5]))
        tam=verifier.verify_tamper_set(res)
        if not tam.get('all_rejected') or tam.get('count',0)<180 or tam.get('unique_count')!=tam.get('count'): errs.append('tamper')
        cov=tam.get('coverage',{}); cats=tam.get('categories',{})
        if not (cov.get('open_frontiers',0)>=50 and cov.get('conditions',0)>=15 and cov.get('summary',0)>=25 and cov.get('visual_metadata',0)>=15 and cov.get('header',0)>=4): errs.append('tamper_coverage:'+str(cov))
        if not (cats.get('all_n_formula',0)>=20 and cats.get('stochastic',0)>=4 and cats.get('nondet',0)>=4 and cats.get('blinded_lab',0)>=15 and cats.get('commitment',0)>=3 and cats.get('lean',0)>=2 and cats.get('errata',0)>=2): errs.append('tamper_categories:'+str(cats))
        det.update({'tamper_probes':tam.get('count',0),'tamper_coverage':cov,'tamper_categories':cats})
    except Exception as e: errs.append('verifier_err:'+str(e))
    # Lean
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
    # claims
    rows=list(csv.DictReader((NOTES/'claims.tsv').open(),delimiter='\t'))
    if len(rows)!=10 or [r['id'] for r in rows]!=[f'NRG3-{i:02d}' for i in range(1,11)]: errs.append('claims_meta')
    hdr=list(rows[0].keys()) if rows else []
    for col in ['condition_id','minimal_satisfying_witness','minimal_failing_witness','witness_minimality','status','claim']:
        if col not in hdr: errs.append('claims_col_missing:'+col)
    cond_ids=s.get('condition_ids',[]); cmap={c['id']:c for c in res.get('conditions',[])}
    if [r['condition_id'] for r in rows]!=cond_ids: errs.append('claims_condition_order')
    if len({r['condition_id'] for r in rows})!=len(rows): errs.append('claims_condition_duplicate')
    for r in rows:
        c=cmap.get(r.get('condition_id'))
        if c is None: errs.append('claims_condition_id:'+r.get('id','?')); continue
        if r.get('status')!=c.get('status'): errs.append('claims_status_mismatch:'+r['id'])
        for col in ['minimal_satisfying_witness','minimal_failing_witness']:
            try: val=json.loads(r.get(col,'null'))
            except Exception: val=None
            if val!=c.get(col): errs.append(f'claims_witness_mismatch:{r["id"]}:{col}')
        if not r.get('witness_minimality'): errs.append('claims_empty:'+r['id'])
        if r.get('witness_minimality')!=c.get('witness_minimality'): errs.append('claims_minimality_mismatch:'+r['id'])
        if r.get('stage')!='3': errs.append('claims_stage:'+r['id'])
    # docs
    req=[str(NOTES/'ASSUMPTIONS.md'),str(NOTES/'report.md'),str(NOTES/'STATUS.md'),str(NOTES/'theorem_map.tsv'),str(NOTES/'discoveries.md'),
         str(NOTES/'approaches/stage3_lab.md'),str(NOTES/'audit/adversarial_review.md'),str(NOTES/'prior_art/stage3_source_verification.md'),
         'manuscript_necessary_causal_geometry.md','NECESSARY_CAUSAL_GEOMETRY_PROGRAM.md','.pi/dialectic/runs/d-20261230T115933-f4a8f192/discoveries/stage-3.md']
    for p in req:
        fp=ROOT/p
        if not fp.exists(): errs.append('missing:'+p)
        elif fp.stat().st_size<200 and p.endswith('.md'): errs.append('thin:'+p)
    for d in [NOTES/'discoveries.md',ROOT/'.pi/dialectic/runs/d-20261230T115933-f4a8f192/discoveries/stage-3.md']:
        if d.exists():
            t=d.read_text()
            for h in ['## Findings','## Surprises','## Open questions']:
                if h not in t: errs.append('discoveries_section:'+h)
    # Stage1/2 byte identity and prior manifests/claims
    changed=subprocess.run(['git','diff','--name-status','--diff-filter=MDR',BASE,'--','experiments/necessary_causal_geometry/stage1','experiments/necessary_causal_geometry/stage2','notes/necessary_causal_geometry/stage1','notes/necessary_causal_geometry/stage2','notes/necessary_causal_geometry/ROSTER.md','experiments/sustained_organization','notes/sustained_organization'],cwd=str(ROOT),capture_output=True,text=True).stdout.splitlines()
    if changed: errs.append('prior_artifacts_changed:'+','.join(changed[:5]))
    for p in ['experiments/necessary_causal_geometry/stage1/manifest.json','experiments/necessary_causal_geometry/stage2/manifest.json','claims.tsv','manuscript_necessary_causal_geometry.md']:
        if p=='manuscript_necessary_causal_geometry.md': continue
        old=subprocess.run(['git','show',BASE+':'+p],cwd=str(ROOT),capture_output=True).stdout
        if old!=(ROOT/p).read_bytes(): errs.append('baseline_byte_changed:'+p)
    # allowed path diff
    r=subprocess.run(['git','diff','--name-status',BASE,'--'],cwd=str(ROOT),capture_output=True,text=True)
    unt=subprocess.run(['git','ls-files','--others','--exclude-standard'],cwd=str(ROOT),capture_output=True,text=True).stdout.splitlines()
    paths=[]
    for line in r.stdout.splitlines(): paths.extend(line.split('\t')[1:])
    for p in paths+unt:
        if '__pycache__' in p or p.endswith('.pyc') or '.pytest_cache' in p: continue
        if not any(p.startswith(a) or p==a for a in ALLOWED): errs.append('disallowed_path:'+p)
    # prior cascade on preserved Stage-2 baseline worktree
    tmp=Path(tempfile.mkdtemp(prefix='nrg_s3_base_')); wt=tmp/'base'
    try:
        wa=subprocess.run(['git','worktree','add','--detach',str(wt),BASE],cwd=str(ROOT),capture_output=True,text=True)
        if wa.returncode!=0: errs.append('prior_worktree_add')
        else:
            if (ROOT/'.pi').exists(): shutil.copytree(ROOT/'.pi',wt/'.pi')
            src_lake=ROOT/'proofs/lean_mathlib/.lake'
            if src_lake.exists():
                dst_lake=wt/'proofs/lean_mathlib/.lake'; dst_lake.mkdir(parents=True,exist_ok=True)
                for child in src_lake.iterdir(): os.symlink(child,dst_lake/child.name)
            rb=subprocess.run([sys.executable,str(wt/'experiments/necessary_causal_geometry/stage2/check_stage2.py'),'--json'],cwd=str(wt),capture_output=True,text=True,timeout=3600)
            if rb.returncode!=0: errs.append('stage2_checker_baseline:'+((rb.stdout+rb.stderr)[:500]))
            det['prior_cascade_scope']='exact Stage-2 baseline worktree '+BASE+' (Stage2 checker + Stage1 + prior 1..10 cascade)'
    finally:
        subprocess.run(['git','worktree','remove','--force',str(wt)],cwd=str(ROOT),capture_output=True)
        shutil.rmtree(tmp,ignore_errors=True)
    det.update({'conditions':10,'claims':len(rows),'lean_theorems':len(THM),'worlds':42,'stochastic_models':13,'nondet_models':18})
    return {'overall':'PASS' if not errs else 'FAIL','errors':errs,'details':det}
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('--json',action='store_true'); a=ap.parse_args(); d=check()
    print(json.dumps(d,indent=2,sort_keys=True) if a.json else d); sys.exit(0 if d['overall']=='PASS' else 1)
