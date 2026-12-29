#!/usr/bin/env python3
import argparse,ast,csv,hashlib,json,re,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[6]; BASE='f6f20da5'
LANE=ROOT/'experiments/sustained_organization/stage1/stage2/stage3/stage4'; NOTES=ROOT/'notes/sustained_organization/stage1/stage2/stage3/stage4'
LEAN=LANE/'Stage4Monotonicity.lean'
ALLOWED=('experiments/sustained_organization/','notes/sustained_organization/','NECESSARY_ORGANIZATION_PROGRAM_II.md','manuscript_sustained_organization.md','.pi/dialectic/runs/d-20261229T130319-f74ba1fa/discoveries/stage-4.md')
THM=['leRes4_antisymm','failure_prevents_monotonicity','restriction_restoration_characterization','restriction_sufficient_demo','restriction_necessary_demo','monotone_filter_of_no_failure','randomized_query_nonidentifiability','concrete_randomized_transcript_equality','intervention_probe_separates_witness','w2_redirect_reaches_two','w2_reset_reaches_two','stage2_bridge_classes_length','stage2_bridge_world_total','stage2_bridge_formula','stage2_bridge_coverage','concrete_bridge_state_bounds','stage4_bridge_certificate']
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def check():
    errs=[]; det={}; mp=LANE/'manifest.json'
    if not mp.exists(): return {'overall':'FAIL','errors':['manifest_missing'],'details':{}}
    man=json.loads(mp.read_text())
    for d,w in man.get('doc_hashes',{}).items():
        if not (ROOT/d).exists() or sha(ROOT/d)!=w: errs.append('doc_hash:'+d)
    for p,w in man.get('source_sha256',{}).items():
        if not (ROOT/p).exists() or sha(ROOT/p)!=w: errs.append('source_hash:'+p)
    if man.get('claim_sha256')!=sha(NOTES/'claims.tsv'): errs.append('claim_hash')
    rp=LANE/'data/results.json'
    if not rp.exists(): return {'overall':'FAIL','errors':errs+['results_missing'],'details':det}
    res=json.loads(rp.read_text()); s=res.get('summary',{})
    if res.get('ok') is not True or res.get('stage')!=4 or res.get('baseline')!=BASE: errs.append('header')
    exp={'stage2_world_total':18688,'stage2_class_count':12,'bridge_formula_ok':True,'bridge_coverage_ok':True,
      'base_point_count':20,'bandwidth_point_count':13,'stochastic_point_count':2,'async_point_count':4,
      'base_restriction_count':11,'bandwidth_restriction_count':7,'stochastic_restriction_count':2,'async_restriction_count':4,
      'adaptive_case_count':36,'adaptive_structural_class_count':4,'randomized_policy_count':2,'interventional_policy_count':1,
      'adaptive_zero_in_class_wrong_all':True,'nonidentifiability_pairs_certified':4,'intervention_certificates_separating':4,'intervention_2v3_witness':True}
    for k,v in exp.items():
        if s.get(k)!=v: errs.append('summary:'+k)
    if s.get('base_failure_pair_counts')!={'distinction_closed':134,'static_viable':134,'periodic_viable':105,'repairable':134,'generative':134,'role_replaceability':126}: errs.append('base_fail_counts')
    if s.get('bandwidth_failure_pair_counts')!={'distinction_closed':37,'static_viable':37,'periodic_viable':27,'repairable':37,'generative':37,'role_replaceability':33}: errs.append('bw_fail_counts')
    if s.get('stochastic_failure_pair_counts')!={p:3 for p in ['distinction_closed','static_viable','periodic_viable','repairable','generative','role_replaceability']}: errs.append('st_fail_counts')
    if s.get('async_failure_pair_counts')!={'distinction_closed':9,'static_viable':9,'periodic_viable':3,'repairable':9,'generative':9,'role_replaceability':9}: errs.append('async_fail_counts')
    if s.get('base_restriction_status_counts')!={'necessary':6,'sufficient':0,'open':60}: errs.append('base_status')
    if s.get('bandwidth_restriction_status_counts')!={'necessary':0,'sufficient':0,'open':42}: errs.append('bw_status')
    if s.get('stochastic_restriction_status_counts')!={'necessary':0,'sufficient':0,'open':12}: errs.append('st_status')
    if s.get('async_restriction_status_counts')!={'necessary':1,'sufficient':1,'open':22}: errs.append('async_status')
    if s.get('adaptive_structural_class_counts')!={'unique-terminal-scc':20,'unique-terminal-scc-unreachable-states':8,'multiple-terminal-scc-unreachable':7,'multiple-terminal-scc-reachable':1}: errs.append('class_counts')
    if s.get('adaptive_n7_n8_case_ids')!=['s4_n7_multiple_reachable','s4_n7_unique_cycle','s4_n8_multiple_unreachable','s4_n8_unique_unreachable']: errs.append('n78')
    pm=s.get('adaptive_policy_metrics',{})
    expm={'passive':(8,22,0,0,14,0,0),'deterministic_budget4':(29,0,5,0,10,58,0),'randomized_top3_budget4':(29,0,5,0,10,59,0),'randomized_top2_budget5':(29,0,5,0,6,58,0),'interventional_budget1':(18,11,0,0,35,0,36)}
    for p,vals in expm.items():
        q=pm.get(p,{})
        got=(q.get('unique_recovery_cases'),q.get('compatible_set_ambiguity_cases'),q.get('abstention_cases'),q.get('in_class_wrong_cells'),q.get('out_of_class_wrong_cells'),q.get('total_queries_used'),q.get('total_intervention_queries_used'))
        if got!=vals: errs.append('policy_metrics:'+p)
    if len(list((NOTES/'visualizations').glob('*.svg')))<3: errs.append('visualizations')
    try:
        sys.path.insert(0,str(ROOT))
        from experiments.sustained_organization.stage1.stage2.stage3.stage4 import verifier
        # independent verifier must not import generator/observer/core modules
        tree=ast.parse((LANE/'verifier.py').read_text()); imports=[]
        for n in ast.walk(tree):
            if isinstance(n,ast.Import): imports += [a.name for a in n.names]
            elif isinstance(n,ast.ImportFrom): imports.append(n.module or '')
        bad=[m for m in imports if any(x in m for x in ['monotonicity','adaptive4_core','adaptive4_observer','run_adaptive4','run_all','stage4.core','family','atlas','generator'])]
        if bad: errs.append('verifier_imports:'+','.join(bad))
        ok,info=verifier.verify_package(res)
        if not ok: errs.append('verifier:'+','.join(info.get('errors',[])[:5]))
        tam=verifier.verify_tamper_set(res)
        if not tam.get('all_rejected') or tam.get('count',0)<40 or tam.get('unique_count')!=tam.get('count'): errs.append('tamper')
        det['tamper_probes']=tam.get('count',0)
    except Exception as e: errs.append('verifier_err:'+str(e))
    if not LEAN.exists(): errs.append('lean_missing')
    else:
        src=LEAN.read_text(); clean=re.sub(r'/-.*?-/', '', src, flags=re.S); clean=re.sub(r'--[^\n]*','',clean)
        for tok in ['sorry','admit','native_decide','unsafe','axiom']:
            if re.search(r'\b'+tok+r'\b',clean): errs.append('forbidden:'+tok)
        for thm in THM:
            if thm not in src: errs.append('lean_missing:'+thm)
        rb=subprocess.run(['lake','env','lean',str(LEAN)],cwd=str(ROOT/'proofs/lean_mathlib'),capture_output=True,text=True)
        out=rb.stdout+rb.stderr
        if rb.returncode!=0 or 'error:' in out: errs.append('lean_compile')
        if 'sorryAx' in out: errs.append('sorryAx')
        for m in re.finditer(r"'([^']+)' depends on axioms:\s*\[(.*?)\]",out,flags=re.S):
            if {x.strip() for x in m.group(2).split(',') if x.strip()}-{'propext','Classical.choice','choice','Quot.sound'}: errs.append('bad_axioms')
    rb=subprocess.run([sys.executable,str(ROOT/'experiments/sustained_organization/stage1/stage2/stage3/check_stage3.py'),'--json'],cwd=str(ROOT),capture_output=True,text=True)
    if rb.returncode!=0: errs.append('stage3_checker')
    rows=list(csv.DictReader((NOTES/'claims.tsv').open(),delimiter='\t'))
    if len(rows)!=14 or [r['id'] for r in rows]!=[f'ORG4-{i:02d}' for i in range(1,15)]: errs.append('claims_meta')
    if any(r.get('stage')!='4' for r in rows): errs.append('claims_stage')
    req=[f'{NOTES}/ASSUMPTIONS.md',f'{NOTES}/report.md',f'{NOTES}/STATUS.md',f'{NOTES}/theorem_map.tsv',f'{NOTES}/discoveries.md',f'{NOTES}/approaches/monotonicity_and_adaptive4.md',f'{NOTES}/audit/adversarial_review.md',f'{NOTES}/prior_art/stage4_source_verification.md','manuscript_sustained_organization.md','notes/sustained_organization/ROSTER.md','NECESSARY_ORGANIZATION_PROGRAM_II.md','.pi/dialectic/runs/d-20261229T130319-f74ba1fa/discoveries/stage-4.md']
    for p in req:
        if not (ROOT/p).exists(): errs.append('missing:'+p)
    for d in [NOTES/'discoveries.md',ROOT/'.pi/dialectic/runs/d-20261229T130319-f74ba1fa/discoveries/stage-4.md']:
        if d.exists():
            t=d.read_text()
            for h in ['## Findings','## Surprises','## Open questions']:
                if h not in t: errs.append('discoveries_section:'+h)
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
    det.update({'worlds':18688,'bridge_classes':12,'base_points':20,'adaptive_cases':36,'structural_classes':4,'claims':len(rows),'lean_theorems':len(THM)})
    return {'overall':'PASS' if not errs else 'FAIL','errors':errs,'details':det}
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('--json',action='store_true'); a=ap.parse_args(); d=check()
    print(json.dumps(d,indent=2,sort_keys=True) if a.json else d); sys.exit(0 if d['overall']=='PASS' else 1)
