from __future__ import annotations
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent; ROOT=next(p for p in HERE.parents if (p/'.git').exists())
OUT=ROOT/'notes/necessary_causal_geometry/stage4/visualizations'; OUT.mkdir(parents=True,exist_ok=True)
def esc(x): return str(x).replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')
def svg(name,title,body,meta,height=740):
    m=json.dumps(meta,sort_keys=True,separators=(',',':'))
    (OUT/name).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="950" height="{height}" viewBox="0 0 950 {height}" role="img" aria-label="{esc(title)}"><title>{esc(title)}</title><desc>Stage-4 causal geometry semantic visualization: {esc(title)}</desc><metadata>{esc(m)}</metadata><rect width="950" height="{height}" fill="#fafafa"/><text x="25" y="38" font-size="19" font-family="sans-serif" font-weight="bold">{esc(title)}</text>{body}</svg>')
def generate(r):
    s=r['summary']; g=r['open_frontiers']['general']; cal=r['open_frontiers']['calibration']; ph=r['open_frontiers']['physical']
    b='<text x="25" y="70" font-size="14" font-family="sans-serif">General arbitrary-rule cone bound and conflict-network structural N&S refutation</text>'; y=105
    for c in g['conflict_refutations']:
        b+=f'<rect x="25" y="{y-12}" width="140" height="16" fill="#8c4a4a"/><text x="25" y="{y}" font-size="11" font-family="sans-serif">n={c["n"]}: sup={c["supplied"]}, dep={c["dependency"]}, op={c["operational"]}, witness={c["witness"]}</text>'; y+=24
    b+=f'<text x="25" y="{y+8}" font-size="12" font-family="sans-serif">cone_all_hold={s["general_cone_all_hold"]}; structural_ns_refuted={s["general_structural_ns_refuted"]}; worlds={s["general_world_count"]}</text>'
    svg('general_network_boundary.svg','Stage-4 general network boundary: cone lower bound and gate-conflict counterexample',b,
      {'figure':'general_network_boundary','stage':4,'general_world_count':s['general_world_count'],'conflict_world_count':s['conflict_world_count'],'general_cone_all_hold':s['general_cone_all_hold'],'general_structural_ns_refuted':s['general_structural_ns_refuted'],'conflict_refutations':s['conflict_refutations']})
    b='<text x="25" y="70" font-size="14" font-family="sans-serif">Generic homogeneous-template continuous calibration and valid-support detection</text>'; y=105
    for cid,c in sorted(cal['cases'].items()):
        vs=c['version_space']; b+=f'<rect x="25" y="{y-12}" width="120" height="16" fill="#4a6f8c"/><text x="25" y="{y}" font-size="11" font-family="sans-serif">{cid}: heldout={c["heldout"]}, compat={vs.get("compatible")}, card={vs.get("version_space_cardinality")}, reason={vs.get("reason")}</text>'; y+=22
    b+=f'<text x="25" y="{y+8}" font-size="12" font-family="sans-serif">in-class={s["calibration_in_class"]}; heldout={s["calibration_heldout"]}; calibration={s["calibration_table"]}</text>'
    svg('generic_template_calibration.svg','Stage-4 generic template calibration: continuum/singleton spaces and ambient detection',b,
      {'figure':'generic_template_calibration','stage':4,'calibration_in_class':s['calibration_in_class'],'calibration_heldout':s['calibration_heldout'],'calibration_table':s['calibration_table'],'detection_rate':s['out_of_class_detection_rate'],'zero_confident_wrong':s['zero_confident_wrong_heldout_predictions'],'all_membership_probes_certified':s['all_membership_probes_certified'],'heldout_behaviorally_distinct':s['heldout_behaviorally_distinct_families']},height=780)
    b='<text x="25" y="70" font-size="14" font-family="sans-serif">Physical lift non-identifiability and required extra axioms (scoped, not claimed)</text>'; y=105
    b+=f'<text x="25" y="{y}" font-size="12" font-family="sans-serif">operational pair equal={s["physical_operational_pair_equal"]}; supplied diff={s["physical_supplied_diff_pair"]}; scale causal same={s["physical_scale_same_causal_order"]}; proper time diff={s["physical_scale_diff_interval"]}</text>'; y+=30
    for a in ph['required_extra_axioms']:
        b+=f'<rect x="25" y="{y-12}" width="200" height="16" fill="#6b5ca5"/><text x="25" y="{y}" font-size="11" font-family="sans-serif">{a[:120]}</text>'; y+=22
    b+=f'<text x="25" y="{y+8}" font-size="12" font-family="sans-serif">{s["physical_disposition"][:180]}</text>'
    svg('physical_lift_scope.svg','Stage-4 physical lift non-identifiability and explicit extra-axiom scope',b,
      {'figure':'physical_lift_scope','stage':4,'physical_operational_pair_equal':s['physical_operational_pair_equal'],'physical_supplied_diff_pair':s['physical_supplied_diff_pair'],'physical_scale_same_causal_order':s['physical_scale_same_causal_order'],'physical_scale_diff_interval':s['physical_scale_diff_interval'],'physical_no_operational_function':s['physical_no_operational_function'],'physical_required_axioms_count':s['physical_required_axioms_count'],'physical_disposition':s['physical_disposition']},height=760)
    return len(list(OUT.glob('*.svg')))
