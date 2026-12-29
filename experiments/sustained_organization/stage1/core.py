"""Exact Stage-1 results for sustained causal organization."""
from __future__ import annotations
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from experiments.sustained_organization.stage1 import world_models as wm
BASELINE='348152d5'
def build_results():
    enum=wm.enumerate_organization_worlds(); gen=wm.generativity_witnesses(); central=wm.centralized_degeneracy_control(); enc=wm.encoding_invariance()
    base=Path(__file__).resolve().parent/'data'
    pub=json.loads((base/'public_corpus.json').read_text()); hid=json.loads((base/'private/hidden_truth.json').read_text())
    eva={k:json.loads((base/f'evaluation_{k}.json').read_text()) for k in ('observer_a','observer_b')}
    obs={k:json.loads((base/f'observations_{k}.json').read_text()) for k in ('observer_a','observer_b')}
    adv=json.loads((base/'adversarial_evaluation.json').read_text()); pm=json.loads((base/'blinded_pipeline_manifest.json').read_text())
    active=len({json.dumps(c['traces'],sort_keys=True)+json.dumps(c['queries']) for c in pub['cases']})
    gaps=[{'word':w,'passive_classes':len({c['traces'][w] for c in pub['cases']}),'active_classes':active} for w in ('000','111')]
    # computed necessity lower bound and replacement/role equivalence across corpus
    min_states=[]; hidden_states=[]; replaceable=0
    for cid,t in hid['cases'].items():
        blocks=wm.moore_behavioral_classes(t['delta'],t['output'])
        min_states.append(len(blocks)); hidden_states.append(t['n_states'])
        replaceable+=sum(len(B)*(len(B)-1)//2 for B in blocks)
    necessity={'cases':len(min_states),'sum_hidden_states':sum(hidden_states),'sum_behavioral_minimal_states':sum(min_states),
               'lower_bound_holds_all':all(m<=n for m,n in zip(min_states,hidden_states)),
               'strict_gap_cases':sum(1 for m,n in zip(min_states,hidden_states) if m<n),
               'replaceable_same_role_state_pairs':replaceable,
               'role_definition':'states equivalent iff output-equivalent under all action sequences (Moore partition refinement); such states are behaviorally replaceable'}
    sample={cid:{'hidden_n_states':hid['cases'][cid]['n_states'],'hidden_repair_class':hid['cases'][cid]['hidden_repair_class'],
                 'predicted_queries':obs['observer_b']['cases'][cid]['query_predictions']} for cid in sorted(hid['cases'])[:3]}
    s={'world_count':256,'distinction_closed':enum['summary']['distinction_closed'],'static_viable':enum['summary']['static_viable'],
       'periodic_viable':enum['summary']['periodic_viable'],'repairable':enum['summary']['repairable'],
       'static_not_repairable':enum['summary']['static_not_repairable'],'periodic_not_repairable':enum['summary']['periodic_not_repairable'],
       'distinction_closed_not_repairable':enum['summary']['distinction_closed_not_repairable'],
       'repairable_not_distinction_closed':enum['summary']['repairable_not_distinction_closed'],
       'noise_full_cycle':enum['summary']['noise_full_cycle'],'generativity_witness_true':gen['generativity_certificate'],
       'centralized_all_restored':central['all_four_states_restored_to_V'],'encoding_orbits':enc['conjugacy_orbits_of_256_maps'],'encoding_invariant':enc['properties_invariant_under_allowed_reencodings'],'necessity_lower_bound_holds_all':necessity['lower_bound_holds_all'],'role_equivalence_gap_cases':necessity['strict_gap_cases'],
       'moore_cases':len(pub['cases']),'total_queries':sum(len(c['queries']) for c in pub['cases']),
       'observer_a_predicted':eva['observer_a']['summary']['predicted'],'observer_a_correct_predicted':eva['observer_a']['summary']['correct_predicted'],
       'observer_a_wrong_predicted':eva['observer_a']['summary']['wrong_predicted'],'observer_a_abstain':eva['observer_a']['summary']['abstain'],
       'observer_a_wrong_on_in_class':eva['observer_a']['summary']['wrong_on_in_class'],
       'observer_b_predicted':eva['observer_b']['summary']['predicted'],'observer_b_correct_predicted':eva['observer_b']['summary']['correct_predicted'],
       'observer_b_wrong_predicted':eva['observer_b']['summary']['wrong_predicted'],'observer_b_abstain':eva['observer_b']['summary']['abstain'],
       'observer_b_wrong_on_in_class':eva['observer_b']['summary']['wrong_on_in_class'],
       'adversarial_cases':adv['adversarial_cases'],'adversarial_pair_certified':adv['indistinguishable_pair_certified'],
       'active_classes':active,'passive_word_000_classes':gaps[0]['passive_classes'],'passive_word_111_classes':gaps[1]['passive_classes']}
    return {'baseline':BASELINE,'stage':1,'ok':True,'lab':'sustained_organization_stage1',
      'scope':'finite exact operational organizations (256 two-component worlds), computed generativity witness+controls, centralized degeneracy control, three-team blinded Moore held-out query lab with isolated observers and exact indistinguishable pair; no physics/agency claims',
      'enumeration':{'summary':enum['summary'],'witnesses':enum['witnesses']},'generativity':gen,'centralized_degeneracy':central,'encoding_invariance':enc,'necessity_and_roles':necessity,
      'moore_lab':{'summary':{'cases':len(pub['cases']),'max_depth':3,'queries_per_case':16},'observer_summaries':{k:eva[k]['summary'] for k in eva},
        'passive_active_gaps':gaps,'sample_cases':sample,'pipeline_manifest':pm},
      'adversarial':{'summary':{'cases':adv['adversarial_cases'],'pair_certified':adv['indistinguishable_pair_certified']},
        'observer_summaries':{k:adv['observers'][k]['evaluation']['summary'] for k in adv['observers']},
        'pair_certificate':adv['pair_certificate'],'passive_active_gap':adv['passive_active_gap']},'summary':s}
