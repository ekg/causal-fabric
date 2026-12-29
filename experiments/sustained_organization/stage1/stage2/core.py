"""Stage-2 resources, necessity, and adaptive observation results."""
from __future__ import annotations
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[4]))
from experiments.sustained_organization.stage1.stage2 import family
BASELINE='ee622236'
PROPS=['distinction_closed','static_viable','periodic_viable','repairable','generative','role_replaceability']
def build_results():
    worlds,orbits,inv=family.enumerate_family()
    bt=family.boundary_table(worlds,orbits)
    base=Path(__file__).resolve().parent/'data'
    pas=json.loads((base/'adaptive_passive_eval.json').read_text())
    act=json.loads((base/'adaptive_active_eval.json').read_text())
    adv=json.loads((base/'adaptive_adv_eval.json').read_text())
    man=json.loads((base/'adaptive_manifest.json').read_text())
    counts={p:sum(1 for w in worlds if w[p]) for p in PROPS}
    class_counts={c:d['count'] for c,d in bt['classes'].items()}
    thresholds={p:{dim:bt['boundary_table'][p]['thresholds'][dim]['min_value'] for dim in ('components','memory_bits','communication_degree','shared_organization')} for p in PROPS}
    # necessity failure examples: classes at minimal shared/comm etc; centralized control
    # explicit necessity-failure witnesses: low-resource satisfying vs high-resource failing
    necessity_failures={}
    for p in PROPS:
        low=next((w for w in worlds if w[p] and w['k']==2), None)
        high_fail=next((w for w in worlds if (not w[p]) and w['k']==4 and w['topology']=='complete'), None)
        # high resource satisfying too (shows non-equivalence)
        high_ok=next((w for w in worlds if w[p] and w['k']==4 and w['topology']=='complete'), None)
        necessity_failures[p]={
          'low_resource_satisfying':({'class':f"{low['topology']}_k{low['k']}",'rules':low['rules'],'k':low['k'],'topology':low['topology']} if low else None),
          'high_resource_failing':({'class':f"{high_fail['topology']}_k{high_fail['k']}",'rules':high_fail['rules'],'k':high_fail['k'],'topology':high_fail['topology']} if high_fail else None),
          'high_resource_satisfying':({'class':f"{high_ok['topology']}_k{high_ok['k']}",'rules':high_ok['rules']} if high_ok else None),
          'not_equivalent_to_resource_level':bool(low and high_fail)
        }
    summary={
      'family_instances':len(worlds),'orbit_classes':len(orbits),'encoding_invariant':inv,
      'class_count_ring_k2':class_counts['ring_k2'],'class_count_complete_k2':class_counts['complete_k2'],
      'class_count_ring_k3':class_counts['ring_k3'],'class_count_complete_k3':class_counts['complete_k3'],
      'class_count_ring_k4':class_counts['ring_k4'],'class_count_complete_k4':class_counts['complete_k4'],
      'distinction_closed':counts['distinction_closed'],'static_viable':counts['static_viable'],
      'periodic_viable':counts['periodic_viable'],'repairable':counts['repairable'],
      'generative':counts['generative'],'role_replaceability':counts['role_replaceability'],
      'min_components_all_props':min(thresholds[p]['components'] for p in PROPS),
      'min_memory_bits_all_props':min(thresholds[p]['memory_bits'] for p in PROPS),
      'min_comm_degree_all_props':min(thresholds[p]['communication_degree'] for p in PROPS),
      'min_shared_all_props':min(thresholds[p]['shared_organization'] for p in PROPS),
      'passive_unique_cases':pas['summary']['unique_recovery_cases'],'passive_ambiguous_cases':pas['summary']['compatible_set_ambiguity_cases'],
      'passive_abstention_cases':pas['summary']['abstention_cases'],'passive_cell_unique':pas['summary']['cell_unique'],'passive_cell_compatible':pas['summary']['cell_compatible_set'],
      'passive_in_class_wrong':pas['summary']['in_class_wrong_cells'],
      'active_unique_cases':act['summary']['unique_recovery_cases'],'active_ambiguous_cases':act['summary']['compatible_set_ambiguity_cases'],
      'active_abstention_cases':act['summary']['abstention_cases'],'active_cell_unique':act['summary']['cell_unique'],'active_cell_compatible':act['summary']['cell_compatible_set'],
      'active_in_class_wrong':act['summary']['in_class_wrong_cells'],'active_queries_used':act['summary']['total_queries_used'],
      'adversarial_cases':adv['cases'],'pair45_no_bounded_query':adv['pair_certificates']['pair45']['no_bounded_query_resolves_class'],
      'pair45_classes_different':adv['pair_certificates']['pair45']['different_hidden_classes'],
      'adversarial_active_in_class_wrong':adv['modes']['active']['evaluation']['summary']['in_class_wrong_cells'],
      'necessity_failure_properties':sum(1 for p in PROPS if necessity_failures[p]['not_equivalent_to_resource_level']),
    }
    return {'baseline':BASELINE,'stage':2,'ok':True,'lab':'sustained_organization_stage2',
      'scope':'resource-indexed symbolic family 9344 exact local Boolean worlds (k=2,3,4 ring/complete; 8-rule library), adaptive three-team Moore intervention lab with initial depth-2 traces and up to 3 oracle queries, n=2..5 unseen/pair adversary; no physical/agency claims',
      'family':{'worlds':len(worlds),'orbits':len(orbits),'encoding_invariant':inv,'rule_names':family.RULE_NAMES,
                'controls':family.controls(),'class_counts':class_counts,'property_counts':counts,
                'boundary_table':bt['boundary_table'],'resource_thresholds':thresholds,'necessity_failures':necessity_failures},
      'adaptive_lab':{'passive':pas,'active':act,'adversarial':adv,'manifest':man},
      'summary':summary}
