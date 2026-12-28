import json
from pathlib import Path
from experiments.geometry_emergence.stage1 import verifier
def _r(): return json.loads(Path('experiments/geometry_emergence/stage1/data/results.json').read_text())
def test_stage1_results_verifier():
    r=_r(); assert r['ok'] is True and r['stage']==1 and r['baseline']=='a60a979'
    s=r['summary']
    assert s['blinded_cases']==16 and s['blinded_scored']==14 and s['blinded_correct']==14
    assert s['relabel_invariant_all'] is True
    assert s['resource_rows']==5 and s['first_path_gap_n']==2 and s['first_ring_gap_n']==4
    assert s['local_trace_same'] is True and (s['local_trace_active_1d'],s['local_trace_active_2d'])==(7,25)
    assert s['trace_prefix_closed'] is True and s['trace_sequential_states']==5
    assert (s['observer_local_classes'],s['observer_cover_classes'],s['observer_full_classes'])==(1,2,5)
    ok,info=verifier.verify_package(r); assert ok,info
def test_stage1_tamper_and_lean_contract():
    r=_r(); t=verifier.verify_tamper_set(r); assert t['count']==15 and t['all_rejected']
    lean=Path('experiments/geometry_emergence/stage1/GeometryFoundations.lean').read_text()
    for thm in ['localFlood_iff_reach','or_certificate_forces_reach','path3_not_reach_one','path3_no_depth_one_or_certificate','path3_depth_two_reaches_all']:
        assert thm in lean
    assert 'sorry' not in lean.replace('sorryAx','')
def test_stage1_scope_and_docs():
    p=Path('notes/geometry_emergence/stage1')
    rep=(p/'report.md').read_text(); assert 'Findings' in rep and 'Surprises' in rep and 'Open questions' in rep
    asmt=(p/'ASSUMPTIONS.md').read_text().lower(); assert 'synchronous' in asmt and 'no primitive clock' in asmt
    disc=Path('.pi/dialectic/runs/d-20261228T150900-b0bb4f25/discoveries/stage-1.md').read_text()
    for h in ['## Findings','## Surprises','## Open questions']: assert h in disc
    assert 'Replace this comment' not in disc
