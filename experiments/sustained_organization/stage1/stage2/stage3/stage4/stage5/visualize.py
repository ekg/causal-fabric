"""Deterministic Stage-5 SVGs with metadata."""
from __future__ import annotations
import json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[6]
sys.path.insert(0,str(ROOT))
OUT=ROOT/'notes/sustained_organization/stage1/stage2/stage3/stage4/stage5/visualizations'; OUT.mkdir(parents=True,exist_ok=True)
PROPS=['distinction_closed','static_viable','periodic_viable','repairable','generative','role_replaceability']
def esc(x): return str(x).replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')
def svg(name,title,body,meta,height=560):
    m=json.dumps(meta,sort_keys=True,separators=(',',':'))
    (OUT/name).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="950" height="{height}" viewBox="0 0 950 {height}"><metadata>{esc(m)}</metadata><rect width="950" height="{height}" fill="#fafafa"/><text x="25" y="38" font-size="19" font-family="sans-serif" font-weight="bold">{esc(title)}</text>{body}</svg>')
def generate(m,ad):
    conds=m['conditions']
    b='<text x="25" y="70" font-size="14" font-family="sans-serif">General monotonicity conditions: theorem / counterexample / open statuses with minimal witnesses</text>'
    y=100
    for c in conds:
        b+=f'<text x="25" y="{y}" font-size="12" font-family="sans-serif">{c["id"]} [{c["category"]}]: {c["status"]}; witness sat={bool(c.get("minimal_satisfying_witness"))}, fail={bool(c.get("minimal_failing_witness"))}</text>'; y+=18
    b+=f'<text x="25" y="{y+20}" font-size="13" font-family="sans-serif">256 library masks; restoring-all nonempty masks={m["library"]["restoring_all_masks"]}; monotone rules indices={m["library"]["monotone_rule_indices"]}.</text>'
    svg('general_conditions.svg','Stage-5 algebraic monotonicity-restoration conditions and witnesses',b,
      {'figure':'general_conditions','stage':5,'condition_count':len(conds),'restoring_all_masks':m['library']['restoring_all_masks'],'conditions':{c['id']:c['status'] for c in conds}})
    # stochastic/async general
    b='<text x="25" y="70" font-size="14" font-family="sans-serif">General finite kernels and async relations: all 50,625 4-state support graphs/relations; async schedules</text>'
    y=105
    st=m['stochastic']; ag=m['async_general']; sch=m['async_schedule']
    for p in PROPS:
        b+=f'<text x="25" y="{y}" font-size="13" font-family="sans-serif">{p}: stochastic kernels {st["property_counts"][p]}/50625, async relations {ag["property_counts"][p]}/50625, async schedule failure pairs {len(sch["base_failure_sets"][p])}</text>'; y+=25
    b+=f'<text x="25" y="{y+15}" font-size="13" font-family="sans-serif">Five support-based properties differences={st["support_invariance_failures"]}; role_replaceability sensitivity={st["property_difference_counts"]["role_replaceability"]} graphs (uniform 735 vs weighted 99); async schedule systems={sch["systems"]}, points={len(sch["point_tables"])}; schedule dependence witness={bool(sch["schedule_dependence_witness"])}</text>'
    svg('stochastic_async_general.svg','Stage-5 general stochastic kernels and asynchronous schedules',b,
      {'figure':'stochastic_async_general','stage':5,'stochastic_total':st['total_kernels'],'async_relations':ag['total_relations'],'async_systems':sch['systems'],'support_invariance_failures':st['support_invariance_failures'],'role_sensitivity_count':st['property_difference_counts']['role_replaceability']})
    # adaptive5
    s=ad['summary']; tr=s['noise_tradeoff']
    b='<text x="25" y="70" font-size="14" font-family="sans-serif">Adaptive5: 36 cases, partial control languages (all/no_11/no_00), BSC noise eps=1/4, generalized interventions</text>'
    y=100
    for p,x in s['policies'].items():
        b+=f'<text x="25" y="{y}" font-size="12" font-family="sans-serif">{p}: unique={x["unique_recovery_cases"]}, ambig={x["compatible_set_ambiguity_cases"]}, abstain={x["abstention_cases"]}, in_class_wrong={x["in_class_wrong_cells"]}, out_wrong={x["out_of_class_wrong_cells"]}, queries={x["total_queries_used"]}, int={x["total_intervention_queries_used"]}</text>'; y+=20
    y+=10
    b+=f'<text x="25" y="{y}" font-size="13" font-family="sans-serif">Marginal final-bit sequential tradeoff: ambiguous cells={tr["ambiguous_cells"]}, empty={tr["empty_version_space_cells"]}; full-trace certified Dmax<=1 pair lower bound min budget for ≤1/100 = {tr["min_budget_error_le_1_100"]} (zero-distance pair cannot be resolved by any finite allowed-query budget)</text>'; y+=24
    b+=f'<text x="25" y="{y}" font-size="13" font-family="sans-serif">Non-identifiability pairs certified={sum(1 for c in ad["nonidentifiability_pairs"] if c["no_bounded_query_resolves_class"])}/4; intervention separating={sum(1 for c in ad["intervention_certificates"] if c["intervention_separates_machines"])}/4; partial-control gated certificate={s["partial_control_certificate"]["allowed_actions_0_only"]["nonidentifiable_under_partial_control"]} / breaks with action1={s["partial_control_certificate"]["allowed_actions_0_1"]["partial_control_breaks_indistinguishability"]}</text>'; y+=24
    b+=f'<text x="25" y="{y}" font-size="12" font-family="sans-serif">Full Lean bitset enumeration: {m["full_enumeration"]["world_count"]} maps, {m["full_enumeration"]["class_count"]} classes; property counts {m["full_enumeration"]["lean_expected_property_tuple"]}.</text>'
    svg('adaptive5_partial_noise_interventions.svg','Stage-5 partial controllability, noisy observation tradeoffs, and generalized interventions',b,
      {'figure':'adaptive5_partial_noise_interventions','stage':5,'cases':ad['summary']['case_count'],'policies':len(ad['summary']['policies']),'ambiguous_cells':tr['ambiguous_cells'],'min_budget_error_le_1_100':tr['min_budget_error_le_1_100'],'nonidentifiability_pairs':len(ad['nonidentifiability_pairs']),'intervention_certificates':len(ad['intervention_certificates']),'zero_distance_pair_present':bool(tr['full_trace_pair_lower_bound']['certified_zero_distance_pair'] is not None)})
    return len(list(OUT.glob('*.svg')))
if __name__=='__main__':
    print('use run_all.py')
