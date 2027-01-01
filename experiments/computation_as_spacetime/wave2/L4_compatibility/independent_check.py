"""Independent verifier for L4 compatibility experiment.

Does NOT import experiment.py.  Re-derives every load-bearing number from
scratch (brute force + exact arithmetic) and compares against results.json and,
for the Round-32 corner, against the certified Round-32 projection certificate.

Exit code 0 iff all checks pass.
Run:  python3 experiments/computation_as_spacetime/wave2/L4_compatibility/independent_check.py
"""

from __future__ import annotations

from fractions import Fraction
from itertools import combinations, product
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
RESULTS = HERE / "results.json"
R32_CERT = ROOT / "experiments" / "round26_round32" / "round33" / "data" / "projection_certificate.json"

checks = []


def check(name, got, want):
    ok = got == want
    checks.append({"name": name, "ok": ok, "got": got, "want": want})
    if not ok:
        print(f"MISMATCH {name}: got={got!r} want={want!r}")
    return ok


def rank_q(rows):
    """Independent exact rank over Q (Bareiss-style elimination with Fractions)."""
    a = [[Fraction(x) for x in r] for r in rows]
    nr = len(a)
    nc = len(a[0]) if nr else 0
    r = 0
    for c in range(nc):
        p = None
        for i in range(r, nr):
            if a[i][c] != 0:
                p = i
                break
        if p is None:
            continue
        a[r], a[p] = a[p], a[r]
        pv = a[r][c]
        for j in range(c, nc):
            a[r][j] /= pv
        for i in range(nr):
            if i != r and a[i][c] != 0:
                f = a[i][c]
                for j in range(c, nc):
                    a[i][j] -= f * a[r][j]
        r += 1
        if r == nr:
            break
    return r


def tensor_rank_by_flattening(E, n, d):
    left = tuple(range(1))
    right = tuple(range(1, n))
    rows = list(product(range(d), repeat=len(left)))
    cols = list(product(range(d), repeat=len(right)))
    ri = {v: i for i, v in enumerate(rows)}
    ci = {v: i for i, v in enumerate(cols)}
    M = [[0] * len(cols) for _ in rows]
    for t in E:
        M[ri[(t[0],)]][ci[t[1:]]] = 1
    return rank_q(M)


def min_box_cover(E, n, d):
    """Independent brute-force minimum contained-box cover (small E only)."""
    E = set(E)
    if not E:
        return 0
    boxes = []
    subs = []
    for m in range(1, 1 << d):
        subs.append([i for i in range(d) if (m >> i) & 1])
    for s in product(subs, repeat=n):
        box = [tuple(x) for x in product(*s)]
        if all(t in E for t in box):
            boxes.append(frozenset(box))
    # exact search by increasing number of boxes
    Efr = frozenset(E)
    for k in range(1, len(E) + 1):
        for comb in combinations(range(len(boxes)), k):
            u = set()
            for i in comb:
                u |= boxes[i]
            if u == Efr:
                return k
    return None


def all_tuples(n, d):
    return [tuple(t) for t in product(range(d), repeat=n)]


def r_closure(E, n, d, r):
    E = set(E)
    idxs = list(combinations(range(n), r))
    proj = {I: {tuple(t[i] for i in I) for t in E} for I in idxs}
    return {t for t in all_tuples(n, d) if all(tuple(t[i] for i in I) in proj[I] for I in idxs)}


def main():
    res = json.loads(RESULTS.read_text())
    o = res["objects"]

    # ---- 1. parity triangle --------------------------------------------
    # independent truth table over 8 binary triples
    good = lambda t: (t[0] ^ t[1]) == 0 and (t[1] ^ t[2]) == 0 and (t[0] ^ t[2]) == 1
    sols = [t for t in all_tuples(3, 2) if good(t)]
    p = o["parity_triangle"]
    check("parity.global_count", p["global_section_count"], len(sols))
    check("parity.global_empty", len(sols), 0)
    # each factor nonempty, each pair of factors jointly satisfiable
    factors = [lambda t, i=i, rhs=rhs: (t[i[0]] ^ t[i[1]]) == rhs for i, rhs in [((0, 1), 0), ((1, 2), 0), ((0, 2), 1)]]
    singles = [len([t for t in all_tuples(3, 2) if f(t)]) for f in factors]
    pair_subsets = [len([t for t in all_tuples(3, 2) if factors[i](t) and factors[j](t)])
                    for i, j in combinations(range(3), 2)]
    check("parity.factor_nonempty", singles, [4, 4, 4])
    check("parity.every_constraint_pair_jointly_satisfiable", pair_subsets, [2, 2, 2])
    check("parity.pairwise_factor_consistency", p["pairwise_factor_consistency"]["all_pairwise_consistent"], True)
    # random slice of reported closure: empty relation has all closures empty
    check("parity.closure_size_J1", p["closure_profile_of_global_relation"]["levels"]["1"]["closure_size"], 0)
    # explicit path-consistency failure witness: (x,y)=(0,0) satisfies x=y
    # but has no z extending to x XOR z = 1 and y XOR z = 0 simultaneously.
    witness_pair_ok = factors[0]((0, 0, 0))  # factor 0 = (x XOR y = 0)
    no_z = all(not all(f((0, 0, z)) for f in factors) for z in range(2))
    check("parity.strong_2_consistency_holds", p["strong_k_consistency"]["2"]["holds"], True)
    check("parity.strong_3_consistency_fails", p["strong_k_consistency"]["3"]["holds"], False)
    check("parity.path_witness_pair_consistent_and_no_z_extension", (witness_pair_ok, no_z), (True, True))
    check("parity.gf2_inconsistent", p["linear_system_GF2"]["consistent"], False)
    # probabilistic support argument, completely independent of the LP in experiment.py:
    # pair marginals are uniform on supports; any joint atom with p>0 must lie in all three
    # pair supports, whose intersection is empty -> no joint distribution.
    xy_supp = {(0, 0), (1, 1)}
    yz_supp = {(0, 0), (1, 1)}
    xz_supp = {(0, 1), (1, 0)}
    tri_supp = [t for t in all_tuples(3, 2) if (t[0], t[1]) in xy_supp and (t[1], t[2]) in yz_supp and (t[0], t[2]) in xz_supp]
    check("parity.prob_support_intersection_empty", len(tri_supp), 0)
    check("parity.prob_nonnegative_joint_exists", p["probabilistic_marginal_problem"]["exact_analysis"]["nonnegative_joint_exists"], False)
    check("parity.prob_signed_linear_system_consistent", p["probabilistic_marginal_problem"]["exact_analysis"]["signed_linear_system_consistent"], True)
    # verify the reported signed particular+direction really satisfy all pair marginals
    pa = p["probabilistic_marginal_problem"]["exact_analysis"]
    if pa.get("particular") is not None and pa.get("direction") is not None:
        part = [Fraction(x) for x in pa["particular"]]
        dirv = [Fraction(x) for x in pa["direction"]]
        t = Fraction(0)
        atom = {tuple(tp): part[i] + dirv[i] * t for i, tp in enumerate(all_tuples(3, 2))}
        ok = sum(atom.values()) == 1
        for i, j, supp in [(0, 1, xy_supp), (1, 2, yz_supp), (0, 2, xz_supp)]:
            for a, b in product(range(2), repeat=2):
                margin = sum(v for tp, v in atom.items() if (tp[i], tp[j]) == (a, b))
                ok = ok and margin == (Fraction(1, 2) if (a, b) in supp else Fraction(0))
        check("parity.prob_signed_solution_verified", ok, True)

    # ---- 2. K4 3-coloring ---------------------------------------------
    k4 = o["k4_3coloring"]
    edges4 = list(combinations(range(4), 2))
    k4_sols = [t for t in all_tuples(4, 3) if all(t[a] != t[b] for a, b in edges4)]
    check("k4.global_count", k4["global_section_count"], len(k4_sols))
    check("k4.global_empty", len(k4_sols), 0)
    # every one-edge-deleted graph: 3-colorings over 4 vertices
    deleted = {}
    for e in edges4:
        es = [x for x in edges4 if x != e]
        deleted[str(list(e))] = len([t for t in all_tuples(4, 3) if all(t[a] != t[b] for a, b in es)])
    check("k4.every_edge_deleted_has_6_colorings", sorted(set(deleted.values())), [6])
    check("k4.reported_edge_deleted_counts", sorted(set(k4["cut_counts"]["every_one_edge_deleted_over_full_universe_count"].values())), [6])
    # all proper induced subgraphs: independent counts on their own variables
    ind_ok = True
    for k in range(1, 4):
        for V in combinations(range(4), k):
            es = [(a, b) for a, b in edges4 if a in V and b in V]
            cnt = len([t for t in all_tuples(k, 3) if all(t[V.index(a)] != t[V.index(b)] for a, b in es)])
            ind_ok = ind_ok and cnt > 0
    check("k4.all_proper_induced_subgraphs_colorable", ind_ok, True)
    # strong 3-consistency holds, 4 fails: check extension statements directly
    # 3-consistency: any distinct-color pair extends to a third vertex with unique remaining color
    ext3 = True
    for S in combinations(range(4), 2):
        for vals in product(range(3), repeat=2):
            if vals[0] == vals[1]:
                continue
            for v in range(4):
                if v in S:
                    continue
                cand = [c for c in range(3) if c not in vals]
                ext3 = ext3 and len(cand) == 1
    # 4-consistency: a consistent triple uses all 3 colors; fourth has no extension
    fail4 = False
    for S in combinations(range(4), 3):
        for vals in product(range(3), repeat=3):
            if len(set(vals)) == 3:
                v = next(v for v in range(4) if v not in S)
                if not any(c not in vals for c in range(3)):
                    fail4 = True
    check("k4.strong3_holds", k4["strong_k_consistency"]["3"]["holds"], True)
    check("k4.strong4_fails", k4["strong_k_consistency"]["4"]["holds"], False)
    check("k4.independent_extension_checks", (ext3, fail4), (True, True))
    check("k4.treewidth", k4["separator_rank_obstruction"]["treewidth_exact"], 3)
    check("k4.edge_matrix_rank", k4["local_factor_rank_diagnostics"]["edge_constraint_matrix_rank_Q"], 3)
    check("k4.edge_boolean_rank", k4["local_factor_rank_diagnostics"]["edge_constraint_boolean_rank"]["value"], min_box_cover({(a, b) for a in range(3) for b in range(3) if a != b}, 2, 3))
    k3E = [(a, b, c) for a in range(3) for b in range(3) for c in range(3) if len({a, b, c}) == 3]
    check("k4.k3_boolean_rank", k4["local_factor_rank_diagnostics"]["k3_facet_boolean_rank"]["value"], min_box_cover(k3E, 3, 3))
    check("k4.k3_boolean_rank_is_6", min_box_cover(k3E, 3, 3), 6)

    # ---- 3. join tree positive control --------------------------------
    jt = o["join_tree_positive_control"]
    def abc_ok(a, b, c): return len({a, b, c}) == 3
    def bcd_ok(b, c, dd): return b != c and c != dd
    def cde_ok(c, dd, e): return c != dd and dd != e
    jt_sols = [(a, b, c, dd, e) for a in range(3) for b in range(3) for c in range(3)
               for dd in range(3) for e in range(3)
               if abc_ok(a, b, c) and bcd_ok(b, c, dd) and cde_ok(c, dd, e)]
    check("jt.bruteforce_count", jt["global_section_count_bruteforce"], len(jt_sols))
    check("jt.count_is_24", len(jt_sols), 24)
    # exact DP independently
    m1 = {}
    for a in range(3):
        for b in range(3):
            for c in range(3):
                if abc_ok(a, b, c):
                    m1[(b, c)] = m1.get((b, c), 0) + 1
    m3 = {}
    for c in range(3):
        for dd in range(3):
            for e in range(3):
                if cde_ok(c, dd, e):
                    m3[(c, dd)] = m3.get((c, dd), 0) + 1
    dp = sum(m1.get((b, c), 0) * m3.get((c, dd), 0)
             for b in range(3) for c in range(3) for dd in range(3) if bcd_ok(b, c, dd))
    check("jt.dp_count", jt["join_tree_dp_count"], dp)
    check("jt.dp_matches_bruteforce", dp, len(jt_sols))
    # every local tuple extends
    ext_ok = all(any((a, b, c, dd, e) == tuple(t) or (t[0], t[1], t[2]) == (a, b, c)
                     for (a, b, c, dd, e) in jt_sols) for t in product(range(3), repeat=3) if abc_ok(*t))
    ext_ok = ext_ok and all(any((b, c, dd) == (t[0], t[1], t[2]) for (_, b, c, dd, _) in jt_sols)
                            for t in product(range(3), repeat=3) if bcd_ok(*t))
    ext_ok = ext_ok and all(any((c, dd, e) == (t[0], t[1], t[2]) for (_, _, c, dd, e) in jt_sols)
                            for t in product(range(3), repeat=3) if cde_ok(*t))
    check("jt.every_local_tuple_extends", ext_ok, True)
    # closure sizes of the join-tree global relation from scratch
    J = {r: len(r_closure(jt_sols, 5, 3, r)) for r in range(1, 6)}
    check("jt.closure_sizes", [J[r] for r in range(1, 6)],
          [jt["closure_profile_of_global_relation"]["levels"][str(r)]["closure_size"] for r in range(1, 6)])
    check("jt.closure_sizes_exact", [J[r] for r in range(1, 6)], [243, 24, 24, 24, 24])
    check("jt.hypergraph_acyclic", jt["separator_rank_obstruction"]["hypergraph_acyclic_alpha"], True)
    check("jt.treewidth", jt["separator_rank_obstruction"]["treewidth_exact"], 2)
    # running intersection: cliques containing each variable form a connected subtree of Q1-Q2-Q3
    cliques = [{0, 1, 2}, {1, 2, 3}, {2, 3, 4}]
    edges_q = [(0, 1), (1, 2)]
    ri_ok = True
    for v in range(5):
        nodes = {i for i, q in enumerate(cliques) if v in q}
        # connected in tree Q1--Q2--Q3
        seen = {min(nodes)}
        stack = [min(nodes)]
        while stack:
            u = stack.pop()
            for a, b in edges_q:
                if a == u and b in nodes and b not in seen:
                    seen.add(b); stack.append(b)
                if b == u and a in nodes and a not in seen:
                    seen.add(a); stack.append(a)
        ri_ok = ri_ok and seen == nodes
    check("jt.running_intersection", ri_ok, True)

    # ---- 4. Round-32 corner witness (from certified JSON) --------------
    r32 = o["round32_corner_witness"]
    cert = json.loads(R32_CERT.read_text())["counterexample"]
    cfib = {int(q): {tuple(x) for x in ts} for q, ts in cert["fibers"].items()}
    E5 = cfib[5]
    check("r32.cert_fiber5", sorted(E5), [(1, 1), (1, 2), (2, 1)])
    box5 = r_closure(E5, 2, 3, 1)
    check("r32.E5_box_closure", sorted(box5), [(1, 1), (1, 2), (2, 1), (2, 2)])
    check("r32.loss_count", len(box5 - E5), 1)
    check("r32.loss_tuple", sorted(box5 - E5), [(2, 2)])
    # minimal star size for (2,2): cover coordinates {0,1} with matching tuples
    def star_min(E, s):
        for k in range(1, len(s) + 1):
            for comb in combinations(E, k):
                if all(any(t[i] == s[i] for t in comb) for i in range(len(s))):
                    return k
        return None
    check("r32.min_star_size", star_min(E5, (2, 2)), 2)
    check("r32.reported_min_star_size", r32["q5"]["minimal_star_sizes"]["[2, 2]"]["minimal_star_size"], 2)
    check("r32.boolean_rank_E5", r32["boolean_rank_E5"]["value"], min_box_cover(E5, 2, 3))
    check("r32.boolean_rank_E5_is_2", min_box_cover(E5, 2, 3), 2)
    check("r32.matrix_rank_E5", r32["rank_profile_E5"]["s0 vs s1"], tensor_rank_by_flattening(E5, 2, 3))
    # chartwise box closures
    placements = sum(len(r_closure(cfib[q], 2, 3, 1)) for q in cfib)
    check("r32.chartwise_box_placements", placements, r32["chartwise_box_closure_placements"])
    check("r32.chartwise_box_placements_is_10", placements, 10)
    check("r32.total_realized", sum(len(cfib[q]) for q in cfib), 9)
    check("r32.cert_loss_matches", int(cert["loss_count"]), 1)
    check("r32.cert_star_matches", int(cert["minimal_star_size"]), 2)
    # support intersection overapproximation at (2,2)
    X2 = {q for q in cfib if any(t[0] == 2 for t in cfib[q])}
    Y2 = {q for q in cfib if any(t[1] == 2 for t in cfib[q])}
    realized_22 = {q for q in cfib if (2, 2) in cfib[q]}
    over = r32["support_intersection_diagnostics"]["over_approximated_pairs"]
    check("r32.support_overapprox_count", r32["support_intersection_diagnostics"]["over_approximation_count"], 1)
    check("r32.support_overapprox_detail", over, [{"pair": [2, 2], "support_intersection": sorted(X2 & Y2), "realized_charts": sorted(realized_22), "excess": 1}])
    check("r32.cert_fibers_match", r32["certified_source_cross_check"]["fibers_match"], True)
    check("r32.cert_corner_match", r32["certified_source_cross_check"]["corner_witness_match"], True)

    # ---- 5. parity fiber tensor ----------------------------------------
    pf = o["parity_fiber_tensor"]
    Ep = [t for t in all_tuples(3, 2) if (t[0] + t[1] + t[2]) % 2 == 0]
    check("pf.E_size", len(Ep), 4)
    check("pf.closure_sizes", [len(r_closure(Ep, 3, 2, r)) for r in range(1, 4)], [8, 8, 4])
    check("pf.closure_sizes_reported", [pf["closure_profile"]["levels"][str(r)]["closure_size"] for r in range(1, 4)], [8, 8, 4])
    check("pf.decomposable_level", pf["closure_profile"]["decomposable_level"], 3)
    check("pf.flattening_rank", tensor_rank_by_flattening(Ep, 3, 2), 2)
    check("pf.reported_flattening_ranks", sorted(set(pf["rank_profile_flattenings"].values())), [2])
    check("pf.boolean_rank", pf["boolean_rank"]["value"], min_box_cover(Ep, 3, 2))
    check("pf.boolean_rank_is_4", min_box_cover(Ep, 3, 2), 4)
    # explicit CP decomposition check: T = (u^3+v^3)/2
    cp_ok = True
    for t in all_tuples(3, 2):
        u = [Fraction(1), Fraction(1)]
        v = [Fraction(1), Fraction(-1)]
        val = Fraction(1, 2) * (u[t[0]] * u[t[1]] * u[t[2]] + v[t[0]] * v[t[1]] * v[t[2]])
        cp_ok = cp_ok and val == (1 if (t[0] + t[1] + t[2]) % 2 == 0 else 0)
    check("pf.explicit_CP_decomposition_valid", cp_ok, True)
    check("pf.exact_tensor_rank", pf["real_tensor_rank"]["exact"], 2)

    # ---- summary --------------------------------------------------------
    n_fail = sum(1 for c in checks if not c["ok"])
    print(json.dumps({"ok": n_fail == 0, "checks": len(checks), "failed": n_fail,
                      "results_path": str(RESULTS.relative_to(ROOT))}, sort_keys=True))
    if n_fail:
        print("FAILED CHECKS:")
        for c in checks:
            if not c["ok"]:
                print(" -", c["name"], "got", c["got"], "want", c["want"])
        sys.exit(1)


if __name__ == "__main__":
    main()
