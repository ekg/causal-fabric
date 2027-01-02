#!/usr/bin/env python3
"""Independent re-verification of the W9-J lab headline claims.

Re-implements, from scratch and without importing fabric_lab.py:
  - exhaustive full-antimatroid enumeration n<=4;
  - exhaustive labeled-poset enumeration n<=4 and downset families;
  - the intersection-closure criterion (Theorem 2) and the robust-set
    implication (Theorem 3 positive direction) counts;
  - the six reaction-net examples (E1..E6) by Counter-based multiset BFS;
  - the E5 multiset count by generating function.
Compares the recomputed values with results.json.

Run: python3 independent_check.py
"""
import itertools
import json
import os
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))


# ---------------- multiset reaction helper (independent implementation) ----
def bfs(init, rules, max_states=2000, max_tokens=2000):
    start = tuple(sorted((k, int(v)) for k, v in init.items() if v))
    seen = {start}
    stack = [start]
    capped = False
    while stack:
        s = stack.pop()
        sc = dict(s)
        for (ri, ro) in rules:
            if all(sc.get(t, 0) >= c for t, c in ri.items()):
                d = dict(sc)
                for t, c in ri.items():
                    d[t] = d.get(t, 0) - c
                for t, c in ro.items():
                    d[t] = d.get(t, 0) + c
                s2 = tuple(sorted((k, v) for k, v in d.items() if v))
                if s2 not in seen:
                    if sum(v for _, v in s2) > max_tokens or len(seen) >= max_states:
                        capped = True
                        continue
                    seen.add(s2)
                    stack.append(s2)
    return seen, capped


def supports(states):
    return {frozenset(t for t, c in s if c > 0) for s in states}


def rooted_antimatroid(H, B):
    if B not in H:
        return False
    if not all(B <= S for S in H):
        return False
    for S in H:
        if S != B and not any((S - {x}) in H for x in (S - B)):
            return False
    Hl = list(H)
    for i in range(len(Hl)):
        for j in range(i, len(Hl)):
            if (Hl[i] | Hl[j]) not in H:
                return False
    return True


# ---------------- independent enumeration n<=4 ----------------------------
def sub_list(n):
    return [frozenset(s) for r in range(n + 1)
            for s in itertools.combinations(range(n), r)]


def antimatroids_independent(n):
    subs = sub_list(n)
    m = len(subs)
    empty = subs.index(frozenset())
    full = subs.index(frozenset(range(n)))
    out = []
    for mask in range(1 << m):
        if not (mask >> empty) & 1 or not (mask >> full) & 1:
            continue
        F = {subs[i] for i in range(m) if (mask >> i) & 1}
        ok = True
        for S in F:
            if S and not any((S - {x}) in F for x in S):
                ok = False
                break
        if not ok:
            continue
        for A in F:
            for B in F:
                if (A | B) not in F:
                    ok = False
                    break
            if not ok:
                break
        if ok:
            out.append(frozenset(F))
    return out


def posets_independent(n):
    epairs = [(i, j) for i in range(n) for j in range(n) if i != j]
    out = set()
    for mask in range(1 << len(epairs)):
        edges = {epairs[k] for k in range(len(epairs)) if (mask >> k) & 1}
        # Floyd-Warshall over n nodes
        reach = [[False] * n for _ in range(n)]
        for i in range(n):
            reach[i][i] = True
        for (i, j) in edges:
            reach[i][j] = True
        for k in range(n):
            for i in range(n):
                if reach[i][k]:
                    for j in range(n):
                        if reach[k][j]:
                            reach[i][j] = True
        # antisymmetry
        if any(reach[i][j] and reach[j][i] for i in range(n) for j in range(n) if i != j):
            continue
        # transitivity: every reachable pair is an edge or diagonal
        if any(reach[i][j] and i != j and (i, j) not in edges
               for i in range(n) for j in range(n)):
            continue
        out.add(frozenset((i, j) for i in range(n) for j in range(n) if reach[i][j]))
    return out


def downsets(le, n):
    res = set()
    for r in range(n + 1):
        for comb in itertools.combinations(range(n), r):
            S = set(comb)
            if all((a in S) or (b not in S) for (a, b) in le if a != b):
                res.add(frozenset(S))
    return frozenset(res)


def robust_sets(F):
    return [S for S in F if S and all((S - {x}) in F for x in S)]


def primitive_elements(F):
    return {next(iter(S)) for S in F if len(S) == 1}


# ---------------- main -----------------------------------------------------
def main():
    res = json.load(open(os.path.join(HERE, "results.json")))
    checks = []

    def ck(name, cond):
        checks.append((name, bool(cond)))

    ck("results_all_checks_pass", res["all_checks_pass"])
    ck("results_check_count_28", len(res["checks"]) == 28)

    # enumeration comparison
    for n in range(1, 5):
        A = antimatroids_independent(n)
        pos = posets_independent(n)
        pf = {downsets(le, n) for le in pos}
        inter = {F for F in A if all((X & Y) in F for X in F for Y in F)}
        nonpos = [F for F in A if F not in pf]
        stored = res["antimatroid_enumeration"][str(n)]
        ck(f"n{n}_antimatroid_count", len(A) == stored["full_antimatroids"])
        ck(f"n{n}_poset_count", len(pos) == stored["labeled_posets"])
        ck(f"n{n}_downset_families", len(pf) == stored["distinct_downset_families"])
        ck(f"n{n}_intersection_closed", len(inter) == stored["intersection_closed_antimatroids"])
        ck(f"n{n}_nonposet_count", len(nonpos) == stored["non_poset_antimatroids"])
        ck(f"n{n}_intersection_eq_poset", inter == pf)
        # forcing preorder downsets recover each intersection-closed antimatroid
        forcing_ok = True
        for F in inter:
            le = {(x, y) for x in range(n) for y in range(n)
                  if all((y not in S) or (x in S) for S in F)}
            D = set()
            for r in range(n + 1):
                for comb in itertools.combinations(range(n), r):
                    S = frozenset(comb)
                    if all((a in S) or (b not in S) for (a, b) in le):
                        D.add(S)
            if frozenset(D) != F:
                forcing_ok = False
                break
        ck(f"n{n}_forcing_preorder_recovers_intersection_closed", forcing_ok)
        # poset families are antimatroids
        ck(f"n{n}_poset_families_antimatroids", pf <= set(A))
        # robust-set counts
        rob_dep = {F for F in A if any(not (S <= primitive_elements(F)) for S in robust_sets(F))}
        ck(f"n{n}_nonposet_with_robust_dep",
           sum(1 for F in rob_dep if F not in pf) == stored["nonposet_with_robust_dependency"])
        ck(f"n{n}_nonposet_without_robust_dep",
           sum(1 for F in nonpos if F not in rob_dep) == stored["nonposet_without_robust_dependency"])
        ck(f"n{n}_poset_no_robust_dep", not any(F in pf for F in rob_dep))

    # E1
    H1, _ = bfs({"a": 1, "b": 1}, [({"a": 1, "b": 1}, {"c": 1})])
    H1s = supports(H1)
    ck("E1_H", H1s == {frozenset(["a", "b"]), frozenset(["c"])})
    ck("E1_not_rooted", not rooted_antimatroid(H1s, frozenset(["a", "b"])))
    ck("E1_union_fails", frozenset(["a", "b", "c"]) not in H1s)
    only_a, _ = bfs({"a": 1}, [({"a": 1, "b": 1}, {"c": 1})])
    only_b, _ = bfs({"b": 1}, [({"a": 1, "b": 1}, {"c": 1})])
    ck("E1_synergy", not any("c" in s for s in supports(only_a))
       and not any("c" in s for s in supports(only_b))
       and any("c" in s for s in H1s))
    ck("E1_spectator_free", frozenset(["c"]) in H1s)

    # E2: poset downsets a<c,b<c
    F2 = [frozenset(), frozenset("a"), frozenset("b"), frozenset("ab"), frozenset("abc")]
    F2s = frozenset(F2)
    ck("E2_intersection_closed", all((X & Y) in F2s for X in F2s for Y in F2s))
    ck("E2_c_joint", all(("c" not in S) or ({"a", "b"} <= S) for S in F2))
    ck("E2_a_b_incomparable", not all(("a" not in S) or ("b" in S) for S in F2)
       and not all(("b" not in S) or ("a" in S) for S in F2))
    ck("E2_robust_sets", set(robust_sets(F2s)) == {frozenset("a"), frozenset("b"), frozenset("ab")})
    ck("E2_robust_no_dependency", all(S <= {"a", "b"} for S in robust_sets(F2s)))

    # E3: consumptive support family equals monotone family, rooted
    cons_rules = [({"a": 1}, {"a": 1, "x": 1}), ({"x": 1}, {"y": 1})]
    mono_rules = [({"a": 1}, {"a": 1, "x": 1}), ({"a": 1}, {"a": 1, "y": 1})]
    H3c, capc = bfs({"a": 1}, cons_rules, max_states=50, max_tokens=4)
    Sc = supports(H3c)
    Sm = {frozenset(["a"])}
    changed = True
    while changed:
        changed = False
        for S in list(Sm):
            for ri, ro in mono_rules:
                if set(ri).issubset(S):
                    S2 = S | frozenset(ro)
                    if S2 not in Sm:
                        Sm.add(S2); changed = True
    ck("E3_support_families_equal", Sc == Sm)
    ck("E3_H_rooted", rooted_antimatroid(Sc, frozenset(["a"])))
    ck("E3_H_content", Sc == {frozenset(["a"]) | frozenset(S)
                              for S in [set(), {"x"}, {"y"}, {"x", "y"}]})
    ck("E3_consumptive_rule", any(set(ri) - set(ro) for ri, ro in cons_rules))

    # E4: monotone hull over-approximates, d unlocked
    r4 = [({"a": 1}, {"b": 1}), ({"a": 1}, {"c": 1}),
          ({"b": 1, "c": 1}, {"d": 1})]
    r4p = [(ri, {**ri, **ro}) for ri, ro in r4]
    H4, _ = bfs({"a": 1}, r4)
    # support closure for the monotone hull (duplicates are irrelevant to supports)
    S4 = supports(H4)
    S4p = {frozenset(["a"])}
    changed = True
    while changed:
        changed = False
        for S in list(S4p):
            for ri, ro in r4p:
                if set(ri).issubset(S):
                    S2 = S | frozenset(ro)
                    if S2 not in S4p:
                        S4p.add(S2); changed = True
    ck("E4_F_has_no_d", not any("d" in s for s in S4))
    ck("E4_hull_has_d", any("d" in s for s in S4p))
    ck("E4_embed_domination", all(any(S <= T for T in S4p) for S in S4))
    ck("E4_F_supports", S4 == {frozenset(["a"]), frozenset(["b"]), frozenset(["c"])})

    # E5: generating-function count and BFS state count
    def gen_count(types, v, V):
        # product over types of 1/(1-x^v) truncated at V, then sum coeffs
        poly = [1] + [0] * V
        for t in types:
            nxt = poly[:]
            w = v[t]
            for s in range(V + 1):
                if poly[s]:
                    c = 1
                    while s + c * w <= V:
                        nxt[s + c * w] += poly[s]
                        c += 1
            poly = nxt
        return sum(poly)
    ck("E5_multiset_bound_7", gen_count(["a", "b", "c"], {"a": 1, "b": 1, "c": 2}, 2) == 7)
    st5, _ = bfs({"a": 1, "b": 1}, [({"a": 1, "b": 1}, {"c": 1})])
    ck("E5_reachable_2", len(st5) == 2)
    ck("E5_bound", len(st5) <= 7)

    # E6: balanced glucose-like turnover keeps support {a,b}; 3 states
    r6 = [({"a": 2}, {"a": 1, "b": 1}), ({"b": 2}, {"b": 1, "a": 1})]
    st6, _ = bfs({"a": 2, "b": 2}, r6)
    ck("E6_three_states", len(st6) == 3)
    ck("E6_H_singleton_ab", supports(st6) == {frozenset(["a", "b"])})
    ck("E6_rooted_trivial", rooted_antimatroid(supports(st6), frozenset(["a", "b"])))
    vv = {"a": 1, "b": 1}
    ck("E6_valuation", all(sum(vv[t] * c for t, c in ri.items()) >=
                           sum(vv[t] * c for t, c in ro.items())
                           for ri, ro in r6))
    ck("E6_consumptive_rules", all(any(ro.get(t, 0) < c for t, c in ri.items())
                                   for ri, ro in r6))

    failed = [n for n, ok in checks if not ok]
    print("independent checks:", len(checks) - len(failed), "/", len(checks))
    if failed:
        print("FAILED:")
        for n in failed:
            print(" ", n)
        raise SystemExit(1)
    print("INDEPENDENT CHECK PASSED")


if __name__ == "__main__":
    main()
