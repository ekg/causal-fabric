from __future__ import annotations
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent; ROOT=next(p for p in HERE.parents if (p/'.git').exists())
OUT=ROOT/'notes/necessary_causal_geometry/stage5/visualizations'; OUT.mkdir(parents=True,exist_ok=True)
def esc(x): return str(x).replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')
def svg(name,title,body,meta,height=760):
    m=json.dumps(meta,sort_keys=True,separators=(',',':'))
    (OUT/name).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="950" height="{height}" viewBox="0 0 950 {height}" role="img" aria-label="{esc(title)}"><title>{esc(title)}</title><desc>Stage-5 causal geometry semantic visualization: {esc(title)}</desc><metadata>{esc(m)}</metadata><rect width="950" height="{height}" fill="#fafafa"/><text x="25" y="38" font-size="19" font-family="sans-serif" font-weight="bold">{esc(title)}</text>{body}</svg>')
def generate(r):
    s=r['summary']; g=r['open_frontiers']['general']; cal=r['open_frontiers']['calibration']
    b='<text x="25" y="70" font-size="14" font-family="sans-serif">Exact pair-state operational reachability and toggle/gate abstraction</text>'; y=105
    for c in s['conflict_facts']:
        b+=f'<rect x="25" y="{y-12}" width="160" height="16" fill="#8c4a4a"/><text x="25" y="{y}" font-size="11" font-family="sans-serif">n={c["n"]}: sup={c["d_supplied"]}, dep={c["d_dependency"]}, op={c["d_operational"]}, graph={c["d_graph"]}, witness={c["witness"]}</text>'; y+=24
    b+=f'<text x="25" y="{y+8}" font-size="12" font-family="sans-serif">sweep={s["parameter_sweep_count"]} worlds; all_graph_exact={s["all_graph_exact"]}; cone={s["all_cone_bounds_hold"]}; broadcast shortcuts={len(s["broadcast_shortcut_worlds"])}</text>'
    svg('exact_reachability_operator.svg','Stage-5 exact operational reachability operator and toggle/gate structural abstraction',b,
      {'figure':'exact_reachability_operator','stage':5,'general_world_count':s['general_world_count'],'conflict_reproduced':s['conflict_reproduced'],'conflict_facts':s['conflict_facts'],'parameter_sweep_count':s['parameter_sweep_count'],'all_graph_exact':s['all_graph_exact'],'all_cone_bounds_hold':s['all_cone_bounds_hold'],'broadcast_shortcut_worlds':s['broadcast_shortcut_worlds'],'structural_abstraction_name':s['structural_abstraction_name']})
    b='<text x="25" y="70" font-size="14" font-family="sans-serif">Certificate calibration beyond observation-sound classes</text>'; y=105
    for cid,c in sorted(cal['cases'].items()):
        vs=c['version_space']; b+=f'<rect x="25" y="{y-12}" width="140" height="16" fill="#4a6f8c"/><text x="25" y="{y}" font-size="11" font-family="sans-serif">{cid}: heldout={c["heldout"]}, compat={vs.get("compatible")}, card={vs.get("version_space_cardinality")}, reason={vs.get("reason")}</text>'; y+=22
    b+=f'<text x="25" y="{y+8}" font-size="12" font-family="sans-serif">in-class={s["calibration_in_class"]}; heldout={s["calibration_heldout"]}; calibration={s["calibration_table"]}</text>'
    svg('certificate_calibration_broader.svg','Stage-5 certificate calibration with structural priors and valid-support out-of-class detection',b,
      {'figure':'certificate_calibration_broader','stage':5,'calibration_in_class':s['calibration_in_class'],'calibration_heldout':s['calibration_heldout'],'calibration_table':s['calibration_table'],'detection_rate':s['out_of_class_detection_rate'],'zero_confident_wrong':s['zero_confident_wrong_heldout_predictions'],'not_observation_sound_evidence':s['not_observation_sound_evidence'],'nonidentifiability_certificate':s['nonidentifiability_certificate']},height=780)
    b='<text x="25" y="70" font-size="14" font-family="sans-serif">Stage-4 open question dispositions and physical-lift scoping</text>'; y=105
    for k,v in s['dispositions'].items():
        b+=f'<rect x="25" y="{y-12}" width="180" height="16" fill="#6b5ca5"/><text x="25" y="{y}" font-size="11" font-family="sans-serif">{k}: {v["status"]}</text>'; y+=26
    b+=f'<text x="25" y="{y+8}" font-size="12" font-family="sans-serif">physical_lifts_status={s["physical_lifts_status"]}; preservation hashes present={len(s["preservation_attestation"])}</text>'
    svg('stage5_dispositions_scope.svg','Stage-5 explicit dispositions for Stage-4 open questions and unclaimed physical lifts',b,
      {'figure':'stage5_dispositions_scope','stage':5,'disposition_statuses':{k:v['status'] for k,v in s['dispositions'].items()},'physical_lifts_status':s['physical_lifts_status'],'lean_theorem_checks':s['lean_theorem_checks'],'preservation_keys':sorted(s['preservation_attestation'].keys())})
    return len(list(OUT.glob('*.svg')))
