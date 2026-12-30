"""Deterministic Stage-1 SVGs with semantic metadata."""
from __future__ import annotations
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=next(p for p in HERE.parents if (p/'.git').exists())
OUT=ROOT/'notes/necessary_causal_geometry/stage1/visualizations'; OUT.mkdir(parents=True,exist_ok=True)
def esc(x): return str(x).replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')
def svg(name,title,body,meta,height=650):
    m=json.dumps(meta,sort_keys=True,separators=(',',':'))
    (OUT/name).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="950" height="{height}" viewBox="0 0 950 {height}" role="img" aria-label="{esc(title)}"><title>{esc(title)}</title><desc>Stage-1 causal geometry semantic visualization: {esc(title)}</desc><metadata>{esc(m)}</metadata><rect width="950" height="{height}" fill="#fafafa"/><text x="25" y="38" font-size="19" font-family="sans-serif" font-weight="bold">{esc(title)}</text>{body}</svg>')
def generate(r):
    s=r['summary']; of=r['open_frontiers']; wa=of['world_analysis']; ev=of['lab_evaluation']
    # 1 accessibility controls
    b='<text x="25" y="70" font-size="14" font-family="sans-serif">Supplied graph vs dependency vs operational causal distances, controls</text>'; y=105
    for wid in ['h06_dead_shortcut_c4','h07_no_shortcut_c4','h01_ring_xor_c4','h08_static_identity_c4','h09_noisy_flip_c4','h10_centralized_const_c4','c01_ring_xor_c5','c02_star_or_c5','c03_broadcast_c4']:
        a=wa[wid]
        b+=f'<rect x="25" y="{y-12}" width="{80+12*(a["mismatch_count"]+1)}" height="16" fill="#4a6f8c"/><text x="25" y="{y}" font-size="11" font-family="sans-serif">{wid}: n={a["n"]}, mismatch={a["mismatch_count"]}, persist={a["persistent"]}, gen={a["generative"]}, repair={a["repairable"]}, roles={a["role_classes"]}</text>'; y+=23
    b+=f'<text x="25" y="{y+10}" font-size="12" font-family="sans-serif">supplied baseline witness: {s["supplied_metric_baseline"]}</text>'
    m1={'figure':'causal_accessibility_controls','stage':1,'world_count':s['world_count'],'world_ids':s['world_ids'],
      'controls':s['controls'],'supplied_metric_baseline':s['supplied_metric_baseline'],
      'all_worlds_operational_equals_dependency':s['all_worlds_operational_equals_dependency'],
      'world_mismatch_counts':{k:wa[k]['mismatch_count'] for k in wa}}
    svg('causal_accessibility_controls.svg','Stage-1 causal accessibility, supplied-vs-operational obstruction and controls',b,m1,height=720)
    # 2 blinded lab
    b='<text x="25" y="70" font-size="14" font-family="sans-serif">Blinded three-team version-space lab: public-only observer and held-out predictions</text>'; y=105
    b+=f'<text x="25" y="{y}" font-size="13" font-family="sans-serif">metrics={s["lab_metrics"]}; leakage_all_pass={s["lab_leakage_all_pass"]}</text>'; y+=28
    for cid,c in ev['cases'].items():
        b+=f'<rect x="25" y="{y-12}" width="{80+20*c["compatible_count"]}" height="16" fill="#5a8c6f"/><text x="25" y="{y}" font-size="11" font-family="sans-serif">{cid}: class={c["world_class"]}, version={c["version_space"]}, outcome={c["outcome"]}, predicted={c["predicted_cells"]}, abstain={c["abstained_cells"]}, wrong={c["wrong_cells"]}</text>'; y+=22
    b+=f'<text x="25" y="{y+10}" font-size="11" font-family="sans-serif">pair h06/h07 identical={s["indistinguishable_pair_certificate"]["all_behavioral_queries_equal"]}; group diff cells={s["separating_group_certificate"]["heldout_differing_cells"]}</text>'
    m2={'figure':'blinded_lab_identifiability','stage':1,'lab_metrics':s['lab_metrics'],'compatible_counts':s['compatible_counts'],
      'lab_leakage_all_pass':s['lab_leakage_all_pass'],'indistinguishable_pair_certificate':s['indistinguishable_pair_certificate'],
      'separating_group_certificate':s['separating_group_certificate'],'case_outcomes':{cid:c['outcome'] for cid,c in ev['cases'].items()}}
    svg('blinded_lab_identifiability.svg','Stage-1 blinded lab version spaces and non-identifiability certificates',b,m2,height=720)
    # 3 roles/geometry invariants
    b='<text x="25" y="70" font-size="14" font-family="sans-serif">Role orbits and low-diameter mimicry boundary</text>'; y=105
    b+=f'<text x="25" y="{y}" font-size="13" font-family="sans-serif">low-diameter mimicry matched={s["low_diameter_mimicry"]["matched_features"]}; differing={s["low_diameter_mimicry"]["differing_features"]}</text>'; y+=28
    for wid,roles in s['role_classes'].items():
        b+=f'<rect x="25" y="{y-12}" width="{70+18*len(roles)}" height="16" fill="#6b5ca5"/><text x="25" y="{y}" font-size="11" font-family="sans-serif">{wid}: roles={roles}, diameter={wa[wid]["operational_diameter"]}, histogram={wa[wid]["operational_distance_histogram"]}</text>'; y+=21
    b+=f'<text x="25" y="{y+10}" font-size="12" font-family="sans-serif">Lean checks={s["lean_theorem_checks"]}</text>'
    m3={'figure':'role_geometry_invariants','stage':1,'role_classes':s['role_classes'],'low_diameter_mimicry':s['low_diameter_mimicry'],
      'lean_theorem_checks':s['lean_theorem_checks'],'operational_diameters':{k:wa[k]['operational_diameter'] for k in wa}}
    svg('role_geometry_invariants.svg','Stage-1 role equivariance, low-diameter mimicry boundary and Lean scope',b,m3,height=760)
    return len(list(OUT.glob('*.svg')))
