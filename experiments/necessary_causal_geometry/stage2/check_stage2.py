#!/usr/bin/env python3
import argparse,ast,csv,hashlib,json,re,subprocess,sys,tempfile,shutil,os
from pathlib import Path
ROOT=next(p for p in Path(__file__).resolve().parents if (p/'.git').exists()); BASE='771167a4'
LANE=ROOT/'experiments/necessary_causal_geometry/stage2'; NOTES=ROOT/'notes/necessary_causal_geometry/stage2'; LEAN=LANE/'NecessaryCausalGeometryStage2.lean'
ALLOWED=('experiments/necessary_causal_geometry/stage2/','notes/necessary_causal_geometry/stage2/','manuscript_necessary_causal_geometry.md','NECESSARY_CAUSAL_GEOMETRY_PROGRAM.md','.pi/dialectic/runs/d-20261230T115933-f4a8f192/discoveries/stage-2.md')
THM=['op_distance_lower_bound','operational_accessible_role_invariant','no_dep_path_no_operational_access','supplied_not_recoverable','observer_equiv_refl']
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
    if res.get('ok') is not True or res.get('stage')!=2 or res.get('baseline')!=BASE: errs.append('header')
    if s.get('condition_count')!=11 or s.get('condition_status_counts')!={'counterexample':4,'open':1,'theorem':6}: errs.append('summary:conditions')
    if s.get('world_count')!=25 or s.get('world_sizes')!=[3,4,5]: errs.append('summary:worlds')
    if s.get('coincidence_count')!=11 or s.get('counterexample_count')!=14: errs.append('summary:distances')
    ic=s.get('blinded_in_class',{}); hf=s.get('blinded_heldout_family',{})
    if ic.get('cases')!=9 or ic.get('total_cells')!=6912 or ic.get('predicted_cells')!=6912 or ic.get('wrong_cells')!=0 or ic.get('unique_class_cases')!=2 or ic.get('ambiguous_class_cases')!=7: errs.append('summary:in_class')
    if hf.get('cases')!=2 or hf.get('total_cells')!=1536 or hf.get('predicted_cells')!=768 or hf.get('abstained_cells')!=768 or hf.get('wrong_cells')!=0 or hf.get('out_of_class_detected_cases')!=1: errs.append('summary:heldout')
    if s.get('calibration_table')!={'exact_match_in_class':9,'exact_match_heldout':1,'no_match_in_class':0,'no_match_heldout':1}: errs.append('summary:calibration')
    if s.get('zero_confident_wrong_heldout') is not True or s.get('out_of_class_detection_rate')!='1/2': errs.append('summary:detection')
    if s.get('leakage_all_pass') is not True: errs.append('summary:leakage')
    st=s.get('stochastic_summary',{})
    if st.get('sto_repair_p1_2',{}).get('start_probability')!='6/7' or st.get('sto_repair_p2_3',{}).get('start_probability')!='12/13' or st.get('sto_repair_p1',{}).get('start_probability')!='1': errs.append('summary:stochastic')
    certs=s.get('nonidentifiability_certificates',[])
    if len(certs)!=2 or not all(c.get('all_query_behavior_equal') is True and c.get('supplied_edges_equal') is False for c in certs): errs.append('summary:certs')
    comm=s.get('commitment',{})
    if comm.get('committed_before_heldout_generation') is not True or s.get('generation_log_steps')!=['commit_observer_hypothesis_class','generate_heldout_parametric_families']: errs.append('summary:commitment')
    if s.get('lean_theorem_checks')!=THM: errs.append('summary:lean_names')
    # visual
    try:
        v0=NOTES/'visualizations'; names=['parametric_distance_families.svg','stochastic_controls.svg','blinded_commitment_calibration.svg']
        if len(list(v0.glob('*.svg')))<3: errs.append('visualizations')
        for fn in names:
            t=(v0/fn).read_text()
            if '<title>' not in t or '<desc>' not in t or 'role="img"' not in t or 'aria-label=' not in t: errs.append('svg_accessibility:'+fn)
        md=json.loads(re.sub(r'&gt;','>',re.sub(r'&lt;','<',re.sub(r'&amp;','&',re.search(r'<metadata>(.*?)</metadata>',(v0/names[0]).read_text()).group(1)))))
        if md.get('coincidence_count')!=11 or md.get('counterexample_count')!=14: errs.append('visual_meta_param')
        md3=json.loads(re.sub(r'&gt;','>',re.sub(r'&lt;','<',re.sub(r'&amp;','&',re.search(r'<metadata>(.*?)</metadata>',(v0/names[2]).read_text()).group(1)))))
        if md3.get('zero_confident_wrong_heldout') is not True or md3.get('calibration_table',{}).get('exact_match_in_class')!=9: errs.append('visual_meta_lab')
    except Exception as e: errs.append('visual_meta_read:'+str(e))
    # verifier
    try:
        sys.path.insert(0,str(ROOT))
        from experiments.necessary_causal_geometry.stage2 import verifier
        tree=ast.parse((LANE/'verifier.py').read_text()); imports=[]
        for n in ast.walk(tree):
            if isinstance(n,ast.Import): imports += [a.name for a in n.names]
            elif isinstance(n,ast.ImportFrom): imports.append(n.module or '')
        bad=[m for m in imports if any(x in m for x in ['families','generator','observer','evaluator','stage2.core','.lab','run_all','visualize'])]
        if bad: errs.append('verifier_imports:'+','.join(bad))
        ok,info=verifier.verify_package(res)
        if not ok: errs.append('verifier:'+','.join(info.get('errors',[])[:5]))
        tam=verifier.verify_tamper_set(res)
        if not tam.get('all_rejected') or tam.get('count',0)<120 or tam.get('unique_count')!=tam.get('count'): errs.append('tamper')
        cov=tam.get('coverage',{}); cats=tam.get('categories',{})
        if not (cov.get('open_frontiers',0)>=40 and cov.get('conditions',0)>=10 and cov.get('summary',0)>=20 and cov.get('visual_metadata',0)>=10 and cov.get('header',0)>=4): errs.append('tamper_coverage:'+str(cov))
        if not all(cats.get(k,0)>=3 for k in ('parametric_deviation','stochastic_repair','controls','blinded_lab','commitment')): errs.append('tamper_categories:'+str(cats))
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
    # claims/docs
    rows=list(csv.DictReader((NOTES/'claims.tsv').open(),delimiter='\t'))
    if len(rows)!=12 or [r['id'] for r in rows]!=[f'NRG2-{i:02d}' for i in range(1,13)]: errs.append('claims_meta')
    if any(r.get('stage')!='2' for r in rows): errs.append('claims_stage')
    req=[str(NOTES/'ASSUMPTIONS.md'),str(NOTES/'report.md'),str(NOTES/'STATUS.md'),str(NOTES/'theorem_map.tsv'),str(NOTES/'discoveries.md'),
         str(NOTES/'stage1_errata.md'),str(NOTES/'approaches/stage2_lab.md'),str(NOTES/'audit/adversarial_review.md'),str(NOTES/'prior_art/stage2_source_verification.md'),
         'manuscript_necessary_causal_geometry.md','NECESSARY_CAUSAL_GEOMETRY_PROGRAM.md','.pi/dialectic/runs/d-20261230T115933-f4a8f192/discoveries/stage-2.md']
    for p in req:
        fp=ROOT/p
        if not fp.exists(): errs.append('missing:'+p)
        elif fp.stat().st_size<200 and p.endswith('.md'): errs.append('thin:'+p)
    for d in [NOTES/'discoveries.md',ROOT/'.pi/dialectic/runs/d-20261230T115933-f4a8f192/discoveries/stage-2.md']:
        if d.exists():
            t=d.read_text()
            for h in ['## Findings','## Surprises','## Open questions']:
                if h not in t: errs.append('discoveries_section:'+h)
    # living docs errata corrections in force
    liv=(ROOT/'manuscript_necessary_causal_geometry.md').read_text()+(ROOT/'NECESSARY_CAUSAL_GEOMETRY_PROGRAM.md').read_text()
    for phrase in ['15 worlds','150 tamper','u02','confident wrong']:
        if phrase not in liv: errs.append('errata_living_missing:'+phrase)
    # Stage-1 byte identity and prior preservation
    changed=subprocess.run(['git','diff','--name-status','--diff-filter=MDR',BASE,'--','experiments/necessary_causal_geometry/stage1','notes/necessary_causal_geometry/stage1','notes/necessary_causal_geometry/ROSTER.md','experiments/sustained_organization','notes/sustained_organization','NECESSARY_ORGANIZATION_PROGRAM_II.md','manuscript_sustained_organization.md'],cwd=str(ROOT),capture_output=True,text=True).stdout.splitlines()
    if changed: errs.append('prior_artifacts_changed:'+','.join(changed[:5]))
    for p in ['experiments/necessary_causal_geometry/stage1/manifest.json','claims.tsv']:
        old=subprocess.run(['git','show',BASE+':'+p],cwd=str(ROOT),capture_output=True).stdout
        if old!=(ROOT/p).read_bytes(): errs.append('baseline_byte_changed:'+p)
    # additive allowed-path diff relative BASE (tracked changes + untracked)
    r=subprocess.run(['git','diff','--name-status',BASE,'--'],cwd=str(ROOT),capture_output=True,text=True)
    unt=subprocess.run(['git','ls-files','--others','--exclude-standard'],cwd=str(ROOT),capture_output=True,text=True).stdout.splitlines()
    paths=[]
    for line in r.stdout.splitlines(): paths.extend(line.split('\t')[1:])
    for p in paths+unt:
        if '__pycache__' in p or p.endswith('.pyc') or '.pytest_cache' in p: continue
        if not any(p.startswith(a) or p==a for a in ALLOWED): errs.append('disallowed_path:'+p)
    # prior Stage-1..10 cascade on exact preserved baseline worktree
    tmp=Path(tempfile.mkdtemp(prefix='nrg_s2_base_')); wt=tmp/'base'
    try:
        wa=subprocess.run(['git','worktree','add','--detach',str(wt),BASE],cwd=str(ROOT),capture_output=True,text=True)
        if wa.returncode!=0: errs.append('prior_worktree_add')
        else:
            if (ROOT/'.pi').exists(): shutil.copytree(ROOT/'.pi',wt/'.pi')
            src_lake=ROOT/'proofs/lean_mathlib/.lake'
            if src_lake.exists():
                dst_lake=wt/'proofs/lean_mathlib/.lake'; dst_lake.mkdir(parents=True,exist_ok=True)
                for child in src_lake.iterdir(): os.symlink(child,dst_lake/child.name)
            rb=subprocess.run([sys.executable,str(wt/'experiments/necessary_causal_geometry/stage1/check_stage1.py'),'--json'],cwd=str(wt),capture_output=True,text=True,timeout=3600)
            if rb.returncode!=0: errs.append('stage1_checker_baseline:'+((rb.stdout+rb.stderr)[:500]))
            det['prior_cascade_scope']='exact Stage-1 baseline worktree '+BASE+' (Stage1 checker + prior 1..10 cascade)'
    finally:
        subprocess.run(['git','worktree','remove','--force',str(wt)],cwd=str(ROOT),capture_output=True)
        shutil.rmtree(tmp,ignore_errors=True)
    det.update({'conditions':11,'claims':len(rows),'lean_theorems':len(THM),'worlds':25,'parametric_instances':25,'blinded_cases':11})
    return {'overall':'PASS' if not errs else 'FAIL','errors':errs,'details':det}
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('--json',action='store_true'); a=ap.parse_args(); d=check()
    print(json.dumps(d,indent=2,sort_keys=True) if a.json else d); sys.exit(0 if d['overall']=='PASS' else 1)
