"""R10 independent Wave-4 oracle: deliberately different algorithms.

Stdlib only.  Every function is deterministic and uses only integer / exact
rational arithmetic (no floats, no randomness, no external calls).

Algorithms are chosen to differ from the Wave-3 R8 oracle and from the
analytic derivations in the Wave-3/4 notes: implication-matrix vs. counter-
example-scan forcing, maximal-clique coherence, intersection-state DP for
T_bullet, recursive complete-prime DP, full functional-graph decomposition
for uniform-rule dynamics, relational-join variable elimination for
contextual sections, deletion-projection injectivity for repair bounds,
iterative partition refinement for covering views, and order/box certificates
for the factorization invariants.
"""

from __future__ import annotations

import math
from collections import Counter, deque
from itertools import combinations


# ===========================================================================
# 1. Configuration families: enumeration, forcing, local order, primes


def bitcount(x: int) -> int:
    return bin(x).count("1")


def bits_of(mask: int):
    out = []
    e = 0
    while mask:
        if mask & 1:
            out.append(e)
        mask >>= 1
        e += 1
    return out


def all_masks(n: int):
    return list(range(1 << n))


def enumerate_rooted_families(n: int):
    """Yield every rooted family (empty configuration present) as a tuple of masks.

    Different from R8's family truth-table bitmask: candidates are built by
    iterating the power set of the nonempty masks with itertools.combinations.
    """
    nonempty = list(range(1, 1 << n))
    for k in range(len(nonempty) + 1):
        for extra in combinations(nonempty, k):
            yield (0,) + extra


def is_hereditary_dp(masks, n: int) -> bool:
    """Heredity by ascending subset DP over the boolean lattice."""
    in_c = [False] * (1 << n)
    for m in masks:
        in_c[m] = True
    down_ok = [False] * (1 << n)
    down_ok[0] = in_c[0]
    for f in range(1, 1 << n):
        if not in_c[f]:
            continue
        ok = True
        g = f
        while g:
            bit = g & -g
            if not down_ok[f ^ bit]:
                ok = False
                break
            g ^= bit
        down_ok[f] = ok
    return all(down_ok[m] for m in masks)


def all_events_active(masks, n: int) -> bool:
    u = 0
    for m in masks:
        u |= m
    return u == (1 << n) - 1


def forcing_counterexample_scan(masks, n: int):
    """e <= f iff no configuration contains f without e (direct nested scan)."""
    rel = [[True] * n for _ in range(n)]
    for e in range(n):
        be = 1 << e
        for f in range(n):
            bf = 1 << f
            for x in masks:
                if (x & bf) and not (x & be):
                    rel[e][f] = False
                    break
    return rel


def forcing_implication_bits(masks, n: int):
    """Build occurrence bitsets over configurations and test implication."""
    occ = [0] * n
    for i, x in enumerate(masks):
        for e in range(n):
            if (x >> e) & 1:
                occ[e] |= 1 << i
    return [[(occ[f] & ~occ[e]) == 0 for f in range(n)] for e in range(n)]


def forcing_quotient(rel, n: int):
    """Equivalence classes of mutual forcing; quotient relation inspected."""
    classes = []
    used = set()
    for i in range(n):
        if i in used:
            continue
        cl = frozenset(j for j in range(n) if rel[i][j] and rel[j][i])
        used |= set(cl)
        classes.append(cl)
    classes.sort(key=lambda c: sorted(c))
    q = [[False] * len(classes) for _ in classes]
    for a, ca in enumerate(classes):
        for b, cb in enumerate(classes):
            x = next(iter(ca))
            y = next(iter(cb))
            q[a][b] = rel[x][y]
    return classes, q


def is_preorder(rel, n: int) -> bool:
    return (all(rel[i][i] for i in range(n))
            and all((not (rel[i][j] and rel[j][k])) or rel[i][k]
                    for i in range(n) for j in range(n) for k in range(n)))


def is_partial_order(rel, n: int) -> bool:
    return is_preorder(rel, n) and all(
        (not (rel[i][j] and rel[j][i])) or i == j
        for i in range(n) for j in range(n))


def configurations_are_lower_sets(masks, n: int, rel) -> bool:
    for x in masks:
        for f in range(n):
            if not ((x >> f) & 1):
                continue
            for e in range(n):
                if rel[e][f] and not ((x >> e) & 1):
                    return False
    return True


def complete_past_dp(masks, n: int):
    """Return [e]_x = intersection of all y in C with y subset x and e in y.

    Computed bottom-up by popcount using maximal proper C-subsets (different
    from the direct scan used by R8).  Entry (x, e) is an integer mask.
    """
    cset = set(masks)
    by_size = sorted(masks, key=lambda m: (bitcount(m), m))
    index = {m: i for i, m in enumerate(by_size)}
    past = {}
    for x in by_size:
        for e in bits_of(x):
            # maximal proper C-subsets of x containing e
            cand = [y for y in masks if y != x and (y & ~x) == 0 and ((y >> e) & 1)]
            maximal = [y for y in cand
                       if not any(y != z and (y & ~z) == 0 for z in cand)]
            if not maximal:
                past[(x, e)] = x
            else:
                p = x
                for y in maximal:
                    p &= past[(y, e)]
                past[(x, e)] = p
    return past


def complete_past_direct(masks, n: int):
    past = {}
    for x in masks:
        for e in bits_of(x):
            ys = [y for y in masks if (y & ~x) == 0 and ((y >> e) & 1)]
            p = (1 << n) - 1
            for y in ys:
                p &= y
            past[(x, e)] = p
    return past


def prime_multiplicity(masks, n: int):
    """beta(e) = number of distinct complete primes [e]_x over x in C with e in x."""
    past = complete_past_dp(masks, n)
    beta = {}
    primes = {}
    for e in range(n):
        if any((x >> e) & 1 for x in masks):
            ps = sorted({past[(x, e)] for x in masks if (x >> e) & 1})
            primes[e] = ps
            beta[e] = len(ps)
    return beta, primes


def local_order_direct(masks, n: int, x: int):
    """d <_x e iff every y in C with y subset x and e in y contains d."""
    in_x = []
    for y in masks:
        if (y & ~x) == 0:
            in_x.append(y)
    rel = [[False] * n for _ in range(n)]
    for e in bits_of(x):
        contain = [y for y in in_x if (y >> e) & 1]
        for d in range(n):
            rel[d][e] = (d == e) or all((y >> d) & 1 for y in contain)
    return rel


def local_order_via_past(masks, n: int, x: int, past):
    rel = [[False] * n for _ in range(n)]
    for e in bits_of(x):
        p = past[(x, e)]
        for d in range(n):
            rel[d][e] = bool((p >> d) & 1)
    return rel


def minimal_forbidden_dp(masks, n: int):
    """Minimal forbidden sets via ascending all-subsets-in-C DP."""
    in_c = [False] * (1 << n)
    for m in masks:
        in_c[m] = True
    all_subsets_in_c = [False] * (1 << n)
    all_subsets_in_c[0] = in_c[0]
    for f in range(1, 1 << n):
        if not in_c[f]:
            continue
        ok = True
        g = f
        while g:
            bit = g & -g
            if not all_subsets_in_c[f ^ bit]:
                ok = False
                break
            g ^= bit
        all_subsets_in_c[f] = ok
    out = []
    for f in range(1 << n):
        if in_c[f]:
            continue
        ok = True
        g = f
        while g:
            bit = g & -g
            pred = f ^ bit
            if not (in_c[pred] and all_subsets_in_c[pred]):
                ok = False
                break
            g ^= bit
        if ok:
            out.append(f)
    return sorted(out, key=lambda z: (bitcount(z), z))


def hereditary_closure(masks, n: int):
    out = set()
    for m in masks:
        sub = m
        while True:
            out.add(sub)
            if sub == 0:
                break
            sub = (sub - 1) & m
    return sorted(out)


# ===========================================================================
# 2. Closure profiles: S2, coherence, T_bullet (different algorithms)


def closure_profile(masks, n: int):
    cset = set(masks)

    # --- S2 -------------------------------------------------------------
    # Cn_2(A): every <=2-element subset of A is *extendable* to a configuration.
    # S2 holds iff every union of a subfamily satisfying Cn_2 is itself in C.
    def extendable_early(x: int) -> bool:
        return any((x & ~z) == 0 for z in masks)

    s2_ok = True
    s2_witness = None
    for x in range(1 << n):
        # x must be a union of a subfamily of C: every element of x is covered
        # by some z in C with z subset x.
        inside = [z for z in masks if (z & ~x) == 0]
        covered = 0
        for z in inside:
            covered |= z
        if covered != x:
            continue
        pair_ok = True
        elems = bits_of(x)
        for e in elems:
            if not extendable_early(1 << e):
                pair_ok = False
                break
        if pair_ok:
            for a, b in combinations(elems, 2):
                if not extendable_early((1 << a) | (1 << b)):
                    pair_ok = False
                    break
        if pair_ok and x not in cset:
            s2_ok = False
            if s2_witness is None:
                s2_witness = {"union": x, "size": bitcount(x)}
    # --- coherence ------------------------------------------------------
    # A subfamily is pairwise compatible iff every pair union is extendable.
    def extendable(x: int) -> bool:
        return any((x & ~z) == 0 for z in masks)

    adj = {i: set() for i in range(len(masks))}
    for i in range(len(masks)):
        for j in range(i + 1, len(masks)):
            if extendable(masks[i] | masks[j]):
                adj[i].add(j)
                adj[j].add(i)

    coherent_ok = True
    coh_witness = None
    m = len(masks)
    for k in range(1, m + 1):
        for cl in combinations(range(m), k):
            if not all(cl[j] in adj[cl[i]] for i in range(k) for j in range(i + 1, k)):
                continue
            u = 0
            for i in cl:
                u |= masks[i]
            if u not in cset:
                coherent_ok = False
                if coh_witness is None:
                    coh_witness = {"subfamily_indices": list(cl),
                                   "subfamily": [masks[i] for i in cl],
                                   "union": u}
    # --- T_bullet -------------------------------------------------------
    # Track (union, intersection) pairs achievable by nonempty subfamilies.
    states = set()
    for x in masks:
        states.add((x, x))
    for x in masks:
        states |= {(u | x, i & x) for (u, i) in list(states)}
    t_ok = True
    t_witness = None
    for (u, inter) in sorted(states):
        if extendable(u) and inter not in cset:
            t_ok = False
            if t_witness is None:
                t_witness = {"union": u, "intersection": inter}
    return {
        "s2_closed": s2_ok,
        "coherent": coherent_ok,
        "t_bullet_closed": t_ok,
        "s2_witness": s2_witness,
        "coherence_witness": coh_witness,
        "t_bullet_witness": t_witness,
    }


# ===========================================================================
# 3. Poset + binary conflict representation of ternary conflict


def strict_posets_on_three():
    out = []
    for bits in range(1 << 9):
        rel = [[bool((bits >> (i * 3 + j)) & 1) for j in range(3)] for i in range(3)]
        if any(rel[i][i] for i in range(3)):
            continue
        if any(rel[i][j] and rel[j][i] for i in range(3) for j in range(3)):
            continue
        trans = all((not (rel[i][j] and rel[j][k])) or rel[i][k]
                    for i in range(3) for j in range(3) for k in range(3))
        if trans:
            out.append(rel)
    return out


def conflict_family_from_poset_conflict(poset, conflict_pairs, n=3):
    """Configurations = conflict-free down-sets of the strict poset."""
    conf = set()
    for pair in conflict_pairs:
        conf.add(pair)
        conf.add((pair[1], pair[0]))
    fam = set()
    for x in range(1 << n):
        if any(((x >> a) & 1) and ((x >> b) & 1) for a, b in conf):
            continue
        down = True
        for j in range(n):
            if not ((x >> j) & 1):
                continue
            for i in range(n):
                if poset[i][j] and not ((x >> i) & 1):
                    down = False
                    break
            if not down:
                break
        if down:
            fam.add(x)
    return frozenset(fam)


# ===========================================================================
# 4. Uniform-rule generativity witnesses (elementary CA and finite bounds)


def eca_step(rule: int, n: int, state: int) -> int:
    out = 0
    for i in range(n):
        left = (state >> ((i - 1) % n)) & 1
        center = (state >> i) & 1
        right = (state >> ((i + 1) % n)) & 1
        nb = (left << 2) | (center << 1) | right
        out |= ((rule >> nb) & 1) << i
    return out


def eca_step_from_table(rule: int, n: int, state: int) -> int:
    table = [(rule >> nb) & 1 for nb in range(8)]
    out = 0
    for i in range(n):
        left = (state >> ((i - 1) % n)) & 1
        center = (state >> i) & 1
        right = (state >> ((i + 1) % n)) & 1
        out |= table[(left << 2) | (center << 1) | right] << i
    return out


def rule_table(rule: int):
    return tuple((rule >> nb) & 1 for nb in range(8))


def reflection_symmetric(rule: int) -> bool:
    t = rule_table(rule)
    for nb in range(8):
        left = (nb >> 2) & 1
        center = (nb >> 1) & 1
        right = nb & 1
        mirror = (right << 2) | (center << 1) | left
        if t[nb] != t[mirror]:
            return False
    return True


def complement_equivariant(rule: int) -> bool:
    t = rule_table(rule)
    for nb in range(8):
        comp = nb ^ 0b111
        if t[comp] != 1 - t[nb]:
            return False
    return True


def is_additive_rule(rule: int) -> bool:
    """f(l,c,r) = a*l XOR b*c XOR d*r (no constant)."""
    t = rule_table(rule)
    if t[0] != 0:
        return False
    a = t[0b100] ^ t[0b000]
    b = t[0b010] ^ t[0b000]
    d = t[0b001] ^ t[0b000]
    return all(t[(l << 2) | (c << 1) | r] == (a * l ^ b * c ^ d * r)
               for l in (0, 1) for c in (0, 1) for r in (0, 1))


def is_affine_rule(rule: int) -> bool:
    t = rule_table(rule)
    k = t[0]
    a = t[0b100] ^ k
    b = t[0b010] ^ k
    d = t[0b001] ^ k
    return all(t[(l << 2) | (c << 1) | r] == (k ^ a * l ^ b * c ^ d * r)
               for l in (0, 1) for c in (0, 1) for r in (0, 1))


def ring_transition(rule: int, n: int):
    return [eca_step(rule, n, s) for s in range(1 << n)]


def functional_graph_decomposition(next_map):
    """Return cycle id, cycle length, distance to cycle for every node.

    Uses indegree peeling (Kahn) to isolate cycle nodes, then reverse-BFS for
    basin distances.  Distinct from Brent and orbit dictionaries.
    """
    size = len(next_map)
    indeg = [0] * size
    for s in next_map:
        indeg[s] += 1
    q = deque(i for i in range(size) if indeg[i] == 0)
    peel = []
    while q:
        v = q.popleft()
        peel.append(v)
        w = next_map[v]
        indeg[w] -= 1
        if indeg[w] == 0:
            q.append(w)
    on_cycle = [indeg[i] > 0 for i in range(size)]
    cycle_id = [-1] * size
    cycle_len = [0] * size
    dist = [-1] * size
    cid = 0
    for i in range(size):
        if on_cycle[i] and cycle_id[i] == -1:
            cycle = []
            v = i
            while True:
                cycle.append(v)
                v = next_map[v]
                if v == i:
                    break
            for v in cycle:
                cycle_id[v] = cid
                cycle_len[v] = len(cycle)
                dist[v] = 0
            cid += 1
    for v in reversed(peel):
        w = next_map[v]
        cycle_id[v] = cycle_id[w]
        cycle_len[v] = cycle_len[w]
        dist[v] = dist[w] + 1
    return {
        "cycle_id": cycle_id,
        "cycle_len": cycle_len,
        "dist": dist,
        "cycle_count": cid,
    }


def orbit_descriptor(next_map):
    """Sorted multiset of (distance, cycle_length) over all states."""
    d = functional_graph_decomposition(next_map)
    return tuple(sorted(Counter(zip(d["dist"], d["cycle_len"])).items()))


def start_preperiod_period(transition, start):
    seen = {}
    seq = []
    x = start
    while x not in seen:
        seen[x] = len(seq)
        seq.append(x)
        x = transition(x)
    mu = seen[x]
    lam = len(seq) - mu
    return mu, lam


def bounded_interface_type_bounds(q: int, m: int):
    n_m = sum(q ** j for j in range(m + 1))
    return {"q": q, "m": m, "N_m": n_m, "type_count_bound": 2 ** (n_m * n_m)}


def finite_causal_horizon(k: int, max_h: int):
    rows = []
    for h in range(max_h + 1):
        nodes = sum(k ** j for j in range(h + 1))  # branching k-1? kept as documented
        rows.append({"h": h, "k": k, "max_supported_events": nodes,
                     "max_support_subsets": 2 ** nodes})
    return rows


# ===========================================================================
# 5. Contextual and process-composition sections (relational join / DP)


def parity_triangle_model():
    return {
        "variables": ["A", "B", "C"],
        "contexts": {
            ("A", "B"): {(0, 0), (1, 1)},
            ("B", "C"): {(0, 1), (1, 0)},
            ("A", "C"): {(0, 0), (1, 1)},
        },
    }


def pr_box_model():
    contexts = {}
    for x in (0, 1):
        for y in (0, 1):
            ctx = (f"A{x}", f"B{y}")
            contexts[ctx] = {(1, 0), (0, 1)} if (x == 1 and y == 1) else {(0, 0), (1, 1)}
    return {"variables": ["A0", "A1", "B0", "B1"], "contexts": contexts}


def independent_bits_model():
    return {"variables": ["X", "Y"],
            "contexts": {("X",): {(0,), (1,)}, ("Y",): {(0,), (1,)}}}


def process_cycle_model():
    """Three binary 'orientation' variables composed around a 3-cycle.

    Local sections: x=y, y=z, z!=x.  No global assignment exists; every
    context has two sections and every shared variable has full, equal
    marginals.  This is a process-composition obstruction at support level.
    """
    return {
        "variables": ["X", "Y", "Z"],
        "contexts": {
            ("X", "Y"): {(0, 0), (1, 1)},
            ("Y", "Z"): {(0, 0), (1, 1)},
            ("Z", "X"): {(0, 1), (1, 0)},
        },
    }


def join_sections(model):
    """Relational-join (variable-elimination) solver.

    Maintains the exact set of partial assignments on the union of scopes
    processed so far, joining one context relation at a time.  No search or
    arc-consistency is used.
    """
    scope = []
    relation = {()}  # assignments as tuples aligned with scope
    for ctx, support in model["contexts"].items():
        new_scope = list(scope)
        for v in ctx:
            if v not in new_scope:
                new_scope.append(v)
        pos_old = {v: i for i, v in enumerate(scope)}
        pos_new = {v: i for i, v in enumerate(new_scope)}
        pos_ctx = {v: i for i, v in enumerate(ctx)}
        # index support by its values on the shared variables
        shared = [v for v in scope if v in ctx]
        support_index = {}
        for t in support:
            key = tuple(t[pos_ctx[v]] for v in shared)
            support_index.setdefault(key, []).append(t)
        joined = set()
        for a in relation:
            key = tuple(a[pos_old[v]] for v in shared)
            for t in support_index.get(key, ()):
                full = [None] * len(new_scope)
                for v in scope:
                    full[pos_new[v]] = a[pos_old[v]]
                for v in ctx:
                    full[pos_new[v]] = t[pos_ctx[v]]
                joined.add(tuple(full))
        relation = joined
        scope = new_scope
    # free variables never mentioned: multiply by 2 per variable
    free = len([v for v in model["variables"] if v not in scope])
    return len(relation) * (2 ** free)


def join_sections_enumerate(model, limit=22):
    """Explicit enumeration for small models (sanity check only)."""
    variables = model["variables"]
    n = len(variables)
    if n > limit:
        raise ValueError("model too large for enumeration")
    idx = {v: i for i, v in enumerate(variables)}
    count = 0
    sections = []
    for bits in range(1 << n):
        assign = {variables[i]: (bits >> i) & 1 for i in range(n)}
        ok = True
        for ctx, support in model["contexts"].items():
            tup = tuple(assign[v] for v in ctx)
            if tup not in support:
                ok = False
                break
        if ok:
            count += 1
            sections.append(bits)
    return count, sections


def overlap_marginals(model):
    contexts = model["contexts"]
    names = list(contexts)
    detail = []
    ok = True
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            c1, c2 = names[i], names[j]
            shared = [v for v in c1 if v in c2]
            if not shared:
                continue
            m1 = {tuple(t[c1.index(v)] for v in shared) for t in contexts[c1]}
            m2 = {tuple(t[c2.index(v)] for v in shared) for t in contexts[c2]}
            same = (m1 == m2) and len(m1) > 0
            ok = ok and same
            detail.append({"contexts": [list(c1), list(c2)], "shared": shared,
                           "shared_value_count": len(m1), "marginals_equal": same})
    return ok, detail


def local_supports_nonempty(model):
    return all(len(s) > 0 for s in model["contexts"].values())


def gf2_rank(rows):
    """Exact GF(2) row rank by Gaussian elimination (highest-bit pivots)."""
    rows = [r for r in rows if r]
    rank = 0
    while rows:
        pivot = max(rows, key=lambda r: r.bit_length())
        top = 1 << (pivot.bit_length() - 1)
        rank += 1
        rest = []
        for r in rows:
            if r == pivot:
                continue
            if r & top:
                r ^= pivot
            if r:
                rest.append(r)
        rows = rest
    return rank


def parity_linear_diagnostic(model):
    """Affine GF(2) rank certificate when every context is a 2-variable parity."""
    ordering = model["variables"]
    rows = []
    for ctx, support in model["contexts"].items():
        if len(ctx) != 2 or len(support) != 2:
            return None
        pairs = sorted(support)
        if (pairs[1][0] != 1 - pairs[0][0]
                or pairs[1][1] != 1 - pairs[0][1]):
            return None
        rhs = pairs[0][0] ^ pairs[0][1]
        row = (1 << ordering.index(ctx[0])) | (1 << ordering.index(ctx[1]))
        rows.append((row, rhs))
    nb = len(ordering)
    coeff = [r for r, _ in rows]
    aug = [r | (rhs << nb) for r, rhs in rows]
    return {
        "rows": len(rows),
        "variables": nb,
        "coefficient_rank": gf2_rank(coeff),
        "augmented_rank": gf2_rank(aug),
        "consistent": gf2_rank(coeff) == gf2_rank(aug),
        "cycle_parity": sum(rhs for _, rhs in rows) % 2,
    }


# ===========================================================================
# 6. Repair bounds


def falling_factorial(n: int, k: int) -> int:
    if k < 0 or k > n:
        return 0
    out = 1
    for i in range(k):
        out *= (n - i)
    return out


def repair_record_table(max_r: int = 6):
    rows = []
    for r in range(1, max_r + 1):
        records = 2 ** r
        max_stages = records  # n+1 stages inject into 2^r records
        rows.append({
            "r": r,
            "record_space": records,
            "max_chain_stages_n_plus_1": max_stages,
            "max_n_with_n_le_2_pow_r_minus_1": max_stages - 1,
            "injective_record_maps_at_max_n": falling_factorial(records, max_stages),
            "injective_record_maps_one_beyond": falling_factorial(records, max_stages + 1),
        })
    return rows


def min_record_bits(stage_count: int) -> int:
    return math.ceil(math.log2(stage_count)) if stage_count > 1 else 0


def repetition_projection_injectivity(n: int, k: int):
    """Exact erasure restoration of {0^n, 1^n} after deleting any k positions.

    A code is exactly restorable from a surviving-coordinate set S iff the
    projection of the codewords onto S is injective.  We enumerate every
    surviving set of size n-k.
    """
    if k > n:
        return {"n": n, "k": k, "exact_restorable": False, "reason": "all_bits_lost"}
    surviving_sets = list(combinations(range(n), n - k))
    failures = 0
    for S in surviving_sets:
        proj0 = tuple(0 for _ in S)
        proj1 = tuple(1 for _ in S)
        if proj0 == proj1:
            failures += 1
    return {
        "n": n,
        "k": k,
        "surviving_sets_checked": len(surviving_sets),
        "ambiguous_surviving_sets": failures,
        "exact_restorable": failures == 0,
    }


# ===========================================================================
# 7. Covering views: graphs, exact covering maps, poset crowns


def cycle_graph(n: int):
    adj = {i: set() for i in range(n)}
    for i in range(n):
        adj[i].add((i + 1) % n)
        adj[i].add((i - 1) % n)
    return adj


def complete_graph(n: int):
    return {i: {j for j in range(n) if j != i} for i in range(n)}


def complete_bipartite(a: int, b: int):
    adj = {i: set() for i in range(a + b)}
    for i in range(a):
        for j in range(a, a + b):
            adj[i].add(j)
            adj[j].add(i)
    return adj


def path_graph(n: int):
    adj = {i: set() for i in range(n)}
    for i in range(n - 1):
        adj[i].add(i + 1)
        adj[i + 1].add(i)
    return adj


def rooted_view_tuple(adj, v, depth, parent=None):
    if depth == 0:
        return (len(adj[v]),)
    children = sorted(rooted_view_tuple(adj, w, depth - 1, v)
                      for w in adj[v] if w != parent)
    return (len(adj[v]), tuple(children))


def directed_arc_colors(adj, depth):
    """Iterative integer colour refinement of directed-edge rooted views."""
    arcs = [(u, v) for u in adj for v in adj[u]]
    colors = {a: (len(adj[a[1]]),) for a in arcs}
    for _ in range(depth):
        sigs = {}
        for (u, v) in arcs:
            sig = (len(adj[v]),) + tuple(sorted(
                colors[(v, w)] for w in adj[v] if w != u))
            sigs[(u, v)] = sig
        uniq = {s: i for i, s in enumerate(sorted(set(sigs.values())))}
        colors = {a: uniq[sigs[a]] for a in arcs}
    return colors


def covering_map_check(adj, base_adj, fmap):
    """Verify uniform fibres and local-neighbour bijection for f: adj -> base."""
    fibers = {}
    for v, b in fmap.items():
        fibers.setdefault(b, []).append(v)
    same_sizes = len({len(fs) for fs in fibers.values()}) <= 1
    local_bijection = True
    for v, b in fmap.items():
        mapped = sorted(fmap[u] for u in adj[v])
        target = sorted(base_adj[b])
        if mapped != target:
            local_bijection = False
            break
    # fibers over all base vertices nonempty and equal size
    covers_base = set(fibers) == set(base_adj)
    return {
        "uniform_fibers": bool(same_sizes and covers_base),
        "fiber_count": len(fibers),
        "fiber_sizes": sorted(len(fs) for fs in fibers.values()),
        "local_neighbour_bijection": local_bijection,
        "is_covering": bool(same_sizes and covers_base and local_bijection),
    }


def crown_cover_pair():
    """4-crown base and 8-element 2-fold causal-fibration cover (Wave-3 T6 Thm 9)."""
    # Base B: minima x0,x1; maxima y0,y1; x_i < y_j for all i,j.
    B_elements = ["x0", "x1", "y0", "y1"]
    B_order = {("x0", "y0"), ("x0", "y1"), ("x1", "y0"), ("x1", "y1")}
    # Cover P: minima x0..x3; maxima y0..y3; x_i < y_i and x_i < y_{i-1}.
    P_elements = [f"x{i}" for i in range(4)] + [f"y{i}" for i in range(4)]
    P_order = set()
    for i in range(4):
        P_order.add((f"x{i}", f"y{i}"))
        P_order.add((f"x{i}", f"y{(i - 1) % 4}"))
    fmap = {e: e.replace("x3", "x1").replace("x2", "x0").replace("y3", "y1").replace("y2", "y0")
            for e in P_elements}
    # deterministic index mod 2
    fmap = {}
    for e in P_elements:
        side = e[0]
        idx = int(e[1:]) % 2
        fmap[e] = f"{side}{idx}"
    return {
        "B_elements": B_elements, "B_order": sorted(B_order),
        "P_elements": P_elements, "P_order": sorted(P_order), "map": fmap,
    }


def _order_relations(elements, order):
    le = set()
    for a in elements:
        le.add((a, a))
    for (a, b) in order:
        le.add((a, b))
    # height-2 transitive closure is the order itself
    return le


def _past_set(e, elements, order):
    out = {e}
    changed = True
    while changed:
        changed = False
        for (a, b) in order:
            if b in out and a not in out:
                out.add(a)
                changed = True
    return frozenset(out)


def _canonical_poset_downset(e, elements, order):
    """Exact isomorphism class of the rooted past as a canonical string.

    Enumerates all permutations of the (small) down-set and takes the minimal
    relation encoding.  No graph-hash shortcut.
    """
    S = sorted(_past_set(e, elements, order))
    if len(S) > 6:
        raise ValueError("down-set too large for exact canonicalisation")
    rel = {(a, b) for (a, b) in order if a in S and b in S}
    import itertools as _it
    best = None
    for perm in _it.permutations(S):
        pos = {v: i for i, v in enumerate(perm)}
        enc = tuple(sorted((pos[a], pos[b]) for (a, b) in rel))
        if best is None or enc < best:
            best = enc
    return (len(S), best)


def causal_fibration_check(P_elements, P_order, B_elements, B_order, fmap):
    """Surjective order map with unique lower and upper lifts."""
    B_le = _order_relations(B_elements, B_order)
    P_le = _order_relations(P_elements, P_order)
    mono = all((fmap[a], fmap[b]) in B_le for (a, b) in P_le)
    surj = set(fmap.values()) == set(B_elements)
    lower_ok = True
    upper_ok = True
    for x in P_elements:
        # unique lower lift for every b <= f(x)
        for b in B_elements:
            if (b, fmap[x]) in B_le:
                lifts = [y for y in P_elements if (y, x) in P_le and fmap[y] == b]
                if len(lifts) != 1:
                    lower_ok = False
            if (fmap[x], b) in B_le:
                lifts = [y for y in P_elements if (x, y) in P_le and fmap[y] == b]
                if len(lifts) != 1:
                    upper_ok = False
    fibers = Counter(fmap.values())
    past_views = {}
    for side, elems, order in (("P", P_elements, P_order), ("B", B_elements, B_order)):
        for e in elems:
            past_views.setdefault(_canonical_poset_downset(e, elems, order), []).append(
                (side, e, fmap[e] if side == "P" else e))
    # compare view class of each P event with its image in B
    base_view = {e: _canonical_poset_downset(e, B_elements, B_order) for e in B_elements}
    cover_view = {e: _canonical_poset_downset(e, P_elements, P_order) for e in P_elements}
    views_match = all(cover_view[e] == base_view[fmap[e]] for e in P_elements)
    return {
        "monotone": mono,
        "surjective": surj,
        "unique_lower_lifts": lower_ok,
        "unique_upper_lifts": upper_ok,
        "fiber_sizes": sorted(fibers.values()),
        "uniform_fibers": len(set(fibers.values())) == 1 and len(fibers) == len(B_elements),
        "is_causal_fibration": mono and surj and lower_ok and upper_ok,
        "rooted_past_views_match": views_match,
        "P_count": len(P_elements),
        "B_count": len(B_elements),
    }


# ===========================================================================
# 8. Factorization invariants: partitions, gluing order, box covers


def set_partitions(n: int):
    """All set partitions of range(n) as tuples of sorted coordinate blocks."""
    if n == 0:
        yield ()
        return
    def rec(i, blocks):
        if i == n:
            yield tuple(tuple(sorted(b)) for b in blocks)
            return
        for j in range(len(blocks)):
            blocks[j].append(i)
            yield from rec(i + 1, blocks)
            blocks[j].pop()
        blocks.append([i])
        yield from rec(i + 1, blocks)
        blocks.pop()
    yield from rec(0, [])


def relation_to_blocks(rel, blocks):
    """Project tuples of a relation onto grouped coordinates."""
    out = set()
    for tup in rel:
        out.add(tuple(tuple(tup[i] for i in b) for b in blocks))
    return out


def block_domains(rel_blocks, m):
    doms = []
    for j in range(m):
        doms.append(sorted({t[j] for t in rel_blocks}))
    return doms


def gluing_closure(rel_blocks, r: int):
    """J_r(E): all tuples whose every r-coordinate projection lies in E's."""
    m = len(next(iter(rel_blocks))) if rel_blocks else 0
    if r >= m:
        return set(rel_blocks)
    doms = block_domains(rel_blocks, m)
    proj = []
    for idxs in combinations(range(m), r):
        p = {tuple(t[j] for j in idxs) for t in rel_blocks}
        proj.append((idxs, p))
    out = set()
    for tup in _product(doms):
        ok = True
        for idxs, p in proj:
            if tuple(tup[j] for j in idxs) not in p:
                ok = False
                break
        if ok:
            out.add(tup)
    return out


def _product(doms):
    if not doms:
        yield ()
        return
    for rest in _product(doms[1:]):
        for x in doms[0]:
            yield (x,) + rest


def gluing_order(rel_blocks):
    m = len(next(iter(rel_blocks))) if rel_blocks else 0
    if m == 0:
        return 0
    for r in range(1, m + 1):
        if gluing_closure(rel_blocks, r) == set(rel_blocks):
            return r
    return m


def maximal_box_certificate(rel_blocks):
    """Exact box-cover number certificate for parity-projected relations.

    Enumerates every box contained in the relation as a product of nonempty
    value subsets per block (all maximal boxes are found); verifies that the
    maximal boxes are pairwise disjoint and cover the relation, in which case
    beta equals their number (each box lies inside one maximal box).
    """
    m = len(next(iter(rel_blocks)))
    doms = block_domains(rel_blocks, m)
    # precompute bitmask of relation tuples per (block, value)
    tuples = sorted(rel_blocks)
    rel_mask = (1 << len(tuples)) - 1
    value_masks = {}
    for j in range(m):
        for v in doms[j]:
            mask = 0
            for i, t in enumerate(tuples):
                if t[j] == v:
                    mask |= 1 << i
            value_masks[(j, v)] = mask
    # enumerate boxes as product of nonempty subsets of each block domain
    boxes = []
    def rec(j, chosen, mask, prod):
        if j == m:
            # A product V_1 x ... x V_m is contained in rel iff all prod
            # combinations occur as relation tuples.
            if mask and bitcount(mask) == prod:
                boxes.append(tuple(chosen))
            return
        d = doms[j]
        for k in range(1, len(d) + 1):
            for sub in combinations(d, k):
                block_mask = 0
                for v in sub:
                    block_mask |= value_masks[(j, v)]
                m2 = mask & block_mask
                if m2 == 0:
                    continue
                rec(j + 1, chosen + [sub], m2, prod * len(sub))
    rec(0, [], rel_mask, 1)
    # maximal boxes: no other box strictly contains it coordinate-wise
    maximal = []
    for b in boxes:
        b_sets = [set(x) for x in b]
        is_max = True
        for c in boxes:
            if c == b:
                continue
            if all(set(c[j]) >= b_sets[j] for j in range(m)) and c != b:
                is_max = False
                break
        if is_max:
            maximal.append(b)
    # compute mask of each maximal box and check disjointness/cover
    mmasks = []
    for b in maximal:
        mask = rel_mask
        for j in range(m):
            block_mask = 0
            for v in b[j]:
                block_mask |= value_masks[(j, v)]
            mask &= block_mask
        mmasks.append(mask)
    disjoint = all((mmasks[i] & mmasks[j]) == 0
                   for i in range(len(mmasks)) for j in range(i + 1, len(mmasks)))
    union = 0
    for mask in mmasks:
        union |= mask
    covers = union == rel_mask
    if disjoint and covers:
        beta = len(maximal)
        cert_kind = "disjoint_maximal_boxes"
    else:
        # exact minimum set cover over all maximal boxes (small relations only)
        unique_masks = sorted(set(mmasks), key=lambda m: (-bitcount(m), m))
        best = len(unique_masks)

        def dfs(covered, chosen):
            nonlocal best
            if covered == rel_mask:
                best = min(best, chosen)
                return
            if chosen >= best:
                return
            rem = rel_mask & ~covered
            idx = (rem & -rem).bit_length() - 1
            cands = [m for m in unique_masks if (m >> idx) & 1]
            cands.sort(key=lambda m: bitcount(m & ~covered), reverse=True)
            for m in cands:
                dfs(covered | m, chosen + 1)

        dfs(0, 0)
        beta = best if union == rel_mask else None
        cert_kind = "exact_set_cover_search"
    return {
        "box_count_enumerated": len(boxes),
        "maximal_box_count": len(maximal),
        "maximal_boxes_disjoint": disjoint,
        "maximal_boxes_cover_relation": covers,
        "exact_box_cover_number": beta,
        "certificate_kind": cert_kind,
        "maximal_box_sizes": sorted(
            math.prod(len(x) for x in b) for b in maximal),
    }


def partition_invariants(rel, blocks):
    rel_blocks = relation_to_blocks(rel, blocks)
    ord_val = gluing_order(rel_blocks)
    cert = maximal_box_certificate(rel_blocks)
    return {
        "blocks": [list(b) for b in blocks],
        "projected_size": len(rel_blocks),
        "gluing_order": ord_val,
        "maximal_box_count": cert["maximal_box_count"],
        "box_cover_exact": cert["exact_box_cover_number"],
        "box_certificate_sound": cert["exact_box_cover_number"] is not None,
        "box_certificate_kind": cert["certificate_kind"],
    }


def parity_relation(n: int):
    return {tuple((m >> i) & 1 for i in range(n))
            for m in range(1 << n) if bitcount(m) % 2 == 0}


def interface_class_invariants(rel, n: int, arity_bound: int, block_bound: int):
    cands = []
    for blocks in set_partitions(n):
        if len(blocks) > block_bound:
            continue
        if any(len(b) > arity_bound for b in blocks):
            continue
        cands.append(partition_invariants(rel, blocks))
    if not cands:
        return {"empty_class": True, "ord": None, "beta": None, "witness_count": 0}
    ord_min = min(c["gluing_order"] for c in cands)
    beta_min = min(c["box_cover_exact"] for c in cands)
    return {
        "empty_class": False,
        "ord": ord_min,
        "beta": beta_min,
        "witness_count": len(cands),
        "all_certificates_sound": all(c["box_certificate_sound"] for c in cands),
        "attained_by": sorted({tuple(map(tuple, c["blocks"])) for c in cands
                               if c["gluing_order"] == ord_min
                               and c["box_cover_exact"] == beta_min}),
    }


def single_corner_relation():
    """E_5 = {(1,1),(1,2),(2,1)} (T7 single-corner relation)."""
    return {(1, 1), (1, 2), (2, 1)}


def join_loss_witness():
    """T7 (3,3) support incidence; exact support-multiplicity identity check."""
    X = {
        0: {0, 3, 4},
        1: {2, 5},
        2: {1, 5, 6},
    }
    Y = {
        0: {0, 1, 2},
        1: {3, 5},
        2: {4, 5, 6},
    }
    rho = {}
    for s in range(3):
        for t in range(3):
            if (s, t) == (2, 2):
                rho[(s, t)] = 6
            elif (s, t) == (1, 1) or (s, t) == (1, 2) or (s, t) == (2, 1):
                rho[(s, t)] = 5
            elif (s, t) == (0, 0):
                rho[(s, t)] = 0
            elif (s, t) == (0, 1):
                rho[(s, t)] = 3
            elif (s, t) == (0, 2):
                rho[(s, t)] = 4
            elif (s, t) == (1, 0):
                rho[(s, t)] = 2
            elif (s, t) == (2, 0):
                rho[(s, t)] = 1
    # charts present
    Q = sorted(set(rho.values()))
    E = {q: {p for p, qq in rho.items() if qq == q} for q in Q}
    A = {q: {p[0] for p in E[q]} for q in Q}
    Bq = {q: {p[1] for p in E[q]} for q in Q}
    direct_loss = sum(len({(s, t) for s in A[q] for t in Bq[q]} - E[q]) for q in Q)
    # support-intersection formula
    multiplicity = 0
    per_pair = {}
    for s in range(3):
        for t in range(3):
            inter = X[s] & Y[t]
            per_pair[f"{s},{t}"] = {"intersection": sorted(inter), "size": len(inter)}
            if (s, t) in rho:
                multiplicity += len(inter) - 1
            else:
                multiplicity += len(inter)
    # chart-wise L1 and pair-wise identity
    return {
        "rho": {f"{s},{t}": rho[(s, t)] for s in range(3) for t in range(3)},
        "E": {str(q): sorted(E[q]) for q in Q},
        "A": {str(q): sorted(A[q]) for q in Q},
        "B": {str(q): sorted(Bq[q]) for q in Q},
        "chartwise_join_loss": {str(q): len({(s, t) for s in A[q] for t in Bq[q]} - E[q])
                                for q in Q},
        "direct_sum_L1": direct_loss,
        "support_multiplicity_sum": multiplicity,
        "pair_intersections": per_pair,
        "L1_identity_holds": direct_loss == multiplicity,
        "L1_equals_one": direct_loss == 1,
        "L1_and_L2_violated_at_2_2": len(X[2] & Y[2]) > 1,
    }


def parity_literal_configuration_dictionary():
    """T7 dictionary: join loss vs conflict order rho vs prime multiplicity."""
    n = 3
    rel = parity_relation(n)
    # literal configuration family: partial assignments extending to a tuple
    literals = [(i, b) for i in range(n) for b in (0, 1)]
    lit_index = {lit: k for k, lit in enumerate(literals)}
    configs = set()
    for tup in rel:
        for mask in range(1 << n):
            # partial assignment: coordinate i fixed to tup[i] iff bit i set
            cmask = 0
            for i in range(n):
                if (mask >> i) & 1:
                    cmask |= 1 << lit_index[(i, tup[i])]
            configs.add(cmask)
    # minimal forbidden sets
    mf = minimal_forbidden_dp(sorted(configs), len(literals))
    rho_conflict = max((bitcount(f) for f in mf), default=0)
    # prime multiplicity: every singleton literal is a configuration
    singleton_present = all((1 << k) in configs for k in range(len(literals)))
    beta, primes = prime_multiplicity(sorted(configs), len(literals))
    # join loss
    J1 = {(x0, x1, x2) for x0 in (0, 1) for x1 in (0, 1) for x2 in (0, 1)}
    join_loss = len(J1 - rel)
    return {
        "literal_count": len(literals),
        "configuration_count": len(configs),
        "minimal_forbidden_count": len(mf),
        "minimal_forbidden_size_distribution": sorted([list(x) for x in Counter(bitcount(f) for f in mf).items()]),
        "conflict_order_rho": rho_conflict,
        "all_singleton_literals_configurations": singleton_present,
        "prime_multiplicity_all_one": all(v == 1 for v in beta.values()),
        "prime_multiplicity_values": sorted(set(beta.values())),
        "join_loss_L1": join_loss,
        "relation_size": len(rel),
        "J1_size": len(J1),
    }
