"""Independent Round-35 validation layer for preserved Round-34 witnesses.

Reads the approved Round-34 certificate bytes without modifying any preserved
file.  Binds each optimal-witness key to its claimed profile, checks witness
metadata and network local-state arity, replays the network through the
Round-30 exact verifier, and rejects swapped keys, swapped profiles and
inconsistent aggregate metadata.
"""
from __future__ import annotations
import copy, json
from pathlib import Path

from experiments.round26_round32.counterexample import counterexample_spec
from experiments.round26_round30 import verifier as v30
from experiments.round26_round32.round33.core import analyze_instance

ROOT = Path(__file__).resolve().parents[5]
CERT_REL = 'experiments/round26_round32/round33/round34/data/synthesis_certificate.json'
BINDINGS = (
    ('unrestricted.witness', [3, 3], False),
    ('lossless.witness_6_3', [6, 3], True),
    ('lossless.witness_3_6', [3, 6], True),
    ('lossless.witness_7_7', [7, 7], True),
)


def _get(obj, path):
    cur = obj
    for p in path.split('.'):
        if not isinstance(cur, dict) or p not in cur:
            return None
        cur = cur[p]
    return cur


def load_certificate(path=None):
    p = Path(path) if path is not None else ROOT / CERT_REL
    return json.loads(p.read_text())


def _network_profile(w):
    net = w.get('network') or {}
    lo = net.get('local_outputs')
    if not isinstance(lo, list) or len(lo) != 2:
        return None
    try:
        return [len(lo[0]), len(lo[1])]
    except TypeError:
        return None


def _verify_network(w, profile, expect_lossless):
    RSr = counterexample_spec()
    VR = v30.residual_from_spec(RSr.orig, RSr.parts)
    ok, info = v30.verify_network_realization(VR, (w or {}).get('network'), expected_profile=profile)
    if not ok:
        return False, {'error': 'network_replay', 'detail': info}
    fib = {q: set() for q in range(RSr.R)}
    for st, q in info.get('state_to_q', []):
        fib[int(q)].add(tuple(int(x) for x in st))
    ana = analyze_instance(tuple(profile), fib)
    lossless = bool(ana.get('all_lossless_level1'))
    if lossless != bool(expect_lossless):
        return False, {'error': 'lossless_mode_mismatch', 'actual': lossless,
                       'expected': bool(expect_lossless)}
    return True, {'profile': list(profile), 'lossless': lossless,
                  'reachable_configs': len(info.get('state_to_q', []))}


def validate_package(pkg):
    errs = []
    if not isinstance(pkg, dict):
        return False, {'errors': ['not_dict']}
    if pkg.get('ok') is not True:
        errs.append('ok_flag')
    if pkg.get('budget_row_count') != 91 or len(pkg.get('budget_rows', [])) != 91:
        errs.append('budget_row_count')
    un = pkg.get('unrestricted', {})
    ls = pkg.get('lossless', {})
    if un.get('componentwise_minimal_budgets') != [[3, 3]]:
        errs.append('unrestricted_minimal_budgets')
    if ls.get('componentwise_minimal_budgets') != [[6, 3], [3, 6]]:
        errs.append('lossless_minimal_budgets')
    if [un.get('min_peak'), un.get('min_total'), ls.get('min_peak'), ls.get('min_total')] != [3, 6, 6, 9]:
        errs.append('scalar_optima')
    prem = pkg.get('correlation_elimination_premium', {})
    if prem.get('peak_states') != 3 or prem.get('total_states') != 3:
        errs.append('premium')
    rp = pkg.get('region_sufficiency_proof', {})
    if (rp.get('replicated_peak') != 7 or rp.get('replicated_total') != 14
            or rp.get('replicated_7_7_verified') is not True):
        errs.append('region_sufficiency_metadata')
    if un.get('witness') and un['witness'].get('profile') == [6, 3]:
        errs.append('unrestricted_profile_swap')
    details = []
    for key, prof, lossless in BINDINGS:
        w = _get(pkg, key)
        if not isinstance(w, dict):
            errs.append('missing:' + key)
            continue
        if w.get('profile') != prof:
            errs.append('key_profile_mismatch:' + key)
        np = _network_profile(w)
        if np != prof:
            errs.append('network_profile_mismatch:' + key)
        sup = w.get('supports')
        if not isinstance(sup, list) or len(sup) != 2 or [len(x) for x in sup] != prof:
            errs.append('supports_profile_mismatch:' + key)
        if bool(w.get('lossless')) != bool(lossless) and w.get('lossless') is not None:
            errs.append('witness_mode_flag:' + key)
        if w.get('loss_count') == 0 and not lossless:
            errs.append('unrestricted_claims_zero_loss:' + key)
        ok, info = _verify_network(w, prof, lossless)
        if not ok:
            errs.append('replay:' + key + ':' + info.get('error', 'bad'))
        details.append({'key': key, 'expected_profile': prof, 'claimed_profile': w.get('profile'),
                        'network_profile': np, 'expected_lossless': bool(lossless),
                        'replay_ok': bool(ok)})
    # Budget-row witness bindings must agree with the keyed profiles.
    for row in pkg.get('budget_rows', []):
        b = row.get('budget')
        if row.get('lossless_feasible'):
            wp = row.get('lossless_witness_profile')
            if wp not in ([6, 3], [3, 6]) or not (isinstance(b, list) and len(b) == 2
                                                 and all(a <= c for a, c in zip(wp, b))):
                errs.append('budget_lossless_witness_outside_budget')
    return not errs, {'errors': errs, 'bindings': details}


def verify_tamper_set(pkg):
    tests = []

    def add(name, fn):
        bad = copy.deepcopy(pkg)
        fn(bad)
        ok, _ = validate_package(bad)
        tests.append({'mutation': name, 'rejected': bool(not ok)})

    add('swap_witness_6_3_and_3_6',
        lambda p: (p['lossless'].__setitem__('witness_6_3', pkg['lossless']['witness_3_6']),
                   p['lossless'].__setitem__('witness_3_6', pkg['lossless']['witness_6_3'])))
    add('witness_6_3_profile_metadata_swap',
        lambda p: p['lossless']['witness_6_3'].__setitem__('profile', [3, 6]))
    add('witness_6_3_network_swap',
        lambda p: p['lossless']['witness_6_3'].__setitem__(
            'network', copy.deepcopy(pkg['lossless']['witness_3_6']['network'])))
    add('delete_witness_3_6',
        lambda p: p['lossless'].pop('witness_3_6'))
    add('lossless_minimal_budgets_swap',
        lambda p: p['lossless'].__setitem__('componentwise_minimal_budgets', [[3, 6]]))
    add('lossless_min_peak_inconsistent',
        lambda p: p['lossless'].__setitem__('min_peak', 5))
    add('region_replicated_peak_inconsistent',
        lambda p: p['region_sufficiency_proof'].__setitem__('replicated_peak', 6))
    add('primary_witness_key_profile_swap',
        lambda p: p['unrestricted']['witness'].__setitem__('profile', [6, 3]))
    add('supports_profile_mismatch',
        lambda p: p['lossless']['witness_6_3'].__setitem__('supports', p['lossless']['witness_3_6']['supports']))
    add('budget_row_count_inconsistent',
        lambda p: p.__setitem__('budget_row_count', 90))
    return {'count': len(tests), 'tests': tests,
            'all_rejected': all(t['rejected'] for t in tests)}
