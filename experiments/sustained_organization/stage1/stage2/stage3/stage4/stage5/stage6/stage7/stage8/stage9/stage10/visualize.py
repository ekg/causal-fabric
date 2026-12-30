"""Deterministic Stage-10 SVGs with semantic metadata."""
from __future__ import annotations
import json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[11]
sys.path.insert(0,str(ROOT))
OUT=ROOT/'notes/sustained_organization/stage1/stage2/stage3/stage4/stage5/stage6/stage7/stage8/stage9/stage10/visualizations'; OUT.mkdir(parents=True,exist_ok=True)
def esc(x): return str(x).replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')
def svg(name,title,body,meta,height=650):
    m=json.dumps(meta,sort_keys=True,separators=(',',':'))
    (OUT/name).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="950" height="{height}" viewBox="0 0 950 {height}"><metadata>{esc(m)}</metadata><rect width="950" height="{height}" fill="#fafafa"/><text x="25" y="38" font-size="19" font-family="sans-serif" font-weight="bold">{esc(title)}</text>{body}</svg>')
def generate(r):
    s=r['summary']; of=r['open_frontiers']; cap=of['cap_error']; par=of['pareto_growth']; ctrl=of['controlled']; r2=of['ring_k2']; nd=of['nondeterministic']; au=of['audit_refinement']
    # 1 cap + pareto
    b='<text x="25" y="70" font-size="14" font-family="sans-serif">Exact odd-t H2 one-squash cap closed form and unbounded Pareto-growth family</text>'; y=105
    for row in s['cap_display_t_values']:
        b+=f'<rect x="300" y="{y-12}" width="{30+min(400,row["t"]*25)}" height="16" fill="#4a6f8c"/><text x="25" y="{y}" font-size="12" font-family="sans-serif">t={row["t"]} error={row["error"]}</text>'; y+=24
    b+=f'<text x="25" y="{y+10}" font-size="12" font-family="sans-serif">closed form: {s["cap_closed_form"]}; identity m0..30={s["cap_identity_checked_m0_30"]}; strict decrease={s["cap_strictly_decreasing_m0_30"]}; t13={s["cap_t13_error"]}</text>'; y+=34
    b+=f'<text x="25" y="{y}" font-size="12" font-family="sans-serif">pareto growth m={s["pareto_growth_m"]}; frontier sizes={s["pareto_growth_frontier_sizes"]}; all nondominated={s["pareto_growth_all_prefix_nondominated"]}</text>'
    m1={'figure':'cap_error_pareto_growth','stage':10,'cap_closed_form':s['cap_closed_form'],
      'cap_identity_checked_m0_30':s['cap_identity_checked_m0_30'],'cap_strictly_decreasing_m0_30':s['cap_strictly_decreasing_m0_30'],
      'cap_display_t_values':s['cap_display_t_values'],'cap_t13_error':s['cap_t13_error'],
      'pareto_growth_m':s['pareto_growth_m'],'pareto_growth_frontier_sizes':s['pareto_growth_frontier_sizes'],
      'pareto_growth_all_prefix_nondominated':s['pareto_growth_all_prefix_nondominated'],'pareto_growth_statement':s['pareto_growth_statement']}
    svg('cap_error_pareto_growth.svg','Stage-10 exact cap-error closed form and unbounded Pareto-growth obstruction',b,m1,height=720)
    # 2 controlled
    b='<text x="25" y="70" font-size="14" font-family="sans-serif">Controlled stochastic models with closed traps, exact restricted-B Fraction solver, minimal 2-state singular trap</text>'; y=105
    b+=f'<text x="25" y="{y}" font-size="13" font-family="sans-serif">baseline max={s["controlled_baseline_max"]}; repair_state1 max={s["controlled_repair_state1_max"]}; threshold={s["controlled_threshold"]} separates={s["controlled_threshold_separates"]}; policies={s["controlled_policy_count"]}; closed traps={s["controlled_closed_trap_counts"]}</text>'; y+=28
    b+=f'<text x="25" y="{y}" font-size="13" font-family="sans-serif">minimal trap2: {s["minimal_trap2"]}</text>'; y+=32
    for k,v in ctrl['configs'].items():
        b+=f'<rect x="25" y="{y-12}" width="{100+20*len(v["policies"])}" height="16" fill="#5a8c6f"/><text x="25" y="{y}" font-size="12" font-family="sans-serif">{k}: policies={len(v["policies"])}, max={v["max_h_start"]}, min={v["min_h_start"]}, traps={v["closed_trap_policies"]}</text>'; y+=24
    m2={'figure':'controlled_closed_traps','stage':10,'controlled_baseline_max':s['controlled_baseline_max'],
      'controlled_repair_state1_max':s['controlled_repair_state1_max'],'controlled_threshold':s['controlled_threshold'],
      'controlled_threshold_separates':s['controlled_threshold_separates'],'controlled_policy_count':s['controlled_policy_count'],
      'controlled_closed_trap_counts':s['controlled_closed_trap_counts'],'minimal_trap2':s['minimal_trap2']}
    svg('controlled_closed_traps.svg','Stage-10 controlled stochastic closed-trap solver and minimal polyhedral trap witness',b,m2)
    # 3 ring k2 + nondet
    b='<text x="25" y="70" font-size="14" font-family="sans-serif">Ring k=2 single-neighbor characterization/boundary obstruction and n=3 nondeterministic witness enumeration</text>'; y=105
    b+=f'<text x="25" y="{y}" font-size="13" font-family="sans-serif">k2 relations={s["ring_k2_relation_count"]}, all allowed-table invariant={s["ring_k2_all_local_invariant_allowed"]}, boundary witness={s["ring_k2_boundary_witness"]}</text>'; y+=28
    n3=s['nondet_n3_dfa']; nf=s['nondet_n3_nfa_witness']
    b+=f'<text x="25" y="{y}" font-size="13" font-family="sans-serif">n2 machines={s["nondet_n2"]["machines"]}, pairs={s["nondet_n2"]["pairs"]}, max={s["nondet_n2"]["max_shortest_distinguishing_length"]}; n3 DFA reps={n3["symmetry_reps"]}, pair_cases={n3["pair_cases_checked"]}, max={n3["max_shortest_length"]}, word={n3["max_witness"]["word"]}</text>'; y+=28
    b+=f'<text x="25" y="{y}" font-size="13" font-family="sans-serif">n3 subset pair cases={s["nondet_n3_subset_pair_cases"]}; n3 NFA witness shortest={nf["shortest_length"]}, word={nf["word"]}, masks A={nf["trace_masks_A"]}, B={nf["trace_masks_B"]}, shorter equal={nf["all_shorter_words_equal"]}; exact bounds={s["nondet_bounds_n3"]}; exhaustive max={s["nondet_n3_exhaustive_summary"]["max_shortest_length"]}, classes={s["nondet_n3_exhaustive_summary"]["behavior_equivalence_classes"]}, depth7 split={s["nondet_n3_exhaustive_summary"]["depth7_split_groups"]}</text>'; y+=28
    b+=f'<text x="25" y="{y}" font-size="13" font-family="sans-serif">growth family n/length: {[(r["n"],r["shortest_length"]) for r in s["nondet_growth_rows"]]}; upper bounds {[(r["n"],r["upper_bound"]) for r in s["nondet_growth_rows"]]}</text>'
    m3={'figure':'ring_k2_nondeterministic','stage':10,'ring_k2_relation_count':s['ring_k2_relation_count'],
      'ring_k2_all_local_invariant_allowed':s['ring_k2_all_local_invariant_allowed'],'ring_k2_boundary_witness':s['ring_k2_boundary_witness'],
      'nondet_n2':s['nondet_n2'],'nondet_n3_dfa':n3,'nondet_n3_subset_pair_cases':s['nondet_n3_subset_pair_cases'],
      'nondet_n3_nfa_witness':nf,'nondet_growth_rows':s['nondet_growth_rows'],'nondet_bounds_n3':s['nondet_bounds_n3'],'nondet_n3_exhaustive_summary':s['nondet_n3_exhaustive_summary']}
    svg('ring_k2_nondeterministic.svg','Stage-10 ring k2 boundary characterization and n3 nondeterministic/growth witnesses',b,m3,height=720)
    # 4 audit/minimality/lean
    b='<text x="25" y="70" font-size="14" font-family="sans-serif">Refined Stage-8/9 audit typing, explicit minimality definition/checks, Lean axiom scope</text>'; y=105
    b+=f'<text x="25" y="{y}" font-size="13" font-family="sans-serif">audit conditions={s["audit_refinement_summary"]["condition_count"]}, types={s["audit_refinement_summary"]["type_counts"]}, untyped={s["audit_refinement_summary"]["untyped_count"]}, all_typed={s["audit_refinement_summary"]["all_typed"]}</text>'; y+=28
    b+=f'<text x="25" y="{y}" font-size="12" font-family="sans-serif">{s["audit_minimality_definition"]}</text>'; y+=28
    for k,v in s['audit_minimality_checks'].items():
        b+=f'<rect x="25" y="{y-12}" width="{120 if v.get("verified") else 50}" height="16" fill="#6b5ca5"/><text x="25" y="{y}" font-size="11" font-family="sans-serif">{k}: size={v.get("witness_size")} checked={v.get("smaller_objects_checked",v.get("smaller_checked",v.get("smaller_objects")))} verified={v.get("verified")}</text>'; y+=22
    b+=f'<text x="25" y="{y+10}" font-size="12" font-family="sans-serif">Lean checks={s["lean_theorem_checks"]}</text>'
    m4={'figure':'audit_refinement_minimality','stage':10,'audit_refinement_summary':s['audit_refinement_summary'],
      'audit_minimality_definition':s['audit_minimality_definition'],'audit_minimality_checks':s['audit_minimality_checks'],
      'lean_theorem_checks':s['lean_theorem_checks'],'audit_witness_count':s['audit_witness_count']}
    svg('audit_refinement_minimality.svg','Stage-10 refined audit typing, explicit minimality checks and Lean scope',b,m4,height=760)
    return len(list(OUT.glob('*.svg')))
if __name__=='__main__': print('use run_all.py')
