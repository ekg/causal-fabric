import json
from pathlib import Path
from experiments.nstc_inaugural.stage2.stage3 import core, verifier

def test_stage3_results_and_witnesses():
    r=json.loads(Path('experiments/nstc_inaugural/stage2/stage3/data/results.json').read_text())
    assert r['ok'] is True and r['stage']==3
    fs=r['finite_slice']
    assert fs['execution_count']==19 and fs['total_schedules_checked']==1653 and fs['max_visible_events']==6
    assert fs['repair_matches_reference_all'] is True and fs['all_execution_schedules_checked'] is True
    by={e['name']:e for e in fs['executions']}
    for m in range(2,6):
        c=by[f'chain_m{m}']; f=by[f'fork_m{m}']
        assert c['reference']['capped_visible_predecessors']==1 and f['reference']['capped_visible_predecessors']==2
        assert c['reference']['language_words']==f['reference']['language_words']==['a'*m+'b']
        assert c['schedules']['monitor_trace']==f['schedules']['monitor_trace']=='a'*m+'b'
        assert c['repair_protocol']['matches_reference'] and f['repair_protocol']['matches_reference']
    assert by['redundant_silent_path_2']['schedules']['monitor_trace']=='aab'
    assert by['single_source_two_silent_relays']['reference']['language_words']==['ab']
    assert by['converging_branches_m3']['reference']['cover_count']==2
    assert r['stage2_errata']['count_bit_prose'] and r['stage2_errata']['nstc2_08_evidence_reference']
    ok,info=verifier.verify_package(r); assert ok, info

def test_stage3_tamper_and_core_rebuild():
    r=json.loads(Path('experiments/nstc_inaugural/stage2/stage3/data/results.json').read_text())
    t=verifier.verify_tamper_set(r); assert t['all_rejected'] and t['count']==27
    rebuilt=core.build_results()
    assert rebuilt['finite_slice']['total_schedules_checked']==1653
    assert rebuilt['finite_slice']['repair_matches_reference_all'] is True
    assert verifier.verify_package(rebuilt)[0] is True
