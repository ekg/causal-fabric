#!/usr/bin/env python3
import argparse,ast,csv,hashlib,json,re,subprocess,sys
from pathlib import Path
ROOT=next(p for p in Path(__file__).resolve().parents if (p/'.git').exists()); BASE='013d7984'
LANE=ROOT/'experiments/necessary_causal_geometry/stage6'; NOTES=ROOT/'notes/necessary_causal_geometry/stage6'; LEAN=LANE/'NecessaryCausalGeometryStage6.lean'
ALLOWED=('experiments/necessary_causal_geometry/stage6/','notes/necessary_causal_geometry/stage6/','manuscript_necessary_causal_geometry.md','NECESSARY_CAUSAL_GEOMETRY_PROGRAM.md','.pi/dialectic/runs/d-20261230T115933-f4a8f192/discoveries/stage-6.md')
THM=['criterion_exact_fragment','fragment_edge_count_bound','pair_state_search_space_bound','untrusted_certificate_impossibility','untrusted_certificate_requires_abstention','authenticated_certificate_regime_soundness','authenticated_out_of_class_rejected','multi_input_not_fragment']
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
    if res.get('ok') is not True or res.get('stage')!=6 or res.get('baseline')!=BASE: errs.append('header')
    if s.get('condition_count')!=6 or s.get('condition_status_counts')!={'theorem':4,'counterexample':1,'open':1}: errs.append('summary:conditions')
    if s.get('structural_world_count')!=60 or s.get('fragment_world_count')!=16 or s.get('outside_fragment_world_count')!=44: errs.append('summary:structural_counts')
    if s.get('fragment_criterion_exact_all') is not True or s.get('nonbroadcast_cone_holds_all') is not True: errs.append('summary:criterion_flags')
    if s.get('control_centralized_count')!=16 or s.get('small_n_count')!=13 or s.get('broadcast_world_count')!=10 or s.get('minimal_failure_witness_count')!=92: errs.append('summary:sweep_counts')
    bc=s.get('boundary_counterexamples',{})
    if not (bc.get('broadcast_shortcut',{}).get('d_dep')==2 and bc.get('broadcast_shortcut',{}).get('d_op')==1 and bc.get('broadcast_shortcut',{}).get('witness')==['B']): errs.append('summary:boundary_broadcast')
    if not (bc.get('gate_conflict_delay',{}).get('d_dep')==3 and bc.get('gate_conflict_delay',{}).get('d_op')==4 and bc.get('gate_conflict_delay',{}).get('witness')==['1','2','3','3']): errs.append('summary:boundary_gate')
    if not (bc.get('outside_fragment_tight',{}).get('d_dep')==2 and bc.get('outside_fragment_tight',{}).get('d_op')==2 and bc.get('outside_fragment_tight',{}).get('in_fragment') is False): errs.append('summary:boundary_outside')
    si=s.get('signed_in_class',{}); sh=s.get('signed_heldout',{})
    if si!={'abstained_cells':17,'behavioral_membership_certified_cases':5,'cases':6,'continuum_version_spaces':3,'correct_cells':13,'predicted_cells':13,'rejected_uncertified_cases':1,'singleton_version_spaces':2,'total_cells':30,'wrong_cells':0}: errs.append('summary:signed_inclass')
    if sh!={'abstained_cells':45,'cases':9,'correct_cells':0,'out_of_class_detected_cases':9,'predicted_cells':0,'total_cells':45,'undetected_out_of_class_confident_cases':0,'wrong_cells':0}: errs.append('summary:signed_heldout')
    if s.get('signed_zero_wrong') is not True or s.get('signed_zero_undetected') is not True: errs.append('summary:signed_flags')
    nh=s.get('naive_heldout',{})
    if nh!={'abstained_cells':10,'cases':5,'correct_cells':11,'out_of_class_detected_cases':2,'predicted_cells':15,'total_cells':25,'undetected_out_of_class_confident_cases':3,'wrong_cells':4}: errs.append('summary:naive_heldout')
    if s.get('naive_wrong_total')!=4 or s.get('naive_zero_wrong') is not False or s.get('naive_undetected') is not False: errs.append('summary:naive_flags')
    ah=s.get('abstain_heldout',{})
    if ah!={'abstained_cells':25,'cases':5,'correct_cells':0,'out_of_class_detected_cases':0,'predicted_cells':0,'total_cells':25,'undetected_out_of_class_confident_cases':0,'wrong_cells':0}: errs.append('summary:abstain_heldout')
    if s.get('abstain_zero_wrong') is not True or s.get('abstain_zero_undetected_confident') is not True: errs.append('summary:abstain_flags')
    pairs=s.get('impossibility_pairs',[])
    if len(pairs)!=2 or not all(x.get('same_public_observation') is True and x.get('same_supplied_certificate') is True and 'leave_probability_state2' in x.get('differing_queries',[]) for x in pairs): errs.append('summary:impossibility')
    if len(s.get('trust_assumptions',{}))!=3: errs.append('summary:trust')
    disp=s.get('dispositions',{})
    for k in ['closed_form_structural_characterization','unfaithful_certificates','physical_lifts']:
        if k not in disp: errs.append('disposition:'+k)
    if disp.get('physical_lifts',{}).get('status')!='unresolved_unclaimed' or s.get('physical_lifts_status')!='UNCLAIMED_PRESERVED_STAGE5_SCOPE': errs.append('summary:physical_scope')
    if s.get('lean_theorem_checks')!=THM: errs.append('summary:lean_names')
    # visuals
    try:
        v0=NOTES/'visualizations'; names=['structural_criterion_boundary.svg','adversarial_calibration_regimes.svg','stage6_dispositions_scope.svg']
        if len(list(v0.glob('*.svg')))<3: errs.append('visualizations')
        for fn in names:
            t=(v0/fn).read_text()
            if '<title>' not in t or '<desc>' not in t or 'role="img"' not in t or 'aria-label=' not in t: errs.append('svg_accessibility:'+fn)
    except Exception as e: errs.append('visual_read:'+str(e))
    # verifier
    try:
        sys.path.insert(0,str(ROOT))
        from experiments.necessary_causal_geometry.stage6 import verifier
        tree=ast.parse((LANE/'verifier.py').read_text()); imports=[]
        for n in ast.walk(tree):
            if isinstance(n,ast.Import): imports += [a.name for a in n.names]
            elif isinstance(n,ast.ImportFrom): imports.append(n.module or '')
        bad=[m for m in imports if any(x in m for x in ['general_exact','calibration_broader','structural_characterization','adversarial_calibration','stage6.core','run_all','visualize'])]
        if bad: errs.append('verifier_imports:'+','.join(bad))
        ok,info=verifier.verify_package(res)
        if not ok: errs.append('verifier:'+','.join(info.get('errors',[])[:5]))
        tam=verifier.verify_tamper_set(res)
        if not tam.get('all_rejected') or tam.get('count',0)<450 or tam.get('unique_count')!=tam.get('count'): errs.append('tamper')
        cov=tam.get('coverage',{}); cats=tam.get('categories',{})
        if not (cov.get('open_frontiers',0)>=200 and cov.get('conditions',0)>=20 and cov.get('summary',0)>=40 and cov.get('header',0)>=4 and cov.get('visual_metadata',0)>=2): errs.append('tamper_coverage:'+str(cov))
        if not (cats.get('structural',0)>=100 and cats.get('criterion',0)>=5 and cats.get('boundary',0)>=15 and cats.get('centralized_small_n',0)>=2 and cats.get('adversarial',0)>=80 and cats.get('forged',0)>=20 and cats.get('withheld',0)>=10 and cats.get('signed',0)>=20 and cats.get('naive_abstain',0)>=20 and cats.get('disposition',0)>=5 and cats.get('physical',0)>=2 and cats.get('errata',0)>=1 and cats.get('lean',0)>=2): errs.append('tamper_categories:'+str(cats))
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
    if len(rows)!=6 or [r['id'] for r in rows]!=[f'NRG6-{i:02d}' for i in range(1,7)]: errs.append('claims_meta')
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
        if r.get('stage')!='6': errs.append('claims_stage:'+r['id'])
    # docs
    req=[str(NOTES/'ASSUMPTIONS.md'),str(NOTES/'report.md'),str(NOTES/'STATUS.md'),str(NOTES/'theorem_map.tsv'),str(NOTES/'discoveries.md'),
         str(NOTES/'dispositions.md'),str(NOTES/'evidence_record.md'),str(NOTES/'approaches/stage6_lab.md'),str(NOTES/'audit/adversarial_review.md'),
         str(NOTES/'prior_art/stage6_source_verification.md'),str(LANE/'dispositions.md'),str(LANE/'evidence_record.md'),
         'manuscript_necessary_causal_geometry.md','NECESSARY_CAUSAL_GEOMETRY_PROGRAM.md',
         '.pi/dialectic/runs/d-20261230T115933-f4a8f192/discoveries/stage-6.md']
    for p in req:
        fp=ROOT/p
        if not fp.exists(): errs.append('missing:'+p)
        elif fp.stat().st_size<200 and p.endswith('.md'): errs.append('thin:'+p)
    for d in [NOTES/'discoveries.md',ROOT/'.pi/dialectic/runs/d-20261230T115933-f4a8f192/discoveries/stage-6.md']:
        if d.exists():
            t=d.read_text()
            for h in ['## Findings','## Surprises','## Open questions']:
                if h not in t: errs.append('discoveries_section:'+h)
    dt=(NOTES/'dispositions.md').read_text() if (NOTES/'dispositions.md').exists() else ''
    for k in ['closed-form structural','unfaithful certificates','physical/quantum/gravity','Stage1-5 artifacts']:
        if k.lower() not in dt.lower(): errs.append('disposition_doc_missing:'+k)
    req_ev=(NOTES/'evidence_record.md').read_text() if (NOTES/'evidence_record.md').exists() else ''
    for k in ['structural_characterization.py','adversarial_calibration.py','560/560','check_stage6.py','stage-6.md','criterion_exact_fragment']:
        if k not in req_ev: errs.append('evidence_missing:'+k)
    # preservation / additive diff
    changed=subprocess.run(['git','diff','--name-status','--diff-filter=MDR',BASE,'--','experiments/necessary_causal_geometry/stage1','experiments/necessary_causal_geometry/stage2','experiments/necessary_causal_geometry/stage3','experiments/necessary_causal_geometry/stage4','experiments/necessary_causal_geometry/stage5','notes/necessary_causal_geometry/stage1','notes/necessary_causal_geometry/stage2','notes/necessary_causal_geometry/stage3','notes/necessary_causal_geometry/stage4','notes/necessary_causal_geometry/stage5','notes/necessary_causal_geometry/ROSTER.md','experiments/sustained_organization','notes/sustained_organization'],cwd=str(ROOT),capture_output=True,text=True).stdout.splitlines()
    if changed: errs.append('prior_changed:'+','.join(changed[:5]))
    for p in ['experiments/necessary_causal_geometry/stage1/manifest.json','experiments/necessary_causal_geometry/stage2/manifest.json','experiments/necessary_causal_geometry/stage3/manifest.json','experiments/necessary_causal_geometry/stage4/manifest.json','experiments/necessary_causal_geometry/stage5/manifest.json','claims.tsv']:
        old=subprocess.run(['git','show',BASE+':'+p],cwd=str(ROOT),capture_output=True).stdout
        if old!=(ROOT/p).read_bytes(): errs.append('baseline_byte_changed:'+p)
    r=subprocess.run(['git','diff','--name-status',BASE,'--'],cwd=str(ROOT),capture_output=True,text=True)
    unt=subprocess.run(['git','ls-files','--others','--exclude-standard'],cwd=str(ROOT),capture_output=True,text=True).stdout.splitlines()
    paths=[]
    for line in r.stdout.splitlines(): paths.extend(line.split('\t')[1:])
    for p in paths+unt:
        if '__pycache__' in p or p.endswith('.pyc') or '.pytest_cache' in p: continue
        if not any(p.startswith(a) or p==a for a in ALLOWED): errs.append('disallowed_path:'+p)
    det.update({'conditions':6,'claims':len(rows),'lean_theorems':len(THM),'structural_worlds':60,'adversarial_cases':len(res['open_frontiers']['adversarial_calibration']['raw']['adversarial_cases'])})
    return {'overall':'PASS' if not errs else 'FAIL','errors':errs,'details':det}
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('--json',action='store_true'); a=ap.parse_args(); d=check()
    print(json.dumps(d,indent=2,sort_keys=True) if a.json else d); sys.exit(0 if d['overall']=='PASS' else 1)
