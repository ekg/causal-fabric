"""Round-31 exact refinements: k=2 guard-correlation criterion, search-space
complexity classification, cutoff/pruning measurements, and the boundary
between canonical view-set replacement and same-budget congruent quotienting.

All arithmetic is exact finite integer/bitmask; Round-30 core/verifier and
Round-28 exhaustive synthesis are imported as preserved baselines.
"""
from __future__ import annotations
from itertools import product, combinations
from math import comb
from experiments.round26_round28.core import (
    Spec, Signature, LocalChoice, Network, spec_from_model, spec_quotient,
    network_to_json, product_behavior_check, refinement_criterion_check,
)
from experiments.round26_round29.core import (
    from_availability_spec, compute_local_sets, step_local,
)
from experiments.round26_round28.exhaustive import exhaustive_feasible_profiles
from experiments.round26_round30.core import (
    build_context, local_family_options, joint_profile_feasible,
    unrestricted_pareto, step_local_mask, candidate_supports_mask,
    chain_spec, seed51_spec, seed8_spec, pure_guard_three_residual_spec,
)
from experiments.round26_round30 import verifier as v30

# Part of general-purpose helpers


def marginal_minima(ctx):
    k = ctx.RS.k
    ms = []
    opts = []
    for i in range(k):
        found = None
        for n in range(1, (1 << ctx.RS.R) + 1):
            o = local_family_options(ctx, i, n, distinct_only=True)
            if o:
                found = n
                opts.append(o)
                ms.append(n)
                break
        if found is None:
            return None, None
    return tuple(ms), opts


def gc_pair(ctx, F0, F1):
    """Guard correlation on ALL support intersections for k=2:
    for every action and X in F0, Y in F1, mask_a must be constant on X∩Y
    and equal to ready_0(X,a) AND ready_1(Y,a)."""
    if ctx.RS.k != 2:
        raise ValueError('gc_pair requires k=2')
    en = ctx.en_masks
    for a in range(ctx.RS.A):
        shared = (0 in ctx.RS.parts[a] and 1 in ctx.RS.parts[a])
        if not shared:
            continue
        for X in F0:
            rx = bool(X & en[a])
            for Y in F1:
                ry = bool(Y & en[a])
                inter = X & Y
                if not inter:
                    continue
                want = bool(rx and ry)
                for q in range(ctx.RS.R):
                    if (inter >> q) & 1 and bool(ctx.RS.en(q, a)) != want:
                        return False
    return True


def gc_exists(ctx, ms=None, opts=None):
    if ms is None:
        ms, opts = marginal_minima(ctx)
        if ms is None:
            return {'ok': False, 'reason': 'marginal_infeasible', 'm': None,
                    'pair_count': 0, 'gc_pairs': 0, 'families': None}
    pair_count = len(opts[0]) * len(opts[1])
    gc_pairs = 0
    first = None
    for (_, F0) in opts[0]:
        for (_, F1) in opts[1]:
            if gc_pair(ctx, F0, F1):
                gc_pairs += 1
                if first is None:
                    first = (F0, F1)
    return {'ok': True, 'm': list(ms), 'pair_count': pair_count,
            'gc_pairs': gc_pairs, 'families': first}


def canonical_product_network(ctx, F0, F1):
    """Build the k=2 product network from local support families F0,F1 with
    canonical guards and arbitrary admissible targets (first support containing
    Step_i(X,a)). State 0 is the family's initial support from
    local_family_options ordering."""
    RS = ctx.RS
    assert RS.k == 2
    sig = Signature(2, tuple(min(p) for p in RS.parts), RS.parts)
    locals_ = []
    for i, supps in enumerate((F0, F1)):
        n = len(supps)
        outs = []
        for X in supps:
            q = next(q for q in range(RS.R) if (X >> q) & 1)
            outs.append(RS.outputs[q][i])
        acts = sig.participating_actions(i)
        tabs = []
        for a in acts:
            row = []
            for X in supps:
                Y = step_local_mask(RS, i, X, a)
                if not Y:
                    row.append(-1)
                else:
                    row.append(next(t for t, Z in enumerate(supps) if (Y & ~Z) == 0))
            tabs.append(tuple(row))
        locals_.append(LocalChoice(n, tuple(outs), tuple(tabs)))
    return Network(sig, tuple(locals_))


def verify_product_from_families(ctx, F0, F1, expected_profile=None):
    N = canonical_product_network(ctx, F0, F1)
    vrs = v30.residual_from_spec(ctx.RS.orig, ctx.RS.parts)
    ok, info = v30.verify_network_realization(vrs, network_to_json(N), expected_profile=expected_profile)
    return ok, info, N


def m1_constant_mask_corollary(ctx):
    """For k=2 (and recorded for general finite k), if all m_i=1 then a
    singleton support is R, so joint (1,...,1) succeeds iff every mask is
    constant on R."""
    RS = ctx.RS
    ms, opts = marginal_minima(ctx)
    if ms is None or any(m != 1 for m in ms):
        return None
    joint = joint_profile_feasible(ctx, ms, distinct_only=True).get('feasible', False)
    masks_constant = all(len({RS.en(q, a) for q in range(RS.R)}) == 1 for a in range(RS.A))
    return {'m': list(ms), 'joint': bool(joint), 'masks_constant': bool(masks_constant),
            'ok': bool(joint == masks_constant)}


# ---------------------------------------------------------------------------
# Complexity bounds and adversarial tight search-space construction

def all_candidate_spec(R):
    """Construct a minimal residual quotient of size R in which BOTH components
    have every nonempty subset of residuals as a candidate support.
    Uses A = ceil(log2(R+1)) all-shared actions, masks 1..R (unique nonzero
    patterns), constant outputs, and cyclic enabled transitions making all R
    residuals reachable.  Therefore candidate count = 2^R - 1 exactly."""
    assert R >= 2
    A = max(1, (R + 1).bit_length() if (R + 1) & R else R.bit_length())
    # ensure 2^A - 1 >= R
    while (1 << A) - 1 < R:
        A += 1
    parts = tuple(frozenset({0, 1}) for _ in range(A))
    masks = list(range(1, R + 1))
    step = []
    for q in range(R):
        row = []
        for a in range(A):
            if (masks[q] >> a) & 1:
                row.append((q + 1) % R)
            else:
                row.append(q)
        step.append(tuple(row))
    obs = [((0, 0), masks[q]) for q in range(R)]
    S = spec_from_model(A, R, 0, step, obs)
    return from_availability_spec(2, parts, S)


def complexity_upper_bounds(ctx, profile):
    """Exact worst-case deterministic search-space bounds for a fixed profile.
    These are counts of enumerated objects, not a polynomial-time claim."""
    RS = ctx.RS
    k = RS.k
    B = 1 << RS.R
    C = [len(ctx.cands[i]) for i in range(k)]
    fam_multiset = []
    fam_distinct = []
    target_choices = []
    for i in range(k):
        n = int(profile[i])
        fam_multiset.append(comb(C[i] + n - 1, n))
        fam_distinct.append(comb(C[i], n) if n <= C[i] else 0)
        ai = len([a for a in range(RS.A) if i in RS.parts[a]])
        target_choices.append(C[i] ** (n * ai))
    layouts_multiset = 1
    layouts_distinct = 1
    tchoices = 1
    for v in fam_multiset:
        layouts_multiset *= v
    for v in fam_distinct:
        layouts_distinct *= v
    for v in target_choices:
        tchoices *= v
    reachable_pairs_bound = RS.R
    for n in profile:
        reachable_pairs_bound *= int(n)
    return {
        'R': RS.R, 'k': k, 'A': RS.A, 'cutoff_per_component': B,
        'candidate_counts': C,
        'candidate_count_bound': B - 1,
        'candidate_bound_tight': all(c == B - 1 for c in C),
        'profile_space_bound': B ** k,
        'local_family_multiset_bounds': fam_multiset,
        'local_family_distinct_bounds': fam_distinct,
        'layout_multiset_bound': layouts_multiset,
        'layout_distinct_bound': layouts_distinct,
        'target_choice_bound': tchoices,
        'reachable_pair_bound': reachable_pairs_bound,
        'analysis_step_bound': RS.R * RS.A * k * (reachable_pairs_bound + 1),
    }


def complexity_measurements():
    specs = [
        ('chain_L2_k2', chain_spec(2, 2)),
        ('chain_L3_k2', chain_spec(2, 3)),
        ('seed51', seed51_spec()),
        ('seed8', seed8_spec()),
        ('pure_guard_R3_A1', pure_guard_three_residual_spec()),
        ('all_candidate_R3', all_candidate_spec(3)),
        ('all_candidate_R4', all_candidate_spec(4)),
    ]
    rows = []
    for name, RS in specs:
        ctx = build_context(RS)
        ms, opts = marginal_minima(ctx)
        C = [len(ctx.cands[i]) for i in range(ctx.RS.k)]
        B = 1 << RS.R
        row = {'name': name, 'R': RS.R, 'A': RS.A, 'k': RS.k,
               'candidate_counts': C, 'cutoff_per_component': B,
               'max_candidate_ratio': max(C) / (B - 1) if B > 1 else 0.0,
               'marginal_minima': list(ms) if ms else None}
        if ms:
            bounds = complexity_upper_bounds(ctx, ms)
            row['bounds_at_marginal_profile'] = bounds
            row['marginal_options_counts'] = [len(o) for o in opts]
            row['marginal_option_product'] = 1
            for o in opts:
                row['marginal_option_product'] *= len(o)
            if name in ('chain_L2_k2', 'chain_L3_k2', 'seed51', 'seed8',
                        'pure_guard_R3_A1', 'all_candidate_R3'):
                fr = unrestricted_pareto(ctx, max_profile_searches=200)
                front = fr.get('frontier_state_profiles', [])
                if fr.get('ok') and front:
                    maxst = max(max(p) for p in front)
                    checked = fr.get('profiles_checked', 0)
                    skipped = fr.get('dominated_skipped', 0)
                    row['frontier'] = front
                    row['frontier_max_state'] = maxst
                    row['cutoff_ratio'] = maxst / B
                    row['cutoff_slack'] = B - maxst
                    row['profiles_checked'] = checked
                    row['dominated_skipped'] = skipped
                    row['pruning_ratio'] = skipped / (checked + skipped) if (checked + skipped) else 0.0
                else:
                    row['frontier_status'] = fr.get('reason', 'not_computed')
        rows.append(row)
    # Adversarial candidate-count tightness assertions.
    tight_ok = True
    for R in (3, 4):
        RS = all_candidate_spec(R)
        ctx = build_context(RS)
        tight_ok = tight_ok and RS.R == R and all(len(ctx.cands[i]) == (1 << R) - 1 for i in range(2))
    return {'ok': bool(tight_ok), 'rows': rows,
            'candidate_tightness': {'all_nonempty_subsets_R3': 7, 'all_nonempty_subsets_R4': 15,
                                    'verified': bool(tight_ok)},
            'parameterized_classification': {
                'decision_membership': 'NEXP (witness profile/table length O(A*k*2^R); product closure O(R*k*2^(R*k)))',
                'deterministic_worst_case': '2^{2^{O(R)} poly(k,A)} by enumerating profiles, multiset support families and target choices',
                'fixed_R_A': 'FPT in k: profiles and local support families per component are constant for fixed R; product reachability O(2^{Rk})',
                'fixed_profile_bounds': 'candidate supports <= 2^R-1; local families <= C(C_i+p_i-1,p_i); targets <= C_i^{sum_i p_i A_i}',
                'lower_bound_construction': 'all_candidate_spec(R) attains C_i=2^R-1 for both components, so candidate bound is tight',
                'cutoff_slack_caveat': '2^R cutoff is a proved upper bound but not observed tight on tested frontiers; chain family needs only linear L=R states, so no exponential cutoff-tightness claim.'
            },
            'note': 'Search-space complexity classification and measurements only; no unconditional inherent problem lower bound or polynomial algorithm is claimed.'}


# ---------------------------------------------------------------------------
# Boundary instances: congruent quotient vs canonical view-set replacement,
# and Round-28 dead-state permissive vs Round-30 reachable-state convention.

def _spec_r1_shared():
    S = spec_from_model(1, 1, 0, [[0]], [((0, 0), 1)])
    return from_availability_spec(2, (frozenset({0, 1}),), S)


def congruent_quotient_instance():
    RS = _spec_r1_shared()
    sig = Signature(2, (0,), RS.parts)
    # comp0 two duplicate-support states, same canonical guard, transitions
    # cycle 0->1->0 so both are reachable; congruent modulo the duplicate class.
    l0 = LocalChoice(2, (0, 0), ((1, 0),))
    l1 = LocalChoice(1, (0,), ((0,),))
    N = Network(sig, (l0, l1))
    vrs = v30.residual_from_spec(RS.orig, RS.parts)
    ok, info = v30.verify_network_realization(vrs, network_to_json(N))
    # quotient comp0 2 -> 1 keeping other comp unchanged
    lq0 = LocalChoice(1, (0,), ((0,),))
    Nq = Network(sig, (lq0, l1))
    okq, infoq = v30.verify_network_realization(vrs, network_to_json(Nq), expected_profile=[1, 1])
    return {'RS': RS, 'original_network': N, 'quotient_network': Nq,
            'original_ok': bool(ok), 'original_profile': info.get('profile'),
            'original_supports': info.get('supports'),
            'quotient_ok': bool(okq), 'quotient_profile': infoq.get('profile'),
            'congruent_groups': [{'component': 0, 'states': [0, 1], 'support_masks': [1, 1]}],
            'note': 'Two duplicate states are congruent (targets collapse to same class after quotient); same-budget congruent quotient reduces comp0 2->1.'}


def strict_boundary_instance():
    """Noncongruent duplicate-support instance: comp1 states 0 and 2 have the
    same support {0,1} but on action 1 have target supports {0} vs {0,1};
    canonical view-set replacement removes duplicates and verifies Q while
    keeping comp0 unchanged, whereas the congruent-target/fiber-constant
    quotient hypothesis fails."""
    parts = (frozenset({0, 1}), frozenset({0, 1}), frozenset({0, 1}))
    sig = Signature(2, (0, 0, 0), parts)
    l0 = LocalChoice(2, (0, 1), ((0, 1), (0, 0), (1, 0)))
    l1 = LocalChoice(3, (0, 0, 0), ((2, 1, 2), (1, 1, 2), (2, 2, 0)))
    N = Network(sig, (l0, l1))
    seen, edges = N.reachable()
    states = sorted(seen)
    idx = {c: i for i, c in enumerate(states)}
    step = tuple(tuple(idx[edges[c][a]] for a in range(3)) for c in states)
    obs = tuple((N.local_outputs(c), N.enabled_mask(c)) for c in states)
    S = spec_from_model(3, len(states), idx[N.init()], step, obs)
    RS = from_availability_spec(2, parts, S)
    vrs = v30.residual_from_spec(RS.orig, RS.parts)
    ok0, info0 = v30.verify_network_realization(vrs, network_to_json(N), expected_profile=[2, 3])
    supp = info0.get('supports')
    # Find duplicate comp1 states and target-support congruence violation.
    dup_states = []
    for a in range(2):
        groups = {}
        for s in range(3):
            X = frozenset(supp[1][s])
            groups.setdefault(X, []).append(s)
        for X, grp in groups.items():
            if len(grp) > 1:
                mism = []
                for act in range(3):
                    targs = {}
                    for s in grp:
                        t = N.local_trans(1, act, s)
                        if t >= 0:
                            targs[s] = sorted(supp[1][t])
                    if len({str(v) for v in targs.values()}) > 1:
                        mism.append({'action': act, 'targets_by_state': {str(k): v for k, v in targs.items()}})
                dup_states.append({'support': sorted(X), 'states': grp, 'noncongruent_actions': mism})
    # Canonical view-set replacement for comp1, keeping comp0 locals unchanged.
    X0, L = compute_local_sets(RS, 1)
    order = [X0] + [X for X in L if X != X0]
    ix = {X: j for j, X in enumerate(order)}
    acts1 = sig.participating_actions(1)
    outs1 = tuple(next(RS.outputs[q][1] for q in X) for X in order)
    tabs1 = []
    for a in acts1:
        row = []
        for X in order:
            Y = step_local(RS, 1, X, a)
            row.append(ix[Y] if Y else -1)
        tabs1.append(tuple(row))
    l1view = LocalChoice(len(order), outs1, tuple(tabs1))
    Nview = Network(sig, (N.locals[0], l1view))
    okv, infov = v30.verify_network_realization(vrs, network_to_json(Nview))
    other_unchanged = (Nview.locals[0] == N.locals[0])
    return {'RS': RS, 'original_network': N, 'view_network': Nview,
            'original_ok': bool(ok0), 'original_profile': info0.get('profile'),
            'original_reachable': info0.get('reachable_configs'),
            'supports': supp, 'duplicate_support_groups': dup_states,
            'view_ok': bool(okv), 'view_profile': infov.get('profile'),
            'view_supports': infov.get('supports'),
            'view_state_count_component1': len(order),
            'other_budget_unchanged': bool(other_unchanged),
            'other_table_unchanged': bool(other_unchanged),
            'congruent_hypothesis_fails': any(d['noncongruent_actions'] for d in dup_states),
            'note': 'Strict boundary: noncongruent duplicate supports block same-budget congruent quotient; canonical view-set replacement eliminates component-1 duplicates and keeps comp0 table/states unchanged.'}


def dead_state_divergence_instance():
    """Minimal systematic divergence: Round-28 exhaustive is dead-state
    permissive while Round-30 reachable-exact-support profile rejects dead
    padding at (2,2). Pareto frontiers agree."""
    parts = (frozenset({0}),)
    S = spec_from_model(1, 2, 0, [[1], [1]],
                        [((0, 1), 1), ((1, 1), 0)])
    RS = from_availability_spec(2, parts, S)
    ctx = build_context(RS)
    ex = exhaustive_feasible_profiles(RS.orig, Signature(2, (0,), parts),
                                      (2, 2), tuple(2 for _ in range(2)), 'availability')
    verdicts = []
    mismatches = []
    for p in product(range(1, 3), repeat=2):
        exf = bool(ex[p]['feasible'])
        r30m = bool(joint_profile_feasible(ctx, p, distinct_only=False)['feasible'])
        r30d = bool(joint_profile_feasible(ctx, p, distinct_only=True)['feasible'])
        verdicts.append({'profile': list(p), 'round28': exf, 'round30_multiset': r30m,
                         'round30_distinct': r30d})
        if exf != r30m:
            mismatches.append({'profile': list(p), 'round28': exf, 'round30': r30m,
                               'round30_reason': joint_profile_feasible(ctx, p)['reason']})
    # Pareto frontiers on both sides (bounded).
    r30_box = []
    for p in product(range(1, 3), repeat=2):
        if joint_profile_feasible(ctx, p, distinct_only=False)['feasible']:
            r30_box.append(tuple(p))
    r30_front = sorted([p for p in r30_box if not any(q != p and all(a <= b for a, b in zip(q, p)) for q in r30_box)])
    r28_box = [tuple(p) for p in product(range(1, 3), repeat=2) if ex[p]['feasible']]
    r28_front = sorted([p for p in r28_box if not any(q != p and all(a <= b for a, b in zip(q, p)) for q in r28_box)])
    return {'R': RS.R, 'A': RS.A, 'masks': list(RS.masks),
            'step': [list(r) for r in RS.step],
            'outputs': [list(o) for o in RS.outputs],
            'verdicts': verdicts, 'mismatches': mismatches,
            'round28_frontier_box': [list(p) for p in r28_front],
            'round30_frontier_box': [list(p) for p in r30_front],
            'frontiers_equal': bool(r28_front == r30_front),
            'note': 'Dead local state padding at (2,2) is feasible in Round-28 exhaustive but rejected by Round-30 reachable-state support convention; Pareto frontiers below cutoff agree.'}
