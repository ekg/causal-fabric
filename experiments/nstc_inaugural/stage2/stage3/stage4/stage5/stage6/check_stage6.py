#!/usr/bin/env python3
import argparse,csv,hashlib,json,re,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[7]
BASE=subprocess.check_output(['git','rev-parse','1e55cbf'],cwd=str(ROOT),text=True).strip()
LANE=ROOT/'experiments/nstc_inaugural/stage2/stage3/stage4/stage5/stage6'; NOTES=ROOT/'notes/nstc_inaugural/stage2/stage3/stage4/stage5/stage6'
LEAN=LANE/'Stage6OnlineFairness.lean'
ALLOWED=('notes/nstc_inaugural/stage2/stage3/stage4/stage5/stage6/','experiments/nstc_inaugural/stage2/stage3/stage4/stage5/stage6/',
 'manuscript_necessary_spacetime.md','notes/nstc_inaugural/ROSTER.md',
 'experiments/nstc_inaugural/manifest.json','experiments/nstc_inaugural/stage2/manifest.json',
 'experiments/nstc_inaugural/stage2/stage3/manifest.json','experiments/nstc_inaugural/stage2/stage3/stage4/manifest.json',
 'experiments/nstc_inaugural/stage2/stage3/stage4/stage5/manifest.json')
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
    res=json.loads(rp.read_text())
    if res.get('ok') is not True or res.get('stage')!=6: errs.append('results_header')
    sm=res.get('summary',{}); es=res.get('optimized_encoding',{}).get('summary',{})
    if es.get('execution_count')!=10 or es.get('total_v1_bits')!=402 or es.get('total_v2_bits')!=291 or es.get('total_delta_v2_minus_v1_bits')!=-111 or es.get('total_independent_slot_payload_lower_bound_bits')!=22 or es.get('all_slot_optimal_within_declared_class') is not True: errs.append('enc_summary')
    if sm.get('omission_subsets_checked')!=518 or sm.get('omission_safety_failures')!=0 or sm.get('omission_stop_subsets')!=27 or sm.get('omission_no_stop_subsets')!=491 or sm.get('duplication_permutations')!=46081 or sm.get('duplication_all_stop') is not True or sm.get('duplication_all_safe') is not True or sm.get('churn_unsafe_without_epoch_tag') is not True: errs.append('summary')
    ch=res['fault_campaign']['churn_epoch']
    if ch.get('unsafe_same_roster_new_epoch') is not True or ch.get('epoch_tag_bits_per_report')!=1 or ch.get('total_epoch_tag_bits_K2')!=2: errs.append('churn')
    crash=res['fault_campaign']['crash_vs_slow']
    if crash.get('stop_condition_holds') is not False or crash.get('slow_vs_crash_indistinguishable') is not True: errs.append('crash')
    try:
        sys.path.insert(0,str(ROOT))
        from experiments.nstc_inaugural.stage2.stage3.stage4.stage5.stage6 import verifier
        ok,info=verifier.verify_package(res)
        if not ok: errs.append('verifier:'+','.join(info.get('errors',[])))
        tam=verifier.verify_tamper_set(res)
        if not (tam.get('all_rejected') and tam.get('count')==24): errs.append('tamper')
    except Exception as e: errs.append('verifier_err:'+str(e))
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
    for name,script in [('stage1','experiments/nstc_inaugural/check_stage1.py'),('stage2','experiments/nstc_inaugural/stage2/check_stage2.py'),('stage3','experiments/nstc_inaugural/stage2/stage3/check_stage3.py'),('stage4','experiments/nstc_inaugural/stage2/stage3/stage4/check_stage4.py'),('stage5','experiments/nstc_inaugural/stage2/stage3/stage4/stage5/check_stage5.py')]:
        rb=subprocess.run([sys.executable,script,'--json'],cwd=str(ROOT),capture_output=True,text=True)
        if rb.returncode!=0: errs.append(name+'_checker')
    rows=list(csv.DictReader((NOTES/'claims.tsv').open(encoding='utf-8'),delimiter='\t'))
    if len(rows)!=10 or [r['id'] for r in rows]!=[f'NSTC6-{i:02d}' for i in range(1,11)]: errs.append('claims_meta')
    if any(r.get('owner')!='stage6-observers' or r.get('stage')!='6' for r in rows): errs.append('claims_rows')
    for r in ['manuscript_necessary_spacetime.md','notes/nstc_inaugural/ROSTER.md','notes/nstc_inaugural/stage2/stage3/stage4/stage5/stage6/STATUS.md','notes/nstc_inaugural/stage2/stage3/stage4/stage5/stage6/ASSUMPTIONS.md','notes/nstc_inaugural/stage2/stage3/stage4/stage5/stage6/report.md','notes/nstc_inaugural/stage2/stage3/stage4/stage5/stage6/theorem_map.tsv']:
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
    det.update({'executions':10,'v1':402,'v2':291,'omission_subsets':518,'duplicate_perms':46081,'claims':len(rows),'diff_paths':len(paths)})
    return {'overall':'PASS' if not errs else 'FAIL','errors':errs,'details':det}
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('--json',action='store_true'); a=ap.parse_args(); d=check()
    print(json.dumps(d,indent=2,sort_keys=True) if a.json else d); sys.exit(0 if d['overall']=='PASS' else 1)
