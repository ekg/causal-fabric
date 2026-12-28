#!/usr/bin/env python3
import argparse,csv,hashlib,json,re,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[9]
BASE=subprocess.check_output(['git','rev-parse','c54fd39'],cwd=str(ROOT),text=True).strip()
LANE=ROOT/'experiments/nstc_inaugural/stage2/stage3/stage4/stage5/stage6/stage7/stage8'; NOTES=ROOT/'notes/nstc_inaugural/stage2/stage3/stage4/stage5/stage6/stage7/stage8'
LEAN=LANE/'Stage8ObserverGraphs.lean'
ALLOWED=('notes/nstc_inaugural/stage2/stage3/stage4/stage5/stage6/stage7/stage8/','experiments/nstc_inaugural/stage2/stage3/stage4/stage5/stage6/stage7/stage8/',
 'manuscript_necessary_spacetime.md','notes/nstc_inaugural/ROSTER.md',
 'experiments/nstc_inaugural/manifest.json','experiments/nstc_inaugural/stage2/manifest.json',
 'experiments/nstc_inaugural/stage2/stage3/manifest.json','experiments/nstc_inaugural/stage2/stage3/stage4/manifest.json',
 'experiments/nstc_inaugural/stage2/stage3/stage4/stage5/manifest.json','experiments/nstc_inaugural/stage2/stage3/stage4/stage5/stage6/manifest.json',
 'experiments/nstc_inaugural/stage2/stage3/stage4/stage5/stage6/stage7/manifest.json')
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
    if res.get('ok') is not True or res.get('stage')!=8: errs.append('results_header')
    exp={'execution_count':10,'graph_count':64,'total_cases':4949248,'expected_total_cases':4949248,'stabilization_mismatches':0,'safety_mismatches':0,'agreement_mismatches':0,'characterization_mismatches':0,'source_condition_mismatches':0,'all_certified_assignments':291768,'some_certified_assignments':800490,'source_condition_assignments':291768,'certified_observers':[515472,515472,515472],'total_mismatches':0}
    for k,v in exp.items():
        if s.get(k)!=v: errs.append('summary:'+k)
    if len(res.get('per_graph',[]))!=64 or len(res.get('per_execution',[]))!=10: errs.append('tables')
    s7=res.get('stage7_reproduction',{})
    exp7={'total_assignments':77332,'local_A_stops':1814,'local_B_stops':1814,'both_local_stops':121,'either_local_stops':3507,'merged_stops':15141,'no_merged_stop':62191,'complementary_recovery':15020,'merged_only_no_forward':11634,'unsafe_certifications':0,'agreement_failures':0,'characterization_mismatches':0,'diagonal_subsets':518,'diagonal_stops':27,'diagonal_non_stops':491}
    if s7.get('counts')!=exp7 or s7.get('matches_stage7') is not True: errs.append('stage7')
    w=res.get('witnesses',{})
    for k in ['globally_complete_inaccessible_cut','necessary_post_certification_relay','unfair_starvation','replicated_disconnected_components']:
        if k not in w: errs.append('witness_missing:'+k)
    try:
        sys.path.insert(0,str(ROOT))
        from experiments.nstc_inaugural.stage2.stage3.stage4.stage5.stage6.stage7.stage8 import verifier
        ok,info=verifier.verify_package(res)
        if not ok: errs.append('verifier:'+','.join(info.get('errors',[])))
        tam=verifier.verify_tamper_set(res)
        if not (tam.get('all_rejected') and tam.get('count')==25): errs.append('tamper')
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
            if {x.strip() for x in m.group(2).split(',') if x.strip()}-{'propext','Classical.choice','choice','Quot.sound'}: errs.append('bad_axioms')
    for name,script in [('stage1','experiments/nstc_inaugural/check_stage1.py'),('stage2','experiments/nstc_inaugural/stage2/check_stage2.py'),('stage3','experiments/nstc_inaugural/stage2/stage3/check_stage3.py'),('stage4','experiments/nstc_inaugural/stage2/stage3/stage4/check_stage4.py'),('stage5','experiments/nstc_inaugural/stage2/stage3/stage4/stage5/check_stage5.py'),('stage6','experiments/nstc_inaugural/stage2/stage3/stage4/stage5/stage6/check_stage6.py'),('stage7','experiments/nstc_inaugural/stage2/stage3/stage4/stage5/stage6/stage7/check_stage7.py')]:
        rb=subprocess.run([sys.executable,script,'--json'],cwd=str(ROOT),capture_output=True,text=True)
        if rb.returncode!=0: errs.append(name+'_checker')
    rows=list(csv.DictReader((NOTES/'claims.tsv').open(encoding='utf-8'),delimiter='\t'))
    if len(rows)!=10 or [r['id'] for r in rows]!=[f'NSTC8-{i:02d}' for i in range(1,11)]: errs.append('claims_meta')
    if any(r.get('owner')!='stage8-observers' or r.get('stage')!='8' for r in rows): errs.append('claims_rows')
    for r in ['manuscript_necessary_spacetime.md','notes/nstc_inaugural/ROSTER.md','notes/nstc_inaugural/stage2/stage3/stage4/stage5/stage6/stage7/stage8/STATUS.md','notes/nstc_inaugural/stage2/stage3/stage4/stage5/stage6/stage7/stage8/ASSUMPTIONS.md','notes/nstc_inaugural/stage2/stage3/stage4/stage5/stage6/stage7/stage8/report.md','notes/nstc_inaugural/stage2/stage3/stage4/stage5/stage6/stage7/stage8/theorem_map.tsv']:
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
    det.update({'executions':10,'graphs':64,'cases':4949248,'all_certified':291768,'claims':len(rows),'diff_paths':len(paths)})
    return {'overall':'PASS' if not errs else 'FAIL','errors':errs,'details':det}
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('--json',action='store_true'); a=ap.parse_args(); d=check()
    print(json.dumps(d,indent=2,sort_keys=True) if a.json else d); sys.exit(0 if d['overall']=='PASS' else 1)
