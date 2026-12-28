#!/usr/bin/env python3
import argparse,csv,hashlib,json,re,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
BASE=subprocess.check_output(['git','rev-parse','a60a979'],cwd=str(ROOT),text=True).strip()
LANE=ROOT/'experiments/geometry_emergence/stage1'; NOTES=ROOT/'notes/geometry_emergence/stage1'
LEAN=LANE/'GeometryFoundations.lean'
ALLOWED=('NECESSARY_GEOMETRY_PROGRAM.md','manuscript_emergence_geometry.md','notes/geometry_emergence/','experiments/geometry_emergence/','.pi/dialectic/runs/d-20261228T150900-b0bb4f25/discoveries/stage-1.md')
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def check():
    errs=[]; det={}; mp=LANE/'manifest.json'
    if not mp.exists(): return {'overall':'FAIL','errors':['manifest_missing'],'details':{}}
    man=json.loads(mp.read_text())
    for d,w in man.get('doc_hashes',{}).items():
        if not (ROOT/d).exists() or sha(ROOT/d)!=w: errs.append('doc_hash:'+d)
    for r,w in man.get('source_sha256',{}).items():
        if not (ROOT/r).exists() or sha(ROOT/r)!=w: errs.append('source_hash:'+r)
    if man.get('claim_sha256')!=sha(NOTES/'claims.tsv'): errs.append('claim_hash')
    rp=LANE/'data/results.json'
    if not rp.exists(): return {'overall':'FAIL','errors':errs+['results_missing'],'details':det}
    res=json.loads(rp.read_text()); s=res.get('summary',{})
    if res.get('ok') is not True or res.get('stage')!=1 or res.get('baseline')!='a60a979': errs.append('header')
    exp={'blinded_cases':16,'blinded_scored':14,'blinded_correct':14,'relabel_invariant_all':True,'resource_rows':5,'first_path_gap_n':2,'first_ring_gap_n':4,'max_cover_1d_r2':5,'max_cover_2d_r1':5,'local_trace_same':True,'local_trace_active_1d':7,'local_trace_active_2d':25,'trace_sequential_states':5,'trace_prefix_closed':True,'observer_local_classes':1,'observer_cover_classes':2,'observer_full_classes':5}
    for k,v in exp.items():
        if s.get(k)!=v: errs.append('summary:'+k)
    try:
        sys.path.insert(0,str(ROOT))
        from experiments.geometry_emergence.stage1 import verifier
        ok,info=verifier.verify_package(res)
        if not ok: errs.append('verifier:'+','.join(info.get('errors',[])))
        tam=verifier.verify_tamper_set(res)
        if not (tam.get('all_rejected') and tam.get('count')==15): errs.append('tamper')
    except Exception as e: errs.append('verifier_err:'+str(e))
    if not LEAN.exists(): errs.append('lean_missing')
    else:
        src=LEAN.read_text(); clean=re.sub(r'/-.*?-/', '', src, flags=re.S); clean=re.sub(r'--[^\n]*','',clean)
        for tok in ['sorry','admit','native_decide','unsafe','axiom']:
            if re.search(r'\b'+tok+r'\b',clean): errs.append('forbidden:'+tok)
        for thm in ['localFlood_iff_reach','or_certificate_forces_reach','path3_not_reach_one','path3_no_depth_one_or_certificate','path3_depth_two_reaches_all']:
            if thm not in src: errs.append('lean_missing_thm:'+thm)
        rb=subprocess.run(['lake','env','lean',str(LEAN)],cwd=str(ROOT/'proofs/lean_mathlib'),capture_output=True,text=True)
        out=rb.stdout+rb.stderr
        if rb.returncode!=0 or 'error:' in out: errs.append('lean_compile')
        if 'sorryAx' in out: errs.append('sorryAx')
        for m in re.finditer(r"'([^']+)' depends on axioms:\s*\[(.*?)\]",out,flags=re.S):
            if {x.strip() for x in m.group(2).split(',') if x.strip()}-{'propext','Classical.choice','choice','Quot.sound'}: errs.append('bad_axioms')
    rows=list(csv.DictReader((NOTES/'claims.tsv').open(encoding='utf-8'),delimiter='\t'))
    if len(rows)!=10 or [r['id'] for r in rows]!=[f'GEOM1-{i:02d}' for i in range(1,11)]: errs.append('claims_meta')
    if any(r.get('stage')!='1' for r in rows): errs.append('claims_stage')
    req=['NECESSARY_GEOMETRY_PROGRAM.md','manuscript_emergence_geometry.md','notes/geometry_emergence/ROSTER.md',
      f'{NOTES}/ASSUMPTIONS.md',f'{NOTES}/report.md',f'{NOTES}/STATUS.md',f'{NOTES}/theorem_map.tsv',f'{NOTES}/discoveries.md',
      f'{NOTES}/prior_art/source_ledger.md',f'{NOTES}/approaches/blinded_lab.md',f'{NOTES}/audit/adversarial_review.md',f'{NOTES}/audit/adversarial_review_final.md',
      f'{NOTES}/directions/A_cellular_reconstruction.md',f'{NOTES}/directions/B_intrinsic_dimension.md',f'{NOTES}/directions/C_inverse_geometry.md',
      f'{NOTES}/directions/D_tensor_geometry.md',f'{NOTES}/directions/E_emergent_metric.md',f'{NOTES}/directions/F_observer_equivalence.md',
      f'{NOTES}/directions/G_coarse_graining.md',f'{NOTES}/directions/H_speculative_and_blinded_lab.md',
      '.pi/dialectic/runs/d-20261228T150900-b0bb4f25/discoveries/stage-1.md']
    for p in req:
        if not (ROOT/p).exists(): errs.append('missing:'+p)
    for d in [NOTES/'discoveries.md',ROOT/'.pi/dialectic/runs/d-20261228T150900-b0bb4f25/discoveries/stage-1.md']:
        if d.exists():
            t=d.read_text()
            for h in ['## Findings','## Surprises','## Open questions']:
                if h not in t: errs.append('discoveries_section:'+h)
            if 'Replace this comment' in t: errs.append('discoveries_template')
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
    det.update({'blinded_cases':16,'blinded_correct':14,'resource_rows':5,'observer_classes':[1,2,5],'claims':len(rows),'diff_paths':len(paths)})
    return {'overall':'PASS' if not errs else 'FAIL','errors':errs,'details':det}
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('--json',action='store_true'); a=ap.parse_args(); d=check()
    print(json.dumps(d,indent=2,sort_keys=True) if a.json else d); sys.exit(0 if d['overall']=='PASS' else 1)
