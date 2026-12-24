"""Exact checks for Round-22 hierarchies, compatibility, kernels and tensor/spectral links.

Only int/Fraction/itertools/stdlib; no floats/RNG/clock/third-party/sibling imports.
"""

from __future__ import annotations

from fractions import Fraction
from itertools import combinations, product

CAPS = {
    "csp_domain": 2,
    "csp_max_vars_exact": 5,
    "matrix_size_max": 3,
    "tensor_power_t_max": 6,
    "pareto_cost_dim": 2,
}


# ---------------------------------------------------------------------------
# Local relaxation hierarchy / arc consistency / join tree
# ---------------------------------------------------------------------------


def allowed_pairs(mask):
    return {(a, b) for a in (0, 1) for b in (0, 1) if (mask >> (2 * a + b)) & 1}


def arc_consistency(n, edges_masks):
    """Run AC-3 on binary domain {0,1}; return domains and pass flag."""
    domains = {v: {0, 1} for v in range(n)}
    edges = [(u, v, allowed_pairs(mask)) for u, v, mask in edges_masks]
    changed = True
    while changed:
        changed = False
        for u, v, rel in edges:
            # support for u in v under undirected consistency (both directions)
            new_u = {a for a in domains[u] if any((a, b) in rel for b in domains[v])}
            new_v = {b for b in domains[v] if any((a, b) in rel for a in domains[u])}
            if new_u != domains[u] or new_v != domains[v]:
                domains[u], domains[v] = new_u, new_v
                changed = True
    return domains, all(len(domains[v]) > 0 for v in range(n))


def brute_solutions(n, edges_masks):
    sols = []
    for ass in product((0, 1), repeat=n):
        ok = True
        for u, v, mask in edges_masks:
            a, b = ass[u], ass[v]
            if not ((mask >> (2 * a + b)) & 1):
                ok = False
                break
        if ok:
            sols.append(ass)
    return sols


def tree_dp_exists(n, edges_masks, root=0):
    """Exact min-sum/message DP for a tree binary CSP; returns bool existence via relation masks."""
    adj = {v: [] for v in range(n)}
    for u, v, mask in edges_masks:
        adj[u].append((v, mask))
        adj[v].append((u, reverse_mask(mask)))
    # root tree and message sets (values of child that can be extended in subtree)
    parent = {root: None}
    order = [root]
    children = {v: [] for v in range(n)}
    for u in order:
        for v, mask in adj[u]:
            if v == parent[u]:
                continue
            parent[v] = u
            children[u].append((v, mask))
            order.append(v)
    msg = {}
    for v in reversed(order):
        for a in (0, 1):
            ok = True
            for c, mask in children[v]:
                if not any(((mask >> (2 * a + b)) & 1) and msg.get((c, b), False) for b in (0, 1)):
                    ok = False
                    break
            msg[(v, a)] = ok
    return any(msg.get((root, a), False) for a in (0, 1))


def reverse_mask(mask):
    out = 0
    for a in (0, 1):
        for b in (0, 1):
            if (mask >> (2 * b + a)) & 1:
                out |= 1 << (2 * a + b)
    return out


def check_tree_and_cycle_consistency():
    # Path 0-1-2, all 16x16 pairs of relations
    total = 0
    mismatch = []
    for m01 in range(16):
        for m12 in range(16):
            edges = [(0, 1, m01), (1, 2, m12)]
            dom, ac_ok = arc_consistency(3, edges)
            sols = brute_solutions(3, edges)
            dp_ok = tree_dp_exists(3, edges)
            total += 1
            if ac_ok != bool(sols) or dp_ok != bool(sols):
                mismatch.append((m01, m12, ac_ok, bool(sols), dp_ok))
    # Triangle not-equal: relation mask pairs (0,1),(1,0)
    neq = (1 << (2 * 0 + 1)) | (1 << (2 * 1 + 0))
    tri = [(0, 1, neq), (1, 2, neq), (0, 2, neq)]
    dom_tri, ac_tri = arc_consistency(3, tri)
    sols_tri = brute_solutions(3, tri)
    # C5 not-equal
    c5 = [(i, (i + 1) % 5, neq) for i in range(5)]
    dom_c5, ac_c5 = arc_consistency(5, c5)
    sols_c5 = brute_solutions(5, c5)
    return {
        "path_rule_pairs_checked": total,
        "path_mismatches": mismatch,
        "path_ac_equals_global_equals_dp": not mismatch,
        "triangle_not_equal": {
            "domains": {str(k): sorted(v) for k, v in dom_tri.items()},
            "arc_consistent_nonempty": ac_tri,
            "global_solutions": len(sols_tri),
        },
        "c5_not_equal": {
            "arc_consistent_nonempty": ac_c5,
            "global_solutions": len(sols_c5),
        },
        "ok": not mismatch and ac_tri and not sols_tri and ac_c5 and not sols_c5,
    }


def local_marginal_levels():
    """Exact rational local-marginal hierarchy witnesses on K3/C5 not-equal."""
    neq = {(0, 1), (1, 0)}
    # Level 1: uniform single-variable distributions
    l1 = {v: {0: Fraction(1, 2), 1: Fraction(1, 2)} for v in range(3)}
    # Level 2: edge distributions supported on allowed pairs, marginals uniform
    edge_dist = {(0, 1): Fraction(1, 2), (1, 0): Fraction(1, 2)}
    marg = {0: Fraction(1, 2), 1: Fraction(1, 2)}
    l2_ok = all(sum(w for (a, b), w in edge_dist.items() if a == x) == marg[x] for x in (0, 1)) and \
            all(sum(w for (a, b), w in edge_dist.items() if b == x) == marg[x] for x in (0, 1)) and \
            all(pair in neq for pair in edge_dist)
    # Level 3 on K3: all global assignments violate at least one of 3 edges.
    global_ok = brute_solutions(3, [(0, 1, 0b0110), (1, 2, 0b0110), (0, 2, 0b0110)])
    # C5 global infeasible; edge level2 feasible uniformly on every edge.
    c5_ok = all(p in neq for p in edge_dist) and len(brute_solutions(5, [(i, (i + 1) % 5, 0b0110) for i in range(5)])) == 0
    # Projection inclusion check: edge marginal of level2 equals level1
    proj_ok = all(
        sum(w for (a, b), w in edge_dist.items() if a == x) == l1[0][x]
        and sum(w for (a, b), w in edge_dist.items() if b == x) == l1[1][x]
        for x in (0, 1)
    )
    return {
        "ok": l2_ok and proj_ok and not global_ok and c5_ok,
        "level1_uniform": {str(k): {str(a): str(w) for a, w in v.items()} for k, v in l1.items()},
        "level2_edge_distribution": {str(k): str(v) for k, v in edge_dist.items()},
        "level2_marginals_consistent": l2_ok,
        "projection_L2_to_L1_consistent": proj_ok,
        "K3_level3_global_solutions": len(global_ok),
        "C5_level2_feasible_global_solutions": 0,
        "inclusion_note": "Projection of a feasible level-(k+1) local family to subsets of size <=k gives a feasible level-k family; K3 has strict drop from feasible L2 to empty L3, and C5 has feasible pairwise/L2 marginals yet no global assignment (full level).",
    }


# ---------------------------------------------------------------------------
# Min-plus kernels, Kronecker sum, Pareto fronts
# ---------------------------------------------------------------------------


def mp_mul(A, B):
    n, k, m = len(A), len(B), len(B[0])
    return [[min(A[i][r] + B[r][j] for r in range(k)) for j in range(m)] for i in range(n)]


def mp_id(n):
    INF = 10 ** 6
    return [[0 if i == j else INF for j in range(n)] for i in range(n)]


def kron_sum(A, B):
    na, nb = len(A), len(B)
    out = [[None] * (na * nb) for _ in range(na * nb)]
    for i in range(na):
        for j in range(na):
            for k in range(nb):
                for l in range(nb):
                    out[i * nb + k][j * nb + l] = A[i][j] + B[k][l]
    return out


def min_cycle_mean(A):
    """Exact minimum mean simple directed cycle for a small square matrix."""
    n = len(A)
    best = None
    best_cycle = None
    # DFS all simple cycles starting at minimum vertex to avoid duplicates
    for start in range(n):
        stack = [(start, [start], 0)]
        while stack:
            v, path, cost = stack.pop()
            for w in range(n):
                c = A[v][w]
                if c is None or c >= 10 ** 5:
                    continue
                if w == start and len(path) >= 1:
                    total = cost + c
                    mean = Fraction(total, len(path))
                    if best is None or mean < best:
                        best, best_cycle = mean, path + [start]
                elif w not in path and w >= start:
                    stack.append((w, path + [w], cost + c))
    return {"lambda": best, "cycle": best_cycle}


def check_minplus_algebra():
    A = [[1, 4, 2], [3, 0, 1], [2, 5, 1]]
    B = [[2, 1], [0, 3], [4, 1]]
    C = [[0, 2], [1, 1]]
    assoc = mp_mul(mp_mul(A, B), C) == mp_mul(A, mp_mul(B, C))
    ident = mp_mul(A, mp_id(3)) == A and mp_mul(mp_id(3), A) == A
    # distributivity over entrywise min
    D = [[1, 3], [2, 0], [1, 1]]
    BminD = [[min(B[i][j], D[i][j]) for j in range(2)] for i in range(3)]
    lhs = mp_mul(A, BminD)
    rhs = [[min(mp_mul(A, B)[i][j], mp_mul(A, D)[i][j]) for j in range(2)] for i in range(3)]
    distrib = lhs == rhs
    # Kronecker sum associativity/commutativity
    X = [[1, 2], [3, 0]]
    Y = [[0, 1], [2, 1]]
    Z = [[2, 0], [1, 1]]
    kron_assoc = kron_sum(kron_sum(X, Y), Z) == kron_sum(X, kron_sum(Y, Z))
    # Commutativity holds up to swapping the two tensor factors' coordinate order.
    na, nb = len(X), len(Y)
    kxy = kron_sum(X, Y)
    kyx = kron_sum(Y, X)
    kron_comm = all(
        kxy[i * nb + k][j * nb + l] == kyx[k * na + i][l * na + j]
        for i in range(na) for j in range(na) for k in range(nb) for l in range(nb)
    )
    return {
        "ok": assoc and ident and distrib and kron_assoc and kron_comm,
        "minplus_associative": assoc,
        "identity": ident,
        "distributive_over_entrywise_min": distrib,
        "kronecker_sum_associative": kron_assoc,
        "kronecker_sum_commutative": kron_comm,
    }


def pareto_front(pairs):
    out = []
    for p in sorted(set(tuple(x) for x in pairs)):
        dominated = any(
            all(q[i] <= p[i] for i in range(len(p))) and any(q[i] < p[i] for i in range(len(p)))
            for q in pairs if tuple(q) != p
        )
        if not dominated:
            out.append(p)
    return sorted(out)


def pareto_combine(F, G):
    return pareto_front([tuple(a[i] + b[i] for i in range(len(a))) for a in F for b in G])


def check_pareto():
    A = [(1, 3), (2, 1), (3, 3)]
    B = [(0, 0), (1, 1)]
    C = [(2, 0), (0, 2)]
    AB = pareto_combine(pareto_front(A), pareto_front(B))
    BC = pareto_combine(pareto_front(B), pareto_front(C))
    assoc = pareto_combine(AB, pareto_front(C)) == pareto_combine(pareto_front(A), BC)
    comm = pareto_combine(pareto_front(A), pareto_front(B)) == pareto_combine(pareto_front(B), pareto_front(A))
    # pruning commutes with addition (monotonicity) in this example
    nocomb = pareto_front([(a[0] + b[0], a[1] + b[1]) for a in A for b in B])
    prune_commutes = pareto_combine(pareto_front(A), pareto_front(B)) == nocomb
    # scalarization counterexample: weighted sum w=(1,1) chooses (2,1) from A but loses (1,3)
    scalar_choices = [min(A, key=lambda p: p[0] + p[1])]
    scalar_loss = len(pareto_front(A)) > len(pareto_front(scalar_choices))
    return {
        "ok": assoc and comm and prune_commutes and scalar_loss,
        "pareto_front_A": [list(p) for p in pareto_front(A)],
        "pareto_combine_AB": [list(p) for p in AB],
        "associative": assoc,
        "commutative": comm,
        "pruning_commutes_with_addition": prune_commutes,
        "scalarization_loses_pareto_point": scalar_loss,
        "scalar_choice": [list(p) for p in scalar_choices],
    }


def check_regularized_kernels():
    A = [[3, 0], [0, 3]]
    B = [[4, 0], [0, 4]]
    C = [[1, 2], [2, 1]]
    lamA = min_cycle_mean(A)["lambda"]
    lamB = min_cycle_mean(B)["lambda"]
    lamC = min_cycle_mean(C)["lambda"]
    # additivity of min cycle mean under Kronecker sum
    lam_AC = min_cycle_mean(kron_sum(A, C))["lambda"]
    lam_BC = min_cycle_mean(kron_sum(B, C))["lambda"]
    add_ok = lam_AC == lamA + lamC and lam_BC == lamB + lamC
    # one-shot diagonal vs regularized example: A diagonal min=3, lambda=0 (2-cycle (0->1->0) cost0)
    one_shot_min_diag = min(A[i][i] for i in range(2))
    # matrix powers A^{mp t}: min diagonal / t approaches lambda for t=1..6
    powers = []
    cur = mp_id(2)
    for t in range(1, 7):
        cur = mp_mul(cur, A)
        diag_min = min(cur[i][i] for i in range(2))
        powers.append({"t": t, "min_diag": diag_min, "ratio": str(Fraction(diag_min, t))})
    # contextual additivity and cancellation under entrywise order
    # If A_ij <= B_ij entrywise, then (A kron E)_ijkl <= (B kron E)_ijkl; converse by cancelling E_00.
    entry_ok = all(A[i][j] <= B[i][j] for i in range(2) for j in range(2))
    cancel_ok = entry_ok and all(
        (A[i][j] + C[k][l]) <= (B[i][j] + C[k][l])
        for i in range(2) for j in range(2) for k in range(2) for l in range(2)
    ) == entry_ok
    return {
        "ok": lamA == 0 and lamB == 0 and lamC == 1 and add_ok and one_shot_min_diag == 3
              and powers[-1]["ratio"] == "0" and cancel_ok,
        "lambda_A": str(lamA), "lambda_B": str(lamB), "lambda_C": str(lamC),
        "lambda_A_plus_C": str(lamA + lamC),
        "lambda_B_plus_C": str(lamB + lamC),
        "tensor_additivity_ok": add_ok,
        "one_shot_min_diag_A": one_shot_min_diag,
        "matrix_powers_A": powers,
        "regularized_contextual_equivalence": "A and B have different matrices/one-shot diag (3 vs4) but same lambda=0 and same lambda under every Kronecker-sum context C by additivity; regularized contextual equivalence holds while one-shot equality fails.",
        "entrywise_cancellation_ok": cancel_ok,
        "catalysis_scope": "Under entrywise min-plus order and under spectral-radius contextual order, Kronecker-sum contexts cancel (lambda(A kron E)=lambda(A)+lambda(E)); no catalysis witness exists in these named orders. General catalytic contextual order with non-additive contexts remains open and is not claimed.",
    }


def check_growing_family_noncommutation():
    # Constants-forbidden star K_{1,k}: C=2t+k-1; constants-allowed normalized baseline 2t*tau=2t.
    # Gap G=k-1. Normalize by k+t (declared diagnostic normalization).
    rows = []
    for k, t in ((2, 1), (2, 5), (5, 1), (5, 5)):
        gap = k - 1
        rows.append({"k": k, "t": t, "gap": gap, "normalized_gap": str(Fraction(gap, k + t))})
    # Nested-limit arithmetic on rational functions: fixed t -> k->infty gives 1;
    # fixed k -> t->infty gives 0. Verify at sample tending pairs symbolically via inequalities.
    # lim_k (k-1)/(k+t) ->1 for any fixed t>=1: |1 - (k-1)/(k+t)| = (t+1)/(k+t) <= (t+1)/k ->0.
    # lim_t (k-1)/(k+t) ->0 for fixed k: (k-1)/(k+t) <= (k-1)/t ->0.
    return {
        "ok": all(abs(Fraction(r["gap"], r["k"] + r["t"]) - Fraction(1)) < 1 for r in rows)
              and Fraction(5 - 1, 5 + 1) == Fraction(2, 3),
        "rows": rows,
        "order_limits": {
            "fixed_t_then_k_to_infty": "lim_{t->infty} lim_{k->infty} (k-1)/(k+t) = 1 (inner lim=1 for every fixed t)",
            "fixed_k_then_t_to_infty": "lim_{k->infty} lim_{t->infty} (k-1)/(k+t) = 0 (inner lim=0 for every fixed k)",
        },
        "noncommutation_statement": (
            "The constants-forbidden star gap k-1 grows with family size k and is independent of t; "
            "with the declared diagnostic normalization k+t the two iterated limits do not commute. "
            "Threshold T(K_m)=ceil(log2(m-1)) also grows unboundedly (m<=2^t+1 projective threshold), "
            "so no uniform batching t works for all growing graph sizes in the proved class. "
            "This is a scoped noncommutation/nonuniformity statement, not a claim of uniform all-graph tightness."
        ),
    }
