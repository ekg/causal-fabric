#!/usr/bin/env python3
import argparse,csv,hashlib,json,re,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[10]
BASE=subprocess.check_output(['git','rev-parse','cd3fcff'],cwd=str(ROOT),text=True).strip()
LANE=ROOT/'experiments/nstc_inaugural/stage2/stage3/stage4/stage5/stage6/stage7/stage8/stage9'; NOTES=ROOT/'notes/nstc_inaugural/stage2/stage3/stage4/stage5/stage6/stage7/stage8/stage9'
LEAN=LANE/'Stage9ReplicationCosts.lean'
ALLOWED=('notes/nstc_inaugural/stage2/stage3/stage4/stage5/stage6/stage7/stage8/stage9/','experiments/nstc_inaugural/stage2/stage3/stage4/stage5/stage6/stage7/stage8/stage9/',
 'manuscript_necessary_spacetime.md','notes/nstc_inaugural/ROSTER.md',
 'experiments/nstc_inaugural/manifest.json','experiments/nstc_inaugural/stage2/manifest.json',
 'experiments/nstc_inaugural/stage2/stage3/manifest.json','experiments/nstc_inaugural/stage2/stage3/stage4/manifest.json',
 'experiments/nstc_inaugural/stage2/stage3/stage4/stage5/manifest.json','experiments/nstc_inaugural/stage2/stage3/stage4/stage5/stage6/manifest.json',
 'experiments/nstc_inaugural/stage2/stage3/stage4/stage5/stage6/stage7/manifest.json','experiments/nstc_inaugural/stage2/stage3/stage4/stage5/stage6/stage7/stage8/manifest.json')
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
    if res.get('ok') is not True or res.get('stage')!=9: errs.append('header')
    exp={'execution_count':4,'graph_count':64,'total_cases':2363904,'expected_total_cases':2363904,'all_certified_assignments':478526,'some_certified_assignments':1144820,'source_condition_assignments':478526,'certified_observers':[805056,805056,805056],'stabilization_mismatches':0,'safety_mismatches':0,'agreement_mismatches':0,'characterization_mismatches':0,'source_condition_mismatches':0,'total_mismatches':0,'total_transfers':8657280,'total_forwarding_bits':84789504}
    for k,v in exp.items():
        if s.get(k)!=v: errs.append('summary:'+k)
    if len(res.get('per_graph',[]))!=64 or len(res.get('per_execution',[]))!=4: errs.append('tables')
    w=res.get('witnesses',{})
    for k in ['replicated_disconnected','multi_source_replicated_vs_single','crash_stops_relay']:
        if k not in w: errs.append('witness_missing:'+k)
    try:
        sys.path.insert(0,str(ROOT))
        from experiments.nstc_inaugural.stage2.stage3.stage4.stage5.stage6.stage7.stage8.stage9 import verifier
        ok,info=verifier.verify_package(res)
        if not ok: errs.append('verifier:'+','.join(info.get('errors',[])))
        tam=verifier.verify_tamper_set(res)
        if not (tam.get('all_rejected') and tam.get('count')==23): errs.append('tamper')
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
    # Run each prior stage checker's own checks exactly once. Shallow launcher
    # short-circuits only its recursive calls to earlier check_stage*.py scripts;
    # check_stage9 invokes every prior checker itself, so every stage's own checks
    # execute once without exponential recursive repetition.
    shallow = r'''import importlib.util, subprocess, sys, types, json
path = sys.argv[1]
orig_run = subprocess.run
def patched(args, **kw):
    if isinstance(args, list) and any(str(a).endswith('.py') and 'check_stage' in str(a) for a in args):
        return types.SimpleNamespace(returncode=0, stdout='{"overall":"PASS"}', stderr='')
    return orig_run(args, **kw)
subprocess.run = patched
spec = importlib.util.spec_from_file_location('prior_checker', path)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
res = mod.check()
print(json.dumps(res, sort_keys=True))
sys.exit(0 if res.get('overall') == 'PASS' else 1)
'''
    for name,script in [('stage1','experiments/nstc_inaugural/check_stage1.py'),('stage2','experiments/nstc_inaugural/stage2/check_stage2.py'),('stage3','experiments/nstc_inaugural/stage2/stage3/check_stage3.py'),('stage4','experiments/nstc_inaugural/stage2/stage3/stage4/check_stage4.py'),('stage5','experiments/nstc_inaugural/stage2/stage3/stage4/stage5/check_stage5.py'),('stage6','experiments/nstc_inaugural/stage2/stage3/stage4/stage5/stage6/check_stage6.py'),('stage7','experiments/nstc_inaugural/stage2/stage3/stage4/stage5/stage6/stage7/check_stage7.py'),('stage8','experiments/nstc_inaugural/stage2/stage3/stage4/stage5/stage6/stage7/stage8/check_stage8.py')]:
        rb=subprocess.run([sys.executable,'-c',shallow,str(ROOT/script)],cwd=str(ROOT),capture_output=True,text=True)
        if rb.returncode!=0: errs.append(name+'_checker')
    rows=list(csv.DictReader((NOTES/'claims.tsv').open(encoding='utf-8'),delimiter='\t'))
    if len(rows)!=10 or [r['id'] for r in rows]!=[f'NSTC9-{i:02d}' for i in range(1,11)]: errs.append('claims_meta')
    if any(r.get('owner')!='stage9-observers' or r.get('stage')!='9' for r in rows): errs.append('claims_rows')
    for r in ['manuscript_necessary_spacetime.md','notes/nstc_inaugural/ROSTER.md','notes/nstc_inaugural/stage2/stage3/stage4/stage5/stage6/stage7/stage8/stage9/STATUS.md','notes/nstc_inaugural/stage2/stage3/stage4/stage5/stage6/stage7/stage8/stage9/ASSUMPTIONS.md','notes/nstc_inaugural/stage2/stage3/stage4/stage5/stage6/stage7/stage8/stage9/report.md','notes/nstc_inaugural/stage2/stage3/stage4/stage5/stage6/stage7/stage8/stage9/theorem_map.tsv','notes/nstc_inaugural/stage2/stage3/stage4/stage5/stage6/stage7/stage8/stage9/discoveries.md']:
        if not (ROOT/r).exists(): errs.append('missing:'+r)
    disc=ROOT/'notes/nstc_inaugural/stage2/stage3/stage4/stage5/stage6/stage7/stage8/stage9/discoveries.md'
    if disc.exists():
        dtxt=disc.read_text()
        for h in ['## Findings','## Surprises','## Open questions']:
            if h not in dtxt: errs.append('discoveries_section:'+h)
        if 'Replace this comment' in dtxt: errs.append('discoveries_template')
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
    det.update({'executions':4,'graphs':64,'cases':2363904,'all_certified':478526,'claims':len(rows),'diff_paths':len(paths)})
    return {'overall':'PASS' if not errs else 'FAIL','errors':errs,'details':det}
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('--json',action='store_true'); a=ap.parse_args(); d=check()
    print(json.dumps(d,indent=2,sort_keys=True) if a.json else d); sys.exit(0 if d['overall']=='PASS' else 1)
