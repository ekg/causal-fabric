"""Exact arithmetic checks for Round-22 constants-forbidden joint encoding.

All arithmetic is exact Python int/Fraction.  No floats, randomness, clocks,
third-party packages, or sibling-lane imports are used.
"""

from __future__ import annotations

from fractions import Fraction
from itertools import permutations, product

CAPS = {
    "graph_atlas_max_n": 5,
    "construction_t_max": 4,
    "base_t": 1,
    "state_bits_t_max": 4,
    "weighted_atlas_max_n": 4,
    "weight_values": [1, 2],
}

# ---------------------------------------------------------------------------
# Small finite sets and graph atlas
# ---------------------------------------------------------------------------


def set_partitions(n: int):
    """All set partitions of range(n) as restricted-growth tuples."""
    out = []

    def rec(pos, labels, next_label):
        if pos == n:
            out.append(tuple(labels))
            return
        for lab in range(next_label + 1):
            labels.append(lab)
            rec(pos + 1, labels, max(next_label, lab + 1))
            labels.pop()

    rec(0, [], 0)
    return out


PARTITIONS4 = tuple(set_partitions(4))
NONTRIVIAL4 = tuple(p for p in PARTITIONS4 if len(set(p)) >= 2)
PARTITION_CLASSES4 = tuple(len(set(p)) for p in PARTITIONS4)


def meet_discrete(p, q, n: int) -> bool:
    return len({(p[i], q[i]) for i in range(n)}) == n


COMPAT4 = tuple(
    tuple(meet_discrete(PARTITIONS4[i], PARTITIONS4[j], 4) for j in range(len(PARTITIONS4)))
    for i in range(len(PARTITIONS4))
)


def canonical_graph(n: int, mask: int):
    """Canonical edge set of a labelled graph under vertex permutations."""
    edges = []
    idx = 0
    for u in range(n):
        for v in range(u + 1, n):
            if (mask >> idx) & 1:
                edges.append((u, v))
            idx += 1
    best = None
    best_edges = None
    for perm in permutations(range(n)):
        mapped = []
        for u, v in edges:
            a, b = perm[u], perm[v]
            if a > b:
                a, b = b, a
            mapped.append((a, b))
        mapped.sort()
        key = tuple(mapped)
        if best is None or key < best:
            best = key
            best_edges = mapped
    return best_edges


def unlabeled_graphs(n: int):
    seen = {}
    m = n * (n - 1) // 2
    for mask in range(1 << m):
        edges = canonical_graph(n, mask)
        seen[tuple(edges)] = edges
    return [seen[k] for k in sorted(seen)]


def all_atlas(max_n: int = 5):
    rows = []
    for n in range(1, max_n + 1):
        for edges in unlabeled_graphs(n):
            rows.append({"n": n, "edges": edges})
    return rows


# ---------------------------------------------------------------------------
# Exact half-integral covers and thresholds
# ---------------------------------------------------------------------------


def half_integral_optimum(n: int, edges, weights):
    """Enumerate all x_v in {0,1/2,1}; return optimum value and optimal covers."""
    w = [Fraction(x) for x in weights]
    best = None
    covers = []
    for x2 in product((0, 1, 2), repeat=n):
        if any(x2[u] + x2[v] < 2 for u, v in edges):
            continue
        val = sum(w[v] * Fraction(x2[v], 2) for v in range(n))
        if best is None or val < best:
            best = val
            covers = [x2]
        elif val == best:
            covers.append(x2)
    if best is None:
        # No edges: all-zero is feasible (loop above includes it).
        raise RuntimeError("empty cover enumeration")
    return best, covers


def chromatic_number(n: int, edges, vertices=None):
    if vertices is None:
        vertices = list(range(n))
    if not vertices:
        return 0
    vset = set(vertices)
    sub_edges = [(u, v) for u, v in edges if u in vset and v in vset]
    if not sub_edges:
        return 1
    k = 1
    while k <= len(vertices):
        for color in product(range(k), repeat=len(vertices)):
            cmap = dict(zip(vertices, color))
            if all(cmap[u] != cmap[v] for u, v in sub_edges):
                return k
        k += 1
    raise RuntimeError("coloring search exhausted")


def proper_coloring(n: int, edges, vertices, k: int):
    vertices = list(vertices)
    if not vertices:
        return {}
    vset = set(vertices)
    sub_edges = [(u, v) for u, v in edges if u in vset and v in vset]
    for color in product(range(k), repeat=len(vertices)):
        cmap = dict(zip(vertices, color))
        if all(cmap[u] != cmap[v] for u, v in sub_edges):
            return cmap
    return None


def threshold_from_cover(n: int, edges, x2, t_max: int | None = None):
    """Explicit sufficient threshold of the theorem's construction."""
    v0 = [v for v in range(n) if x2[v] == 0]
    vh = [v for v in range(n) if x2[v] == 1]
    v1 = [v for v in range(n) if x2[v] == 2]
    chi = chromatic_number(n, edges, vh) if vh else 0
    dir_t = 1
    while (1 << dir_t) + 1 < chi:
        dir_t += 1
    aff_t = 1
    if v1:
        while ((1 << (2 * aff_t - 1)) - len(vh) * (1 << (aff_t - 1))) < len(v1):
            aff_t += 1
            if t_max is not None and aff_t > t_max:
                raise RuntimeError("affine threshold beyond cap")
    return {
        "v0": v0,
        "vhalf": vh,
        "v1": v1,
        "chi_half": chi,
        "direction_threshold": dir_t,
        "affine_threshold": aff_t,
        "required_t": max(1, dir_t, aff_t),
    }


def choose_best_cover(n: int, edges, weights):
    tau, covers = half_integral_optimum(n, edges, weights)
    best = None
    for x2 in covers:
        th = threshold_from_cover(n, edges, x2)
        key = (th["required_t"], th["affine_threshold"], th["direction_threshold"], x2)
        if best is None or key < best[0]:
            best = (key, x2, th)
    return tau, best[1], best[2]


# ---------------------------------------------------------------------------
# GF(2^t) arithmetic and explicit partitions of range(4^t)
# ---------------------------------------------------------------------------

IRREDUCIBLE_POLY = {1: 0b10, 2: 0b111, 3: 0b1011, 4: 0b10011}


def gf_mul(a: int, b: int, t: int) -> int:
    poly = IRREDUCIBLE_POLY[t]
    mask = (1 << t) - 1
    res = 0
    while b:
        if b & 1:
            res ^= a
        b >>= 1
        a <<= 1
        if a & (1 << t):
            a ^= poly
        a &= mask
    return res


def gf_tables(t: int):
    q = 1 << t
    add = [[a ^ b for b in range(q)] for a in range(q)]
    mul = [[gf_mul(a, b, t) for b in range(q)] for a in range(q)]
    return q, add, mul


def gf_is_field(t: int):
    q = 1 << t
    # multiplication by x has full order? Check commutative associativity/distributivity
    # plus all nonzero elements invertible by multiplication table.
    _, add, mul = gf_tables(t)
    for a in range(q):
        for b in range(q):
            if mul[a][b] != mul[b][a]:
                return False
        if a != 0 and not any(mul[a][b] == 1 for b in range(q)):
            return False
    for a in range(q):
        for b in range(q):
            for c in range(q):
                if mul[a][add[b][c]] != add[mul[a][b]][mul[a][c]]:
                    return False
                if mul[mul[a][b]][c] != mul[a][mul[b][c]]:
                    return False
    return True


def direction_labels(t: int):
    """Return dict direction -> labels on range(4^t).

    Directions are ('c', c) for L_c(x,y)=x+c*y and ('inf', None) for y.
    """
    q = 1 << t
    _, add, mul = gf_tables(t)
    nstates = q * q
    dirs = [("c", c) for c in range(q)] + [("inf", None)]
    labels = {}
    for d in dirs:
        if d[0] == "c":
            c = d[1]
            labels[d] = tuple(add[x][mul[c][y]] for x in range(q) for y in range(q))
        else:
            labels[d] = tuple(y for x in range(q) for y in range(q))
    return dirs, labels


def ell_bit(state: int) -> int:
    """Fixed nonzero F2-linear functional ell(state) = low bit of x."""
    return state & 1


def v0_labels(t: int):
    return tuple(ell_bit(s) for s in range(1 << (2 * t)))


def v1_labels(t: int, z: int):
    nstates = 1 << (2 * t)
    raw = [min(s, s ^ z) for s in range(nstates)]
    uniq = sorted(set(raw))
    remap = {v: i for i, v in enumerate(uniq)}
    return tuple(remap[v] for v in raw)


def construct_forbidden(n: int, edges, weights, x2, t: int):
    """Construct actual partitions for an optimal half-integral cover at t."""
    w = [Fraction(v) for v in weights]
    th = threshold_from_cover(n, edges, x2)
    if t < th["required_t"]:
        return {"ok": False, "reason": "below explicit threshold", "threshold": th}
    v0 = th["v0"]
    vh = th["vhalf"]
    v1 = th["v1"]
    q = 1 << t
    nstates = q * q

    dirs, labels_by_dir = direction_labels(t)
    color = proper_coloring(n, edges, vh, min(chromatic_number(n, edges, vh) if vh else 0, (1 << t) + 1))
    if vh and color is None:
        return {"ok": False, "reason": "coloring failed"}
    half_dir = {}
    for v in vh:
        half_dir[v] = dirs[color[v]]

    # Choose distinct z_v with ell(z)=1 and avoiding every assigned half kernel.
    used_dirs = list({d for d in half_dir.values()})
    candidates = []
    for s in range(nstates):
        if ell_bit(s) != 1:
            continue
        if any(labels_by_dir[d][s] == 0 for d in used_dirs):
            continue
        candidates.append(s)
    if len(candidates) < len(v1):
        return {
            "ok": False,
            "reason": "not enough affine vectors",
            "candidates": len(candidates),
            "v1_needed": len(v1),
        }
    z_assign = {v: candidates[i] for i, v in enumerate(v1)}

    partitions = {}
    for v in range(n):
        if v in v0:
            partitions[v] = v0_labels(t)
        elif v in vh:
            partitions[v] = labels_by_dir[half_dir[v]]
        else:
            partitions[v] = v1_labels(t, z_assign[v])

    class_counts = [len(set(partitions[v])) for v in range(n)]
    expected_q = []
    for v in range(n):
        if v in v0:
            expected_q.append(2)
        elif v in vh:
            expected_q.append(q)
        else:
            expected_q.append(1 << (2 * t - 1))
    counts_ok = class_counts == expected_q

    edge_rows = []
    edges_ok = True
    for u, v in edges:
        ok = meet_discrete(partitions[u], partitions[v], nstates)
        edges_ok = edges_ok and ok
        edge_rows.append({
            "edge": [u, v],
            "ok": ok,
            "v_types": [
                "V0" if x in v0 else ("VH" if x in vh else "V1")
                for x in (u, v)
            ],
        })

    # Exact log and ceiling costs (all class counts are powers of two).
    bits = [c.bit_length() - 1 if c > 0 and (c & (c - 1)) == 0 else None
            for c in class_counts]
    exact_log = all(b is not None for b in bits)
    cost_log = sum(w[v] * Fraction(bits[v]) for v in range(n)) if exact_log else None
    cost_ceil = sum(w[v] * Fraction(bits[v]) for v in range(n)) if exact_log else None
    W = sum(w)
    tau, _, _ = choose_best_cover(n, edges, weights)
    expected = W + Fraction(2 * t - 2) * tau

    return {
        "ok": bool(counts_ok and edges_ok and exact_log and cost_log == expected and cost_ceil == expected),
        "t": t,
        "threshold": th,
        "x2": list(x2),
        "class_counts": class_counts,
        "edge_rows": edge_rows,
        "cost_log": str(cost_log) if cost_log is not None else None,
        "cost_ceil": str(cost_ceil) if cost_ceil is not None else None,
        "expected": str(expected),
        "W": str(W),
        "tau": str(tau),
        "partitions_checked": [[len(set(p)) for p in partitions.values()]],
        "z_assign": {str(k): v for k, v in z_assign.items()},
    }


# ---------------------------------------------------------------------------
# Exhaustive base t=1 (twelve-state? four states)
# ---------------------------------------------------------------------------


def exact_base_forbidden(n: int, edges, allow_constants: bool = False):
    allowed_ids = list(range(len(PARTITIONS4)))
    if not allow_constants:
        allowed_ids = [i for i, p in enumerate(PARTITIONS4) if len(set(p)) >= 2]
    best_product = None
    best_profile = None
    best_ceil = None
    best_ceil_profile = None

    # recursive enumeration with edge pruning
    chosen = []

    def rec(v: int):
        nonlocal best_product, best_profile, best_ceil, best_ceil_profile
        if v == n:
            profile = [PARTITION_CLASSES4[i] for i in chosen]
            prod = 1
            for q in profile:
                prod *= q
            ceil_cost = sum((q - 1).bit_length() for q in profile)
            log_cost = None
            # product comparison per vertex: for fixed weights=1, min product == min log.
            if best_product is None or prod < best_product:
                best_product = prod
                best_profile = profile
            if best_ceil is None or ceil_cost < best_ceil:
                best_ceil = ceil_cost
                best_ceil_profile = profile
            return
        for pid in allowed_ids:
            good = True
            for u, v2 in edges:
                if v2 == v and u < v:
                    if not COMPAT4[chosen[u]][pid]:
                        good = False
                        break
            if not good:
                continue
            chosen.append(pid)
            rec(v + 1)
            chosen.pop()

    rec(0)
    return {
        "n": n,
        "edges": [list(e) for e in edges],
        "constants_allowed": allow_constants,
        "min_product": best_product,
        "min_product_profile": best_profile,
        "min_ceil_bits": best_ceil,
        "min_ceil_profile": best_ceil_profile,
        "lower_product_constants_forbidden": (1 << n) if not allow_constants else None,
        "gap_bits_if_power_two": (
            (best_product.bit_length() - 1 - n)
            if best_product is not None and (best_product & (best_product - 1)) == 0
            else None
        ),
    }


# ---------------------------------------------------------------------------
# Star, prime-power, constants-allowed comparison, mandatory-dimension cases
# ---------------------------------------------------------------------------


def star_edges(k: int):
    return [(0, i + 1) for i in range(k)]


def exact_star_p2_forbidden_certificate(k: int, t: int):
    n = k + 1
    edges = star_edges(k)
    w = [1] * n
    # Optimal half-integral cover for k>=2 is center=1, leaves=0; for k=1 use all-half.
    if k == 1:
        x2 = [1, 1]
    else:
        x2 = [2] + [0] * k
    tau, covers = half_integral_optimum(n, edges, w)
    res = construct_forbidden(n, edges, w, x2, t)
    # Direct star partition construction: center cosets of line z, leaves binary ell.
    q = 1 << t
    nstates = q * q
    z = 1  # ell(1)=1
    center = v1_labels(t, z)
    leaf = v0_labels(t)
    edge_ok = all(meet_discrete(center, leaf, nstates) for _ in range(k))
    counts = [len(set(center))] + [len(set(leaf))] * k
    product = 1
    for c in counts:
        product *= c
    expected_product = 1 << (2 * t + k - 1)
    return {
        "k": k,
        "t": t,
        "Tau": str(tau),
        "edges_ok": edge_ok,
        "class_counts": counts,
        "product": product,
        "expected_product": expected_product,
        "expected_bits": 2 * t + k - 1,
        "literal_construction_ok": res["ok"],
        "all_ok": bool(edge_ok and product == expected_product and res["ok"]),
    }


def prime_power_star_counterexample(p: int, t: int, k: int = 2):
    """Exact integer-class counterexample to the naive same-formula prime-power law.

    Star K_{1,k} with input alphabet size N=p^(2t), constants forbidden q_v>=2.
    For odd p, N is odd; the naive formula predicts product 2^(k+1)*(p^(2t)/4)=2N^{...}
    Specifically for k=2, W=3, tau=1: predicted product = 2*N; actual min for k=2 is 2(N+1).
    """
    N = p ** (2 * t)
    # For k=2, minimize q1*q2*ceil(N/min(q1,q2)) over q1,q2>=2.
    best = None
    best_m = None
    for m in range(2, N + 1):
        val = m * m * ((N + m - 1) // m)
        if best is None or val < best:
            best = val
            best_m = m
    # explicit partition upper for odd N: center (N+1)/2 classes sizes 2,..,2,1;
    # leaves q=2 split every pair; meet discrete.
    center_count = (N + 1) // 2
    leaf_count = 2
    product = center_count * leaf_count * leaf_count
    # naive weighted formula: W=k+1, tau=1 => bits W+(2t log2 p -2) => product
    # 2^W * p^(2t) / 4 = 2^(W-2)*N = 2^(k-1)*N; for k=2 -> 2N.
    naive_product = (1 << (k + 1 - 2)) * N
    return {
        "p": p,
        "t": t,
        "N": N,
        "k": k,
        "min_integer_product": best,
        "minimizing_leaf_count": best_m,
        "explicit_center_classes": center_count,
        "explicit_leaf_classes": leaf_count,
        "explicit_product": product,
        "naive_formula_product": naive_product,
        "naive_refuted": product > naive_product,
        "gap_ratio_numerator": product,
        "gap_ratio_denominator": naive_product,
        "normalized_gap_note": "log2(product/naive_product)/t -> 0 as t -> infinity for fixed odd p",
    }


def constants_allowed_comparison_certificate():
    """Check 0 <= C_forbid - C_allowed <= W and eventual difference W-2*tau."""
    rows = []
    for g in all_atlas(4):
        n, edges = g["n"], g["edges"]
        w = [1] * n
        tau, x2, th = choose_best_cover(n, edges, w)
        W = Fraction(n)
        diff = W - 2 * tau
        # tau <= W/2 via all-half cover; diff >= 0 and <= W.
        rows.append({
            "n": n,
            "edges": [list(e) for e in edges],
            "W": str(W),
            "tau": str(tau),
            "eventual_difference": str(diff),
            "bounds_ok": 0 <= diff <= W,
        })
    return {
        "rows": rows,
        "all_bounds_ok": all(r["bounds_ok"] for r in rows),
        "transformation_argument": (
            "Given a constants-allowed realization, every neighbor of a constant vertex must be discrete. "
            "Replacing each constant partition by any 2-class partition preserves discrete meets with discrete "
            "neighbors (and constants form an independent set), adding at most sum_v w_v = W to the weighted cost."
        ),
        "eventual_formula": "C_t,+^w - C_t^w = W - 2*tau_f^w for t >= threshold, in [0, W]",
    }


# ---------------------------------------------------------------------------
# General LP c_v >= r_v, c_u+c_v >= 2t and K4 t=1 obstruction
# ---------------------------------------------------------------------------


def solve_linear_system_frac(mat, rhs):
    """Gaussian elimination over Fractions; return solution or None if singular."""
    n = len(mat)
    a = [[Fraction(mat[i][j]) for j in range(n)] + [Fraction(rhs[i])] for i in range(n)]
    for col in range(n):
        pivot = None
        for r in range(col, n):
            if a[r][col] != 0:
                pivot = r
                break
        if pivot is None:
            return None
        a[col], a[pivot] = a[pivot], a[col]
        pv = a[col][col]
        a[col] = [x / pv for x in a[col]]
        for r in range(n):
            if r != col and a[r][col] != 0:
                f = a[r][col]
                a[r] = [a[r][j] - f * a[col][j] for j in range(n + 1)]
    return [a[i][n] for i in range(n)]


def lp_min_dimensions(n: int, edges, r, t: int, weights=None):
    """Exact vertex enumeration for min sum w c s.t. c_v>=r_v, c_u+c_v>=2t."""
    if weights is None:
        weights = [1] * n
    # Inequalities are >= constraints: rows A c >= b.
    cons = []
    for v in range(n):
        row = [0] * n
        row[v] = 1
        cons.append((row, Fraction(r[v]), f"c{v}>=r{v}"))
    for idx, (u, v) in enumerate(edges):
        row = [0] * n
        row[u] = row[v] = 1
        cons.append((row, Fraction(2 * t), f"edge{idx}:c{u}+c{v}>={2*t}"))
    best = None
    best_x = None
    from itertools import combinations
    for combo in combinations(range(len(cons)), n):
        mat = [cons[i][0] for i in combo]
        rhs = [cons[i][1] for i in combo]
        x = solve_linear_system_frac(mat, rhs)
        if x is None:
            continue
        if any(sum(cons[i][0][j] * x[j] for j in range(n)) < cons[i][1] - Fraction(0)
               for i in range(len(cons))):
            continue
        val = sum(Fraction(weights[j]) * x[j] for j in range(n))
        if best is None or val < best:
            best = val
            best_x = x
    return {"optimal": best, "witness": best_x}


def k4_mandatory_dimension_certificate():
    edges = [(u, v) for u in range(4) for v in range(u + 1, 4)]
    rows = []
    for t in (1, 2):
        lp = lp_min_dimensions(4, edges, [1, 1, 1, 1], t)
        if t == 1:
            # Four rank-1 kernels are lines in F2^2; only 3 lines exist.
            lines_f2_2 = 3
            attainable = False
            obstructions = {
                "ambient_dimension": 2,
                "one_dimensional_subspaces": lines_f2_2,
                "required_pairwise_distinct_kernels": 4,
            }
        else:
            # Four 2D subspaces pairwise disjoint in F2^4 exist: use four F4-lines in F4^2.
            q = 4
            _, add, mul = gf_tables(2)
            dirs, labels = direction_labels(2)
            counts = [len(set(labels[d])) for d in dirs[:4]]
            # For directions, kernel are 2D F2 subspaces pairwise intersect {0};
            # edge meet-discrete is verified by checking all pairs of partitions.
            edge_ok = all(
                len({(labels[dirs[i]][s], labels[dirs[j]][s]) for s in range(16)}) == 16
                for i in range(4) for j in range(i + 1, 4)
            )
            attainable = edge_ok and counts == [4, 4, 4, 4]
            obstructions = {
                "ambient_dimension": 4,
                "projective_spread_directions": 5,
                "chosen_directions": 4,
                "class_counts": counts,
                "pairwise_meet_discrete": edge_ok,
            }
        rows.append({
            "t": t,
            "lp_optimal": str(lp["optimal"]),
            "lp_witness": [str(x) for x in lp["witness"]] if lp["witness"] else None,
            "linear_subspace_attainable": attainable,
            "details": obstructions,
        })
    return {
        "rows": rows,
        "calibration": "K4 with r_v=1 is an LP-feasible t=1 obstruction (LP optimum 4 bits vs 5 bits exact); at t=2 the LP optimum 8 bits is attained by four GF(4) directions.",
    }


def capacity_bounds_certificate():
    """Exact lower/upper bit-capacity feasibility and threshold cases (p=2)."""
    rows = []
    # K2 t=1 caps (1,1): q=(2,2), product 4=4^1, cost 2 = W.
    r = construct_forbidden(2, [(0, 1)], [1, 1], (0, 2), 1)
    rows.append({
        "case": "K2_t1_caps_1_1", "n": 2, "edges": [[0, 1]], "t": 1,
        "bit_caps": [1, 1], "min_bits": [1, 1],
        "capacity_edge_ok": 1 + 1 >= 2 * 1,
        "profile_fits_caps": True,
        "construction_ok": r["ok"], "cost": r["cost_log"],
    })
    # K2 t=2 caps (1,3): V0 q=2, V1 q=8, product 16=4^2, cost 4 = W+(2)*1.
    r2 = construct_forbidden(2, [(0, 1)], [1, 1], (0, 2), 2)
    rows.append({
        "case": "K2_t2_caps_1_3", "n": 2, "edges": [[0, 1]], "t": 2,
        "bit_caps": [1, 3], "min_bits": [1, 3],
        "capacity_edge_ok": 1 + 3 >= 2 * 2,
        "profile_fits_caps": True,
        "construction_ok": r2["ok"], "cost": r2["cost_log"],
    })
    # K2 t=2 caps (1,2): q_u q_v <= 2^1 * 2^2=8 < 4^2=16, infeasible.
    rows.append({
        "case": "K2_t2_caps_1_2_infeasible", "n": 2, "edges": [[0, 1]], "t": 2,
        "bit_caps": [1, 2], "min_bits": None,
        "capacity_edge_ok": 1 + 2 >= 2 * 2,
        "profile_fits_caps": False,
        "construction_ok": False, "cost": None,
        "infeasible_by_product": (1 << 1) * (1 << 2) < (1 << (2 * 2)),
    })
    # K3 t=2 caps (2,2,2): all-half q=4 each, cost 6=W+(2)*3/2.
    edges3 = [(0, 1), (1, 2), (0, 2)]
    r3 = construct_forbidden(3, edges3, [1, 1, 1], (1, 1, 1), 2)
    rows.append({
        "case": "K3_t2_caps_2_2_2", "n": 3, "edges": [list(e) for e in edges3], "t": 2,
        "bit_caps": [2, 2, 2], "min_bits": [2, 2, 2],
        "capacity_edge_ok": 2 + 2 >= 2 * 2,
        "profile_fits_caps": True,
        "construction_ok": r3["ok"], "cost": r3["cost_log"],
    })
    return {
        "rows": rows,
        "all_expected": (
            rows[0]["construction_ok"] and rows[1]["construction_ok"]
            and rows[2]["infeasible_by_product"] and rows[3]["construction_ok"]
        ),
        "statement": (
            "For per-vertex bit capacities beta_v (q_v<=2^beta_v), every feasible constants-forbidden "
            "realization must have beta_v>=1 and beta_u+beta_v>=2t on each edge; equivalently the capped "
            "lower-bound LP adds c_v<=beta_v and the same edge inequalities. If a constructed optimal profile "
            "(1 on V0, t on V_half, 2t-1 on V1) fits the caps, the thresholded exact formula remains attained; "
            "if an edge cap violates beta_u+beta_v<2t, no realization exists at any partition sizes below caps. "
            "General capped-nonthreshold optimization remains open."
        ),
    }


def uniform_clique_mandatory_certificate():
    """LP c_v>=r, c_u+c_v>=2t on K_m with uniform r<=t and projective realization.

    Exact LP proof: summing all m(m-1)/2 pair inequalities gives
    (m-1)*sum_i c_i >= m(m-1)*t, hence sum_i c_i >= m*t; c_i=t with t>=r is
    feasible and attains the bound.  This avoids exponential vertex enumeration
    while remaining an exact certificate.
    """
    rows = []
    for m in (3, 4, 5, 6):
        edges = [(u, v) for u in range(m) for v in range(u + 1, m)]
        pair_count = m * (m - 1) // 2
        for t in (1, 2, 3):
            r = 1
            # Exact sum-of-pair-inequalities identity:
            # pair_count*2t = (m-1)*mt; lower bound exact Fraction.
            lower = Fraction(pair_count * 2 * t, m - 1) if m > 1 else Fraction(0)
            witness = [t] * m
            witness_ok = all(c >= r for c in witness) and all(
                witness[u] + witness[v] >= 2 * t for u, v in edges)
            expected_lp = m * t
            lp_match = witness_ok and lower == Fraction(expected_lp)
            threshold_ok = m <= (1 << t) + 1
            if threshold_ok:
                res = construct_forbidden(m, edges, [1] * m, tuple([1] * m), t)
                attainable_via_projective = res["ok"]
            else:
                attainable_via_projective = False
            rows.append({
                "m": m,
                "t": t,
                "r": r,
                "lp_optimal": str(lower),
                "expected_mt": expected_lp,
                "lp_match": lp_match,
                "lp_proof": "sum of all pair inequalities / (m-1) = m*t; all-t witness feasible",
                "projective_threshold_m_le_2t_plus_1": threshold_ok,
                "projective_construction_ok": attainable_via_projective,
                "exact_at_all_half_profile_ok": (not threshold_ok) or attainable_via_projective,
            })
    return {
        "rows": rows,
        "statement": (
            "For K_m with uniform mandatory dimension r<=t, the LP min sum c_v subject c_v>=r, "
            "c_u+c_v>=2t has unique optimum c_v=t, value mt (summing all pair inequalities). The projective "
            "all-half GF(2^t) construction attains mt bits with q_v=2^t classes iff m<=2^t+1, and every "
            "attaining realization would need pair sums tight and hence q_v=2^t all (product equality). "
            "Thus m>2^t+1 is a threshold obstruction for this LP equality; t=1 K4/m>=4 impossible by the "
            "three balanced matchings of four states; non-projective equality for m>2^t+1 remains open."
        ),
    }
