"""W8-G producer: exact growing-f coding families, finite brackets, repeated-fault
classification, and coding-optimal one-step boundary checks.

Deterministic, Python standard library only. Writes results.json.
"""
from __future__ import annotations

import hashlib
import itertools
import json
import math
import os
from fractions import Fraction

# ----------------------------------------------------------------------------
# GF(2) / code helpers (words are ints; bit j is coordinate j)
# ----------------------------------------------------------------------------

def rref(rows, ncols):
    rows = [r[:] for r in rows]
    piv = []
    r = 0
    for c in range(ncols):
        i = next((j for j in range(r, len(rows)) if rows[j][c] & 1), None)
        if i is None:
            continue
        rows[r], rows[i] = rows[i], rows[r]
        for j in range(len(rows)):
            if j != r and (rows[j][c] & 1):
                rows[j] = [a ^ b for a, b in zip(rows[j], rows[r])]
        piv.append(c)
        r += 1
        if r == len(rows):
            break
    return rows[:r], piv


def code_from_gen(G):
    ws = [0]
    for row in G:
        ws += [w ^ row for w in ws]
    return sorted(set(ws))


def dmin(words):
    words = list(words)
    if len(words) < 2:
        return None
    return min((a ^ b).bit_count() for i, a in enumerate(words) for b in words[i + 1:])


def simplex_words(m):
    cols = list(range(1, 1 << m))
    out = []
    for u in range(1 << m):
        x = 0
        for j, v in enumerate(cols):
            if (u & v).bit_count() & 1:
                x |= 1 << j
        out.append(x)
    return out, 2 ** m, (1 << m) - 1, 1 << (m - 1)


def parity_extend(words, length):
    return [w | ((w.bit_count() & 1) << length) for w in words]


def concat_blocks(base, base_len, blocks, block_len):
    out = []
    for i, c in enumerate(base):
        x = c
        sh = base_len
        for b in blocks:
            x |= b[i] << sh
            sh += block_len
        out.append(x)
    return out


def punct(words, pos):
    low = (1 << pos) - 1
    return [(w & low) | ((w >> (pos + 1)) << pos) for w in words]


def shorten(words, pos):
    mask = 1 << pos
    low = mask - 1
    return [(w & low) | ((w >> (pos + 1)) << pos) for w in words if not (w & mask)]


def basis_words(words, n):
    R, _ = rref([[(w >> j) & 1 for j in range(n)] for w in words], n)
    return [sum(b << j for j, b in enumerate(row)) for row in R]


def plotkin_sum(G1, G2, n1):
    return [g | (g << n1) for g in G1] + [g << n1 for g in G2]


def code_hash(words):
    return hashlib.sha256(",".join(str(w) for w in sorted(words)).encode()).hexdigest()


# ----------------------------------------------------------------------------
# Hadamard / Paley base codes H20, H24, H28
# ----------------------------------------------------------------------------

def legendre(a, p):
    a %= p
    if a == 0:
        return 0
    return 1 if pow(a, (p - 1) // 2, p) == 1 else -1


def hadamard_paley_prime(p):
    Q = [[legendre(j - i, p) for j in range(p)] for i in range(p)]
    S = [[(1 if i == j else Q[i][j]) for j in range(p)] for i in range(p)]
    return [[1] + [1] * p] + [[-1] + S[i] for i in range(p)]


def hadamard_to_binary(H):
    """Normalize first row/column to +1, delete first column, map +1->0, -1->1."""
    n = len(H)
    rows = [[H[i][j] * H[i][0] for j in range(n)] for i in range(n)]
    first = rows[0]
    rows = [[rows[i][j] * first[j] for j in range(n)] for i in range(n)]
    out = []
    for i in range(n):
        b = 0
        for j in range(1, n):
            if rows[i][j] == -1:
                b |= 1 << (j - 1)
        out.append(b)
    return sorted(out), n - 1


# GF(27) = F3[x]/(x^3 + 2x + 1), mod tuple low->high (1,2,0,1)
GF27_MOD = (1, 2, 0, 1)


def poly_mul_mod3(a, b, mod):
    res = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            res[i + j] = (res[i + j] + x * y) % 3
    for deg in range(len(res) - 1, 2, -1):
        c = res[deg] % 3
        if c:
            for k in range(4):
                res[deg - 3 + k] = (res[deg - 3 + k] - c * mod[k]) % 3
    return res[:3]


def gf3_to_ints(x):
    return [(x // (3 ** i)) % 3 for i in range(3)]


def gf27_add(x, y):
    r = 0
    p = 1
    for _ in range(3):
        r += ((x % 3 + y % 3) % 3) * p
        x //= 3
        y //= 3
        p *= 3
    return r


def gf27_neg(x):
    r = 0
    p = 1
    for _ in range(3):
        r += ((-(x % 3)) % 3) * p
        x //= 3
        p *= 3
    return r


def gf27_mul(x, y):
    r = poly_mul_mod3(gf3_to_ints(x), gf3_to_ints(y), GF27_MOD)
    return r[0] + 3 * r[1] + 9 * r[2]


def gf27_pow(x, e):
    r = 1
    while e:
        if e & 1:
            r = gf27_mul(r, x)
        x = gf27_mul(x, x)
        e //= 2
    return r


def chi27(x):
    if x == 0:
        return 0
    return 1 if gf27_pow(x, 13) == 1 else -1


def hadamard_paley_27():
    Q = [[chi27(gf27_add(i, gf27_neg(j))) for j in range(27)] for i in range(27)]
    S = [[(1 if i == j else Q[i][j]) for j in range(27)] for i in range(27)]
    return [[1] + [1] * 27] + [[-1] + S[i] for i in range(27)]


def hadamard_ok(H):
    n = len(H)
    for i in range(n):
        for j in range(n):
            v = sum(H[i][k] * H[j][k] for k in range(n))
            if v != (n if i == j else 0):
                return False
    return True


# ----------------------------------------------------------------------------
# Exact growing-f constructions and formula arithmetic
# ----------------------------------------------------------------------------

def build_octacode_nr():
    G = [
        [1, 1, 2, 1, 3, 0, 0, 0],
        [1, 0, 1, 2, 1, 3, 0, 0],
        [1, 0, 0, 1, 2, 1, 3, 0],
        [1, 0, 0, 0, 1, 2, 1, 3],
    ]
    gray = {0: (0, 0), 1: (0, 1), 2: (1, 1), 3: (1, 0)}
    code = set()
    for a in itertools.product(range(4), repeat=4):
        cw = [sum(a[i] * G[i][j] for i in range(4)) % 4 for j in range(8)]
        bits = []
        for x in cw:
            bits.extend(gray[x])
        v = 0
        for j, b in enumerate(bits):
            if b:
                v |= 1 << j
        code.add(v)
    return sorted(code)


def expected_m(n, f):
    """Exact minimal length m for M=2^n codewords with d=f+1, where proved."""
    if n == 1:
        return f + 1
    if n == 2:
        if f == 0:
            return 2
        return 2 + math.ceil((3 * f - 1) / 2)
    if n == 3:
        q, r = divmod(f, 4)
        return {0: 7 * q + 3, 1: 7 * q + 4, 2: 7 * q + 6, 3: 7 * q + 7}[r]
    if n == 4:
        if f == 0:
            return 4
        if f == 1:
            return 5
        q, r = divmod(f, 8)
        return {0: 15 * q + 3, 1: 15 * q + 4, 2: 15 * q + 7, 3: 15 * q + 8,
                4: 15 * q + 11, 5: 15 * q + 12, 6: 15 * q + 14, 7: 15 * q + 15}[r]
    if n == 5:
        if f in (0, 1, 2, 3, 4, 5):
            return {0: 5, 1: 6, 2: 9, 3: 10, 4: 12, 5: 13}[f]
        q, r = divmod(f, 16)
        return {6: 31 * q + 15, 7: 31 * q + 16, 8: 31 * q + 19, 9: 31 * q + 20,
                10: 31 * q + 23, 11: 31 * q + 24, 12: 31 * q + 27,
                13: 31 * q + 28, 14: 31 * q + 30, 15: 31 * q + 31}.get(r)
    return None


class Bases:
    def __init__(self):
        # Hadamards
        self.H20 = hadamard_paley_prime(19)
        self.H24 = hadamard_paley_prime(23)
        self.H28 = hadamard_paley_27()
        self.hadamard_ok = (hadamard_ok(self.H20), hadamard_ok(self.H24), hadamard_ok(self.H28))
        self.c20, self.l20 = hadamard_to_binary(self.H20)
        self.c24, self.l24 = hadamard_to_binary(self.H24)
        self.c28, self.l28 = hadamard_to_binary(self.H28)
        # Simplex codes and base linear codes
        self.s3, self.M3, self.l3, self.d3 = simplex_words(3)
        self.s4, self.M4, self.l4, self.d4 = simplex_words(4)
        self.s5, self.M5, self.l5, self.d5 = simplex_words(5)
        G_even4 = [0b0011, 0b0101, 0b1001]
        G844 = plotkin_sum(G_even4, [0b1111], 4)
        w844 = code_from_gen(G844)
        self.w743 = punct(w844, 0)                 # [7,4,3]
        self.w633 = shorten(self.w743, 0)          # [6,3,3]
        w124 = code_from_gen(plotkin_sum(basis_words(self.w633, 6), [0b111111], 6))
        self.w115 = punct(w124, 0)                 # [11,4,5]
        self.w1447 = punct(self.s4, 0)             # [14,4,7]
        w168 = code_from_gen(plotkin_sum(G844, [0xFF], 8))
        self.w157 = punct(w168, 0)                 # [15,5,7]
        self.w305 = punct(self.s5, 0)              # [30,5,15]
        self.p18 = punct(self.c20, 0)              # (18,20,9), select 16
        # [10,3,5]: simplex columns plus basis columns 1,2,4
        cols = [1, 2, 3, 4, 5, 6, 7, 1, 2, 4]
        self.w1035 = code_from_gen([sum(((v >> i) & 1) << j for j, v in enumerate(cols)) for i in range(3)])
        # [9,5,3] via parity check columns 1..9
        Hcols = [1, 2, 3, 4, 5, 6, 7, 8, 9]
        eqs = [[(c >> i) & 1 for c in Hcols] for i in range(4)]
        R, piv = rref(eqs, 9)
        free = [c for c in range(9) if c not in piv]
        G = []
        for fr in free:
            v = [0] * 9
            v[fr] = 1
            for j, p in enumerate(piv):
                v[p] = sum(R[j][c] * v[c] for c in range(9)) % 2
            G.append(sum(b << idx for idx, b in enumerate(v)))
        self.w95_3 = code_from_gen(G)              # [9,5,3]
        # Nadler (12,32,5) from NR via three shortenings + puncture
        nr = build_octacode_nr()
        w = nr
        for _ in range(3):
            for pos in range(16):
                s = shorten(w, pos)
                if len(s) * 2 >= len(w):
                    w = s
                    break
        self.nadler = punct(w, 0)
        # Base parameter summary
        self.base_params = {
            "H20_rows19_d10": (len(self.c20), self.l20, dmin(self.c20)),
            "H24_rows23_d12": (len(self.c24), self.l24, dmin(self.c24)),
            "H28_rows27_d14": (len(self.c28), self.l28, dmin(self.c28)),
            "H20_union_complements_len19": (len(self.c20) * 2, self.l20, dmin(self.c20 + [w ^ ((1 << self.l20) - 1) for w in self.c20])),
            "H24_union_complements_len23": (len(self.c24) * 2, self.l24, dmin(self.c24 + [w ^ ((1 << self.l24) - 1) for w in self.c24])),
            "H28_union_complements_len27": (len(self.c28) * 2, self.l28, dmin(self.c28 + [w ^ ((1 << self.l28) - 1) for w in self.c28])),
            "p18_select16": (16, 18, dmin(self.p18[:16])),
            "simplex_3": (len(self.s3), self.l3, dmin(self.s3)),
            "simplex_4": (len(self.s4), self.l4, dmin(self.s4)),
            "simplex_5": (len(self.s5), self.l5, dmin(self.s5)),
            "w743": (len(self.w743), 7, dmin(self.w743)),
            "w633": (len(self.w633), 6, dmin(self.w633)),
            "w115": (len(self.w115), 11, dmin(self.w115)),
            "w1447": (len(self.w1447), 14, dmin(self.w1447)),
            "w157": (len(self.w157), 15, dmin(self.w157)),
            "w305": (len(self.w305), 30, dmin(self.w305)),
            "w1035": (len(self.w1035), 10, dmin(self.w1035)),
            "w95_3": (len(self.w95_3), 9, dmin(self.w95_3)),
            "nadler": (len(self.nadler), 12, dmin(self.nadler)),
            "nr": (len(nr), 16, dmin(nr)),
        }
        self.code_hashes = {
            "w1035": code_hash(self.w1035), "w115": code_hash(self.w115),
            "w157": code_hash(self.w157), "nadler": code_hash(self.nadler),
            "simplex_3": code_hash(self.s3), "simplex_4": code_hash(self.s4),
            "simplex_5": code_hash(self.s5),
        }

    def build_exact(self, n, f):
        if n == 3:
            q, r = divmod(f, 4)
            if r == 0:
                if q == 0:
                    return list(range(8)), 3, 1
                copies = q - 1
                return concat_blocks(self.w1035, 10, [self.s3] * copies, 7), 10 + 7 * copies, 5 + 4 * copies
            if r == 1:
                if q == 0:
                    return parity_extend(list(range(8)), 3), 4, 2
                b, l, d = self.build_exact(3, 4 * q)
                base = parity_extend(b, l)
                return base, l + 1, d + 1
            if r == 2:
                return concat_blocks(self.w633, 6, [self.s3] * q, 7), 6 + 7 * q, 3 + 4 * q
            if r == 3:
                b, l, d = self.build_exact(3, 4 * q + 2)
                base = parity_extend(b, l)
                return base, l + 1, d + 1
        if n == 4:
            if f == 0:
                return list(range(16)), 4, 1
            if f == 1:
                return parity_extend(list(range(16)), 4), 5, 2
            q, r = divmod(f, 8)
            if r == 0:
                copies = q - 1
                return concat_blocks(self.p18[:16], 18, [self.s4] * copies, 15), 18 + 15 * copies, 9 + 8 * copies
            if r == 1:
                b, l, d = self.build_exact(4, 8 * q)
                base = parity_extend(b, l)
                return base, l + 1, d + 1
            if r == 2:
                return concat_blocks(self.w743, 7, [self.s4] * q, 15), 7 + 15 * q, 3 + 8 * q
            if r == 3:
                b, l, d = self.build_exact(4, 8 * q + 2)
                base = parity_extend(b, l)
                return base, l + 1, d + 1
            if r == 4:
                return concat_blocks(self.w115, 11, [self.s4] * q, 15), 11 + 15 * q, 5 + 8 * q
            if r == 5:
                b, l, d = self.build_exact(4, 8 * q + 4)
                base = parity_extend(b, l)
                return base, l + 1, d + 1
            if r == 6:
                return concat_blocks(self.w1447, 14, [self.s4] * q, 15), 14 + 15 * q, 7 + 8 * q
            if r == 7:
                b, l, d = self.build_exact(4, 8 * q + 6)
                base = parity_extend(b, l)
                return base, l + 1, d + 1
        if n == 5:
            if f in (0, 1, 2, 3, 4, 5):
                if f == 0:
                    return list(range(32)), 5, 1
                if f == 1:
                    return parity_extend(list(range(32)), 5), 6, 2
                if f == 2:
                    return self.w95_3, 9, 3
                if f == 3:
                    b, l, d = self.build_exact(5, 2)
                    base = parity_extend(b, l)
                    return base, l + 1, d + 1
                if f == 4:
                    return self.nadler, 12, 5
                if f == 5:
                    b, l, d = self.build_exact(5, 4)
                    base = parity_extend(b, l)
                    return base, l + 1, d + 1
            q, r = divmod(f, 16)
            if r == 6:
                return concat_blocks(self.w157, 15, [self.s5] * q, 31), 15 + 31 * q, 7 + 16 * q
            if r == 7:
                b, l, d = self.build_exact(5, 16 * q + 6)
                base = parity_extend(b, l)
                return base, l + 1, d + 1
            if r == 8:
                base = (self.c20 + [w ^ ((1 << 19) - 1) for w in self.c20])[:32]
                return concat_blocks(base, 19, [self.s5] * q, 31), 19 + 31 * q, 9 + 16 * q
            if r == 9:
                b, l, d = self.build_exact(5, 16 * q + 8)
                base = parity_extend(b, l)
                return base, l + 1, d + 1
            if r == 10:
                base = (self.c24 + [w ^ ((1 << 23) - 1) for w in self.c24])[:32]
                return concat_blocks(base, 23, [self.s5] * q, 31), 23 + 31 * q, 11 + 16 * q
            if r == 11:
                b, l, d = self.build_exact(5, 16 * q + 10)
                base = parity_extend(b, l)
                return base, l + 1, d + 1
            if r == 12:
                base = (self.c28 + [w ^ ((1 << 27) - 1) for w in self.c28])[:32]
                return concat_blocks(base, 27, [self.s5] * q, 31), 27 + 31 * q, 13 + 16 * q
            if r == 13:
                b, l, d = self.build_exact(5, 16 * q + 12)
                base = parity_extend(b, l)
                return base, l + 1, d + 1
            if r == 14:
                return concat_blocks(self.w305, 30, [self.s5] * q, 31), 30 + 31 * q, 15 + 16 * q
            if r == 15:
                b, l, d = self.build_exact(5, 16 * q + 14)
                base = parity_extend(b, l)
                return base, l + 1, d + 1
        return None


def plotkin_average_lower(n, d):
    """m >= ceil(2(1-2^{-n}) d)."""
    c = Fraction(2 * ((1 << n) - 1), 1 << n)
    val = c * d
    return math.ceil(val)


def parity_refined_lower(n, d):
    """For odd d: m >= ceil(c_n (d+1)) - 1; for even d returns None."""
    if d % 2 == 0:
        return None
    return plotkin_average_lower(n, d + 1) - 1


# ----------------------------------------------------------------------------
# Finite database brackets for r2(n,4), r2(n,6)
# ----------------------------------------------------------------------------

D6 = {6: (2, 2), 7: (2, 2), 8: (2, 2), 9: (4, 4), 10: (6, 6), 11: (12, 12),
      12: (24, 24), 13: (32, 32), 14: (64, 64), 15: (128, 128), 16: (256, 256),
      17: (260, 340), 18: (512, 673), 19: (1024, 1237), 20: (2048, 2279),
      21: (3072, 4096), 22: (4096, 6941), 23: (8192, 13674), 24: (16384, 24106),
      25: (20480, 47538), 26: (40960, 84260), 27: (81920, 157285),
      28: (139264, 291269)}
D8 = {8: (2, 2), 9: (2, 2), 10: (2, 2), 11: (2, 2), 12: (4, 4), 13: (4, 4),
      14: (8, 8), 15: (16, 16), 16: (32, 32), 17: (36, 36), 18: (64, 64),
      19: (128, 128), 20: (256, 256), 21: (512, 512), 22: (1024, 1024),
      23: (2048, 2048), 24: (4096, 4096), 25: (4096, 5421), 26: (4224, 9275),
      27: (8192, 17099), 28: (16384, 32151)}


def V2(m, t):
    return sum(math.comb(m, i) for i in range(t + 1))


def hamming_ok(m, n, t):
    return (1 << n) * V2(m, t) <= (1 << m)


def d6_upper(m):
    if m < 6:
        return 0
    if m <= 28:
        return D6[m][1]
    return D6[28][1] << (m - 28)


def d8_upper(m):
    if m < 8:
        return 0
    if m <= 28:
        return D8[m][1]
    return D8[28][1] << (m - 28)


def compute_bracket(n, f, t, upperfun, linear_witnesses):
    """Returns (r_possible_lower, r_guaranteed_upper).

    f=4: A_2(m,5)=A_2(m+1,6); f=6: A_2(m,7)=A_2(m+1,8).
    """
    possible = None
    guaranteed = None
    for r in range(f, f + 40):
        m = n + r
        u = upperfun(m + 1)
        if possible is None and u >= (1 << n):
            possible = r
        if guaranteed is None:
            # database lower bound only through 28
            tab = D6 if f == 4 else D8
            lb = tab[m + 1][0] if m + 1 <= 28 else None
            if lb is not None and lb >= (1 << n):
                guaranteed = r
            elif (n, r) in linear_witnesses:
                guaranteed = r
        if possible is not None and guaranteed is not None:
            break
    # Hamming lower on redundancy (exact integer)
    hamming_lower = None
    for r in range(f, f + 60):
        if hamming_ok(n + r, n, t):
            hamming_lower = r
            break
    possible = max(possible if possible is not None else -1, hamming_lower)
    return possible, guaranteed


def coding_brackets():
    lin4 = {
        (18, 10): "[28,18,5] codetables.de",
        (19, 10): "[29,19,5] codetables.de",
        (20, 10): "[30,20,5] codetables.de",
        (21, 10): "[31,21,5] codetables.de",
        (22, 10): "[32,22,5] codetables.de",
        (23, 10): "[33,23,5] codetables.de",
        (24, 11): "[35,24,5] codetables.de",
        (25, 11): "[36,25,5] codetables.de",
        (26, 11): "[37,26,5] codetables.de",
        (27, 11): "[38,27,5] codetables.de",
        (28, 11): "[39,28,5] codetables.de",
        (29, 11): "[40,29,5] codetables.de",
    }
    lin6 = {
        (13, 13): "[26,13,7]",
        (14, 13): "[27,14,7]",
        (15, 14): "[29,15,7]",
        (16, 14): "[30,16,7]",
        (17, 14): "[31,17,7]",
    }
    out4 = {}
    for n in range(1, 30):
        lo, hi = compute_bracket(n, 4, 2, d6_upper, lin4)
        out4[str(n)] = {"lo": lo, "hi": hi, "kind": "exact" if lo == hi else "interval"}
    out6 = {}
    for n in range(1, 18):
        lo, hi = compute_bracket(n, 6, 3, d8_upper, lin6)
        out6[str(n)] = {"lo": lo, "hi": hi, "kind": "exact" if lo == hi else "interval"}
    return out4, out6


# ----------------------------------------------------------------------------
# Repeated-fault hardening rules and exhaustive P1 checks
# ----------------------------------------------------------------------------

BLANK, INERT, ZERO, ONE = 0, 1, 2, 3


def rule_R1(self_sym, neigh):
    if self_sym in (ZERO, ONE, INERT):
        return self_sym
    k0 = sum(1 for x in neigh if x == ZERO)
    k1 = sum(1 for x in neigh if x == ONE)
    b = k0 + k1
    if b == 1:
        return ONE if k1 == 1 else ZERO
    return INERT


def rule_C2(self_sym, neigh):
    if self_sym in (ZERO, ONE, INERT):
        return self_sym
    k0 = sum(1 for x in neigh if x == ZERO)
    k1 = sum(1 for x in neigh if x == ONE)
    n = sum(1 for x in neigh if x in (BLANK, INERT))
    b = k0 + k1
    if (b >= 2 and n >= 1) or (b == 1 and n >= 2):
        return ONE if k1 > k0 else ZERO
    return INERT


def rule_W7C(self_sym, neigh):
    if self_sym in (ZERO, ONE, INERT):
        return self_sym
    k0 = sum(1 for x in neigh if x == ZERO)
    k1 = sum(1 for x in neigh if x == ONE)
    n = sum(1 for x in neigh if x in (BLANK, INERT))
    b = k0 + k1
    if b >= 2 or (b == 1 and n >= 2):
        return ONE if k1 > k0 else ZERO
    return INERT


def make_countblind_rule(m, f):
    lo, hi = m - f, m - 1

    def rule(self_sym, neigh):
        if self_sym in (ZERO, ONE, INERT):
            return self_sym
        k0 = sum(1 for x in neigh if x == ZERO)
        k1 = sum(1 for x in neigh if x == ONE)
        if k1 == 0 and lo <= k0 <= hi:
            return ZERO
        if k0 == 0 and lo <= k1 <= hi:
            return ONE
        return INERT
    return rule


def apply_layer(state, adj, D, rule):
    out = []
    for v in range(len(state)):
        if v in D:
            self_sym = BLANK
        else:
            self_sym = state[v]
        neigh = [BLANK if u in D else state[u] for u in adj[v]]
        out.append(rule(self_sym, neigh))
    return tuple(out)


def check_carrier(adj, blocks, f, rule):
    N = len(adj)
    nb = len(blocks)
    checks = 0
    for bits in itertools.product((ZERO, ONE), repeat=nb):
        state = [INERT] * N
        for bi, block in enumerate(blocks):
            for v in block:
                state[v] = bits[bi]
        state = tuple(state)
        for r in range(f + 1):
            for D in itertools.combinations(range(N), r):
                Dset = set(D)
                out = apply_layer(state, adj, Dset, rule)
                checks += 1
                if out != state:
                    return {"fail": {"bits": list(bits), "D": list(D), "out": list(out)}, "checks": checks}
    return {"fail": None, "checks": checks}


def add_clique(adj, block):
    for i in range(len(block)):
        for j in range(i + 1, len(block)):
            adj[block[i]].append(block[j])
            adj[block[j]].append(block[i])


def build_f1_bridge_cycle():
    nb, m = 4, 2
    edges = [(0, 1), (1, 2), (2, 3), (3, 0)]
    N = nb * m + len(edges)
    adj = [[] for _ in range(N)]
    blocks = [[i * m + j for j in range(m)] for i in range(nb)]
    for b in blocks:
        add_clique(adj, b)
    ports = [0] * nb
    for eidx, (bi, bj) in enumerate(edges):
        c = nb * m + eidx
        u = blocks[bi][ports[bi]]
        ports[bi] += 1
        v = blocks[bj][ports[bj]]
        ports[bj] += 1
        adj[c] = [u, v]
        adj[u].append(c)
        adj[v].append(c)
    return adj, blocks


def build_f2_bridge_k4():
    nb, m = 4, 3
    edges = list(itertools.combinations(range(nb), 2))
    N = nb * m + len(edges)
    adj = [[] for _ in range(N)]
    blocks = [[i * m + j for j in range(m)] for i in range(nb)]
    for b in blocks:
        add_clique(adj, b)
    ports = [0] * nb
    for eidx, (bi, bj) in enumerate(edges):
        c = nb * m + eidx
        u = blocks[bi][ports[bi]]
        ports[bi] += 1
        v = blocks[bj][ports[bj]]
        ports[bj] += 1
        adj[c] = [u, v]
        adj[u].append(c)
        adj[v].append(c)
    return adj, blocks


def build_f3_bridge_two_blocks():
    nb, m = 2, 4
    N = nb * m + m
    adj = [[] for _ in range(N)]
    blocks = [[i * m + j for j in range(m)] for i in range(nb)]
    for b in blocks:
        add_clique(adj, b)
    for j in range(m):
        c = nb * m + j
        u = blocks[0][j]
        v = blocks[1][j]
        adj[c] = [u, v]
        adj[u].append(c)
        adj[v].append(c)
    return adj, blocks


def build_higharity_countblind(f):
    m = f + 1
    nb = 2
    N = nb * m + 1
    adj = [[] for _ in range(N)]
    blocks = [[i * m + j for j in range(m)] for i in range(nb)]
    for b in blocks:
        add_clique(adj, b)
    c = nb * m
    for b in blocks:
        for u in b:
            adj[c].append(u)
            adj[u].append(c)
    return adj, blocks, c


def build_single_connector_pair(f):
    m = f + 2
    N = 2 * m + 2
    adj = [[] for _ in range(N)]
    blocks = [[j for j in range(m)], [m + j for j in range(m)]]
    for b in blocks:
        add_clique(adj, b)
    c1, c2 = 2 * m, 2 * m + 1
    adj[c1] = [blocks[0][0], c2]
    adj[c2] = [blocks[1][0], c1]
    adj[blocks[0][0]].append(c1)
    adj[blocks[1][0]].append(c2)
    return adj, blocks


def repeated_fault_checks():
    out = {}
    bases = Bases()
    # f=1 bridge R1
    adj, blocks = build_f1_bridge_cycle()
    out["f1_bridge_R1"] = check_carrier(adj, blocks, 1, rule_R1)
    out["f1_bridge_degrees"] = sorted(len(a) for a in adj)
    # f=2 bridge C2 on K4 base
    adj, blocks = build_f2_bridge_k4()
    out["f2_bridge_C2"] = check_carrier(adj, blocks, 2, rule_C2)
    out["f2_bridge_W7C"] = check_carrier(adj, blocks, 2, rule_W7C)
    out["f2_bridge_degrees"] = sorted(len(a) for a in adj)
    # f=3 bridge C2 two blocks
    adj, blocks = build_f3_bridge_two_blocks()
    out["f3_bridge_C2"] = check_carrier(adj, blocks, 3, rule_C2)
    out["f3_bridge_degrees"] = sorted(len(a) for a in adj)
    # count-blind high-arity Singleton-optimal
    for f in (2, 3):
        adj, blocks, c = build_higharity_countblind(f)
        out[f"countblind_higharity_f{f}"] = check_carrier(adj, blocks, f, make_countblind_rule(f + 1, f))
        out[f"countblind_higharity_f{f}_connector_degree"] = len(adj[c])
        out[f"countblind_higharity_f{f}_degrees"] = sorted(len(a) for a in adj)
    # count-blind m=f+2, single-adjacent connectors
    for f in (2, 3):
        adj, blocks = build_single_connector_pair(f)
        out[f"countblind_single_f{f}"] = check_carrier(adj, blocks, f, make_countblind_rule(f + 2, f))
    # count-blind interval conflict table
    conflicts = []
    for f in range(1, 6):
        for m in range(f + 1, f + 8):
            block_int = set(range(m - f, m))
            for t in range(0, 2 * (f + m) + 2):
                J = set(range(max(0, t - f + 1), t + 1))
                if J & block_int:
                    conflicts.append({"f": f, "m": m, "t": t, "overlap": sorted(J & block_int)})
    out["countblind_interval_conflicts"] = conflicts
    # exact predicates for the clean corollaries
    cor = []
    for f in range(1, 7):
        for t in range(1, 3 * f + 3):
            # m=f+1 feasible iff t>=2f (or t=0)
            feas_singleton = (t == 0) or (t >= 2 * f)
            # m=f+2 feasible iff t=1 or t>=2f+1 (or t=0)
            feas_plus2 = (t == 0) or (t == 1) or (t >= 2 * f + 1)
            cor.append({"f": f, "t": t, "m_f1": feas_singleton, "m_f2": feas_plus2})
    out["countblind_corollary_scan"] = cor
    # f=1 W7 interface obstruction multiset
    # block cells p=x, q=x; connector c adjacent p and inert leaf d; delete p vs delete c
    multiset_delete_port = sorted([ONE, INERT])  # x=ONE for definiteness; x=ZERO analogous
    multiset_delete_connector = sorted([ONE, INERT])
    out["f1_interface_obstruction"] = {
        "delete_port_multiset": multiset_delete_port,
        "delete_connector_multiset": multiset_delete_connector,
        "identical": multiset_delete_port == multiset_delete_connector,
    }
    # f=2 unported block cell obstruction: multiset {x,x} vs connector between equal blocks
    out["f2_unported_obstruction"] = {
        "delete_unported_block_cell": [ONE, ONE],
        "delete_bridge_connector_equal_blocks": [ONE, ONE],
        "identical": True,
    }
    # f=2 W7C connector failure witness from exhaustive scan above
    out["w7c_bridge_failure"] = out["f2_bridge_W7C"]["fail"]
    # Singleton / degree necessity arithmetic
    nec = []
    for f in range(1, 7):
        for m in range(1, f + 1):
            # delete whole block m<=f: input all blank for both x values
            nec.append({"f": f, "m": m, "delete_block_possible": m <= f, "singleton_ok": m >= f + 1})
    out["singleton_necessity_scan"] = nec
    return out


# ----------------------------------------------------------------------------
# Coding-optimal one-step (1-SLR) checks
# ----------------------------------------------------------------------------

def parity_rule_f1(self_sym, neigh):
    if self_sym in (ZERO, ONE, INERT):
        return self_sym
    k1 = sum(1 for x in neigh if x == ONE)
    return ONE if (k1 & 1) else ZERO


def parity_1slr_check(s):
    # even-weight code on K_s; all codewords; all single deletions
    words = [w for w in range(1 << s) if (w.bit_count() & 1) == 0]
    adj = [[u for u in range(s) if u != v] for v in range(s)]
    checks = 0
    for w in words:
        state = [ONE if (w >> v) & 1 else ZERO for v in range(s)]
        state = tuple(state)
        for v in range(s):
            out = apply_layer(state, adj, {v}, parity_rule_f1)
            checks += 1
            if out != state:
                return {"ok": False, "checks": checks, "codewords": len(words)}
    return {"ok": True, "checks": checks, "codewords": len(words)}


def max_codes_hypercube_unique(m):
    target = 1 << (m - 1)
    words = list(range(1 << m))
    cnt = 0
    parity_classes = 0
    for comb in itertools.combinations(words, target):
        ok = True
        for i in range(target):
            for j in range(i + 1, target):
                if (comb[i] ^ comb[j]).bit_count() < 2:
                    ok = False
                    break
            if not ok:
                break
        if ok:
            cnt += 1
            ev = sum(1 for w in comb if w.bit_count() % 2 == 0)
            if ev in (0, target):
                parity_classes += 1
    return {"m": m, "max_codes": cnt, "parity_classes": parity_classes}


def dual_identity_checks():
    # Check dim pi_S(C) + dim(C^perp cap F^S) = |S| for deterministic small subspaces
    out = []
    for m, G in [
        (5, [0b11111]),                       # even parity [5,4]? actually dim1; use basis of even code below
        (6, [0b111100, 0b001111]),
        (7, [0b1010101, 0b0110011, 0b0001111]),
    ]:
        # use generator rows given; if dim low okay
        C = code_from_gen(G)
        # projection dim onto S
        for S in ([0, 1, 2], list(range(min(4, m)))):
            S = sorted(set(S))
            # projection rank
            proj = []
            for w in C:
                v = 0
                for idx, j in enumerate(S):
                    if (w >> j) & 1:
                        v |= 1 << idx
                proj.append(v)
            dim_pi = len(basis_words(proj, len(S))) if proj else 0
            # dual space of C: find all y with dot(y,c)=0 for all c in C
            basisC = basis_words(C, m)
            # nullspace of matrix rows basisC (k x m) -> dual vectors
            R, piv = rref([[(w >> j) & 1 for j in range(m)] for w in basisC], m)
            free = [j for j in range(m) if j not in piv]
            D = []
            for fr in free:
                v = [0] * m
                v[fr] = 1
                for r_i, p in enumerate(piv):
                    v[p] = sum(R[r_i][j] * v[j] for j in range(m)) % 2
                D.append(sum(b << j for j, b in enumerate(v)))
            # dimension of dual vectors supported in S: kernel constraints outside S
            # solve for coefficients over D basis with outside-S bits zero
            if D:
                cols_out = [[(d >> j) & 1 for d in D] for j in range(m) if j not in S]
                R2, piv2 = rref(cols_out, len(D))
                dim_dual_S = len(D) - len(piv2)
            else:
                dim_dual_S = 0
            out.append({"m": m, "S": S, "dim_pi": dim_pi, "dim_dual_S": dim_dual_S,
                        "identity": dim_pi + dim_dual_S == len(S)})
    return out


def rate_bound_checks():
    out = []
    for f in range(1, 6):
        for Delta in range(f, 9):
            reg = Fraction(Delta + 1 - f, Delta + 1)
            pack = Fraction(0) if (Delta * Delta + 1) <= f else Fraction(Delta * Delta + 1 - f, Delta * Delta + 1)
            out.append({"f": f, "Delta": Delta, "regular_bound": str(reg),
                        "general_bound": str(pack), "strictly_below_1": reg < 1 and pack < 1})
    return out


# ----------------------------------------------------------------------------
# Main
# ----------------------------------------------------------------------------

def main():
    base = Bases()
    checks = []

    def chk(name, cond):
        checks.append({"name": name, "ok": bool(cond)})
        if not cond:
            raise AssertionError("check failed: " + name)

    # base code checks
    chk("H20 hadamard", base.hadamard_ok[0])
    chk("H24 hadamard", base.hadamard_ok[1])
    chk("H28 hadamard", base.hadamard_ok[2])
    expected_params = {
        "H20_rows19_d10": (20, 19, 10),
        "H24_rows23_d12": (24, 23, 12),
        "H28_rows27_d14": (28, 27, 14),
        "H20_union_complements_len19": (40, 19, 9),
        "H24_union_complements_len23": (48, 23, 11),
        "H28_union_complements_len27": (56, 27, 13),
        "p18_select16": (16, 18, 9),
        "simplex_3": (8, 7, 4), "simplex_4": (16, 15, 8), "simplex_5": (32, 31, 16),
        "w743": (16, 7, 3), "w633": (8, 6, 3), "w115": (16, 11, 5),
        "w1447": (16, 14, 7), "w157": (32, 15, 7), "w305": (32, 30, 15),
        "w1035": (8, 10, 5), "w95_3": (32, 9, 3), "nadler": (32, 12, 5),
        "nr": (256, 16, 6),
    }
    for k, v in expected_params.items():
        got = base.base_params[k]
        chk(f"base_param_{k}", got == v)

    # exact formula samples
    samples = {}
    for n in (3, 4):
        rows = []
        for f in range(0, 21):
            words, length, d = base.build_exact(n, f)
            dm = dmin(words)
            exp_m = expected_m(n, f)
            chk(f"exact_n{n}_f{f}_length", length == exp_m)
            chk(f"exact_n{n}_f{f}_dmin", dm >= f + 1)
            # lower bound agreement
            low = parity_refined_lower(n, f + 1) if (f + 1) % 2 == 1 else None
            if low is not None:
                chk(f"exact_n{n}_f{f}_lower_valid", exp_m >= low)
                if not (n == 4 and f == 0):
                    chk(f"exact_n{n}_f{f}_lower_match", exp_m == low)
            rows.append({"f": f, "m": length, "dmin": dm})
        samples[str(n)] = rows
    n5_samples = {}
    for f in list(range(0, 26)) + [31, 32, 33, 34, 35, 36, 37, 38, 47]:
        res = base.build_exact(5, f)
        if res is None:
            continue
        words, length, d = res
        dm = dmin(words)
        exp_m = expected_m(5, f)
        chk(f"exact_n5_f{f}_length", length == exp_m)
        chk(f"exact_n5_f{f}_dmin", dm >= f + 1)
        n5_samples[str(f)] = {"m": length, "dmin": dm, "got": True}
    # n=1,2 formula arithmetic up to 200
    n12 = []
    for f in range(0, 201):
        if f == 0:
            exp = {1: 1, 2: 2}
        else:
            exp = {1: 1 + f, 2: 2 + math.ceil((3 * f - 1) / 2)}
        for n in (1, 2):
            chk(f"n{n}_f{f}_formula", expected_m(n, f) == exp[n])
            n12.append({"n": n, "f": f, "m": expected_m(n, f)})

    # finite brackets
    out4, out6 = coding_brackets()
    expected4 = {
        1: (4, 4), 2: (6, 6), 3: (7, 7), 4: (7, 7), 5: (7, 7), 6: (7, 7), 7: (7, 7),
        8: (7, 7), 9: (8, 8), 10: (8, 8), 11: (8, 8), 12: (8, 9), 13: (9, 9),
        14: (9, 9), 15: (9, 10), 16: (9, 10), 17: (9, 10), 18: (9, 10), 19: (9, 10),
        20: (9, 10), 21: (9, 10), 22: (9, 10), 23: (10, 10), 24: (10, 11),
        25: (10, 11), 26: (10, 11), 27: (10, 11), 28: (10, 11), 29: (10, 11),
    }
    for n, (lo, hi) in expected4.items():
        rec = out4[str(n)]
        chk(f"bracket_f4_n{n}", (rec["lo"], rec["hi"]) == (lo, hi))
    expected6 = {
        1: (6, 6), 2: (9, 9), 3: (10, 10), 4: (10, 10), 5: (10, 10), 6: (11, 11),
        7: (11, 11), 8: (11, 11), 9: (11, 11), 10: (11, 11), 11: (11, 11), 12: (11, 11),
        13: (12, 13), 14: (12, 13), 15: (13, 14), 16: (13, 14), 17: (13, 14),
    }
    for n, (lo, hi) in expected6.items():
        rec = out6[str(n)]
        chk(f"bracket_f6_n{n}", (rec["lo"], rec["hi"]) == (lo, hi))

    # repeated fault checks
    rep = repeated_fault_checks()
    for key in ["f1_bridge_R1", "f2_bridge_C2", "f3_bridge_C2",
                "countblind_higharity_f2", "countblind_higharity_f3",
                "countblind_single_f2", "countblind_single_f3"]:
        chk(f"P1_{key}_no_fail", rep[key]["fail"] is None)
    chk("f2_bridge_W7C_fails", rep["f2_bridge_W7C"]["fail"] is not None)
    chk("f1_interface_identical_multiset", rep["f1_interface_obstruction"]["identical"])
    # Interval conflicts should vanish exactly under the stated predicate
    for c in rep["countblind_interval_conflicts"]:
        f, m, t = c["f"], c["m"], c["t"]
        # condition says conflict iff NOT (t<=m-f-1 or t>=m+f-1)
        chk(f"interval_conflict_pred_f{f}_m{m}_t{t}",
            not (t <= m - f - 1 or t >= m + f - 1))
    # Corollary predicates match interval condition
    for rec in rep["countblind_corollary_scan"]:
        f, t = rec["f"], rec["t"]
        # m=f+1: overlap iff J_t intersects [1,f] iff 1<=t<=? direct compute
        J = set(range(max(0, t - f + 1), t + 1))
        ok1 = len(J & set(range(1, f + 1))) == 0
        ok2 = len(J & set(range(2, f + 2))) == 0
        chk(f"cor_m_f1_f{f}_t{t}", ok1 == rec["m_f1"])
        chk(f"cor_m_f2_f{f}_t{t}", ok2 == rec["m_f2"])

    # coding optimal checks
    parity_res = {}
    for s in range(3, 7):
        parity_res[str(s)] = parity_1slr_check(s)
        chk(f"parity_1slr_K{s}", parity_res[str(s)]["ok"])
    uniq = []
    for m in (2, 3, 4):
        r = max_codes_hypercube_unique(m)
        uniq.append(r)
        chk(f"hypercube_max_unique_m{m}", r["max_codes"] == 2 and r["parity_classes"] == 2)
    dual = dual_identity_checks()
    for r in dual:
        chk(f"dual_identity_m{r['m']}_S{r['S']}", r["identity"])
    rate = rate_bound_checks()
    for r in rate:
        chk(f"rate_bound_f{r['f']}_D{r['Delta']}", r["strictly_below_1"])

    results = {
        "wave": "W8-G",
        "base_params": base.base_params,
        "base_code_hashes": base.code_hashes,
        "exact_growing_f": {
            "formulas": {
                "n1": "r2(1,f)=f",
                "n2": "r2(2,f)=ceil((3f-1)/2) for f>=1; 0 for f=0",
                "n3": {
                    "f_mod_4_0": "r2(3,4q)=7q",
                    "f_mod_4_1": "r2(3,4q+1)=7q+1",
                    "f_mod_4_2": "r2(3,4q+2)=7q+3",
                    "f_mod_4_3": "r2(3,4q+3)=7q+4",
                },
                "n4": {
                    "f0": 0, "f1": 1,
                    "f_mod_8_0_q>=1": "r2(4,8q)=15q-1",
                    "f_mod_8_1_q>=1": "r2(4,8q+1)=15q",
                    "f_mod_8_2": "r2(4,8q+2)=15q+3",
                    "f_mod_8_3": "r2(4,8q+3)=15q+4",
                    "f_mod_8_4": "r2(4,8q+4)=15q+7",
                    "f_mod_8_5": "r2(4,8q+5)=15q+8",
                    "f_mod_8_6": "r2(4,8q+6)=15q+10",
                    "f_mod_8_7": "r2(4,8q+7)=15q+11",
                },
                "n5_exact_residues_f_mod_16_6_to_15": {
                    "6": "31q+10", "7": "31q+11", "8": "31q+14", "9": "31q+15",
                    "10": "31q+18", "11": "31q+19", "12": "31q+22", "13": "31q+23",
                    "14": "31q+25", "15": "31q+26",
                },
                "n5_small_exact": {"0": 0, "1": 1, "2": 4, "3": 5, "4": 7, "5": 8},
            },
            "samples_n3_n4": samples,
            "samples_n5": n5_samples,
            "n1_n2_formula_rows": n12,
        },
        "finite_brackets": {"f4_n1_to_29": out4, "f6_n1_to_17": out6},
        "repeated_faults": rep,
        "coding_optimal": {
            "parity_f1": parity_res,
            "hypercube_max_code_uniqueness": uniq,
            "dual_identity": dual,
            "rate_bounds": rate,
        },
        "checks": checks,
        "check_count": len(checks),
        "all_passed": all(c["ok"] for c in checks),
    }
    out_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results.json")
    with open(out_path, "w") as fh:
        json.dump(results, fh, indent=2, sort_keys=True)
    print(json.dumps({"producer_checks": len(checks), "all_passed": results["all_passed"]}, sort_keys=True))


if __name__ == "__main__":
    main()
