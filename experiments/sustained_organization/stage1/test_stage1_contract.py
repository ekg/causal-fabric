import json
from pathlib import Path
from experiments.sustained_organization.stage1 import verifier
def _r(): return json.loads(Path('experiments/sustained_organization/stage1/data/results.json').read_text())
def test_results_verifier():
    r=_r(); assert r['ok'] and r['stage']==1 and r['baseline']=='348152d5'; s=r['summary']
    assert s['world_count']==256 and s['static_not_repairable']==56 and s['periodic_not_repairable']==8
    assert s['distinction_closed_not_repairable']==32 and s['noise_full_cycle']==6
    assert s['generativity_witness_true'] is True and s['centralized_all_restored'] is True
    assert s['moore_cases']==18 and s['total_queries']==288 and s['observer_a_predicted']==284 and s['observer_a_correct_predicted']==284 and s['observer_b_wrong_predicted']==0 and s['observer_b_abstain']==4
    assert s['adversarial_pair_certified'] is True and s['active_classes']==7 and s['passive_word_000_classes']==5
    assert s['encoding_invariant'] is True and s['encoding_orbits']==76 and s['necessity_lower_bound_holds_all'] is True
    ok,info=verifier.verify_package(r); assert ok,info
def test_tamper_lean():
    r=_r(); t=verifier.verify_tamper_set(r); assert t['count']==21 and t['all_rejected']
    lean=Path('experiments/sustained_organization/stage1/OrganizationFoundations.lean').read_text()
    for thm in ['sameView_equivalence','residual_distinguishable_ne','twoState_residual_distinguishable','identity_fails_repair','constant_map_repairs_bool','obsEquivalent_trans','generative_step_witness','identity_action_not_generative_at_false','centralized_repair_restores_all']:
        assert thm in lean
    assert 'sorry' not in lean.replace('sorryAx','')
def test_scope_docs():
    p=Path('notes/sustained_organization/stage1')
    rep=(p/'report.md').read_text(); assert all(h in rep for h in ['Findings','Surprises','Open questions'])
    asmt=(p/'ASSUMPTIONS.md').read_text().lower(); assert 'no primitive clock' in asmt and 'moore' in asmt
    disc=Path('.pi/dialectic/runs/d-20261229T130319-f74ba1fa/discoveries/stage-1.md').read_text()
    assert all(h in disc for h in ['## Findings','## Surprises','## Open questions']) and 'Replace this comment' not in disc
