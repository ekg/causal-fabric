from __future__ import annotations
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent; ROOT=next(p for p in HERE.parents if (p/'.git').exists())
OUT=ROOT/'notes/necessary_causal_geometry/stage6/visualizations'; OUT.mkdir(parents=True,exist_ok=True)
def esc(x): return str(x).replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')
def svg(name,title,body,meta,height=780):
    m=json.dumps(meta,sort_keys=True,separators=(',',':'))
    (OUT/name).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="950" height="{height}" viewBox="0 0 950 {height}" role="img" aria-label="{esc(title)}"><title>{esc(title)}</title><desc>Stage-6 causal geometry semantic visualization: {esc(title)}</desc><metadata>{esc(m)}</metadata><rect width="950" height="{height}" fill="#fafafa"/><text x="25" y="38" font-size="19" font-family="sans-serif" font-weight="bold">{esc(title)}</text>{body}</svg>')
def generate(r):
    s=r['summary']; st=r['open_frontiers']['structural']; adv=r['open_frontiers']['adversarial_calibration']
    b='<text x="25" y="70" font-size="14" font-family="sans-serif">Decidable structural criterion, extended sweep and boundary counterexamples</text>'; y=105
    for k,v in s['boundary_counterexamples'].items():
        b+=f'<rect x="25" y="{y-12}" width="160" height="16" fill="#8c4a4a"/><text x="25" y="{y}" font-size="11" font-family="sans-serif">{k}: in_fragment={v["in_fragment"]}, pair={v["pair"]}, dep={v["d_dep"]}, op={v["d_op"]}, witness={v["witness"]}</text>'; y+=24
    b+=f'<text x="25" y="{y+8}" font-size="12" font-family="sans-serif">worlds={s["structural_world_count"]}; fragment={s["fragment_world_count"]}; outside={s["outside_fragment_world_count"]}; centralized={s["control_centralized_count"]}; small_n={s["small_n_count"]}; exact={s["fragment_criterion_exact_all"]}; cone={s["nonbroadcast_cone_holds_all"]}</text>'
    svg('structural_criterion_boundary.svg','Stage-6 decidable structural criterion, extended sweep and boundary counterexamples',b,
      {'figure':'structural_criterion_boundary','stage':6,'structural_world_count':s['structural_world_count'],'fragment_world_count':s['fragment_world_count'],'outside_fragment_world_count':s['outside_fragment_world_count'],'fragment_criterion_exact_all':s['fragment_criterion_exact_all'],'nonbroadcast_cone_holds_all':s['nonbroadcast_cone_holds_all'],'control_centralized_count':s['control_centralized_count'],'small_n_count':s['small_n_count'],'boundary_counterexamples':s['boundary_counterexamples']})
    b='<text x="25" y="70" font-size="14" font-family="sans-serif">Adversarial calibration regimes: signed trust vs untrusted forged/withheld certificates</text>'; y=105
    for name,m in [('signed_in_class',s['signed_in_class']),('signed_heldout',s['signed_heldout']),('naive_heldout',s['naive_heldout']),('abstain_heldout',s['abstain_heldout'])]:
        b+=f'<rect x="25" y="{y-12}" width="160" height="16" fill="#4a6f8c"/><text x="25" y="{y}" font-size="11" font-family="sans-serif">{name}: {m}</text>'; y+=24
    b+=f'<text x="25" y="{y+8}" font-size="12" font-family="sans-serif">trust assumptions: {len(s["trust_assumptions"])}; impossibility pairs: {len(s["impossibility_pairs"])}</text>'
    svg('adversarial_calibration_regimes.svg','Stage-6 adversarial calibration regimes for forged, altered and withheld certificates',b,
      {'figure':'adversarial_calibration_regimes','stage':6,'signed_in_class':s['signed_in_class'],'signed_heldout':s['signed_heldout'],'signed_zero_wrong':s['signed_zero_wrong'],'signed_zero_undetected':s['signed_zero_undetected'],'naive_heldout':s['naive_heldout'],'naive_wrong_total':s['naive_wrong_total'],'abstain_heldout':s['abstain_heldout'],'abstain_zero_wrong':s['abstain_zero_wrong'],'abstain_zero_undetected_confident':s['abstain_zero_undetected_confident'],'impossibility_pairs':s['impossibility_pairs']},height=800)
    b='<text x="25" y="70" font-size="14" font-family="sans-serif">Stage-5 open question dispositions and physical-lift scope</text>'; y=105
    for k,v in s['dispositions'].items():
        b+=f'<rect x="25" y="{y-12}" width="190" height="16" fill="#6b5ca5"/><text x="25" y="{y}" font-size="11" font-family="sans-serif">{k}: {v["status"]}</text>'; y+=26
    b+=f'<text x="25" y="{y+8}" font-size="12" font-family="sans-serif">physical_lifts_status={s["physical_lifts_status"]}; lean_theorems={len(s["lean_theorem_checks"])}; preservation_keys={len(s["preservation_attestation"])}</text>'
    svg('stage6_dispositions_scope.svg','Stage-6 dispositions for Stage-5 open questions and unclaimed physical lifts',b,
      {'figure':'stage6_dispositions_scope','stage':6,'disposition_statuses':{k:v['status'] for k,v in s['dispositions'].items()},'physical_lifts_status':s['physical_lifts_status'],'lean_theorem_checks':s['lean_theorem_checks'],'preservation_keys':sorted(s['preservation_attestation'].keys())})
    return len(list(OUT.glob('*.svg')))
