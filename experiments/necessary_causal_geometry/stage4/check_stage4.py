#!/usr/bin/env python3
import argparse,ast,csv,hashlib,json,re,subprocess,sys
from pathlib import Path
ROOT=next(p for p in Path(__file__).resolve().parents if (p/'.git').exists()); BASE='ca2aa467'
LANE=ROOT/'experiments/necessary_causal_geometry/stage4'; NOTES=ROOT/'notes/necessary_causal_geometry/stage4'; LEAN=LANE/'NecessaryCausalGeometryStage4.lean'
ALLOWED=('experiments/necessary_causal_geometry/stage4/','notes/necessary_causal_geometry/stage4/','manuscript_necessary_causal_geometry.md','NECESSARY_CAUSAL_GEOMETRY_PROGRAM.md','.pi/dialectic/runs/d-20261230T115933-f4a8f192/discoveries/stage-4.md')
THM=['general_cone_bound','calibration_soundness','physical_lift_no_operational_identifiability']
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
    if res.get('ok') is not True or res.get('stage')!=4 or res.get('baseline')!=BASE: errs.append('header')
    if s.get('condition_count')!=6 or s.get('condition_status_counts')!={'theorem':4,'counterexample':1,'open':1}: errs.append('summary:conditions')
    if s.get('general_world_count')!=10 or s.get('positive_control_count')!=7 or s.get('conflict_world_count')!=3 or s.get('general_cone_all_hold') is not True or s.get('general_structural_ns_refuted') is not True: errs.append('summary:general')
    ic=s.get('calibration_in_class',{}); hf=s.get('calibration_heldout',{})
    if ic!={'abstained_cells':12,'behavioral_membership_certified_cases':6,'cases':6,'continuum_version_spaces':4,'correct_cells':12,'predicted_cells':12,'singleton_version_spaces':2,'total_cells':24,'wrong_cells':0}: errs.append('summary:cal_inclass')
    if hf!={'abstained_cells':16,'cases':4,'correct_cells':0,'out_of_class_detected_cases':4,'predicted_cells':0,'total_cells':16,'undetected_out_of_class_confident_cases':0,'wrong_cells':0}: errs.append('summary:cal_heldout')
    if s.get('calibration_table')!={'false_positive_in_class':0,'heldout_detected':4,'heldout_exact_membership_false':0,'heldout_valid_support_detected':2,'in_class_certified':6,'in_class_matched':6}: errs.append('summary:cal_table')
    if s.get('out_of_class_detection_rate')!='4/4' or s.get('zero_confident_wrong_heldout_predictions') is not True or s.get('undetected_out_of_class_confident_predictions')!=0 or s.get('all_behaviorally_out_of_class_disclosed_or_abstained') is not True: errs.append('summary:cal_detection')
    if s.get('all_membership_probes_certified') is not True or s.get('heldout_behaviorally_distinct_families') is not True: errs.append('summary:cal_probes')
    cert=s.get('nonidentifiability_certificate',{})
    if not (cert.get('public_observations_equal') is True and cert.get('hitting_truth_equal') is True and cert.get('exact_same_hitting_law_different_scale') is True and cert.get('leave_truth_differ')==['3/4','1/2']): errs.append('summary:cert')
    if s.get('physical_operational_pair_equal') is not True or s.get('physical_supplied_diff_pair') is not True or s.get('physical_scale_same_causal_order') is not True or s.get('physical_scale_diff_interval') is not True or s.get('physical_no_operational_function') is not True or s.get('physical_required_axioms_count',0)<6: errs.append('summary:physical')
    if 'SCOPED_NOT_CLAIMED' not in s.get('physical_disposition',''): errs.append('summary:physical_disposition')
    disp=s.get('dispositions',{})
    for k in ['general_all_parameter_geometry_beyond_templates','general_unbounded_hypothesis_class_calibration','physical_quantum_gravity_lifts','carried_stage3_findings_and_errata']:
        if k not in disp: errs.append('disposition:'+k)
    if s.get('lean_theorem_checks')!=THM: errs.append('summary:lean_names')
    # visuals
    try:
        v0=NOTES/'visualizations'; names=['general_network_boundary.svg','generic_template_calibration.svg','physical_lift_scope.svg']
        if len(list(v0.glob('*.svg')))<3: errs.append('visualizations')
        for fn in names:
            t=(v0/fn).read_text()
            if '<title>' not in t or '<desc>' not in t or 'role="img"' not in t or 'aria-label=' not in t: errs.append('svg_accessibility:'+fn)
    except Exception as e: errs.append('visual_read:'+str(e))
    # verifier
    try:
        sys.path.insert(0,str(ROOT))
        from experiments.necessary_causal_geometry.stage4 import verifier
        tree=ast.parse((LANE/'verifier.py').read_text()); imports=[]
        for n in ast.walk(tree):
            if isinstance(n,ast.Import): imports += [a.name for a in n.names]
            elif isinstance(n,ast.ImportFrom): imports.append(n.module or '')
        bad=[m for m in imports if any(x in m for x in ['general_networks','calibration','physical_lift','core','run_all','visualize'])]
        if bad: errs.append('verifier_imports:'+','.join(bad))
        ok,info=verifier.verify_package(res)
        if not ok: errs.append('verifier:'+','.join(info.get('errors',[])[:5]))
        tam=verifier.verify_tamper_set(res)
        if not tam.get('all_rejected') or tam.get('count',0)<160 or tam.get('unique_count')!=tam.get('count'): errs.append('tamper')
        cov=tam.get('coverage',{}); cats=tam.get('categories',{})
        if not (cov.get('open_frontiers',0)>=60 and cov.get('conditions',0)>=15 and cov.get('summary',0)>=20 and cov.get('header',0)>=4 and cov.get('visual_metadata',0)>=2): errs.append('tamper_coverage:'+str(cov))
        if not (cats.get('general_network',0)>=40 and cats.get('cone',0)>=10 and cats.get('calibration',0)>=30 and cats.get('lab_cert',0)>=10 and cats.get('physical',0)>=10 and cats.get('scope',0)>=5 and cats.get('errata',0)>=1 and cats.get('lean',0)>=1): errs.append('tamper_categories:'+str(cats))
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
    if len(rows)!=6 or [r['id'] for r in rows]!=[f'NRG4-{i:02d}' for i in range(1,7)]: errs.append('claims_meta')
    hdr=list(rows[0].keys()) if rows else []
    for col in ['condition_id','minimal_satisfying_witness','minimal_failing_witness','witness_minimality','status','claim']:
        if col not in hdr: errs.append('claims_col_missing:'+col)
    cond_ids=s.get('condition_ids',[]); cmap={c['id']:c for c in res.get('conditions',[])}
    if [r['condition_id'] for r in rows]!=cond_ids: errs.append('claims_condition_order')
    for r in rows:
        c=cmap.get(r.get('condition_id'))
        if c is None: errs.append('claims_condition_id:'+r.get('id','?')); continue
        if r.get('status')!=c.get('status'): errs.append('claims_status:'+r['id'])
        for col in ['minimal_satisfying_witness','minimal_failing_witness']:
            try: val=json.loads(r.get(col,'null'))
            except Exception: val=None
            if val!=c.get(col): errs.append(f'claims_witness:{r["id"]}:{col}')
        if not r.get('witness_minimality') or r.get('witness_minimality')!=c.get('witness_minimality'): errs.append('claims_minimality:'+r['id'])
        if r.get('stage')!='4': errs.append('claims_stage:'+r['id'])
    # docs
    req=[str(NOTES/'ASSUMPTIONS.md'),str(NOTES/'report.md'),str(NOTES/'STATUS.md'),str(NOTES/'theorem_map.tsv'),str(NOTES/'discoveries.md'),
         str(NOTES/'dispositions.md'),str(NOTES/'evidence_record.md'),str(NOTES/'approaches/stage4_lab.md'),str(NOTES/'audit/adversarial_review.md'),
         str(NOTES/'prior_art/stage4_source_verification.md'),'manuscript_necessary_causal_geometry.md','NECESSARY_CAUSAL_GEOMETRY_PROGRAM.md',
         '.pi/dialectic/runs/d-20261230T115933-f4a8f192/discoveries/stage-4.md']
    for p in req:
        fp=ROOT/p
        if not fp.exists(): errs.append('missing:'+p)
        elif fp.stat().st_size<200 and p.endswith('.md'): errs.append('thin:'+p)
    for d in [NOTES/'discoveries.md',ROOT/'.pi/dialectic/runs/d-20261230T115933-f4a8f192/discoveries/stage-4.md']:
        if d.exists():
            t=d.read_text()
            for h in ['## Findings','## Surprises','## Open questions']:
                if h not in t: errs.append('discoveries_section:'+h)
    # dispositions explicit all tension keys and nonempty
    dt=(NOTES/'dispositions.md').read_text() if (NOTES/'dispositions.md').exists() else ''
    for k in ['general all-parameter necessary geometry','General unbounded hypothesis-class calibration','Physical/quantum/gravity lifts','Stage-3 open frontier']:
        if k.lower() not in dt.lower(): errs.append('disposition_doc_missing:'+k)
    # preservation / additive diff
    changed=subprocess.run(['git','diff','--name-status','--diff-filter=MDR',BASE,'--','experiments/necessary_causal_geometry/stage1','experiments/necessary_causal_geometry/stage2','experiments/necessary_causal_geometry/stage3','notes/necessary_causal_geometry/stage1','notes/necessary_causal_geometry/stage2','notes/necessary_causal_geometry/stage3','notes/necessary_causal_geometry/ROSTER.md','experiments/sustained_organization','notes/sustained_organization'],cwd=str(ROOT),capture_output=True,text=True).stdout.splitlines()
    if changed: errs.append('prior_changed:'+','.join(changed[:5]))
    for p in ['experiments/necessary_causal_geometry/stage1/manifest.json','experiments/necessary_causal_geometry/stage2/manifest.json','experiments/necessary_causal_geometry/stage3/manifest.json','claims.tsv']:
        old=subprocess.run(['git','show',BASE+':'+p],cwd=str(ROOT),capture_output=True).stdout
        if old!=(ROOT/p).read_bytes(): errs.append('baseline_byte_changed:'+p)
    r=subprocess.run(['git','diff','--name-status',BASE,'--'],cwd=str(ROOT),capture_output=True,text=True)
    unt=subprocess.run(['git','ls-files','--others','--exclude-standard'],cwd=str(ROOT),capture_output=True,text=True).stdout.splitlines()
    paths=[]
    for line in r.stdout.splitlines(): paths.extend(line.split('\t')[1:])
    for p in paths+unt:
        if '__pycache__' in p or p.endswith('.pyc') or '.pytest_cache' in p: continue
        if not any(p.startswith(a) or p==a for a in ALLOWED): errs.append('disallowed_path:'+p)
    det.update({'conditions':6,'claims':len(rows),'lean_theorems':len(THM),'general_worlds':10,'calibration_cases':10})
    return {'overall':'PASS' if not errs else 'FAIL','errors':errs,'details':det}
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('--json',action='store_true'); a=ap.parse_args(); d=check()
    print(json.dumps(d,indent=2,sort_keys=True) if a.json else d); sys.exit(0 if d['overall']=='PASS' else 1)
