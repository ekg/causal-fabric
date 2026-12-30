"""Deterministic Stage-8 SVGs with semantic metadata."""
from __future__ import annotations
import json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[9]
sys.path.insert(0,str(ROOT))
OUT=ROOT/'notes/sustained_organization/stage1/stage2/stage3/stage4/stage5/stage6/stage7/stage8/visualizations'; OUT.mkdir(parents=True,exist_ok=True)
def esc(x): return str(x).replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')
def svg(name,title,body,meta,height=600):
    m=json.dumps(meta,sort_keys=True,separators=(',',':'))
    (OUT/name).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="950" height="{height}" viewBox="0 0 950 {height}"><metadata>{esc(m)}</metadata><rect width="950" height="{height}" fill="#fafafa"/><text x="25" y="38" font-size="19" font-family="sans-serif" font-weight="bold">{esc(title)}</text>{body}</svg>')
def generate(r):
    s=r['summary']; of=r['open_frontiers']; fl=of['fixed_library']; rn=of['rational_normalization']; sg=of['strategy_general']; sc=of['stochastic_control']
    # 1 fixed library
    b='<text x="25" y="70" font-size="14" font-family="sans-serif">Fixed 8-rule async library arbitrary-k classification: flip functions, k4 ring/complete separator, infinite family</text>'; y=105
    for k in ('k2_ring','k2_complete','k3_ring','k3_complete','k4_ring','k4_complete'):
        v=s['fixed_library_relation_counts'][k]; b+=f'<rect x="300" y="{y-12}" width="{30+min(500,v//12)}" height="16" fill="#4a6f8c"/><text x="25" y="{y}" font-size="12" font-family="sans-serif">{k}: {v} unique relations</text>'; y+=24
    b+=f'<text x="25" y="{y+12}" font-size="13" font-family="sans-serif">k4 ring-only={s["fixed_library_ring_only_k4"]}, separator rules={s["fixed_library_separator_rules"]} schedule={s["fixed_library_separator_schedule"]}; flip classes={s["fixed_library_flip_function_classes"]}; complete formula={s["fixed_library_complete_formula_checked"]}; infinite family k={s["fixed_library_infinite_family_k"]}</text>'
    m1={'figure':'fixed_library_async','stage':8,'fixed_library_relation_counts':s['fixed_library_relation_counts'],
      'fixed_library_separator_k':s['fixed_library_separator_k'],'fixed_library_separator_rules':s['fixed_library_separator_rules'],
      'fixed_library_separator_schedule':s['fixed_library_separator_schedule'],'fixed_library_ring_only_k4':s['fixed_library_ring_only_k4'],
      'fixed_library_complete_formula_checked':s['fixed_library_complete_formula_checked'],
      'fixed_library_flip_function_classes':s['fixed_library_flip_function_classes'],'fixed_library_infinite_family_k':s['fixed_library_infinite_family_k'],
      'fixed_library_separator_complete_invariant_holds':s['fixed_library_separator_complete_invariant_holds'],
      'fixed_library_separator_rows_derived_from_raw':True}
    svg('fixed_library_async.svg','Stage-8 fixed-library async relation classification and ring/complete separation',b,m1)
    # 2 rational
    b='<text x="25" y="70" font-size="14" font-family="sans-serif">Exact rational hitting normalization: row-sum product scaling L and exact cross-multiplication certificates</text>'; y=105
    for label,val in [('L product of row sums',s['rational_example_L']),('scaled row sums equal L',int(s['rational_example_row_sums_equal'])),('cross-mul exact',int(s['rational_example_cross_mul'])),('enum kernels',s['rational_enumeration_kernels']),('enum hit checks',s['rational_enumeration_checks'])]:
        b+=f'<rect x="300" y="{y-12}" width="{30+min(500,val*4 if val<10 else min(500,val//3))}" height="16" fill="#5a8c6f"/><text x="25" y="{y}" font-size="12" font-family="sans-serif">{label}: {val}</text>'; y+=24
    b+=f'<text x="25" y="{y+12}" font-size="13" font-family="sans-serif">scaled weights={s["rational_example_scaled_weights"]}; hitting n1..3={s["rational_example_hits"]}; enum hash={s["rational_enumeration_hash"]}</text>'
    b+=f'<text x="25" y="{y+36}" font-size="13" font-family="sans-serif">rational clearing: D={s["rational_clearing_common_denominator_D"]}, cleared={s["rational_clearing_cleared_weights"]}, row_sums={s["rational_clearing_row_sums"]}, L={s["rational_clearing_L"]}, normalized={s["rational_clearing_normalized_scaled_weights"]}, identities={s["rational_clearing_identities"]}</text>'
    m2={'figure':'rational_normalization','stage':8,'rational_example_L':s['rational_example_L'],
      'rational_example_scaled_weights':s['rational_example_scaled_weights'],'rational_example_row_sums_equal':s['rational_example_row_sums_equal'],
      'rational_example_cross_mul':s['rational_example_cross_mul'],'rational_example_hits':s['rational_example_hits'],
      'rational_enumeration_kernels':s['rational_enumeration_kernels'],'rational_enumeration_checks':s['rational_enumeration_checks'],
      'rational_enumeration_hash':s['rational_enumeration_hash'],
      'rational_clearing_common_denominator_D':s['rational_clearing_common_denominator_D'],
      'rational_clearing_cleared_weights':s['rational_clearing_cleared_weights'],
      'rational_clearing_row_sums':s['rational_clearing_row_sums'],
      'rational_clearing_L':s['rational_clearing_L'],
      'rational_clearing_normalized_scaled_weights':s['rational_clearing_normalized_scaled_weights'],
      'rational_clearing_identities':s['rational_clearing_identities']}
    svg('rational_normalization.svg','Stage-8 arbitrary positive rational hitting normalization and exact scaling certificates',b,m2)
    # 3 strategy
    b='<text x="25" y="70" font-size="14" font-family="sans-serif">General Bellman horizon/loss DP and candidate-set-free repeating-query nonattainment obstruction</text>'; y=105
    for k in sorted(s['strategy_horizon_summary']):
        hs=s['strategy_horizon_summary'][k]; val=len(hs['horizons'])
        b+=f'<rect x="300" y="{y-12}" width="{30+val*40}" height="16" fill="#8c6f4a"/><text x="25" y="{y}" font-size="11" font-family="sans-serif">{k}: horizons={hs["horizons"]}, scalars={hs["scalars"]}, errors={hs["errors"]}, verified={hs["all_policy_verified"]}</text>'; y+=24
    b+=f'<text x="25" y="{y+12}" font-size="13" font-family="sans-serif">Non-candidate family odd t={s["non_candidate_family_t"]}; Bayes errors={s["non_candidate_family_errors"]}; strictly decreasing positive={s["non_candidate_strictly_decreasing"]}; infimum={s["non_candidate_infimum"]} not attained</text>'
    m3={'figure':'strategy_general_dp','stage':8,'strategy_horizon_summary':s['strategy_horizon_summary'],
      'strategy_loss_sweep_cases':s['strategy_loss_sweep_cases'],'strategy_loss_sweep_all_verified':s['strategy_loss_sweep_all_verified'],
      'non_candidate_family_t':s['non_candidate_family_t'],'non_candidate_family_errors':s['non_candidate_family_errors'],
      'non_candidate_strictly_decreasing':s['non_candidate_strictly_decreasing'],'non_candidate_infimum':s['non_candidate_infimum'],
      'lean_bellman_theorem':'stage8_bellman_general_optimality',
      'lean_repeating_query_theorems':['stage8_repeating_query_actual_trace_derivation','stage8_repeating_query_error_chain_derived']}
    svg('strategy_general_dp.svg','Stage-8 general exact-rational DP and non-candidate-set query obstruction',b,m3)
    # 4 stochastic gadget
    b='<text x="25" y="70" font-size="14" font-family="sans-serif">Stochastic partial control gadget: exact rational trace distributions full vs partial vs enabled-edge repair</text>'; y=105
    b+=f'<rect x="300" y="{y-12}" width="{30+int(s["stochastic_gadget_verified"])*300}" height="16" fill="#6b5ca5"/><text x="25" y="{y}" font-size="13" font-family="sans-serif">gadget verified={s["stochastic_gadget_verified"]}; partial word1 equal={s["stochastic_partial_word1_equal"]}; repair word1 TV={s["stochastic_repair_word1_tv"]}, supports equal={s["stochastic_repair_word1_supports_equal"]}; full word2 TV={s["stochastic_full_word2_tv"]}, supports equal={s["stochastic_full_word2_supports_equal"]}</text>'; y+=30
    b+=f'<text x="25" y="{y}" font-size="13" font-family="sans-serif">Repair threshold p=1/3: partial A/B=0/0, repair A/B=1/2 vs1/4, full action2 A/B=1/0; support-only separates={s["stochastic_repair_threshold"]["support_only_separates_repair_A_B"]}, probability threshold separates={s["stochastic_repair_threshold"]["probability_threshold_separates_repair_A_B"]}</text>'
    m4={'figure':'stochastic_gadget_modes','stage':8,'stochastic_gadget_verified':s['stochastic_gadget_verified'],
      'stochastic_partial_word1_equal':s['stochastic_partial_word1_equal'],'stochastic_repair_word1_tv':s['stochastic_repair_word1_tv'],
      'stochastic_repair_word1_supports_equal':s['stochastic_repair_word1_supports_equal'],'stochastic_full_word2_tv':s['stochastic_full_word2_tv'],
      'stochastic_full_word2_supports_equal':s['stochastic_full_word2_supports_equal'],'stochastic_repair_threshold':s['stochastic_repair_threshold'],
      'nondeterministic_subset_study':{k:s['stochastic_nondeterministic_subset_study'][k] for k in ('machines','pairs','trace_equivalent_pairs','distinguishable_pairs','max_shortest_distinguishing_length','subset_product_bound')},
      'absorbing_linear_system_certificates':s['stochastic_absorbing_linear_certificates'],
      'repair_shortest_path_certificates':s['stochastic_repair_shortest_path_certificates']}
    svg('stochastic_gadget_modes.svg','Stage-8 stochastic partial-control gadget, probability thresholds and enabled-edge repair',b,m4)
    return len(list(OUT.glob('*.svg')))
if __name__=='__main__': print('use run_all.py')
