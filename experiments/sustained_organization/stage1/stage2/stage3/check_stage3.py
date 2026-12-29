#!/usr/bin/env python3
import argparse,csv,hashlib,json,re,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[5]; BASE='567f812e'
LANE=ROOT/'experiments/sustained_organization/stage1/stage2/stage3'; NOTES=ROOT/'notes/sustained_organization/stage1/stage2/stage3'
LEAN=LANE/'Stage3Tradeoff.lean'
ALLOWED=('experiments/sustained_organization/','notes/sustained_organization/','NECESSARY_ORGANIZATION_PROGRAM_II.md','manuscript_sustained_organization.md','.pi/dialectic/runs/d-20261229T130319-f74ba1fa/discoveries/stage-3.md')
THM=['leRes_antisymm','rank_lt_of_le_ne','paretoMinimal_iff_no_strict_smaller','exists_paretoMinimal_below','frontier_lower_bound_characterization','necessaryAt_iff_no_failing','upwardSufficient_iff_no_failing_above','upwardSufficient_implies_sufficient','demo_pareto_frontier_has_two_incomparable_points','demo_frontier_lower_bound_equivalence','demo_classification','adaptive_query_nonidentifiability','concrete_nonidentifiability','concrete_adaptive_transcript_equality']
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
    if res.get('ok') is not True or res.get('stage')!=3 or res.get('baseline')!=BASE: errs.append('header')
    exp={'family_worlds':18688,'family_orbits':2287,'encoding_invariant':True,'resource_points':14,'world_instances_total':18690,'property_count':6,'all_properties_have_frontier':True,'policy_count':4,'passive_cell_compatible':341,'stage2_policy_cell_compatible':80,'variable_cell_compatible':0,'multistep_cell_compatible':0,'passive_out_wrong':4,'stage2_policy_out_wrong':36,'variable_out_wrong':0,'multistep_out_wrong':0,'all_policies_zero_in_class_wrong':True,'improved_policy_count':2,'unreachable_pair_count':4,'all_unreachable_pairs_certified':True}
    for k,v in exp.items():
        if s.get(k)!=v: errs.append('summary:'+k)
    if 'necessary_lower_bound' in json.dumps(res): errs.append('scalar_lower_bound')
    pf={'distinction_closed':(['centralized_1site_2bit','ring_k2_d1'],['centralized_1site_2bit','centralized_1site_4bit']),
        'static_viable':(['centralized_1site_2bit','ring_k2_d1'],['centralized_1site_2bit','centralized_1site_4bit']),
        'periodic_viable':(['ring_k2_d1'],[]),'repairable':(['centralized_1site_2bit','ring_k2_d1'],['centralized_1site_2bit','centralized_1site_4bit']),
        'generative':(['centralized_1site_2bit','ring_k2_d1'],['centralized_1site_2bit','centralized_1site_4bit']),
        'role_replaceability':(['ring_k2_d1'],[])}
    for p,(fr,nec) in pf.items():
        ps=res.get('property_summary',{}).get(p,{})
        if ps.get('pareto_frontier')!=fr: errs.append('frontier:'+p)
        if ps.get('necessary_points')!=nec: errs.append('necessary_points:'+p)
        if ps.get('point_count')!=14: errs.append('point_count:'+p)
        if not ps.get('minimal_satisfying_witness') or not ps.get('frontier_by_dimension'): errs.append('frontier_data:'+p)
        for d in ['components','memory_bits','communication_degree','causal_depth','shared_organization']:
            if d not in ps.get('frontier_by_dimension',{}): errs.append('dim:'+p+':'+d)
    # boundary table SVG correction and metadata
    bp=ROOT/'notes/sustained_organization/stage1/stage2/visualizations/boundary_table.svg'
    if not bp.exists(): errs.append('boundary_svg_missing')
    else:
        bs=bp.read_text(); mm=re.search(r'<metadata>(.*?)</metadata>',bs)
        if not mm: errs.append('boundary_metadata_missing')
        else:
            meta=json.loads(mm.group(1))
            if meta.get('denominator')!=18688 or meta.get('corrected') is not True or meta.get('max_bar_width')!=560: errs.append('boundary_metadata')
        ws=[int(x) for x in re.findall(r'<rect x="285" y="\d+" width="(\d+)" height="30"',bs)]
        if len(ws)!=6 or max(ws,default=9999)>560: errs.append('boundary_bar_widths')
        if '18688 exact instances' not in bs: errs.append('boundary_title_denominator')
        if any(k not in bs for k in pf): errs.append('boundary_properties')
        vp=ROOT/'experiments/sustained_organization/stage1/stage2/visualize.py'
        if vp.exists() and 'v/5606' in vp.read_text(): errs.append('boundary_old_denominator_source')
    try:
        sys.path.insert(0,str(ROOT))
        from experiments.sustained_organization.stage1.stage2.stage3 import verifier
        ok,info=verifier.verify_package(res)
        if not ok: errs.append('verifier:'+','.join(info.get('errors',[])[:5]))
        tam=verifier.verify_tamper_set(res)
        if not tam.get('all_rejected') or tam.get('count',0)<40: errs.append('tamper')
        det['tamper_probes']=tam.get('count',0)
    except Exception as e: errs.append('verifier_err:'+str(e))
    # Lean compile and axiom honesty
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
    # Stage 2 regression (which runs Stage 1 checker)
    rb=subprocess.run([sys.executable,str(ROOT/'experiments/sustained_organization/stage1/stage2/check_stage2.py'),'--json'],cwd=str(ROOT),capture_output=True,text=True)
    if rb.returncode!=0: errs.append('stage2_checker')
    rows=list(csv.DictReader((NOTES/'claims.tsv').open(),delimiter='\t'))
    if len(rows)!=12 or [r['id'] for r in rows]!=[f'ORG3-{i:02d}' for i in range(1,13)]: errs.append('claims_meta')
    if any(r.get('stage')!='3' for r in rows): errs.append('claims_stage')
    req=[f'{NOTES}/ASSUMPTIONS.md',f'{NOTES}/report.md',f'{NOTES}/STATUS.md',f'{NOTES}/theorem_map.tsv',f'{NOTES}/discoveries.md',f'{NOTES}/approaches/tradeoff_atlas_and_policies.md',f'{NOTES}/audit/adversarial_review.md',f'{NOTES}/prior_art/stage3_source_verification.md','manuscript_sustained_organization.md','notes/sustained_organization/ROSTER.md','NECESSARY_ORGANIZATION_PROGRAM_II.md','.pi/dialectic/runs/d-20261229T130319-f74ba1fa/discoveries/stage-3.md']
    for p in req:
        if not (ROOT/p).exists(): errs.append('missing:'+p)
    svg=[x for x in (NOTES/'visualizations').glob('*.svg') if x.stat().st_size>200]
    if len(svg)<3: errs.append('visualizations')
    for d in [NOTES/'discoveries.md',ROOT/'.pi/dialectic/runs/d-20261229T130319-f74ba1fa/discoveries/stage-3.md']:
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
    det.update({'worlds':18688,'resource_points':14,'policies':4,'pairs':4,'claims':len(rows),'visualizations':len(svg),'lean_theorems':len(THM)})
    return {'overall':'PASS' if not errs else 'FAIL','errors':errs,'details':det}
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('--json',action='store_true'); a=ap.parse_args(); d=check()
    print(json.dumps(d,indent=2,sort_keys=True) if a.json else d); sys.exit(0 if d['overall']=='PASS' else 1)
