#!/usr/bin/env python3
import argparse,csv,hashlib,json,re,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[4]; BASE='ee622236'
LANE=ROOT/'experiments/sustained_organization/stage1/stage2'; NOTES=ROOT/'notes/sustained_organization/stage1/stage2'
LEAN=LANE/'Stage2Necessity.lean'
ALLOWED=('experiments/sustained_organization/','notes/sustained_organization/','NECESSARY_ORGANIZATION_PROGRAM_II.md','manuscript_sustained_organization.md','.pi/dialectic/runs/d-20261229T130319-f74ba1fa/discoveries/stage-2.md')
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
    exp={'family_instances':18688,'orbit_classes':2287,'encoding_invariant':True,'distinction_closed':6442,'static_viable':13418,'periodic_viable':6650,'repairable':9690,'generative':10286,'role_replaceability':8484,'min_components_all_props':2,'min_memory_bits_all_props':2,'min_comm_degree_all_props':1,'min_causal_depth_all_props':1,'min_shared_all_props':0,'necessity_failure_properties':6,'passive_unique_cases':9,'passive_ambiguous_cases':9,'passive_abstention_cases':0,'active_unique_cases':10,'active_ambiguous_cases':8,'active_abstention_cases':0,'active_cell_unique':271,'active_cell_compatible':17,'active_queries_used':25,'active_in_class_wrong':0,'adversarial_cases':12,'pair45_no_bounded_query':True,'pair45_classes_different':True,'adversarial_active_in_class_wrong':0}
    cc={f'{topo}_k{k}_d{d}':(1<<(k if k==2 else 2*k)) for topo in ('ring','complete') for k in (2,3,4) for d in (1,2)}
    # exact class sizes: 64/512/4096 per topology/depth
    cc={f'{topo}_k{k}_d{d}':{2:64,3:512,4:4096}[k] for topo in ('ring','complete') for k in (2,3,4) for d in (1,2)}
    if s.get('class_counts')!=cc: errs.append('class_counts')
    for k,v in exp.items():
        if s.get(k)!=v: errs.append('summary:'+k)
    try:
        sys.path.insert(0,str(ROOT))
        from experiments.sustained_organization.stage1.stage2 import verifier
        ok,info=verifier.verify_package(res)
        if not ok: errs.append('verifier:'+','.join(info.get('errors',[])))
        tam=verifier.verify_tamper_set(res)
        if not (tam.get('all_rejected') and tam.get('count')==35): errs.append('tamper')
    except Exception as e: errs.append('verifier_err:'+str(e))
    if not LEAN.exists(): errs.append('lean_missing')
    else:
        src=LEAN.read_text(); clean=re.sub(r'/-.*?-/', '', src, flags=re.S); clean=re.sub(r'--[^\n]*','',clean)
        for tok in ['sorry','admit','native_decide','unsafe','axiom']:
            if re.search(r'\b'+tok+r'\b',clean): errs.append('forbidden:'+tok)
        for thm in ['behavioralEquiv_trans','roleReplaceable_iff','finite_distinguishable_histories_card_le','resource_indexed_necessity','toggle_resource_lower_bound','duplicate_roles_replaceable','hide_unreachable_none','hidden_state_count_not_identifiable','redirected_step_equiv','redirected_residual_eq','role_replaceable_preserves_behavior']:
            if thm not in src: errs.append('lean_missing:'+thm)
        rb=subprocess.run(['lake','env','lean',str(LEAN)],cwd=str(ROOT/'proofs/lean_mathlib'),capture_output=True,text=True)
        out=rb.stdout+rb.stderr
        if rb.returncode!=0 or 'error:' in out: errs.append('lean_compile')
        if 'sorryAx' in out: errs.append('sorryAx')
        for m in re.finditer(r"'([^']+)' depends on axioms:\s*\[(.*?)\]",out,flags=re.S):
            if {x.strip() for x in m.group(2).split(',') if x.strip()}-{'propext','Classical.choice','choice','Quot.sound'}: errs.append('bad_axioms')
    # Stage 1 regression
    rb=subprocess.run([sys.executable,str(ROOT/'experiments/sustained_organization/stage1/check_stage1.py'),'--json'],cwd=str(ROOT),capture_output=True,text=True)
    if rb.returncode!=0: errs.append('stage1_checker')
    rows=list(csv.DictReader((NOTES/'claims.tsv').open(),delimiter='\t'))
    if len(rows)!=10 or [r['id'] for r in rows]!=[f'ORG2-{i:02d}' for i in range(1,11)]: errs.append('claims_meta')
    if any(r.get('stage')!='2' for r in rows): errs.append('claims_stage')
    req=[f'{NOTES}/ASSUMPTIONS.md',f'{NOTES}/report.md',f'{NOTES}/STATUS.md',f'{NOTES}/theorem_map.tsv',f'{NOTES}/discoveries.md',f'{NOTES}/approaches/adaptive_lab.md',f'{NOTES}/audit/adversarial_review.md','manuscript_sustained_organization.md','notes/sustained_organization/ROSTER.md','NECESSARY_ORGANIZATION_PROGRAM_II.md','.pi/dialectic/runs/d-20261229T130319-f74ba1fa/discoveries/stage-2.md']
    for p in req:
        if not (ROOT/p).exists(): errs.append('missing:'+p)
    svg=[x for x in (NOTES/'visualizations').glob('*.svg') if x.stat().st_size>200]
    if len(svg)<3: errs.append('visualizations')
    for d in [NOTES/'discoveries.md',ROOT/'.pi/dialectic/runs/d-20261229T130319-f74ba1fa/discoveries/stage-2.md']:
        if d.exists():
            t=d.read_text()
            for h in ['## Findings','## Surprises','## Open questions']:
                if h not in t: errs.append('discoveries_section:'+h)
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
    det.update({'instances':18688,'orbits':2287,'adaptive_active_unique':10,'pair45_no_bounded':True,'claims':len(rows),'visualizations':len(svg)})
    return {'overall':'PASS' if not errs else 'FAIL','errors':errs,'details':det}
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('--json',action='store_true'); a=ap.parse_args(); d=check()
    print(json.dumps(d,indent=2,sort_keys=True) if a.json else d); sys.exit(0 if d['overall']=='PASS' else 1)
