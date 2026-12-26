"""Independent verifier for Round-31 guard-correlation, complexity, boundary
and dead-state certificates.  Reconstructs residual quotient and candidates
from the original Spec; does not trust solver-precomputed certificate fields."""
from __future__ import annotations
from itertools import product, combinations
from math import comb
import json
from experiments.round26_round30 import verifier as v30
from experiments.round26_round30.core import build_context, joint_profile_feasible
from experiments.round26_round28.core import network_from_json, spec_from_model, Signature
from experiments.round26_round28.exhaustive import exhaustive_feasible_profiles
from experiments.round26_round29.core import from_availability_spec


def _rs(spec, parts):
    return v30.residual_from_spec(spec, parts)


def _en(RS, q, a):
    return ((RS['masks'][q] >> a) & 1) == 1


def independent_marginal_minima(RS):
    k = RS['k']; out = []; opts = []
    for i in range(k):
        found = None
        for n in range(1, (1 << RS['R']) + 1):
            o = v30.independent_local_options(RS, i, n, distinct_only=True)
            if o:
                found = n; opts.append(o); out.append(n); break
        if found is None:
            return None, None
    return out, opts


def independent_gc(RS, F0, F1):
    if RS['k'] != 2:
        raise ValueError('Round31 GC verifier requires k=2')
    for a in range(RS['A']):
        parts = RS['parts'][a]
        if 0 not in parts or 1 not in parts:
            continue
        for X in F0:
            rx = any(_en(RS, q, a) for q in range(RS['R']) if (X >> q) & 1)
            for Y in F1:
                ry = any(_en(RS, q, a) for q in range(RS['R']) if (Y >> q) & 1)
                inter = X & Y
                if not inter:
                    continue
                want = bool(rx and ry)
                for q in range(RS['R']):
                    if (inter >> q) & 1 and _en(RS, q, a) != want:
                        return False
    return True


def verify_guard_certificate(spec, parts, cert):
    """Verify an existential-GC certificate for the k=2 marginal minima.
    Required certificate fields: m, families (support masks), gc_pairs,
    pair_count, product_network, product_profile."""
    RS = _rs(spec, parts)
    if RS['k'] != 2:
        return False, {'error': 'not_k2'}
    m, opts = independent_marginal_minima(RS)
    if m is None:
        return False, {'error': 'marginal_infeasible'}
    if cert.get('m') != m:
        return False, {'error': 'm_mismatch', 'expected': m, 'supplied': cert.get('m')}
    if len(opts[0]) * len(opts[1]) != cert.get('pair_count'):
        return False, {'error': 'pair_count_mismatch',
                       'expected': len(opts[0]) * len(opts[1]),
                       'supplied': cert.get('pair_count')}
    gc_count = 0; first = None
    for (_, F0) in opts[0]:
        for (_, F1) in opts[1]:
            if independent_gc(RS, F0, F1):
                gc_count += 1
                if first is None:
                    first = (F0, F1)
    if gc_count != cert.get('gc_pairs'):
        return False, {'error': 'gc_pairs_mismatch', 'expected': gc_count,
                       'supplied': cert.get('gc_pairs')}
    if gc_count == 0:
        return cert.get('families') is None, {'gc_count': 0, 'm': m,
                                              'pair_count': len(opts[0]) * len(opts[1])}
    supplied = cert.get('families')
    if not (isinstance(supplied, list) and len(supplied) == 2):
        return False, {'error': 'families_malformed'}
    F0 = tuple(int(x) for x in supplied[0]); F1 = tuple(int(x) for x in supplied[1])
    if not independent_gc(RS, F0, F1):
        return False, {'error': 'supplied_families_fail_gc'}
    if len(F0) != m[0] or len(F1) != m[1]:
        return False, {'error': 'family_size_mismatch'}
    ok, info = v30.verify_network_realization(RS, cert.get('product_network'),
                                              expected_profile=cert.get('product_profile'))
    if not ok:
        return False, {'error': 'product_network_failed', 'detail': info}
    if cert.get('product_profile') != m:
        return False, {'error': 'product_profile_not_m'}
    return True, {'m': m, 'gc_count': gc_count, 'pair_count': len(opts[0]) * len(opts[1]),
                  'product_reachable': info.get('reachable_configs'),
                  'product_supports': info.get('supports')}


def verify_complexity_certificate(spec, parts, cert):
    """Verify corrected candidate/initial-candidate/layout/target/DFS bounds
    and tight all-candidate count from the original Spec."""
    RS = _rs(spec, parts); B = 1 << RS['R']; k = RS['k']
    C = [len(v30.independent_candidates(RS, i)) for i in range(k)]
    if cert.get('candidate_counts') != C:
        return False, {'error': 'candidate_counts_mismatch', 'expected': C,
                       'supplied': cert.get('candidate_counts')}
    if any(c > B - 1 for c in C): return False, {'error': 'candidate_bound_violation'}
    X0 = [v30.independent_initial_closure(RS, i) for i in range(k)]
    ci = [sum(1 for X in v30.independent_candidates(RS, i) if (X & X0[i]) == X0[i]) for i in range(k)]
    if cert.get('initial_candidate_counts') != ci:
        return False, {'error': 'initial_candidate_counts_mismatch', 'expected': ci,
                       'supplied': cert.get('initial_candidate_counts')}
    if any(q > (1 << max(RS['R'] - 1, 0)) for q in ci): return False, {'error': 'initial_bound_violation'}
    profile = cert.get('profile')
    if not (isinstance(profile, list) and len(profile) == k and
            all(isinstance(x, int) and 1 <= x <= B for x in profile)):
        return False, {'error': 'bad_profile'}
    opts = [v30.independent_local_options(RS, i, profile[i], distinct_only=True) for i in range(k)]
    if cert.get('observed_distinct_layout_counts') != [len(o) for o in opts]:
        return False, {'error': 'distinct_layout_count_mismatch',
                       'expected': [len(o) for o in opts],
                       'supplied': cert.get('observed_distinct_layout_counts')}
    bounds = cert.get('bounds')
    if not isinstance(bounds, dict): return False, {'error': 'bounds_missing'}
    fam_distinct = []; fam_multiset = []; target_choices = []; dfs_depth = 0; dfs_leaves = 1
    for i in range(k):
        n = profile[i]; c = C[i]; q = ci[i]
        if n == 1:
            fm = 1 if c else 0; fd = 1 if c else 0
        else:
            fm = q * comb(c + n - 2, n - 1)
            fd = q * comb(c - 1, n - 1) if c >= 1 else 0
        fam_multiset.append(fm); fam_distinct.append(fd)
        di = len([a for a in range(RS['A']) if i in RS['parts'][a]])
        dfs_depth += n * di
        dfs_leaves *= n ** (n * di)
        target_choices.append(n ** (n * di))
        if len(opts[i]) > fd: return False, {'error': 'layout_exceeds_distinct_bound', 'component': i}
    if bounds.get('local_family_distinct_bounds') != fam_distinct: return False, {'error': 'distinct_bound_mismatch'}
    if bounds.get('local_family_multiset_bounds') != fam_multiset: return False, {'error': 'multiset_bound_mismatch'}
    if bounds.get('target_choice_bound') != __import__('functools').reduce(lambda x, y: x * y, target_choices, 1): return False, {'error': 'target_bound_mismatch'}
    if bounds.get('dfs_leaves_bound') != dfs_leaves: return False, {'error': 'dfs_leaves_bound_mismatch'}
    if bounds.get('dfs_ready_key_depth_bound') != dfs_depth: return False, {'error': 'dfs_depth_bound_mismatch'}
    dfs_nodes_bound = 1 if B <= 1 else (B ** (dfs_depth + 1) - 1) // (B - 1)
    if bounds.get('dfs_nodes_bound') != dfs_nodes_bound: return False, {'error': 'dfs_nodes_bound_mismatch'}
    if bounds.get('profile_space_bound') != B ** k: return False, {'error': 'profile_space_mismatch'}
    if bounds.get('candidate_count_bound') != B - 1: return False, {'error': 'candidate_count_bound_mismatch'}
    lm = 1; ld = 1
    for v in fam_multiset: lm *= v
    for v in fam_distinct: ld *= v
    if bounds.get('layout_multiset_bound') != lm: return False, {'error': 'layout_multiset_bound_mismatch'}
    if bounds.get('layout_distinct_bound') != ld: return False, {'error': 'layout_distinct_bound_mismatch'}
    rp = RS['R']
    for n in profile: rp *= n
    if bounds.get('reachable_pair_bound') != rp: return False, {'error': 'reachable_pair_bound_mismatch'}
    if bounds.get('analysis_step_bound') != RS['R'] * RS['A'] * k * (rp + 1): return False, {'error': 'analysis_step_bound_mismatch'}
    if cert.get('cutoff_per_component') != B: return False, {'error': 'cutoff_mismatch', 'expected': B, 'supplied': cert.get('cutoff_per_component')}
    if 'tight_candidate_count' in cert and cert['tight_candidate_count'] != B - 1: return False, {'error': 'tight_candidate_count_mismatch'}
    return True, {'candidate_counts': C, 'initial_candidate_counts': ci,
                  'observed_distinct_layout_counts': [len(o) for o in opts],
                  'cutoff': B, 'profile': profile}

def verify_boundary_package(spec, parts, package):
    """Verify boundary package: network realization (original/view quotient),
    unchanged other component table and dead-state divergence witness."""
    RS = _rs(spec, parts)
    out = {}
    for key in ('original_network', 'view_network'):
        if key in package:
            ok, info = v30.verify_network_realization(RS, package[key],
                                                       expected_profile=package.get(key + '_profile'))
            out[key] = {'ok': bool(ok), 'detail': info}
            if not ok:
                return False, {'error': key + '_failed', 'detail': info}
    if package.get('check_dead_state'):
        okd, infod = verify_dead_state_witness(spec, parts)
        out['dead_state'] = {'ok': bool(okd), 'detail': infod}
        if not okd:
            return False, {'error': 'dead_state_witness_failed', 'detail': infod}
    return True, out


def verify_dead_state_witness(spec, parts):
    """Independently verify the minimal Round-28 dead-state divergence:
    Round-28 exhaustive accepts (2,2) while Round-30 reachable exact-support
    convention rejects it, with equal box Pareto frontiers."""
    RS = _rs(spec, parts)
    sig = Signature(2, (0,), parts)
    ex = exhaustive_feasible_profiles(spec, sig, (2, 2), tuple(2 for _ in range(2)), 'availability')
    grid = list(product(range(1, 3), repeat=2))
    ok28 = {tuple(p): bool(ex[p]['feasible']) for p in grid}
    ok30 = {}
    for p in grid:
        ok30[tuple(p)] = bool(v30.independent_joint_feasible(RS, tuple(p), distinct_only=False)[0])
    f28 = sorted([p for p in grid if ok28[p] and not any(q != p and all(a <= b for a, b in zip(q, p)) for q in grid if ok28[q])])
    f30 = sorted([p for p in grid if ok30[p] and not any(q != p and all(a <= b for a, b in zip(q, p)) for q in grid if ok30[q])])
    ok = bool(ok28[(2, 2)] and not ok30[(2, 2)] and f28 == f30)
    return ok, {'round28_2_2': ok28[(2, 2)], 'round30_2_2': ok30[(2, 2)],
                'round28_frontier': [list(p) for p in f28],
                'round30_frontier': [list(p) for p in f30], 'frontiers_equal': f28 == f30}
