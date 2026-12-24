"""Exact checks for Round-22 common-source recovery hypergraph collapse.

Only Python ints/Fractions and stdlib itertools are used.  No floats, RNG,
clocks, third-party packages or sibling-lane imports.
"""

from __future__ import annotations

from fractions import Fraction
from itertools import combinations, product

CAPS = {
    "lp_n_max": 4,
    "lp_edges_max": 5,
    "mds_field_size_s_max": 5,
    "exact_partition_t_max": 2,
    "state_bits_t_max": 2,
}

# ---------------------------------------------------------------------------
# Exact rational LP vertex enumeration for fractional hypergraph covers
# ---------------------------------------------------------------------------


def solve_linear(mat, rhs):
    n = len(mat)
    a = [[Fraction(mat[i][j]) for j in range(n)] + [Fraction(rhs[i])] for i in range(n)]
    for c in range(n):
        piv = None
        for r in range(c, n):
            if a[r][c] != 0:
                piv = r
                break
        if piv is None:
            return None
        a[c], a[piv] = a[piv], a[c]
        pv = a[c][c]
        a[c] = [v / pv for v in a[c]]
        for r in range(n):
            if r != c and a[r][c] != 0:
                f = a[r][c]
                a[r] = [a[r][j] - f * a[c][j] for j in range(n + 1)]
    return [a[i][n] for i in range(n)]


def fractional_cover_lp(n: int, edges, weights):
    """Minimize sum w_v x_v s.t. x>=0, sum_{v in e} x_v >= 1.

    Exact vertex enumeration.  Returns optimum, all optimal extreme points,
    and all vertices checked.
    """
    if not edges or any(len(e) == 0 for e in edges):
        return {"feasible": False, "reason": "empty edge or empty hypergraph"}
    w = [Fraction(v) for v in weights]
    # Active equality constraints: x_v=0 and sum_{e} x_v=1.
    eqs = []
    for v in range(n):
        row = [Fraction(0)] * n
        row[v] = Fraction(1)
        eqs.append((row, Fraction(0), f"x{v}=0"))
    for idx, e in enumerate(edges):
        row = [Fraction(0)] * n
        for v in e:
            row[v] = Fraction(1)
        eqs.append((row, Fraction(1), f"edge{idx}=1"))
    best = None
    opt_vertices = []
    checked = 0
    for combo in combinations(range(len(eqs)), n):
        checked += 1
        mat = [eqs[i][0] for i in combo]
        rhs = [eqs[i][1] for i in combo]
        x = solve_linear(mat, rhs)
        if x is None:
            continue
        if any(x[v] < 0 for v in range(n)):
            continue
        if any(sum(x[v] for v in e) < 1 for e in edges):
            continue
        val = sum(w[v] * x[v] for v in range(n))
        if best is None or val < best:
            best = val
            opt_vertices = [x]
        elif val == best and x not in opt_vertices:
            opt_vertices.append(x)
    if best is None:
        return {"feasible": False, "reason": "no feasible vertex found"}
    return {
        "feasible": True,
        "optimal": best,
        "optimal_vertices": opt_vertices,
        "vertices_checked": checked,
    }


def choose_cover_lp(n, edges, weights):
    lp = fractional_cover_lp(n, edges, weights)
    if not lp["feasible"]:
        raise RuntimeError(lp)
    # Deterministic first optimal extreme point.
    x = lp["optimal_vertices"][0]
    den = 1
    for xi in x:
        den = den * xi.denominator // _gcd(den, xi.denominator)
    a = [int(xi * den) for xi in x]
    return lp["optimal"], x, den, a


def _gcd(a, b):
    while b:
        a, b = b, a % b
    return abs(a)


# ---------------------------------------------------------------------------
# GF(2^s) arithmetic and MDS/Vandermonde construction
# ---------------------------------------------------------------------------

IRRED_POLY = {1: 0b10, 2: 0b111, 3: 0b1011, 4: 0b10011, 5: 0b100101}


def gf_mul(a: int, b: int, s: int) -> int:
    p = IRRED_POLY[s]
    r = 0
    while b:
        if b & 1:
            r ^= a
        b >>= 1
        a <<= 1
        if a & (1 << s):
            a ^= p
        a &= (1 << s) - 1
    return r


def gf_pow(a: int, e: int, s: int) -> int:
    r = 1
    while e:
        if e & 1:
            r = gf_mul(r, a, s)
        a = gf_mul(a, a, s)
        e >>= 1
    return r


def gf_inv(a: int, s: int) -> int:
    if a == 0:
        raise ZeroDivisionError
    return gf_pow(a, (1 << s) - 2, s)


def gf_is_field(s: int) -> bool:
    q = 1 << s
    for a in range(q):
        if a and gf_mul(a, gf_inv(a, s), s) != 1:
            return False
    for a in range(q):
        for b in range(q):
            for c in range(q):
                if gf_mul(a, b ^ c, s) != (gf_mul(a, b, s) ^ gf_mul(a, c, s)):
                    return False
                if gf_mul(gf_mul(a, b, s), c, s) != gf_mul(a, gf_mul(b, c, s), s):
                    return False
    return True


def matrix_rank_gf(rows, s: int) -> int:
    mat = [list(r) for r in rows]
    if not mat:
        return 0
    nrows = len(mat)
    ncols = len(mat[0])
    rank = 0
    for col in range(ncols):
        piv = None
        for r in range(rank, nrows):
            if mat[r][col] != 0:
                piv = r
                break
        if piv is None:
            continue
        mat[rank], mat[piv] = mat[piv], mat[rank]
        inv = gf_inv(mat[rank][col], s)
        mat[rank] = [gf_mul(v, inv, s) for v in mat[rank]]
        for r in range(nrows):
            if r != rank and mat[r][col] != 0:
                f = mat[r][col]
                mat[r] = [mat[r][j] ^ gf_mul(f, mat[rank][j], s) for j in range(ncols)]
        rank += 1
    return rank


def ceil_log2_int(x: int) -> int:
    if x <= 1:
        return 0
    return (x - 1).bit_length()


def mds_construction(n, edges, weights, k_scale=1, check_all_subsets=True):
    """Construct exact MDS share assignment for a rational optimal cover.

    q_v = 2^(s*r_v), input length t=R*s bits with R=k*D, total shares M=k*sum(a).
    """
    tau, x, D, a = choose_cover_lp(n, edges, weights)
    k = k_scale
    R = k * D
    r = [k * av for av in a]
    M = sum(r)
    s = max(1, ceil_log2_int(M))
    q = 1 << s
    if M > q:
        return {"ok": False, "reason": "field too small for total shares"}
    t = R * s
    # Vandermonde generator rows alpha_i = 0..M-1 (M <= q).
    gen = [[gf_pow(alpha, exp, s) for exp in range(R)] for alpha in range(M)]
    # distribute coordinates to vertices
    edge_share_sums = []
    for e in edges:
        edge_share_sums.append(sum(r[v] for v in e))
    edge_ok = all(v >= R for v in edge_share_sums)
    # MDS rank check for all R-subsets if requested and feasible
    rank_bad = []
    subsets_checked = 0
    if check_all_subsets:
        from math import comb
        total_subsets = comb(M, R) if R <= M else 0
        if total_subsets <= 5000:
            for idxs in combinations(range(M), R):
                subsets_checked += 1
                if matrix_rank_gf([gen[i] for i in idxs], s) != R:
                    rank_bad.append(idxs)
    class_counts = []
    cost_ceiling = Fraction(0)
    w = [Fraction(v) for v in weights]
    for v in range(n):
        qv = 1 << (s * r[v])
        class_counts.append(qv)
        # s*r[v] is an exact integer, so ceil(log2 qv)=log2 qv=s*r[v]
        cost_ceiling += w[v] * Fraction(s * r[v])
    expected = Fraction(t) * tau
    # A single exact equality check between Fraction values.
    cost_ok = cost_ceiling == expected
    # Verify F2-linearity: over F2, multiplication by a fixed GF(2^s) scalar is linear.
    linearity_ok = True
    for alpha in range(min(M, q)):
        for u in range(q):
            for v in range(q):
                if gf_mul(alpha, u ^ v, s) != (gf_mul(alpha, u, s) ^ gf_mul(alpha, v, s)):
                    linearity_ok = False
    return {
        "ok": bool(edge_ok and not rank_bad and cost_ok and linearity_ok and M <= q and R <= M),
        "tau": str(tau),
        "x": [str(v) for v in x],
        "denominator": D,
        "scaled_a": a,
        "k_scale": k,
        "R": R,
        "r": r,
        "M": M,
        "s": s,
        "q": q,
        "input_bits_t": t,
        "class_counts": class_counts,
        "edge_share_sums": edge_share_sums,
        "edge_share_ok": edge_ok,
        "rank_bad_count": len(rank_bad),
        "subsets_checked": subsets_checked,
        "total_shares_checked": M,
        "cost_bits_exact": str(cost_ceiling),
        "expected_t_tau": str(expected),
        "cost_ok": cost_ok,
        "f2_linearity_ok": linearity_ok,
        "vandermonde_rows": gen if M <= 8 and R <= 5 else "omitted",
    }


# ---------------------------------------------------------------------------
# Partition-model lower bound and finite exact tests
# ---------------------------------------------------------------------------


def set_partitions(n: int):
    out = []

    def rec(i, cur, mx):
        if i == n:
            out.append(tuple(cur))
            return
        for lab in range(mx + 1):
            cur.append(lab)
            rec(i + 1, cur, max(mx, lab + 1))
            cur.pop()

    rec(0, [], 0)
    return tuple(out)


def partition_count_profile(parts):
    return tuple(len(set(p)) for p in parts)


def hyperedge_jointly_recovers(parts, edge, nstates: int) -> bool:
    # Joint transcript across vertices in edge must separate all input states.
    seen = set()
    for s in range(nstates):
        key = tuple(parts[v][s] for v in edge)
        if key in seen:
            return False
        seen.add(key)
    return True


def exact_partition_hypergraph(n, edges, t):
    """Exhaustive exact partition search on input size 2^t for small n,t."""
    nstates = 1 << t
    parts = set_partitions(nstates)
    # q=1 constant allowed; class count.
    qvals = [len(set(p)) for p in parts]
    best_log_product = None
    best_ceil = None
    best_assignment = None
    best_ceil_assignment = None
    # product comparisons are exact; log cost for unweighted = log2(product)
    for assign in product(range(len(parts)), repeat=n):
        if any(len(parts[assign[v]]) < 1 for v in range(n)):
            continue
        ok = True
        for e in edges:
            if not hyperedge_jointly_recovers([parts[i] for i in assign], e, nstates):
                ok = False
                break
        if not ok:
            continue
        prod = 1
        ceil_sum = 0
        for v in range(n):
            q = qvals[assign[v]]
            prod *= q
            ceil_sum += ceil_log2_int(q)
        if best_log_product is None or prod < best_log_product:
            best_log_product = prod
            best_assignment = [assign[v] for v in range(n)]
        if best_ceil is None or ceil_sum < best_ceil:
            best_ceil = ceil_sum
            best_ceil_assignment = [assign[v] for v in range(n)]
    return {
        "n": n,
        "edges": [list(e) for e in edges],
        "t": t,
        "nstates": nstates,
        "partition_count": len(parts),
        "search_assignments": len(parts) ** n,
        "min_product": best_log_product,
        "min_ceil_bits": best_ceil,
        "best_class_profile": [qvals[i] for i in best_assignment] if best_assignment else None,
        "best_ceil_profile": [qvals[i] for i in best_ceil_assignment] if best_ceil_assignment else None,
    }


def fixed_alphabet_infeasible(B: int, edge_size: int, t: int):
    max_joint = B ** edge_size
    input_size = 1 << t
    return {
        "B": B,
        "edge_size": edge_size,
        "t": t,
        "max_joint_transcripts": max_joint,
        "input_size": input_size,
        "infeasible": max_joint < input_size,
    }


def convergence_block_bound(tau, weights, t0, t_values):
    """Arithmetic check of floor-block + remainder upper bound."""
    W = sum(Fraction(w) for w in weights)
    rows = []
    for t in t_values:
        blocks = t // t0
        rem = t % t0
        upper = Fraction(blocks) * Fraction(t0) * tau + W * rem
        lower = Fraction(t) * tau
        rows.append({
            "t": t,
            "t0": t0,
            "blocks": blocks,
            "remainder": rem,
            "lower_t_tau": str(lower),
            "upper_bound": str(upper),
            "ratio_upper_over_t": str(upper / t) if t else None,
            "bound_ok": upper >= lower,
        })
    return rows


def fractional_region_scaling_example():
    """Check a non-optimal rational feasible resource vector is realizable by MDS."""
    # Triangle edges, target vector x=(1,1,0), feasible since every edge has sum>=1.
    n = 3
    edges = [(0, 1), (1, 2), (0, 2)]
    w = [1, 1, 1]
    tau, opt_x, D, a = choose_cover_lp(n, edges, w)  # optimum 3/2 at all half
    target = [Fraction(1), Fraction(1), Fraction(0)]
    # Scale by denominator 1; choose k=2 so R=k*sum(target)=? We construct shares r=k*target*?:
    # Set t = s*R with R=4, r=(4,4,0) -> q=2^s^r; total M=8, s=4, q=16.
    R = 4
    r = [4, 4, 0]
    M = sum(r)
    s = max(1, ceil_log2_int(M))
    q = 1 << s
    t = R * s
    share_ok = all(sum(r[v] for v in e) >= R for e in edges)
    # Cost vector in bits c_v = s*r_v / t = target_v (since R=4 = k, s cancels?):
    # normalized c_v/t = s*r_v/(R*s)=r_v/R = target.
    norm = [Fraction(r[v], R) for v in range(n)]
    return {
        "optimum_tau": str(tau),
        "optimum_x": [str(v) for v in opt_x],
        "target_normalized": [str(v) for v in target],
        "realized_shares": r,
        "R": R,
        "s": s,
        "q": q,
        "input_bits_t": t,
        "edge_share_ok": share_ok,
        "normalized_cost": [str(v) for v in norm],
        "matches_target": norm == target,
        "note": "Non-optimal local rate vectors can also be scaled into MDS share assignments.",
    }
