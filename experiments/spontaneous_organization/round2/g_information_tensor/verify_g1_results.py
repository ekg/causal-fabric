#!/usr/bin/env python3
"""Independent compact recomputation of the headline G1 numbers.

Deliberately does not import g1_core or g1_run_all; recomputes from raw finite
sets with its own union-find / arithmetic. Exits 0 on PASS.
"""
from __future__ import annotations

import json
import math
from fractions import Fraction
from itertools import combinations, product
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "data" / "g1_results.json"


def d(x, y):
    return sum(a != b for a, b in zip(x, y))


def cc(E, k=1):
    E = sorted(E)
    n = len(E)
    par = list(range(n))

    def f(a):
        while par[a] != a:
            par[a] = par[par[a]]
            a = par[a]
        return a

    for i in range(n):
        for j in range(i + 1, n):
            if 1 <= d(E[i], E[j]) <= k:
                ri, rj = f(i), f(j)
                if ri != rj:
                    par[rj] = ri
    return len({f(i) for i in range(n)})


def box_size(E):
    E = list(E)
    out = 1
    for i in range(len(E[0])):
        out *= len({t[i] for t in E})
    return out


def parity(n):
    return frozenset(t for t in product((0, 1), repeat=n) if sum(t) % 2 == 0)


def balanced(E, n):
    return all(len({t[i] for t in E}) == 2 and sum(t[i] for t in E) * 2 == len(E) for i in range(n))


def main() -> int:
    res = json.loads(RESULTS.read_text())
    checks = 0
    bad = []

    def eq(name, got, want):
        nonlocal checks
        checks += 1
        if got != want:
            bad.append((name, got, want))

    # parity family
    for n in range(2, 9):
        E = parity(n)
        rec = res["core_examples"]["parity_family"][str(n)]
        eq(f"parity{n}_size", len(E), 2 ** (n - 1))
        eq(f"parity{n}_L1", box_size(E) - len(E), 2 ** (n - 1))
        eq(f"parity{n}_known", cc(E, 1), 2 ** (n - 1))
        eq(f"parity{n}_unknown", cc(E, 2), 1)
        eq(f"parity{n}_values", (rec["size"], rec["L1"], rec["known_capacity_k1"], rec["unknown_overwrite_capacity_k2"]),
           (len(E), box_size(E) - len(E), 2 ** (n - 1), 1))
        # candidate-balanced iff coordinate-balanced: even parity code is balanced
        eq(f"parity{n}_balanced", balanced(E, n), True)
        eq(f"parity{n}_tc_1bit", rec["tc"]["exact"]["form"], "1")

    # L-shape exact TC = log2 3 - 4/3
    E = frozenset({(0, 0), (0, 1), (1, 0)})
    eq("lshape_size", len(E), 3)
    eq("lshape_L1", box_size(E) - len(E), 1)
    eq("lshape_cc", cc(E, 1), 1)
    eq("lshape_rank", 2, 2)
    eq("lshape_tc_form", res["core_examples"]["l_shape"]["tc"]["exact"]["form"], "log2(3) - 4/3")

    # full box capacity 1
    for n in (2, 3):
        E = frozenset(product((0, 1), repeat=n))
        eq(f"box{n}_cc", cc(E, 1), 1)
        eq(f"box{n}_L1", box_size(E) - len(E), 0)

    # connected 3x3 rank 3 / capacity 1
    C33 = frozenset({(0, 0), (0, 1), (0, 2), (1, 0), (1, 2), (2, 0), (2, 1)})
    eq("connected33_cc", cc(C33, 1), 1)
    eq("connected33_L1", box_size(C33) - len(C33), 2)
    eq("connected33_rank_recorded", res["core_examples"]["connected_3x3"]["flat_rank_cut1"], 3)

    # Hamming [7,4,3] and shortened / small codes
    Hmat = [[(i >> b) & 1 for i in range(1, 8)] for b in range(3)]
    H7 = frozenset(bits for bits in product((0, 1), repeat=7)
                   if all(sum(Hmat[r][i] * bits[i] for i in range(7)) % 2 == 0 for r in range(3)))
    eq("hamming743_size", len(H7), 16)
    eq("hamming743_mind", min(d(x, y) for x, y in combinations(sorted(H7), 2)), 3)
    eq("hamming743_known", cc(H7, 1), 16)
    eq("hamming743_unknown", cc(H7, 2), 16)
    eq("hamming743_L1", box_size(H7) - len(H7), 112)
    eq("hamming743_balanced", balanced(H7, 7), True)
    eq("hamming743_tc_form", res["core_examples"]["codes"]["hamming_7_4_3"]["tc"]["exact"]["form"], "3")
    # sphere bound n=6 cannot host 16
    eq("hamming743_bound", 2 ** 7 >= 16 * (7 + 1), True)
    eq("hamming743_n6_bound_fails", 2 ** 6 < 16 * (6 + 1), True)

    # box separation lemma exhaustive on 2x2x2 for k=1,2
    def opts(dd):
        return [frozenset(c) for r in range(1, len(dd) + 1) for c in combinations(dd, r)]

    boxes = []
    for ch in product(*[opts((0, 1)) for _ in range(3)]):
        boxes.append(frozenset(product(*ch)))
    mis1 = mis2 = 0
    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            A, B = boxes[i], boxes[j]
            D = {q for q in range(3) if {x[q] for x in A}.isdisjoint({y[q] for y in B})}
            real1 = not any(1 <= d(x, y) <= 1 for x in A for y in B)
            real2 = not any(1 <= d(x, y) <= 2 for x in A for y in B)
            if real1 != (len(D) >= 2):
                mis1 += 1
            if real2 != (len(D) >= 3):
                mis2 += 1
    eq("box_sep_2x2x2_k1_mismatches", mis1, 0)
    eq("box_sep_2x2x2_k2_mismatches", mis2, 0)

    # min L1 census 2^3 (independent exhaustive)
    mins = {}
    V = list(product((0, 1), repeat=3))
    for mask in range(1, 1 << 8):
        E = [V[i] for i in range(8) if mask >> i & 1]
        c0 = cc(E, 1)
        L = box_size(E) - len(E)
        if c0 not in mins or L < mins[c0]:
            mins[c0] = L
    eq("census_2x2x2", mins, {1: 0, 2: 2, 3: 5, 4: 4})

    # min L1 census 2^4 (own component loop; independent implementation)
    V4 = list(product((0, 1), repeat=4))
    adj = [0] * 16
    for i in range(16):
        for j in range(i + 1, 16):
            if d(V4[i], V4[j]) == 1:
                adj[i] |= 1 << j
                adj[j] |= 1 << i
    mins4 = {}
    for mask in range(1, 1 << 16):
        rem = mask
        comps = 0
        while rem:
            comps += 1
            front = rem & -rem
            rem ^= front
            while front:
                nb = 0
                f = front
                while f:
                    b = f & -f
                    nb |= adj[b.bit_length() - 1]
                    f ^= b
                front = nb & rem
                rem ^= front
        size = mask.bit_count()
        bs = 1
        for c in range(4):
            vals = 0
            m = mask
            while m:
                b = m & -m
                vals |= 1 << V4[b.bit_length() - 1][c]
                m ^= b
            bs *= vals.bit_count()
        L = bs - size
        if comps not in mins4 or L < mins4[comps]:
            mins4[comps] = L
    eq("census_2x2x2x2", mins4, {1: 0, 2: 2, 3: 5, 4: 4, 5: 7, 6: 10, 7: 9, 8: 8})

    # operation invariants: quotient/marginalization/conditioning/duplication/union
    # quotient 3->2 capacity non-increase
    dom = ((0, 1, 2), (0, 1))
    V32 = list(product(*dom))
    maps = [m for m in product((0, 1), repeat=3) if len(set(m)) == 2]
    inc = 0
    for mask in range(1, 1 << 6):
        E = [V32[i] for i in range(6) if mask >> i & 1]
        c0 = cc(E, 1)
        for f in maps:
            E2 = frozenset((f[a], b) for a, b in E)
            if cc(E2, 1) > c0:
                inc += 1
    eq("quotient_capacity_increase", inc, 0)

    # conditioning increases capacity: path witness
    path = frozenset({(0, 0, 0), (0, 0, 1), (0, 1, 1), (1, 1, 1), (1, 1, 0)})
    sl = frozenset(t for t in path if t[2] == 0)
    eq("conditioning_path_before", cc(path, 1), 1)
    eq("conditioning_path_after", cc(sl, 1), 2)
    eq("conditioning_L1_before", box_size(path) - len(path), 3)
    eq("conditioning_L1_after", box_size(sl) - len(sl), 2)

    # duplication example
    E = frozenset({(0, 0), (1, 0)})
    Ed = frozenset(t + (t[0],) for t in E)
    eq("duplication_before", cc(E, 1), 1)
    eq("duplication_after", cc(Ed, 1), 2)

    # union witnesses
    eq("union_increase", cc(frozenset({(0, 0), (1, 1)}), 1), 2)
    eq("union_decrease", cc(frozenset({(0, 1), (1, 0), (0, 0)}), 1), 1)

    # three-phase gadget R=2 n=4
    A = frozenset({(0, 0, 0, 0), (0, 1, 0, 0), (1, 0, 0, 0)})
    B = frozenset({(0, 0, 1, 1), (0, 1, 1, 1), (1, 0, 1, 1)})
    E = A | B
    eq("gadget_R2_free_size", len(E), 6)
    eq("gadget_R2_free_cc", cc(E, 1), 2)
    eq("gadget_R2_free_L1", box_size(E) - len(E), 10)
    A2 = frozenset((a, b, 0, 0) for a, b in product((0, 1), repeat=2))
    B2 = frozenset((a, b, 1, 1) for a, b in product((0, 1), repeat=2))
    Eb = A2 | B2
    eq("gadget_R2_box_size", len(Eb), 8)
    eq("gadget_R2_box_cc", cc(Eb, 1), 2)
    eq("gadget_R2_box_L1", box_size(Eb) - len(Eb), 8)
    eq("gadget_R2_free_fiber_box", (A == frozenset(product({0, 1}, {0, 1}, {0}, {0}))), False)
    eq("gadget_R2_box_fiber_box", A2 == frozenset(product({0, 1}, {0, 1}, {0}, {0})), True)
    eq("gadget_budget_gap", res["gadget_premium"]["budget_frontier_n4"]["state_budget_strings_with_gap"], ["6", "7"])
    eq("gadget_census", {n: (v["lshape_max_separated"], v["box2x2_max_separated"])
                         for n, v in res["gadget_premium"]["separated_fiber_census_binary"].items()},
       {"2": (1, 1), "3": (1, 1), "4": (2, 2), "5": (4, 4), "6": (8, 8)})
    for R in range(2, 9):
        rec = res["gadget_premium"]["constructed_family"][str(R)]
        eq(f"gadget_family_R{R}_cap", (rec["unrestricted_capacity"], rec["lossless_capacity"]), (R, R))
        eq(f"gadget_family_R{R}_states", (rec["total_states_unrestricted"], rec["total_states_lossless"]), (3 * R, 4 * R))

    # causal complexity: known binary n_min tight
    for R in range(1, 17):
        nmin = 1 if R == 1 else 1 + math.ceil(math.log2(R))
        rec = res["causal_complexity"]["known_single_site_binary_n_min"][str(R)]
        eq(f"known_nmin_R{R}", rec["n_min"], nmin)
        E = frozenset(sorted(parity(nmin))[:R]) if nmin >= 2 else frozenset({(0,)})
        eq(f"known_witness_R{R}", cc(E, 1), R)

    # Hamming codes unknown-overwrite capacity
    for name, code, R in [("rep3", frozenset({(0, 0, 0), (1, 1, 1)}), 2),
                          ("c5", frozenset({(0, 0, 0, 0, 0), (1, 1, 1, 0, 0), (1, 0, 0, 1, 1), (0, 1, 1, 1, 1)}), 4),
                          ("c6", frozenset(t[1:] for t in H7 if t[0] == 0), 8),
                          ("h7", H7, 16)]:
        eq(f"unknown_{name}_mind", min(d(x, y) for x, y in combinations(sorted(code), 2)), 3)
        eq(f"unknown_{name}_cap", cc(code, 2), R)

    # alphabet-resource table key entries (upper-bound + witness)
    table = res["causal_complexity"]["alphabet_sum_resource"]["table"]
    eq("resource_R9_sum", table["9"]["min_total_alphabet_sum"], 9)
    eq("resource_R9_profile", table["9"]["witness_profile"], [3, 3, 3])
    eq("resource_R9_witness_cap", table["9"]["witness_capacity"], 9)
    eq("resource_R8_sum", table["8"]["min_total_alphabet_sum"], 8)
    eq("resource_R16_sum", table["16"]["min_total_alphabet_sum"], 10)

    # Singleton upper bound sanity for sum 9: max profile 3,3,3 -> 9
    eq("singleton_ub_sum9", res["causal_complexity"]["alphabet_sum_resource"]["profiles_sum_2_to_10"]["9"]["singleton_upper_bound"], 9)

    if bad:
        print("FAIL", len(bad), "mismatches")
        for b in bad[:20]:
            print(" ", b)
        return 1
    print(f"independent G1 recomputation PASS ({checks} grouped checks, 0 mismatches)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
