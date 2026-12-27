#!/usr/bin/env python3
import argparse,csv,hashlib,json,re,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[6]
BASE=subprocess.check_output(['git','rev-parse','d6134de'],cwd=str(ROOT),text=True).strip()
LANE=ROOT/'experiments/nstc_inaugural/stage2/stage3/stage4/stage5'; NOTES=ROOT/'notes/nstc_inaugural/stage2/stage3/stage4/stage5'
LEAN=LANE/'Stage5OnlineClosure.lean'
ALLOWED=('notes/nstc_inaugural/stage2/stage3/stage4/stage5/','experiments/nstc_inaugural/stage2/stage3/stage4/stage5/',
 'manuscript_necessary_spacetime.md','notes/nstc_inaugural/ROSTER.md',
 'experiments/nstc_inaugural/manifest.json','experiments/nstc_inaugural/stage2/manifest.json',
 'experiments/nstc_inaugural/stage2/stage3/manifest.json','experiments/nstc_inaugural/stage2/stage3/stage4/manifest.json')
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
    if res.get('ok') is not True or res.get('stage')!=5: errs.append('results_header')
    fam=res.get('adversarial_family',{}); sm=res.get('summary',{})
    if fam.get('execution_count')!=10 or len(fam.get('executions',[]))!=10: errs.append('family_count')
    if sm.get('permutations_checked')!=42171 or sm.get('all_fair_schedules_stop') is not True or sm.get('all_safety_clear') is not True or sm.get('all_stop_outputs_correct') is not True: errs.append('summary_flags')
    if sm.get('closure_before_data_total_schedules')!=704 or sm.get('total_closure_bits')!=402 or sm.get('total_wait_all_bits')!=490 or sm.get('total_delta_bits')!=-88 or sm.get('total_delay_sum')!=-21583: errs.append('summary_numbers')
    imp=res.get('record_only_impossibility',{})
    if imp.get('record_only_state_equal') is not True or imp.get('A_reference_maximal_set')==imp.get('B_reference_maximal_set') or imp.get('A_delivered_capped')==imp.get('B_delivered_capped'): errs.append('record_only')
    mask=res.get('capped_insufficiency',{})
    if mask.get('stop_condition_holds') is not False or mask.get('capped_equality_holds') is not True or mask.get('exact_equality_holds') is not False: errs.append('masking')
    try:
        sys.path.insert(0,str(ROOT))
        from experiments.nstc_inaugural.stage2.stage3.stage4.stage5 import verifier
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
    for name,script in [('stage1','experiments/nstc_inaugural/check_stage1.py'),('stage2','experiments/nstc_inaugural/stage2/check_stage2.py'),('stage3','experiments/nstc_inaugural/stage2/stage3/check_stage3.py'),('stage4','experiments/nstc_inaugural/stage2/stage3/stage4/check_stage4.py')]:
        rb=subprocess.run([sys.executable,script,'--json'],cwd=str(ROOT),capture_output=True,text=True)
        if rb.returncode!=0: errs.append(name+'_checker')
    rows=list(csv.DictReader((NOTES/'claims.tsv').open(encoding='utf-8'),delimiter='\t'))
    if len(rows)!=10 or [r['id'] for r in rows]!=[f'NSTC5-{i:02d}' for i in range(1,11)]: errs.append('claims_meta')
    if any(r.get('owner')!='stage5-observers' or r.get('stage')!='5' for r in rows): errs.append('claims_rows')
    for r in ['manuscript_necessary_spacetime.md','notes/nstc_inaugural/ROSTER.md','notes/nstc_inaugural/stage2/stage3/stage4/stage5/STATUS.md','notes/nstc_inaugural/stage2/stage3/stage4/stage5/ASSUMPTIONS.md','notes/nstc_inaugural/stage2/stage3/stage4/stage5/report.md','notes/nstc_inaugural/stage2/stage3/stage4/stage5/theorem_map.tsv']:
        if not (ROOT/r).exists(): errs.append('missing:'+r)
    ms=(ROOT/'manuscript_necessary_spacetime.md').read_text()
    if '8 deadline executions' not in ms or '29 admissible' not in ms: errs.append('stage4_correction_missing')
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
    det.update({'executions':10,'permutations':42171,'claims':len(rows),'diff_paths':len(paths)})
    return {'overall':'PASS' if not errs else 'FAIL','errors':errs,'details':det}
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('--json',action='store_true'); a=ap.parse_args(); d=check()
    print(json.dumps(d,indent=2,sort_keys=True) if a.json else d); sys.exit(0 if d['overall']=='PASS' else 1)
