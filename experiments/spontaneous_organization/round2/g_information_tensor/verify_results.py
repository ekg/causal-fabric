#!/usr/bin/env python3
"""Independent recomputation of the Round-2 G3 certificate.

Uses a separate compact implementation (no import of g3_core) so the headline
numbers in data/results.json are checked directly from raw tuple lists.
"""
from __future__ import annotations

import json
from fractions import Fraction
from itertools import combinations, product
from pathlib import Path

HERE = Path(__file__).resolve().parent


def rank_q(M):
    A = [[Fraction(x) for x in row] for row in M]
    if not A:
        return 0
    m, n = len(A), len(A[0])
    r = 0
    for c in range(n):
        pivot = next((i for i in range(r, m) if A[i][c] != 0), None)
        if pivot is None:
            continue
        A[r], A[pivot] = A[pivot], A[r]
        inv = A[r][c]
        A[r] = [x / inv for x in A[r]]
        for i in range(m):
            if i != r and A[i][c] != 0:
                f = A[i][c]
                A[i] = [a - f * b for a, b in zip(A[i], A[r])]
        r += 1
        if r == m:
            break
    return r


def flat_rank(C, n, S):
    S = tuple(sorted(S))
    Sc = tuple(i for i in range(n) if i not in S)
    rows = sorted({tuple(c[i] for i in S) for c in C})
    cols = sorted({tuple(c[i] for i in Sc) for c in C})
    ri = {a: i for i, a in enumerate(rows)}
    ci = {b: j for j, b in enumerate(cols)}
    M = [[0] * len(cols) for _ in rows]
    for c in C:
        M[ri[tuple(c[i] for i in S)]][ci[tuple(c[i] for i in Sc)]] = 1
    return rank_q(M)


def cut_ranks(C, n):
    out = {}
    for r in range(1, n):
        for S in combinations(range(n), r):
            Sc = tuple(i for i in range(n) if i not in S)
            if S < Sc:
                out["".join(map(str, S)) + "|" + "".join(map(str, Sc))] = flat_rank(C, n, S)
    return out


def factor(n):
    f, x, p = {}, n, 2
    while p * p <= x:
        while x % p == 0:
            f[p] = f.get(p, 0) + 1
            x //= p
        p += 1
    if x > 1:
        f[x] = f.get(x, 0) + 1
    return f


def log2_int(n):
    return {p: Fraction(e) for p, e in factor(n).items()}


def add(a, b, s=1):
    out = dict(a)
    for p, c in b.items():
        v = out.get(p, Fraction(0)) + s * Fraction(c)
        if v:
            out[p] = v
        elif p in out:
            del out[p]
    return out


def tc_exact(C, n):
    e = {}
    for i in range(n):
        cnt = {}
        for c in C:
            cnt[c[i]] = cnt.get(c[i], 0) + 1
        total = sum(cnt.values())
        h = log2_int(total)
        for v in cnt.values():
            h = add(h, {p: Fraction(q) * Fraction(v, total) for p, q in log2_int(v).items()}, -1)
        e = add(e, h)
    return add(e, log2_int(len(C)), -1)


def distance(C):
    C = sorted(C)
    return min(sum(a != b for a, b in zip(C[i], C[j])) for i in range(len(C)) for j in range(i + 1, len(C)))


def decodable_subsets(C, n):
    """Brute force injectivity of projection onto complement for every erasure mask."""
    out = []
    for E in range(1 << n):
        kept = [i for i in range(n) if not ((E >> i) & 1)]
        seen = {}
        ok = True
        for c in C:
            key = tuple(c[i] for i in kept)
            if key in seen and seen[key] != c:
                ok = False
                break
            seen[key] = c
        if ok:
            out.append(E)
    return out


def frac_json_eq(rec, f):
    return rec["numerator"] == f.numerator and rec["denominator"] == f.denominator


def main():
    res = json.loads((HERE / "data" / "results.json").read_text())
    checks = 0
    for name, rec in res["examples"].items():
        C = [tuple(t) for t in rec["tuples"]]
        n = len(C[0])
        assert rec["size"] == len(C), name
        assert rec["all_cut_ranks"] == cut_ranks(C, n), (name, "cut ranks")
        proj = [set(c[i] for c in C) for i in range(n)]
        box = 1
        for p in proj:
            box *= len(p)
        assert rec["projection_loss"] == box - len(C), (name, "L1")
        assert rec["uniform_tc"]["coeffs"] == {str(p): str(v) for p, v in tc_exact(C, n).items()}, (name, "TC")
        assert rec["code_distance"] == distance(C), (name, "distance")
        dec = decodable_subsets(C, n)
        prof = [0] * (n + 1)
        for E in dec:
            prof[bin(E).count("1")] += 1
        assert rec["decodable_size_profile"] == prof, (name, "dec profile")
        surv = sum(Fraction(1, 2 ** n) for _ in dec)
        assert frac_json_eq(rec["survival_p_half"], surv), (name, "survival")
        assert frac_json_eq(
            rec["expected_rounds_to_extinction_p_half"], Fraction(1, 1) / (1 - surv)
        ), (name, "expected rounds")
        checks += 6

    hp = res["headline_pairs"]
    assert hp["repetition4_vs_even_parity4"]["same_all_cut_flattening_ranks"] is True
    assert hp["repetition4_vs_even_parity4"]["same_minimal_mps_bond_profile"] is True
    assert hp["same_geometry_d1_vs_d2"]["same_all_cut_flattening_ranks"] is True
    assert hp["same_geometry_d1_vs_d2"]["same_projection_loss"] is True
    assert hp["same_geometry_d1_vs_d2"]["same_uniform_tc"] is True
    # persistence values differ in both pairs
    assert hp["repetition4_vs_even_parity4"]["survival_p_half"][0] != hp["repetition4_vs_even_parity4"]["survival_p_half"][1]
    assert hp["same_geometry_d1_vs_d2"]["survival_p_half"][0] != hp["same_geometry_d1_vs_d2"]["survival_p_half"][1]
    checks += 7

    # diagonal family checks
    for rec in res["diagonal_matching_family"]:
        m = rec["m"]
        assert rec["projection_loss"] == m * m - m
        assert rec["flatten_rank"] == m
        assert rec["boolean_rank"] == m
        assert rec["code_distance"] == 2
        assert rec["adversarial_erasure_tolerance"] == 1
        expected_tc = log2_int(m)
        assert rec["uniform_tc"]["coeffs"] == {str(p): str(v) for p, v in expected_tc.items()}
        assert frac_json_eq(rec["survival_p_half"], Fraction(3, 4))
        checks += 6

    assert all(not x["violations"] for x in res["theorem_checks"]["nontrivial_box_implies_distance_1"])
    assert res["theorem_checks"]["singleton_bound_n4"]["singleton_bound_holds"] is True
    checks += 2

    expected_repair = {
        "repetition3": 1, "repetition4": 1, "even_parity3": 1, "even_parity4": 2
    }
    for name, expected in expected_repair.items():
        costs = res["repair_family"][name]["minimal_repair_events_by_erased_site"]
        assert all(v == expected for v in costs.values()), (name, costs)
        checks += 1

    print(f"independent recomputation PASS ({checks} grouped checks, 0 mismatches)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
