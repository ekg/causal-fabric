"""Independent audit implementation for Round-22 C5/persistent incompatibility."""

from __future__ import annotations

from fractions import Fraction
from itertools import combinations

NEI = {i: [(i - 1) % 5, (i + 1) % 5] for i in range(5)}


def dot(mask, v):
    return (mask & v).bit_count() & 1


def rank_gf2(vectors, nbits):
    R = list(vectors)
    rk = 0
    for col in range(nbits):
        piv = next((r for r in range(rk, len(R)) if (R[r] >> col) & 1), None)
        if piv is None:
            continue
        R[rk], R[piv] = R[piv], R[rk]
        for r in range(len(R)):
            if r != rk and ((R[r] >> col) & 1):
                R[r] ^= R[rk]
        rk += 1
    return rk


def check_scalar():
    classes = {}
    for s in range(32):
        x = [(s >> i) & 1 for i in range(5)]
        y = ((x[0] ^ x[1]) << 2) | ((x[2] ^ x[3]) << 1) | x[4]
        classes[y] = classes.get(y, 0) + 1
        vals = {
            0: (y >> 2 & 1) ^ x[1],
            1: (y >> 2 & 1) ^ x[0],
            2: (y >> 1 & 1) ^ x[3],
            3: (y >> 1 & 1) ^ x[2],
            4: y & 1,
        }
        if any(vals[i] != x[i] for i in range(5)):
            return {"ok": False}
    return {"ok": len(classes) == 8 and all(v == 4 for v in classes.values()),
            "classes": len(classes), "bits": 3}


def check_vector():
    bases = [(0b00001, 0b01000), (0b00100, 0b01000), (0b01100, 0b10010),
             (0b01010, 0b10100), (0b00001, 0b01010)]
    decs = [(0b00001, 0b11110), (0b10100, 0b01010), (0b00100, 0b10000),
            (0b00010, 0b10000), (0b00001, 0b10010)]
    classes = {}
    for inp in range(1024):
        xs = [[(inp >> (2 * i + b)) & 1 for b in range(2)] for i in range(5)]
        y = 0
        for i in range(5):
            if xs[i][0]:
                y ^= bases[i][0]
            if xs[i][1]:
                y ^= bases[i][1]
        classes[y] = classes.get(y, 0) + 1
        for i in range(5):
            yr = y
            for j in NEI[i]:
                if xs[j][0]:
                    yr ^= bases[j][0]
                if xs[j][1]:
                    yr ^= bases[j][1]
            if dot(decs[i][0], yr) != xs[i][0] or dot(decs[i][1], yr) != xs[i][1]:
                return {"ok": False}
    cols = []
    for a, b in bases:
        cols += [a, b]
    rk = rank_gf2(cols, 5)
    return {"ok": len(classes) == 32 and all(v == 32 for v in classes.values()) and rk == 5,
            "classes": len(classes), "rank": rk}


def recompute_mais():
    best = []
    for r in range(1, 6):
        for S in combinations(range(5), r):
            S = set(S)
            if not any(((u + 1) % 5) in S for u in S):
                best.append(S)
    mx = max(len(s) for s in best)
    return {"mais": mx, "max_sets": [sorted(s) for s in best if len(s) == mx]}


def entropy_certificate():
    """Independent mask-level verification of the seven+five sum identity."""
    # Variables bits 0..4 = X0..X4, bit5 = Y.
    pairs = [(9, 32), (18, 32), (21, 49), (39, 61), (46, 59), (51, 57), (53, 60)]
    dec = []
    for i in range(5):
        nm = 0
        for j in NEI[i]:
            nm |= 1 << j
        A = 32 | nm
        dec.append((A, A | (1 << i)))
    # Symbolically accumulate coefficients h[mask] + coeff_t*t.
    coeff = {}
    ct = 0

    def add_h(mask, v):
        nonlocal ct
        fixed = {0: 0, 9: 2, 18: 2, 17: 2, 21: 3, 63: 5}
        if mask in fixed:
            ct += v * fixed[mask]
        else:
            coeff[mask] = coeff.get(mask, Fraction(0)) + v

    for a, b in pairs:
        add_h(a, 1)
        add_h(b, 1)
        add_h(a & b, -1)
        add_h(a | b, -1)
    for A, B in dec:
        add_h(A, 1)
        add_h(B, -1)
    coeff = {k: v for k, v in coeff.items() if v != 0}
    return {
        "ok": coeff == {32: Fraction(2)} and ct == -5,
        "coeff": {str(k): str(v) for k, v in coeff.items()},
        "constant_t": str(ct),
        "expected": {"h32": "2", "constant_t": "-5"},
    }


def block_bounds(maxt=8):
    rows = []
    for t in range(1, maxt + 1):
        lower = Fraction(5 * t, 2)
        upper = 5 * (t // 2) + 3 * (t % 2)
        rows.append({
            "t": t,
            "lower": str(lower),
            "upper": str(upper),
            "gap_over_mais": str(lower - 2 * t),
            "ok": lower <= upper and lower > 2 * t,
        })
    return rows
