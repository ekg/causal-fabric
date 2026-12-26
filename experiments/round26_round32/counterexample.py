"""Certified Round-32 counterexample to minimal-profile factorization (k=2).

The concrete witness below refutes:
  joint realization at marginal minima => existence of an all-pair GC
  minimal-family pair.
It is reproduced from the reviewer-supplied raw fields and independently
verified against the committed Round30 availability/network verifiers.
"""
from __future__ import annotations
import json
from pathlib import Path
from experiments.round26_round28.core import Signature, LocalChoice, Network, spec_from_model
from experiments.round26_round29.core import from_availability_spec
from experiments.round26_round30 import verifier as v30
from experiments.round26_round30.core import build_context, joint_profile_feasible
from experiments.round26_round31 import core as c31
from . import core as c32

PARTS = tuple(frozenset({0, 1}) for _ in range(7))
MASKS = (126, 62, 62, 94, 94, 30, 31)
OUTPUTS = (
    (1, 1), (0, 1), (0, 1), (1, 0), (1, 0), (0, 0), (0, 0),
)
STEP = (
    (0, 1, 2, 3, 4, 0, 0),
    (1, 1, 1, 5, 6, 0, 1),
    (2, 2, 2, 5, 5, 2, 2),
    (3, 5, 5, 3, 3, 3, 3),
    (4, 6, 5, 4, 4, 4, 0),
    (5, 5, 5, 5, 5, 5, 5),
    (6, 6, 6, 6, 6, 6, 6),
)
LOCAL_OUTPUTS = ((1, 0, 0), (1, 0, 0))
LOCAL_TABLES = (
    ((-1, -1, 2), (2, 1, 2), (1, 1, 2), (0, 1, 2), (0, 1, 2), (0, 1, 0), (0, -1, -1)),
    ((-1, -1, 2), (0, 1, 2), (0, 1, 2), (1, 1, 2), (2, 1, 2), (0, -1, -1), (0, 1, 0)),
)
RHO = ((0, 3, 4), (2, 5, 5), (1, 5, 6))
EXPECTED_OPTIONS = (((25, 36, 98), (25, 98, 100)), ((7, 40, 112), (7, 104, 112)))
EXPECTED_SUPPORTS = ((25, 36, 98), (7, 40, 112))

def counterexample_spec():
    S = spec_from_model(7, 7, 0, STEP,
                        [(tuple(OUTPUTS[q]), MASKS[q]) for q in range(7)])
    return from_availability_spec(2, PARTS, S)

def counterexample_network():
    sig = Signature(2, (0,) * 7, PARTS)
    l0 = LocalChoice(3, LOCAL_OUTPUTS[0], LOCAL_TABLES[0])
    l1 = LocalChoice(3, LOCAL_OUTPUTS[1], LOCAL_TABLES[1])
    return Network(sig, (l0, l1))

def verify_direct():
    """Independent direct replay of the 9 local-state pairs x 7 actions and rho."""
    N = counterexample_network()
    RS = counterexample_spec()
    vrs = v30.residual_from_spec(RS.orig, RS.parts)
    errors = []
    # 1. all 9 local-state pairs reachable
    seen, edges = N.reachable()
    if len(seen) != 9:
        errors.append('not_all_9_pairs_reachable')
    # 2. supplied rho matches residual of every reachable pair and equals spec transition
    for (i, j) in seen:
        r = RHO[i][j]
        # replay all actions from each state pair and check obs/refinement
        if vrs['masks'][r] != RS.masks[r] or vrs['outputs'][r] != RS.outputs[r]:
            errors.append(f'obs_mismatch:{i},{j}')
        for a in range(7):
            en = N.enabled((i, j), a)
            # availability mask bit at residual r must equal enabled status
            # (availability protocol includes this in quotient observations; check both)
            if ((RS.masks[r] >> a) & 1) != int(en):
                errors.append(f'mask_mismatch:{i},{j},{a}')
            ni, nj = N.step((i, j), a)
            nr = RHO[ni][nj]
            want = RS.step[r][a]
            if nr != want:
                errors.append(f'successor_mismatch:{i},{j},{a}:{nr}!={want}')
    # 3. network realization verifier
    ok, info = v30.verify_network_realization(vrs, __import__('experiments.round26_round28.core', fromlist=['network_to_json']).network_to_json(N),
                                              expected_profile=[3, 3])
    if not ok:
        errors.append('network_verifier_failed:' + str(info.get('error')))
    # 4. solver diagnostics
    ctx = build_context(RS)
    ms, opts = c31.marginal_minima(ctx)
    if tuple(ms or ()) != (3, 3):
        errors.append('marginal_minima_mismatch')
    opt_masks = tuple(tuple(o[1] for o in op) for op in (opts or []))
    if opt_masks != EXPECTED_OPTIONS:
        errors.append('marginal_options_mismatch')
    g = c31.gc_exists(ctx, ms, opts) if ms else {'pair_count': 0, 'gc_pairs': -1}
    j = joint_profile_feasible(ctx, (3, 3), distinct_only=True)
    diag = c32.factorization_diagnostics(RS)
    if g['pair_count'] != 4 or g['gc_pairs'] != 0:
        errors.append('gc_pairs_mismatch')
    if not j.get('feasible'):
        errors.append('joint_infeasible')
    if diag.get('order_ok') is not False or diag.get('factorization_ok') is not False:
        errors.append('diagnostic_flags_mismatch')
    return {
        'ok': not errors, 'errors': errors,
        'R': RS.R, 'A': RS.A, 'q0': RS.q0, 'k': RS.k,
        'masks': list(RS.masks), 'outputs': [list(o) for o in RS.outputs],
        'step': [list(r) for r in RS.step], 'parts': [sorted(p) for p in RS.parts],
        'marginal_minima': list(ms) if ms else None,
        'marginal_option_counts': [len(o) for o in opts] if opts else None,
        'marginal_option_masks': [[list(x) for x in op] for op in opt_masks],
        'pair_count': g['pair_count'], 'gc_pairs': g['gc_pairs'],
        'joint_feasible': bool(j.get('feasible')), 'joint_layouts_checked': j.get('stats', {}).get('layouts_checked'),
        'order_ok': diag.get('order_ok'), 'factorization_ok': diag.get('factorization_ok'),
        'reason': diag.get('reason'),
        'network_ok': bool(ok), 'reachable_configs': len(seen),
        'supports': info.get('supports'), 'rho': [list(r) for r in RHO],
        'witness_layouts': j.get('witness', {}).get('support_masks'),
        'note': 'Certified counterexample refuting k=2 minimal-profile factorization necessity: marginal minima (3,3), 2x2=4 option pairs, all fail all-pair GC, yet joint realization exists with 9 reachable joint local-state pairs.'
    }

if __name__ == '__main__':
    print(json.dumps(verify_direct(), indent=2, sort_keys=True))
