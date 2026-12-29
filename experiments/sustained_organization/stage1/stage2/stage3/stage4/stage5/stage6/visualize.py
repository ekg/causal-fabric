"""Deterministic Stage-6 SVGs with semantic metadata."""
from __future__ import annotations
import json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[7]
sys.path.insert(0,str(ROOT))
OUT=ROOT/'notes/sustained_organization/stage1/stage2/stage3/stage4/stage5/stage6/visualizations'; OUT.mkdir(parents=True,exist_ok=True)
PROPS=['distinction_closed','static_viable','periodic_viable','repairable','generative','role_replaceability']
def esc(x): return str(x).replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')
def svg(name,title,body,meta,height=600):
    m=json.dumps(meta,sort_keys=True,separators=(',',':'))
    (OUT/name).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="950" height="{height}" viewBox="0 0 950 {height}"><metadata>{esc(m)}</metadata><rect width="950" height="{height}" fill="#fafafa"/><text x="25" y="38" font-size="19" font-family="sans-serif" font-weight="bold">{esc(title)}</text>{body}</svg>')
def generate(m,ad):
    st=m['stochastic']; lib=m['library']; sch=m['async_schedule']; strat=m['strategy']; conds=m['conditions']
    # Figure 1: masks + stochastic/hitting
    b='<text x="25" y="70" font-size="14" font-family="sans-serif">256 rule-library masks, 50,625 four-state kernels, exact rational hitting thresholds</text>'
    y=105
    for i,p in enumerate(PROPS):
        w=30+int(500*st['property_counts'][p]/st['total_kernels'])
        b+=f'<rect x="300" y="{y-12}" width="{w}" height="16" fill="#4a78b8"/><text x="25" y="{y}" font-size="12" font-family="sans-serif">{p}: uniform={st["property_counts"][p]}, weighted={st["weighted_property_counts"][p]}</text>'
        y+=24
    b+=f'<text x="25" y="{y+12}" font-size="13" font-family="sans-serif">Restoring masks (incl. vacuous empty): {lib["restoring_all_masks"]}; 250 failure certificates; role sensitivity={st["property_difference_counts"]["role_replaceability"]}</text>'
    b+=f'<text x="25" y="{y+36}" font-size="13" font-family="sans-serif">Exact rational hitting values: {st["hitting_exact_value_count"]} evaluations (50,625 x 2 schemes x 3 horizons x 4 thresholds); separation count n=2,p=1/2 = {st["threshold_support_separation_counts"]["2"]["1/2"]}</text>'
    meta={'figure':'algebraic_masks_support','stage':6,'condition_count':len(conds),'restoring_all_masks':lib['restoring_all_masks'],
      'failure_certificates':len(lib['failure_certificates']),'stochastic_total':st['total_kernels'],
      'stochastic_property_counts':st['property_counts'],'weighted_property_counts':st['weighted_property_counts'],
      'role_sensitivity_count':st['property_difference_counts']['role_replaceability'],
      'hitting_exact_value_count':st['hitting_exact_value_count'],
      'hitting_separation_total':sum(st['threshold_support_separation_counts'][str(n)][str(p)] for n in st['hitting_n_values'] for p in (__import__('fractions').Fraction(x) for x in st['hitting_thresholds']))}
    svg('algebraic_masks_support.svg','Stage-6 algebraic masks, support/probability separation, exact quantitative hitting',b,meta)
    # Figure 2: async full schedules/fairness
    b='<text x="25" y="70" font-size="14" font-family="sans-serif">All nonempty-subset async schedules (k=2,3,4 ring/complete), closure, fairness, canonical Stage-5 labels</text>'
    y=105
    for p in PROPS:
        cnt=len(sch['base_failure_sets'][p])
        w=30+min(500,cnt*4)
        b+=f'<rect x="300" y="{y-12}" width="{w}" height="16" fill="#5a9a6e"/><text x="25" y="{y}" font-size="12" font-family="sans-serif">{p}: failure pairs={cnt}, restriction failure counts={[sch["restrictions"][r]["properties"][p]["failure_count"] for r in sch["restrictions"]]}</text>'; y+=24
    b+=f'<text x="25" y="{y+12}" font-size="13" font-family="sans-serif">Async systems={sch["systems"]}, resource points={len(sch["point_tables"])}, restrictions={len(sch["restrictions"])}; upward-closed full subset family; round-robin fairness separation={bool(sch["round_robin_fairness"]["separation_witness"])}</text>'
    b+=f'<text x="25" y="{y+36}" font-size="13" font-family="sans-serif">Stage-5 restriction canonical statuses: {sch["stage5_restriction_canonicalization"]["canonical_status_counts"]}; counts/witnesses preserved={sch["stage5_restriction_canonicalization"]["preserved_counts_and_witnesses"]}</text>'
    meta={'figure':'async_full_schedules_fairness','stage':6,'async_systems':sch['systems'],
      'async_point_count':len(sch['point_tables']),'async_restriction_count':len(sch['restrictions']),
      'async_failure_counts':{p:len(sch['base_failure_sets'][p]) for p in PROPS},
      'canonical_status_counts':sch['stage5_restriction_canonicalization']['canonical_status_counts'],
      'round_robin_separation':bool(sch['round_robin_fairness']['separation_witness']),
      'schedule_upward_closed':sch['full_subset_family']['upward_closed']}
    svg('async_full_schedules_fairness.svg','Stage-6 full asynchronous schedule family, closure and fairness constraints',b,meta)
    # Figure 3: adaptive6 + decision tradeoffs
    s=ad['summary']; pol=s['policies']; hc=s['partial_control_certificate']
    b='<text x="25" y="70" font-size="14" font-family="sans-serif">Adaptive6: 40 state-dependent partial-control cases up to n=12; 5 policies; exact decision frontiers</text>'
    y=105
    for p,x in pol.items():
        b+=f'<rect x="300" y="{y-12}" width="{30+min(500,x["total_queries_used"]*6)}" height="16" fill="#b8783c"/><text x="25" y="{y}" font-size="12" font-family="sans-serif">{p}: unique={x["unique_recovery_cases"]}, ambig={x["compatible_set_ambiguity_cases"]}, abstain={x["abstention_cases"]}, wrong={x["wrong_cases"]}, in-class-wrong={x["in_class_wrong_cells"]}, out-wrong={x["out_of_class_wrong_cells"]}, q={x["total_queries_used"]}, int={x["total_intervention_queries_used"]}</text>'; y+=22
    b+=f'<text x="25" y="{y+12}" font-size="13" font-family="sans-serif">Decision-tree exact Pareto frontiers: B1 size={strat["frontiers"]["1"]["frontier_size"]}, B2 size={strat["frontiers"]["2"]["frontier_size"]}; adaptive dominates sequential={strat["adaptive_dominates_sequential_any_budget"]}; scalar improves={strat["adaptive_scalar_improves_any_budget"]}; Bayes min budget ≤1/100={strat["bayes_one_bit_min_budget_error_le_1_100"]}</text>'
    b+=f'<text x="25" y="{y+36}" font-size="13" font-family="sans-serif">Partial-control hide/reveal certificate: hides={hc["partial_control_hides_distinction"]}, full reveals={hc["full_control_reveals_distinction"]}; n=9..12 cases={s["n9_n12_case_ids"]}; max n={s["max_n_states"]}</text>'
    meta={'figure':'adaptive6_decision_tradeoffs','stage':6,'cases':s['case_count'],'policies':len(pol),
      'max_n_states':s['max_n_states'],'zero_in_class_wrong_all':s['zero_in_class_wrong_all'],
      'frontier_sizes':{k:strat['frontiers'][k]['frontier_size'] for k in strat['frontiers']},
      'adaptive_dominates_sequential':strat['adaptive_dominates_sequential_any_budget'],
      'bayes_min_budget':strat['bayes_one_bit_min_budget_error_le_1_100'],
      'partial_control_hides':hc['partial_control_hides_distinction'],
      'partial_control_reveals':hc['full_control_reveals_distinction'],
      'n9_n12_cases':s['n9_n12_case_ids']}
    svg('adaptive6_decision_tradeoffs.svg','Stage-6 adaptive partial-control lab, exact decision frontiers and abstention/budget tradeoffs',b,meta)
    # Figure 4: large-class n=9..12 optimal strategies / partial control / noisy tradeoff
    lg=m['large_strategy']
    lf=lg['facts']
    b='<text x="25" y="70" font-size="14" font-family="sans-serif">Large-class n=9..12 decision optimization: 8 machines, 56 queries, all/parity partial control, noisy BSC pair</text>'
    y=105
    for pat in ('all','parity'):
        for lab in ('base','variant'):
            d=lg['deterministic'][pat][lab]
            b+=f'<rect x="300" y="{y-12}" width="{30+min(500,(d["minimax"]["minimax_depth"] or 4)*100)}" height="16" fill="#6b5ca5"/><text x="25" y="{y}" font-size="12" font-family="sans-serif">{pat}/{lab}: minimax_depth={d["minimax"]["minimax_depth"]}, B2 frontier={d["budgets"]["2"]["frontier_size"]}, min_abs_B2={d["budgets"]["2"]["min_abstention_at_zero_error"]}</text>'; y+=22
    b+=f'<text x="25" y="{y+12}" font-size="13" font-family="sans-serif">Noisy n12 pair B2 frontier sizes: all={lf["noisy_all_budget2_frontier_size"]}, parity={lf["noisy_parity_budget2_frontier_size"]}; parity zero-distance={lf["noisy_parity_zero_distance"]}; distinguishable final-output queries all/parity={lf["noisy_all_final_output_distinguishable_queries"]}/{lf["noisy_parity_final_output_distinguishable_queries"]}</text>'
    meta4={'figure':'large_class_strategy_frontiers','stage':6,'machines':len(lg['machine_ids']),'n_states':lg['n_states'],
      'all_base_minimax_depth':lf['all_base_minimax_depth'],'parity_base_minimax_depth':lf['parity_base_minimax_depth'],
      'all_variant_minimax_depth':lf['all_variant_minimax_depth'],'parity_variant_minimax_depth':lf['parity_variant_minimax_depth'],
      'parity_variant_unidentifiable':lf['parity_variant_unidentifiable'],
      'noisy_all_budget2_frontier_size':lf['noisy_all_budget2_frontier_size'],
      'noisy_parity_budget2_frontier_size':lf['noisy_parity_budget2_frontier_size'],
      'noisy_parity_zero_distance':lf['noisy_parity_zero_distance'],
      'overall_optimality_gap':lg['overall_optimality_certificate']['overall_gap']}
    svg('large_class_strategy_frontiers.svg','Stage-6 large hidden-class strategy frontiers under state-dependent partial control and noise',b,meta4)
    return len(list(OUT.glob('*.svg')))
if __name__=='__main__': print('use run_all.py')
