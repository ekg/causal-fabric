"""Round-33 exact theory of projection information loss for finite causal realizations.

Three layers for each residual q:
  E_q       = exact conditioned fiber of reachable local-state tuples at q
  proj_i E_q= individual local residual support (coordinate projection)
  box(E_q)  = join closure {s : all coordinates appear in E_q} = product of projections
For relation levels r=1..k define r-wise join closure:
  J_r(E_q) = {s : for every r-subset I of coordinates, s_I occurs in proj_I(E_q)}.
"""
from __future__ import annotations
from itertools import product, combinations
from fractions import Fraction
import hashlib, json, random
from experiments.round26_round28.core import Signature, LocalChoice, Network, network_to_json
from experiments.round26_round29.core import from_availability_spec
from experiments.round26_round30 import verifier as v30
from experiments.round26_round32.counterexample import RHO, PARTS as R32_PARTS, MASKS as R32_MASKS, OUTPUTS as R32_OUTPUTS, STEP as R32_STEP

def all_tuples(sizes):
    return product(*[range(n) for n in sizes])

def projection_set(E, inds):
    return {tuple(s[i] for i in inds) for s in E}

def box_closure(E, sizes):
    k = len(sizes)
    projs = [projection_set(E, (i,)) for i in range(k)]
    return {s for s in all_tuples(sizes) if all((s[i],) in projs[i] for i in range(k))}

def r_closure(E, sizes, r):
    k = len(sizes)
    if r < 1 or r > k:
        raise ValueError('r out of range')
    inds_list = list(combinations(range(k), r))
    projs = {I: projection_set(E, I) for I in inds_list}
    return {s for s in all_tuples(sizes)
            if all(tuple(s[i] for i in I) in projs[I] for I in inds_list)}

def minimal_star_size(E, s):
    """Minimum number of tuples from E whose matching coordinates cover all k coords of s."""
    k = len(s)
    covering = []
    for t in E:
        mask = 0
        for i in range(k):
            if t[i] == s[i]:
                mask |= 1 << i
        covering.append(mask)
    full = (1 << k) - 1
    for r in range(1, k + 1):
        for comb in combinations(range(len(covering)), r):
            m = 0
            for j in comb:
                m |= covering[j]
            if m == full:
                return r
    return None

def analyze_fiber(E, sizes):
    k = len(sizes)
    levels = {}
    for r in range(1, k + 1):
        J = r_closure(E, sizes, r)
        loss = sorted(J - E)
        levels[str(r)] = {
            'closure_size': len(J), 'loss_count': len(loss),
            'loss_tuples': [list(s) for s in loss], 'decomposable': len(loss) == 0,
        }
    J1 = r_closure(E, sizes, 1)
    losses = sorted(J1 - E)
    witnesses = []
    for s in losses:
        w = {}
        for i in range(k):
            w[str(i)] = list(next(t for t in sorted(E) if t[i] == s[i]))
        witnesses.append({'tuple': list(s), 'star_witness_by_coordinate': w,
                          'minimal_star_size': minimal_star_size(E, s)})
    corners = []
    if k == 2:
        for a, b in losses:
            bs = sorted({t[1] for t in E if t[0] == a})
            as_ = sorted({t[0] for t in E if t[1] == b})
            for bp in bs:
                for ap in as_:
                    corners.append({'missing': [a, b], 'edge_match_left': [a, bp],
                                    'edge_match_right': [ap, b]})
    loss_count = len(losses)
    box_size = len(J1)
    return {'E_size': len(E), 'box_size': box_size, 'loss_count': loss_count,
            'loss_ratio_of_box': None if box_size == 0 else str(Fraction(loss_count, box_size)),
            'lossless': loss_count == 0,
            'projections': {str(i): sorted([x[0] for x in projection_set(E, (i,))]) for i in range(k)},
            'box': [list(s) for s in sorted(J1)], 'loss_tuples': [list(s) for s in losses],
            'witnesses': witnesses, 'corners': corners, 'levels': levels}

def analyze_instance(sizes, fibers):
    """fibers: dict residual -> iterable of state tuples."""
    norm = {int(q): {tuple(int(x) for x in s) for s in E} for q, E in fibers.items()}
    per = {str(q): analyze_fiber(E, sizes) for q, E in sorted(norm.items())}
    total_loss = sum(v['loss_count'] for v in per.values())
    all_lossless = all(v['lossless'] for v in per.values())
    worst = max([v['loss_count'] for v in per.values()] or [0])
    # all residual fibers r-decomposable?
    max_level = max((int(r) for q in per.values() for r, v in q['levels'].items() if v['decomposable']), default=0)
    return {'k': len(sizes), 'sizes': list(sizes), 'residual_count': len(norm),
            'all_lossless_level1': bool(all_lossless), 'total_loss_count': total_loss,
            'worst_fiber_loss': worst, 'per_residual': per,
            'decomposable_level_all_fibers': max((r for r in range(1, len(sizes)+1) if all(v['levels'][str(r)]['decomposable'] for v in per.values())), default=0),
            'note': 'Level-1 lossless iff every residual fiber E_q equals its Cartesian box/product closure; level r iff every r-wise projection condition holds.'}

# ---------------- concrete instances ----------------
def round32_counterexample_instance():
    fibers = {q: set() for q in range(7)}
    for i, j in product(range(3), repeat=2):
        fibers[RHO[i][j]].add((i, j))
    return (3, 3), fibers

def diagonal_instance(m):
    """k=2, R=1 realization with m local states per component, diagonal reachable relation."""
    return (m, m), {0: {(i, i) for i in range(m)}}

def parity_instance(k):
    sizes = (2,) * k
    E = {s for s in all_tuples(sizes) if sum(s) % 2 == 0}
    return sizes, {0: E}

def is_box_fiber(E, sizes):
    return box_closure(E, sizes) == E

def k2_corner_criterion(E):
    """Return True iff E is lossless; corner witness is (a,b') and (a',b) in E with (a,b) not."""
    sizes = (max((s[0] for s in E), default=-1)+1, max((s[1] for s in E), default=-1)+1)
    if not E: return True
    box = box_closure(E, sizes)
    return box == E

def exhaustive_bipartite_checks():
    rows = []
    for m0, m1 in [(2, 2), (2, 3), (3, 3)]:
        domain = list(product(range(m0), range(m1)))
        total = 1 << len(domain)
        boxes = 0; corners_ok = 0; failures = []
        for mask in range(total):
            E = {domain[i] for i in range(len(domain)) if (mask >> i) & 1}
            isbox = is_box_fiber(E, (m0, m1))
            boxes += int(isbox)
            # corner criterion: no a,b in projections with (a,b) not in E
            if E:
                proj0 = {a for a, b in E}; proj1 = {b for a, b in E}
                corner = any((a, b) not in E for a in proj0 for b in proj1)
                no_corner = not corner
            else:
                no_corner = True
            corners_ok += int(no_corner == isbox)
            if no_corner != isbox and len(failures) < 3:
                failures.append(sorted(E))
        rows.append({'sizes': [m0, m1], 'relations': total, 'boxes': boxes,
                     'nonboxes': total - boxes, 'corner_criterion_agreements': corners_ok,
                     'ok': corners_ok == total and not failures})
    return {'ok': all(r['ok'] for r in rows), 'rows': rows}

def exhaustive_k3_hierarchy():
    sizes = (2, 2, 2)
    domain = list(product(range(2), repeat=3))
    total = 1 << len(domain)
    counts = {'r1_decomp': 0, 'r2_decomp': 0, 'r1_loss_total': 0, 'r2_loss_total': 0}
    nesting_ok = True; parity = None
    for mask in range(total):
        E = {domain[i] for i in range(len(domain)) if (mask >> i) & 1}
        J1 = r_closure(E, sizes, 1); J2 = r_closure(E, sizes, 2); J3 = r_closure(E, sizes, 3)
        if not (E <= J2 <= J1): nesting_ok = False
        if J3 != E: nesting_ok = False
        counts['r1_decomp'] += int(J1 == E); counts['r2_decomp'] += int(J2 == E)
        counts['r1_loss_total'] += len(J1 - E); counts['r2_loss_total'] += len(J2 - E)
        if E == {s for s in domain if sum(s) % 2 == 0}:
            parity = {'E_size': len(E), 'J1_size': len(J1), 'J2_size': len(J2),
                      'J1_loss': len(J1-E), 'J2_loss': len(J2-E),
                      'r1_decomp': J1 == E, 'r2_decomp': J2 == E}
    return {'ok': bool(nesting_ok and parity is not None and not parity['r1_decomp'] and not parity['r2_decomp']),
            'relations': total, 'counts': counts, 'nesting_ok': bool(nesting_ok),
            'parity_relation': parity}

def parity_hierarchy_samples(kmax=6):
    rows = []
    ok = True
    for k in range(2, kmax + 1):
        sizes, fibers = parity_instance(k); E = fibers[0]
        levels = {}
        for r in range(1, k + 1):
            J = r_closure(E, sizes, r); loss = len(J - E)
            levels[str(r)] = {'loss_count': loss, 'decomposable': loss == 0}
            if r < k and (loss == 0 or len(J) != 2 ** k): ok = False
            if r == k and loss != 0: ok = False
        rows.append({'k': k, 'E_size': len(E), 'levels': levels})
    return {'ok': bool(ok), 'rows': rows,
            'note': 'Even-parity relation: every r<k projection is full cube, so r-closure is full 2^k and loss=2^(k-1); only r=k is exact.'}

def relabel_instance(sizes, fibers, perms):
    k = len(sizes)
    def inv_map(perm):
        inv = {v: i for i, v in enumerate(perm)}
        return inv
    invs = [inv_map(p) for p in perms]
    out = {}
    for q, E in fibers.items():
        out[q] = {tuple(perms[i][s[i]] for i in range(k)) for s in E}
    return sizes, out

def invariant_checks():
    sizes, fibers = round32_counterexample_instance()
    base = analyze_instance(sizes, fibers)
    perms = [(1, 2, 0), (2, 0, 1)]
    _, rf = relabel_instance(sizes, fibers, perms)
    rel = analyze_instance(sizes, rf)
    keys = ('all_lossless_level1', 'total_loss_count', 'worst_fiber_loss')
    ok = all(base[k] == rel[k] for k in keys)
    # compare per-residual loss counts, all level closure sizes/losses, and minimal star sizes
    def sig(a):
        return sorted((v['loss_count'], tuple((v['levels'][r]['closure_size'], v['levels'][r]['loss_count']) for r in sorted(v['levels'], key=int)),
                       tuple(w['minimal_star_size'] for w in v['witnesses'])) for v in a['per_residual'].values())
    ok = ok and sig(base) == sig(rel)
    return {'ok': bool(ok), 'base': {k: base[k] for k in keys},
            'relabeled': {k: rel[k] for k in keys}, 'perms': [list(p) for p in perms],
            'level_and_star_signature_invariance': bool(sig(base)==sig(rel))}

# ---------------- availability realization / memory ----------------
def replicated_network(RS):
    """Replicated residual realization: every local state is a residual q.
    All fibers are singletons {(q,...,q)}, hence projection-lossless, and it
    realizes any finite availability spec with profile (R,...,R)."""
    from experiments.round26_round28.core import Signature, LocalChoice, Network
    k = RS.k; R = RS.R
    sig = Signature(k, tuple(min(p) for p in RS.parts), tuple(RS.parts))
    locals_ = []
    for i in range(k):
        outs = tuple(RS.outputs[q][i] for q in range(R))
        acts = sig.participating_actions(i)
        tabs = []
        for a in acts:
            row = []
            for q in range(R):
                row.append(RS.step[q][a] if RS.en(q, a) else -1)
            tabs.append(tuple(row))
        locals_.append(LocalChoice(R, outs, tuple(tabs)))
    return Network(sig, tuple(locals_))

def relation_from_network_verify(RS, N, expected_profile):
    vr = v30.residual_from_spec(RS.orig, RS.parts)
    ok, info = v30.verify_network_realization(vr, network_to_json(N), expected_profile=list(expected_profile))
    if not ok:
        return False, None, info
    fibers = {q: set() for q in range(RS.R)}
    for st, q in info.get('state_to_q', []):
        fibers[int(q)].add(tuple(int(x) for x in st))
    return True, analyze_instance(tuple(expected_profile), fibers), info

def diagonal_network(m):
    sig = Signature(2, (0,), (frozenset({0, 1}),))
    row = tuple((i + 1) % m for i in range(m))
    l0 = LocalChoice(m, (0,) * m, (row,))
    l1 = LocalChoice(m, (0,) * m, (row,))
    return Network(sig, (l0, l1))

def diagonal_family_check(ms=(2, 3, 4, 5, 6)):
    from experiments.round26_round28.core import spec_from_model
    S = spec_from_model(1, 1, 0, [[0]], [((0, 0), 1)])
    RS = from_availability_spec(2, (frozenset({0, 1}),), S)
    rows = []
    for m in ms:
        N = diagonal_network(m)
        ok, info = v30.verify_network_realization(v30.residual_from_spec(RS.orig, RS.parts),
                                                  network_to_json(N), expected_profile=[m, m])
        E = {(i, i) for i in range(m)}
        sizes = (m, m)
        box = box_closure(E, sizes)
        rows.append({'m': m, 'network_verified': bool(ok), 'E_size': len(E),
                     'box_size': len(box), 'loss_count': len(box - E),
                     'loss_formula_m2_minus_m': m*m - m,
                     'ok': bool(ok and len(box - E) == m*m - m)})
    return {'ok': all(r['ok'] for r in rows), 'rows': rows,
            'note': 'Infinite diagonal realization family with R=1: loss=m^2-m unbounded; profile (m,m) is nonminimal (constant spec has lossless profile (1,1)); relation-level scaling, not minimal-profile tightness.'}

def memory_examples():
    # Negative scope test: replicated construction requires every action's participant set = all components.
    from experiments.round26_round28.core import spec_from_model, network_to_json
    from experiments.round26_round29.core import from_availability_spec
    Sneg = spec_from_model(2, 2, 0, [[1, 1], [1, 1]], [((0, 0), 3), ((0, 0), 0)])
    RSneg = from_availability_spec(2, (frozenset({0}), frozenset({1})), Sneg)
    okneg, infoneg = v30.verify_network_realization(
        v30.residual_from_spec(RSneg.orig, RSneg.parts),
        network_to_json(replicated_network(RSneg)), expected_profile=[RSneg.R] * RSneg.k)
    # Round32 counterexample: correlated minimal profile (3,3) has loss 1; replicated (7,7) lossless.
    from experiments.round26_round32.counterexample import counterexample_spec, counterexample_network
    RS = counterexample_spec()
    sizes, fibers = round32_counterexample_instance()
    a = analyze_instance(sizes, fibers)
    Nrep = replicated_network(RS)
    okrep, arep, info = relation_from_network_verify(RS, Nrep, [RS.R] * RS.k)
    Nce = counterexample_network()
    okce, ace, infoce = relation_from_network_verify(RS, Nce, [3, 3])
    # chain spec replicated (R,R) lossless
    from experiments.round26_round30.core import chain_spec
    RS2 = chain_spec(2, 3); N2 = replicated_network(RS2)
    ok2, a2, _ = relation_from_network_verify(RS2, N2, [RS2.R] * RS2.k)
    return {'ok': bool(a['total_loss_count'] == 1 and not a['all_lossless_level1'] and
                        okrep and arep['all_lossless_level1'] and okce and not ace['all_lossless_level1'] and ok2 and a2['all_lossless_level1'] and not okneg),
            'scope_negative_private_action_fails': bool(not okneg),
            'scope_negative_error': infoneg.get('error'),
            'counterexample_profile_3_3': {'verified': bool(okce), 'total_loss_count': a['total_loss_count'],
                                           'all_lossless_level1': a['all_lossless_level1']},
            'replicated_counterexample_profile_7_7': {'verified': bool(okrep),
                                                       'total_loss_count': arep['total_loss_count'],
                                                       'all_lossless_level1': arep['all_lossless_level1']},
            'replicated_chain_L3_profile_R_R': {'verified': bool(ok2), 'all_lossless_level1': a2['all_lossless_level1']},
            'additional_memory_upper_bound_states_per_component': RS.R - 3,
            'note': 'Scope: for finite availability specs whose every action has the full component set as participants and disabled actions stutter, the replicated residual realization (R states/component) realizes Q and is projection-lossless (counterexample spec verified); it gives profile (7,7) vs correlated (3,3), upper bound of 4 extra states/component. It fails for specs with private/proper-subset-participant actions (negative test recorded); general spec memory remains open.'}
