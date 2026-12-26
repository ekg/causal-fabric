#!/usr/bin/env python3
"""Verify Round-27 inverse-realization lane: exact results, claims, Lean,
source provenance, historical preservation, and clean additive diff."""
from __future__ import annotations
import argparse, csv, hashlib, json, re, subprocess, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
PROJ=ROOT/'proofs/lean_mathlib'
LANE=ROOT/'experiments/round26_round27'
LEAN_REL='proofs/lean_mathlib/round26_metadata/Round27/CausalInverseRealization.lean'
BASE='190adb283122dc8f65b9e7c737542e999b4321b1'
ALLOWED_AXIOMS={'propext','Classical.choice','Quot.sound'}
FORBIDDEN=['sorry','admit','native_decide','unsafe','axiom']
EXPECTED_THEOREMS=56
KEY_STATEMENTS={
 'NecessaryOrganizationMathlib.Round27.CausalInverseRealization.Transducer.quotient_trace_mk':
   ['M.quotientTransducer.trace ⟦s⟧ w = M.trace s w'],
 'NecessaryOrganizationMathlib.Round27.CausalInverseRealization.Transducer.exact_prediction':
   ['M.ResidualEquiv s t ↔ ∀ (w : List α)','M.quotientTransducer.trace'],
 'NecessaryOrganizationMathlib.Round27.CausalInverseRealization.Transducer.quotient_observable':
   ['M.quotientTransducer.ResidualEquiv q r → q = r'],
 'NecessaryOrganizationMathlib.Round27.CausalInverseRealization.Transducer.reachable_quotient_minimal':
   ['Fintype.card M.reachTransducer.Quot ≤ Fintype.card N.State'],
 'NecessaryOrganizationMathlib.Round27.CausalInverseRealization.MooreExample.card_quotient_eq_two':
   ['Fintype.card','MooreExample.MM.Quot','= 2'],
 'NecessaryOrganizationMathlib.Round27.CausalInverseRealization.MooreExample.zero_one_not_residual':
   ['MooreExample.MM.ResidualEquiv'],
}
def sha(p:Path)->str: return hashlib.sha256(p.read_bytes()).hexdigest()
def strip_comments(t:str)->str:
    t=re.sub(r'/-.*?-/','',t,flags=re.S)
    return re.sub(r'--[^\n]*','',t)

def theorem_names(text:str)->list[str]:
    t=strip_comments(text); ns=[]; names=[]
    for line in t.splitlines():
        line=line.strip()
        m=re.match(r'namespace\s+([A-Za-z0-9_.]+)',line)
        if m: ns.append(m.group(1)); continue
        m=re.match(r'end\s+([A-Za-z0-9_.]+)?',line)
        if m:
            if m.group(1) and ns and ns[-1]==m.group(1): ns.pop()
            elif not m.group(1) and ns: ns.pop()
            continue
        m=re.match(r'(?:@\[[^\]]*\]\s*)?(?:theorem|lemma)\s+([A-Za-z0-9_\']+)',line)
        if m and not line.startswith('private '): names.append('.'.join(ns+[m.group(1)]))
    return names

def check_lean(errs:list, details:dict)->None:
    p=ROOT/LEAN_REL
    if not p.exists(): errs.append('lean_missing'); return
    src=p.read_text(); clean=strip_comments(src)
    for tok in FORBIDDEN:
        # match token boundary so declarations/strings in comments were removed
        if re.search(r'\b'+re.escape(tok)+r'\b',clean): errs.append(f'lean_forbidden:{tok}')
    names=theorem_names(src); details['lean_theorems']=len(names)
    if len(names)!=EXPECTED_THEOREMS: errs.append(f'lean_theorem_count:{len(names)}')
    tm_path=ROOT/'notes/round26_round27_theorem_map.tsv'
    tm=set()
    if tm_path.exists():
        for row in csv.DictReader(tm_path.open(newline='',encoding='utf-8'),delimiter='\t'):
            tm.add(row['theorem'])
    else: errs.append('theorem_map_missing')
    missing=[n for n in names if n not in tm]
    if missing: errs.append('theorem_map_missing_names:'+','.join(missing[:3]))
    # Standalone Mathlib Lean source: direct compilation under the Lake
    # environment.  It is stored under the allowed Round-26 metadata prefix
    # rather than the Round-26 library tree so the preserved Round-26 recursive
    # nonvacuity scan remains byte-reproducible at its historical count.
    rb=subprocess.run(['lake','env','lean',str(p)],cwd=str(PROJ),capture_output=True,text=True)
    if rb.returncode!=0 or 'error:' in (rb.stdout+rb.stderr):
        errs.append('lean_lake_build_failed'); details['lean_build_tail']=(rb.stdout+rb.stderr)[-800:]
    probe=[]
    for n in names:
        probe.append('--CHECK '+n)
        probe.append('#check @'+n)
        probe.append('#print axioms '+n)
    pp=Path('/tmp/round27_probe.lean'); pp.write_text(src+'\n\n'+'\n'.join(probe)+'\n')
    rp=subprocess.run(['lake','env','lean',str(pp)],cwd=str(PROJ),capture_output=True,text=True)
    pout=rp.stdout+rp.stderr
    if rp.returncode!=0: errs.append('lean_probe_failed:'+str(rp.returncode))
    if 'sorryAx' in pout: errs.append('lean_sorryAx')
    # Map axiom outputs; Lean prints each theorem as "'name' depends on axioms: [...]"
    # and each #check as "@name : ...".
    ax={}
    for m in re.finditer(r"'([^']+)' depends on axioms:\s*\[(.*?)\]",pout,flags=re.S):
        ax[m.group(1)]={x.strip() for x in m.group(2).split(',') if x.strip()}
    for n in names:
        if n not in ax:
            # allow genuinely axiom-free declarations if Lean printed the no-axioms line
            if n not in pout or 'does not depend on any axioms' not in pout:
                errs.append('lean_probe_missing:'+n)
    bad_axioms=[(n,sorted(used-ALLOWED_AXIOMS)) for n,used in ax.items() if used-ALLOWED_AXIOMS]
    if bad_axioms: errs.append('lean_bad_axioms:'+json.dumps(bad_axioms[:3]))
    check_ok=0
    for n,toks in KEY_STATEMENTS.items():
        mm=re.search(r'(?:^|\n)@?'+re.escape(n)+r'\s*:',pout)
        if mm is None:
            errs.append('lean_statement_missing_decl:'+n); continue
        pos=mm.start()
        # next declaration or axiom line bounds the #check output
        nxt=re.search(r'\n@',pout[pos+1:])
        axline=re.search(r"\n'"+re.escape(n)+r"' depends",pout[pos+1:])
        candidates=[]
        if nxt: candidates.append(pos+1+nxt.start())
        if axline: candidates.append(pos+1+axline.start())
        end=min(candidates) if candidates else min(len(pout),pos+4000)
        nb=' '.join(pout[pos:end].split())
        ok=True
        for tok in toks:
            if ' '.join(tok.split()) not in nb:
                ok=False; errs.append(f'lean_statement:{n}:missing:{tok}')
        if ok: check_ok+=1
    details['lean_statement_checks']=check_ok
    # nonvacuity evidence: both examples and exact two-class theorem must exist
    for tok in ['MooreExample.card_quotient_eq_two','MooreExample.one_two_residual','MooreExample.zero_one_not_residual',
                'MealyExample.one_two_residual','reachable_quotient_minimal']:
        if tok not in pout: errs.append('lean_nonvacuity_missing:'+tok)

def check_lane(errs:list, details:dict)->None:
    mp=LANE/'manifest.json'
    if not mp.exists(): errs.append('lane_manifest_missing'); return
    man=json.loads(mp.read_text())
    rp=LANE/man.get('results_file','data/results.json')
    if not rp.exists(): errs.append('lane_results_missing'); return
    if sha(rp)!=man.get('results_sha256') or rp.stat().st_size!=man.get('results_bytes'): errs.append('lane_results_hash')
    res=json.loads(rp.read_text())
    if res.get('summary',{}).get('failed_checks') or res.get('summary',{}).get('checks_passed')!=res.get('summary',{}).get('check_count'):
        errs.append('lane_checks_failed')
    for k,v in res.get('checks',{}).items():
        if not v.get('ok',False): errs.append('lane_check_failed:'+k)
    if len(res.get('checks',{}))!=11: errs.append('lane_check_count')
    for rel,want in man.get('source_sha256',{}).items():
        p=ROOT/rel
        if not p.exists() or sha(p)!=want: errs.append('lane_source_hash:'+rel)
    cp=LANE/'claims.tsv'
    if not cp.exists(): errs.append('lane_claims_missing'); return
    if sha(cp)!=man.get('claim_sha256'): errs.append('lane_claim_hash')
    rows=list(csv.DictReader(cp.open(newline='',encoding='utf-8'),delimiter='\t'))
    if len(rows)!=man.get('claim_count'): errs.append('lane_claim_count')
    ids=[r['id'] for r in rows]
    if len(ids)!=len(set(ids)): errs.append('lane_claim_ids_duplicate')
    for r in rows:
        if r.get('owner')!='round27-inverse' or r.get('round')!='27': errs.append('lane_claim_meta:'+r.get('id',''))
        if r.get('status') not in {'proved','independently reproduced','conjectural','refuted'}: errs.append('lane_claim_status:'+r.get('id',''))
    union=ROOT/'notes/round26_round27_claims_union.tsv'
    if not union.exists(): errs.append('claims_union_missing')
    else:
        urows=list(csv.DictReader(union.open(newline='',encoding='utf-8'),delimiter='\t'))
        norm=lambda rs:[{k:(r.get(k) or '').strip() for k in ['id','claim','status','evidence','source','assumptions','strongest_objection','owner','round']} for r in rs]
        if norm(urows)!=norm(rows): errs.append('claims_union_mismatch')
    details['lane_checks']=len(res.get('checks',{})); details['lane_claims']=len(rows)

def check_sources(errs:list, details:dict)->None:
    sp=ROOT/'sources/round26/round27/source_validation.json'
    if not sp.exists(): errs.append('source_validation_missing'); return
    d=json.loads(sp.read_text()); recs=d.get('records',[])
    if len(recs)!=12: errs.append('source_record_count:'+str(len(recs)))
    for r in recs:
        for k in ['id','citation','doi','url','verified_by','claims_supported','caveat']:
            if not r.get(k): errs.append('source_field:'+str(r.get('id',r)))+':'+k
    q=next((r for r in recs if r.get('id')=='S-SHALIZI-CRUTCHFIELD-2001'),None)
    if not q or hashlib.sha256(q.get('quote','').encode()).hexdigest()!=q.get('quote_sha256'):
        errs.append('source_quote_hash')
    if 'my3mwozlx9sk4g' not in json.dumps(d) or 'my3mxxit4ux710' not in json.dumps(d):
        errs.append('source_web_ids_missing')
    details['source_records']=len(recs)

def check_preservation(errs:list, details:dict)->None:
    try:
        subprocess.check_call(['git','merge-base','--is-ancestor',BASE,'HEAD'],cwd=str(ROOT),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    except Exception: errs.append('baseline_not_ancestor')
    try:
        rootcur=(ROOT/'claims.tsv').read_bytes()
        base=subprocess.check_output(['git','show',BASE+':claims.tsv'],cwd=str(ROOT))
        if rootcur!=base: errs.append('root_claims_modified')
        details['root_claim_rows']=max(0,len(rootcur.splitlines())-1)
    except Exception as e: errs.append('root_claims_error:'+str(e))
    try:
        diff=subprocess.check_output(['git','diff','--name-status',BASE,'--'],cwd=str(ROOT),text=True).splitlines()
    except Exception as e:
        errs.append('diff_error:'+str(e)); diff=[]
    allowed=('proofs/lean_mathlib/NecessaryOrganizationMathlib/Round26/','experiments/round26_','round26_tests/',
             'proofs/lean_mathlib/round26_metadata/','tools/check_round26_','tools/build_claims_round26.py',
             'tools/verify_round26_manifests.py','sources/round26/','notes/coordinator_round26.md',
             'notes/round26_','notes/independent_round26','manuscript_round26_',
             'report_round26.md','claims_round26.tsv','tools/run_tests_parallel.py')
    bad=[]
    for ln in diff:
        path=ln.split('\t')[-1]
        if not any(path.startswith(a) for a in allowed): bad.append(path)
    if bad: errs.append('historical_modified:'+','.join(bad[:5]))
    details['diff_paths']=len(diff)

def check_docs(errs:list, details:dict)->None:
    docs=['manuscript_round26_round27_realization.md','manuscript_round26_round27_inverse.md',
          'notes/round26_round27_report.md','notes/round26_round27_sources.md',
          'notes/round26_round27_STATUS.md','notes/round26_round27_adversarial.md',
          'notes/round26_round27_theorem_map.tsv',
          'notes/round26_round27_claims_union.tsv','sources/round26/round27/source_validation.json',
          'round26_tests/test_round27_contract.py']
    missing=[d for d in docs if not (ROOT/d).exists()]
    if missing: errs.append('docs_missing:'+','.join(missing))
    mm=LANE/'manifest.json'
    if mm.exists():
        man=json.loads(mm.read_text())
        dh=man.get('docs_sha256',{})
        if not dh: errs.append('docs_sha256_missing')
        for rel,want in dh.items():
            p=ROOT/rel
            if not p.exists() or sha(p)!=want: errs.append('docs_hash:'+rel)
        for d in docs:
            if d not in dh: errs.append('docs_not_hashed:'+d)
    details['docs_checked']=len(docs)

def check():
    errs=[]; details={}
    check_lane(errs,details)
    check_sources(errs,details)
    check_lean(errs,details)
    check_preservation(errs,details)
    check_docs(errs,details)
    return {'overall':'PASS' if not errs else 'FAIL','errors':errs,'details':details}

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--json',action='store_true'); a=ap.parse_args()
    out=check(); print(json.dumps(out,indent=2) if a.json else ('PASS '+json.dumps(out['details'],sort_keys=True) if out['overall']=='PASS' else 'FAIL '+'; '.join(out['errors'][:15])))
    return 0 if out['overall']=='PASS' else 1
if __name__=='__main__': sys.exit(main())
