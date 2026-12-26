"""Independent verifier for Round-32 k=2 factorization, k=3 projection
hierarchy and cutoff-tightness certificates."""
from __future__ import annotations
from itertools import product
from experiments.round26_round30 import verifier as v30
from experiments.round26_round31 import verifier as v31
from experiments.round26_round28.core import network_from_json

def _en(RS, q, a): return ((RS['masks'][q] >> a) & 1) == 1

def pair_gc_RS(RS, i, j, Fi, Fj):
    for a in range(RS['A']):
        if i not in RS['parts'][a] or j not in RS['parts'][a]:
            continue
        en = sum(1 << q for q in range(RS['R']) if _en(RS, q, a))
        for X in Fi:
            rx = bool(X & en)
            for Y in Fj:
                ry = bool(Y & en); inter = X & Y
                if not inter: continue
                want = bool(rx and ry)
                for q in range(RS['R']):
                    if (inter >> q) & 1 and _en(RS, q, a) != want:
                        return False
    return True

def verify_factorization_certificate(spec, parts, cert):
    RS = v30.residual_from_spec(spec, parts)
    if RS['k'] != 2: return False, {'error': 'not_k2'}
    m, opts = v31.independent_marginal_minima(RS)
    if m is None:
        return cert.get('marginal') is False, {'marginal': False}
    if cert.get('marginal') is not True:
        return False, {'error': 'marginal_flag_mismatch'}
    if cert.get('m') != m: return False, {'error': 'm_mismatch', 'expected': m, 'supplied': cert.get('m')}
    if cert.get('marginal_option_counts') != [len(o) for o in opts]:
        return False, {'error': 'option_counts_mismatch'}
    pair_count = len(opts[0]) * len(opts[1]); gc = 0
    for _, F0 in opts[0]:
        for _, F1 in opts[1]:
            if v31.independent_gc(RS, F0, F1): gc += 1
    if cert.get('pair_count') != pair_count: return False, {'error': 'pair_count_mismatch', 'expected': pair_count}
    if cert.get('gc_pairs') != gc: return False, {'error': 'gc_pairs_mismatch', 'expected': gc}
    jf, jinfo = v30.independent_joint_feasible(RS, tuple(m), distinct_only=True)
    if cert.get('joint') != bool(jf): return False, {'error': 'joint_mismatch', 'expected': bool(jf)}
    if cert.get('order_ok') != bool((gc > 0) == bool(jf)):
        return False, {'error': 'order_flag_mismatch'}
    exp_fac = bool(gc > 0 or not jf)
    if cert.get('factorization_ok') != exp_fac:
        return False, {'error': 'factorization_flag_mismatch', 'expected': exp_fac}
    # A joint-feasible profile with gc=0 is a genuine counterexample to the
    # factorization criterion, not a certificate error.  When such a pair
    # exists, the supplied diagnostic counters are optional but if present
    # must be nonnegative integers.
    if jf and gc > 0 and (cert.get('unreachable_compatible_pairs') != 0 or cert.get('non_singleton_intersections') != 0):
        return False, {'error': 'factorization_diagnostic_mismatch'}
    reason = cert.get('reason')
    if reason is not None:
        if not (jf and gc == 0 and reason == 'joint_feasible_without_gc_family'):
            return False, {'error': 'unexpected_reason', 'supplied': reason}
    if jf and gc == 0 and reason is None:
        return False, {'error': 'counterexample_reason_missing'}
    # If diagnostic counters are supplied, independently recompute the
    # support-intersection counts from the independent witness layout.
    if (jf and cert.get('compatible_pairs') is not None) or cert.get('non_singleton_intersections') is not None:
        wl = jinfo.get('witness_layout')
        if wl is None: return False, {'error': 'witness_layout_missing'}
        sm0, sm1 = wl[0], wl[1]
        compat = sum(1 for X in sm0 for Y in sm1 if (X & Y) != 0)
        multi = sum(1 for X in sm0 for Y in sm1 if (X & Y).bit_count() > 1)
        if cert.get('compatible_pairs') is not None and cert.get('compatible_pairs') != compat: return False, {'error': 'compatible_pairs_mismatch', 'expected': compat}
        if cert.get('non_singleton_intersections') is not None and cert.get('non_singleton_intersections') != multi: return False, {'error': 'non_singleton_mismatch', 'expected': multi}
        if cert.get('reachable_pairs') is not None:
            rp = cert.get('reachable_pairs'); up = cert.get('unreachable_compatible_pairs', 0)
            if not isinstance(rp, int) or not isinstance(up, int) or rp < 0 or up < 0 or rp + up != compat:
                return False, {'error': 'reachable_unreachable_partition_mismatch', 'compatible_pairs': compat}
    return True, {'m': m, 'gc_pairs': gc, 'joint': bool(jf), 'pair_count': pair_count,
                  'counterexample': bool(jf and gc == 0)}

def _independent_pair_gc_exists(RS, i, j, ni, nj):
    oi = v30.independent_local_options(RS, i, ni, distinct_only=True)
    oj = v30.independent_local_options(RS, j, nj, distinct_only=True)
    if not oi or not oj: return False, None
    for _, Fi in oi:
        for _, Fj in oj:
            if pair_gc_RS(RS, i, j, Fi, Fj):
                return True, [list(Fi), list(Fj)]
    return False, None

def verify_k3_certificate(neg_spec, neg_parts, cert, pos_spec=None, pos_parts=None):
    RS = v30.residual_from_spec(neg_spec, neg_parts)
    if RS['k'] != 3: return False, {'error': 'not_k3'}
    p = tuple(cert.get('profile', []))
    if len(p) != 3: return False, {'error': 'profile_arity'}
    pair_ok = True; pair_detail = {}
    for i, j in [(0, 1), (0, 2), (1, 2)]:
        ok, wit = _independent_pair_gc_exists(RS, i, j, p[i], p[j])
        key = f'{i},{j}'
        supplied = (cert.get('pair_gc') or {}).get(key, {})
        if not ok or not supplied.get('ok') or not isinstance(supplied.get('witness'), dict) or supplied.get('witness', {}).get('support_masks') != wit:
            pair_ok = False
            pair_detail[key] = {'expected_ok': ok, 'expected_witness': wit}
    full, finfo = v30.independent_joint_feasible(RS, p, distinct_only=True)
    if cert.get('full_feasible') != bool(full): return False, {'error': 'full_feasible_mismatch', 'expected': bool(full)}
    if full: return False, {'error': 'negative_witness_is_feasible'}
    if not pair_ok: return False, {'error': 'pair_certificate_mismatch', 'detail': pair_detail}
    if pos_spec is not None:
        pRS = v30.residual_from_spec(pos_spec, pos_parts)
        pprof = tuple(cert.get('positive', {}).get('profile', []))
        okp, info = v30.verify_network_realization(pRS, cert.get('positive', {}).get('network'), expected_profile=list(pprof))
        if not okp: return False, {'error': 'positive_network_failed', 'detail': info}
        # independently verify positive profile feasibility
        feasible, _ = v30.independent_joint_feasible(pRS, pprof, distinct_only=True)
        if not feasible: return False, {'error': 'positive_profile_infeasible'}
    return True, {'pair_ok': pair_ok, 'full_feasible': False, 'R': RS['R'], 'A': RS['A']}

def verify_cutoff_certificate(spec, parts, cert):
    RS = v30.residual_from_spec(spec, parts); B = 1 << RS['R']
    if RS['R'] != cert.get('R') or RS['A'] != cert.get('A'):
        return False, {'error': 'dimension_mismatch'}
    if cert.get('cutoff_per_component') != B: return False, {'error': 'cutoff_mismatch', 'expected': B}
    if B != 8 or cert.get('multiset_profile_hits_2R') is not True or cert.get('cutoff_attained') is not False or cert.get('cutoff_tightness_established') is not False or cert.get('dominated_by_distinct') is not True:
        return False, {'error': 'cutoff_retraction_flags_mismatch'}
    pm = tuple(cert.get('multiset_profile', [])); pd = tuple(cert.get('distinct_profile', []))
    if pm != (8, 1) or pd != (3, 1): return False, {'error': 'profile_mismatch'}
    okm, im = v30.verify_network_realization(RS, cert.get('multiset_network'), expected_profile=list(pm))
    if not okm: return False, {'error': 'multiset_network_failed', 'detail': im}
    okd, idt = v30.verify_network_realization(RS, cert.get('distinct_network'), expected_profile=list(pd))
    if not okd: return False, {'error': 'distinct_network_failed', 'detail': idt}
    if cert.get('multiset_reachable_count') != 8: return False, {'error': 'reachable_count_mismatch'}
    if cert.get('distinct_reachable') != 3: return False, {'error': 'distinct_reachable_mismatch'}
    if cert.get('n_le_R_refuted_multiset') is not False or cert.get('n_le_R_refuted_distinct') is not False:
        return False, {'error': 'n_refutation_retraction_mismatch'}
    if cert.get('candidate_counts') != [len(v30.independent_candidates(RS, i)) for i in range(2)]:
        return False, {'error': 'candidate_counts_mismatch'}
    return True, {'B': B, 'multiset_profile': list(pm), 'distinct_profile': list(pd), 'R': RS['R']}
