#!/usr/bin/env python3
import argparse, csv, hashlib, json, re, subprocess, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
BASE=subprocess.check_output(['git','rev-parse','ebb935f'],cwd=str(ROOT),text=True).strip()
LANE=ROOT/'experiments/nstc_inaugural/stage2'
LEAN=ROOT/'proofs/lean_mathlib/NecessarySpacetime/Stage2Observers.lean'
ALLOWED=('notes/nstc_inaugural/stage2/','experiments/nstc_inaugural/stage2/',
         'proofs/lean_mathlib/NecessarySpacetime/Stage2Observers.lean',
         'manuscript_necessary_spacetime.md','notes/nstc_inaugural/ROSTER.md','experiments/nstc_inaugural/manifest.json')
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def check():
    errs=[]; det={}; mp=LANE/'manifest.json'
    if not mp.exists(): return {'overall':'FAIL','errors':['manifest_missing'],'details':{}}
    man=json.loads(mp.read_text())
    for d,want in man.get('doc_hashes',{}).items():
        p=ROOT/d
        if not p.exists() or sha(p)!=want: errs.append('doc_hash:'+d)
    for rel,want in man.get('source_sha256',{}).items():
        p=ROOT/rel
        if not p.exists() or sha(p)!=want: errs.append('source_hash:'+rel)
    if man.get('claim_sha256')!=sha(ROOT/'notes/nstc_inaugural/stage2/claims.tsv'): errs.append('claim_hash')
    rp=LANE/'data/results.json'
    if not rp.exists(): errs.append('results_missing'); return {'overall':'FAIL','errors':errs,'details':det}
    res=json.loads(rp.read_text())
    if res.get('ok') is not True: errs.append('results_ok')
    b=res.get('baseline_stage1_reproduction',{})
    if [b.get('settings'),b.get('total_language_classes'),b.get('proper_language_classes'),b.get('total_worlds')]!=[15,3018,2366,13088]: errs.append('baseline')
    d=res.get('domain',{})
    if [d.get('observable_world_count'),d.get('silent_control_world_count'),d.get('total_domain_count')]!=[167,10,177]: errs.append('domain')
    o=res.get('observer_comparison',{}); obs=o.get('observers',{})
    exp={'full_language':97,'partial_prefix_last':75,'partial_adjacent_pairs':74,'partial_word_count':16,'local_cap0':21,'local_cap1':47,'local_cap2':57}
    if {k:v.get('class_count') for k,v in obs.items()}!=exp: errs.append('classes')
    if o.get('factoring_obstruction_checks',{}).get('all_zero_required') is not True: errs.append('obstruction')
    g=o.get('local_information_gain',{})
    if g.get('full_language_classes_split_by_local_cap2')!=24: errs.append('split')
    pair=g.get('same_language_pair_aab',{})
    if not (pair.get('cap0_equal') is True and pair.get('cap1_equal') is True and pair.get('cap2_equal') is False): errs.append('threshold_pair')
    if o.get('tight_resource_threshold',{}).get('threshold_cap_slots_per_target_event')!=2: errs.append('threshold')
    if not all(v.get('all_silent_controls_equal') is True for v in res.get('silent_controls',{}).get('observer_invariance',{}).values()): errs.append('silent_inv')
    sp=res.get('silent_controls',{}).get('property_variation_including_silent',{})
    if any(len(sp.get(p,[]))<2 for p in ('height','width','tick_layered')): errs.append('silent_props')
    sr=res.get('single_run_inference',{})
    exp_single={'aab':{'aab':6},'aab_aba':{'aab':6,'aba':7},'abc_acb_bac':{'abc':7,'acb':7,'bac':7}}
    for name,m in exp_single.items():
        for w,c in m.items():
            if sr.get(name,{}).get(w,{}).get('possible_world_count')!=c: errs.append('single:'+name+':'+w)
    if sr.get('silent_controls',{}).get('possible_world_count')!=10: errs.append('single_silent')
    try:
        sys.path.insert(0,str(ROOT))
        from experiments.nstc_inaugural.stage2 import verifier
        ok,info=verifier.verify_package(res)
        if not ok: errs.append('verifier:'+','.join(info.get('errors',[])))
        tam=verifier.verify_tamper_set(res)
        if not (tam.get('all_rejected') and tam.get('count')==22): errs.append('tamper')
    except Exception as e: errs.append('verifier_err:'+str(e))
    # Lean
    if not LEAN.exists(): errs.append('lean_missing')
    else:
        src=LEAN.read_text(); clean=re.sub(r'/-.*?-/', '', src, flags=re.S); clean=re.sub(r'--[^\n]*','',clean)
        for tok in ['sorry','admit','native_decide','unsafe','axiom']:
            if re.search(r'\b'+tok+r'\b',clean): errs.append('forbidden:'+tok)
        rb=subprocess.run(['lake','env','lean',str(LEAN)],cwd=str(ROOT/'proofs/lean_mathlib'),capture_output=True,text=True)
        out=rb.stdout+rb.stderr
        if rb.returncode!=0 or 'error:' in out: errs.append('lean_compile')
        if 'sorryAx' in out: errs.append('sorryAx')
        for m in re.finditer(r"'([^']+)' depends on axioms:\s*\[(.*?)\]",out,flags=re.S):
            if {x.strip() for x in m.group(2).split(',') if x.strip()}-{'propext','Classical.choice','Quot.sound'}: errs.append('bad_axioms')
    # claims
    rows=list(csv.DictReader((ROOT/'notes/nstc_inaugural/stage2/claims.tsv').open(encoding='utf-8'),delimiter='\t'))
    if len(rows)!=10 or [r['id'] for r in rows]!=[f'NSTC2-{i:02d}' for i in range(1,11)]: errs.append('claims_meta')
    if any(r.get('owner')!='stage2-observers' or r.get('stage')!='2' for r in rows): errs.append('claims_rows')
    # required docs/audit
    req=['manuscript_necessary_spacetime.md','notes/nstc_inaugural/stage2/STATUS.md','notes/nstc_inaugural/stage2/ASSUMPTIONS.md','notes/nstc_inaugural/stage2/report.md','notes/nstc_inaugural/stage2/audit/adversarial_review.md','notes/nstc_inaugural/stage2/audit/adversarial_review_final.md','notes/nstc_inaugural/stage2/audit/adversarial_review_final2.md']
    for r in req:
        if not (ROOT/r).exists(): errs.append('missing:'+r)
    # additive preservation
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
    det.update({'claims':len(rows),'observer_classes':exp,'split':24,'domain':177,'diff_paths':len(paths)})
    return {'overall':'PASS' if not errs else 'FAIL','errors':errs,'details':det}
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('--json',action='store_true'); a=ap.parse_args(); d=check(); print(json.dumps(d,indent=2,sort_keys=True) if a.json else d); sys.exit(0 if d['overall']=='PASS' else 1)
