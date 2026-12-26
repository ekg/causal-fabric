"""Independent verifier for Round-30 joint-cover certificates.

This module reconstructs from the original availability specification and its
declared participant architecture: residual quotient, candidate support subsets,
initial closures, transition obligations, local-family layouts, and joint
reachability/guard constraints.  It does not trust solver-precomputed support or
candidate fields.
"""
from __future__ import annotations
from itertools import product, combinations, combinations_with_replacement
from collections import deque
import hashlib, json
from experiments.round26_round28.core import (
    Spec, Signature, LocalChoice, Network, spec_quotient,
    product_behavior_check, network_from_json, bit_width,
)

# ---------------------------------------------------------------------------
# Independent residual parsing and support reconstruction

def _validate_rs(RS):
    R = RS['R']; A = RS['A']; k = RS['k']; parts = RS['parts']
    if not isinstance(R, int) or R < 1: raise ValueError('verifier: invalid residual count')
    if not isinstance(A, int) or A < 1: raise ValueError('verifier: invalid action count')
    if not isinstance(k, int) or k < 1: raise ValueError('verifier: invalid component count')
    if len(parts) != A: raise ValueError('verifier: parts length must equal A')
    for a, ps in enumerate(parts):
        if not isinstance(ps, frozenset) or not ps or any((not isinstance(i, int)) or i < 0 or i >= k for i in ps):
            raise ValueError('verifier: invalid participant set at action ' + str(a))
    if len(RS['step']) != R or any(len(row) != A for row in RS['step']): raise ValueError('verifier: step shape mismatch')
    if len(RS['masks']) != R: raise ValueError('verifier: masks length mismatch')
    if len(RS['outputs']) != R: raise ValueError('verifier: outputs length mismatch')
    if not (0 <= RS['q0'] < R): raise ValueError('verifier: q0 out of range')
    allacts = (1 << A) - 1
    for q in range(R):
        m = RS['masks'][q]
        if not isinstance(m, int) or m < 0 or (m & ~allacts): raise ValueError('verifier: mask out of range at residual ' + str(q))
        o = RS['outputs'][q]
        if not isinstance(o, tuple) or len(o) != k: raise ValueError('verifier: output arity mismatch at residual ' + str(q))
        for a in range(A):
            nq = RS['step'][q][a]
            if not isinstance(nq, int) or not (0 <= nq < R): raise ValueError('verifier: step out of range')
            if not ((m >> a) & 1) and nq != q:
                raise ValueError('verifier: disabled action must stutter at residual ' + str(q) + ' action ' + str(a))

def residual_from_spec(spec: Spec, parts):
    Q, raw, cert = spec_quotient(spec)
    R = Q.q
    outputs = []
    masks = []
    for q in range(R):
        o = Q.obs[q]
        if not (isinstance(o, tuple) and len(o) == 2 and isinstance(o[0], (tuple, list))):
            raise ValueError('verifier: spec is not availability observation')
        outputs.append(tuple(o[0]))
        masks.append(int(o[1]))
    if not outputs:
        raise ValueError('verifier: empty quotient')
    RS = {'R': R, 'A': Q.A, 'k': len(outputs[0]), 'q0': Q.init,
          'step': tuple(tuple(r) for r in Q.step), 'masks': tuple(masks),
          'outputs': tuple(outputs), 'parts': tuple(parts), 'orig': spec, 'quotient': Q}
    _validate_rs(RS)
    return RS

def _en(RS, q, a):
    return ((RS['masks'][q] >> a) & 1) == 1

def _closure(RS, comp, mask):
    nonparts = [a for a in range(RS['A']) if comp not in RS['parts'][a]]
    seen = mask
    stack = [q for q in range(RS['R']) if (mask >> q) & 1]
    while stack:
        q = stack.pop()
        for a in nonparts:
            if _en(RS, q, a):
                q2 = RS['step'][q][a]
                if not ((seen >> q2) & 1):
                    seen |= 1 << q2
                    stack.append(q2)
    return seen

def _step_local(RS, comp, X, a):
    base = 0
    for q in range(RS['R']):
        if ((X >> q) & 1) and _en(RS, q, a):
            base |= 1 << RS['step'][q][a]
    if base == 0:
        return 0
    return _closure(RS, comp, base)

def independent_candidates(RS, comp):
    R = RS['R']; allmask = (1 << R) - 1
    privs = [a for a in range(RS['A']) if RS['parts'][a] == frozenset({comp})]
    enmasks = [sum((1 << q) for q in range(R) if _en(RS, q, a)) for a in range(RS['A'])]
    C = []
    for m in range(1, allmask + 1):
        vals = {RS['outputs'][q][comp] for q in range(R) if (m >> q) & 1}
        if len(vals) != 1:
            continue
        if _closure(RS, comp, m) != m:
            continue
        ok = True
        for a in privs:
            inter = m & enmasks[a]
            if inter != 0 and inter != m:
                ok = False; break
        if ok:
            C.append(m)
    C.sort(key=lambda x: (x.bit_count(), x))
    return C

def independent_initial_closure(RS, comp):
    return _closure(RS, comp, 1 << RS['q0'])

def independent_local_options(RS, comp, n, distinct_only=False):
    C = independent_candidates(RS, comp)
    X0 = independent_initial_closure(RS, comp)
    allmask = (1 << RS['R']) - 1
    init_idx = [i for i, X in enumerate(C) if (X & X0) == X0]
    part_acts = [a for a in range(RS['A']) if comp in RS['parts'][a]]
    out = []
    for ci in init_idx:
        if n == 1:
            rests = [()]
        elif distinct_only:
            rests = combinations([j for j in range(len(C)) if j != ci], n - 1)
        else:
            rests = combinations_with_replacement(range(len(C)), n - 1)
        for rest in rests:
            assign = (ci,) + tuple(rest)
            supps = tuple(C[j] for j in assign)
            u = 0
            for X in supps: u |= X
            if u != allmask: continue
            ok = True
            for X in supps:
                for a in part_acts:
                    Y = _step_local(RS, comp, X, a)
                    if Y and not any((Y & ~Z) == 0 for Z in supps):
                        ok = False; break
                if not ok: break
            if ok:
                out.append((assign, supps))
    return out

def independent_joint_feasible(RS, profile, distinct_only=False):
    k = RS['k']
    if not isinstance(profile, (tuple, list)) or len(profile) != k:
        return False, {'layouts_checked': 0, 'reason': 'invalid_profile_arity'}
    profile = tuple(profile)
    if any((not isinstance(x, int)) or isinstance(x, bool) or x < 1 for x in profile):
        return False, {'layouts_checked': 0, 'reason': 'invalid_profile_positive'}
    opts = [independent_local_options(RS, i, profile[i], distinct_only) for i in range(k)]
    if any(not o for o in opts):
        return False, {'layouts_checked': 0, 'reason': 'marginal_infeasible'}
    enmasks = [sum((1 << q) for q in range(RS['R']) if _en(RS, q, a)) for a in range(RS['A'])]
    layouts = 0
    for layout in product(*opts):
        layouts += 1
        supps = [opt[1] for opt in layout]
        ready = {}; allowed = {}
        ok = True
        for i in range(k):
            for s in range(profile[i]):
                X = supps[i][s]
                for a in range(RS['A']):
                    if i in RS['parts'][a]:
                        r = bool(X & enmasks[a])
                        ready[(i, s, a)] = r
                        if r:
                            Y = _step_local(RS, i, X, a)
                            al = tuple(t for t, Z in enumerate(supps[i]) if (Y & ~Z) == 0)
                            if not al:
                                ok = False; break
                            allowed[(i, s, a)] = al
                if not ok: break
            if not ok: break
        if not ok: continue
        start_st = tuple(0 for _ in range(k))
        def analyze(trans):
            seen = {(RS['q0'], start_st)}
            qmap = {start_st: RS['q0']}
            dq = deque(seen)
            while dq:
                q, st = dq.popleft()
                for i in range(k):
                    if not ((supps[i][st[i]] >> q) & 1):
                        return ('fail', 'support')
                for a in range(RS['A']):
                    m = _en(RS, q, a)
                    r = True
                    for i in RS['parts'][a]:
                        if not ready[(i, st[i], a)]:
                            r = False; break
                    if m != r:
                        return ('fail', 'mask')
                    if not m:
                        continue
                    new = list(st); missing = None
                    for i in RS['parts'][a]:
                        key = (i, st[i], a)
                        if key not in trans:
                            missing = key; break
                        new[i] = trans[key]
                    if missing is not None:
                        return ('branch', (missing, allowed[missing]))
                    q2 = RS['step'][q][a]; nst = tuple(new)
                    if nst in qmap and qmap[nst] != q2:
                        return ('fail', 'nonfunctional')
                    if (q2, nst) not in seen:
                        seen.add((q2, nst)); qmap[nst] = q2; dq.append((q2, nst))
            for i in range(k):
                for s in range(profile[i]):
                    qm = 0
                    for q, st in seen:
                        if st[i] == s: qm |= 1 << q
                    if qm != supps[i][s]:
                        return ('fail', 'support_exact')
            return ('ok', seen)
        def dfs(trans):
            res = analyze(trans)
            if res[0] == 'ok': return trans, res[1]
            if res[0] == 'fail': return None
            key, al = res[1]
            for t in al:
                nt = dict(trans); nt[key] = t
                got = dfs(nt)
                if got is not None: return got
            return None
        got = dfs({})
        if got is not None:
            return True, {'layouts_checked': layouts, 'witness_layout': [list(supps[i]) for i in range(k)]}
    return False, {'layouts_checked': layouts, 'reason': 'exhausted'}

# ---------------------------------------------------------------------------
# Independent network behavior/support verification

def verify_network_realization(RS, network_json, expected_profile=None):
    """Replay a witness network against the original spec quotient; verify exact
    refinement map, availability masks, outputs, support exactness and local
    transition/guard obligations.  Returns (ok, info)."""
    try:
        N = network_from_json(network_json)
    except Exception as e:
        return False, {'error': 'bad_network_json:' + str(e)}
    k = N.sig.k; A = RS['A']; R = RS['R']
    if N.sig.A != A or k != RS['k']:
        return False, {'error': 'signature_mismatch'}
    profile = tuple(x.n for x in N.locals)
    if expected_profile is not None and profile != tuple(expected_profile):
        return False, {'error': 'profile_mismatch', 'profile': list(profile)}
    # Verify participant sets and declared owner convention (owners = min participant).
    for a in range(A):
        if set(N.sig.parts[a]) != set(RS['parts'][a]):
            return False, {'error': 'parts_mismatch', 'action': a}
        if N.sig.owners[a] != min(RS['parts'][a]):
            return False, {'error': 'owner_mismatch', 'action': a,
                           'expected': min(RS['parts'][a]), 'supplied': N.sig.owners[a]}
    # Product BFS over spec quotient Q and network reachable configs.
    Q = RS['quotient']; init_spec = RS['q0']; init_net = N.init()
    start = (init_spec, init_net)
    stack = deque([start]); seen = {start}; state_to_q = {init_net: init_spec}
    try:
        while stack:
            q, c = stack.popleft()
            lo = N.local_outputs(c); mask = N.enabled_mask(c)
            if (lo, mask) != Q.obs[q]:
                return False, {'error': 'observation_mismatch', 'config': list(c), 'q': q,
                               'net_obs': [list(lo), mask], 'spec_obs': Q.obs[q]}
            for a in range(A):
                q2 = Q.step[q][a]; c2 = N.step(c, a)
                if c2 in state_to_q and state_to_q[c2] != q2:
                    return False, {'error': 'nonfunctional_refinement', 'config': list(c2)}
                nxt = (q2, c2)
                if nxt not in seen:
                    seen.add(nxt); state_to_q[c2] = q2; stack.append(nxt)
    except Exception as e:
        return False, {'error': 'network_replay_exception:' + str(e)}
    reachable_configs = list(state_to_q.keys())
    # derive exact supports per component/local state
    supports = []
    for i in range(k):
        n = N.locals[i].n
        s_masks = [0] * n
        for c, q in state_to_q.items():
            s_masks[c[i]] |= 1 << q
        supports.append(s_masks)
    # check all local states satisfy support properties
    for i in range(k):
        for s, X in enumerate(supports[i]):
            if X == 0:
                return False, {'error': 'unreachable_local_state', 'component': i, 'state': s}
            if len({RS['outputs'][q][i] for q in range(R) if (X >> q) & 1}) != 1:
                return False, {'error': 'support_output_inconsistent', 'component': i, 'state': s}
            if _closure(RS, i, X) != X:
                return False, {'error': 'support_not_I_closed', 'component': i, 'state': s}
            # private action readiness constancy
            for a in range(A):
                if RS['parts'][a] == frozenset({i}):
                    en = sum((1 << q) for q in range(R) if _en(RS, q, a))
                    inter = X & en
                    if inter not in (0, X):
                        return False, {'error': 'private_readiness_mixed', 'component': i, 'state': s, 'action': a}
        # cover all residuals
        u = 0
        for X in supports[i]: u |= X
        if u != (1 << R) - 1:
            return False, {'error': 'support_not_covering', 'component': i}
    # verify local transitions exist for every support that contains mask1 residual
    for i in range(k):
        acts = N.sig.participating_actions(i)
        n = N.locals[i].n
        for s in range(n):
            X = supports[i][s]
            for a in acts:
                pos = acts.index(a)
                Y = _step_local(RS, i, X, a)
                target = N.locals[i].tables[pos][s]
                if Y:
                    if target < 0:
                        return False, {'error': 'missing_guard_transition', 'component': i, 'state': s, 'action': a}
                    if not ((Y & ~supports[i][target]) == 0):
                        return False, {'error': 'transition_target_support_violation', 'component': i, 'state': s, 'action': a}
                else:
                    # canonical guard undefined optional; if network defined, must still realize; allow
                    pass
    return True, {'profile': list(profile), 'reachable_configs': len(state_to_q),
                  'supports': [[[q for q in range(R) if (X >> q) & 1] for X in supports[i]] for i in range(k)],
                  'support_masks': supports,
                  'state_to_q': [[list(c), q] for c, q in sorted(state_to_q.items(), key=lambda z: z[0])]}

# ---------------------------------------------------------------------------
# Independent cover lower-bound certificate verification

def verify_cover_lower_bound(RS, comp, max_m, expected=None):
    C = independent_candidates(RS, comp)
    X0 = independent_initial_closure(RS, comp)
    allmask = (1 << RS['R']) - 1
    part_acts = [a for a in range(RS['A']) if comp in RS['parts'][a]]
    counts = {}; valids = {}; min_size = None; examples = {}
    for sz in range(1, max_m + 1):
        cnt = 0; val = 0; ex = None
        for idxs in combinations(range(len(C)), sz):
            cnt += 1
            supps = tuple(C[j] for j in idxs)
            u = 0
            for X in supps: u |= X
            if u != allmask: continue
            if not any((X & X0) == X0 for X in supps): continue
            ok = True
            for X in supps:
                for a in part_acts:
                    Y = _step_local(RS, comp, X, a)
                    if Y and not any((Y & ~Z) == 0 for Z in supps):
                        ok = False; break
                if not ok: break
            if ok:
                val += 1
                if ex is None: ex = list(supps)
        counts[str(sz)] = cnt; valids[str(sz)] = val
        if ex is not None: examples[str(sz)] = ex
        if val and min_size is None: min_size = sz
    out = {'component': comp, 'candidate_count': len(C), 'candidate_masks': C,
           'candidate_subsets': [[q for q in range(RS['R']) if (X >> q) & 1] for X in C],
           'initial_closure_mask': X0,
           'initial_closure': [q for q in range(RS['R']) if (X0 >> q) & 1],
           'families_checked_by_size': counts,
           'valid_families_by_size': valids, 'min_local_family_size': min_size,
           'example_family_masks_by_size': examples,
           'enumeration_digest': hashlib.sha256(json.dumps({'cands': list(C), 'init': X0, 'max_m': max_m},
                                                           separators=(',', ':')).encode()).hexdigest(),
           'note': 'Exhaustive distinct support subsets; any multiset family with <=sz states has a distinct-support subset whose local cover/initial/step-target conditions also hold, so min_local_family_size lower-bounds any local encoding.'}
    if expected is not None:
        if not isinstance(expected, dict):
            return False, {'error': 'cover_certificate_not_mapping'}
        extra = sorted(set(expected) - set(out))
        if extra:
            return False, {'error': 'cover_certificate_extra_field', 'fields': extra}
        for key in out:
            if key not in expected or expected.get(key) != out[key]:
                return False, {'error': 'cover_certificate_mismatch:' + key,
                               'recomputed': out[key], 'supplied': expected.get(key)}
    return True, out

def _valid_profile(profile, k):
    return (isinstance(profile, (tuple, list)) and len(profile) == k and
            all(isinstance(x, int) and not isinstance(x, bool) and x >= 1 for x in profile))

def verify_frontier_summary(RS, frontier_state_profiles, profile_witnesses, infeasible_profiles, cutoff_per_component=None, completeness_total_weight=None):
    """Verify a frontier package by independent down-set exhaustion: each frontier
    profile has a replayed witness; each listed infeasible profile is rejected;
    every other profile q <= f in the finite down-set of every frontier point f
    is independently classified feasible or infeasible.  Any feasible q != f
    with q <= f refutes minimality; missing down-set profiles are computed here
    rather than trusted from solver logs."""
    k = RS['k']
    if not isinstance(frontier_state_profiles, list) or not frontier_state_profiles:
        return False, {'error': 'empty_frontier'}
    details = {'witnesses': [], 'infeasible': [], 'downset_profiles_checked': 0}
    feasible_verified = set()
    for item in profile_witnesses:
        if not isinstance(item, dict) or 'profile' not in item or 'network' not in item:
            return False, {'error': 'malformed_witness_item'}
        prof = tuple(item['profile'])
        if not _valid_profile(prof, k):
            return False, {'error': 'invalid_witness_profile', 'profile': item.get('profile')}
        if prof in feasible_verified:
            continue
        ok, info = verify_network_realization(RS, item['network'], expected_profile=prof)
        if not ok:
            return False, {'error': 'witness_failed', 'profile': list(prof), 'detail': info}
        feasible_verified.add(prof)
        details['witnesses'].append({'profile': list(prof), 'reachable_configs': info['reachable_configs']})
    infeasible_verified = set()
    for item in infeasible_profiles:
        if not isinstance(item, dict) or 'profile' not in item:
            return False, {'error': 'malformed_infeasible_item'}
        prof = tuple(item['profile'])
        if not _valid_profile(prof, k):
            return False, {'error': 'invalid_infeasible_profile', 'profile': item.get('profile')}
        ok, info = independent_joint_feasible(RS, prof)
        if ok:
            return False, {'error': 'claimed_infeasible_but_feasible', 'profile': list(prof)}
        infeasible_verified.add(prof)
        details['infeasible'].append({'profile': list(prof), 'layouts_checked': info.get('layouts_checked')})
    frontier_set = set()
    for f in frontier_state_profiles:
        if not _valid_profile(f, k):
            return False, {'error': 'invalid_frontier_profile', 'profile': f}
        ft = tuple(f)
        if ft in frontier_set:
            return False, {'error': 'duplicate_frontier_profile', 'profile': f}
        frontier_set.add(ft)
        if ft not in feasible_verified:
            return False, {'error': 'frontier_not_witnessed', 'profile': f}
        if any(q != ft and all(a <= b for a, b in zip(q, ft)) for q in feasible_verified):
            return False, {'error': 'frontier_profile_dominated', 'profile': f}
        for q in product(*[range(1, ft[i] + 1) for i in range(k)]):
            q = tuple(q)
            if q == ft or q in feasible_verified or q in infeasible_verified:
                continue
            ok, info = independent_joint_feasible(RS, q)
            details['downset_profiles_checked'] += 1
            if ok:
                return False, {'error': 'frontier_profile_dominated', 'profile': f, 'dominating_profile': list(q)}
            infeasible_verified.add(q)
    if (cutoff_per_component is None) != (completeness_total_weight is None):
        return False, {'error': 'incomplete_completeness_parameters'}
    if cutoff_per_component is not None:
        B = cutoff_per_component; T = completeness_total_weight
        if not isinstance(B, int) or B < 1 or not isinstance(T, int) or T < k or T > k * B:
            return False, {'error': 'invalid_completeness_parameters'}
        derived_cutoff = 2 ** RS['R']
        if B != derived_cutoff:
            return False, {'error': 'cutoff_mismatch', 'expected': derived_cutoff, 'supplied': B}
        if any(max(ft) > B for ft in frontier_set):
            return False, {'error': 'frontier_exceeds_cutoff'}
        details.update({'completeness_verified': True, 'cutoff_per_component': B,
                        'completeness_total_weight': T, 'profiles_below_cutoff_checked': 0})
        for total in range(k, T + 1):
            for p in _weight_profiles_cutoff(k, total, B):
                p = tuple(p)
                if any(all(f[i] <= p[i] for i in range(k)) for f in frontier_set):
                    continue
                if total == T:
                    return False, {'error': 'termination_layer_uncovered', 'profile': list(p)}
                if p in feasible_verified:
                    return False, {'error': 'feasible_profile_not_dominated', 'profile': list(p)}
                if p in infeasible_verified:
                    continue
                ok, info = independent_joint_feasible(RS, p)
                details['profiles_below_cutoff_checked'] += 1
                if ok:
                    return False, {'error': 'frontier_incomplete', 'profile': list(p)}
                infeasible_verified.add(p)
    return True, details

def _weight_profiles_cutoff(k, total, B):
    if k == 1:
        if 1 <= total <= B:
            yield (total,)
        return
    for x in range(1, min(B, total - (k - 1)) + 1):
        for rest in _weight_profiles_cutoff(k - 1, total - x, B):
            yield (x,) + rest
