#!/usr/bin/env python3
import argparse, csv, hashlib, json, re, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
BASE = subprocess.check_output(['git', 'rev-parse', 'fd78f10'], cwd=str(ROOT), text=True).strip()
LEAN = ROOT / 'proofs/lean_mathlib/NecessarySpacetime/Inaugural.lean'
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def check():
    errs=[]; det={}
    mp=ROOT/'experiments/nstc_inaugural/manifest.json'
    if not mp.exists(): return {'overall':'FAIL','errors':['manifest_missing'],'details':{}}
    man=json.loads(mp.read_text())
    for k, rels in man.get('doc_hashes',{}).items():
        p=ROOT/k
        if not p.exists() or sha(p)!=rels: errs.append('doc_hash:'+k)
    for rel,want in man.get('source_sha256',{}).items():
        p=ROOT/rel
        if not p.exists() or sha(p)!=want: errs.append('source_hash:'+rel)
    # exact lab replay
    rb=subprocess.run([sys.executable,'experiments/nstc_inaugural/exact_lab/verifier.py','experiments/nstc_inaugural/exact_lab/data/results.json'],cwd=str(ROOT),capture_output=True,text=True)
    if rb.returncode!=0: errs.append('exact_lab_verifier_rc')
    try:
        d=json.loads(rb.stdout); det['exact_lab']=d.get('stats',{})
        if d.get('ok') is not True or d.get('errors'): errs.append('exact_lab_verifier_fail')
    except Exception as e: errs.append('exact_lab_json:'+str(e))
    # exact lab manifest exists
    if not (ROOT/'experiments/nstc_inaugural/exact_lab/manifest.json').exists(): errs.append('exact_lab_manifest_missing')
    # Lean audit
    if not LEAN.exists(): errs.append('lean_missing')
    else:
        src=LEAN.read_text(); clean=re.sub(r'/-.*?-/', '', src, flags=re.S); clean=re.sub(r'--[^\n]*','',clean)
        for tok in ['sorry','admit','native_decide','unsafe','axiom']:
            if re.search(r'\b'+tok+r'\b',clean): errs.append('lean_forbidden:'+tok)
        rb2=subprocess.run(['lake','env','lean',str(LEAN)],cwd=str(ROOT/'proofs/lean_mathlib'),capture_output=True,text=True)
        out=rb2.stdout+rb2.stderr
        if rb2.returncode!=0 or 'error:' in out: errs.append('lean_compile')
        if 'sorryAx' in out: errs.append('lean_sorryAx')
        for m in re.finditer(r"'([^']+)' depends on axioms:\s*\[(.*?)\]",out,flags=re.S):
            used={x.strip() for x in m.group(2).split(',') if x.strip()}
            if used-{'propext','Classical.choice','Quot.sound'}: errs.append('lean_bad_axioms')
    # required stage-1 artifacts
    req=['NECESSARY_SPACETIME_PROGRAM.md','manuscript_necessary_spacetime.md','notes/nstc_inaugural/ROSTER.md','notes/nstc_inaugural/synthesis/foundational_framework.md','notes/nstc_inaugural/critique/foundational_critique.md','proofs/lean_mathlib/NecessarySpacetime/README.md','experiments/nstc_inaugural/exact_lab/README.md','experiments/nstc_inaugural/exact_lab/report.md']
    for r in req:
        if not (ROOT/r).exists(): errs.append('missing:'+r)
    if 'Inaugural cycle not yet populated' in (ROOT/'manuscript_necessary_spacetime.md').read_text(): errs.append('manuscript_skeleton')
    if len(list((ROOT/'notes/nstc_inaugural/approaches').glob('*.md')))<5: errs.append('few_approach_memos')
    if len(list((ROOT/'notes/nstc_inaugural/approaches_fresh').glob('*.md')))<4: errs.append('few_fresh_memos')
    if len(list((ROOT/'notes/nstc_inaugural/prior_art').glob('*.md')))<2: errs.append('few_prior_art')
    # audit reports
    audit_dir=ROOT/'notes/nstc_inaugural/audit'
    if len(list(audit_dir.glob('*.md')))<1: errs.append('no_independent_audit')
    # claims
    cp=ROOT/'notes/nstc_inaugural/claims.tsv'; rows=list(csv.DictReader(cp.open(encoding='utf-8'),delimiter='\t'))
    if len(rows)!=10 or [r['id'] for r in rows]!=[f'NSTC1-{i:02d}' for i in range(1,11)]: errs.append('claims_meta')
    man_claim=man.get('claim_sha256')
    if man_claim!=sha(cp): errs.append('claim_hash')
    # additive preservation
    r=subprocess.run(['git','diff','--name-status',BASE,'--'],cwd=str(ROOT),capture_output=True,text=True)
    unt=subprocess.run(['git','ls-files','--others','--exclude-standard'],cwd=str(ROOT),capture_output=True,text=True).stdout.splitlines()
    paths=[]
    for line in r.stdout.splitlines():
        parts=line.split('\t'); paths.extend(parts[1:])
    allowed=('NECESSARY_SPACETIME_PROGRAM.md','manuscript_necessary_spacetime.md','notes/nstc_inaugural/','experiments/nstc_inaugural/','proofs/lean_mathlib/NecessarySpacetime/')
    for p in paths+unt:
        if '__pycache__' in p or p.endswith('.pyc') or '.pytest_cache' in p: continue
        if not any(p.startswith(a) for a in allowed): errs.append('disallowed_path:'+p)
    root_claims=subprocess.run(['git','show',BASE+':claims.tsv'],cwd=str(ROOT),capture_output=True).stdout
    if root_claims!=(ROOT/'claims.tsv').read_bytes(): errs.append('root_claims_changed')
    det.update({'claims':len(rows),'approach_memos':len(list((ROOT/'notes/nstc_inaugural/approaches').glob('*.md'))),
                'fresh_memos':len(list((ROOT/'notes/nstc_inaugural/approaches_fresh').glob('*.md'))),
                'prior_art':len(list((ROOT/'notes/nstc_inaugural/prior_art').glob('*.md'))),
                'audits':len(list(audit_dir.glob('*.md'))),'diff_paths':len(paths)})
    return {'overall':'PASS' if not errs else 'FAIL','errors':errs,'details':det}
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('--json',action='store_true'); a=ap.parse_args()
    d=check(); print(json.dumps(d,indent=2,sort_keys=True) if a.json else d); sys.exit(0 if d['overall']=='PASS' else 1)
