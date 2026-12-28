#!/usr/bin/env python3
import argparse,csv,hashlib,json,re,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[11]
BASE=subprocess.check_output(['git','rev-parse','b6f0bce'],cwd=str(ROOT),text=True).strip()
LANE=ROOT/'experiments/nstc_inaugural/stage2/stage3/stage4/stage5/stage6/stage7/stage8/stage9/stage10'
NOTES=ROOT/'notes/nstc_inaugural/stage2/stage3/stage4/stage5/stage6/stage7/stage8/stage9/stage10'
LEAN=LANE/'Stage10CrashSurvivors.lean'
ALLOWED=('notes/nstc_inaugural/stage2/stage3/stage4/stage5/stage6/stage7/stage8/stage9/','experiments/nstc_inaugural/stage2/stage3/stage4/stage5/stage6/stage7/stage8/stage9/',
 'manuscript_necessary_spacetime.md','notes/nstc_inaugural/ROSTER.md',
 '.pi/dialectic/runs/d-20261227T173941-42f8ce25/discoveries/stage-10.md',
 'experiments/nstc_inaugural/manifest.json','experiments/nstc_inaugural/stage2/manifest.json',
 'experiments/nstc_inaugural/stage2/stage3/manifest.json','experiments/nstc_inaugural/stage2/stage3/stage4/manifest.json',
 'experiments/nstc_inaugural/stage2/stage3/stage4/stage5/manifest.json','experiments/nstc_inaugural/stage2/stage3/stage4/stage5/stage6/manifest.json',
 'experiments/nstc_inaugural/stage2/stage3/stage4/stage5/stage6/stage7/manifest.json','experiments/nstc_inaugural/stage2/stage3/stage4/stage5/stage6/stage7/stage8/manifest.json',
 'experiments/nstc_inaugural/stage2/stage3/stage4/stage5/stage6/stage7/stage8/stage9/manifest.json')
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
    if res.get('ok') is not True or res.get('stage')!=10: errs.append('header')
    exp={'execution_count':4,'graph_count':64,'no_crash_cases':2363904,'no_crash_all_certified':478526,'no_crash_some_certified':1144820,'no_crash_certified_observers':[805056,805056,805056],'no_crash_transfers':8657280,'no_crash_bits':84789504,'timezero_cases':7091712,'all_survivors_certified_total':612480,'some_survivors_certified_total':1519104,'source_condition_assignments_total':612480,'source_condition_mismatches':0,'safety_mismatches':0,'agreement_mismatches':0,'characterization_mismatches':0,'stabilization_mismatches':0,'suffix_transfers_total':8657280,'suffix_bits_total':84789504,'universal_assignments':8846,'universal_conjecture_mismatches':0,'precrash_distinct_graph_states':{'empty_single_producer':512,'empty_all_two_producers':4096},'precrash_instances_state_crash':{'empty_single_producer':2832,'empty_all_two_producers':43410},'precrash_mismatches':0,'precrash_universal_vs_timezero_mismatches':0,'precrash_cost_mismatches':0,'precrash_safety_mismatches':0,'precrash_agreement_mismatches':0,'precrash_characterization_mismatches':0,'precrash_stabilization_mismatches':0,'precrash_prefix_transfers_total':52776,'precrash_suffix_transfers_total':19320,'precrash_total_transfers_total':72096,'precrash_total_bits_total':572448,'total_mismatches':0}
    for k,v in exp.items():
        if s.get(k)!=v: errs.append('summary:'+k)
    if len(res.get('per_graph',[]))!=64 or len(res.get('per_execution',[]))!=4: errs.append('tables')
    w=res.get('witnesses',{})
    for k in ['crash_before_onward_delivery','crash_after_onward_delivery','crash_timezero_observer1']:
        if k not in w: errs.append('witness_missing:'+k)
    try:
        sys.path.insert(0,str(ROOT))
        from experiments.nstc_inaugural.stage2.stage3.stage4.stage5.stage6.stage7.stage8.stage9.stage10 import verifier
        ok,info=verifier.verify_package(res)
        if not ok: errs.append('verifier:'+','.join(info.get('errors',[])))
        tam=verifier.verify_tamper_set(res)
        if not (tam.get('all_rejected') and tam.get('count')==33): errs.append('tamper')
    except Exception as e: errs.append('verifier_err:'+str(e))
    if not LEAN.exists(): errs.append('lean_missing')
    else:
        src=LEAN.read_text(); clean=re.sub(r'/-.*?-/', '', src, flags=re.S); clean=re.sub(r'--[^\n]*','',clean)
        for tok in ['sorry','admit','native_decide','unsafe','axiom']:
            if re.search(r'\b'+tok+r'\b',clean): errs.append('forbidden:'+tok)
        for thm in ['crash_fair_continuation_exists','crash_stabilization_to_reachable_cut_union','crash_survivor_eventual_certification_characterization','crash_survivors_essential_iff_source_scc','crash_any_timing_universal_iff_timezero_source_scc','crash_universal_all_permitted_iff_initial_source_scc','crash_transfer_accounting','S0Evidence_reachableEvidence_iff_essential','crash_universal_S0_certification_characterization','no_crash_universal_S0_certification_characterization']:
            if thm not in src: errs.append('lean_missing_thm:'+thm)
        rb=subprocess.run(['lake','env','lean',str(LEAN)],cwd=str(ROOT/'proofs/lean_mathlib'),capture_output=True,text=True)
        out=rb.stdout+rb.stderr
        if rb.returncode!=0 or 'error:' in out: errs.append('lean_compile')
        if 'sorryAx' in out: errs.append('sorryAx')
        for m in re.finditer(r"'([^']+)' depends on axioms:\s*\[(.*?)\]",out,flags=re.S):
            if {x.strip() for x in m.group(2).split(',') if x.strip()}-{'propext','Classical.choice','choice','Quot.sound'}: errs.append('bad_axioms')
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
    for name,script in [('stage1','experiments/nstc_inaugural/check_stage1.py'),('stage2','experiments/nstc_inaugural/stage2/check_stage2.py'),('stage3','experiments/nstc_inaugural/stage2/stage3/check_stage3.py'),('stage4','experiments/nstc_inaugural/stage2/stage3/stage4/check_stage4.py'),('stage5','experiments/nstc_inaugural/stage2/stage3/stage4/stage5/check_stage5.py'),('stage6','experiments/nstc_inaugural/stage2/stage3/stage4/stage5/stage6/check_stage6.py'),('stage7','experiments/nstc_inaugural/stage2/stage3/stage4/stage5/stage6/stage7/check_stage7.py'),('stage8','experiments/nstc_inaugural/stage2/stage3/stage4/stage5/stage6/stage7/stage8/check_stage8.py'),('stage9','experiments/nstc_inaugural/stage2/stage3/stage4/stage5/stage6/stage7/stage8/stage9/check_stage9.py')]:
        rb=subprocess.run([sys.executable,'-c',shallow,str(ROOT/script)],cwd=str(ROOT),capture_output=True,text=True)
        if rb.returncode!=0: errs.append(name+'_checker')
    rows=list(csv.DictReader((NOTES/'claims.tsv').open(encoding='utf-8'),delimiter='\t'))
    if len(rows)!=10 or [r['id'] for r in rows]!=[f'NSTC10-{i:02d}' for i in range(1,11)]: errs.append('claims_meta')
    if any(r.get('owner')!='stage10-observers' or r.get('stage')!='10' for r in rows): errs.append('claims_rows')
    for r in ['manuscript_necessary_spacetime.md','notes/nstc_inaugural/ROSTER.md','notes/nstc_inaugural/stage2/stage3/stage4/stage5/stage6/stage7/stage8/stage9/STATUS.md','notes/nstc_inaugural/stage2/stage3/stage4/stage5/stage6/stage7/stage8/stage9/stage10/ASSUMPTIONS.md','notes/nstc_inaugural/stage2/stage3/stage4/stage5/stage6/stage7/stage8/stage9/stage10/report.md','notes/nstc_inaugural/stage2/stage3/stage4/stage5/stage6/stage7/stage8/stage9/stage10/theorem_map.tsv','notes/nstc_inaugural/stage2/stage3/stage4/stage5/stage6/stage7/stage8/stage9/stage10/discoveries.md','notes/nstc_inaugural/stage2/stage3/stage4/stage5/stage6/stage7/stage8/stage9/stage10/audit/stage9_audit_corrections.md','notes/nstc_inaugural/stage2/stage3/stage4/stage5/stage6/stage7/stage8/stage9/stage10/audit/adversarial_review_stage10.md','notes/nstc_inaugural/stage2/stage3/stage4/stage5/stage6/stage7/stage8/stage9/stage10/audit/rework_after_review_stage10.md','notes/nstc_inaugural/stage2/stage3/stage4/stage5/stage6/stage7/stage8/stage9/stage10/audit/adversarial_review_stage10_final.md','notes/nstc_inaugural/stage2/stage3/stage4/stage5/stage6/stage7/stage8/stage9/stage10/audit/rework_after_auditor_rejection.md','.pi/dialectic/runs/d-20261227T173941-42f8ce25/discoveries/stage-10.md']:
        if not (ROOT/r).exists(): errs.append('missing:'+r)
    for disc in [ROOT/'notes/nstc_inaugural/stage2/stage3/stage4/stage5/stage6/stage7/stage8/stage9/stage10/discoveries.md',ROOT/'.pi/dialectic/runs/d-20261227T173941-42f8ce25/discoveries/stage-10.md']:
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
    det.update({'executions':4,'graphs':64,'no_crash_cases':2363904,'timezero_cases':7091712,'all_survivors_certified':612480,'universal_assignments':8846,'claims':len(rows),'diff_paths':len(paths)})
    return {'overall':'PASS' if not errs else 'FAIL','errors':errs,'details':det}
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('--json',action='store_true'); a=ap.parse_args(); d=check()
    print(json.dumps(d,indent=2,sort_keys=True) if a.json else d); sys.exit(0 if d['overall']=='PASS' else 1)
