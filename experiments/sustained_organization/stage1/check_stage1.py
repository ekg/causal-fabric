#!/usr/bin/env python3
import argparse,csv,hashlib,json,re,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]; BASE='348152d5'
LANE=ROOT/'experiments/sustained_organization/stage1'; NOTES=ROOT/'notes/sustained_organization/stage1'
LEAN=LANE/'OrganizationFoundations.lean'
ALLOWED=('NECESSARY_ORGANIZATION_PROGRAM_II.md','manuscript_sustained_organization.md','notes/sustained_organization/','experiments/sustained_organization/','.pi/dialectic/runs/d-20261229T130319-f74ba1fa/discoveries/stage-1.md')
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
    if res.get('ok') is not True or res.get('stage')!=1 or res.get('baseline')!=BASE: errs.append('header')
    exp={'world_count':256,'distinction_closed':64,'static_viable':112,'periodic_viable':16,'repairable':128,'static_not_repairable':56,'periodic_not_repairable':8,'distinction_closed_not_repairable':32,'repairable_not_distinction_closed':96,'noise_full_cycle':6,'generativity_witness_true':True,'centralized_all_restored':True,'moore_cases':18,'total_queries':288,'observer_a_predicted':284,'observer_a_correct_predicted':284,'observer_a_wrong_predicted':0,'observer_a_abstain':4,'observer_a_wrong_on_in_class':0,'observer_b_predicted':284,'observer_b_correct_predicted':284,'observer_b_wrong_predicted':0,'observer_b_abstain':4,'observer_b_wrong_on_in_class':0,'adversarial_cases':10,'adversarial_pair_certified':True,'active_classes':7,'passive_word_000_classes':5,'passive_word_111_classes':5,'encoding_invariant':True,'encoding_orbits':76,'necessity_lower_bound_holds_all':True,'role_equivalence_gap_cases':10}
    for k,v in exp.items():
        if s.get(k)!=v: errs.append('summary:'+k)
    try:
        sys.path.insert(0,str(ROOT))
        from experiments.sustained_organization.stage1 import verifier
        ok,info=verifier.verify_package(res)
        if not ok: errs.append('verifier:'+','.join(info.get('errors',[])))
        tam=verifier.verify_tamper_set(res)
        if not (tam.get('all_rejected') and tam.get('count')==21): errs.append('tamper')
    except Exception as e: errs.append('verifier_err:'+str(e))
    if not LEAN.exists(): errs.append('lean_missing')
    else:
        src=LEAN.read_text(); clean=re.sub(r'/-.*?-/', '', src, flags=re.S); clean=re.sub(r'--[^\n]*','',clean)
        for tok in ['sorry','admit','native_decide','unsafe','axiom']:
            if re.search(r'\b'+tok+r'\b',clean): errs.append('forbidden:'+tok)
        for thm in ['sameView_equivalence','residual_distinguishable_ne','twoState_residual_distinguishable','identity_fails_repair','constant_map_repairs_bool','obsEquivalent_trans','generative_step_witness','identity_action_not_generative_at_false','centralized_repair_restores_all','finite_distinguishable_histories_card_le','toggle_two_histories_lower_bound','prog3_generative','prog3_static_not_generative','unit_observer_sameView','toggle_bounded_exists']:
            if thm not in src: errs.append('lean_missing_thm:'+thm)
        rb=subprocess.run(['lake','env','lean',str(LEAN)],cwd=str(ROOT/'proofs/lean_mathlib'),capture_output=True,text=True)
        out=rb.stdout+rb.stderr
        if rb.returncode!=0 or 'error:' in out: errs.append('lean_compile')
        if 'sorryAx' in out: errs.append('sorryAx')
        for m in re.finditer(r"'([^']+)' depends on axioms:\s*\[(.*?)\]",out,flags=re.S):
            if {x.strip() for x in m.group(2).split(',') if x.strip()}-{'propext','Classical.choice','choice','Quot.sound'}: errs.append('bad_axioms')
    rows=list(csv.DictReader((NOTES/'claims.tsv').open(encoding='utf-8'),delimiter='\t'))
    if len(rows)!=10 or [r['id'] for r in rows]!=[f'ORG1-{i:02d}' for i in range(1,11)]: errs.append('claims_meta')
    if any(r.get('stage')!='1' for r in rows): errs.append('claims_stage')
    req=['NECESSARY_ORGANIZATION_PROGRAM_II.md','manuscript_sustained_organization.md','notes/sustained_organization/ROSTER.md',
      f'{NOTES}/ASSUMPTIONS.md',f'{NOTES}/report.md',f'{NOTES}/STATUS.md',f'{NOTES}/theorem_map.tsv',f'{NOTES}/discoveries.md',
      f'{NOTES}/prior_art/source_ledger.md',f'{NOTES}/approaches/blinded_lab.md',f'{NOTES}/audit/adversarial_review.md',
      '.pi/dialectic/runs/d-20261229T130319-f74ba1fa/discoveries/stage-1.md']
    for p in req:
        if not (ROOT/p).exists(): errs.append('missing:'+p)
    ind=sorted((NOTES/'independent_lanes').glob('*.md'))
    svg=list((NOTES/'visualizations').glob('*.svg'))
    if len([x for x in svg if x.stat().st_size>200])<3: errs.append('visualizations')
    if 'https://' not in (NOTES/'prior_art/source_ledger.md').read_text(): errs.append('prior_art_urls')
    substantial=[p for p in ind if p.stat().st_size>=5000]
    if len(substantial)<24: errs.append('independent_lanes:'+str(len(substantial)))
    for d in [NOTES/'discoveries.md',Path('.pi/dialectic/runs/d-20261229T130319-f74ba1fa/discoveries/stage-1.md')]:
        if d.exists():
            t=d.read_text()
            for h in ['## Findings','## Surprises','## Open questions']:
                if h not in t: errs.append('discoveries_section:'+h)
            if 'Replace this comment' in t: errs.append('discoveries_template')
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
    det.update({'worlds':256,'moore_cases':18,'independent_lanes':len(substantial),'claims':len(rows),'diff_paths':len(paths)})
    return {'overall':'PASS' if not errs else 'FAIL','errors':errs,'details':det}
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('--json',action='store_true'); a=ap.parse_args(); d=check()
    print(json.dumps(d,indent=2,sort_keys=True) if a.json else d); sys.exit(0 if d['overall']=='PASS' else 1)
