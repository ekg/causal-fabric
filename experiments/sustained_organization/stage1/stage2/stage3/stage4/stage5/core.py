"""Stage-5 results assembly."""
from __future__ import annotations
from pathlib import Path
import hashlib,json,re,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[7]))
from experiments.sustained_organization.stage1.stage2.stage3.stage4.stage5 import general_monotonicity as gm
BASELINE='c50be234'
PROPS=gm.PROPS
def visual_metadata():
    root=Path(__file__).resolve().parents[7]; out={}
    bp=root/'notes/sustained_organization/stage1/stage2/visualizations/boundary_table.svg'; bs=bp.read_text()
    m=re.search(r'<metadata>(.*?)</metadata>',bs); ws=[int(x) for x in re.findall(r'<rect x="285" y="\d+" width="(\d+)" height="30"',bs)]
    out['boundary_table']={'metadata':json.loads(m.group(1)) if m else None,'max_bar_width':max(ws) if ws else None,
      'sha256':hashlib.sha256(bp.read_bytes()).hexdigest(),'has_all_six_properties':all(k in bs for k in PROPS)}
    files={}
    for name in ['general_conditions.svg','stochastic_async_general.svg','adaptive5_partial_noise_interventions.svg']:
        fp=root/'notes/sustained_organization/stage1/stage2/stage3/stage4/stage5/visualizations'/name
        t=fp.read_text(); mm=re.search(r'<metadata>(.*?)</metadata>',t); vv=re.search(r'viewBox="0 0 (\d+) (\d+)"',t)
        files[name]={'bytes':fp.stat().st_size,'sha256':hashlib.sha256(fp.read_bytes()).hexdigest(),
          'metadata':json.loads(mm.group(1)) if mm else None,'viewBox':[int(vv.group(1)),int(vv.group(2))] if vv else None}
    out['stage5_svgs']=files; out['stage5_svg_count']=len(files); return out
def build_results(m=None,ad=None):
    if m is None: m=gm.build_general()
    base=Path(__file__).resolve().parent/'data'
    if ad is None: ad=json.loads((base/'adaptive5_summary.json').read_text())
    conds=m['conditions']; cstatus={}
    for c in conds: cstatus[c['status']]=cstatus.get(c['status'],0)+1
    ccat={}
    for c in conds: ccat[c['category']]=ccat.get(c['category'],0)+1
    pol=ad['summary']['policies']; tr=ad['summary']['noise_tradeoff']; fe=m['full_enumeration']
    summary={
      'library_count':m['library']['library_count'],'restoring_all_masks':m['library']['restoring_all_masks'],
      'condition_count':len(conds),'condition_status_counts':cstatus,'condition_category_counts':ccat,
      'condition_ids':[c['id'] for c in conds],
      'stochastic_total_kernels':m['stochastic']['total_kernels'],'stochastic_property_counts':m['stochastic']['property_counts'],
      'stochastic_weighted_property_counts':m['stochastic']['weighted_property_counts'],
      'stochastic_property_difference_counts':m['stochastic']['property_difference_counts'],
      'stochastic_support_invariant_properties':m['stochastic']['support_invariant_properties'],
      'stochastic_probability_sensitive_properties':m['stochastic']['probability_sensitive_properties'],
      'stochastic_role_sensitivity_count':m['stochastic']['property_difference_counts']['role_replaceability'],
      'stochastic_support_invariance_failures':m['stochastic']['support_invariance_failures'],
      'async_relation_total':m['async_general']['total_relations'],'async_relation_property_counts':m['async_general']['property_counts'],
      'async_schedule_systems':m['async_schedule']['systems'],'async_schedule_point_count':len(m['async_schedule']['point_tables']),
      'async_schedule_failure_counts':{p:len(m['async_schedule']['base_failure_sets'][p]) for p in PROPS},
      'async_schedule_restriction_count':len(m['async_schedule']['restrictions']),
      'full_enumeration_world_count':fe['world_count'],'full_enumeration_class_count':fe['class_count'],
      'full_enumeration_property_counts':fe['property_counts'],'full_enumeration_encoding_invariant':fe['encoding_invariant'],
      'full_enumeration_orbit_count':fe['orbit_count'],
      'adaptive_case_count':ad['summary']['case_count'],'adaptive_main_cases':ad['summary']['main_cases'],
      'adaptive_adversarial_cases':ad['summary']['adversarial_cases'],
      'adaptive_structural_class_counts':ad['summary']['case_structural_class_counts'],
      'adaptive_structural_class_count':len(ad['summary']['case_structural_class_counts']),
      'adaptive_control_constraint_counts':ad['summary']['control_constraint_counts'],
      'adaptive_n7_n8_case_ids':ad['summary']['n7_n8_case_ids'],
      'randomized_policy_count':len(ad['summary']['randomized_policies']),
      'interventional_policy_count':len(ad['summary']['interventional_policies']),
      'noisy_policy_count':len(ad['summary']['noisy_policies']),
      'adaptive_zero_in_class_wrong_all':ad['summary']['zero_in_class_wrong_all'],
      'adaptive_policy_metrics':{p:{k:pol[p][k] for k in ['unique_recovery_cases','compatible_set_ambiguity_cases','abstention_cases','wrong_cases','in_class_wrong_cells','out_of_class_wrong_cells','cell_unique','cell_compatible_set','cell_abstain','wrong_cells','total_queries_used','total_intervention_queries_used']} for p in pol},
      'noise_ambiguous_cells':tr['ambiguous_cells'],'noise_empty_cells':tr['empty_version_space_cells'],'noise_unambiguous_cells':tr['unambiguous_cells'],
      'noise_tradeoff_caps':len(tr['tradeoff_by_cap']),'noise_error_lower_bound_budgets':len(tr['full_trace_pair_lower_bound_by_budget']),
      'noise_zero_distance_pair_present':bool(tr['full_trace_pair_lower_bound']['certified_zero_distance_pair'] is not None),
      'noise_positive_distance_pair_dmax':(tr['full_trace_pair_lower_bound']['certified_positive_distance_pair']['max_allowed_query_hamming'] if tr['full_trace_pair_lower_bound']['certified_positive_distance_pair'] else None),
      'noise_tradeoff_scope':tr['tradeoff_scope'],
      'noise_min_budget_error_le_1_100':tr['min_budget_error_le_1_100'],
      'nonidentifiability_pairs_certified':sum(1 for c in ad['nonidentifiability_pairs'] if c['no_bounded_query_resolves_class']),
      'intervention_certificates_separating':sum(1 for c in ad['intervention_certificates'] if c['intervention_separates_machines']),
      'partial_control_certificate_ok':bool(ad['partial_control_certificate']['allowed_actions_0_only']['nonidentifiable_under_partial_control'] and ad['partial_control_certificate']['allowed_actions_0_1']['partial_control_breaks_indistinguishability']),
      'multi_edge_certificate_exercises_two':bool(ad['multi_edge_certificate'] and ad['multi_edge_certificate'].get('exercises_multi_edge')),
      'intervention_2v3_witness':bool(any(c['is_2_vs_3_witness'] and c['intervention_separates_machines'] for c in ad['intervention_certificates'])),
      'query_lower_bound_min_interventions':1
    }
    return {'baseline':BASELINE,'stage':5,'ok':True,'lab':'sustained_organization_stage5',
      'scope':'Stage-5 general monotonicity conditions (rule libraries, topology, communication/shared bandwidth, general 4-state stochastic kernels, general async relations and k=2..4 schedules), adaptive5 partial-control/noisy/generalized-intervention lab with tradeoffs/lower bounds, and full Lean bitset enumeration of all 18,688 Stage-2 maps and six properties; no physics/agency claims',
      'general':m,'adaptive_lab':ad,'full_enumeration':fe,'summary':summary,'visual_metadata':visual_metadata()}
