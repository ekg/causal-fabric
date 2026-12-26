"""Round-30 exact joint-cover synthesis for finite deterministic availability specifications.

All arithmetic and search are exact finite integer/bitmask operations.  A local
implementation state is represented by the exact support of reachable
specification residual classes that co-occur with it.  The solver searches
support families and assigns local transition targets only when a successful
action is exercised in the reachable joint closure.  The verifier reconstructs
candidate supports, initial closures, local transition obligations and joint
constraints from the original availability specification.
"""
from __future__ import annotations
from dataclasses import dataclass
from itertools import product, combinations, combinations_with_replacement
from collections import deque
import hashlib, json
from experiments.round26_round28.core import (
    Spec, Signature, LocalChoice, Network, GenericMoore, minimize_generic,
    spec_quotient, product_behavior_check, refinement_criterion_check,
    network_to_json, bit_width, spec_from_model,
)
from experiments.round26_round29.core import ResidualSpec, from_availability_spec

CAPS = {
    "tiny_chain_profiles": {"k2_L2": True, "k2_L3": True, "k3_L2": True, "k3_L3": True},
    "six_event_cover_max_m": 6,
    "generated_cases": 6,
    "exhaustive_compare_profiles": [[1, 1], [2, 1], [1, 2], [2, 2]],
    "unrestricted_max_searches": 24,
}

# ---------------------------------------------------------------------------
# Bitmask support-context construction and local obligations

def _bit_count(x: int) -> int:
    return x.bit_count()

def closure_mask(RS: ResidualSpec, comp: int, mask: int) -> int:
    """Closure of a residual mask under successful actions not involving comp."""
    nonparts = [a for a in range(RS.A) if comp not in RS.parts[a]]
    seen = mask
    stack = [q for q in range(RS.R) if (mask >> q) & 1]
    while stack:
        q = stack.pop()
        for a in nonparts:
            if RS.en(q, a):
                q2 = RS.step[q][a]
                b = 1 << q2
                if not (seen & b):
                    seen |= b
                    stack.append(q2)
    return seen

def step_local_mask(RS: ResidualSpec, comp: int, X: int, a: int) -> int:
    base = 0
    for q in range(RS.R):
        if ((X >> q) & 1) and RS.en(q, a):
            base |= 1 << RS.step[q][a]
    if base == 0:
        return 0
    return closure_mask(RS, comp, base)

def output_constant(RS: ResidualSpec, comp: int, X: int) -> bool:
    vals = set()
    for q in range(RS.R):
        if (X >> q) & 1:
            vals.add(RS.outputs[q][comp])
    return len(vals) == 1

def candidate_supports_mask(RS: ResidualSpec, comp: int) -> list[int]:
    """All nonempty subsets of residuals satisfying necessary local support conditions:
    output consistency, closure under nonparticipant successful actions, and
    constant readiness for actions private to comp."""
    C = []
    allmask = (1 << RS.R) - 1
    priv_actions = [a for a in range(RS.A) if RS.parts[a] == frozenset({comp})]
    for m in range(1, allmask + 1):
        if not output_constant(RS, comp, m):
            continue
        if closure_mask(RS, comp, m) != m:
            continue
        ok = True
        for a in priv_actions:
            en = 0
            for q in range(RS.R):
                if RS.en(q, a):
                    en |= 1 << q
            inter = m & en
            if inter != 0 and inter != m:
                ok = False
                break
        if ok:
            C.append(m)
    C.sort(key=lambda x: (_bit_count(x), x))
    return C

@dataclass
class SupportContext:
    RS: ResidualSpec
    allmask: int
    en_masks: tuple[int, ...]
    cands: tuple[tuple[int, ...], ...]
    init_closures: tuple[int, ...]
    init_indices: tuple[tuple[int, ...], ...]
    part_actions: tuple[tuple[int, ...], ...]
    _options: dict
    _step_cache: dict

    def step(self, comp: int, X: int, a: int) -> int:
        key = (comp, X, a)
        v = self._step_cache.get(key)
        if v is None:
            v = step_local_mask(self.RS, comp, X, a)
            self._step_cache[key] = v
        return v

def validate_residual_spec(RS: ResidualSpec) -> None:
    """Validate finite availability model well-formedness and total disabled
    stuttering before constructing any support context.  Profiles count
    reachable local states (all local states have nonempty exact support);
    dead local states are removable and do not affect Pareto-minimal profiles."""
    if not isinstance(RS.k, int) or RS.k < 1: raise ValueError('invalid k')
    if not isinstance(RS.A, int) or RS.A < 1: raise ValueError('invalid A')
    if not isinstance(RS.R, int) or RS.R < 1: raise ValueError('invalid R')
    if len(RS.parts) != RS.A: raise ValueError('parts length must equal A')
    for a, p in enumerate(RS.parts):
        if not isinstance(p, frozenset) or not p or any((not isinstance(i, int)) or i < 0 or i >= RS.k for i in p):
            raise ValueError('invalid participant set at action ' + str(a))
    if len(RS.step) != RS.R or any(len(row) != RS.A for row in RS.step):
        raise ValueError('step shape mismatch')
    if len(RS.masks) != RS.R: raise ValueError('masks length mismatch')
    if len(RS.outputs) != RS.R: raise ValueError('outputs length mismatch')
    if not (0 <= RS.q0 < RS.R): raise ValueError('q0 out of range')
    allacts = (1 << RS.A) - 1
    for q in range(RS.R):
        m = RS.masks[q]
        if not isinstance(m, int) or m < 0 or (m & ~allacts): raise ValueError('mask out of range at residual ' + str(q))
        o = RS.outputs[q]
        if not isinstance(o, (tuple, list)) or len(o) != RS.k: raise ValueError('output arity mismatch at residual ' + str(q))
        for a in range(RS.A):
            nq = RS.step[q][a]
            if not isinstance(nq, int) or not (0 <= nq < RS.R): raise ValueError('step out of range')
            if not ((m >> a) & 1) and nq != q:
                raise ValueError('disabled action must stutter at residual ' + str(q) + ' action ' + str(a))

def build_context(RS: ResidualSpec) -> SupportContext:
    validate_residual_spec(RS)
    allmask = (1 << RS.R) - 1
    en_masks = tuple(sum((1 << q) for q in range(RS.R) if RS.en(q, a)) for a in range(RS.A))
    cands = tuple(tuple(candidate_supports_mask(RS, i)) for i in range(RS.k))
    init_cl = tuple(closure_mask(RS, i, 1 << RS.q0) for i in range(RS.k))
    init_idx = tuple(tuple(j for j, X in enumerate(cands[i]) if (X & init_cl[i]) == init_cl[i])
                     for i in range(RS.k))
    part_actions = tuple(tuple(a for a in range(RS.A) if i in RS.parts[a]) for i in range(RS.k))
    return SupportContext(RS, allmask, en_masks, cands, init_cl, init_idx, part_actions, {}, {})

def _family_local_valid(ctx: SupportContext, comp: int, supps: tuple[int, ...]) -> bool:
    u = 0
    for X in supps:
        u |= X
    if u != ctx.allmask:
        return False
    if not any((X & ctx.init_closures[comp]) == ctx.init_closures[comp] for X in supps):
        return False
    for X in supps:
        for a in ctx.part_actions[comp]:
            Y = ctx.step(comp, X, a)
            if Y and not any((Y & ~Z) == 0 for Z in supps):
                return False
    return True

def local_family_options(ctx: SupportContext, comp: int, n: int, distinct_only: bool = False):
    """Canonical support-family layouts for component comp with n states (state 0 initial).
    Returns list of (assign_tuple, supports_tuple) satisfying local cover, initial and
    transition target obligations. Supports are counted with multiplicity; duplicates
    are allowed unless distinct_only=True."""
    key = ("opt", comp, n, distinct_only)
    if key in ctx._options:
        return ctx._options[key]
    C = ctx.cands[comp]
    if n < 1 or not C:
        ctx._options[key] = []
        return []
    out = []
    m = len(C)
    for ci in ctx.init_indices[comp]:
        if n == 1:
            rests = [()]
        elif distinct_only:
            rests = combinations([j for j in range(m) if j != ci], n - 1)
        else:
            rests = combinations_with_replacement(range(m), n - 1)
        for rest in rests:
            assign = (ci,) + tuple(rest)
            supps = tuple(C[j] for j in assign)
            if _family_local_valid(ctx, comp, supps):
                out.append((assign, supps))
    ctx._options[key] = out
    return out

def marginal_profile_feasible(ctx: SupportContext, profile, distinct_only: bool = False):
    opts = [local_family_options(ctx, i, profile[i], distinct_only) for i in range(ctx.RS.k)]
    return all(len(o) > 0 for o in opts), [len(o) for o in opts]

# ---------------------------------------------------------------------------
# Exact joint reachability / support-correlation solver

def _layout_allowed_targets(ctx: SupportContext, supps):
    allowed = {}
    ready = {}
    k = ctx.RS.k
    for i in range(k):
        n = len(supps[i])
        for s in range(n):
            X = supps[i][s]
            for a in ctx.part_actions[i]:
                Y = ctx.step(i, X, a)
                r = bool(X & ctx.en_masks[a])  # equals Y != 0
                ready[(i, s, a)] = r
                if r:
                    al = tuple(t for t, Z in enumerate(supps[i]) if (Y & ~Z) == 0)
                    if not al:
                        return None, None
                    allowed[(i, s, a)] = al
    return ready, allowed

def _build_network_from_layout(ctx: SupportContext, profile, supps, trans, allowed):
    RS = ctx.RS
    k = RS.k
    sig = Signature(k, tuple(min(p) for p in RS.parts), RS.parts)
    locals_ = []
    for i in range(k):
        n = profile[i]
        outs = []
        for s in range(n):
            X = supps[i][s]
            q = next(qq for qq in range(RS.R) if (X >> qq) & 1)
            outs.append(RS.outputs[q][i])
        acts = sig.participating_actions(i)
        tabs = []
        for a in acts:
            row = []
            for s in range(n):
                Y = ctx.step(i, supps[i][s], a)
                if not Y:
                    row.append(-1)
                else:
                    key = (i, s, a)
                    t = trans.get(key, allowed[key][0])
                    row.append(t)
            tabs.append(tuple(row))
        locals_.append(LocalChoice(n, tuple(outs), tuple(tabs)))
    return Network(sig, tuple(locals_))

def joint_profile_feasible(ctx: SupportContext, profile, distinct_only: bool = False,
                           exact_supports: bool = True, max_layouts: int | None = None):
    """Decide exact joint realization for a fixed local-state profile.
    Profile entries count *reachable* local states (equivalently, every local
    state has nonempty exact support; dead local states are excluded).  Returns
    a certificate dict with feasible flag and independently replayable witness
    or exhaustive exclusion counters/digest."""
    RS = ctx.RS
    k = RS.k
    if not isinstance(profile, (tuple, list)) or len(profile) != k:
        return {'profile': list(profile) if isinstance(profile, (tuple, list)) else profile,
                'feasible': False, 'reason': 'invalid_profile_arity',
                'stats': {'candidate_support_counts': [len(ctx.cands[i]) for i in range(k)]}}
    profile = tuple(int(x) for x in profile)
    if any(x < 1 for x in profile):
        return {'profile': list(profile), 'feasible': False, 'reason': 'invalid_profile_positive',
                'stats': {'candidate_support_counts': [len(ctx.cands[i]) for i in range(k)]}}
    option_lists = [local_family_options(ctx, i, profile[i], distinct_only) for i in range(k)]
    option_counts = [len(o) for o in option_lists]
    stats = {'candidate_support_counts': [len(ctx.cands[i]) for i in range(k)],
             'initial_candidate_counts': [len(ctx.init_indices[i]) for i in range(k)],
             'local_option_counts': option_counts,
             'distinct_only': bool(distinct_only),
             'exact_supports': bool(exact_supports)}
    if any(c == 0 for c in option_counts):
        stats.update({'layouts_checked': 0, 'dfs_nodes': 0, 'layout_digest': None})
        return {'profile': list(profile), 'feasible': False, 'reason': 'no_local_family_option', 'stats': stats}
    layout_hasher = hashlib.sha256()
    layouts_checked = 0
    dfs_nodes = 0
    trans_choices = 0
    first_infeasible_reasons = set()
    for layout in product(*option_lists):
        layouts_checked += 1
        if max_layouts is not None and layouts_checked > max_layouts:
            return {'profile': list(profile), 'feasible': False, 'reason': 'layout_cap_reached', 'stats': stats}
        assigns = tuple(opt[0] for opt in layout)
        supps = tuple(opt[1] for opt in layout)
        layout_hasher.update(json.dumps([list(assigns[i]) for i in range(k)],
                                       separators=(',', ':')).encode())
        ready, allowed = _layout_allowed_targets(ctx, supps)
        if allowed is None:
            continue
        # initial state supports must all contain q0 (implied by init closure)
        if any(not (supps[i][0] >> RS.q0) & 1 for i in range(k)):
            continue
        start_state = tuple(0 for _ in range(k))

        def analyze(trans):
            start = (RS.q0, start_state)
            seen = {start}
            q_of_state = {start_state: RS.q0}
            queue = deque([start])
            while queue:
                q, st = queue.popleft()
                for i in range(k):
                    if not ((supps[i][st[i]] >> q) & 1):
                        return ('fail', 'support_containment')
                for a in range(RS.A):
                    m = bool(RS.en(q, a))
                    ready_all = True
                    for i in RS.parts[a]:
                        if not ready[(i, st[i], a)]:
                            ready_all = False
                            break
                    if m != ready_all:
                        return ('fail', 'guard_correlation')
                    if not m:
                        continue
                    new = list(st)
                    missing = None
                    for i in RS.parts[a]:
                        key = (i, st[i], a)
                        if key not in trans:
                            missing = key
                            break
                        new[i] = trans[key]
                    if missing is not None:
                        return ('branch', (missing, allowed[missing]))
                    q2 = RS.step[q][a]
                    newst = tuple(new)
                    if newst in q_of_state and q_of_state[newst] != q2:
                        return ('fail', 'nonfunctional_refinement')
                    if (q2, newst) not in seen:
                        seen.add((q2, newst))
                        q_of_state[newst] = q2
                        queue.append((q2, newst))
            if exact_supports:
                for i in range(k):
                    for s in range(profile[i]):
                        qm = 0
                        for q, st in seen:
                            if st[i] == s:
                                qm |= 1 << q
                        if qm != supps[i][s]:
                            return ('fail', 'support_not_exact')
            return ('ok', seen)
        nonlocal_count = [0]
        def dfs(trans):
            nonlocal_count[0] += 1
            res = analyze(trans)
            if res[0] == 'ok':
                return trans, res[1]
            if res[0] == 'fail':
                first_infeasible_reasons.add(res[1])
                return None
            key, opts = res[1]
            for t in opts:
                nt = dict(trans)
                nt[key] = t
                got = dfs(nt)
                if got is not None:
                    return got
            return None
        got = dfs({})
        dfs_nodes += nonlocal_count[0]
        if got is not None:
            trans, seen = got
            N = _build_network_from_layout(ctx, profile, supps, trans, allowed)
            beq, wit = product_behavior_check(RS.orig, N, 'availability')
            crit, cert = refinement_criterion_check(RS.orig, N, 'availability')
            if not (beq and crit):
                raise AssertionError(('Round30 solver generated invalid realization', profile, beq, wit, cert))
            # reachable joint tuples and words (re-derive words via BFS over state tuples)
            qs_by_state = {st: q for q, st in seen}
            # compute shortest action words reaching each (q,state tuple) under trans
            from collections import deque as _dq
            word_for = {start_state: ()}
            dq = _dq([start_state])
            # simulate deterministic global config using RS transitions + local trans
            def step_global(q, st, a):
                if not RS.en(q, a):
                    return q, st
                new = list(st)
                for i in RS.parts[a]:
                    new[i] = trans[(i, st[i], a)]
                return RS.step[q][a], tuple(new)
            while dq:
                st = dq.popleft()
                q = qs_by_state[st]
                for a in range(RS.A):
                    q2, st2 = step_global(q, st, a)
                    if st2 not in word_for:
                        word_for[st2] = word_for[st] + (a,)
                        dq.append(st2)
            witness = {
                'network': network_to_json(N),
                'supports': [[sorted(qq for qq in range(RS.R) if (supps[i][s] >> qq) & 1)
                              for s in range(profile[i])] for i in range(k)],
                'support_masks': [[supps[i][s] for s in range(profile[i])] for i in range(k)],
                'state_support_indices': [list(assigns[i]) for i in range(k)],
                'local_transitions': {f'{i},{s},{a}': t for (i, s, a), t in sorted(trans.items())},
                'reachable_joint': [[q, list(st)] for q, st in sorted(seen, key=lambda z: (z[0], z[1]))],
                'reachable_words': {','.join(map(str, st)): list(w) for st, w in sorted(word_for.items())},
                'verification': {'product_bfs_equal': bool(beq), 'refinement_criterion': bool(crit),
                                 'refinement_certificate': cert},
                'variant': 'distinct_supports' if distinct_only else 'multiset_supports',
            }
            stats.update({'layouts_checked': layouts_checked, 'dfs_nodes': dfs_nodes,
                          'layout_digest': layout_hasher.hexdigest()})
            return {'profile': list(profile), 'feasible': True, 'witness': witness, 'stats': stats}
    stats.update({'layouts_checked': layouts_checked, 'dfs_nodes': dfs_nodes,
                  'layout_digest': layout_hasher.hexdigest(),
                  'infeasible_reasons': sorted(first_infeasible_reasons)})
    return {'profile': list(profile), 'feasible': False, 'reason': 'exhausted', 'stats': stats}

# ---------------------------------------------------------------------------
# Pareto computation with Round-29 cutoff

def _weight_profiles(k: int, total: int, B: int):
    if k == 1:
        if 1 <= total <= B:
            yield (total,)
        return
    for x in range(1, min(B, total - (k - 1)) + 1):
        for rest in _weight_profiles(k - 1, total - x, B):
            yield (x,) + rest

def _dominated(p, feasible_list):
    for q in feasible_list:
        if q != p and all(a <= b for a, b in zip(q, p)):
            return True
    return False

def unrestricted_pareto(ctx: SupportContext, distinct_only: bool = False,
                        max_profile_searches: int | None = None):
    """Exact unrestricted state-profile Pareto frontier using the Round-29 2^r cutoff.
    Profiles are scanned in increasing total local-state count.  Any profile
    componentwise at least an already known feasible profile is dominated and skipped.
    Stops once a whole weight layer is dominated by known feasible profiles, because
    every higher-weight profile dominates a profile in that layer."""
    RS = ctx.RS
    k = RS.k
    B = 2 ** RS.R
    feasible = []
    searches = 0
    dominated_skipped = 0
    check_log = []
    max_total = k * B
    stopped_at = None
    for total in range(k, max_total + 1):
        layer = list(_weight_profiles(k, total, B))
        dominated_in_layer = 0
        layer_had_nondominated = False
        for p in layer:
            if _dominated(p, feasible):
                dominated_skipped += 1
                dominated_in_layer += 1
                continue
            layer_had_nondominated = True
            searches += 1
            if max_profile_searches is not None and searches > max_profile_searches:
                return {'ok': False, 'reason': 'profile_search_cap', 'feasible': [list(x) for x in feasible],
                        'profiles_checked': searches, 'dominated_skipped': dominated_skipped}
            r = joint_profile_feasible(ctx, p, distinct_only=distinct_only)
            check_log.append({'profile': list(p), 'feasible': bool(r['feasible']),
                              'layouts_checked': r['stats']['layouts_checked'],
                              'dfs_nodes': r['stats']['dfs_nodes']})
            if r['feasible']:
                feasible.append(p)
        # Every profile in this layer is now >= some feasible profile (itself if feasible).
        all_layer_covered = True
        for p in layer:
            if not any(all(a <= b for a, b in zip(q, p)) for q in feasible):
                all_layer_covered = False
                break
        if all_layer_covered and layer:
            stopped_at = total
            break
    frontier = [p for p in feasible if not _dominated(p, feasible)]
    frontier.sort()
    bit_feasible = [tuple(bit_width(n) for n in p) for p in feasible]
    bit_frontier = sorted({p for p in bit_feasible
                           if not any(q != p and all(a <= b for a, b in zip(q, p)) for q in bit_feasible)})
    return {'ok': True, 'cutoff_per_component': B,
            'profiles_checked': searches, 'dominated_skipped': dominated_skipped,
            'feasible_profiles': [list(p) for p in sorted(feasible)],
            'frontier_state_profiles': [list(p) for p in frontier],
            'frontier_bit_profiles': [list(p) for p in bit_frontier],
            'stopped_at_total_weight': stopped_at,
            'check_log': check_log,
            'note': 'Exact unrestricted frontier within the proved 2^r Round-29 cutoff; dominated profiles skipped, weight-layer dominance termination.'}

# ---------------------------------------------------------------------------
# Local cover lower bound certificates (all candidate supports, no union-of-blocks assumption)

def local_cover_certificate(ctx: SupportContext, comp: int, max_m: int = 6):
    C = ctx.cands[comp]
    m = len(C)
    init_m = ctx.init_closures[comp]
    checked = {}
    valid_counts = {}
    examples = {}
    min_size = None
    h = hashlib.sha256()
    h.update(json.dumps({'cands': list(C), 'init': init_m, 'max_m': max_m},
                        separators=(',', ':')).encode())
    for sz in range(1, max_m + 1):
        count = 0
        valid = 0
        ex = None
        for idxs in combinations(range(m), sz):
            count += 1
            supps = tuple(C[j] for j in idxs)
            if _family_local_valid(ctx, comp, supps):
                valid += 1
                if ex is None:
                    ex = list(supps)
        checked[sz] = count
        valid_counts[sz] = valid
        if ex is not None:
            examples[sz] = ex
        if valid and min_size is None:
            min_size = sz
            # keep scanning larger sizes? for certificate can stop at first valid? keep counts through max_m.
    return {'component': comp, 'candidate_count': m, 'candidate_masks': list(C),
            'candidate_subsets': [[q for q in range(ctx.RS.R) if (X >> q) & 1] for X in C],
            'initial_closure_mask': init_m,
            'initial_closure': [q for q in range(ctx.RS.R) if (init_m >> q) & 1],
            'families_checked_by_size': {str(k): v for k, v in checked.items()},
            'valid_families_by_size': {str(k): v for k, v in valid_counts.items()},
            'min_local_family_size': min_size,
            'example_family_masks_by_size': {str(k): v for k, v in examples.items()},
            'enumeration_digest': h.hexdigest(),
            'note': 'Exhaustive distinct support subsets; any multiset family with <=sz states has a distinct-support subset whose local cover/initial/step-target conditions also hold, so min_local_family_size lower-bounds any local encoding.'}

# ---------------------------------------------------------------------------
# Shared-action chain family and other exact counterexample specs

def chain_spec(k: int, L: int):
    """Shared single-action chain of L residuals: q0->q1->...->q_{L-1},
    action enabled on q0..q_{L-2}, disabled self-loop at q_{L-1}, constant
    outputs for every component."""
    assert k >= 2 and L >= 2
    parts = (frozenset(range(k)),)
    step_rows = [[t + 1 if t < L - 1 else t] for t in range(L)]
    obs = [((0,) * k, 1 if t < L - 1 else 0) for t in range(L)]
    S = spec_from_model(1, L, 0, step_rows, obs)
    RS = from_availability_spec(k, parts, S)
    assert RS.R == L
    return RS

def chain_expected_frontier(k: int, L: int):
    return sorted([tuple(L if j == i else 1 for j in range(k)) for i in range(k)])

def tiny_marginal_counterexample_spec():
    """R=2 shared-action chain with L=2: marginal minima (1,1) not jointly realizable;
    joint Pareto frontier is (2,1),(1,2)."""
    return chain_spec(2, 2)

def shared_three_residual_collective_spec():
    """Three-residual shared-action collective-refusal calibration from Round 29:
    parts={shared a on both, private b on comp1}; residuals q0,q1,q2; masks (1,2,1);
    next a: q0->q1, q1->q1, q2->q2; next b: q1->q2, else self."""
    parts = (frozenset({0,1}), frozenset({1}))
    step = [[1,0],[1,2],[2,2]]
    obs = [((False,False),1),((False,False),2),((False,False),1)]
    S = spec_from_model(2,3,0,step,obs)
    return from_availability_spec(2,parts,S)

def seed51_spec():
    """Adversarial 3-residual shared-action spec with incomparable Pareto profiles (2,3),(3,1)
    and marginal minima (2,1) not jointly feasible."""
    parts = (frozenset({0,1}),)
    step = [[1],[2],[2]]
    masks = [1,1,0]
    outs = [(0,1),(1,1),(1,1)]
    obs = [(outs[q], masks[q]) for q in range(3)]
    S = spec_from_model(1,3,0,step,obs)
    return from_availability_spec(2,parts,S)

def seed8_spec():
    """Adversarial 2-residual private+shared spec with marginal minima (1,1) vs joint min (2,1)."""
    parts = (frozenset({0}), frozenset({0,1}))
    step = [[1,0],[1,1]]
    masks = [1,3]
    obs = [((0,0),masks[q]) for q in range(2)]
    S = spec_from_model(2,2,0,step,obs)
    return from_availability_spec(2,parts,S)

# ---------------------------------------------------------------------------
# Six-event availability specification reconstruction

def pure_guard_three_residual_spec():
    """Single shared action R=3 guard/refusal gap: marginal (2,2) locally valid but
    jointly infeasible solely by guard_correlation; exact frontier [(2,3),(3,2)]."""
    parts = (frozenset({0, 1}),)
    step = [[1], [2], [2]]
    masks = [1, 1, 0]
    outs = [(0, 0), (1, 1), (0, 1)]
    obs = [(outs[q], masks[q]) for q in range(3)]
    S = spec_from_model(1, 3, 0, step, obs)
    return from_availability_spec(2, parts, S)

def six_event_rs():
    n = 6
    edges = {(0,1),(1,2),(3,4),(4,5),(1,5),(4,2)}
    Rset = set(edges); changed = True
    while changed:
        changed = False
        for a,b in list(Rset):
            for c,d in list(Rset):
                if b == c and (a,d) not in Rset:
                    Rset.add((a,d)); changed = True
    def down(C):
        return all(i in C for j in C for i in range(n) if (i,j) in Rset)
    ds = sorted([frozenset(i for i in range(n) if (m >> i) & 1) for m in range(1 << n)
                 if down(frozenset(i for i in range(n) if (m >> i) & 1))],
                key=lambda C: (len(C), sorted(C)))
    idx = {C:i for i,C in enumerate(ds)}
    def en(C,e):
        return e not in C and all((u,e) not in Rset or u in C for u in range(n))
    step = [[idx[C | {e}] if en(C,e) else idx[C] for e in range(n)] for C in ds]
    outs = [(sum(1 for e in C if e < 3) % 2, sum(1 for e in C if e >= 3) % 2) for C in ds]
    masks = [sum(1 << e for e in range(n) if en(C,e)) for C in ds]
    parts = (frozenset({0}), frozenset({0,1}), frozenset({0}),
             frozenset({1}), frozenset({0,1}), frozenset({1}))
    S = spec_from_model(n, len(ds), idx[frozenset()], step, [(outs[i], masks[i]) for i in range(len(ds))])
    RS = from_availability_spec(2, parts, S)
    return RS, ds

def counterexample_summary_row(name, RS):
    return {'name': name, 'k': RS.k, 'A': RS.A, 'R': RS.R,
            'parts': [sorted(p) for p in RS.parts], 'q0': RS.q0}
