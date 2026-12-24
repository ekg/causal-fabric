"""Exact finite checks for the Round-21 joint-encoding law.

Self-contained: no floats, RNG, clock, third-party libraries or sibling-lane
imports.  All arithmetic uses Python int/Fraction; log costs are represented
by exact powers of two / exponent comparisons, never floating point.
"""

from __future__ import annotations

from collections import namedtuple
from fractions import Fraction
from itertools import combinations, product

Graph = namedtuple("Graph", "n edges")

CAPS = {
    "unlabeled_graph_n_max": 5,
    "base_exact_solver_n_max": 4,
    "half_integral_vertex_enumeration_n_max": 4,
    "weighted_checks_weights": [1, 2],
    "gf_direction_t_max": 4,
    "full_projective_verify_t_max": 4,
    "weighted_graph_n_max": 4,
}

# Exact irreducible/primitive polynomials for GF(2^t), low-bit representation.
IRREDUCIBLE_POLY = {
    1: 0b11,
    2: 0b111,
    3: 0b1011,
    4: 0b10011,
    5: 0b100101,
    6: 0b1000011,
    7: 0b10000011,
    8: 0b100011101,
}


def ceil_log2_int(n: int) -> int:
    """Smallest k with n <= 2^k (0 for n <= 1)."""
    if n <= 1:
        return 0
    return (n - 1).bit_length()


def canonical_partition(labels):
    """Restricted-growth normal form of a partition label tuple."""
    seen = {}
    out = []
    for x in labels:
        if x not in seen:
            seen[x] = len(seen)
        out.append(seen[x])
    return tuple(out)


def all_partitions(n: int):
    """All canonical partitions of range(n) via restricted-growth strings."""
    out = []

    def rec(prefix, max_used):
        k = len(prefix)
        if k == n:
            out.append(tuple(prefix))
            return
        for v in range(max_used + 2):
            prefix.append(v)
            rec(prefix, max(max_used, v))
            prefix.pop()

    if n == 0:
        return [()]
    rec([0], 0)
    return out


PARTITIONS4 = tuple(all_partitions(4))
assert len(PARTITIONS4) == 15


def partition_class_count(p) -> int:
    return len(set(p))


def meet_discrete(p, q, n: int) -> bool:
    """True iff meet of partitions p,q of range(n) is the discrete partition."""
    return len(set(zip(p, q))) == n


def graph_edges(n: int, code: int):
    pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
    return tuple(pairs[k] for k in range(len(pairs)) if (code >> k) & 1)


def canonical_graph_code(n: int, edges):
    from itertools import permutations
    best = None
    for perm in permutations(range(n)):
        es = tuple(sorted((min(perm[u], perm[v]), max(perm[u], perm[v]))
                          for u, v in edges))
        if best is None or es < best:
            best = es
    return best


def unlabeled_graphs(n: int):
    if n > CAPS["unlabeled_graph_n_max"]:
        raise ValueError("unlabeled graph atlas capped at n <= 5")
    pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
    seen = {}
    for code in range(1 << len(pairs)):
        es = tuple(pairs[k] for k in range(len(pairs)) if (code >> k) & 1)
        key = canonical_graph_code(n, es)
        if key not in seen:
            seen[key] = Graph(n, es)
    return tuple(sorted(seen.values(), key=lambda g: (len(g.edges), g.edges)))


def all_multigraph_atlas():
    out = []
    for n in range(1, 6):
        out.extend(unlabeled_graphs(n))
    return tuple(out)


def induced_edges(n: int, edges, subset):
    sub = set(subset)
    return [e for e in edges if e[0] in sub and e[1] in sub]


def chromatic_number(n: int, edges, cap_nodes: int = 200000):
    """Exact chromatic number by backtracking for small n."""
    if n == 0:
        return 0
    adj = [set() for _ in range(n)]
    for u, v in edges:
        adj[u].add(v)
        adj[v].add(u)
    nodes = [0]

    def colorable(k):
        colors = [-1] * n

        def rec(v):
            nodes[0] += 1
            if nodes[0] > cap_nodes:
                raise RuntimeError("chromatic search cap exceeded")
            if v == n:
                return True
            forbidden = {colors[u] for u in adj[v] if colors[u] >= 0}
            for c in range(k):
                if c not in forbidden:
                    colors[v] = c
                    if rec(v + 1):
                        return True
                    colors[v] = -1
            return False

        return rec(0)

    for k in range(1, n + 1):
        if colorable(k):
            return k
    return n


def induced_half_chromatic(n: int, edges, x2):
    half = [v for v in range(n) if x2[v] == 1]
    if not half:
        return 0
    remap = {v: i for i, v in enumerate(half)}
    hes = [(remap[u], remap[v]) for u, v in edges if u in remap and v in remap]
    return chromatic_number(len(half), hes)


def required_t_from_chi(chi: int) -> int:
    if chi <= 3:
        return 1
    return ceil_log2_int(chi - 1)


def half_integral_cover_candidates(n: int, edges, weights=None):
    """Enumerate all half-integral vertex-cover vectors x in {0,1/2,1}^n."""
    if weights is None:
        weights = [1] * n
    best = None
    best_covers = []
    for x2 in product((0, 1, 2), repeat=n):
        if any(x2[u] + x2[v] < 2 for u, v in edges):
            continue
        val = sum(Fraction(weights[v] * x2[v], 2) for v in range(n))
        if best is None or val < best:
            best = val
            best_covers = [tuple(x2)]
        elif val == best:
            best_covers.append(tuple(x2))
    return best, best_covers


def optimal_cover_and_threshold(n: int, edges, weights=None):
    tau, covers = half_integral_cover_candidates(n, edges, weights)
    best = None
    for x2 in covers:
        chi = induced_half_chromatic(n, edges, x2)
        treq = required_t_from_chi(chi)
        cand = (treq, chi, x2)
        if best is None or cand < best:
            best = cand
    treq, chi, x2 = best
    return {
        "tau_f": tau,
        "tau_f_num": tau.numerator,
        "tau_f_den": tau.denominator,
        "optimal_cover_count": len(covers),
        "chosen_cover_x2": list(x2),
        "half_chromatic": chi,
        "required_t": treq,
    }


# ---------------------------------------------------------------------------
# Exact LP vertex enumeration and half-integrality certificates
# ---------------------------------------------------------------------------

def solve_linear_square(A, b, n):
    """Solve A x = b over exact Fractions; return None if singular/inconsistent."""
    M = [[Fraction(A[i][j]) for j in range(n)] + [Fraction(b[i])] for i in range(n)]
    for col in range(n):
        piv = None
        for r in range(col, n):
            if M[r][col] != 0:
                piv = r
                break
        if piv is None:
            return None
        if piv != col:
            M[col], M[piv] = M[piv], M[col]
        pv = M[col][col]
        for c in range(col, n + 1):
            M[col][c] /= pv
        for r in range(n):
            if r != col and M[r][col] != 0:
                fac = M[r][col]
                for c in range(col, n + 1):
                    M[r][c] -= fac * M[col][c]
    return tuple(M[i][n] for i in range(n))


def vertex_cover_polytope_vertices(n: int, edges):
    """Enumerate all vertices of {x>=0, x_u+x_v>=1} exactly."""
    constraints = []
    for v in range(n):
        row = [0] * n
        row[v] = 1
        constraints.append((row, 0, "nonneg", v))
    for u, v in edges:
        row = [0] * n
        row[u] = 1
        row[v] = 1
        constraints.append((row, 1, "edge", (u, v)))
    verts = set()
    for chosen in combinations(range(len(constraints)), n):
        A = [constraints[i][0] for i in chosen]
        b = [constraints[i][1] for i in chosen]
        x = solve_linear_square(A, b, n)
        if x is None:
            continue
        if any(xv < 0 for xv in x):
            continue
        if any(x[u] + x[v] < 1 for u, v in edges):
            continue
        verts.add(x)
    return tuple(sorted(verts))


def half_integral_polytope_certificate(n: int, edges):
    verts = vertex_cover_polytope_vertices(n, edges)
    bad = [x for x in verts if any(2 * v not in (0, 1, 2) for v in x)]
    return {
        "n": n,
        "edge_count": len(edges),
        "vertex_count": len(verts),
        "non_half_integral_vertices": [[str(v) for v in x] for x in bad[:5]],
        "all_vertices_half_integral": len(bad) == 0,
    }


# ---------------------------------------------------------------------------
# Exact GF(2^t) projective-direction partitions
# ---------------------------------------------------------------------------

def gf_mul(a: int, b: int, t: int) -> int:
    mod = IRREDUCIBLE_POLY[t]
    res = 0
    while b:
        if b & 1:
            res ^= a
        b >>= 1
        a <<= 1
        if a & (1 << t):
            a ^= mod
    return res


def gf_pow(a: int, e: int, t: int) -> int:
    res = 1
    while e:
        if e & 1:
            res = gf_mul(res, a, t)
        a = gf_mul(a, a, t)
        e >>= 1
    return res


def gf_is_field(t: int) -> bool:
    q = 1 << t
    return all(gf_pow(a, q - 1, t) == 1 for a in range(1, q))


def gf_projective_directions(t: int):
    """Return the q+1 pairwise-orthogonal q-class partitions of range(q^2)."""
    if t not in IRREDUCIBLE_POLY:
        raise ValueError("no declared irreducible polynomial")
    if not gf_is_field(t):
        raise ValueError("declared polynomial is not a field modulus")
    q = 1 << t
    states = q * q
    parts = []
    for c in range(q):
        labels = []
        for s in range(states):
            x, y = divmod(s, q)
            labels.append(x ^ gf_mul(c, y, t))
        parts.append(canonical_partition(labels))
    parts.append(canonical_partition([s % q for s in range(states)]))
    return tuple(parts)


def verify_projective_directions(t: int, full_pairwise: bool = True):
    parts = gf_projective_directions(t)
    q = 1 << t
    states = q * q
    class_counts = [partition_class_count(p) for p in parts]
    mismatches = []
    pairs_checked = 0
    if full_pairwise:
        for i in range(len(parts)):
            for j in range(i + 1, len(parts)):
                pairs_checked += 1
                if not meet_discrete(parts[i], parts[j], states):
                    mismatches.append((i, j))
    return {
        "t": t,
        "q": q,
        "states": states,
        "direction_count": len(parts),
        "class_counts": class_counts,
        "all_class_counts_q": all(c == q for c in class_counts),
        "pairs_checked": pairs_checked,
        "meet_discrete_mismatches": mismatches,
        "ok": (len(parts) == q + 1 and all(c == q for c in class_counts)
               and not mismatches),
    }


def constant_partition(n: int):
    return (0,) * n


def discrete_partition(n: int):
    return tuple(range(n))


def construct_cover_realization(n: int, edges, x2, t: int, coloring=None):
    """Construct and verify the projective-direction realization for a cover."""
    q = 1 << t
    states = q * q
    dirs = gf_projective_directions(t) if any(v == 1 for v in x2) else ()
    half = [v for v in range(n) if x2[v] == 1]
    if half:
        if coloring is None:
            # compute a proper coloring greedily via backtracking exact χ
            chi = induced_half_chromatic(n, edges, x2)
            remap = {v: i for i, v in enumerate(half)}
            hes = [(remap[u], remap[v]) for u, v in edges if u in remap and v in remap]
            colors = find_coloring(chi, len(half), hes)
            coloring = {half[i]: colors[i] for i in range(len(half))}
        if max(coloring.values(), default=-1) >= len(dirs):
            return {"ok": False, "reason": "not enough directions", "required": max(coloring.values()) + 1, "available": len(dirs)}
    msg = []
    for v in range(n):
        if x2[v] == 0:
            msg.append(constant_partition(states))
        elif x2[v] == 1:
            msg.append(dirs[coloring[v]])
        elif x2[v] == 2:
            msg.append(discrete_partition(states))
        else:
            raise ValueError("bad x2")
    class_counts = [partition_class_count(p) for p in msg]
    edge_failures = []
    for u, v in edges:
        if not meet_discrete(msg[u], msg[v], states):
            edge_failures.append((u, v))
    return {
        "ok": not edge_failures,
        "t": t,
        "states": states,
        "class_counts": class_counts,
        "edge_failures": edge_failures,
        "coloring": dict(sorted(coloring.items())) if coloring else {},
    }


def find_coloring(k: int, n: int, edges):
    adj = [set() for _ in range(n)]
    for u, v in edges:
        adj[u].add(v)
        adj[v].add(u)
    colors = [-1] * n

    def rec(v):
        if v == n:
            return True
        forbidden = {colors[u] for u in adj[v] if colors[u] >= 0}
        for c in range(k):
            if c not in forbidden:
                colors[v] = c
                if rec(v + 1):
                    return True
                colors[v] = -1
        return False

    if not rec(0):
        raise RuntimeError("coloring failed")
    return tuple(colors)


# ---------------------------------------------------------------------------
# Exact base t=1 solver
# ---------------------------------------------------------------------------

def exact_base_solver(g: Graph, constants_allowed: bool = True):
    """Exhaustive exact solver over all partitions of 4 states (n<=4)."""
    if g.n > CAPS["base_exact_solver_n_max"]:
        raise ValueError("base exhaustive solver capped at n <= 4")
    allowed = [p for p in PARTITIONS4
               if constants_allowed or partition_class_count(p) >= 2]
    best_prod = None
    best_ceil = None
    min_prod_witness = None
    min_ceil_witness = None
    checked = 0
    for assignment in product(allowed, repeat=g.n):
        checked += 1
        ok = True
        for u, v in g.edges:
            if not meet_discrete(assignment[u], assignment[v], 4):
                ok = False
                break
        if not ok:
            continue
        qs = [partition_class_count(p) for p in assignment]
        prod = 1
        ceil_sum = 0
        for q in qs:
            prod *= q
            ceil_sum += ceil_log2_int(q)
        if best_prod is None or prod < best_prod:
            best_prod = prod
            min_prod_witness = qs
        if best_ceil is None or ceil_sum < best_ceil:
            best_ceil = ceil_sum
            min_ceil_witness = qs
    return {
        "n": g.n,
        "edges": list(g.edges),
        "constants_allowed": constants_allowed,
        "assignments_checked": checked,
        "min_product": best_prod,
        "min_product_profile": min_prod_witness,
        "min_ceiling_bits": best_ceil,
        "min_ceiling_profile": min_ceil_witness,
    }


def first_chromatic_gap_certificate():
    """Exact K_m base and threshold facts for m=2..9."""
    rows = []
    for m in range(2, 10):
        edges = [(u, v) for u in range(m) for v in range(u + 1, m)]
        cov = optimal_cover_and_threshold(m, edges)
        tau = cov["tau_f"]
        # C_t(K_m)=m*t iff m<=2^t+1 (proved; finite witness construction if so)
        treq = required_t_from_chi(m)
        rows.append({
            "m": m,
            "tau_f_num": tau.numerator,
            "tau_f_den": tau.denominator,
            "2_tau_f": str(2 * tau),
            "required_t": treq,
            "threshold_2pow_plus1": (1 << treq) + 1,
            "formula_holds_at_t": treq,
        })
    return rows


# ---------------------------------------------------------------------------
# Finite theorem checks
# ---------------------------------------------------------------------------

def clique_base_cost(m: int):
    """Exact t=1 clique optimum via clique search in the 15-state compatibility graph."""
    compat = [[meet_discrete(p, q, 4) for q in PARTITIONS4] for p in PARTITIONS4]
    # discrete is index with all singleton labels; self-compatible
    discrete_idx = [i for i, p in enumerate(PARTITIONS4) if partition_class_count(p) == 4][0]
    best_prod = None
    best_ceil = None
    best_profile = None
    # A clique multiset may use discrete multiple times, and each non-discrete
    # partition at most once (it is not self-compatible).
    non_disc = [i for i in range(len(PARTITIONS4)) if i != discrete_idx]

    def rec(chosen, start):
        nonlocal best_prod, best_ceil, best_profile
        if len(chosen) == m:
            qs = [partition_class_count(PARTITIONS4[i]) for i in chosen]
            prod = 1
            csum = 0
            for q in qs:
                prod *= q
                csum += ceil_log2_int(q)
            if best_prod is None or prod < best_prod:
                best_prod = prod
                best_profile = sorted(qs)
            if best_ceil is None or csum < best_ceil:
                best_ceil = csum
            return
        remaining = m - len(chosen)
        # option: add discrete (may repeat)
        chosen.append(discrete_idx)
        rec(chosen, start)
        chosen.pop()
        # option: add non-discrete candidates in increasing index
        for k in range(start, len(non_disc)):
            i = non_disc[k]
            if all(compat[i][j] for j in chosen):
                chosen.append(i)
                rec(chosen, k + 1)
                chosen.pop()

    rec([], 0)
    return {
        "m": m,
        "min_product": best_prod,
        "min_ceiling_bits": best_ceil,
        "min_product_profile": best_profile,
    }


def exact_base_atlas():
    rows = []
    for g in all_multigraph_atlas():
        if g.n > CAPS["base_exact_solver_n_max"]:
            continue
        for allowed in (True, False):
            row = exact_base_solver(g, allowed)
            cov = optimal_cover_and_threshold(g.n, g.edges)
            lower_int = 2 * cov["tau_f"]
            row["tau_f"] = str(cov["tau_f"])
            row["lp_lower_bits"] = str(lower_int)
            row["gap_log_bits_if_integer"] = (
                None if allowed and lower_int.denominator != 1 else None)
            if lower_int.denominator == 1:
                lb = lower_int.numerator
                row["log_gap_bits"] = (best_log_bits(row["min_product"]) - lb
                                       if row["min_product"] is not None else None)
                row["ceil_gap_bits"] = (row["min_ceiling_bits"] - lb
                                        if row["min_ceiling_bits"] is not None else None)
            rows.append(row)
    return rows


def best_log_bits(prod: int) -> int:
    """For the finite atlas checks every optimum product is a power of two."""
    if prod is None:
        return None
    k = 0
    while (1 << k) < prod:
        k += 1
    assert (1 << k) == prod, prod
    return k


def regularized_atlas_checks():
    rows = []
    for g in all_multigraph_atlas():
        cov = optimal_cover_and_threshold(g.n, g.edges)
        treq = cov["required_t"]
        row = {
            "n": g.n,
            "edges": list(g.edges),
            "tau_f": str(cov["tau_f"]),
            "two_tau": str(2 * cov["tau_f"]),
            "required_t": treq,
            "half_chromatic": cov["half_chromatic"],
            "chosen_cover_x2": cov["chosen_cover_x2"],
        }
        for t in (treq, treq + 1):
            res = construct_cover_realization(g.n, g.edges, cov["chosen_cover_x2"], t)
            expected_bits = Fraction(2 * t) * cov["tau_f"]
            class_counts = res["class_counts"]
            actual_log_bits = Fraction(0)
            actual_ceil_bits = 0
            for q in class_counts:
                # construction uses q in {1, 2^t, 4^t}
                if q == 1:
                    actual_ceil_bits += 0
                else:
                    e = ceil_log2_int(q)
                    assert 1 << e == q
                    actual_log_bits += Fraction(e)
                    actual_ceil_bits += e
            # unweighted check: exact power-of-two product and ceiling exponent
            prod = 1
            for q in class_counts:
                prod *= q
            exp = int(2 * t * cov["tau_f"])
            row[f"t{t}_ok"] = (
                res["ok"]
                and Fraction(actual_log_bits) == expected_bits
                and Fraction(actual_ceil_bits) == expected_bits
                and prod == 1 << exp
                and sum(ceil_log2_int(q) for q in class_counts) == exp
            )
            row[f"t{t}_product"] = prod
            row[f"t{t}_class_counts"] = class_counts
        rows.append(row)
    return rows


def weighted_theorem_checks():
    rows = []
    for g in all_multigraph_atlas():
        if g.n > CAPS["weighted_graph_n_max"]:
            continue
        verts = vertex_cover_polytope_vertices(g.n, g.edges)
        bad = [x for x in verts if any(2 * v not in (0, 1, 2) for v in x)]
        for weights in product(CAPS["weighted_checks_weights"], repeat=g.n):
            tau, covers = half_integral_cover_candidates(g.n, g.edges, list(weights))
            # exact LP optimum over enumerated vertices
            vertex_vals = [sum(Fraction(weights[v]) * x[v] for v in range(g.n))
                           for x in verts]
            lp_min = min(vertex_vals)
            # choose optimal cover minimizing threshold
            best = None
            for x2 in covers:
                chi = induced_half_chromatic(g.n, g.edges, x2)
                treq = required_t_from_chi(chi)
                cand = (treq, chi, x2)
                if best is None or cand < best:
                    best = cand
            treq, chi, x2 = best
            res = construct_cover_realization(g.n, g.edges, x2, treq)
            weighted_log = Fraction(0)
            weighted_ceil = Fraction(0)
            for v, q in enumerate(res["class_counts"]):
                if q == 1:
                    e = 0
                else:
                    e = ceil_log2_int(q)
                    assert 1 << e == q
                weighted_log += Fraction(weights[v]) * e
                weighted_ceil += Fraction(weights[v]) * e
            expected = Fraction(2 * treq) * tau
            rows.append({
                "n": g.n,
                "edges": list(g.edges),
                "weights": list(weights),
                "tau_f": str(tau),
                "lp_optimum": str(lp_min),
                "all_polytope_vertices_half_integral": not bad,
                "lp_matches_half_integral": lp_min == tau,
                "required_t": treq,
                "half_chromatic": chi,
                "construction_ok": res["ok"],
                "weighted_log_cost": str(weighted_log),
                "weighted_ceil_cost": str(weighted_ceil),
                "expected_2t_tau": str(expected),
                "log_equal": weighted_log == expected,
                "ceil_equal": weighted_ceil == expected,
                "passed": (not bad and lp_min == tau and res["ok"]
                           and weighted_log == expected and weighted_ceil == expected),
            })
    return rows


def weighted_rational_case():
    """Explicit rational-weight examples including zero weights."""
    g = Graph(4, ((0, 1), (0, 2), (1, 2), (2, 3)))
    weight_sets = [
        [Fraction(1, 3), Fraction(5, 2), Fraction(7, 4), Fraction(0)],
        [Fraction(2, 5), Fraction(0), Fraction(9, 2), Fraction(1, 6)],
    ]
    out = []
    for w in weight_sets:
        # half-integral covers with Fraction weights (core only supports ints
        # via multiplication, so enumerate scaled integers)
        den = 1
        for x in w:
            den = den * x.denominator // gcd_int(den, x.denominator)
        w_int = [int(x * den) for x in w]
        tau_int, covers = half_integral_cover_candidates(g.n, g.edges, w_int)
        tau = Fraction(tau_int, den)
        best = None
        for x2 in covers:
            chi = induced_half_chromatic(g.n, g.edges, x2)
            treq = required_t_from_chi(chi)
            cand = (treq, chi, x2)
            if best is None or cand < best:
                best = cand
        treq, chi, x2 = best
        res = construct_cover_realization(g.n, g.edges, x2, treq)
        cost = Fraction(0)
        for v, q in enumerate(res["class_counts"]):
            e = 0 if q == 1 else ceil_log2_int(q)
            assert q == 1 or (1 << e == q)
            cost += w[v] * e
        expected = Fraction(2 * treq) * tau
        out.append({
            "weights": [str(x) for x in w],
            "tau_f": str(tau),
            "required_t": treq,
            "construction_ok": res["ok"],
            "weighted_cost": str(cost),
            "expected_2t_tau": str(expected),
            "passed": res["ok"] and cost == expected,
        })
    return out


def gcd_int(a, b):
    while b:
        a, b = b, a % b
    return a
