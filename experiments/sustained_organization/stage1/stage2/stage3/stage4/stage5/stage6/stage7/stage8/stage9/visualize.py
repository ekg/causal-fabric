"""Deterministic Stage-9 SVGs with semantic metadata."""
from __future__ import annotations
import json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[10]
sys.path.insert(0,str(ROOT))
OUT=ROOT/'notes/sustained_organization/stage1/stage2/stage3/stage4/stage5/stage6/stage7/stage8/stage9/visualizations'; OUT.mkdir(parents=True,exist_ok=True)
def esc(x): return str(x).replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')
def svg(name,title,body,meta,height=650):
    m=json.dumps(meta,sort_keys=True,separators=(',',':'))
    (OUT/name).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="950" height="{height}" viewBox="0 0 950 {height}"><metadata>{esc(m)}</metadata><rect width="950" height="{height}" fill="#fafafa"/><text x="25" y="38" font-size="19" font-family="sans-serif" font-weight="bold">{esc(title)}</text>{body}</svg>')
def generate(r):
    s=r['summary']; of=r['open_frontiers']; fl=of['fixed_library']; rn=of['rational']; st=of['stochastic']; nd=of['nondeterministic']; rp=of['repair_paths']; sg=of['strategy']; au=of['conditions_audit']
    # 1 fixed/ring invariants
    b='<text x="25" y="70" font-size="14" font-family="sans-serif">Ring/complete arbitrary-k local invariants, k4 minimal separator, infinite family witnesses</text>'; y=105
    for k in ('k2_ring','k2_complete','k3_ring','k3_complete','k4_ring','k4_complete'):
        v=s['fixed_library_relation_counts'][k]; b+=f'<rect x="310" y="{y-12}" width="{30+min(450,v//13)}" height="16" fill="#4a6f8c"/><text x="25" y="{y}" font-size="12" font-family="sans-serif">{k}: {v}</text>'; y+=24
    b+=f'<text x="25" y="{y+10}" font-size="12" font-family="sans-serif">ring_only_k4={s["fixed_library_ring_only_k4"]}, intersection={s["fixed_library_k4_intersection"]}; sep complete_inv={s["fixed_library_separator_complete_invariant_holds"]}, ring_inv={s["fixed_library_separator_ring_invariant_holds"]}; all_ring={s["fixed_library_all_ring_invariant"]}; all_complete={s["fixed_library_all_complete_invariant"]}; k5 sample={s["fixed_library_k5_sample_checked"]} ok={s["fixed_library_k5_parity_ok"]}</text>'
    b+=f'<text x="25" y="{y+34}" font-size="12" font-family="sans-serif">infinite const0 nonloop edges={s["fixed_library_infinite_family_edges"]}; separator rows={s["fixed_library_separator_rows"]}</text>'
    b+=f'<text x="25" y="{y+58}" font-size="12" font-family="sans-serif">ring_rule6_k3_rows={s["fixed_library_ring_rule6_k3_rows"]}, flip={s["fixed_library_ring_rule6_flip_table"]}, allowed_ring={s["fixed_library_ring_rule6_allowed_ring"]}, allowed_complete={s["fixed_library_ring_rule6_allowed_complete"]}; ring_tables={s["fixed_library_ring_allowed_tables"]}; complete_tables={s["fixed_library_complete_allowed_tables"]}</text>'
    m1={'figure':'fixed_ring_invariants','stage':9,'fixed_library_relation_counts':s['fixed_library_relation_counts'],
      'fixed_library_ring_only_k4':s['fixed_library_ring_only_k4'],'fixed_library_k4_intersection':s['fixed_library_k4_intersection'],
      'fixed_library_separator_rows':s['fixed_library_separator_rows'],
      'fixed_library_separator_complete_invariant_holds':s['fixed_library_separator_complete_invariant_holds'],
      'fixed_library_separator_ring_invariant_holds':s['fixed_library_separator_ring_invariant_holds'],
      'fixed_library_all_ring_invariant':s['fixed_library_all_ring_invariant'],
      'fixed_library_all_complete_invariant':s['fixed_library_all_complete_invariant'],
      'fixed_library_infinite_family_edges':s['fixed_library_infinite_family_edges'],
      'fixed_library_k5_sample_checked':s['fixed_library_k5_sample_checked'],
      'fixed_library_k5_parity_ok':s['fixed_library_k5_parity_ok'],
      'fixed_library_ring_rule6_k3_rows':s['fixed_library_ring_rule6_k3_rows'],
      'fixed_library_ring_rule6_flip_table':s['fixed_library_ring_rule6_flip_table'],
      'fixed_library_ring_rule6_allowed_ring':s['fixed_library_ring_rule6_allowed_ring'],
      'fixed_library_ring_rule6_allowed_complete':s['fixed_library_ring_rule6_allowed_complete'],
      'fixed_library_ring_allowed_tables':s['fixed_library_ring_allowed_tables'],
      'fixed_library_complete_allowed_tables':s['fixed_library_complete_allowed_tables']}
    svg('fixed_ring_invariants.svg','Stage-9 ring/complete arbitrary-k invariants and minimal witnesses',b,m1)
    # 2 corrected simulator
    w10=s['corrected_word10']; thr=s['corrected_threshold_certificate']
    b='<text x="25" y="70" font-size="14" font-family="sans-serif">Corrected multi-symbol simulator: raw dynamics, exact trace distributions, TV, threshold, repair costs</text>'; y=105
    b+=f'<text x="25" y="{y}" font-size="13" font-family="sans-serif">word10 repair: A={w10["A_corrected"]}, B_corrected={w10["B_corrected"]}, B_old={w10["B_old_absorbing"]}; TV corrected={w10["tv_corrected"]} vs old={w10["tv_old"]}</text>'; y+=28
    b+=f'<text x="25" y="{y}" font-size="13" font-family="sans-serif">word1 support_only_cannot_separate={thr["support_only_cannot_separate_word1"]}, hit A/B={thr["word1_hitting_A"]}/{thr["word1_hitting_B"]}, threshold={thr["threshold"]}, probability separates={thr["probability_threshold_separates_word1"]}</text>'; y+=28
    b+=f'<text x="25" y="{y}" font-size="13" font-family="sans-serif">certificates={s["corrected_trace_certificate_count"]}; repair costs={s["corrected_repair_cost_summary"]}; policy missing={s["corrected_policy_missing_action_costs"]}</text>'; y+=28
    for pol in ('partial','enabled_edge_repair','full'):
        tv=s['corrected_threshold_certificate'].get('threshold','')
        b+=f'<rect x="25" y="{y-12}" width="{100+int(s["corrected_repair_cost_summary"][pol]["A"]==0)*120}" height="16" fill="#5a8c6f"/><text x="25" y="{y}" font-size="12" font-family="sans-serif">policy {pol}: repair A/B={s["corrected_repair_cost_summary"][pol]["A"]}/{s["corrected_repair_cost_summary"][pol]["B"]}</text>'; y+=24
    m2={'figure':'corrected_simulator_multisymbol','stage':9,'corrected_word10':w10,'corrected_threshold_certificate':thr,
      'corrected_policy_missing_action_costs':s['corrected_policy_missing_action_costs'],
      'corrected_repair_cost_summary':s['corrected_repair_cost_summary'],
      'corrected_trace_certificate_count':s['corrected_trace_certificate_count']}
    svg('corrected_simulator_multisymbol.svg','Stage-9 corrected multi-symbol stochastic simulator and derived certificates',b,m2)
    # 3 generalized criteria
    n2=s['nd_n2']; n3=nd['n3_first_separating']
    b='<text x="25" y="70" font-size="14" font-family="sans-serif">Generalized criteria: rational restricted reachability, arbitrary-n subset bound, 0/1 repair potentials</text>'; y=105
    b+=f'<text x="25" y="{y}" font-size="13" font-family="sans-serif">trap chain h={s["rational_trap_h"]}, repaired h={s["rational_trap_repaired_h"]}, naive det={s["rational_naive_det"]} singular={s["rational_naive_singular"]}, threshold cert separates={s["rational_repair_threshold_certificate"]["threshold_separates"]}</text>'; y+=28
    b+=f'<text x="25" y="{y}" font-size="13" font-family="sans-serif">nd2: machines={n2["machines"]}, pairs={n2["pairs"]}, eq={n2["trace_equivalent_pairs"]}, dist={n2["distinguishable_pairs"]}, maxlen={n2["max_shortest_distinguishing_length"]}, bound={n2["subset_product_bound"]}</text>'; y+=28
    b+=f'<text x="25" y="{y}" font-size="13" font-family="sans-serif">nd3 first separating: shortest={s["nd_n3_shortest_length"]}, word={s["nd_n3_witness_word"]}, traces={s["nd_n3_witness_traces"]}, subset bound={s["nd_n3_bound"]}, witness bound={s["nd_n3_partition_bound"]}</text>'; y+=28
    b+=f'<text x="25" y="{y}" font-size="13" font-family="sans-serif">0/1 greedy min={rp["greedy_counterexample"]["min_cost"]} word={rp["greedy_counterexample"]["path_word"]}; gadget A partial min={rp["gadget_A_partial"]["min_cost"]} word={rp["gadget_A_partial"]["path_word"]}; gadget B partial min={rp["gadget_B_partial"]["min_cost"]}</text>'; y+=28
    b+=f'<text x="25" y="{y}" font-size="13" font-family="sans-serif">potentials lower bound: greedy={rp["greedy_counterexample"]["potentials_satisfy_lower_bound"]}, A={rp["gadget_A_partial"]["potentials_satisfy_lower_bound"]}, B={rp["gadget_B_partial"]["potentials_satisfy_lower_bound"]}</text>'
    m3={'figure':'generalized_criteria_certificates','stage':9,'rational_trap_h':s['rational_trap_h'],
      'rational_trap_repaired_h':s['rational_trap_repaired_h'],'rational_naive_det':s['rational_naive_det'],
      'rational_naive_singular':s['rational_naive_singular'],'rational_repair_threshold_certificate':s['rational_repair_threshold_certificate'],
      'rational_support_only_p1_failure':s['rational_support_only_p1_failure'],
      'nd_n2':n2,'nd_n3_shortest_length':s['nd_n3_shortest_length'],'nd_n3_witness_word':s['nd_n3_witness_word'],
      'nd_n3_witness_traces':s['nd_n3_witness_traces'],'nd_n3_bound':s['nd_n3_bound'],'nd_n3_partition_bound':s['nd_n3_partition_bound'],
      'repair_greedy':s['repair_greedy'],'repair_gadget_A_partial':s['repair_gadget_A_partial'],'repair_gadget_B_partial':s['repair_gadget_B_partial']}
    svg('generalized_criteria_certificates.svg','Stage-9 generalized rational/nondeterministic/0-1 repair certificates',b,m3,height=720)
    # 4 policy/Pareto/caps/audit
    b='<text x="25" y="70" font-size="14" font-family="sans-serif">Policy-tree attainment, bounded Pareto frontiers, non-candidate caps, Stage8 conditions audit</text>'; y=105
    pa=s['policy_attainment']
    b+=f'<text x="25" y="{y}" font-size="13" font-family="sans-serif">policy tree: q={pa["expected_queries"]}, e={pa["error_probability"]}, a={pa["abstention_probability"]}, scalar={pa["scalar_cost"]}, verified={pa["policy_verified_equal_dp"]}; scalar_dp={s["strategy_scalar_dp_count"]} all={s["strategy_scalar_dp_all_verified"]}</text>'; y+=28
    b+=f'<text x="25" y="{y}" font-size="13" font-family="sans-serif">Pareto full-trace two-outcome H2 points={s["pareto_full_trace_two_outcome_H2"]}; final-output H2 count={s["pareto_final_output_H2_count"]}</text>'; y+=28
    for row in s['noncandidate_caps']:
        b+=f'<rect x="25" y="{y-12}" width="{30+row["length"]*8}" height="16" fill="#8c6f4a"/><text x="25" y="{y}" font-size="11" font-family="sans-serif">t={row["t"]} len={row["length"]} hamming={row["hamming"]} error={row["error"]}</text>'; y+=22
    b+=f'<text x="25" y="{y+10}" font-size="13" font-family="sans-serif">conditions audit: count={s["conditions_audit_summary"]["condition_count"]}, true={s["conditions_audit_summary"]["true_counterexample_count"]}, boundary={s["conditions_audit_summary"]["scope_demarcation_boundary_count"]}, untyped={s["conditions_audit_summary"]["untyped_count"]}, all_typed={s["conditions_audit_summary"]["all_typed"]}</text>'
    m4={'figure':'policy_attainment_pareto_caps','stage':9,'policy_attainment':pa,
      'strategy_scalar_dp_count':s['strategy_scalar_dp_count'],'strategy_scalar_dp_all_verified':s['strategy_scalar_dp_all_verified'],
      'strategy_loss_sweep_all_verified':s['strategy_loss_sweep_all_verified'],
      'pareto_full_trace_two_outcome_H2':s['pareto_full_trace_two_outcome_H2'],
      'pareto_final_output_H2_count':s['pareto_final_output_H2_count'],
      'noncandidate_caps':s['noncandidate_caps'],'conditions_audit_summary':s['conditions_audit_summary'],
      'conditions_audit_types':s['conditions_audit_types']}
    svg('policy_attainment_pareto_caps.svg','Stage-9 policy attainment, bounded Pareto/cap frontiers and conditions audit',b,m4,height=800)
    return len(list(OUT.glob('*.svg')))
if __name__=='__main__': print('use run_all.py')
