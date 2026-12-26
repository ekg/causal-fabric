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
    decomposable_level = min((int(r) for r, v in levels.items() if v['decomposable']), default=k)
    return {'E_size': len(E), 'box_size': box_size, 'loss_count': loss_count,
            'decomposable_level': decomposable_level,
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


def r_loss_witnesses(E, sizes, r):
    """Exact finite r-obstruction certificate: for every s in J_r \ E, list
    one witness tuple per r-projecting coordinate subset I."""
    E = {tuple(s) for s in E}
    J = r_closure(E, sizes, r)
    out = []
    for s in sorted(J - E):
        inds = list(combinations(range(len(sizes)), r))
        by_I = {}
        complete = True
        for I in inds:
            target = tuple(s[i] for i in I)
            wit = next((tuple(t) for t in sorted(E) if tuple(t[i] for i in I) == target), None)
            if wit is None:
                complete = False; break
            by_I[','.join(map(str, I))] = list(wit)
        if complete:
            out.append({'tuple': list(s), 'r': r, 'witnesses_by_projection': by_I})
    return out

def intermediate_obstruction_certificate():
    rows = []
    # certified k=2 counterexample: all r-levels and obstruction witnesses
    sizes, fibers = round32_counterexample_instance(); ana = analyze_instance(sizes, fibers)
    for q, E in sorted(fibers.items()):
        for r in range(1, len(sizes)+1):
            w = r_loss_witnesses(E, sizes, r)
            if w:
                rows.append({'instance': 'round32_counterexample', 'q': str(q), 'r': r,
                             'loss_count': len(w), 'witnesses': w})
    # parity k=3 and k=4: all r<k obstructions
    for k in (3, 4):
        sizes, fibers = parity_instance(k); E = fibers[0]
        for r in range(1, k):
            w = r_loss_witnesses(E, sizes, r)
            rows.append({'instance': f'parity_k{k}', 'q': '0', 'r': r,
                         'loss_count': len(w), 'witness_count': len(w),
                         'decomposable_level': analyze_fiber(E, sizes)['decomposable_level'],
                         'sample_witness': w[0] if w else None})
    return {'rows': rows, 'ok': bool(rows)}

def ceil_log2(n):
    b = 0; x = 1
    while x < n:
        x <<= 1; b += 1
    return b

def local_cost_accounting(RS, profile):
    """Declared separate memory cost vector.
    Conventions:
      state_count_i = profile[i]
      state_bits_i = ceil(log2(state_count_i)) bits to encode a local state
      table_entries_i = state_count_i * d_i (one next-state/disabled entry per participating action/state)
      table_bits_i = table_entries_i * ceil(log2(state_count_i+1)) (target code includes disabled code)
      output_bits_per_step = sum_i ceil(log2(max(2, distinct outputs of comp i)))
      external_interface_bits_per_step = ceil(log2(A+1)) action command + output_bits
      synchronization_bits = 0 (endogenous local action order; no clock/global sync field)
    """
    k = RS.k; A = RS.A; per = []
    out_bits = 0
    for i in range(k):
        n = int(profile[i]); d = len([a for a in range(A) if i in RS.parts[a]])
        vals = {RS.outputs[q][i] for q in range(RS.R)}
        ob = ceil_log2(max(2, len(vals)))
        out_bits += ob
        per.append({'component': i, 'state_count': n, 'state_bits': ceil_log2(max(1,n)),
                    'participating_actions': d, 'table_entries': n * d,
                    'table_entry_code_bits': ceil_log2(n + 1),
                    'table_bits': n * d * ceil_log2(n + 1),
                    'output_bits_per_step': ob})
    totals = {'state_count': sum(x['state_count'] for x in per),
              'state_bits': sum(x['state_bits'] for x in per),
              'table_entries': sum(x['table_entries'] for x in per),
              'table_bits': sum(x['table_bits'] for x in per),
              'output_bits_per_step': out_bits,
              'external_interface_bits_per_step': ceil_log2(A + 1) + out_bits,
              'internal_channel_bits_per_step': 0,
              'synchronization_clock_bits': 0}
    return {'profile': [int(x) for x in profile], 'per_component': per, 'totals': totals,
            'conventions': {'state_bits': 'ceil(log2(state_count))',
                            'table_entries': 'sum_i n_i * participating_actions_i',
                            'table_bits': 'sum_i table_entries_i * ceil(log2(n_i+1)) including disabled code',
                            'output_bits_per_step': 'sum_i ceil(log2(max(2, distinct output values_i)))',
                            'external_interface_bits_per_step': 'ceil(log2(A+1)) action command + output bits',
                            'internal_channel_bits_per_step': '0 for all-shared replicated/all-shared specs; hidden channels not free generally and are declared 0 here only for this accounting convention',
                            'synchronization_clock_bits': '0: time remains endogenous local action order; no primitive clock/global tick'}}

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
    cost_corr = local_cost_accounting(RS, (3,3))
    cost_rep = local_cost_accounting(RS, (RS.R, RS.R))
    delta = {k: cost_rep['totals'][k] - cost_corr['totals'][k] for k in cost_corr['totals']}
    per_comp_delta = []
    for x, y in zip(cost_corr['per_component'], cost_rep['per_component']):
        per_comp_delta.append({k: y[k] - x[k] for k in ('state_count','state_bits','table_entries','table_bits','output_bits_per_step')})
    return {'ok': bool(a['total_loss_count'] == 1 and not a['all_lossless_level1'] and
                        okrep and arep['all_lossless_level1'] and okce and not ace['all_lossless_level1'] and ok2 and a2['all_lossless_level1'] and not okneg and
                        cost_corr['totals']['state_count']==6 and cost_rep['totals']['state_count']==14 and
                        delta['state_count']==8 and delta['state_bits']==2 and delta['table_entries']==56 and delta['table_bits']==210),
            'cost_accounting': {'correlated_3_3': cost_corr, 'replicated_7_7': cost_rep,
                                'delta_replicated_minus_correlated': delta,
                                'per_component_delta': per_comp_delta},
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

def profile_budget_analysis(max_profile=3):
    """Exact profile-budget correlation-independence criterion check on the
    certified counterexample: enumerate every profile <= max_profile and every
    feasible local-layout pair, computing loss for each realizing witness."""
    from experiments.round26_round30.core import build_context, local_family_options, joint_profile_feasible
    from experiments.round26_round32.counterexample import counterexample_spec
    RS = counterexample_spec(); vr = v30.residual_from_spec(RS.orig, RS.parts)
    feasible = []
    for p in product(range(1, max_profile+1), repeat=RS.k):
        base = build_context(RS)
        opts = [local_family_options(base, i, p[i], distinct_only=True) for i in range(RS.k)]
        layout_feasible = []
        for idx in product(*[range(len(o)) for o in opts]):
            ctx = build_context(RS)
            for i in range(RS.k):
                ctx._options[("opt", i, p[i], True)] = [opts[i][idx[i]]]
            j = joint_profile_feasible(ctx, tuple(p), distinct_only=True)
            if not j.get('feasible'):
                continue
            w = j['witness']
            ok, info = v30.verify_network_realization(vr, w['network'], expected_profile=list(p))
            if not ok:
                continue
            fibers = {q: set() for q in range(RS.R)}
            for st, q in info.get('state_to_q', []):
                fibers[int(q)].add(tuple(int(x) for x in st))
            ana = analyze_instance(tuple(p), fibers)
            layout_feasible.append({'layout_indices': list(idx), 'loss_count': ana['total_loss_count'],
                                    'lossless': ana['all_lossless_level1'], 'verified': True})
        if layout_feasible:
            feasible.append({'profile': list(p), 'feasible_layout_count': len(layout_feasible),
                             'lossless_layout_count': sum(1 for x in layout_feasible if x['lossless']),
                             'layouts': layout_feasible})
    any_feasible = bool(feasible)
    any_lossless = any(x['lossless_layout_count'] > 0 for x in feasible)
    forced = bool(any_feasible and not any_lossless)
    return {'ok': bool(forced and len(feasible) == 1 and feasible[0]['profile'] == [3,3]
                       and feasible[0]['feasible_layout_count'] == 1
                       and feasible[0]['lossless_layout_count'] == 0
                       and feasible[0]['layouts'][0]['loss_count'] == 1),
            'max_profile': max_profile, 'profiles_enumerated': (max_profile**2),
            'feasible': feasible,
            'correlation_forced_by_this_profile_budget': forced,
            'lower_bound_consequence': 'For the certified counterexample, every profile with both components <=3 is infeasible or lossy; a lossless realization therefore requires at least one component with >=4 local states. Replicated (7,7) gives upper bound 7 per component.',
            'criterion': 'For a finite declared profile budget P, correlations are forced iff at least one realization exists in P and every feasible layout/witness in P has some non-box fiber (loss>0). This is an exact finite decision criterion given exhaustive layout enumeration; the certificate lists all feasible profiles/layouts and loss counts.'}

def causal_parity_family_check(ks=(3,4,5)):
    """Explicit finite causal network family realizing the even-parity fiber:
    local states 0/1 per component; actions toggle component 0 and one other
    coordinate; all actions shared. Q has R=1 constant observation; reachable
    relation is even parity, box is full cube, loss=2^(k-1). Nonminimal profile
    (constant Q admits lossless (1,...,1)), so this is an infinite family of
    causal realizations with unbounded projection loss, not a frontier lower bound."""
    from experiments.round26_round28.core import spec_from_model, Signature, LocalChoice, Network, network_to_json
    rows = []
    for k in ks:
        A = k - 1
        parts = tuple(frozenset(range(k)) for _ in range(A))
        mask = (1 << A) - 1
        S = spec_from_model(A, 1, 0, [[0] * A], [((0,) * k, mask)])
        RS = from_availability_spec(k, parts, S)
        sig = Signature(k, tuple(0 for _ in range(A)), parts)
        locals_ = []
        for i in range(k):
            outs = (0, 0)
            acts = sig.participating_actions(i)
            tabs = []
            for a in acts:
                idx = a + 1  # action a toggles comp 0 and comp idx
                row = []
                for s in (0, 1):
                    if i == 0 or i == idx:
                        row.append(1 - s)
                    else:
                        row.append(s)
                tabs.append(tuple(row))
            locals_.append(LocalChoice(2, outs, tuple(tabs)))
        N = Network(sig, tuple(locals_))
        vr = v30.residual_from_spec(RS.orig, RS.parts)
        oknet, info = v30.verify_network_realization(vr, network_to_json(N), expected_profile=[2]*k)
        fibers = {q: set() for q in range(RS.R)}
        if oknet:
            for st, q in info.get('state_to_q', []):
                fibers[int(q)].add(tuple(int(x) for x in st))
        E = fibers.get(0, set())
        box = box_closure(E, (2,)*k)
        rows.append({'k': k, 'action_count': A, 'network_verified': bool(oknet),
                     'E_size': len(E), 'box_size': len(box), 'loss_count': len(box - E),
                     'formula_2_pow_k_minus_1': 1 << (k-1),
                     'ok': bool(oknet and len(E) == (1 << (k-1)) and len(box) == (1 << k) and len(box-E) == (1 << (k-1)))})
    return {'ok': all(r['ok'] for r in rows), 'rows': rows,
            'note': 'Finite causal networks realize parity fiber E_k with local states 2 each and loss 2^(k-1); profile is nonminimal for constant Q, so scope is causal realization loss, not budget-forced correlation.'}
