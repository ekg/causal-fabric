import json
from pathlib import Path
HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[3]; OUT=ROOT/'notes/sustained_organization/stage1/stage2/visualizations'; OUT.mkdir(parents=True,exist_ok=True)
r=json.loads((HERE/'data/results.json').read_text()); s=r['summary']
def svg(name,title,body,meta=None):
 m=f'<metadata>{meta}</metadata>' if meta else ''
 (OUT/name).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="950" height="560" viewBox="0 0 950 560">{m}<rect width="950" height="560" fill="#fafafa"/><text x="25" y="38" font-size="21" font-family="sans-serif" font-weight="bold">{title}</text>{body}</svg>')
# boundary table bars
props=[('distinction_closed',s['distinction_closed']),('static_viable',s['static_viable']),('periodic_viable',s['periodic_viable']),('repairable',s['repairable']),('generative',s['generative']),('role_replaceability',s['role_replaceability'])]
b=''
for i,(k,v) in enumerate(props):
 y=75+i*60; w=int(v/s['family_instances']*560); b+=f'<text x="25" y="{y+22}" font-size="15" font-family="sans-serif">{k} = {v}</text><rect x="285" y="{y}" width="{w}" height="30" fill="#4b7bec"/><text x="{295+w}" y="{y+22}" font-size="14">{v}</text>'
b+=f'<text x="25" y="465" font-size="14" font-family="sans-serif">{s["family_instances"]} exact instances, {s["orbit_classes"]} re-encoding orbits, encoding invariant={s["encoding_invariant"]}</text>'
b+=f'<text x="25" y="495" font-size="14" font-family="sans-serif">min thresholds: components={s["min_components_all_props"]}, memory={s["min_memory_bits_all_props"]}, comm={s["min_comm_degree_all_props"]}, depth={s["min_causal_depth_all_props"]}, shared={s["min_shared_all_props"]}; necessity failures={s["necessity_failure_properties"]}/6</text>'
svg('boundary_table.svg',f"Resource-indexed family: property counts and necessity boundary ({s['family_instances']} exact instances; {s['orbit_classes']} orbits)",b,meta=f'{{"figure":"boundary_table","denominator":{s["family_instances"]},"max_bar_width":560,"corrected":true,"source_stage":2}}')
# adaptive policy metrics
b=f'<text x="25" y="80" font-size="16" font-family="sans-serif">Passive (initial depth-2): unique cases={s["passive_unique_cases"]}, compatible-set ambiguity cases={s["passive_ambiguous_cases"]}, abstain={s["passive_abstention_cases"]}</text>'
b+=f'<text x="25" y="115" font-size="14" font-family="sans-serif">cell unique={s["passive_cell_unique"]}, compatible_set={s["passive_cell_compatible"]}, in-class wrong={s["passive_in_class_wrong"]}</text>'
b+=f'<rect x="25" y="150" width="{int(s["passive_cell_unique"]/288*850)}" height="35" fill="#4b7bec"/><text x="35" y="173" font-size="14">passive unique cells {s["passive_cell_unique"]}/288</text>'
b+=f'<text x="25" y="235" font-size="16" font-family="sans-serif">Active adaptive policy (<=3 oracle queries): unique cases={s["active_unique_cases"]}, compatible-set ambiguity cases={s["active_ambiguous_cases"]}, abstain={s["active_abstention_cases"]}</text>'
b+=f'<text x="25" y="270" font-size="14" font-family="sans-serif">cell unique={s["active_cell_unique"]}, compatible_set={s["active_cell_compatible"]}, in-class wrong={s["active_in_class_wrong"]}, queries used={s["active_queries_used"]}</text>'
b+=f'<rect x="25" y="305" width="{int(s["active_cell_unique"]/288*850)}" height="35" fill="#20bf6b"/><text x="35" y="328" font-size="14">active unique cells {s["active_cell_unique"]}/288</text>'
b+=f'<text x="25" y="400" font-size="15" font-family="sans-serif">Adversary: {s["adversarial_cases"]} cases (n=2..5 unseen + pairs); active in-class wrong={s["adversarial_active_in_class_wrong"]}</text>'
svg('adaptive_policy.svg','Adaptive intervention reduces compatible-set ambiguity (zero in-class wrong)',b)
b=f'<text x="25" y="80" font-size="17" font-family="sans-serif">No-bounded-query non-identifiability certificate (pair45)</text>'
b+='<text x="25" y="125" font-size="15" font-family="sans-serif">pair45_a: n=4 cycle states 0..3, unique terminal SCC -> self-maintaining; output [0,1,0,1]</text>'
b+='<text x="25" y="160" font-size="15" font-family="sans-serif">pair45_b: n=5 same behavior on 0..3 + unreachable absorbing state 4 -> two terminal SCCs -> not-self-maintaining</text>'
b+=f'<text x="25" y="205" font-size="15" font-family="sans-serif">same reachable behavior={s["pair45_no_bounded_query"]}, classes different={s["pair45_classes_different"]}</text>'
b+='<text x="25" y="250" font-size="14" font-family="sans-serif">Every query word (bounded or unbounded) starts at state 0 and never reaches state 4; no intervention can expose the</text>'
b+='<text x="25" y="275" font-size="14" font-family="sans-serif">unreachable terminal-SCC difference. This generalizes Stage-1 pair23 to n=4/5.</text>'
svg('nonidentifiability_pair.svg','Certified limit: no query resolves hidden terminal-SCC class',b)
print('wrote',len(list(OUT.glob('*.svg'))))
