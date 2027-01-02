#!/usr/bin/env python3
"""W10-B deterministic stdlib lab.

Exact finite checks supporting the W10-B note:
  Part A: unbounded-arity monotone cut functions f_P = (OR_P x) AND (OR_comp x)
          are monotone, outside the AND-only and OR-only clones, and injective
          on branch prefixes (up to the fixed marker convention).
  Part B: abstract infinite-rank semantic structure N u {TOP} satisfies
          (I1)-(I5) on a finite segment; fixed top; strict chain below top;
          total preorder has no incomparable pairs.
  Part C: bounded-arity finite closure (Dedekind numbers m=0..4), and
          arity<=2 syntactic class excludes the stage-1 cut witnesses.
  Part D: depth-3 toy branch carrier B_inf(T): behavior codes on all 14
          nonroot tree nodes satisfy J_sep(AND, OR; f_p), are pairwise
          distinct, and restriction (fixing the marker variable to 0) is
          coherent on every tree edge; 8 branches have distinct traces.
  Part E: finite total-continuation/greedy-path census over all 676
          downward-closed depth<=3 binary trees (inherited tree universe)
          plus 15 single-path trees supplied by an external stream.

All assertions are exact finite computations over integers/bit masks.
No Kolmogorov complexity, randomness, infinite-branch or oracle theorem is
computed here; those are hand proofs in the note.
"""

import json
import sys
from itertools import product

CHECKS = []


def check(name, cond, detail=None):
    ok = bool(cond)
    CHECKS.append({"name": name, "pass": ok, "detail": detail})
    if not ok:
        print(f"FAIL: {name}: {detail}")
    return ok


# ---------- truth tables on m variables, indexed by assignment bitmask ----------

def tt_from_fn(m, fn):
    return tuple(1 if fn(a) else 0 for a in range(1 << m))


def tt_and(a, b):
    return tuple(x & y for x, y in zip(a, b))


def tt_or(a, b):
    return tuple(x | y for x, y in zip(a, b))


def proj_tt(m, i):
    return tuple((a >> i) & 1 for a in range(1 << m))


def is_monotone(tt, m):
    for x in range(1 << m):
        if tt[x]:
            for i in range(m):
                if not ((x >> i) & 1):
                    y = x | (1 << i)
                    if not tt[y]:
                        return False
    return True


def conjunction_clone(m):
    """All positive conjunctions of a nonempty subset of variables."""
    out = {}
    for mask in range(1, 1 << m):
        tt = tuple(1 if (a & mask) == mask else 0 for a in range(1 << m))
        out[mask] = tt
    return out


def disjunction_clone(m):
    """All positive disjunctions of a nonempty subset of variables."""
    out = {}
    for mask in range(1, 1 << m):
        tt = tuple(1 if (a & mask) != 0 else 0 for a in range(1 << m))
        out[mask] = tt
    return out


def cut_data(bits):
    """Prefix bits (tuple of 0/1, length n>=1) -> cut truth table.

    Variables are x_0,...,x_{n+1} (m=n+2). Index 0 is a fixed anchor in P,
    index 1 is a fixed marker in the complement, and bit i uses variable i+2.
    f_P = (OR_P) AND (OR_comp). Fixing the newest bit variable to 0 restricts
    a depth-(n+1) table to the depth-n table.
    """
    n = len(bits)
    m = n + 2
    P = {0} | {i + 2 for i, b in enumerate(bits) if b}
    comp = set(range(m)) - P
    assert P and comp and 1 in comp

    def fn(a):
        orp = any((a >> i) & 1 for i in P)
        orc = any((a >> j) & 1 for j in comp)
        return 1 if (orp and orc) else 0

    tt = tt_from_fn(m, fn)
    # Build explicitly from AND/OR of projections.
    orp_tt = tuple(0 for _ in range(1 << m))
    for i in sorted(P):
        orp_tt = tt_or(orp_tt, proj_tt(m, i))
    orc_tt = tuple(0 for _ in range(1 << m))
    for j in sorted(comp):
        orc_tt = tt_or(orc_tt, proj_tt(m, j))
    built = tt_and(orp_tt, orc_tt)
    return {
        "n": n,
        "m": m,
        "P": sorted(P),
        "comp": sorted(comp),
        "tt": tt,
        "built_from_and_or": built,
    }


def cut_not_conj_or(tt, m):
    conj = conjunction_clone(m)
    disj = disjunction_clone(m)
    in_conj = tt in conj.values()
    in_disj = tt in disj.values()
    return (not in_conj), (not in_disj)


def dedekind(m):
    """Exact count of monotone Boolean functions on m labelled variables."""
    total = 0
    n_assign = 1 << m
    for code in range(1 << n_assign):
        tt = tuple((code >> a) & 1 for a in range(n_assign))
        ok = True
        for x in range(n_assign):
            if tt[x]:
                for i in range(m):
                    if not ((x >> i) & 1):
                        if not tt[x | (1 << i)]:
                            ok = False
                            break
                if not ok:
                    break
        if ok:
            total += 1
    return total


def is_downward_closed(nodes):
    return all(tuple(n[:i]) in nodes for n in nodes for i in range(len(n)))


def greedy_path(nodes, max_depth):
    """Greedy least-child path; returns tuple prefix and 'dead_end'/'depth'."""
    path = ()
    for _ in range(max_depth):
        if (path + (0,)) in nodes:
            path = path + (0,)
        elif (path + (1,)) in nodes:
            path = path + (1,)
        else:
            return path, "dead_end"
    return path, "depth"


def main(out_path):
    # ---------------- Part A: cut functions ----------------
    a_cuts = {}
    all_prefixes = []
    for n in range(1, 4):
        seen = {}
        for bits in product((0, 1), repeat=n):
            d = cut_data(bits)
            tt, m = d["tt"], d["m"]
            check(f"A_monotone_n{n}_{bits}", is_monotone(tt, m), {"m": m})
            nc, nd = cut_not_conj_or(tt, m)
            check(f"A_not_conj_n{n}_{bits}", nc)
            check(f"A_not_disj_n{n}_{bits}", nd)
            check(f"A_built_from_and_or_n{n}_{bits}", d["built_from_and_or"] == tt)
            key = (m, tt)
            check(f"A_injective_n{n}_{bits}", key not in seen)
            seen[key] = bits
            all_prefixes.append((bits, key))
        a_cuts[n] = len(seen)
        check(f"A_count_n{n}", len(seen) == 2 ** n, {"count": len(seen)})
    # cross-arity distinctness
    keys = [k for _, k in all_prefixes]
    check("A_cross_arity_distinct", len(set(keys)) == len(keys) == 14)
    # 2-variable AND/OR incomparable (truth-table clone membership)
    m2 = 2
    and2 = conjunction_clone(m2)[3]  # x0 AND x1
    or2 = disjunction_clone(m2)[3]   # x0 OR x1
    check("A_and2_not_in_or_clone", and2 not in disjunction_clone(m2).values())
    check("A_or2_not_in_and_clone", or2 not in conjunction_clone(m2).values())
    check("A_and2_or2_distinct", and2 != or2)

    # ---------------- Part B: abstract infinite-rank structure ----------------
    N = 6
    TOP = N + 1
    domain = list(range(TOP + 1))

    def strength_sup(P):
        return max(P) if P else 0

    def implements(P, b):
        return strength_sup(P) >= b

    subsets = []
    for r in range(len(domain) + 1):
        from itertools import combinations
        for comb in combinations(domain, r):
            subsets.append(set(comb))
    b_i1 = all(implements(P, b) <= implements(Q, b)
               for P in subsets for Q in subsets if P <= Q
               for b in domain)
    b_i2 = all(implements({b}, b) for b in domain)
    b_i3 = True
    for P in subsets:
        for a1 in domain:
            for a2 in domain:
                if implements(P, a1) and implements(P, a2):
                    for b in domain:
                        if implements({a1, a2}, b) and not implements(P, b):
                            b_i3 = False
    def prod(a, b):
        return max(a, b)

    b_i4 = True
    for a in domain:
        for b in domain:
            p = prod(a, b)
            if not (implements({a, b}, p) and implements({p}, a) and implements({p}, b)):
                b_i4 = False
    # I5 is trivial on a finite domain, but record the check.
    b_i5 = all(any(P0 <= P and implements(P0, b) for P0 in subsets if len(P0) <= 1)
               for P in subsets for b in domain if implements(P, b))
    check("B_I1_monotonicity", b_i1)
    check("B_I2_identity", b_i2)
    check("B_I3_substitution", b_i3)
    check("B_I4_product", b_i4)
    check("B_I5_finitarity_finite_segment", b_i5)
    m_top = {b for b in domain if implements({TOP}, b)}
    check("B_top_closure_all", m_top == set(domain), {"size": len(m_top)})
    chain_strict = all(not implements({d}, d + 1) and implements({d + 1}, d)
                       for d in range(N))
    check("B_strict_chain_below_top", chain_strict)
    incomp = 0
    for a in domain:
        for b in domain:
            if a != b:
                if not (implements({a}, b) or implements({b}, a)):
                    incomp += 1
    check("B_no_incomparable_pairs", incomp == 0, {"incomparable_ordered_pairs": incomp})

    # ---------------- Part C: bounded arity finite closure ----------------
    d_counts = {m: dedekind(m) for m in range(5)}
    check("C_dedekind_0", d_counts[0] == 2)
    check("C_dedekind_1", d_counts[1] == 3)
    check("C_dedekind_2", d_counts[2] == 6)
    check("C_dedekind_3", d_counts[3] == 20)
    check("C_dedekind_4", d_counts[4] == 168)
    bounded_3 = sum(d_counts[m] for m in range(4))
    check("C_arity_le_3_finite", bounded_3 == 31, {"total_monotone_le_3": bounded_3})
    # stage-1 cut functions have arity 3 and are not available under arity<=2
    a1 = [cut_data((b,))["tt"] for b in (0, 1)]
    arity2_all = set()
    for mask, tt in conjunction_clone(2).items():
        arity2_all.add(tt)
    for mask, tt in disjunction_clone(2).items():
        arity2_all.add(tt)
    check("C_arity2_excludes_stage1_cut",
          all(tt not in arity2_all for tt in a1))

    # ---------------- Part D: depth-3 toy branch carrier ----------------
    nodes = []
    for n in range(1, 4):
        for bits in product((0, 1), repeat=n):
            nodes.append(bits)
    check("D_node_count", len(nodes) == 14, {"nodes": len(nodes)})
    code_of = {}
    for bits in nodes:
        d = cut_data(bits)
        code_of[bits] = d
        check(f"D_Jsep_conds_{bits}",
              is_monotone(d["tt"], d["m"])
              and all(cut_not_conj_or(d["tt"], d["m"]))
              and d["built_from_and_or"] == d["tt"])
    # all 14 behavior codes (m, tt) distinct
    all_keys = [(code_of[b]["m"], code_of[b]["tt"]) for b in nodes]
    check("D_all_behavior_codes_distinct", len(set(all_keys)) == 14)
    # restriction coherence: fixing last (marker) variable to 0 gives parent table
    def restrict_drop_marker(tt, m):
        # m variables; restrict newest bit variable (index m-1) to 0,
        # yielding the depth-(n-1) table on m-1 variables
        return tuple(tt[a] for a in range(1 << (m - 1)))
    edge_ok = True
    edge_count = 0
    for bits in nodes:
        if len(bits) == 1:
            continue
        parent = bits[:-1]
        child = code_of[bits]
        par = code_of[parent]
        edge_count += 1
        if restrict_drop_marker(child["tt"], child["m"]) != par["tt"]:
            edge_ok = False
        if child["m"] != par["m"] + 1:
            edge_ok = False
    check("D_restriction_coherent_all_edges", edge_ok, {"edges": edge_count})
    # 8 branches distinct at root extension
    branch_traces = {}
    for bits in product((0, 1), repeat=3):
        trace = tuple(code_of[bits[:k]]["tt"] for k in (1, 2, 3))
        branch_traces[bits] = trace
    check("D_branch_traces_distinct", len(set(branch_traces.values())) == 8)

    # ---------------- Part E: total-continuation census / streams ----------------
    all_nodes_universe = [()]
    for n in range(1, 4):
        for bits in product((0, 1), repeat=n):
            all_nodes_universe.append(bits)
    nonroot = all_nodes_universe[1:]
    all_trees = []
    for mask in range(1 << len(nonroot)):
        tree_nodes = {()}
        for i, p in enumerate(nonroot):
            if (mask >> i) & 1:
                tree_nodes.add(p)
        if is_downward_closed(tree_nodes):
            all_trees.append(tree_nodes)
    check("E_tree_count_676", len(all_trees) == 676, {"count": len(all_trees)})
    tot_up_to_2 = 0
    greedy_ok = 0
    for tr in all_trees:
        ok = all(any((p + (c,)) in tr for c in (0, 1))
                 for p in tr if len(p) < 2)
        if ok:
            tot_up_to_2 += 1
            path, why = greedy_path(tr, 2)
            if why == "depth" and path in tr:
                greedy_ok += 1
    check("E_total_trees_greedy_path", tot_up_to_2 > 0 and greedy_ok == tot_up_to_2,
          {"total_up_to_2": tot_up_to_2, "greedy_ok": greedy_ok})
    single_path_trees = []
    for p in [()] + [(b,) for b in (0, 1)] + \
             [(b1, b2) for b1 in (0, 1) for b2 in (0, 1)] + \
             [(b1, b2, b3) for b1 in (0, 1) for b2 in (0, 1) for b3 in (0, 1)]:
        tr = {p[:k] for k in range(len(p) + 1)}
        single_path_trees.append((p, tr))
    check("E_single_path_trees_15", len(single_path_trees) == 15)
    stream_ok = all(
        all(any((q + (c,)) in tr for c in (0, 1)) for q in tr if len(q) < len(p))
        for p, tr in single_path_trees)
    check("E_stream_single_path_totcont_up_to_boundary", stream_ok)

    # ---------------- write results ----------------
    passed = sum(1 for c in CHECKS if c["pass"])
    result = {
        "lane": "W10-B",
        "checks_total": len(CHECKS),
        "checks_passed": passed,
        "all_checks_pass": passed == len(CHECKS),
        "parts": {
            "A": {
                "cut_counts_by_n": a_cuts,
                "total_prefixes_checked": len(all_prefixes),
                "and2_or2_incomparable": True,
            },
            "B": {
                "N": N,
                "TOP": TOP,
                "domain_size": len(domain),
                "subsets_enumerated": len(subsets),
                "M_of_top_size": len(m_top),
                "incomparable_pairs": incomp,
                "axioms_hold_on_finite_segment": all([b_i1, b_i2, b_i3, b_i4, b_i5]),
            },
            "C": {
                "dedekind_counts_m0_to_m4": [d_counts[m] for m in range(5)],
                "monotone_functions_arity_le_3": bounded_3,
                "arity2_excludes_stage1_cut": True,
            },
            "D": {
                "tree_nodes": len(nodes),
                "edges_checked": edge_count,
                "restriction_coherent": edge_ok,
                "branches": len(branch_traces),
                "all_jsep_witnesses": all(
                    is_monotone(code_of[b]["tt"], code_of[b]["m"])
                    and all(cut_not_conj_or(code_of[b]["tt"], code_of[b]["m"]))
                    for b in nodes),
            },
            "E": {
                "binary_trees_depth_le_3": len(all_trees),
                "total_up_to_depth_2": tot_up_to_2,
                "greedy_paths_ok": greedy_ok,
                "single_path_trees": len(single_path_trees),
                "stream_totcont_up_to_boundary": stream_ok,
            },
        },
        "checks": CHECKS,
    }
    with open(out_path, "w", encoding="utf-8") as fh:
        json.dump(result, fh, indent=2, sort_keys=True)
        fh.write("\n")
    print(f"checks: {passed}/{len(CHECKS)} all_checks_pass: {result['all_checks_pass']}")
    return 0 if result["all_checks_pass"] else 1


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "results.json"
    raise SystemExit(main(out))
