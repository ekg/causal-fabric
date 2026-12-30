#!/usr/bin/env python3
import argparse,ast,csv,hashlib,json,re,subprocess,sys
from pathlib import Path
ROOT=next(p for p in Path(__file__).resolve().parents if (p/'.git').exists()); BASE='17227950'
LANE=ROOT/'experiments/necessary_causal_geometry/stage1'
NOTES=ROOT/'notes/necessary_causal_geometry/stage1'
LEAN=LANE/'NecessaryCausalGeometry.lean'
ALLOWED=('experiments/necessary_causal_geometry/','notes/necessary_causal_geometry/','manuscript_necessary_causal_geometry.md','NECESSARY_CAUSAL_GEOMETRY_PROGRAM.md','.pi/dialectic/runs/d-20261230T115933-f4a8f192/discoveries/stage-1.md')
THM=['op_cone_lower_bound','observer_equiv_refl','dead_edge_operational_separation','ring_star_role_separation','finite_catalog_controls','supplied_not_recoverable']
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def check(prior=True):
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
    if res.get('ok') is not True or res.get('stage')!=1 or res.get('baseline')!=BASE: errs.append('header')
    if s.get('condition_count')!=10 or s.get('condition_status_counts')!={'counterexample':3,'open':1,'theorem':6}: errs.append('summary:conditions')
    if s.get('world_count')!=15 or s.get('hypothesis_world_count')!=9 or s.get('control_world_count')!=3 or s.get('unseen_world_count')!=3: errs.append('summary:worlds')
    if s.get('allowed_query_count')!=64 or s.get('heldout_query_count')!=768 or s.get('blinded_cases')!=12 or s.get('heldout_cells')!=9216 or s.get('in_class_cells')!=6912 or s.get('unseen_cells')!=2304: errs.append('summary:queries')
    lm=s.get('lab_metrics',{}); ic=lm.get('in_class',{}); un=lm.get('unseen_family_test',{})
    if ic.get('wrong_cells')!=0 or ic.get('predicted_cells')!=6606 or ic.get('abstained_cells')!=306 or ic.get('unique_recovery_cases')!=4 or ic.get('compatible_set_ambiguity_cases')!=5: errs.append('summary:in_class_metrics')
    if un.get('cases')!=3 or un.get('wrong_cells')!=123 or un.get('wrong_predictions_cases')!=2 or un.get('all_abstained_cases')!=1: errs.append('summary:unseen_metrics')
    if lm.get('unique_geometry_recovery_cases')!=6 or lm.get('geometry_compatible_ambiguity_cases')!=1 or lm.get('geometry_abstention_cases')!=5: errs.append('summary:geometry_metrics')
    if s.get('lab_leakage_all_pass') is not True: errs.append('summary:leakage')
    b=s.get('supplied_metric_baseline',{})
    if b.get('supplied_graph_distance')!=1 or b.get('operational_distance')!=3 or b.get('supplied_metric_prediction_wrong') is not True: errs.append('summary:supplied_baseline')
    c1=s.get('indistinguishable_pair_certificate',{})
    if c1.get('all_behavioral_queries_equal') is not True or c1.get('roles_differ') is not True or c1.get('supplied_edges_equal') is not False: errs.append('summary:pair_cert')
    c2=s.get('separating_group_certificate',{})
    if c2.get('public_signature_equal') is not True or c2.get('heldout_differing_cells')!=102: errs.append('summary:group_cert')
    if s.get('low_diameter_mimicry',{}).get('mimics_declared_subset') is not True: errs.append('summary:low_mimic')
    if s.get('all_worlds_operational_equals_dependency') is not True: errs.append('summary:op_dep')
    if s.get('lean_theorem_checks')!=THM: errs.append('summary:lean_names')
    if s.get('compatible_counts',{}).get('case_9')!=0 or s.get('compatible_counts',{}).get('case_10')!=1 or s.get('compatible_counts',{}).get('case_11')!=3: errs.append('summary:unseen_compatible')
    if len(list((NOTES/'visualizations').glob('*.svg')))<3: errs.append('visualizations')
    try:
        v0=NOTES/'visualizations'; meta={}
        for fn in ['causal_accessibility_controls.svg','blinded_lab_identifiability.svg','role_geometry_invariants.svg']:
            t=(v0/fn).read_text(); meta[fn]=json.loads(re.sub(r'&gt;','>',re.sub(r'&lt;','<',re.sub(r'&amp;','&',re.search(r'<metadata>(.*?)</metadata>',t).group(1)))))
        if meta['causal_accessibility_controls.svg'].get('world_count')!=15 or meta['causal_accessibility_controls.svg'].get('supplied_metric_baseline',{}).get('operational_distance')!=3: errs.append('visual_meta_access')
        for fn in ['causal_accessibility_controls.svg','blinded_lab_identifiability.svg','role_geometry_invariants.svg']:
            tt=(v0/fn).read_text()
            if '<title>' not in tt or '<desc>' not in tt or 'role="img"' not in tt or 'aria-label=' not in tt: errs.append('svg_accessibility:'+fn)
        if meta['blinded_lab_identifiability.svg'].get('lab_metrics',{}).get('in_class',{}).get('wrong_cells')!=0 or meta['blinded_lab_identifiability.svg'].get('indistinguishable_pair_certificate',{}).get('roles_differ') is not True: errs.append('visual_meta_lab')
        if meta['role_geometry_invariants.svg'].get('low_diameter_mimicry',{}).get('mimics_declared_subset') is not True: errs.append('visual_meta_roles')
    except Exception: errs.append('visual_meta_read')
    try:
        sys.path.insert(0,str(ROOT))
        from experiments.necessary_causal_geometry.stage1 import verifier
        tree=ast.parse((LANE/'verifier.py').read_text()); imports=[]
        for n in ast.walk(tree):
            if isinstance(n,ast.Import): imports += [a.name for a in n.names]
            elif isinstance(n,ast.ImportFrom): imports.append(n.module or '')
        bad=[m for m in imports if any(x in m for x in ['lab','core','catalog','generator','observer','evaluator','run_all'])]
        if bad: errs.append('verifier_imports:'+','.join(bad))
        ok,info=verifier.verify_package(res)
        if not ok: errs.append('verifier:'+','.join(info.get('errors',[])[:5]))
        tam=verifier.verify_tamper_set(res)
        if not tam.get('all_rejected') or tam.get('count',0)<80 or tam.get('unique_count')!=tam.get('count'): errs.append('tamper')
        cov=tam.get('coverage',{}); cats=tam.get('categories',{})
        if not (cov.get('open_frontiers',0)>=30 and cov.get('conditions',0)>=10 and cov.get('summary',0)>=20 and cov.get('visual_metadata',0)>=10 and cov.get('header',0)>=4): errs.append('tamper_coverage:'+str(cov))
        if not all(cats.get(k,0)>=5 for k in ('causal_accessibility','supplied_metric','controls','low_diameter','blinded_lab','roles','geometry_definitions')): errs.append('tamper_categories:'+str(cats))
        det.update({'tamper_probes':tam.get('count',0),'tamper_coverage':cov,'tamper_categories':cats})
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
    rows=list(csv.DictReader((NOTES/'claims.tsv').open(),delimiter='\t'))
    if len(rows)!=12 or [r['id'] for r in rows]!=[f'NRG1-{i:02d}' for i in range(1,13)]: errs.append('claims_meta')
    req=[str(NOTES/'ASSUMPTIONS.md'),str(NOTES/'report.md'),str(NOTES/'STATUS.md'),str(NOTES/'theorem_map.tsv'),str(NOTES/'discoveries.md'),
         str(NOTES/'approaches/stage1_lab.md'),str(NOTES/'audit/adversarial_review.md'),str(NOTES/'prior_art/source_ledger.md'),
         str(NOTES/'lanes/A_accessibility.md'),str(NOTES/'lanes/B_local_vs_low_diameter.md'),str(NOTES/'lanes/C_necessity_obstructions.md'),
         str(NOTES/'lanes/D_identifiability.md'),str(NOTES/'lanes/E_prior_art_transfer.md'),str(NOTES/'lanes/F_foundational_adversarial.md'),
         str(NOTES/'lanes/A_results.json'),str(NOTES/'lanes/B_results.json'),str(NOTES/'lanes/C_results.json'),str(NOTES/'lanes/D_results.json'),str(NOTES/'lanes/E_results.json'),str(NOTES/'lanes/F_results.json'),
         'manuscript_necessary_causal_geometry.md','NECESSARY_CAUSAL_GEOMETRY_PROGRAM.md','notes/necessary_causal_geometry/ROSTER.md',
         '.pi/dialectic/runs/d-20261230T115933-f4a8f192/discoveries/stage-1.md']
    for p in req:
        fp=ROOT/p
        if not fp.exists(): errs.append('missing:'+p)
        elif fp.stat().st_size<200 and p.endswith('.md'): errs.append('thin:'+p)
    for d in [NOTES/'discoveries.md',ROOT/'.pi/dialectic/runs/d-20261230T115933-f4a8f192/discoveries/stage-1.md']:
        if d.exists():
            t=d.read_text()
            for h in ['## Findings','## Surprises','## Open questions']:
                if h not in t: errs.append('discoveries_section:'+h)
    r=subprocess.run(['git','diff','--name-status',BASE,'--'],cwd=str(ROOT),capture_output=True,text=True)
    unt=subprocess.run(['git','ls-files','--others','--exclude-standard'],cwd=str(ROOT),capture_output=True,text=True).stdout.splitlines()
    paths=[]
    for line in r.stdout.splitlines(): paths.extend(line.split('\t')[1:])
    for p in paths+unt:
        if '__pycache__' in p or p.endswith('.pyc') or '.pytest_cache' in p: continue
        if not any(p.startswith(a) or p==a for a in ALLOWED): errs.append('disallowed_path:'+p)
    root_claims=subprocess.run(['git','show',BASE+':claims.tsv'],cwd=str(ROOT),capture_output=True).stdout
    if root_claims!=(ROOT/'claims.tsv').read_bytes(): errs.append('root_claims_changed')
    # previous artifacts preserved: manifest files under prior prefix unchanged relative baseline
    prior=subprocess.run(['git','diff','--name-status','--diff-filter=MDR',BASE,'--','experiments/sustained_organization','notes/sustained_organization','NECESSARY_ORGANIZATION_PROGRAM_II.md','manuscript_sustained_organization.md'],cwd=str(ROOT),capture_output=True,text=True).stdout.splitlines()
    if prior: errs.append('prior_artifacts_changed:'+','.join(prior[:5]))
    # Run preserved prior cascade on an exact baseline worktree (prior artifacts are byte-identical to BASE).
    import tempfile,shutil
    tmp=Path(tempfile.mkdtemp(prefix='nrg_prior_base_'))
    wt=tmp/'base'
    try:
        wa=subprocess.run(['git','worktree','add','--detach',str(wt),BASE],cwd=str(ROOT),capture_output=True,text=True)
        if wa.returncode!=0: errs.append('prior_worktree_add')
        else:
            # Preserve prior ignored .pi discovery notes and the shared Lake build cache for prior Lean checks.
            if (ROOT/'.pi').exists(): shutil.copytree(ROOT/'.pi',wt/'.pi')
            src_lake=ROOT/'proofs/lean_mathlib/.lake'
            if src_lake.exists():
                dst_lake=wt/'proofs/lean_mathlib/.lake'; dst_lake.mkdir(parents=True,exist_ok=True)
                import os
                for child in src_lake.iterdir():
                    os.symlink(child,dst_lake/child.name)
            rb=subprocess.run([sys.executable,str(wt/'experiments/sustained_organization/stage1/stage2/stage3/stage4/stage5/stage6/stage7/stage8/stage9/stage10/check_stage10.py'),'--json'],cwd=str(wt),capture_output=True,text=True,timeout=3600)
            if rb.returncode!=0: errs.append('stage10_checker_baseline:'+((rb.stdout+rb.stderr)[:500]))
            det['prior_cascade_scope']='exact baseline worktree '+BASE+' with prior .pi notes'
    finally:
        subprocess.run(['git','worktree','remove','--force',str(wt)],cwd=str(ROOT),capture_output=True)
        shutil.rmtree(tmp,ignore_errors=True)
    det.update({'conditions':10,'claims':len(rows),'lean_theorems':len(THM),'worlds':15,'unseen_worlds':3,'lab_cases':12,'tamper_probes':det.get('tamper_probes',0)})
    return {'overall':'PASS' if not errs else 'FAIL','errors':errs,'details':det}
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('--json',action='store_true'); a=ap.parse_args(); d=check()
    print(json.dumps(d,indent=2,sort_keys=True) if a.json else d); sys.exit(0 if d['overall']=='PASS' else 1)
