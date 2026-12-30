"""Deterministic Stage-7 SVGs with semantic metadata."""
from __future__ import annotations
import json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[8]
sys.path.insert(0,str(ROOT))
OUT=ROOT/'notes/sustained_organization/stage1/stage2/stage3/stage4/stage5/stage6/stage7/visualizations'; OUT.mkdir(parents=True,exist_ok=True)
def esc(x): return str(x).replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')
def svg(name,title,body,meta,height=600):
    m=json.dumps(meta,sort_keys=True,separators=(',',':'))
    (OUT/name).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="950" height="{height}" viewBox="0 0 950 {height}"><metadata>{esc(m)}</metadata><rect width="950" height="{height}" fill="#fafafa"/><text x="25" y="38" font-size="19" font-family="sans-serif" font-weight="bold">{esc(title)}</text>{body}</svg>')
def generate(result):
    s=result['summary']; gr=result['general_resolution']; st=result['strategy_resolution']
    # Figure 1 rule general-k
    b='<text x="25" y="70" font-size="14" font-family="sans-serif">General-k rule-library resolution: restoring masks [0,1,2,4]; minimal counterexamples k=2..6</text>'
    y=105
    for r,k in sorted(s['bad_rule_minimal_k'].items(),key=lambda x:int(x[0])):
        b+=f'<rect x="300" y="{y-12}" width="{30+k*55}" height="16" fill="#8c4a4a"/><text x="25" y="{y}" font-size="12" font-family="sans-serif">rule {r}: minimal failure k={k}, property={s["bad_rule_properties"][r]}</text>'; y+=24
    b+=f'<text x="25" y="{y+12}" font-size="13" font-family="sans-serif">Rule masks restoring all finite k: {s["restoring_all_finite_k_masks"]}; composition-closed masks={s["composition_closed_mask_count"]}, restoring={s["composition_closed_general_restore_masks"]}</text>'
    meta1={'figure':'rule_general_k','stage':7,'rule_mask_count':s['rule_mask_count'],'restoring_all_finite_k_masks':s['restoring_all_finite_k_masks'],
      'nonempty_restoring_finite_k_masks':s['nonempty_restoring_finite_k_masks'],'bad_rule_minimal_k':s['bad_rule_minimal_k'],
      'composition_closed_mask_count':s['composition_closed_mask_count'],'composition_closed_general_restore_masks':s['composition_closed_general_restore_masks']}
    svg('rule_general_k.svg','Stage-7 general-k rule-library characterization and minimal counterexamples',b,meta1)
    # Figure 2 async realizability
    b='<text x="25" y="70" font-size="14" font-family="sans-serif">Asynchronous local-rule realizability: hypercube embedding characterization and bounded witnesses</text>'
    y=105
    for label,val in [('n=3 total relations',s['async_n3_total']),('hypercube-realizable',s['async_n3_realizable']),('triangle-containing nonrealizable',s['async_n3_nonrealizable']),('Stage-2 k=2 unique relations',s['stage2_k2_unique_relations'])]:
        b+=f'<rect x="300" y="{y-12}" width="{30+min(500,val)}" height="16" fill="#4a6f8c"/><text x="25" y="{y}" font-size="12" font-family="sans-serif">{label}: {val}</text>'; y+=25
    b+=f'<text x="25" y="{y+12}" font-size="13" font-family="sans-serif">C3 bipartite={s["async_c3_bipartite"]}; K2,3 common neighbors={s["async_k23_common_neighbors"]}; embeddings valid={s["async_embeddings_ok"]}; Stage2 k2 all edges single-bit={s["stage2_k2_all_single_bit"]}</text>'
    meta2={'figure':'async_realizability','stage':7,'async_n3_total':s['async_n3_total'],'async_n3_realizable':s['async_n3_realizable'],
      'async_n3_nonrealizable':s['async_n3_nonrealizable'],'async_c3_bipartite':s['async_c3_bipartite'],
      'async_k23_common_neighbors':s['async_k23_common_neighbors'],'async_embeddings_ok':s['async_embeddings_ok'],
      'stage2_k2_unique_relations':s['stage2_k2_unique_relations'],'stage2_k2_all_single_bit':s['stage2_k2_all_single_bit']}
    svg('async_realizability.svg','Stage-7 asynchronous local-rule realizability and obstruction witnesses',b,meta2)
    # Figure 3 thresholds + partial control
    b='<text x="25" y="70" font-size="14" font-family="sans-serif">Finite-state hitting thresholds, shortest-path repair criterion, product bound, asymmetric gadget</text>'
    y=105
    for label,val in [('threshold exact checks',s['threshold_total_checked']),('repair cases checked',s['repair_cases_checked']),('product-bound pairs',s['product_bound_pairs'])]:
        b+=f'<rect x="300" y="{y-12}" width="{30+min(500,val)}" height="16" fill="#5a8c6f"/><text x="25" y="{y}" font-size="12" font-family="sans-serif">{label}: {val}</text>'; y+=25
    b+=f'<text x="25" y="{y+12}" font-size="13" font-family="sans-serif">Threshold separation hits={s["threshold_separation_hits"]} at p={s["threshold_separation_threshold"]}; formula all ok={s["threshold_formula_all_ok"]}; rational norm={s["rational_normalization_ok"]}; repair mismatches={s["repair_mismatches"]}; product violations={s["product_bound_violations"]} (max len {s["product_bound_max_observed_len"]})</text>'
    b+=f'<text x="25" y="{y+36}" font-size="13" font-family="sans-serif">Asymmetric gadget identical forever={s["asym_gadget_identical_forever"]}; full distinguishing word={s["asym_gadget_full_dist_word"]}; enabling edge word={s["asym_gadget_enabled_dist_word"]}; min repairs={s["asym_gadget_min_repairs"]}</text>'
    meta3={'figure':'threshold_partial_control','stage':7,'threshold_total_checked':s['threshold_total_checked'],
      'threshold_two_state_checked':s['threshold_two_state_checked'],'threshold_three_state_checked':s['threshold_three_state_checked'],
      'threshold_formula_all_ok':s['threshold_formula_all_ok'],'threshold_separation_hits':s['threshold_separation_hits'],
      'rational_normalization_ok':s['rational_normalization_ok'],'repair_cases_checked':s['repair_cases_checked'],
      'repair_mismatches':s['repair_mismatches'],'product_bound_pairs':s['product_bound_pairs'],
      'product_bound_violations':s['product_bound_violations'],'product_bound_max_observed_len':s['product_bound_max_observed_len'],
      'asym_gadget_identical_forever':s['asym_gadget_identical_forever'],'asym_gadget_full_dist_word':s['asym_gadget_full_dist_word'],
      'asym_gadget_enabled_dist_word':s['asym_gadget_enabled_dist_word'],'asym_gadget_min_repairs':s['asym_gadget_min_repairs']}
    svg('threshold_partial_control.svg','Stage-7 exact threshold theory and partial-control general criteria',b,meta3)
    # Figure 4 strategy/full-trace
    fs=s['large_horizon_frontier_sizes']
    b='<text x="25" y="70" font-size="14" font-family="sans-serif">Horizon-4 complete deterministic frontiers, full-trace BSC scalar-optimal DP, final-hidden counterexample</text>'
    y=105
    for pat in ('all','parity'):
        for lab in ('base','variant'):
            size=fs[pat][lab]['4']
            b+=f'<rect x="300" y="{y-12}" width="{30+size*45}" height="16" fill="#8c6f4a"/><text x="25" y="{y}" font-size="12" font-family="sans-serif">{pat}/{lab}: B4 frontier={size}, minimax={s["large_horizon_minimax"][pat][lab]}, cert gap={s["large_horizon_cert_gaps"][pat][lab]}</text>'; y+=24
    b+=f'<text x="25" y="{y+12}" font-size="13" font-family="sans-serif">Final-blind restricted B1: final-output scalar={s["full_trace_final_blind_all_final_output_scalar"]} vs full-trace scalar={s["full_trace_final_blind_all_full_trace_scalar"]} (error {s["full_trace_final_blind_all_full_trace_error"]}); parity scalar={s["full_trace_parity_scalar"]}</text>'
    b+=f'<text x="25" y="{y+36}" font-size="13" font-family="sans-serif">Distinguishing queries full/final all={s["full_trace_distinguishing_counts"]["all"]}/{s["final_output_distinguishing_counts"]["all"]}, parity={s["full_trace_distinguishing_counts"]["parity"]}/{s["final_output_distinguishing_counts"]["parity"]}; max bit Hamming={s["full_trace_max_bit_hamming"]}; Bayes min budget={s["full_trace_bayes_min_budget"]}; full-only words={s["full_trace_restricted_full_trace_diff"]}</text>'
    meta4={'figure':'full_trace_strategy_frontiers','stage':7,'large_horizon_frontier_sizes':s['large_horizon_frontier_sizes'],
      'large_horizon_minimax':s['large_horizon_minimax'],'large_horizon_cert_gaps':s['large_horizon_cert_gaps'],
      'full_trace_final_blind_all_final_output_scalar':s['full_trace_final_blind_all_final_output_scalar'],
      'full_trace_final_blind_all_full_trace_scalar':s['full_trace_final_blind_all_full_trace_scalar'],
      'full_trace_final_blind_all_full_trace_error':s['full_trace_final_blind_all_full_trace_error'],
      'full_trace_full56_all_final_scalar':s['full_trace_full56_all_final_scalar'],
      'full_trace_full56_all_full_scalar':s['full_trace_full56_all_full_scalar'],
      'full_trace_parity_scalar':s['full_trace_parity_scalar'],
      'full_trace_distinguishing_counts':s['full_trace_distinguishing_counts'],
      'final_output_distinguishing_counts':s['final_output_distinguishing_counts'],
      'full_trace_max_bit_hamming':s['full_trace_max_bit_hamming'],
      'full_trace_bayes_min_budget':s['full_trace_bayes_min_budget'],
      'full_trace_restricted_full_trace_diff':s['full_trace_restricted_full_trace_diff']}
    svg('full_trace_strategy_frontiers.svg','Stage-7 large-class horizon extension and full-trace noisy decision tradeoffs',b,meta4)
    return len(list(OUT.glob('*.svg')))
if __name__=='__main__': print('use run_all.py')
