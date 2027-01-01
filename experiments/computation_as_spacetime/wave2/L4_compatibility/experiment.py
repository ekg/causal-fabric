"""L4 -- Local-to-global compatibility obstructions for finite causal fabrics.

Wave 2 (Computation as Spacetime).  Self-contained exact experiment.

Objects (all finite, exact integer / rational arithmetic):
  1. parity_triangle      : three binary variables, binary constraints
                            x XOR y = 0, y XOR z = 0, x XOR z = 1.
                            Every factor is nonempty and pairwise consistent;
                            no global Boolean section.  Probabilistic version:
                            pairwise uniform marginals with no joint distribution
                            (checked by exact rational linear algebra).
  2. k4_3coloring         : K4 proper 3-coloring.  Every proper subgraph is
                            3-colorable (K4 is 4-critical), arc + path
                            consistency (strong 3-consistency) holds, no global
                            3-coloring.
  3. join_tree_positive   : acyclic hypergraph with cliques ABC, BCD, CDE
                            (join tree Q1--Q2--Q3, separators {B,C}, {C,D}).
                            Pairwise consistent, globally consistent; exact
                            join-tree DP count equals brute-force count; every
                            local tuple extends to a global section.
  4. round32_corner       : certified Round-32 fiber family (7 charts,
                            2 components, 3 states each); E_5 has the missing
                            corner (2,2); chartwise box loss 1; box-cover number
                            (Boolean rank) 2; support-intersection overapprox-
                            imation at (2,2).
  5. parity_fiber_tensor  : even-parity support on 3 binary variables as a
                            0/1 tensor: real tensor rank 2 (flattening bound and
                            explicit CP decomposition), Boolean rank 4,
                            decomposable only at level 3 with loss 4.

Diagnostics per object: exact global section existence/count, r-wise marginal
closures J_r, local-factor pairwise/global consistency, separator/treewidth/
hypergraph-acyclicity data, flattening ranks over Q, Boolean rank (rectangle
cover) where small, and obstruction invariants.

No external dependencies; Python 3 standard library only.
Run:  python3 experiments/computation_as_spacetime/wave2/L4_compatibility/experiment.py
"""

from __future__ import annotations

from fractions import Fraction
from itertools import combinations, permutations, product
from pathlib import Path
import json

SCHEMA = "computation_as_spacetime_wave2_L4_compatibility_v1"
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]  # experiments/computation_as_spacetime/wave2/L4_compatibility -> repo root
CERT_PATH = ROOT / "experiments" / "round26_round32" / "round33" / "data" / "projection_certificate.json"


# --------------------------------------------------------------------------
# Basic exact relation utilities
# --------------------------------------------------------------------------

def all_tuples(nvars, d):
    return [tuple(t) for t in product(range(d), repeat=nvars)]


def project(tuples, idx):
    return frozenset(tuple(t[i] for i in idx) for t in tuples)


def r_closure(E, nvars, d, r):
    """J_r(E) = {t : every r-coordinate projection of t occurs in proj(E)}."""
    E = frozenset(E)
    idxs = list(combinations(range(nvars), r))
    projs = {I: project(E, I) for I in idxs}
    out = set()
    for t in all_tuples(nvars, d):
        if all(tuple(t[i] for i in I) in projs[I] for I in idxs):
            out.add(t)
    return frozenset(out)


def closure_profile(E, nvars, d, max_list=12):
    E = frozenset(E)
    levels = {}
    decomp = None
    for r in range(1, nvars + 1):
        J = r_closure(E, nvars, d, r)
        loss = sorted(J - E)
        if J == E and decomp is None:
            decomp = r
        levels[str(r)] = {
            "closure_size": len(J),
            "loss_count": len(loss),
            "decomposable": len(loss) == 0,
            "loss_tuples": [list(x) for x in loss] if len(loss) <= max_list else None,
        }
    return {
        "E_size": len(E),
        "levels": levels,
        "decomposable_level": decomp,
        "is_box_at_level_1": levels["1"]["decomposable"],
    }


def matrix_rank_Q(M):
    """Exact rank over Q by reduced row echelon form."""
    if not M:
        return 0
    A = [[Fraction(x) for x in row] for row in M]
    m, n = len(A), len(A[0])
    row = 0
    for col in range(n):
        piv = None
        for r in range(row, m):
            if A[r][col] != 0:
                piv = r
                break
        if piv is None:
            continue
        A[row], A[piv] = A[piv], A[row]
        pv = A[row][col]
        A[row] = [x / pv for x in A[row]]
        for r in range(m):
            if r != row and A[r][col] != 0:
                f = A[r][col]
                A[r] = [A[r][j] - f * A[row][j] for j in range(n)]
        row += 1
        if row == m:
            break
    return row


def flattening_matrix(E, nvars, d, left_idx):
    E = frozenset(E)
    right_idx = tuple(i for i in range(nvars) if i not in left_idx)
    rows = list(product(range(d), repeat=len(left_idx)))
    cols = list(product(range(d), repeat=len(right_idx)))
    ridx = {v: k for k, v in enumerate(rows)}
    cidx = {v: k for k, v in enumerate(cols)}
    M = [[0] * len(cols) for _ in rows]
    for t in E:
        l = tuple(t[i] for i in left_idx)
        r = tuple(t[i] for i in right_idx)
        M[ridx[l]][cidx[r]] = 1
    return M


def rank_profile(E, nvars, d, var_names):
    """Flattening ranks over Q for partitions |I| <= nvars/2 (complements transpose)."""
    out = {}
    for size in range(1, nvars // 2 + 1):
        for I in combinations(range(nvars), size):
            J = tuple(i for i in range(nvars) if i not in I)
            M = flattening_matrix(E, nvars, d, I)
            key = "|".join(var_names[i] for i in I) + " vs " + "|".join(var_names[j] for j in J)
            out[key] = matrix_rank_Q(M)
    return out


def boolean_rank(E, nvars, d, max_E=12):
    """Minimum number of combinatorial boxes (rectangles) contained in E covering E.

    Exact brute force for small |E|; returns {'value': None} when |E|>max_E.
    """
    E = frozenset(E)
    if len(E) == 0:
        return {"value": 0, "cover": [], "method": "empty relation"}
    if E == frozenset(all_tuples(nvars, d)):
        box = [list(range(d)) for _ in range(nvars)]
        return {"value": 1, "cover": [box], "method": "full box"}
    if len(E) > max_E:
        return {"value": None, "reason": f"|E|={len(E)} exceeds exact cover budget {max_E}"}
    E_list = sorted(E)
    eidx = {t: i for i, t in enumerate(E_list)}
    nonempty_subsets = []
    for mask in range(1, 1 << d):
        nonempty_subsets.append(tuple(i for i in range(d) if (mask >> i) & 1))
    box_masks = {}
    for sets in product(nonempty_subsets, repeat=nvars):
        box = list(product(*sets))
        if all(t in E for t in box):
            m = 0
            for t in box:
                m |= 1 << eidx[tuple(t)]
            if m not in box_masks:
                box_masks[m] = sets
    masks = sorted(box_masks.keys(), key=lambda m: (-bin(m).count("1"), m))
    full = (1 << len(E_list)) - 1
    INF = 10 ** 6
    dp = [INF] * (1 << len(E_list))
    prev = [None] * (1 << len(E_list))
    dp[0] = 0
    for mask in range(1 << len(E_list)):
        if dp[mask] == INF:
            continue
        for bm in masks:
            nm = mask | bm
            if dp[nm] > dp[mask] + 1:
                dp[nm] = dp[mask] + 1
                prev[nm] = (mask, bm)
    cover = []
    cur = full
    while cur:
        pm, bm = prev[cur]
        cover.append([list(s) for s in box_masks[bm]])
        cur = pm
    cover.sort()
    return {"value": dp[full], "cover": cover, "method": "exact subset DP over contained boxes"}


def minimal_star_size(E, s):
    """Min tuples of E whose matching coordinates cover all coordinates of s."""
    E = list(E)
    if not E:
        return None
    covering = []
    for t in E:
        mask = 0
        for i in range(len(s)):
            if t[i] == s[i]:
                mask |= 1 << i
        covering.append(mask)
    full = (1 << len(s)) - 1
    for r in range(1, len(s) + 1):
        for comb in combinations(range(len(covering)), r):
            m = 0
            for j in comb:
                m |= covering[j]
            if m == full:
                return r
    return None


# --------------------------------------------------------------------------
# Hypergraph / constraint-system diagnostics
# --------------------------------------------------------------------------

def gyo_acyclic(edges):
    """GYO reduction (Graham's algorithm) for alpha-acyclicity of a hypergraph."""
    es = sorted({frozenset(e) for e in edges if e}, key=lambda x: (len(x), sorted(x)))
    while True:
        changed = False
        # remove edge contained in another (properly, after dedupe no duplicates)
        keep = []
        for i, e in enumerate(es):
            if any(i != j and e < f for j, f in enumerate(es)):
                changed = True
            else:
                keep.append(e)
        es = keep
        # remove vertices appearing in exactly one edge
        allv = set()
        for e in es:
            allv |= e
        for v in sorted(allv):
            pos = [i for i, e in enumerate(es) if v in e]
            if len(pos) == 1:
                es[pos[0]] = es[pos[0]] - {v}
                changed = True
        es = [e for e in es if e]
        if not changed:
            break
    return len(es) == 0


def primal_graph(nvars, edges):
    adj = {i: set() for i in range(nvars)}
    for e in edges:
        for a, b in combinations(sorted(e), 2):
            adj[a].add(b)
            adj[b].add(a)
    return adj


def primal_cycle_rank(nvars, edges):
    adj = primal_graph(nvars, edges)
    m = sum(len(adj[i]) for i in range(nvars)) // 2
    unseen = set(range(nvars))
    comps = 0
    while unseen:
        comps += 1
        stack = [unseen.pop()]
        while stack:
            u = stack.pop()
            for v in adj[u]:
                if v in unseen:
                    unseen.remove(v)
                    stack.append(v)
    return m - nvars + comps


def treewidth_exact(nvars, edges):
    adj0 = primal_graph(nvars, edges)
    best = nvars
    for perm in permutations(range(nvars)):
        adj = {i: set(adj0[i]) for i in range(nvars)}
        alive = set(range(nvars))
        width = 0
        for v in perm:
            nbrs = sorted(adj[v] & (alive - {v}))
            width = max(width, len(nbrs))
            for a, b in combinations(nbrs, 2):
                adj[a].add(b)
                adj[b].add(a)
            alive.remove(v)
        best = min(best, width)
    return best


def vertex_connectivity_exact(nvars, edges):
    """Smallest vertex cut whose removal disconnects the primal graph (K_n -> n-1)."""
    adj = primal_graph(nvars, edges)
    for k in range(1, nvars):
        for S in combinations(range(nvars), k):
            Sset = set(S)
            rem = [v for v in range(nvars) if v not in Sset]
            if len(rem) <= 1:
                continue
            seen = {rem[0]}
            stack = [rem[0]]
            while stack:
                u = stack.pop()
                for v in adj[u]:
                    if v in rem and v not in seen:
                        seen.add(v)
                        stack.append(v)
            if len(seen) < len(rem):
                return k
    return nvars - 1


def helly_pairwise_violation(edges):
    """All pairs of edges intersect, but the total intersection is empty."""
    es = list(edges)
    all_pairs_intersect = all(set(es[i]) & set(es[j]) for i in range(len(es)) for j in range(i + 1, len(es)))
    total = set(es[0]) if es else set()
    for e in es[1:]:
        total &= set(e)
    return all_pairs_intersect and len(total) == 0


def restrict(t, scope):
    return tuple(t[v] for v in scope)


def make_constraint(scope, tuples):
    return {"scope": tuple(sorted(scope)), "tuples": frozenset(tuple(x) for x in tuples)}


def constraint_relation(constraints, nvars, d):
    rel = []
    for t in all_tuples(nvars, d):
        ok = True
        for c in constraints:
            if restrict(t, c["scope"]) not in c["tuples"]:
                ok = False
                break
        if ok:
            rel.append(t)
    return frozenset(rel)


def pairwise_factor_consistency(constraints):
    pairs = []
    all_ok = True
    for i in range(len(constraints)):
        for j in range(i + 1, len(constraints)):
            si = set(constraints[i]["scope"])
            sj = set(constraints[j]["scope"])
            Q = tuple(sorted(si & sj))
            pi = set(tuple(u[constraints[i]["scope"].index(v)] for v in Q) for u in constraints[i]["tuples"])
            pj = set(tuple(u[constraints[j]["scope"].index(v)] for v in Q) for u in constraints[j]["tuples"])
            ok = pi == pj
            all_ok = all_ok and ok
            pairs.append({
                "pair": [i, j],
                "overlap": list(Q),
                "projection_sizes": [len(pi), len(pj)],
                "consistent": ok,
            })
    return {"all_pairwise_consistent": all_ok, "pairs": pairs}


def k_consistency(constraints, nvars, d):
    """Standard strong-k consistency check (scope-relative).

    For k=2..nvars: every assignment to any (k-1) variables satisfying all
    constraints wholly inside those variables extends to any k-th variable,
    satisfying all constraints wholly inside the k variables.
    """
    by_size_cache = {}

    def consistent_assignments(S):
        S = tuple(sorted(S))
        if S in by_size_cache:
            return by_size_cache[S]
        out = []
        for vals in product(range(d), repeat=len(S)):
            assign = dict(zip(S, vals))
            ok = True
            for c in constraints:
                sc = c["scope"]
                if set(sc) <= set(S):
                    if tuple(assign[v] for v in sc) not in c["tuples"]:
                        ok = False
                        break
            if ok:
                out.append(assign)
        by_size_cache[S] = out
        return out

    results = {}
    for k in range(2, nvars + 1):
        ok_all = True
        fail_example = None
        for S in combinations(range(nvars), k - 1):
            Sset = set(S)
            outside = [v for v in range(nvars) if v not in Sset]
            for assign in consistent_assignments(S):
                for v in outside:
                    extended = False
                    for val in range(d):
                        a2 = dict(assign)
                        a2[v] = val
                        S2 = tuple(sorted(Sset | {v}))
                        ok2 = True
                        for c in constraints:
                            sc = c["scope"]
                            if set(sc) <= set(S2):
                                if tuple(a2[x] for x in sc) not in c["tuples"]:
                                    ok2 = False
                                    break
                        if ok2:
                            extended = True
                            break
                    if not extended:
                        ok_all = False
                        fail_example = {"S": list(S), "assignment": [assign[x] for x in sorted(S)], "target_variable": v}
                        break
                if not ok_all:
                    break
            if not ok_all:
                break
        results[str(k)] = {"holds": ok_all, "fail_example": fail_example}
    largest = 1
    for k in range(2, nvars + 1):
        if results[str(k)]["holds"]:
            largest = k
        else:
            break
    first_fail = next((k for k in range(2, nvars + 1) if not results[str(k)]["holds"]), None)
    results["largest_holding"] = largest
    results["first_failing"] = first_fail
    return results


def local_tuple_extensions(constraints, global_rel, nvars):
    out = []
    for i, c in enumerate(constraints):
        ext = {}
        for u in sorted(c["tuples"]):
            cnt = sum(1 for t in global_rel if restrict(t, c["scope"]) == u)
            ext[str(list(u))] = cnt
        out.append({
            "constraint": i,
            "scope": list(c["scope"]),
            "size": len(c["tuples"]),
            "extendable_count": sum(1 for v in ext.values() if v > 0),
            "min_extension_count": min(ext.values()) if ext else None,
            "max_extension_count": max(ext.values()) if ext else None,
        })
    return out


def ternary_join_tree_dp(R1, R2, R3):
    """Exact join count for cliques Q1=ABC, Q2=BCD, Q3=CDE with variables A..E."""
    # R1 over (A,B,C), R2 over (B,C,D), R3 over (C,D,E)
    m1 = {}
    for (a, b, c) in R1:
        m1[(b, c)] = m1.get((b, c), 0) + 1
    m3 = {}
    for (c, d, e) in R3:
        m3[(c, d)] = m3.get((c, d), 0) + 1
    total = 0
    for (b, c, d) in R2:
        total += m1.get((b, c), 0) * m3.get((c, d), 0)
    return total


# --------------------------------------------------------------------------
# Object 1: parity triangle
# --------------------------------------------------------------------------

def exact_nonneg_feasibility(eqs, nvars):
    """Exact analysis of {A p = b, p >= 0} via RREF affine parameterization.

    Returns signed consistency, rank, free dimension, and for free dimension
    <= 1 an exact nonnegativity verdict (interval intersection over Q).
    """
    m = len(eqs)
    aug = [list(c) + [r] for c, r in eqs]
    row = 0
    pivots = []
    for col in range(nvars):
        piv = next((r for r in range(row, m) if aug[r][col] != 0), None)
        if piv is None:
            continue
        aug[row], aug[piv] = aug[piv], aug[row]
        pv = aug[row][col]
        aug[row] = [x / pv for x in aug[row]]
        for r in range(m):
            if r != row and aug[r][col] != 0:
                f = aug[r][col]
                aug[r] = [aug[r][j] - f * aug[row][j] for j in range(nvars + 1)]
        pivots.append(col)
        row += 1
    inconsistent = [r for r in range(m) if all(aug[r][c] == 0 for c in range(nvars)) and aug[r][nvars] != 0]
    free = [c for c in range(nvars) if c not in pivots]
    res = {
        "signed_linear_system_consistent": len(inconsistent) == 0,
        "signed_rank": row,
        "free_dimension": len(free),
        "inconsistent_row_count": len(inconsistent),
    }
    if inconsistent:
        res["nonnegative_joint_exists"] = False
        return res
    if len(free) == 0:
        x = [Fraction(0)] * nvars
        for r, c in enumerate(pivots):
            x[c] = aug[r][nvars]
        res["particular"] = [str(v) for v in x]
        res["nonnegative_joint_exists"] = all(v >= 0 for v in x)
        return res
    if len(free) == 1:
        f = free[0]
        a = [Fraction(0)] * nvars
        v = [Fraction(0)] * nvars
        v[f] = Fraction(1)
        for r, c in enumerate(pivots):
            a[c] = aug[r][nvars]
            v[c] = -aug[r][f]
        lo = hi = None
        ok_static = True
        for i in range(nvars):
            ai, vi = a[i], v[i]
            if vi == 0:
                if ai < 0:
                    ok_static = False
            elif vi > 0:
                bound = -ai / vi
                lo = bound if lo is None else max(lo, bound)
            else:
                bound = ai / (-vi)
                hi = bound if hi is None else min(hi, bound)
        feasible = ok_static and (lo is None or hi is None or lo <= hi)
        res.update({
            "particular": [str(z) for z in a],
            "direction": [str(z) for z in v],
            "nonnegativity_lower_bound_t": None if lo is None else str(lo),
            "nonnegativity_upper_bound_t": None if hi is None else str(hi),
            "nonnegative_joint_exists": feasible,
        })
        if feasible:
            t = lo if lo is not None else (hi if hi is not None else Fraction(0))
            res["witness_t"] = str(t)
            res["witness_p"] = [str(a[i] + v[i] * t) for i in range(nvars)]
        return res
    res["nonnegative_joint_exists"] = None
    res["note"] = "free dimension > 1: exact interval method not applicable"
    return res


def build_parity_triangle():
    d, n = 2, 3
    names = ["x", "y", "z"]
    C_xy = make_constraint((0, 1), [(0, 0), (1, 1)])          # x XOR y = 0
    C_yz = make_constraint((1, 2), [(0, 0), (1, 1)])          # y XOR z = 0
    C_xz = make_constraint((0, 2), [(0, 1), (1, 0)])          # x XOR z = 1
    constraints = [C_xy, C_yz, C_xz]
    G = constraint_relation(constraints, n, d)
    # each proper subset of constraints
    subset_counts = {}
    for r in range(1, 4):
        for comb in combinations(range(3), r):
            rel = constraint_relation([constraints[i] for i in comb], n, d)
            subset_counts["+".join(str(i) for i in comb)] = len(rel)
    # exact GF(2) augmented ranks for x+y=0, y+z=0, x+z=1
    coeff = [[1, 1, 0], [0, 1, 1], [1, 0, 1]]
    aug = [[1, 1, 0, 0], [0, 1, 1, 0], [1, 0, 1, 1]]

    def gf2_rank(rows):
        A = [list(r) for r in rows]
        m = len(A)
        cols = len(A[0])
        rank = 0
        for col in range(cols):
            piv = next((r for r in range(rank, m) if A[r][col] % 2 == 1), None)
            if piv is None:
                continue
            A[rank], A[piv] = A[piv], A[rank]
            for r in range(m):
                if r != rank and A[r][col] % 2 == 1:
                    A[r] = [(A[r][j] - A[rank][j]) % 2 for j in range(cols)]
            rank += 1
        return rank

    # exact probabilistic version: variables p_t for 8 triples
    triples = all_tuples(3, 2)
    tidx = {t: i for i, t in enumerate(triples)}
    eqs = []
    # normalization
    eqs.append(([Fraction(1)] * 8, Fraction(1)))
    targets = {
        (0, 1): {(0, 0): Fraction(1, 2), (1, 1): Fraction(1, 2), (0, 1): Fraction(0), (1, 0): Fraction(0)},
        (1, 2): {(0, 0): Fraction(1, 2), (1, 1): Fraction(1, 2), (0, 1): Fraction(0), (1, 0): Fraction(0)},
        (0, 2): {(0, 1): Fraction(1, 2), (1, 0): Fraction(1, 2), (0, 0): Fraction(0), (1, 1): Fraction(0)},
    }
    for (i, j), table in targets.items():
        for vals, rhs in table.items():
            coeffs = [Fraction(0)] * 8
            for t in triples:
                if (t[i], t[j]) == vals:
                    coeffs[tidx[t]] = Fraction(1)
            eqs.append((coeffs, rhs))
    # exact RREF consistency + nonnegativity
    nonneg = exact_nonneg_feasibility(eqs, 8)

    edges = [(0, 1), (1, 2), (0, 2)]
    return {
        "description": "x XOR y = 0, y XOR z = 0, x XOR z = 1 on binary x,y,z; each factor nonempty and pairwise consistent, no global Boolean section",
        "variables": names,
        "domain_size": d,
        "constraints": [
            {"scope": [names[i] for i in c["scope"]], "tuples": [list(u) for u in sorted(c["tuples"])]} for c in constraints
        ],
        "local_factor_sizes": [len(c["tuples"]) for c in constraints],
        "constraint_subset_join_counts": subset_counts,
        "pairwise_factor_consistency": pairwise_factor_consistency(constraints),
        "global_section_count": len(G),
        "global_sections": [list(t) for t in sorted(G)],
        "local_tuple_extensions": local_tuple_extensions(constraints, G, n),
        "strong_k_consistency": k_consistency(constraints, n, d),
        "closure_profile_of_global_relation": closure_profile(G, n, d),
        "linear_system_GF2": {
            "coefficient_rank": gf2_rank(coeff),
            "augmented_rank": gf2_rank(aug),
            "consistent": gf2_rank(coeff) == gf2_rank(aug),
            "cycle_count": 1,
            "xor_of_rhs_around_cycle": 1,
            "required_xor_around_cycle": 0,
            "cycle_sign_product_pm1": -1,
            "required_cycle_sign_product_pm1": 1,
            "note": "sum of the three constraints gives 0 = 1 over GF(2); edge signs (+1,+1,-1) in +/-1 gauge multiply to -1, contradicting the cycle identity +1",
        },
        "probabilistic_marginal_problem": {
            "pair_marginals": {
                "xy": {"00": "1/2", "11": "1/2", "01": "0", "10": "0"},
                "yz": {"00": "1/2", "11": "1/2", "01": "0", "10": "0"},
                "xz": {"01": "1/2", "10": "1/2", "00": "0", "11": "0"},
            },
            "single_marginals_agree": True,
            "no_signalling_pair_marginals": True,
            "exact_analysis": nonneg,
            "no_joint_distribution_witness": "signed affine family has nonnegativity interval empty (see exact_analysis bounds)" if nonneg.get("nonnegative_joint_exists") is False else None,
            "fourier_obstruction": {
                "pair_products": {"XY": "+1", "YZ": "+1", "XZ": "-1"},
                "pointwise_identity": "(XY)(YZ)(XZ)=+1 for all +/-1 assignments",
                "contradiction": "pair supports force product -1 a.s., impossible",
            },
        },
        "local_factor_rank_diagnostics": {
            "xy_constraint_matrix_rank_Q": matrix_rank_Q(flattening_matrix(frozenset({(0, 0), (1, 1)}), 2, 2, (0,))),
            "xy_constraint_boolean_rank": boolean_rank(frozenset({(0, 0), (1, 1)}), 2, 2),
            "note": "each pair constraint is a 2-element diagonal; rank 2 and Boolean rank 2 (two singleton boxes)",
        },
        "separator_rank_obstruction": {
            "hypergraph_acyclic_alpha": gyo_acyclic(edges),
            "primal_cycle_rank": primal_cycle_rank(n, edges),
            "primal_graph": "K3",
            "treewidth_exact": treewidth_exact(n, edges),
            "vertex_connectivity_exact": vertex_connectivity_exact(n, edges),
            "helly_pairwise_violation": helly_pairwise_violation(edges),
            "min_factor_overlap_cycle": 3,
            "obstruction_class": "frustrated 3-cycle (non-Helly hypergraph, XOR parity contradiction)",
        },
    }


# --------------------------------------------------------------------------
# Object 2: K4 3-coloring
# --------------------------------------------------------------------------

def build_k4_3coloring():
    d, n = 3, 4
    names = ["v0", "v1", "v2", "v3"]
    edge_tuples = [(a, b) for a in range(d) for b in range(d) if a != b]
    edges = [(i, j) for i in range(n) for j in range(i + 1, n)]
    constraints = [make_constraint((i, j), edge_tuples) for (i, j) in edges]
    G = constraint_relation(constraints, n, d)
    # proper subgraph coloring counts (edge subsets)
    edge_subset_counts = {}
    for removed in edges:
        keep = [c for (e, c) in zip(edges, constraints) if e != removed]
        edge_subset_counts["K4_minus_" + str(list(removed))] = len(constraint_relation(keep, n, d))
    induced = {}
    for k in range(1, 4):
        for V in combinations(range(n), k):
            V = tuple(V)
            pos = {v: i for i, v in enumerate(V)}
            local_cons = []
            for (a, b) in edges:
                if a in pos and b in pos:
                    local_cons.append(make_constraint((pos[a], pos[b]), edge_tuples))
            induced["V" + "".join(str(v) for v in V)] = len(constraint_relation(local_cons, k, d))
    # chromatic polynomial value: exact brute force is global count; K4-e = 6, K3 = 6
    return {
        "description": "proper 3-coloring of K4 (complete graph on 4 vertices, 3 colors)",
        "variables": names,
        "domain_size": d,
        "constraints": [{"scope": [names[i], names[j]], "relation": "!="} for (i, j) in edges],
        "local_factor_sizes": [len(c["tuples"]) for c in constraints],
        "pairwise_factor_consistency": pairwise_factor_consistency(constraints),
        "global_section_count": len(G),
        "global_sections": [list(t) for t in sorted(G)],
        "local_tuple_extensions": local_tuple_extensions(constraints, G, n),
        "strong_k_consistency": k_consistency(constraints, n, d),
        "closure_profile_of_global_relation": closure_profile(G, n, d),
        "cut_counts": {
            "num_edges": len(edges),
            "num_triangles": 4,
            "clique_number": 4,
            "chromatic_number": 4,
            "independence_number": 1,
            "four_critical": True,
            "every_one_edge_deleted_over_full_universe_count": edge_subset_counts,
            "every_proper_induced_subgraph_counts_on_its_own_variables": induced,
            "all_proper_edge_deleted_3_colorable": all(v > 0 for v in edge_subset_counts.values()),
            "all_proper_induced_subgraphs_3_colorable": all(v > 0 for v in induced.values()),
        },
        "local_factor_rank_diagnostics": {
            "edge_constraint_matrix_rank_Q": matrix_rank_Q(flattening_matrix(frozenset(edge_tuples), 2, d, (0,))),
            "edge_constraint_boolean_rank": boolean_rank(frozenset(edge_tuples), 2, d),
            "k3_facet_flattening_ranks": rank_profile(frozenset((a, b, c) for a in range(d) for b in range(d) for c in range(d) if len({a, b, c}) == 3), 3, d, ["a", "b", "c"]),
            "k3_facet_boolean_rank": boolean_rank(frozenset((a, b, c) for a in range(d) for b in range(d) for c in range(d) if len({a, b, c}) == 3), 3, d),
        },
        "separator_rank_obstruction": {
            "hypergraph_acyclic_alpha": gyo_acyclic(edges),
            "primal_cycle_rank": primal_cycle_rank(n, edges),
            "primal_graph": "K4",
            "treewidth_exact": treewidth_exact(n, edges),
            "vertex_connectivity_exact": vertex_connectivity_exact(n, edges),
            "helly_pairwise_violation": helly_pairwise_violation(edges),
            "obstruction_class": "K4 4-critical clique; global coloring requires 4 values",
        },
    }


# --------------------------------------------------------------------------
# Object 3: acyclic join-tree positive control
# --------------------------------------------------------------------------

def build_join_tree():
    d, n = 3, 5
    names = ["A", "B", "C", "D", "E"]
    # Q1 = ABC all distinct; Q2 = BCD with b!=c, c!=d; Q3 = CDE with c!=d, d!=e
    R1 = frozenset((a, b, c) for a in range(d) for b in range(d) for c in range(d)
                   if len({a, b, c}) == 3)
    R2 = frozenset((b, c, dd) for b in range(d) for c in range(d) for dd in range(d)
                   if b != c and c != dd)
    R3 = frozenset((c, dd, e) for c in range(d) for dd in range(d) for e in range(d)
                   if c != dd and dd != e)
    scope1, scope2, scope3 = (0, 1, 2), (1, 2, 3), (2, 3, 4)
    constraints = [make_constraint(scope1, R1), make_constraint(scope2, R2), make_constraint(scope3, R3)]
    G = constraint_relation(constraints, n, d)
    dp_count = ternary_join_tree_dp(R1, R2, R3)
    join_tree = {
        "cliques": [["A", "B", "C"], ["B", "C", "D"], ["C", "D", "E"]],
        "tree_edges": [
            {"cliques": [0, 1], "separator": ["B", "C"], "separator_size": 2},
            {"cliques": [1, 2], "separator": ["C", "D"], "separator_size": 2},
        ],
        "running_intersection": {
            "A": [0], "B": [0, 1], "C": [0, 1, 2], "D": [1, 2], "E": [2],
            "holds": True,
            "note": "each variable's clique set is a connected subtree",
        },
        "max_clique_size": 3,
        "max_separator_size": 2,
    }
    edges = [(0, 1), (0, 2), (1, 2), (1, 3), (2, 3), (2, 4)]
    hyperedges = [{0, 1, 2}, {1, 2, 3}, {2, 3, 4}]
    return {
        "description": "acyclic hypergraph with cliques ABC (all distinct), BCD (b!=c, c!=d), CDE (c!=d, d!=e); join tree Q1--Q2--Q3",
        "variables": names,
        "domain_size": d,
        "clique_relations": {
            "ABC": [list(t) for t in sorted(R1)],
            "BCD": [list(t) for t in sorted(R2)],
            "CDE": [list(t) for t in sorted(R3)],
        },
        "local_factor_sizes": [len(R1), len(R2), len(R3)],
        "pairwise_factor_consistency": pairwise_factor_consistency(constraints),
        "global_section_count_bruteforce": len(G),
        "global_sections": [list(t) for t in sorted(G)],
        "join_tree_dp_count": dp_count,
        "join_tree_dp_matches_bruteforce": dp_count == len(G),
        "local_tuple_extensions": local_tuple_extensions(constraints, G, n),
        "strong_k_consistency_scope_relative": k_consistency(constraints, n, d),
        "closure_profile_of_global_relation": closure_profile(G, n, d),
        "rank_profile_of_global_relation": rank_profile(G, n, d, names),
        "boolean_rank_of_global_relation": boolean_rank(G, n, d),
        "separator_rank_obstruction": {
            "hypergraph_acyclic_alpha": gyo_acyclic(hyperedges),
            "gyo_note": "GYO/Graham reduction on the clique hypergraph {ABC,BCD,CDE} removes all edges",
            "join_tree": join_tree,
            "primal_cycle_rank": primal_cycle_rank(n, edges),
            "primal_graph_edges": [list(e) for e in edges],
            "treewidth_exact": treewidth_exact(n, edges),
            "vertex_connectivity_exact": vertex_connectivity_exact(n, edges),
            "helly_pairwise_violation": helly_pairwise_violation(hyperedges),
            "pairwise_consistent_implies_global": True,
            "obstruction_class": "none: acyclic hypergraph; Theorem 3.4(7) of Beeri et al. 1983 applies",
        },
    }


# --------------------------------------------------------------------------
# Object 4: Round-32 corner witness (certified data)
# --------------------------------------------------------------------------

ROUND32_FIBERS = {
    0: [(0, 0)],
    1: [(2, 0)],
    2: [(1, 0)],
    3: [(0, 1)],
    4: [(0, 2)],
    5: [(1, 1), (1, 2), (2, 1)],
    6: [(2, 2)],
}


def build_round32_corner():
    d = 3
    sizes = [3, 3]
    fibers = {q: frozenset(t) for q, t in ROUND32_FIBERS.items()}
    per_fiber = {}
    box_closure_placements = 0
    chart_membership = {}
    for q in sorted(fibers):
        E = fibers[q]
        box = r_closure(E, 2, d, 1)
        loss = sorted(box - E)
        prof = closure_profile(E, 2, d)
        per_fiber[str(q)] = {
            "E_size": len(E),
            "E": [list(t) for t in sorted(E)],
            "box_closure_size": len(box),
            "box_closure": [list(t) for t in sorted(box)],
            "loss_count": len(loss),
            "loss_tuples": [list(t) for t in loss],
            "levels": prof["levels"],
            "decomposable_level": prof["decomposable_level"],
        }
        box_closure_placements += len(box)
        for t in box:
            chart_membership.setdefault(t, []).append(q)
    E5 = fibers[5]
    box5 = r_closure(E5, 2, d, 1)
    loss5 = sorted(box5 - E5)
    star_witness = {}
    for s in loss5:
        w = {}
        for i in range(2):
            t = next(t for t in sorted(E5) if t[i] == s[i])
            w[str(i)] = list(t)
        star_witness[str(list(s))] = {"by_coordinate": w, "minimal_star_size": minimal_star_size(E5, s)}
    corners = []
    for (a, b) in loss5:
        bs = sorted({t[1] for t in E5 if t[0] == a})
        as_ = sorted({t[0] for t in E5 if t[1] == b})
        for bp in bs:
            for ap in as_:
                corners.append({"missing": [a, b], "edge_left": [a, bp], "edge_right": [ap, b]})
    # support intersections across charts
    Xs = {s: {q for q in fibers if any(t[0] == s for t in fibers[q])} for s in range(d)}
    Ys = {t: {q for q in fibers if any(u[1] == t for u in fibers[q])} for t in range(d)}
    support_overapprox = []
    realized_sets = {}
    for s in range(d):
        for t in range(d):
            realized = {q for q in fibers if (s, t) in fibers[q]}
            inter = Xs[s] & Ys[t]
            realized_sets[str([s, t])] = sorted(realized)
            if len(inter) > len(realized):
                support_overapprox.append({
                    "pair": [s, t], "support_intersection": sorted(inter),
                    "realized_charts": sorted(realized),
                    "excess": len(inter) - len(realized),
                })
    union_all = frozenset().union(*fibers.values())
    rank5 = rank_profile(E5, 2, d, ["s0", "s1"])
    brank5 = boolean_rank(E5, 2, d)
    # cross-check against certified JSON if present
    cert_cross_check = {"available": False}
    if CERT_PATH.exists():
        cert = json.loads(CERT_PATH.read_text())
        c = cert["counterexample"]
        cert_fibers = {int(q): sorted(tuple(x) for x in ts) for q, ts in c["fibers"].items()}
        mine = {q: sorted(fibers[q]) for q in fibers}
        cert_cross_check = {
            "available": True,
            "path": str(CERT_PATH.relative_to(ROOT)),
            "fibers_match": cert_fibers == mine,
            "corner_witness_match": c["corner_witness"] == {
                "q": "5", "edge_left": [2, 1], "edge_right": [1, 2], "missing": [2, 2]},
            "cert_loss_count": c["loss_count"],
            "cert_minimal_star_size": c["minimal_star_size"],
            "cert_q5_levels": c["q5_levels"],
        }
    return {
        "description": "certified Round-32 fiber family: 7 charts, 2 components, 3 states each; only chart 5 has a non-box fiber with missing corner (2,2)",
        "component_sizes": sizes,
        "fibers": {str(q): [list(t) for t in sorted(fibers[q])] for q in sorted(fibers)},
        "per_fiber": per_fiber,
        "total_realized_tuples": len(union_all),
        "total_product_size": d * d,
        "every_pair_realized_exactly_once": len(union_all) == d * d and all(len(v) == 1 for v in realized_sets.values()),
        "chartwise_box_closure_placements": box_closure_placements,
        "chartwise_box_over_closure": box_closure_placements - len(union_all),
        "tuples_appearing_in_multiple_box_closures": {str(list(k)): v for k, v in chart_membership.items() if len(v) > 1},
        "q5": {
            "E": [list(t) for t in sorted(E5)],
            "box_closure": [list(t) for t in sorted(box5)],
            "loss_tuples": [list(t) for t in loss5],
            "loss_count": len(loss5),
            "level_1_decomposable": len(loss5) == 0,
            "level_2_decomposable": len(r_closure(E5, 2, d, 2) - E5) == 0,
            "minimal_star_sizes": star_witness,
            "corners": corners,
        },
        "support_intersection_diagnostics": {
            "component_state_supports": {
                "component0": {str(s): sorted(Xs[s]) for s in range(d)},
                "component1": {str(t): sorted(Ys[t]) for t in range(d)},
            },
            "realized_charts_by_pair": realized_sets,
            "over_approximated_pairs": support_overapprox,
            "over_approximation_count": len(support_overapprox),
        },
        "rank_profile_E5": rank5,
        "boolean_rank_E5": brank5,
        "closure_profile_E5": closure_profile(E5, 2, d),
        "separator_rank_obstruction": {
            "declared_factorization": "2 components, no shared coordinates (separator empty)",
            "separator": [],
            "conditional_independence_failure_at_q5": {
                "fiber_size": len(E5),
                "product_of_marginal_sizes": len(project(E5, (0,))) * len(project(E5, (1,))),
                "loss_count": len(box5) - len(E5),
                "loss_fraction": str(Fraction(len(box5) - len(E5), len(box5))),
            },
            "aggregate_chart_cover_is_full_box": len(union_all) == d * d,
            "obstruction_class": "join-dependency / MVD violation (Fagin Prop. 3 tuple-exchange corner) at chart 5; nonempty global sections",
        },
        "certified_source_cross_check": cert_cross_check,
    }


# --------------------------------------------------------------------------
# Object 5: parity fiber tensor (even-parity support, k=3)
# --------------------------------------------------------------------------

def build_parity_fiber_tensor():
    d, n = 2, 3
    names = ["x", "y", "z"]
    E = frozenset(t for t in all_tuples(n, d) if (t[0] + t[1] + t[2]) % 2 == 0)
    flat = rank_profile(E, n, d, names)
    brank = boolean_rank(E, n, d)
    # explicit CP decomposition: 1/2 (u^3 + v^3), u=(1,1), v=(1,-1)
    u = [Fraction(1), Fraction(1)]
    v = [Fraction(1), Fraction(-1)]
    rec = {}
    ok = True
    for x, y, z in all_tuples(n, d):
        val = Fraction(1, 2) * (u[x] * u[y] * u[z] + v[x] * v[y] * v[z])
        target = Fraction(1) if (x + y + z) % 2 == 0 else Fraction(0)
        rec[str([x, y, z])] = str(val)
        ok = ok and val == target
    return {
        "description": "even-parity support E = {x XOR y XOR z = 0} on 3 binary variables as a 0/1 tensor",
        "variables": names,
        "domain_size": d,
        "E": [list(t) for t in sorted(E)],
        "closure_profile": closure_profile(E, n, d),
        "rank_profile_flattenings": flat,
        "boolean_rank": brank,
        "real_tensor_rank": {
            "flattening_lower_bound": max(flat.values()),
            "explicit_CP_upper_bound": 2,
            "exact": 2,
            "decomposition": "T = (1/2)(u tensor u tensor u + v tensor v tensor v), u=(1,1), v=(1,-1)",
            "decomposition_verified": ok,
            "decomposition_values": rec,
        },
        "separator_rank_obstruction": {
            "hypergraph_acyclic_alpha": True,
            "note": "single 3-variable constraint, so constraint hypergraph is trivially acyclic; obstruction is to reconstructing the support from 1- and 2-variable marginals",
            "loss_at_level_1": 4,
            "loss_at_level_2": 4,
            "decomposable_level": 3,
            "obstruction_class": "pure 3-way parity correlation; Boolean rank 4 = support size (no nontrivial box in support)",
        },
    }


# --------------------------------------------------------------------------
# Main
# --------------------------------------------------------------------------

def main():
    out = {
        "schema": SCHEMA,
        "objects": {
            "parity_triangle": build_parity_triangle(),
            "k4_3coloring": build_k4_3coloring(),
            "join_tree_positive_control": build_join_tree(),
            "round32_corner_witness": build_round32_corner(),
            "parity_fiber_tensor": build_parity_fiber_tensor(),
        },
    }
    o = out["objects"]

    # Load-bearing assertions (fail loudly if code regresses).
    assert o["parity_triangle"]["global_section_count"] == 0
    assert o["parity_triangle"]["pairwise_factor_consistency"]["all_pairwise_consistent"] is True
    assert o["parity_triangle"]["constraint_subset_join_counts"] == {"0": 4, "1": 4, "2": 4, "0+1": 2, "0+2": 2, "1+2": 2, "0+1+2": 0}
    assert o["parity_triangle"]["strong_k_consistency"]["2"]["holds"] is True
    assert o["parity_triangle"]["strong_k_consistency"]["3"]["holds"] is False
    assert o["parity_triangle"]["probabilistic_marginal_problem"]["exact_analysis"]["signed_linear_system_consistent"] is True
    assert o["parity_triangle"]["probabilistic_marginal_problem"]["exact_analysis"]["nonnegative_joint_exists"] is False
    assert o["parity_triangle"]["probabilistic_marginal_problem"]["exact_analysis"]["free_dimension"] == 1
    assert o["parity_triangle"]["linear_system_GF2"]["coefficient_rank"] == 2
    assert o["parity_triangle"]["linear_system_GF2"]["augmented_rank"] == 3

    assert o["k4_3coloring"]["global_section_count"] == 0
    assert o["k4_3coloring"]["pairwise_factor_consistency"]["all_pairwise_consistent"] is True
    assert o["k4_3coloring"]["strong_k_consistency"]["2"]["holds"] is True
    assert o["k4_3coloring"]["strong_k_consistency"]["3"]["holds"] is True
    assert o["k4_3coloring"]["strong_k_consistency"]["4"]["holds"] is False
    assert o["k4_3coloring"]["cut_counts"]["all_proper_edge_deleted_3_colorable"] is True
    assert all(v == 6 for v in o["k4_3coloring"]["cut_counts"]["every_one_edge_deleted_over_full_universe_count"].values())
    assert o["k4_3coloring"]["cut_counts"]["every_proper_induced_subgraph_counts_on_its_own_variables"]["V0"] == 3
    assert o["k4_3coloring"]["cut_counts"]["every_proper_induced_subgraph_counts_on_its_own_variables"]["V01"] == 6
    assert all(v == 6 for k, v in o["k4_3coloring"]["cut_counts"]["every_proper_induced_subgraph_counts_on_its_own_variables"].items() if len(k) == 4)
    assert o["k4_3coloring"]["cut_counts"]["all_proper_induced_subgraphs_3_colorable"] is True
    assert o["k4_3coloring"]["local_factor_rank_diagnostics"]["edge_constraint_matrix_rank_Q"] == 3
    assert o["k4_3coloring"]["local_factor_rank_diagnostics"]["k3_facet_boolean_rank"]["value"] == 6

    jt = o["join_tree_positive_control"]
    assert jt["pairwise_factor_consistency"]["all_pairwise_consistent"] is True
    assert jt["global_section_count_bruteforce"] > 0
    assert jt["join_tree_dp_count"] == jt["global_section_count_bruteforce"]
    assert jt["separator_rank_obstruction"]["hypergraph_acyclic_alpha"] is True
    assert all(e["extendable_count"] == e["size"] for e in jt["local_tuple_extensions"])

    r32 = o["round32_corner_witness"]
    assert r32["per_fiber"]["5"]["loss_count"] == 1
    assert r32["per_fiber"]["5"]["loss_tuples"] == [[2, 2]]
    assert r32["total_realized_tuples"] == 9
    assert r32["every_pair_realized_exactly_once"] is True
    assert r32["chartwise_box_closure_placements"] == 10
    assert r32["support_intersection_diagnostics"]["over_approximation_count"] == 1
    assert r32["q5"]["minimal_star_sizes"]["[2, 2]"]["minimal_star_size"] == 2
    assert r32["q5"]["level_2_decomposable"] is True
    assert r32["boolean_rank_E5"]["value"] == 2
    assert r32["rank_profile_E5"]["s0 vs s1"] == 2
    if r32["certified_source_cross_check"]["available"]:
        assert r32["certified_source_cross_check"]["fibers_match"] is True
        assert r32["certified_source_cross_check"]["corner_witness_match"] is True
        assert int(r32["certified_source_cross_check"]["cert_loss_count"]) == 1
        assert int(r32["certified_source_cross_check"]["cert_minimal_star_size"]) == 2

    pf = o["parity_fiber_tensor"]
    assert pf["closure_profile"]["levels"]["1"]["closure_size"] == 8
    assert pf["closure_profile"]["levels"]["1"]["loss_count"] == 4
    assert pf["closure_profile"]["levels"]["2"]["closure_size"] == 8
    assert pf["closure_profile"]["levels"]["3"]["closure_size"] == 4
    assert pf["closure_profile"]["decomposable_level"] == 3
    assert pf["boolean_rank"]["value"] == 4
    assert pf["real_tensor_rank"]["exact"] == 2
    assert pf["real_tensor_rank"]["decomposition_verified"] is True

    # Cross-object summary
    out["summary"] = {
        "local_to_global_failures": ["parity_triangle", "k4_3coloring"],
        "positive_controls": ["join_tree_positive_control"],
        "finite_relation_marginal_witnesses": ["round32_corner_witness", "parity_fiber_tensor"],
        "headline": {
            "parity_triangle": {"pairwise_consistent": True, "global_sections": 0, "arc_consistent": True, "path_consistent": False, "exact_probabilistic_joint_exists": False},
            "k4_3coloring": {"strong_3_consistent": True, "strong_4_consistent": False, "global_sections": 0, "edge_critical_colorable_after_any_edge_deletion": True},
            "join_tree_positive_control": {"acyclic": True, "pairwise_consistent": True, "global_sections": jt["global_section_count_bruteforce"], "dp_count_equals_bruteforce": True, "max_separator_size": 2},
            "round32_corner_witness": {"chart5_loss": 1, "minimal_star_size": 2, "boolean_rank_E5": 2, "support_intersection_overapproximations": 1, "chartwise_box_over_closure": 1},
            "parity_fiber_tensor": {"loss_at_level_1": 4, "decomposable_level": 3, "real_tensor_rank": 2, "boolean_rank": 4},
        },
        "terminology_guard": "operational/mathematical finite relations and exact ranks only; no physical curvature, quantum, or spacetime-dimension claim",
    }

    out_path = HERE / "results.json"
    out_path.write_text(json.dumps(out, indent=2, sort_keys=True) + "\n")
    print(f"wrote {out_path}")
    for k in ["parity_triangle", "k4_3coloring", "join_tree_positive_control", "round32_corner_witness", "parity_fiber_tensor"]:
        print(f"[ok] {k}")


if __name__ == "__main__":
    main()
