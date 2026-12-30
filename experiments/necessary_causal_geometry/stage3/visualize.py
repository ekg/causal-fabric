from __future__ import annotations
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent; ROOT=next(p for p in HERE.parents if (p/'.git').exists())
OUT=ROOT/'notes/necessary_causal_geometry/stage3/visualizations'; OUT.mkdir(parents=True,exist_ok=True)
def esc(x): return str(x).replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')
def svg(name,title,body,meta,height=740):
    m=json.dumps(meta,sort_keys=True,separators=(',',':'))
    (OUT/name).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="950" height="{height}" viewBox="0 0 950 {height}" role="img" aria-label="{esc(title)}"><title>{esc(title)}</title><desc>Stage-3 causal geometry semantic visualization: {esc(title)}</desc><metadata>{esc(m)}</metadata><rect width="950" height="{height}" fill="#fafafa"/><text x="25" y="38" font-size="19" font-family="sans-serif" font-weight="bold">{esc(title)}</text>{body}</svg>')
def generate(r):
    s=r['summary']; lr=r['open_frontiers']; wa=lr['world_analysis']; stoch=lr['stochastic_birthdeath']; nd=lr['nondeterministic_repair']; ev=lr['blinded_lab']['evaluation']
    b='<text x="25" y="70" font-size="14" font-family="sans-serif">All-n symbolic family formulas and linear gap law</text>'; y=105
    for c in lr['formula_checks']:
        if c['n']==4 and c['family'] in ('copy_chain_full','copy_cycle_full','dead_shortcut_chain','hidden_edge_chain','guarded_slice_chain','restricted_access_chain'):
            b+=f'<rect x="25" y="{y-12}" width="{90+10*c["mismatch_count"]}" height="16" fill="#4a6f8c"/><text x="25" y="{y}" font-size="11" font-family="sans-serif">{c["world"]}: formula={c["formula_matches"]}, mismatch={c["mismatch_count"]}, gap={c["gap_example"]}</text>'; y+=23
    b+=f'<text x="25" y="{y+10}" font-size="12" font-family="sans-serif">all formula matches={s["all_formula_matches"]}; dead gaps={s["dead_shortcut_gaps"]}</text>'
    m1={'figure':'all_n_distance_families','stage':3,'world_count':s['world_count'],'world_sizes':s['world_sizes'],'formula_check_count':s['formula_check_count'],'all_formula_matches':s['all_formula_matches'],'dead_shortcut_gaps':s['dead_shortcut_gaps'],'symbolic_family_count':s['symbolic_family_count']}
    svg('all_n_distance_families.svg','Stage-3 all-n symbolic distances, dead-shortcut linear gap and guarded blocking',b,m1)
    b='<text x="25" y="70" font-size="14" font-family="sans-serif">Birth-death closed-form stochastic theorem and nondeterministic repair criterion</text>'; y=105
    for st in stoch[:6]:
        b+=f'<rect x="25" y="{y-12}" width="{100+15*len(st["closed_form_h"])}" height="16" fill="#5a8c6f"/><text x="25" y="{y}" font-size="11" font-family="sans-serif">{st["id"]}: h={st["closed_form_h"]}, rho={st["rho"]}, trap={st["trap_reachable"]}, match={st["formula_matches_exact"]}</text>'; y+=22
    b+=f'<text x="25" y="{y+10}" font-size="12" font-family="sans-serif">nondet models={s["nondet_model_count"]}, guaranteed={s["nondet_guaranteed_count"]}</text>'
    m2={'figure':'stochastic_nondet_theorems','stage':3,'stochastic_model_count':s['stochastic_model_count'],'stochastic_all_formula_match':s['stochastic_all_formula_match'],'nondet_model_count':s['nondet_model_count'],'nondet_guaranteed_count':s['nondet_guaranteed_count']}
    svg('stochastic_nondet_theorems.svg','Stage-3 exact birth-death closed form and nondeterministic repair attractor criterion',b,m2)
    b='<text x="25" y="70" font-size="14" font-family="sans-serif">Committed continuous BD_m(r,q) class: continuum version spaces and out-of-class detection</text>'; y=105
    b+=f'<text x="25" y="{y}" font-size="12" font-family="sans-serif">in-class={s["blinded_in_class"]}; heldout={s["blinded_heldout_family"]}; calibration={s["calibration_table"]}</text>'; y+=30
    for row in s['coverage_table']:
        b+=f'<rect x="25" y="{y-12}" width="{80+25*(1 if row["compatible"] else 0)}" height="16" fill="#6b5ca5"/><text x="25" y="{y}" font-size="11" font-family="sans-serif">{row["case"]}: heldout={row["heldout_family"]}, compat={row["compatible"]}, cardinality={row["cardinality"]}, detected={row["out_of_class_detected"]}, q_int={row["q_interval"]}, abstain={row["abstention_rate"]}</text>'; y+=23
    b+=f'<text x="25" y="{y+10}" font-size="11" font-family="sans-serif">zero wrong={s["zero_confident_wrong_heldout"]}; undetected out-of-class confident={s["undetected_out_of_class_confident_predictions"]}; steps={s["generation_log_steps"]}</text>'
    m3={'figure':'continuous_blinded_coverage','stage':3,'blinded_in_class':s['blinded_in_class'],'blinded_heldout_family':s['blinded_heldout_family'],'calibration_table':s['calibration_table'],'zero_confident_wrong_heldout':s['zero_confident_wrong_heldout'],'out_of_class_detection_rate':s['out_of_class_detection_rate'],'coverage_table':s['coverage_table'],'generation_log_steps':s['generation_log_steps']}
    svg('continuous_blinded_coverage.svg','Stage-3 continuous-hypothesis-class blinded lab coverage and calibration',b,m3,height=780)
    return len(list(OUT.glob('*.svg')))
