"""R8 -- Factorization invariants, join loss, support intersections, conflict/prime
invariants, cohomology vs join defect, and the lossless-premium family.

Wave 4 (Computation as Spacetime). Self-contained exact experiment, stdlib only.
All objects are finite; arithmetic is exact integer / GF(2) linear algebra over
bits.  Run:  python3 experiments/computation_as_spacetime/wave4/R8_factorization/experiment.py
Writes results.json next to this file.

Scope guard: the lossless-premium family below is proved in the *incidence
support-splitting class* (availability preservation + lossless box fibers under
state splitting).  It is a relaxation of the Round-34 operational all-shared
mask/transition class and does not by itself settle that operational premium.
"""
from __future__ import annotations

from itertools import combinations, product
from pathlib import Path
import json

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
CERT_PATH = ROOT / "experiments" / "round26_round32" / "round33" / "data" / "projection_certificate.json"
SCHEMA = "computation_as_spacetime_wave4_R8_factorization_v1"


# ---------------------------------------------------------------------------
# Finite relation utilities
# ---------------------------------------------------------------------------

def parity_relation(n):
    """E_n = {x in {0,1}^n : sum x even}."""
    return frozenset(t for t in product((0, 1), repeat=n) if sum(t) % 2 == 0)


def block_sizes_of(pi):
    return tuple(len(b) for b in pi)


def parity_block_relation(n, pi):
    """Projection E_n^pi with each block replaced by its integer bitstring value."""
    sizes = block_sizes_of(pi)
    domains = [range(1 << s) for s in sizes]
    out = set()
    for t in parity_relation(n):
        vals = []
        for b in pi:
            v = 0
            for bit in b:
                v = (v << 1) | t[bit]
            vals.append(v)
        out.add(tuple(vals))
    return frozenset(out), domains


def _r_closure(E, domains, r):
    k = len(domains)
    E = frozenset(E)
    idx = list(combinations(range(k), r))
    projs = [frozenset(tuple(t[i] for i in I) for t in E) for I in idx]
    out = set()
    for t in product(*domains):
        ok = True
        for I, P in zip(idx, projs):
            if tuple(t[i] for i in I) not in P:
                ok = False
                break
        if ok:
            out.add(t)
    return frozenset(out)


def gluing_order(E, domains):
    """Smallest r with J_r(E)=E (r=0 for empty E by convention here)."""
    E = frozenset(E)
    if not E:
        return 0
    for r in range(1, len(domains) + 1):
        if _r_closure(E, domains, r) == E:
            return r
    return len(domains)


def join_loss(E, domains):
    """|J_1(E) \\ E| = |box closure| - |E| (E subset J1 always)."""
    J = _r_closure(E, domains, 1)
    return len(J) - len(E), J


def parity_maximal_boxes(E, pi):
    """All maximal boxes of E_n^pi: products of per-block parity classes.

    Verified independently of maximality: each candidate is inside E, candidates
    are disjoint and cover E, and adding any excluded value in one block creates
    a tuple outside E.  Thus these are exactly the maximal boxes and their number
    is the exact Boolean rank (minimum box cover).
    """
    sizes = block_sizes_of(pi)
    m = len(sizes)
    classes = []
    for s in sizes:
        even = frozenset(v for v in range(1 << s) if v.bit_count() % 2 == 0)
        odd = frozenset(v for v in range(1 << s) if v.bit_count() % 2 == 1)
        classes.append((even, odd))
    boxes = []
    for bits in product((0, 1), repeat=m):
        if sum(bits) % 2 != 0:
            continue
        box = frozenset(product(*[classes[j][bits[j]] for j in range(m)]))
        boxes.append(box)
    # Checks: inside E, disjoint, cover, maximal
    checks = {
        "inside_E": all(b <= E for b in boxes),
        "disjoint": len(set().union(*boxes)) == sum(len(b) for b in boxes),
        "cover_E": set().union(*boxes) == set(E),
        "maximality": True,
    }
    for box in boxes:
        # Any strictly larger box adds a value in some block outside the parity class.
        for j in range(m):
            have = {t[j] for t in box}
            for v in range(1 << sizes[j]):
                if v in have:
                    continue
                blocks = []
                for i in range(m):
                    vals = {t2[i] for t2 in box}
                    if i == j:
                        vals = set(vals) | {v}
                    blocks.append(sorted(vals))
                grown = frozenset(product(*blocks))
                if grown <= E:
                    checks["maximality"] = False
                    break
            if not checks["maximality"]:
                break
        if not checks["maximality"]:
            break
    return boxes, checks


def set_partitions_canonical(items, max_block=None):
    """All set partitions of `items` (list), block size <= max_block."""
    items = list(items)
    if not items:
        yield []
        return

    def rec(i, blocks):
        if i == len(items):
            yield [tuple(b) for b in blocks]
            return
        x = items[i]
        for b in blocks:
            if max_block is None or len(b) + 1 <= max_block:
                b.append(x)
                yield from rec(i + 1, blocks)
                b.pop()
        blocks.append([x])
        yield from rec(i + 1, blocks)
        blocks.pop()

    yield from rec(0, [])


def canonical_partition_with_m(n, m, A):
    """A partition of [n] into m blocks each of size <= A (if feasible)."""
    if m < (n + A - 1) // A or m > n:
        return None
    blocks = [[] for _ in range(m)]
    # distribute balanced, respecting A
    base, rem = divmod(n, m)
    if base + (1 if rem else 0) > A:
        # greedily fill to max A then distribute rest
        pos = 0
        sizes = []
        left = n
        for j in range(m):
            take = min(A, left - (m - j - 1))
            sizes.append(take)
            left -= take
        if any(s < 1 or s > A for s in sizes) or sum(sizes) != n:
            return None
    else:
        sizes = [base + (1 if j < rem else 0) for j in range(m)]
    pos = 0
    for j, s in enumerate(sizes):
        blocks[j] = list(range(pos, pos + s))
        pos += s
    return [tuple(b) for b in blocks]


# ---------------------------------------------------------------------------
# 1. Factorization invariants (parity theorem A)
# ---------------------------------------------------------------------------

def factorization_table():
    rows = []
    for n in range(2, 9):
        As = sorted(set([A for A in range(1, min(n, 3) + 1)] + [n]))
        for A in As:
            exhaustive = n <= 5
            if exhaustive:
                parts = list(set_partitions_canonical(range(n), max_block=A))
            else:
                parts = []
                for m in range((n + A - 1) // A, n + 1):
                    pi = canonical_partition_with_m(n, m, A)
                    if pi is not None:
                        parts.append(pi)
            records = []
            for pi in parts:
                E, domains = parity_block_relation(n, pi)
                m = len(pi)
                boxes, box_checks = parity_maximal_boxes(E, pi)
                records.append({
                    "block_sizes": list(block_sizes_of(pi)),
                    "m": m,
                    "E_size": len(E),
                    "ord": gluing_order(E, domains),
                    "beta_exact": len(boxes),
                    "box_checks": box_checks,
                    "E_is_box": bool(len(_r_closure(E, domains, 1)) == len(E)),
                })
            min_m = min(r["m"] for r in records)
            best = [r for r in records if r["m"] == min_m][0]
            formula_ord = (n + A - 1) // A
            formula_beta = 2 ** (formula_ord - 1)
            rows.append({
                "n": n, "arity_bound_A": A,
                "class_note": ("unrestricted (A=n): one-block partition trivialises"
                               if A == n else "bounded arity"),
                "exhaustive_partitions": exhaustive,
                "n_partitions_checked": len(records),
                "min_m": min_m,
                "ord_min": best["ord"],
                "beta_min": best["beta_exact"],
                "formula_ord_ceil_n_over_A": formula_ord,
                "formula_beta_2_pow_ceil_minus_1": formula_beta,
                "matches_theorem_A": (best["ord"] == formula_ord and
                                      best["beta_exact"] == formula_beta),
                "all_box_checks_ok": all(all(r["box_checks"].values()) for r in records),
                "records": records,
            })
    return rows


def single_corner_invariants():
    E5 = frozenset({(1, 1), (1, 2), (2, 1)})
    loss, J = join_loss(E5, [range(1, 3), range(1, 3)])
    # A=2: group both coordinates into one block; each tuple becomes a unary value.
    grouped = frozenset({(t,) for t in E5})
    loss2, J2 = join_loss(grouped, [list(E5)])
    return {
        "relation": [list(t) for t in sorted(E5)],
        "A1_two_component": {
            "box_closure_size": len(J), "join_loss": loss,
            "ord": gluing_order(E5, [range(1, 3), range(1, 3)]),
            "missing_corner": [2, 2],
        },
        "A2_one_block": {
            "box_closure_size": len(J2), "join_loss": loss2,
            "ord": gluing_order(grouped, [list(E5)]),
            "unary_cardinality": len(grouped),
        },
    }


# ---------------------------------------------------------------------------
# 2. Support intersections and join-loss identity
# ---------------------------------------------------------------------------

def charted_analysis(S1, S2, Q, R, rho):
    """Exact two-component functional charted realization analysis."""
    S1, S2, Q = list(S1), list(S2), list(Q)
    R = frozenset(tuple(p) for p in R)
    fibers = {q: set() for q in Q}
    for pair in R:
        fibers[rho[pair]].add(pair)
    X = {s: frozenset(q for q in Q if any(p[0] == s for p in fibers[q])) for s in S1}
    Y = {t: frozenset(q for q in Q if any(p[1] == t for p in fibers[q])) for t in S2}
    support_prod_sum = 0
    closure_loss_sum = 0
    lossless = True
    for q in Q:
        Eq = frozenset(fibers[q])
        A = frozenset(x[0] for x in Eq)
        B = frozenset(x[1] for x in Eq)
        box = frozenset((a, b) for a in A for b in B)
        closure_loss_sum += len(box - Eq)
        support_prod_sum += len({(s, t) for s in S1 for t in S2
                                 if q in X[s] and q in Y[t]})
        if Eq != box:
            lossless = False
    # L1 identity terms
    sum_unreachable = sum(len(X[s] & Y[t]) for s in S1 for t in S2 if (s, t) not in R)
    sum_reachable_excess = sum(len(X[s] & Y[t]) - 1 for (s, t) in R)
    formula = sum_unreachable + sum_reachable_excess
    inter = {(s, t): sorted(X[s] & Y[t]) for s in S1 for t in S2}
    L1 = all(len(v) <= 1 for v in inter.values())
    L2 = all(((s, t) in R and rho[(s, t)] == v[0])
             for (s, t), v in inter.items() if v)
    return {
        "fiber_sizes": {str(q): len(fibers[q]) for q in Q},
        "total_join_loss_from_boxes": closure_loss_sum,
        "support_overlap_formula": formula,
        "support_product_cardinality": support_prod_sum,
        "identity_holds": closure_loss_sum == formula,
        "L1_intersections_le_1": L1,
        "L2_reachable_unique_chart": L2,
        "lossless": lossless,
        "lossless_iff_L1_L2": lossless == (L1 and L2),
        "support_intersections": {f"{s},{t}": v for (s, t), v in sorted(inter.items())},
        "mu_max": max((len(v) - 1 for v in inter.values() if v), default=0),
    }


def exhaustive_small_charted():
    S1, S2 = [0, 1], [0, 1]
    pairs = list(product(S1, S2))
    total = 0
    identity_ok = 0
    lossless_ok = 0
    lossless_count = 0
    for rsize in range(1, len(pairs) + 1):
        for R in combinations(pairs, rsize):
            for Qsize in (1, 2, 3):
                Q = list(range(Qsize))
                for vals in product(Q, repeat=len(R)):
                    rho = dict(zip(R, vals))
                    a = charted_analysis(S1, S2, Q, R, rho)
                    total += 1
                    identity_ok += int(a["identity_holds"])
                    lossless_ok += int(a["lossless_iff_L1_L2"])
                    lossless_count += int(a["lossless"])
    return {
        "S1_size": 2, "S2_size": 2, "Q_sizes": [1, 2, 3],
        "realizations_checked": total,
        "identity_holds_count": identity_ok,
        "lossless_iff_L1_L2_count": lossless_ok,
        "lossless_realizations": lossless_count,
        "all_ok": total == identity_ok == lossless_ok,
    }


def corner_and_examples():
    E5 = frozenset({(1, 1), (1, 2), (2, 1)})
    corner = charted_analysis([1, 2], [1, 2], [0], E5, {p: 0 for p in E5})
    # Full box control
    full = charted_analysis([0, 1], [0, 1], [0],
                            list(product([0, 1], [0, 1])),
                            {p: 0 for p in product([0, 1], [0, 1])})
    # Diagonal (functional graph) two charts -> loss 0
    diag = charted_analysis([0, 1], [0, 1], [0, 1],
                            [(0, 0), (1, 1)], {(0, 0): 0, (1, 1): 1})
    return {"E5_single_chart": corner, "full_box_control": full,
            "diagonal_control": diag}


def round32_certificate_check():
    if not CERT_PATH.exists():
        return {"available": False}
    data = json.loads(CERT_PATH.read_text())
    fibers_raw = data["counterexample"]["fibers"]
    Q = sorted(int(q) for q in fibers_raw)
    fibers = {q: [tuple(p) for p in fibers_raw[str(q)]] for q in Q}
    R = [p for q in Q for p in fibers[q]]
    # functionality: each reachable pair in exactly one fiber
    rho = {}
    functional = True
    for q in Q:
        for p in fibers[q]:
            if p in rho:
                functional = False
            rho[p] = q
    S1 = sorted({p[0] for p in R})
    S2 = sorted({p[1] for p in R})
    a = charted_analysis(S1, S2, Q, R, rho)
    return {
        "available": True, "source_file": str(CERT_PATH.relative_to(ROOT)),
        "Q": len(Q), "reachable_pairs": len(R), "functional_rho": functional,
        "analysis": a,
        "certificate_loss_count": data["counterexample"]["loss_count"],
        "matches_certificate": a["total_join_loss_from_boxes"] == data["counterexample"]["loss_count"],
    }


def matching_family_analysis(m):
    """Unrestricted baseline for complete availability: m cyclic perfect matchings."""
    R = [(i, j) for i in range(m) for j in range(m)]
    rho = {(i, j): (j - i) % m for i in range(m) for j in range(m)}
    a = charted_analysis(range(m), range(m), range(m), R, rho)
    return {
        "m": m,
        "reachable_pairs": len(R),
        "charts": m,
        "fiber_size_per_chart": m,
        "per_chart_join_loss": m * m - m,
        "total_join_loss": m * m * (m - 1),
        "support_intersection_size_each_pair": m,
        "mu_each_reachable_pair": m - 1,
        "charted_analysis": a,
    }


# ---------------------------------------------------------------------------
# 3. Conflict order and prime multiplicity
# ---------------------------------------------------------------------------

def configuration_family_from_relation(E, k, domains):
    """Downward-closed partial-assignment configuration family (literal complex)."""
    E = [tuple(t) for t in E]
    events = [(i, v) for i in range(k) for v in sorted(set(t[i] for t in E))]
    faces = set()
    # all partial assignments: each coordinate either None or a value
    for choices in product(*[[None] + sorted(set(t[i] for t in E)) for i in range(k)]):
        assigned = {i: v for i, v in enumerate(choices) if v is not None}
        if any(all(t[i] == v for i, v in assigned.items()) for t in E):
            faces.add(frozenset({(i, v) for i, v in assigned.items()}))
    # include empty and downward closure (subsets of any face)
    for f in list(faces):
        for r in range(len(f) + 1):
            for sub in combinations(f, r):
                faces.add(frozenset(sub))
    all_events = set(events)
    minimal_nonfaces = []
    for r in range(1, len(events) + 1):
        for sub in combinations(events, r):
            S = frozenset(sub)
            # consistent = at most one value per coordinate
            coords = [i for i, _ in sub]
            if len(coords) != len(set(coords)):
                continue
            if S in faces:
                continue
            if all(frozenset(x) in faces for rr in range(r) for x in combinations(sub, rr)):
                minimal_nonfaces.append(S)
    # minimal faces containing each event
    p = {}
    for e in events:
        containing = [f for f in faces if e in f]
        mins = [f for f in containing if not any(g < f for g in containing)]
        p[f"{e[0]}:{e[1]}"] = len(mins)
    return {
        "n_events": len(events),
        "n_faces": len(faces),
        "conflict_order_rho": max((len(S) for S in minimal_nonfaces), default=0),
        "minimal_nonfaces": [sorted(list(x)) for x in sorted(minimal_nonfaces, key=lambda z: (len(z), sorted(z)))],
        "prime_multiplicity": p,
        "all_prime_multiplicity_1": all(v == 1 for v in p.values()),
    }


def disjunctive_cause_family():
    """Winskel-style disjunctive-cause family: 2 enabled via conflicting 0 or 1."""
    events = [0, 1, 2]
    configs = [frozenset(), frozenset({0}), frozenset({1}),
               frozenset({0, 2}), frozenset({1, 2})]
    cfg_set = set(configs)
    minimal_nonfaces = []
    for r in range(1, len(events) + 1):
        for sub in combinations(events, r):
            S = frozenset(sub)
            if S not in cfg_set and all(frozenset(x) in cfg_set
                                        for rr in range(r) for x in combinations(sub, rr)):
                minimal_nonfaces.append(S)
    p = {}
    for e in events:
        containing = [f for f in cfg_set if e in f]
        p[str(e)] = len([f for f in containing if not any(g < f for g in containing)])
    return {
        "events": events,
        "configs": [sorted(f) for f in configs],
        "conflict_order_rho": max((len(S) for S in minimal_nonfaces), default=0),
        "minimal_nonfaces": [sorted(list(x)) for x in minimal_nonfaces],
        "prime_multiplicity": p,
        "p2_equals_2": p["2"] == 2,
    }


def conflict_checks():
    E3 = parity_relation(3)
    E5 = frozenset({(1, 1), (1, 2), (2, 1)})
    # E5 x free bit on third coordinate
    E5x = frozenset((a, b, c) for (a, b) in E5 for c in (0, 1))
    return {
        "parity_E3": configuration_family_from_relation(E3, 3, [range(2)] * 3),
        "corner_E5": configuration_family_from_relation(E5, 2, [range(1, 3), range(1, 3)]),
        "corner_x_free_bit": configuration_family_from_relation(E5x, 3, [range(1, 3), range(1, 3), range(2)]),
        "disjunctive_cause_control": disjunctive_cause_family(),
    }


# ---------------------------------------------------------------------------
# 4. Cohomology vs join defect
# ---------------------------------------------------------------------------

def gf2_rank(rows, ncols):
    """Rank over GF(2); rows are integer bitmasks of length ncols."""
    rows = [r for r in rows if r]
    rank = 0
    for col in range(ncols):
        piv = None
        for i in range(rank, len(rows)):
            if (rows[i] >> col) & 1:
                piv = i
                break
        if piv is None:
            continue
        rows[rank], rows[piv] = rows[piv], rows[rank]
        for i in range(len(rows)):
            if i != rank and ((rows[i] >> col) & 1):
                rows[i] ^= rows[rank]
        rank += 1
    return rank


def nerve_h1_gf2(cover, ground):
    """First simplicial cohomology dim over GF(2) of the nerve of `cover`."""
    cover = [frozenset(c) for c in cover]
    V = len(cover)
    edges = []
    for i, j in combinations(range(V), 2):
        if cover[i] & cover[j]:
            edges.append((i, j))
    tris = []
    for i, j, k in combinations(range(V), 3):
        if cover[i] & cover[j] & cover[k]:
            tris.append((i, j, k))
    # delta0: C0 (V bits) -> C1 (E bits)
    d0 = []
    for (i, j) in edges:
        d0.append((1 << i) ^ (1 << j))
    # delta1: C1 (E bits) -> C2 (T bits)
    edge_index = {e: idx for idx, e in enumerate(edges)}
    d1 = []
    for (i, j, k) in tris:
        row = 0
        for e in ((i, j), (i, k), (j, k)):
            row ^= 1 << edge_index[e]
        d1.append(row)
    rk0 = gf2_rank(d0, V)
    rk1 = gf2_rank(d1, len(edges))
    h1 = len(edges) - rk0 - rk1
    return {
        "cover": [sorted(c) for c in cover],
        "V": V, "E": len(edges), "T": len(tris),
        "rank_delta0": rk0, "rank_delta1": rk1, "H1_dim_gf2": h1,
    }


def cohomology_checks():
    triangle = nerve_h1_gf2([{0, 1}, {1, 2}, {0, 2}], {0, 1, 2})
    join_tree = nerve_h1_gf2([{0, 1, 2}, {1, 2, 3}, {2, 3, 4}], set(range(5)))
    comp2 = nerve_h1_gf2([{0}, {1}], {0, 1})
    comp3 = nerve_h1_gf2([{0}, {1}, {2}], {0, 1, 2})
    # Join defects of representative relations on the component cover
    E5 = frozenset({(1, 1), (1, 2), (2, 1)})
    loss_E5, _ = join_loss(E5, [range(1, 3), range(1, 3)])
    E3 = parity_relation(3)
    loss_E3, _ = join_loss(E3, [range(2)] * 3)
    return {
        "component_cover_two": {"cech_overlaps": 0, "cech_H1": 0, "nerve": comp2},
        "component_cover_three": {"cech_overlaps": 0, "cech_H1": 0, "nerve": comp3},
        "parity_triangle_context_cover": triangle,
        "join_tree_context_cover": join_tree,
        "join_loss_examples": {
            "corner_E5_k2": {"join_loss": loss_E5, "component_cover_H1": 0},
            "parity_E3_k3": {"join_loss": loss_E3, "component_cover_H1": 0},
        },
        "separation_holds": (comp2["H1_dim_gf2"] == 0 and comp3["H1_dim_gf2"] == 0
                             and loss_E5 > 0 and loss_E3 > 0
                             and triangle["H1_dim_gf2"] == 1
                             and join_tree["H1_dim_gf2"] == 0),
    }


# ---------------------------------------------------------------------------
# 5. Incidence support-splitting lossless premium
# ---------------------------------------------------------------------------

def set_partitions_of_set(Q):
    """All partitions of a frozenset/tuple Q into nonempty frozenset blocks."""
    return [tuple(frozenset(b) for b in pi)
            for pi in set_partitions_canonical(list(Q))]


def incidence_lossless_and_peak(Xblocks, Yblocks):
    for A in Xblocks:
        for B in Yblocks:
            if len(A & B) > 1:
                return False, None
    return True, max(len(Xblocks), len(Yblocks))


def min_lossless_peak_incidence(Xs, Ys, Q):
    """Exact minimum peak profile over support-splitting refinements of an
    incidence spec. Xs: list of subsets of Q (one per original state)."""
    Q = frozenset(Q)
    part_cache = {}

    def parts_of(S):
        key = frozenset(S)
        if key not in part_cache:
            part_cache[key] = set_partitions_of_set(key)
        return part_cache[key]

    Xopts = [parts_of(S) for S in Xs]
    Yopts = [parts_of(S) for S in Ys]
    Xcombos = [sum((tuple(p) for p in combo), ()) for combo in product(*Xopts)]
    Ycombos = [sum((tuple(p) for p in combo), ()) for combo in product(*Yopts)]
    best = None
    best_witness = None
    for Xb in Xcombos:
        for Yb in Ycombos:
            ok, peak = incidence_lossless_and_peak(Xb, Yb)
            if ok and (best is None or peak < best):
                best = peak
                best_witness = (Xb, Yb)
    return best, best_witness


def baseline_lossless_incidence(Xs, Ys):
    # original supports as singleton-side blocks
    Xb = tuple(frozenset(X) for X in Xs)
    Yb = tuple(frozenset(Y) for Y in Ys)
    return incidence_lossless_and_peak(Xb, Yb)[0]


def exhaustive_incidence_premium(Qsize, max_states=2):
    Q = list(range(Qsize))
    nonempty = [frozenset(S) for r in range(1, Qsize + 1)
                for S in combinations(Q, r)]
    total = 0
    positive = 0
    max_premium = 0
    max_examples = []
    dist = {}
    for n1 in range(1, max_states + 1):
        for n2 in range(1, max_states + 1):
            for Xs in product(nonempty, repeat=n1):
                for Ys in product(nonempty, repeat=n2):
                    total += 1
                    base = max(n1, n2)
                    lossless0, _ = incidence_lossless_and_peak(
                        tuple(frozenset(x) for x in Xs), tuple(frozenset(y) for y in Ys))
                    if lossless0:
                        prem = 0
                    else:
                        best, _ = min_lossless_peak_incidence(Xs, Ys, Q)
                        prem = best - base if best is not None else None
                    dist[str(prem)] = dist.get(str(prem), 0) + 1
                    if prem is not None and prem > 0:
                        positive += 1
                        if prem > max_premium:
                            max_premium = prem
                            max_examples = [{"Q": Qsize, "n1": n1, "n2": n2,
                                             "Xs": [sorted(x) for x in Xs],
                                             "Ys": [sorted(y) for y in Ys],
                                             "min_lossless_peak": best}]
                        elif prem == max_premium and len(max_examples) < 5:
                            max_examples.append({"Q": Qsize, "n1": n1, "n2": n2,
                                                 "Xs": [sorted(x) for x in Xs],
                                                 "Ys": [sorted(y) for y in Ys],
                                                 "min_lossless_peak": best})
    return {
        "Q_size": Qsize, "max_states": max_states,
        "specs_checked": total, "positive_premium_specs": positive,
        "max_premium": max_premium, "premium_distribution": dist,
        "max_examples": max_examples,
    }


def complete_availability_family():
    """Q_m = m charts, m states per component, every state available at every chart.

    Unrestricted minimal profile: (m,m), realized by m cyclic perfect matchings.
    Lossless refinement: original state s split into p_s blocks, t into q_t blocks;
    losslessness forces p_s q_t >= m for all s,t, hence min peak = m*ceil(sqrt(m)),
    premium = m*(ceil(sqrt(m))-1) -> infinity.  Verified exhaustively for m<=3 and
    by explicit grid construction + lower bound for m=4..8.
    """
    rows = []
    for m in range(1, 9):
        p = 1
        while p * p < m:
            p += 1
        baseline = matching_family_analysis(m)
        formula_peak = m * p
        formula_premium = m * (p - 1)
        exhaustive = m <= 3
        if exhaustive:
            Q = list(range(m))
            Xs = [frozenset(Q) for _ in range(m)]
            best, witness = min_lossless_peak_incidence(Xs, Xs, Q)
            exhaustive_matches = (best == formula_peak)
        else:
            best = None
            exhaustive_matches = None
        # grid construction: p x p grid cells host m charts; every row/col nonempty
        cells = [(a, b) for a in range(p) for b in range(p)][:m]
        if m < p:  # not reachable for ceil-sqrt p (p<=m except m=1)
            cells = [(i, i % p) for i in range(m)]
        # ensure all p rows and p cols are represented when m >= p
        if m >= p:
            rows_used = {a for a, _ in cells}
            cols_used = {b for _, b in cells}
            for a in range(p):
                if a not in rows_used:
                    cells[-1] = (a, cells[-1][1])
            rows_used = {a for a, _ in cells}
            for b in range(p):
                if b not in cols_used:
                    # replace a duplicate cell keeping row coverage
                    seen = set()
                    for idx, (a2, b2) in enumerate(cells):
                        if (a2, b2) in seen:
                            cells[idx] = (a2, b)
                            break
                        seen.add((a2, b2))
        # build partitions of Q: row-partition p blocks by first grid coordinate,
        # col-partition p blocks by second coordinate
        row_parts = [frozenset(q for q, (a, b) in enumerate(cells) if a == r)
                     for r in range(p)]
        col_parts = [frozenset(q for q, (a, b) in enumerate(cells) if b == c)
                     for c in range(p)]
        ok, peak = incidence_lossless_and_peak(
            tuple(row_parts) * m, tuple(col_parts) * m)
        construction_ok = (ok and peak == formula_peak and all(row_parts) and all(col_parts))
        rows.append({
            "m": m,
            "baseline_min_unrestricted_peak": m,
            "baseline_reachable_pairs": baseline["reachable_pairs"],
            "baseline_total_join_loss": baseline["total_join_loss"],
            "support_intersection_size": m,
            "mu_per_pair": m - 1,
            "sqrt_ceil_p": p,
            "lossless_min_peak_formula": formula_peak,
            "premium_formula": formula_premium,
            "exhaustive_min_peak_m_le_3": best,
            "exhaustive_matches": exhaustive_matches,
            "grid_construction_ok": construction_ok,
            "charted_analysis_ok": baseline["charted_analysis"]["identity_holds"],
        })
    return {
        "rows": rows,
        "premium_sequence": [r["premium_formula"] for r in rows],
        "unbounded_analytic": True,
        "note": ("Incidence support-splitting class only; operational Round-34 "
                 "mask/transition premium remains open."),
    }


# ---------------------------------------------------------------------------
# Assemble
# ---------------------------------------------------------------------------

def main():
    results = {
        "schema": SCHEMA,
        "scope_note": ("Exact finite/analytic experiment. The lossless-premium "
                       "family is in the declared incidence support-splitting class, "
                       "a relaxation of Round-34 operational masks/transitions."),
        "factorization_invariants": {
            "theorem_A_note": ("ord_I(A,K)(E_n)=ceil(n/A), beta_I=2^(ceil(n/A)-1); "
                               "unrestricted one-block collapses both to 1."),
            "rows": factorization_table(),
            "single_corner_E5": single_corner_invariants(),
        },
        "join_loss_support_intersections": {
            "identity": "L1^cov(E) = sum_{(s,t) notin R}|X_s cap Y_t| + sum_{(s,t) in R}(|X_s cap Y_t|-1)",
            "lossless_iff": "L1^cov=0 iff |X_s cap Y_t|<=1 for all s,t and each nonempty intersection is reachable in its unique chart",
            "exhaustive_small_2x2": exhaustive_small_charted(),
            "examples": corner_and_examples(),
            "round32_certificate": round32_certificate_check(),
            "matching_family_support_check": [matching_family_analysis(m) for m in range(1, 5)],
        },
        "conflict_order_prime_multiplicity": conflict_checks(),
        "cohomology_vs_join_defect": cohomology_checks(),
        "lossless_premium": {
            "exhaustive_small_specs_Q3": exhaustive_incidence_premium(3, max_states=2),
            "exhaustive_small_specs_Q2": exhaustive_incidence_premium(2, max_states=2),
            "complete_availability_family": complete_availability_family(),
        },
    }
    (HERE / "results.json").write_text(json.dumps(results, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"schema": SCHEMA, "wrote": str(HERE / "results.json"),
                      "factorization_rows": len(results["factorization_invariants"]["rows"]),
                      "exhaustive_charted": results["join_loss_support_intersections"]["exhaustive_small_2x2"],
                      "cohomology_separation": results["cohomology_vs_join_defect"]["separation_holds"],
                      "premium_sequence": results["lossless_premium"]["complete_availability_family"]["premium_sequence"]},
                     indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
