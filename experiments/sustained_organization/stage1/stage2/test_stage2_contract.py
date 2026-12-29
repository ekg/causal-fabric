import json,tempfile
from pathlib import Path
from experiments.sustained_organization.stage1.stage2 import verifier
def _r(): return json.loads(Path('experiments/sustained_organization/stage1/stage2/data/results.json').read_text())
def test_results_verifier():
    r=_r(); assert r['ok'] is True and r['stage']==2 and r['baseline']=='ee622236'; s=r['summary']
    assert s['family_instances']==9344 and s['orbit_classes']==1308 and s['encoding_invariant'] is True
    assert (s['distinction_closed'],s['static_viable'],s['periodic_viable'],s['repairable'],s['generative'],s['role_replaceability'])==(2508,5154,4954,5606,3726,3856)
    assert s['passive_unique_cases']==9 and s['passive_ambiguous_cases']==9 and s['active_unique_cases']==18 and s['active_ambiguous_cases']==0
    assert s['active_in_class_wrong']==0 and s['pair45_no_bounded_query'] is True
    ok,info=verifier.verify_package(r); assert ok,info
def test_tamper_and_lean():
    r=_r(); t=verifier.verify_tamper_set(r); assert t['count']==23 and t['all_rejected']
    lean=Path('experiments/sustained_organization/stage1/stage2/Stage2Necessity.lean').read_text()
    for thm in ['behavioralEquiv_trans','roleReplaceable_iff','resource_indexed_necessity','toggle_resource_lower_bound','duplicate_roles_replaceable','hidden_state_count_not_identifiable']:
        assert thm in lean
    assert 'sorry' not in lean.replace('sorryAx','')
def test_adaptive_isolation_and_docs(tmp_path):
    from experiments.sustained_organization.stage1.stage2 import run_adaptive_pipeline as rap
    with tempfile.TemporaryDirectory() as td:
        p=Path(td)/'bad.py'; p.write_text('from experiments.sustained_organization.stage1.stage2 import adaptive_generator\nx = hidden_truth\n')
        a=rap.audit_observer(p); assert a['no_local_imports'] is False and a['no_secret_access'] is False
    n=Path('notes/sustained_organization/stage1/stage2')
    assert (n/'report.md').exists() and (n/'claims.tsv').exists() and (n/'approaches/adaptive_lab.md').exists()
    disc=Path('.pi/dialectic/runs/d-20261229T130319-f74ba1fa/discoveries/stage-2.md').read_text()
    for h in ['## Findings','## Surprises','## Open questions']: assert h in disc
    assert len(list((n/'visualizations').glob('*.svg')))>=3
