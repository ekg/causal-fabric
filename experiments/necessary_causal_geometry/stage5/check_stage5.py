#!/usr/bin/env python3
import argparse,ast,csv,hashlib,json,re,subprocess,sys
from pathlib import Path
ROOT=next(p for p in Path(__file__).resolve().parents if (p/'.git').exists()); BASE='6e810963'
LANE=ROOT/'experiments/necessary_causal_geometry/stage5'; NOTES=ROOT/'notes/necessary_causal_geometry/stage5'; LEAN=LANE/'NecessaryCausalGeometryStage5.lean'
ALLOWED=('experiments/necessary_causal_geometry/stage5/','notes/necessary_causal_geometry/stage5/','manuscript_necessary_causal_geometry.md','NECESSARY_CAUSAL_GEOMETRY_PROGRAM.md','.pi/dialectic/runs/d-20261230T115933-f4a8f192/discoveries/stage-5.md')
THM=['toggle_gate_reachability_exact','toggle_gate_reachability_sound_and_complete','certificate_calibration_soundness','certificate_out_of_class_rejected']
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
    if res.get('ok') is not True or res.get('stage')!=5 or res.get('baseline')!=BASE: errs.append('header')
    if s.get('condition_count')!=5 or s.get('condition_status_counts')!={'theorem':4,'open':1}: errs.append('summary:conditions')
    if s.get('general_world_count')!=35 or s.get('conflict_world_count')!=3 or s.get('parameter_sweep_count')!=32: errs.append('summary:counts')
    if s.get('conflict_reproduced') is not True or s.get('all_cone_bounds_hold') is not True or s.get('all_graph_exact') is not True: errs.append('summary:general_flags')
    if s.get('broadcast_world_count')!=8 or len(s.get('broadcast_shortcut_worlds',[]))!=8: errs.append('summary:broadcast')
    if s.get('structural_abstraction_name')!='toggle_gate_reachability_graph' or len(s.get('operator_parameters',[]))!=13: errs.append('summary:abstraction')
    cf=s.get('conflict_facts',[])
    if len(cf)!=3 or not all(x.get('n') in (4,5,6) and x.get('d_supplied')==3 and x.get('d_dependency')==3 and x.get('d_operational')==4 and x.get('d_graph')==4 and x.get('status')=='delayed' and x.get('witness')==['1','2','3','3'] for x in cf): errs.append('summary:conflict')
    ic=s.get('calibration_in_class',{}); hf=s.get('calibration_heldout',{})
    if ic!={'abstained_cells':12,'behavioral_membership_certified_cases':5,'cases':5,'continuum_version_spaces':3,'correct_cells':13,'predicted_cells':13,'singleton_version_spaces':2,'total_cells':25,'wrong_cells':0}: errs.append('summary:cal_inclass')
    if hf!={'abstained_cells':20,'cases':4,'correct_cells':0,'out_of_class_detected_cases':4,'predicted_cells':0,'total_cells':20,'undetected_out_of_class_confident_cases':0,'wrong_cells':0}: errs.append('summary:cal_heldout')
    if s.get('calibration_table')!={'false_positive_in_class':0,'heldout_detected':4,'heldout_exact_membership_false':0,'heldout_valid_support_detected':4,'in_class_certified':5,'in_class_matched':5}: errs.append('summary:cal_table')
    if s.get('out_of_class_detection_rate')!='4/4' or s.get('zero_confident_wrong_heldout_predictions') is not True or s.get('undetected_out_of_class_confident_predictions')!=0 or s.get('all_behaviorally_out_of_class_disclosed_or_abstained') is not True: errs.append('summary:cal_detection')
    if s.get('all_membership_probes_certified') is not True or s.get('heldout_behaviorally_distinct_families') is not True: errs.append('summary:cal_probes')
    cert=s.get('nonidentifiability_certificate',{})
    if not (cert.get('public_observations_equal') is True and cert.get('certificates_equal') is True and cert.get('hitting_truth_equal') is True and cert.get('exact_same_public_and_certificate_different_scale') is True and cert.get('leave_truth_differ')==['3/4','1/2']): errs.append('summary:cert')
    nonobs=s.get('not_observation_sound_evidence',[])
    if len(nonobs)!=2 or not all(x.get('public_observations_equal') is True and x.get('heldout_out_of_class_detected') is True and x.get('reason')=='scale_profile_prior_mismatch' for x in nonobs): errs.append('summary:not_obs_sound')
    if s.get('certificate_calibration_theorem',{}).get('verified') is not True: errs.append('summary:cert_theorem')
    disp=s.get('dispositions',{})
    for k in ['general_reachability_beyond_cone_conflict','calibration_beyond_observation_sound_classes','stage4_physical_lifts_and_agency','stage4_open_closed_form_and_unfaithful_certificates']:
        if k not in disp: errs.append('disposition:'+k)
    if disp.get('stage4_physical_lifts_and_agency',{}).get('status')!='explicitly_unresolved_unclaimed': errs.append('disposition:physical_status')
    if s.get('physical_lifts_status')!='UNCLAIMED_PRESERVED_STAGE4_SCOPE': errs.append('summary:physical_unclaimed')
    if s.get('lean_theorem_checks')!=THM: errs.append('summary:lean_names')
    # visuals
    try:
        v0=NOTES/'visualizations'; names=['exact_reachability_operator.svg','certificate_calibration_broader.svg','stage5_dispositions_scope.svg']
        if len(list(v0.glob('*.svg')))<3: errs.append('visualizations')
        for fn in names:
            t=(v0/fn).read_text()
            if '<title>' not in t or '<desc>' not in t or 'role="img"' not in t or 'aria-label=' not in t: errs.append('svg_accessibility:'+fn)
    except Exception as e: errs.append('visual_read:'+str(e))
    # verifier
    try:
        sys.path.insert(0,str(ROOT))
        from experiments.necessary_causal_geometry.stage5 import verifier
        tree=ast.parse((LANE/'verifier.py').read_text()); imports=[]
        for n in ast.walk(tree):
            if isinstance(n,ast.Import): imports += [a.name for a in n.names]
            elif isinstance(n,ast.ImportFrom): imports.append(n.module or '')
        bad=[m for m in imports if any(x in m for x in ['general_exact','calibration_broader','core','run_all','visualize'])]
        if bad: errs.append('verifier_imports:'+','.join(bad))
        ok,info=verifier.verify_package(res)
        if not ok: errs.append('verifier:'+','.join(info.get('errors',[])[:5]))
        tam=verifier.verify_tamper_set(res)
        if not tam.get('all_rejected') or tam.get('count',0)<300 or tam.get('unique_count')!=tam.get('count'): errs.append('tamper')
        cov=tam.get('coverage',{}); cats=tam.get('categories',{})
        if not (cov.get('open_frontiers',0)>=100 and cov.get('conditions',0)>=20 and cov.get('summary',0)>=30 and cov.get('header',0)>=4 and cov.get('visual_metadata',0)>=2): errs.append('tamper_coverage:'+str(cov))
        if not (cats.get('general_exact',0)>=80 and cats.get('conflict',0)>=50 and cats.get('graph_abstraction',0)>=20 and cats.get('calibration',0)>=50 and cats.get('valid_support',0)>=20 and cats.get('certificate',0)>=10 and cats.get('disposition',0)>=5 and cats.get('physical',0)>=2 and cats.get('errata',0)>=1 and cats.get('lean',0)>=1): errs.append('tamper_categories:'+str(cats))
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
    if len(rows)!=5 or [r['id'] for r in rows]!=[f'NRG5-{i:02d}' for i in range(1,6)]: errs.append('claims_meta')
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
        if r.get('stage')!='5': errs.append('claims_stage:'+r['id'])
    # docs
    req=[str(NOTES/'ASSUMPTIONS.md'),str(NOTES/'report.md'),str(NOTES/'STATUS.md'),str(NOTES/'theorem_map.tsv'),str(NOTES/'discoveries.md'),
         str(NOTES/'dispositions.md'),str(NOTES/'evidence_record.md'),str(NOTES/'approaches/stage5_lab.md'),str(NOTES/'audit/adversarial_review.md'),
         str(NOTES/'prior_art/stage5_source_verification.md'),'manuscript_necessary_causal_geometry.md','NECESSARY_CAUSAL_GEOMETRY_PROGRAM.md',
         '.pi/dialectic/runs/d-20261230T115933-f4a8f192/discoveries/stage-5.md']
    for p in req:
        fp=ROOT/p
        if not fp.exists(): errs.append('missing:'+p)
        elif fp.stat().st_size<200 and p.endswith('.md'): errs.append('thin:'+p)
    for d in [NOTES/'discoveries.md',ROOT/'.pi/dialectic/runs/d-20261230T115933-f4a8f192/discoveries/stage-5.md']:
        if d.exists():
            t=d.read_text()
            for h in ['## Findings','## Surprises','## Open questions']:
                if h not in t: errs.append('discoveries_section:'+h)
    dt=(NOTES/'dispositions.md').read_text() if (NOTES/'dispositions.md').exists() else ''
    for k in ['General operational reachability','Calibration beyond observation-sound','Physical/quantum/gravity','closed-form structural']:
        if k.lower() not in dt.lower(): errs.append('disposition_doc_missing:'+k)
    req_ev=(NOTES/'evidence_record.md').read_text() if (NOTES/'evidence_record.md').exists() else ''
    for k in ['general_exact.py','calibration_broader.py','340/340','check_stage5.py','stage-5.md']:
        if k not in req_ev: errs.append('evidence_missing:'+k)
    # preservation / additive diff
    changed=subprocess.run(['git','diff','--name-status','--diff-filter=MDR',BASE,'--','experiments/necessary_causal_geometry/stage1','experiments/necessary_causal_geometry/stage2','experiments/necessary_causal_geometry/stage3','experiments/necessary_causal_geometry/stage4','notes/necessary_causal_geometry/stage1','notes/necessary_causal_geometry/stage2','notes/necessary_causal_geometry/stage3','notes/necessary_causal_geometry/stage4','notes/necessary_causal_geometry/ROSTER.md','experiments/sustained_organization','notes/sustained_organization'],cwd=str(ROOT),capture_output=True,text=True).stdout.splitlines()
    if changed: errs.append('prior_changed:'+','.join(changed[:5]))
    for p in ['experiments/necessary_causal_geometry/stage1/manifest.json','experiments/necessary_causal_geometry/stage2/manifest.json','experiments/necessary_causal_geometry/stage3/manifest.json','experiments/necessary_causal_geometry/stage4/manifest.json','claims.tsv']:
        old=subprocess.run(['git','show',BASE+':'+p],cwd=str(ROOT),capture_output=True).stdout
        if old!=(ROOT/p).read_bytes(): errs.append('baseline_byte_changed:'+p)
    r=subprocess.run(['git','diff','--name-status',BASE,'--'],cwd=str(ROOT),capture_output=True,text=True)
    unt=subprocess.run(['git','ls-files','--others','--exclude-standard'],cwd=str(ROOT),capture_output=True,text=True).stdout.splitlines()
    paths=[]
    for line in r.stdout.splitlines(): paths.extend(line.split('\t')[1:])
    for p in paths+unt:
        if '__pycache__' in p or p.endswith('.pyc') or '.pytest_cache' in p: continue
        if not any(p.startswith(a) or p==a for a in ALLOWED): errs.append('disallowed_path:'+p)
    det.update({'conditions':5,'claims':len(rows),'lean_theorems':len(THM),'general_worlds':35,'calibration_cases':9})
    return {'overall':'PASS' if not errs else 'FAIL','errors':errs,'details':det}
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('--json',action='store_true'); a=ap.parse_args(); d=check()
    print(json.dumps(d,indent=2,sort_keys=True) if a.json else d); sys.exit(0 if d['overall']=='PASS' else 1)
