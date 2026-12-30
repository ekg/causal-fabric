from __future__ import annotations
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent; ROOT=next(p for p in HERE.parents if (p/'.git').exists())
OUT=ROOT/'notes/necessary_causal_geometry/stage2/visualizations'; OUT.mkdir(parents=True,exist_ok=True)
def esc(x): return str(x).replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')
def svg(name,title,body,meta,height=720):
    m=json.dumps(meta,sort_keys=True,separators=(',',':'))
    (OUT/name).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="950" height="{height}" viewBox="0 0 950 {height}" role="img" aria-label="{esc(title)}"><title>{esc(title)}</title><desc>Stage-2 causal geometry semantic visualization: {esc(title)}</desc><metadata>{esc(m)}</metadata><rect width="950" height="{height}" fill="#fafafa"/><text x="25" y="38" font-size="19" font-family="sans-serif" font-weight="bold">{esc(title)}</text>{body}</svg>')
def generate(r):
    s=r['summary']; of=r['open_frontiers']; wa=of['world_analysis']; stoch=of['stochastic_repair']; ev=of['blinded_lab']['evaluation']
    b='<text x="25" y="70" font-size="14" font-family="sans-serif">Parametric distances: coincidence vs exact counterexample families</text>'; y=105
    for wid in ['chain_full_n3','chain_full_n4','chain_full_n5','cycle_full_n4','dead_shortcut_n3','dead_shortcut_n4','hidden_edge_n4','guarded_slice_n4','restricted_access_n4']:
        a=wa[wid]; b+=f'<rect x="25" y="{y-12}" width="{80+12*a["mismatch_count"]}" height="16" fill="#4a6f8c"/><text x="25" y="{y}" font-size="11" font-family="sans-serif">{wid}: n={a["n"]}, mismatch={a["mismatch_count"]}, all_equal={a["all_equal"]}, families={a["family"]}</text>'; y+=24
    b+=f'<text x="25" y="{y+10}" font-size="12" font-family="sans-serif">coincidence worlds={s["coincidence_count"]}/{s["world_count"]}; counterexamples={s["counterexample_count"]}</text>'
    m1={'figure':'parametric_distance_families','stage':2,'world_count':s['world_count'],'world_sizes':s['world_sizes'],'families':s['families'],'coincidence_count':s['coincidence_count'],'counterexample_count':s['counterexample_count'],'coincidence_worlds':s['coincidence_worlds'],'counterexample_worlds':s['counterexample_worlds']}
    svg('parametric_distance_families.svg','Stage-2 parametric distance coincidence and exact obstruction families',b,m1)
    b='<text x="25" y="70" font-size="14" font-family="sans-serif">Exact rational damage/noise/repair hitting probabilities and control signatures</text>'; y=105
    for st in stoch:
        b+=f'<rect x="25" y="{y-12}" width="{120+30*len(st["h"])}" height="16" fill="#5a8c6f"/><text x="25" y="{y}" font-size="12" font-family="sans-serif">{st["model_id"]}: h={st["h"]}, traps={st.get("bottom_traps_avoiding_target")}, harmonic={st["harmonic_exact"]}</text>'; y+=26
    b+=f'<text x="25" y="{y+10}" font-size="12" font-family="sans-serif">controls={s["families"]}</text>'
    m2={'figure':'stochastic_controls','stage':2,'stochastic_summary':s['stochastic_summary'],'families':s['families'],'world_sizes':s['world_sizes']}
    svg('stochastic_controls.svg','Stage-2 exact stochastic repair and parametric control families',b,m2)
    b='<text x="25" y="70" font-size="14" font-family="sans-serif">Committed-class blinded lab: in-class vs held-out parametric families</text>'; y=105
    b+=f'<text x="25" y="{y}" font-size="12" font-family="sans-serif">in-class={s["blinded_in_class"]}; heldout={s["blinded_heldout_family"]}; calibration={s["calibration_table"]}</text>'; y+=30
    for cid,c in ev['cases'].items():
        b+=f'<rect x="25" y="{y-12}" width="{80+25*c["compatible_count"]}" height="16" fill="#6b5ca5"/><text x="25" y="{y}" font-size="11" font-family="sans-serif">{cid}: {c["world_id"]}, heldout={c["is_heldout_family"]}, version={c["compatible_count"]}, detected={c["out_of_class_detected"]}, wrong={c["wrong_cells"]}</text>'; y+=22
    b+=f'<text x="25" y="{y+10}" font-size="11" font-family="sans-serif">commitment steps={s["generation_log_steps"]}; zero confident wrong held-out={s["zero_confident_wrong_heldout"]}; detection={s["out_of_class_detection_rate"]}</text>'
    m3={'figure':'blinded_commitment_calibration','stage':2,'blinded_in_class':s['blinded_in_class'],'blinded_heldout_family':s['blinded_heldout_family'],'calibration_table':s['calibration_table'],'zero_confident_wrong_heldout':s['zero_confident_wrong_heldout'],'out_of_class_detection_rate':s['out_of_class_detection_rate'],'generation_log_steps':s['generation_log_steps'],'case_outcomes':{cid:c['out_of_class_detected'] for cid,c in ev['cases'].items()}}
    svg('blinded_commitment_calibration.svg','Stage-2 committed-class blinded lab and out-of-class calibration',b,m3,height=760)
    return len(list(OUT.glob('*.svg')))
