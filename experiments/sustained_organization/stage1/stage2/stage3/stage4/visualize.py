"""Deterministic Stage-4 SVGs with embedded metadata."""
from __future__ import annotations
import json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[5]
sys.path.insert(0,str(ROOT))
OUT=ROOT/'notes/sustained_organization/stage1/stage2/stage3/stage4/visualizations'; OUT.mkdir(parents=True,exist_ok=True)
PROPS=['distinction_closed','static_viable','periodic_viable','repairable','generative','role_replaceability']
def esc(x): return str(x).replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')
def svg(name,title,body,meta,height=560):
    m=json.dumps(meta,sort_keys=True,separators=(',',':'))
    (OUT/name).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="950" height="{height}" viewBox="0 0 950 {height}"><metadata>{esc(m)}</metadata><rect width="950" height="{height}" fill="#fafafa"/><text x="25" y="38" font-size="19" font-family="sans-serif" font-weight="bold">{esc(title)}</text>{body}</svg>')
def generate(m,ad):
    # monotonicity failure counts
    b='<text x="25" y="70" font-size="14" font-family="sans-serif">Exact upward-closure failure pair counts by bounded semantics (lower satisfying point ≤ upper failing point)</text>'
    fams=[('base deterministic union',m['base']),('separated bandwidth',m['bandwidth']),('bounded stochastic',m['stochastic']),('async clock-free',m['async'])]
    y=100
    for label,blk in fams:
        b+=f'<text x="25" y="{y}" font-size="14" font-family="sans-serif" font-weight="bold">{esc(label)}</text>'
        y+=24
        for p in PROPS:
            n=len(blk['base_failure_sets'][p]); w=min(800,max(1,int(n/134*800)))
            b+=f'<text x="35" y="{y}" font-size="12" font-family="sans-serif">{p}: {n} failure pairs</text><rect x="330" y="{y-12}" width="{w}" height="15" fill="#4b7bec"/>'
            y+=22
        y+=8
    svg('monotonicity_failures.svg','Stage-4 exact upward-closure failure counts across four bounded semantics',b,
        {'figure':'monotonicity_failures','stage':4,'base_points':len(m['point_tables']['base']),'bandwidth_points':len(m['point_tables']['bandwidth']),'stochastic_points':len(m['point_tables']['stochastic']),'async_points':len(m['point_tables']['async']),
         'base_failure_counts':{p:len(m['base']['base_failure_sets'][p]) for p in PROPS}})
    # restriction status counts
    b='<text x="25" y="70" font-size="14" font-family="sans-serif">Restriction statuses over all restrictions × six properties: sufficient / necessary / open</text>'
    y=105
    for label,blk in fams:
        cnt={'necessary':0,'sufficient':0,'open':0}
        for r in blk['restrictions'].values():
            for p,d in r['properties'].items(): cnt[d['status']]=cnt.get(d['status'],0)+1
        b+=f'<text x="25" y="{y}" font-size="14" font-family="sans-serif">{esc(label)}: restrictions={len(blk["restrictions"])}, status counts necessary={cnt["necessary"]}, sufficient={cnt["sufficient"]}, open={cnt["open"]}</text>'
        y+=34
    b+=f'<text x="25" y="{y+25}" font-size="13" font-family="sans-serif">Stage-2 bridge: {m["bridge"]["stage2_class_count"]} classes, {m["bridge"]["stage2_world_total"]} exact worlds (8^k formula ok={m["bridge"]["formula_ok"]}, coverage ok={m["bridge"]["coverage_ok"]}).</text>'
    b+=f'<text x="25" y="{y+55}" font-size="13" font-family="sans-serif">Each restriction carries minimal satisfying/failing witnesses and exact failure pairs; status necessary = minimal restoring, sufficient = restoring, open = bounded failure set remains (provably prevents restoration there).</text>'
    svg('restriction_status.svg','Stage-4 monotonicity-restoration restriction classification',b,
        {'figure':'restriction_status','stage':4,'base_restrictions':len(m['base']['restrictions']),'bandwidth_restrictions':len(m['bandwidth']['restrictions']),'stochastic_restrictions':len(m['stochastic']['restrictions']),'async_restrictions':len(m['async']['restrictions']),
         'bridge_worlds':m['bridge']['stage2_world_total']})
    # adaptive4 classes and interventions
    pol=ad['summary']['policies']
    b='<text x="25" y="70" font-size="14" font-family="sans-serif">Adaptive lab: 36 cases incl n=7,8; four structural classes; randomized and intervention policies</text>'
    y=100
    for sc,n in sorted(ad['summary']['case_structural_class_counts'].items()):
        b+=f'<text x="25" y="{y}" font-size="13" font-family="sans-serif">structural class {sc}: {n} cases</text>'; y+=22
    y+=10
    for p,s in pol.items():
        b+=f'<text x="25" y="{y}" font-size="13" font-family="sans-serif">{p}: unique={s["unique_recovery_cases"]}, ambiguous={s["compatible_set_ambiguity_cases"]}, abstain={s["abstention_cases"]}, in_class_wrong={s["in_class_wrong_cells"]}, out_class_wrong={s["out_of_class_wrong_cells"]}, queries={s["total_queries_used"]}, interventions={s["total_intervention_queries_used"]}</text>'; y+=24
    b+=f'<text x="25" y="{y+15}" font-size="13" font-family="sans-serif">n=7/8 cases: {", ".join(ad["summary"]["n7_n8_case_ids"])}; non-identifiability pairs certified: {sum(1 for c in ad["nonidentifiability_pairs"] if c["no_bounded_query_resolves_class"])}/4; intervention-separating certificates: {sum(1 for c in ad["intervention_certificates"] if c["intervention_separates_machines"])}/4 (2-vs-3 witness included).</text>'
    svg('adaptive4_classes_interventions.svg','Stage-4 adaptive structural classes, randomized policies, and intervention separation',b,
        {'figure':'adaptive4_classes_interventions','stage':4,'cases':36,'structural_class_counts':ad['summary']['case_structural_class_counts'],'policy_metrics':{p:{k:pol[p][k] for k in ['unique_recovery_cases','compatible_set_ambiguity_cases','abstention_cases','in_class_wrong_cells','out_of_class_wrong_cells']} for p in pol},
         'n7_n8_cases':ad['summary']['n7_n8_case_ids'],'intervention_separating':sum(1 for c in ad['intervention_certificates'] if c['intervention_separates_machines'])})
    return len(list(OUT.glob('*.svg')))
if __name__=='__main__':
    print('use run_all.py')
