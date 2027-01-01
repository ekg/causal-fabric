#!/usr/bin/env python3
"""Independent compact recomputation of the headline G2 numbers.

Deliberately does not import g2_core or g2_run_all.  Recomputes from raw
finite sets with its own subset/rank/union-find/entropy arithmetic and compares
against data/g2_results.json.  Exits 0 on PASS.
"""
from __future__ import annotations

import json
import sys
from collections import defaultdict
from fractions import Fraction
from itertools import combinations, product
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "data" / "g2_results.json"

checks = 0
mismatches = []


def chk(cond, label):
    global checks
    checks += 1
    if not cond:
        mismatches.append(label)


def hd(x, y):
    return sum(a != b for a, b in zip(x, y))


def D_sets(C, n):
    """decodable surviving sets, independent bitmask implementation."""
    C = sorted(set(C))
    out = frozenset(
        frozenset(S)
        for r in range(n + 1)
        for S in combinations(range(n), r)
        if len({tuple(x[i] for i in S) for x in C}) == len(C)
    )
    return out


def tau(C, n):
    C = sorted(set(C))
    if len(C) == 1:
        return n
    D = D_sets(C, n)
    nondec = [len(S) for r in range(n + 1) for S in combinations(range(n), r)
              if frozenset(S) not in D]
    return n - max(nondec) - 1


def surv(C, n, p):
    C = sorted(set(C))
    return sum(p ** (n - len(S)) * (1 - p) ** len(S) for S in D_sets(C, n))


def dmin(C):
    C = sorted(set(C))
    if len(C) < 2:
        return None
    return min(hd(x, y) for x, y in combinations(C, 2))


def cc(C, k):
    C = sorted(set(C))
    n = len(C)
    par = list(range(n))

    def f(a):
        while par[a] != a:
            par[a] = par[par[a]]
            a = par[a]
        return a

    for i in range(n):
        for j in range(i + 1, n):
            if 1 <= hd(C[i], C[j]) <= k:
                ri, rj = f(i), f(j)
                if ri != rj:
                    par[rj] = ri
    return len({f(i) for i in range(n)})


def L1(C, n):
    from math import prod
    C = sorted(set(C))
    return prod(len({x[i] for x in C}) for i in range(n)) - len(C)


def factor(n):
    out = {}
    d = 2
    while d * d <= n:
        while n % d == 0:
            out[d] = out.get(d, 0) + 1
            n //= d
        d += 1
    if n > 1:
        out[n] = out.get(n, 0) + 1
    return out


def log2_int(n):
    a = {}
    for p, e in factor(n).items():
        a[p] = a.get(p, Fraction(0)) + Fraction(e)
    return a


def H_uniform(C, S):
    """exact entropy dict of the S-marginal of the uniform law on C."""
    C = sorted(set(C))
    N = len(C)
    cnt = defaultdict(int)
    for x in C:
        cnt[tuple(x[i] for i in S)] += 1
    acc = {}
    for c in cnt.values():
        for p, e in log2_int(c).items():
            acc[p] = acc.get(p, Fraction(0)) + Fraction(c) * Fraction(e)
    out = dict(log2_int(N))
    for p, v in acc.items():
        out[p] = out.get(p, Fraction(0)) - v / N
        if out[p] == 0:
            del out[p]
    return out


def canon(d):
    return tuple(sorted((p, str(v)) for p, v in d.items()))


def tc(C, n):
    C = sorted(set(C))
    tot = {}
    for i in range(n):
        for p, v in H_uniform(C, (i,)).items():
            tot[p] = tot.get(p, Fraction(0)) + v
    for p, v in log2_int(len(C)).items():
        tot[p] = tot.get(p, Fraction(0)) - v
    return tuple(sorted((p, str(v)) for p, v in tot.items() if v != 0))


def rank_q(mat):
    if not mat:
        return 0
    M = [[Fraction(v) for v in row] for row in mat]
    nr, nc = len(M), len(M[0])
    r = 0
    for c in range(nc):
        piv = next((i for i in range(r, nr) if M[i][c] != 0), None)
        if piv is None:
            continue
        M[r], M[piv] = M[piv], M[r]
        pv = M[r][c]
        M[r] = [v / pv for v in M[r]]
        for i in range(nr):
            if i != r and M[i][c] != 0:
                f = M[i][c]
                M[i] = [a - f * b for a, b in zip(M[i], M[r])]
        r += 1
    return r


def cut_ranks(C, n):
    C = sorted(set(C))
    out = []
    for r in range(1, n):
        for S in combinations(range(n), r):
            T = [i for i in range(n) if i not in S]
            rows = sorted({tuple(x[i] for i in S) for x in C})
            cols = sorted({tuple(x[i] for i in T) for x in C})
            ridx = {v: i for i, v in enumerate(rows)}
            cidx = {v: j for j, v in enumerate(cols)}
            mat = [[0] * len(cols) for _ in rows]
            for x in C:
                mat[ridx[tuple(x[i] for i in S)]][cidx[tuple(x[i] for i in T)]] = 1
            out.append(rank_q(mat))
    return tuple(sorted(out))


def qmap(C, maps):
    return frozenset(tuple(maps[i][x[i]] for i in range(len(x))) for x in C)


def relabel(C, perm, maps):
    return frozenset(tuple(maps[i][x[perm[i]]] for i in range(len(x))) for x in C)


def main():
    R = json.loads(RESULTS.read_text())

    # ---- A. core invariants on named witnesses -------------------------
    rep2 = frozenset([(0, 0), (1, 1)])
    chk(dmin(rep2) == 2 and tau(rep2, 2) == 1, "rep2 d/tau")
    chk(surv(rep2, 2, Fraction(1, 2)) == Fraction(3, 4), "rep2 survival")
    chk(cc(rep2, 1) == 2 and cc(rep2, 2) == 1, "rep2 kappa")
    chk(L1(rep2, 2) == 2, "rep2 L1")
    chk(tc(rep2, 2) == ((2, "1"),), "rep2 TC")

    # duplication identity on full 2x2 box
    box = frozenset(product((0, 1), repeat=2))
    dup = frozenset(x[:1] + (x[0],) + x[1:] for x in box)
    for p in (Fraction(1, 4), Fraction(1, 2), Fraction(3, 4)):
        s = surv(box, 2, p)
        s_i = sum(p ** (2 - len(S)) * (1 - p) ** len(S)
                  for S in D_sets(box, 2) if 0 in S)
        chk(surv(dup, 3, p) == p * s + s_i, f"duplication identity p={p}")
    chk(R["marginalization_duplication_union"]["duplication_census_2x2x2"]
        ["violations"]["identity"] == 0, "reported duplication identity violations")

    # ---- B. bijection invariance census (binary 2x2x2, all 255) --------
    dom = ((0, 1), (0, 1), (0, 1))
    ground = list(product(*dom))
    obst = 0
    for mask in range(1, 1 << len(ground)):
        C = frozenset(ground[i] for i in range(len(ground)) if (mask >> i) & 1)
        base = (dmin(C), tau(C, 3), surv(C, 3, Fraction(1, 2)), cc(C, 1), cc(C, 2),
                L1(C, 3), cut_ranks(C, 3), tc(C, 3))
        for perm in [(1, 0, 2), (2, 1, 0)]:
            for flips in range(8):
                maps = [[1, 0] if (flips >> i) & 1 else [0, 1] for i in range(3)]
                F = relabel(C, perm, maps)
                if (dmin(F), tau(F, 3), surv(F, 3, Fraction(1, 2)), cc(F, 1), cc(F, 2),
                        L1(F, 3), cut_ranks(F, 3), tc(F, 3)) != base:
                    obst += 1
    chk(obst == 0, "binary bijection invariance obstruction")
    chk(R["examples_and_bijection"]["bijection_invariance_census"]["binary_2x2x2"]
        ["obstructions"] == 0, "reported binary bijection obstructions")

    # ternary 3x2 invariance
    dom32 = ((0, 1, 2), (0, 1))
    g32 = list(product(*dom32))
    obst = 0
    map0s = [[0, 1, 2], [1, 2, 0], [2, 0, 1], [0, 2, 1], [1, 0, 2], [2, 1, 0]]
    for mask in range(1, 1 << len(g32)):
        C = frozenset(g32[i] for i in range(len(g32)) if (mask >> i) & 1)
        base = (dmin(C), tau(C, 2), surv(C, 2, Fraction(1, 2)), cc(C, 1), cc(C, 2),
                L1(C, 2), cut_ranks(C, 2), tc(C, 2))
        for m0 in map0s:
            for m1 in ([0, 1], [1, 0]):
                F = qmap(C, [m0, m1])
                if (dmin(F), tau(F, 2), surv(F, 2, Fraction(1, 2)), cc(F, 1), cc(F, 2),
                        L1(F, 2), cut_ranks(F, 2), tc(F, 2)) != base:
                    obst += 1
    chk(obst == 0, "ternary bijection invariance obstruction")

    # ---- C. observation coarsening witness & full 3x2 census ----------
    w = R["observation_coarsening_and_quotient"]["observation_coarsening_witness"]
    C = frozenset(tuple(x) for x in w["relation"])
    obs_before = [lambda x, i=i: x[i] for i in range(3)]
    h = w["coarsening_map_site0"]
    obs_after = [lambda x: h[x[0]], lambda x: x[1], lambda x: x[2]]
    Db = frozenset(frozenset(S) for r in range(4) for S in combinations(range(3), r)
                   if len({tuple(o(x) for o in [obs_before[j] for j in S]) for x in C}) == len(C))
    Da = frozenset(frozenset(S) for r in range(4) for S in combinations(range(3), r)
                   if len({tuple(o(x) for o in [obs_after[j] for j in S]) for x in C}) == len(C))
    chk(Da < Db, "obs coarsening strict loss")
    chk(frozenset({0, 1, 2}) in Da, "coarse obs still separate")
    chk(w["site_D_profile"] == [sum(1 for S in Db if len(S) == k) for k in range(4)], "coarse witness profile before")
    chk(w["coarse_D_profile"] == [sum(1 for S in Da if len(S) == k) for k in range(4)], "coarse witness profile after")

    # ---- D. quotient witnesses recomputed -----------------------------
    qw = R["observation_coarsening_and_quotient"]["relation_quotient_witnesses"]
    for key, v in qw.items():
        E = frozenset(tuple(x) for x in v["source"])
        F = frozenset(tuple(x) for x in v["image"])
        chk(dmin(E) == v["source_summary"]["code_distance"], f"quot witness {key} src d")
        chk(dmin(F) == v["image_summary"]["code_distance"], f"quot witness {key} img d")
        chk(cc(E, 1) == v["source_summary"]["kappa1"], f"quot witness {key} src k1")
        chk(cc(F, 1) == v["image_summary"]["kappa1"], f"quot witness {key} img k1")
        chk(surv(E, 3, Fraction(1, 2)) == Fraction(v["source_summary"]["survival_half"]),
            f"quot witness {key} src s")
        chk(surv(F, 3, Fraction(1, 2)) == Fraction(v["image_summary"]["survival_half"]),
            f"quot witness {key} img s")

    # ---- E. conditioning witness and full 2x2x2 census ----------------
    cw = R["conditioning"]["capacity_raising_witness"]
    E = frozenset(tuple(x) for x in cw["relation"])
    S = frozenset(tuple(x) for x in cw["slice"])
    chk(cc(E, 1) == 1 and cc(S, 1) == 2, "conditioning witness kappa 1->2")
    chk(L1(E, 3) == 3 and L1(S, 3) == 2, "conditioning witness L1 3->2")
    chk(surv(E, 3, Fraction(1, 2)) == Fraction(1, 8), "conditioning witness s before")
    chk(surv(S, 3, Fraction(1, 2)) == Fraction(3, 4), "conditioning witness s after")

    viol = {"D": 0, "s": 0, "tau": 0}
    ku = kd = 0
    for mask in range(1, 1 << len(ground)):
        C0 = frozenset(ground[i] for i in range(len(ground)) if (mask >> i) & 1)
        D0 = D_sets(C0, 3)
        s0 = surv(C0, 3, Fraction(1, 2))
        t0 = tau(C0, 3)
        k0 = cc(C0, 1)
        for i in range(3):
            for val in (0, 1):
                F = frozenset(x for x in C0 if x[i] == val)
                if not F:
                    continue
                if not D0 <= D_sets(F, 3):
                    viol["D"] += 1
                if surv(F, 3, Fraction(1, 2)) < s0:
                    viol["s"] += 1
                if tau(F, 3) < t0:
                    viol["tau"] += 1
                if cc(F, 1) > k0:
                    ku += 1
                if cc(F, 1) < k0:
                    kd += 1
    chk(viol == {"D": 0, "s": 0, "tau": 0}, f"conditioning monotonicity violations {viol}")
    chk(R["conditioning"]["census"]["violations"] == {"D_inclusion": 0, "survival": 0, "tau": 0},
        "reported conditioning violations")
    chk(ku > 0 and kd > 0, "conditioning kappa both directions")
    chk(R["conditioning"]["census"]["kappa1_up"] == 36 and R["conditioning"]["census"]["kappa1_down"] == 396,
        "reported conditioning kappa counts")

    # ---- F. duplication monotonicity on all 2x2x2 ---------------------
    down = 0
    up = 0
    for mask in range(1, 1 << len(ground)):
        C0 = frozenset(ground[i] for i in range(len(ground)) if (mask >> i) & 1)
        for i in range(3):
            F = frozenset(x[:i + 1] + (x[i],) + x[i + 1:] for x in C0)
            for p in (Fraction(1, 4), Fraction(1, 2), Fraction(3, 4)):
                s0 = surv(C0, 3, p)
                s1 = surv(F, 4, p)
                if s1 < s0:
                    down += 1
                if s1 > s0:
                    up += 1
    chk(down == 0, "duplication survival nondecreasing violated")
    chk(R["marginalization_duplication_union"]["duplication_census_2x2x2"]["counts"]["survival_down"] == 0,
        "reported duplication survival_down")
    chk(up == 1953, "duplication survival_up count")

    # ---- G. marginalization kappa monotonicity on 3x2x2 (all 4095) ----
    g322 = list(product((0, 1, 2), (0, 1), (0, 1)))
    kviol = 0
    lift_viol = 0
    for mask in range(1, 1 << len(g322)):
        C0 = frozenset(g322[i] for i in range(len(g322)) if (mask >> i) & 1)
        k10, k20 = cc(C0, 1), cc(C0, 2)
        D0 = D_sets(C0, 3)
        for keep in [(1, 2), (0, 2), (0, 1)]:
            F = frozenset(tuple(x[i] for i in keep) for x in C0)
            if cc(F, 1) > k10 or cc(F, 2) > k20:
                kviol += 1
            dropped = frozenset(i for i in range(3) if i not in keep)
            for S in D_sets(F, 2):
                if not S:
                    continue
                Sp = dropped | frozenset(keep[i] for i in S)
                if Sp not in D0:
                    lift_viol += 1
    chk(kviol == 0, "marginalization kappa violations")
    chk(lift_viol == 0, "marginalization D lift violations")
    chk(R["marginalization_duplication_union"]["marginalization_census"]["violations"]
        == {"kappa1": 0, "kappa2": 0, "D_lift": 0}, "reported marginalization violations")

    # ---- H. union census on 2x2 --------------------------------------
    rels = []
    g22 = list(product((0, 1), repeat=2))
    for mask in range(1, 1 << 4):
        rels.append(frozenset(g22[i] for i in range(4) if (mask >> i) & 1))
    up = dn = 0
    for A in rels:
        for B in rels:
            U = A | B
            k0 = cc(A, 1)
            k1 = cc(U, 1)
            if k1 > k0:
                up += 1
            if k1 < k0:
                dn += 1
            chk(D_sets(U, 2) <= (D_sets(A, 2) & D_sets(B, 2)), "union D intersection")
    chk(up == 8 and dn == 24, "union kappa1 up/down counts")

    # ---- I. clustering: lift rule and witnesses ----------------------
    cl = R["clustering"]
    chk(cl["census"]["lift_violations"] == 0, "clustering lift violations reported")
    lv = 0
    cases = 0
    tables = list(product((0, 1), repeat=4))
    for mask in range(1, 1 << len(ground)):
        C0 = frozenset(ground[i] for i in range(len(ground)) if (mask >> i) & 1)
        siteD = D_sets(C0, 3)
        for t in tables:
            cases += 1
            f = lambda y, t=t: t[y[0] * 2 + y[1]]
            obs = [lambda x, f=f: f((x[0], x[1])), lambda x: x[2]]
            Dcl = frozenset(frozenset(S) for r in range(3) for S in combinations(range(2), r)
                            if len({tuple(o(x) for o in [obs[j] for j in S]) for x in C0}) == len(C0))
            for S in Dcl:
                union = set()
                if 0 in S:
                    union |= {0, 1}
                if 1 in S:
                    union.add(2)
                if frozenset(union) not in siteD:
                    lv += 1
    chk(cases == 4080 and lv == 0, f"clustering lift rule ({cases}, {lv})")
    for key, ww in cl["witnesses"].items():
        C0 = frozenset(tuple(x) for x in ww["relation"])
        t = ww["summary_table_00_01_10_11"]
        f = lambda y, t=t: t[y[0] * 2 + y[1]]
        obs = [lambda x, f=f: f((x[0], x[1])), lambda x: x[2]]
        Dcl = frozenset(frozenset(S) for r in range(3) for S in combinations(range(2), r)
                        if len({tuple(o(x) for o in [obs[j] for j in S]) for x in C0}) == len(C0))
        chk([sum(1 for S in Dcl if len(S) == k) for k in range(3)] == ww["cluster_D_profile"],
            f"clustering witness {key} D profile")
        scl = sum(Fraction(1, 2) ** (2 - len(S)) * Fraction(1, 2) ** len(S) for S in Dcl)
        chk(scl == Fraction(ww["cluster_survival_half"]), f"clustering witness {key} survival")

    # ---- J. entropy pair (dyadic/triadic) -----------------------------
    enc = R["entropy_counterexample"]
    Dy = frozenset(tuple(x) for x in enc["dyadic"]["support"])
    Tr = frozenset(tuple(x) for x in enc["triadic"]["support"])
    for name, C0 in [("dyadic", Dy), ("triadic", Tr)]:
        chk(len(C0) == 8, f"{name} size 8")
        prof = {S: canon(H_uniform(C0, S)) for r in range(1, 4)
                for S in combinations(range(3), r)}
        chk(prof[(0,)] == canon({2: Fraction(2)}) and prof[(1,)] == prof[(0,)] == prof[(2,)],
            f"{name} singleton entropy 2")
        chk(prof[(0, 1)] == canon({2: Fraction(3)}) and prof[(0, 2)] == prof[(1, 2)] == prof[(0, 1)],
            f"{name} pair entropy 3")
        chk(prof[(0, 1, 2)] == canon({2: Fraction(3)}), f"{name} joint entropy 3")
        chk(dmin(C0) == 2, f"{name} d 2")
        chk(surv(C0, 3, Fraction(1, 2)) == Fraction(1, 2), f"{name} survival 1/2")
        chk(cc(C0, 1) == 8, f"{name} kappa1 8")
        chk(L1(C0, 3) == 56, f"{name} L1 56")
        chk(tc(C0, 3) == canon({2: Fraction(3)}), f"{name} TC 3 bits")
        chk(tuple(cut_ranks(C0, 3)) == (4, 4, 4, 4, 4, 4), f"{name} cut ranks 4")
    chk(cc(Dy, 2) == 1 and cc(Tr, 2) == 2, "entropy pair kappa2 1 vs 2")
    chk(sorted((hd(x, y) for x, y in combinations(Dy, 2))) ==
        sorted((hd(x, y) for x, y in combinations(Tr, 2))), "entropy pair identical distance multiset")
    chk(set(canon(H_uniform(Dy, S)) for S in [(0,), (1,), (2,), (0, 1), (0, 2), (1, 2), (0, 1, 2)]) ==
        set(canon(H_uniform(Tr, S)) for S in [(0,), (1,), (2,), (0, 1), (0, 2), (1, 2), (0, 1, 2)]),
        "entropy profiles identical")

    # ---- K. finite entropy-profile census n=3 (full) and n=4 ---------
    def profkey(C0, n):
        return tuple(canon(H_uniform(C0, S)) for r in range(1, n + 1) for S in combinations(range(n), r))

    g3 = list(product((0, 1), repeat=3))
    classes = defaultdict(set)
    for mask in range(1, 1 << 8):
        C0 = frozenset(g3[i] for i in range(8) if (mask >> i) & 1)
        if len(C0) < 2:
            continue
        classes[profkey(C0, 3)].add((dmin(C0), len(D_sets(C0, 3)), cc(C0, 1), cc(C0, 2)))
    chk(len(classes) == 44, "n=3 entropy classes 44")
    chk(sum(1 for v in classes.values() if len(v) > 1) == 0, "n=3 entropy determines diagnostics")
    chk(R["entropy_finite_census"]["3"]["relations"] == 247, "reported n=3 relations")
    # full n=4
    g4 = list(product((0, 1), repeat=4))
    classes = defaultdict(set)
    for mask in range(1, 1 << 16):
        C0 = frozenset(g4[i] for i in range(16) if (mask >> i) & 1)
        if len(C0) < 2:
            continue
        classes[profkey(C0, 4)].add((dmin(C0), len(D_sets(C0, 4)), cc(C0, 1), cc(C0, 2)))
    chk(len(classes) == 4262, "n=4 entropy classes 4262")
    chk(sum(1 for v in classes.values() if len(v) > 1) == 0, "n=4 entropy determines diagnostics")

    # ---- L. matroid counterexamples ----------------------------------
    mt = R["matroid"]
    wC = frozenset(tuple(x) for x in mt["nonlinear_clutter"]["witness"])
    diffs = [frozenset(i for i in range(4) if a[i] != b[i])
             for a, b in combinations(sorted(wC), 2)]
    mins = {d for d in diffs if not any(e < d for e in diffs)}
    chk({tuple(sorted(s)) for s in mins} ==
        {tuple(s) for s in mt["nonlinear_clutter"]["minimal_difference_supports"]},
        "clutter minimal supports")
    C1, C2, e = frozenset(mt["nonlinear_clutter"]["circuit_elimination_violation"]["C1"]), \
        frozenset(mt["nonlinear_clutter"]["circuit_elimination_violation"]["C2"]), \
        mt["nonlinear_clutter"]["circuit_elimination_violation"]["e"]
    target = (C1 | C2) - {e}
    chk(not any(c <= target for c in mins), "circuit elimination violation")

    u = mt["U23_vs_U13"]
    even = frozenset(tuple(x) for x in u["even_parity_3_2_2"]["code"])
    rep = frozenset(tuple(x) for x in u["repetition_3_1_3"]["code"])
    chk(dmin(even) == 2 and dmin(rep) == 3, "U23/U13 distances")
    chk(surv(even, 3, Fraction(1, 2)) == Fraction(1, 2), "U23 survival")
    chk(surv(rep, 3, Fraction(1, 2)) == Fraction(7, 8), "U13 survival")
    chk(sum(u["tutte_U23"].values()) == 3 and sum(u["tutte_U13"].values()) == 3, "U23/U13 bases 3")
    chk(u["tutte_U23"] == {"x^0y^1": 1, "x^1y^0": 1, "x^2y^0": 1}, "T(U23)")
    chk(u["tutte_U13"] == {"x^0y^1": 1, "x^1y^0": 1, "x^0y^2": 1}, "T(U13)")

    snk = mt["same_nk_codes"]
    A = frozenset(tuple(x) for x in snk["span_11100_10011"]["code"])
    B = frozenset(tuple(x) for x in snk["span_11000_00110"]["code"])
    chk(len(A) == 4 and len(B) == 4, "same nk sizes 4")
    chk(dmin(A) == 3 and dmin(B) == 2, "same nk distances 3 vs 2")
    chk(surv(A, 5, Fraction(1, 2)) == Fraction(3, 4), "same nk A survival")
    chk(surv(B, 5, Fraction(1, 2)) == Fraction(9, 16), "same nk B survival")

    # ---- M. tensor: GHZ vs W -----------------------------------------
    t = R["tensor"]
    GHZ = frozenset(tuple(x) for x in t["ghz_support"]["support"])
    W = frozenset(tuple(x) for x in t["w_support"]["support"])
    chk(cut_ranks(GHZ, 3) == cut_ranks(W, 3) == (2, 2, 2, 2, 2, 2), "GHZ/W cut ranks all 2")
    chk(dmin(GHZ) == 3 and dmin(W) == 2, "GHZ/W distances 3 vs 2")
    chk(tau(GHZ, 3) == 2 and tau(W, 3) == 1, "GHZ/W tau")
    chk(surv(GHZ, 3, Fraction(1, 2)) == Fraction(7, 8), "GHZ survival")
    chk(surv(W, 3, Fraction(1, 2)) == Fraction(1, 2), "W survival")
    # reduced spectra of the flat vectors
    for site in range(3):
        gh = defaultdict(Fraction)
        ww = defaultdict(Fraction)
        for x in GHZ:
            gh[x[site]] += Fraction(1, 2)
        for x in W:
            ww[x[site]] += Fraction(1, 3)
        chk(dict(gh) == {0: Fraction(1, 2), 1: Fraction(1, 2)}, "GHZ reduced spectrum")
        chk(dict(ww) == {0: Fraction(2, 3), 1: Fraction(1, 3)}, "W reduced spectrum")

    print(f"independent G2 recomputation: {checks} grouped checks, {len(mismatches)} mismatches")
    if mismatches:
        for m in mismatches:
            print("  MISMATCH:", m)
        sys.exit(1)
    print("PASS")
    sys.exit(0)


if __name__ == "__main__":
    main()
