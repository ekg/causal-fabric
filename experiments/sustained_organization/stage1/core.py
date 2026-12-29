"""Exact Stage-1 results for sustained causal organization."""
from __future__ import annotations
from pathlib import Path
import json, sys
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from experiments.sustained_organization.stage1 import world_models as wm
BASELINE='348152d5'

def build_results():
    enum=wm.enumerate_organization_worlds()
    gen=wm.generativity_witnesses()
    base=Path(__file__).resolve().parent/'data'
    pub=json.loads((base/'public_corpus.json').read_text())
    hid=json.loads((base/'private/hidden_truth.json').read_text())
    eva={k:json.loads((base/f'evaluation_{k}.json').read_text()) for k in ('observer_a','observer_b')}
    obs={k:json.loads((base/f'observations_{k}.json').read_text()) for k in ('observer_a','observer_b')}
    adv=json.loads((base/'adversarial_evaluation.json').read_text())
    pm=json.loads((base/'blinded_pipeline_manifest.json').read_text())
    # passive/active observer class counts on main corpus (exact)
    active=len({json.dumps(c['traces'],sort_keys=True) for c in pub['cases']})
    gaps=[]
    for w in ('0000','1111'):
        passive=len({c['traces'][w] for c in pub['cases']})
        gaps.append({'word':w,'passive_classes':passive,'active_classes':active})
    sample={cid:{'hidden_states':hid['cases'][cid]['n_states'],
                 'residual_lower_bound':obs['observer_b']['cases'][cid]['residual_lower_bound'],
                 'profile':obs['observer_b']['cases'][cid]['residual_profile'],
                 'hidden_repair_class':hid['cases'][cid]['hidden_repair_class']} for cid in sorted(hid['cases'])[:5]}
    summary={
      'world_count':enum['summary']['total_worlds'],
      'distinction_closed':enum['summary']['distinction_closed'],
      'static_viable':enum['summary']['static_viable'],
      'periodic_viable':enum['summary']['periodic_viable'],
      'repairable':enum['summary']['repairable'],
      'static_not_repairable':enum['summary']['static_not_repairable'],
      'periodic_not_repairable':enum['summary']['periodic_not_repairable'],
      'distinction_closed_not_repairable':enum['summary']['distinction_closed_not_repairable'],
      'repairable_not_distinction_closed':enum['summary']['repairable_not_distinction_closed'],
      'noise_full_cycle':enum['summary']['noise_full_cycle'],
      'generativity_witness_true':gen['generativity_certificate'],
      'moore_cases':len(pub['cases']),
      'observer_a_profile_exact':eva['observer_a']['summary']['profile_exact'],
      'observer_a_lower_bound_valid':eva['observer_a']['summary']['lower_bound_valid'],
      'observer_a_repair_abstain':eva['observer_a']['summary']['hidden_repair_prediction_absent'],
      'observer_a_repair_unique':eva['observer_a']['summary']['hidden_repair_unique'],
      'observer_b_profile_exact':eva['observer_b']['summary']['profile_exact'],
      'observer_b_lower_bound_valid':eva['observer_b']['summary']['lower_bound_valid'],
      'observer_b_repair_abstain':eva['observer_b']['summary']['hidden_repair_prediction_absent'],
      'observer_b_repair_unique':eva['observer_b']['summary']['hidden_repair_unique'],
      'adversarial_cases':adv['adversarial_cases'],
      'adversarial_pair_certified':adv['indistinguishable_pair_certified'],
      'active_classes':active,
      'passive_word_0000_classes':gaps[0]['passive_classes'],
      'passive_word_1111_classes':gaps[1]['passive_classes'],
    }
    return {'baseline':BASELINE,'stage':1,'ok':True,'lab':'sustained_organization_stage1',
      'scope':'finite exact operational organizations (256 deterministic two-component worlds), constructed generativity witness vs controls, three-team blinded Moore trace lab (18 public cases, 8 unseen adversarial cases + indistinguishable pair), passive/active observer hierarchy; exact integers/rationals only; no physical/biological agency claims',
      'enumeration':{'summary':enum['summary'],'witnesses':enum['witnesses']},
      'generativity':gen,'moore_lab':{'summary':{'cases':len(pub['cases']),'max_depth':pub['cases'][0]['max_depth']},
        'observer_summaries':{k:eva[k]['summary'] for k in eva},
        'passive_active_gaps':gaps,'sample_cases':sample,'pipeline_manifest':pm},
      'adversarial':{'summary':{'cases':adv['adversarial_cases'],'pair_certified':adv['indistinguishable_pair_certified']},
        'observer_summaries':{k:adv['observers'][k]['evaluation']['summary'] for k in adv['observers']},
        'pair_certificate':adv['pair_certificate'],'passive_active_gap':adv['passive_active_gap']},
      'summary':summary}
