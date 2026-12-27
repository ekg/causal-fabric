#!/usr/bin/env python3
import argparse, csv, hashlib, json, re, subprocess, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[4]
BASE=subprocess.check_output(['git','rev-parse','ecc6ff6'],cwd=str(ROOT),text=True).strip()
LANE=ROOT/'experiments/nstc_inaugural/stage2/stage3'
NOTES=ROOT/'notes/nstc_inaugural/stage2/stage3'
LEAN=LANE/'Stage3DistributedObservers.lean'
ALLOWED=('notes/nstc_inaugural/stage2/stage3/','experiments/nstc_inaugural/stage2/stage3/',
         'manuscript_necessary_spacetime.md','notes/nstc_inaugural/ROSTER.md',
         'experiments/nstc_inaugural/manifest.json','experiments/nstc_inaugural/stage2/manifest.json')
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
    if man.get('claim_sha256')!=sha(NOTES/'claims.tsv'): errs.append('claim_hash')
    rp=LANE/'data/results.json'
    if not rp.exists(): errs.append('results_missing'); return {'overall':'FAIL','errors':errs,'details':det}
    res=json.loads(rp.read_text())
    if res.get('ok') is not True or res.get('stage')!=3: errs.append('results_header')
    fs=res.get('finite_slice',{})
    if fs.get('execution_count')!=19 or fs.get('total_schedules_checked')!=1653 or fs.get('max_visible_events')!=6:
        errs.append('slice_meta')
    if fs.get('repair_matches_reference_all') is not True or fs.get('all_execution_schedules_checked') is not True:
        errs.append('slice_flags')
    names={e['name'] for e in fs.get('executions',[])}
    req={'chain_m%d'%m for m in range(1,6)}|{'fork_m%d'%m for m in range(1,6)}|{'converging_branches_m%d'%m for m in range(3,6)}|{'silent_chain_m%d'%m for m in range(2,6)}|{'single_source_two_silent_relays','redundant_silent_path_2'}
    if names!=req: errs.append('slice_names')
    w=res.get('indistinguishability_witnesses',{}).get('witnesses',[])
    if len(w)<6: errs.append('witnesses')
    try:
        sys.path.insert(0,str(ROOT))
        from experiments.nstc_inaugural.stage2.stage3 import verifier
        ok,info=verifier.verify_package(res)
        if not ok: errs.append('verifier:'+','.join(info.get('errors',[])))
        tam=verifier.verify_tamper_set(res)
        if not (tam.get('all_rejected') and tam.get('count')==25): errs.append('tamper')
    except Exception as e:
        errs.append('verifier_err:'+str(e))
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
    # earlier checkers
    for name,script in [('stage1','experiments/nstc_inaugural/check_stage1.py'),('stage2','experiments/nstc_inaugural/stage2/check_stage2.py')]:
        rb=subprocess.run([sys.executable,script,'--json'],cwd=str(ROOT),capture_output=True,text=True)
        if rb.returncode!=0: errs.append(name+'_checker')
    rows=list(csv.DictReader((NOTES/'claims.tsv').open(encoding='utf-8'),delimiter='\t'))
    if len(rows)!=10 or [r['id'] for r in rows]!=[f'NSTC3-{i:02d}' for i in range(1,11)]: errs.append('claims_meta')
    if any(r.get('owner')!='stage3-observers' or r.get('stage')!='3' for r in rows): errs.append('claims_rows')
    reqdocs=['manuscript_necessary_spacetime.md','notes/nstc_inaugural/ROSTER.md','notes/nstc_inaugural/stage2/stage3/STATUS.md','notes/nstc_inaugural/stage2/stage3/ASSUMPTIONS.md','notes/nstc_inaugural/stage2/stage3/report.md','notes/nstc_inaugural/stage2/stage3/audit/adversarial_review_stage3.md']
    for r in reqdocs:
        if not (ROOT/r).exists(): errs.append('missing:'+r)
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
    det.update({'executions':19,'schedules':1653,'max_visible':6,'claims':len(rows),'diff_paths':len(paths)})
    return {'overall':'PASS' if not errs else 'FAIL','errors':errs,'details':det}
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('--json',action='store_true'); a=ap.parse_args(); d=check()
    print(json.dumps(d,indent=2,sort_keys=True) if a.json else d); sys.exit(0 if d['overall']=='PASS' else 1)
