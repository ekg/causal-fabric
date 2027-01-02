#!/usr/bin/env python3
"""Independent checker for the W6-F exact finite witnesses.

This script does not import experiment.py.  It recomputes the load-bearing
finite claims from raw definitions and cross-checks results.json.

Exit status 0 iff every check passes.
"""

from __future__ import annotations

import json
import sys
from fractions import Fraction
from itertools import permutations, product
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load_results():
    return json.loads((HERE / "results.json").read_text())


# --- parity, written afresh ------------------------------------------------

def check_parity(res):
    pairs = [("XY", 0, 1, "eq"), ("YZ", 1, 2, "eq"), ("XZ", 0, 2, "neq")]
    assignments = list(product((0, 1), repeat=3))

    def in_support(rel, u, v):
        return (u == v) if rel == "eq" else (u != v)

    def allowed(name, rel, i, j):
        return {(u, v) for u in (0, 1) for v in (0, 1) if in_support(rel, u, v)}

    local_ok = {}
    for name, i, j, rel in pairs:
        local_ok[name] = allowed(name, rel, i, j)

    def section_ok(x):
        for name, i, j, rel in pairs:
            if (x[i], x[j]) not in local_ok[name]:
                return False
        return True

    global_sections = [x for x in assignments if section_ok(x)]
    assert len(global_sections) == 0

    def ell(x):
        return int(x[0] == x[1]) + int(x[1] == x[2]) + int(x[0] != x[2])

    max_global = max(ell(x) for x in assignments)
    assert max_global == 2
    face = 0
    for name, i, j, rel in pairs:
        # On the allowed local support, the context event is true in every atom.
        support_vals = set()
        for u, v in local_ok[name]:
            if name == "XZ":
                support_vals.add(int(u != v))
            else:
                support_vals.add(int(u == v))
        assert support_vals == {1}
        face += 1
    assert face == 3

    data = res["parity_face_CTX"]
    assert data["num_global_sections"] == 0
    assert data["separator_max_on_global_diracs"] == 2
    assert data["separator_min_on_face_product"] == 3
    assert data["strict_gap"] == 1
    # forbidden cover check
    forbidden = []
    for name, i, j, rel in pairs:
        for u, v in product((0, 1), repeat=2):
            if (u, v) not in local_ok[name]:
                forbidden.append((name, u, v))
    for x in assignments:
        n = 0
        for name, i, j, rel in pairs:
            for nm, u, v in forbidden:
                if nm == name and x[i] == u and x[j] == v:
                    n += 1
        assert n >= 1
    assert len(forbidden) == 6
    return len(global_sections), max_global, face


# --- Mermin, written afresh ------------------------------------------------

def check_mermin(res):
    # Contexts as concrete sets of 3 indices; signs from Mermin Eq. (4).
    ctx = [
        ("R1", (0, 1, 2), +1),
        ("R2", (3, 4, 5), +1),
        ("R3", (6, 7, 8), +1),
        ("C1", (0, 3, 6), +1),
        ("C2", (1, 4, 7), +1),
        ("C3", (2, 5, 8), -1),
    ]
    X = list(product((-1, 1), repeat=9))

    def allowed_outcomes(sign):
        return {o for o in product((-1, 1), repeat=3) if o[0] * o[1] * o[2] == sign}

    allowed = {name: allowed_outcomes(sign) for name, _, sign in ctx}

    def restriction(x, idxs):
        return (x[idxs[0]], x[idxs[1]], x[idxs[2]])

    sections = []
    for x in X:
        if all(restriction(x, idxs) in allowed[name] for name, idxs, _ in ctx):
            sections.append(x)
    assert len(sections) == 0

    coeff = {"R1": 1, "R2": 1, "R3": 1, "C1": 1, "C2": 1, "C3": -1}

    def mermin_ell(x):
        total = 0
        for name, idxs, sign in ctx:
            o = restriction(x, idxs)
            total += coeff[name] * (o[0] * o[1] * o[2])
        return total

    vals = {mermin_ell(x) for x in X}
    assert max(vals) == 4
    face_val = sum(coeff[name] * sign for name, _, sign in ctx)
    assert face_val == 6
    # The cover certificate: every assignment violates at least one forbidden outcome.
    forbidden = [(name, o) for name, _, sign in ctx
                 for o in product((-1, 1), repeat=3)
                 if o not in allowed[name]]
    assert len(forbidden) == 24
    for x in X:
        nviol = 0
        for name, idxs, _ in ctx:
            if restriction(x, idxs) not in allowed[name]:
                nviol += 1
        assert nviol >= 1

    data = res["mermin_face_CTX"]
    assert data["num_global_sections"] == 0
    assert data["separator_max_on_global_diracs"] == 4
    assert data["separator_value_on_face_product"] == 6
    assert data["strict_gap"] == 2
    assert data["num_forbidden_local_events"] == 24
    assert data["forbidden_cover_min_violations"] >= 1
    return len(sections), max(vals), face_val


# --- toy fiber -------------------------------------------------------------

def check_toy(res):
    p = [Fraction(1, 2), Fraction(1, 2)]
    a = [Fraction(0), Fraction(1)]
    mean = sum(pi * ai for pi, ai in zip(p, a))
    assert mean == Fraction(1, 2)
    assert Fraction(1, 2) not in a
    # For any y, strict separation would require max(0,y) < y/2.
    for y in [Fraction(-3), Fraction(-1), Fraction(0), Fraction(1), Fraction(4)]:
        assert max(Fraction(0), y) >= y / 2
    # Symbolic sign check:
    # y > 0 -> y >= y/2; y = 0 -> 0 >= 0; y < 0 -> 0 > y/2.
    # Infeasible target 3/2, separator y=1.
    y = Fraction(1)
    assert max(y * a[0], y * a[1]) == 1 < y * Fraction(3, 2)
    data = res["toy_fiber_gap"]
    assert data["w_in"] == "1/2"
    assert data["dirac_feasible_for_w_in"] is False
    assert data["separator_valid_for_w_out"] is True
    assert data["max_y_times_aX"] == "1/1"
    assert data["y_times_w_out"] == "3/2"
    return mean


# --- Baumeler-Wolf E_det1 --------------------------------------------------

def check_bw(res):
    def bits(x):
        return ((x >> 2) & 1, (x >> 1) & 1, x & 1)

    def index(t):
        return (t[0] << 2) | (t[1] << 1) | t[2]

    def f98(O):
        a, b, c = O
        return ((1 - b) * c, a * (1 - c), (1 - a) * b)

    # Build the matrix directly from Eq. (98), independently of the hardcoded
    # matrix in experiment.py; compare to the matrix in results.
    fmap = [f98(bits(o)) for o in range(8)]
    M = [[0] * 8 for _ in range(8)]
    for o in range(8):
        M[index(fmap[o])][o] = 1

    data = res["bw_fiber_CNS"]
    assert data["f_map"] == [list(v) for v in fmap]
    assert data["eq98_match"] is True
    assert data["matrix_entries_binary"] is True
    assert data["matrix_column_sums"] == [1] * 8

    # Logical consistency: for all 64 triples of deterministic local operations
    # h_i: I_i -> O_i, the number of fixed points of I -> f(h(I)) is exactly 1.
    local_funcs = [[(k >> x) & 1 for x in (0, 1)] for k in range(4)]
    for hA, hB, hC in product(local_funcs, repeat=3):
        fixed = 0
        for I in range(8):
            a, b, c = bits(I)
            O = (hA[a], hB[b], hC[c])
            if fmap[index(O)] == (a, b, c):
                fixed += 1
        assert fixed == 1

    def target(O):
        a, b, c = O
        return (c, a, b) if (a + b + c <= 1) else (1 - b, 1 - c, 1 - a)

    def L_env(Mat):
        return Fraction(sum(Mat[index(target(bits(o)))][o] for o in range(8)), 8)

    assert L_env(M) == 1

    # Enumerate deterministic total-order environments using explicit ordered
    # dependency tables.
    env_set = set()
    for order in permutations((0, 1, 2)):
        p0, p1, p2 = order
        for const in (0, 1):
            for tab1 in product((0, 1), repeat=2):
                for tab2 in product((0, 1), repeat=4):
                    rows = []
                    for o in range(8):
                        O = bits(o)
                        I = [0, 0, 0]
                        I[p0] = const
                        I[p1] = tab1[O[p0]]
                        I[p2] = tab2[2 * O[p0] + O[p1]]
                        rows.append(tuple(I))
                    env_set.add(tuple(rows))
    assert len(env_set) == 488
    assert data["num_total_order_deterministic_envs"] == 488

    maxL = Fraction(-1)
    for rows in env_set:
        M2 = [[0] * 8 for _ in range(8)]
        for o in range(8):
            M2[index(rows[o])][o] = 1
        val = L_env(M2)
        if val > maxL:
            maxL = val
    assert maxL == Fraction(5, 8)
    assert data["max_game_functional_on_total_order_envs"] == "5/8"
    assert data["game_functional_Edet1"] == "1/1"
    assert data["separator_gap"] == "3/8"
    assert data["order_set_contains_Edet1"] is False
    # E_det1 is not among the total-order environments.
    det1 = tuple(fmap)
    assert det1 not in env_set

    # All enumerated total-order environments satisfy logical consistency.
    for rows in env_set:
        for hA, hB, hC in product(local_funcs, repeat=3):
            fixed = 0
            for I in range(8):
                a, b, c = bits(I)
                O = (hA[a], hB[b], hC[c])
                if rows[index(O)] == (a, b, c):
                    fixed += 1
            assert fixed == 1

    return L_env(M), maxL


def main():
    res = load_results()
    n_parity = check_parity(res)
    n_mermin = check_mermin(res)
    n_toy = check_toy(res)
    n_bw = check_bw(res)

    # Common schema consistency
    cs = res["common_schema"]
    assert cs["parity"]["max"] < cs["parity"]["min"]
    assert cs["mermin"]["max"] < cs["mermin"]["min"]
    assert Fraction(cs["bw"]["max"]) < Fraction(cs["bw"]["min"])
    assert Fraction(cs["toy_infeasible"]["max"]) < Fraction(cs["toy_infeasible"]["min"])

    print("CHECK OK")
    print("parity:", n_parity)
    print("mermin:", n_mermin)
    print("toy mean:", n_toy)
    print("bw (L(Edet1), max_order):", n_bw)
    return 0


if __name__ == "__main__":
    sys.exit(main())
