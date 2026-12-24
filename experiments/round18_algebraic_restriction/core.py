"""Exact-arithmetic core for the Round-18 lane ``round18_algebraic_restriction``.

Owned paths: ``experiments/round18_algebraic_restriction/`` and
``tests/test_round18_algebraic_restriction.py``.  No floating point, no
randomness, no wall clock and no sibling-lane import enters this module.

Central arithmetic is exact over:

* ``Q`` (Python ``int`` / ``fractions.Fraction``),
* ``Q(i)`` represented as pairs ``(a, b) = a + b*i`` with ``i^2 = -1``,
* ``Q(zeta_3)`` represented as pairs ``(a, b) = a + b*zeta_3`` with
  ``zeta_3^2 = -1 - zeta_3``.

The lane studies matched-profile 4-party group-basis tensors

    T_{G,alpha} = sum_{a,b in G} alpha(a,b) |a, b, a*b, a*b>

(and the equivalent duplicated-inverse convention obtained by the party-3
permutation ``g -> g^{-1}``).  All bounded finite computations certify finite
facts only and carry declared caps.
"""

from __future__ import annotations

from fractions import Fraction
from itertools import product
from typing import Any, Dict, List, Sequence, Tuple


# ---------------------------------------------------------------------------
# Field helpers
# ---------------------------------------------------------------------------

ZERO_Q = Fraction(0)
ONE_Q = Fraction(1)
ZERO_P = (Fraction(0), Fraction(0))
ONE_P = (Fraction(1), Fraction(0))


def f_zero(field: str):
    if field == "Q":
        return Fraction(0)
    return (Fraction(0), Fraction(0))


def f_one(field: str):
    if field == "Q":
        return Fraction(1)
    return (Fraction(1), Fraction(0))


def f_from_int(n: int, field: str):
    if field == "Q":
        return Fraction(n)
    return (Fraction(n), Fraction(0))


def f_add(x, y, field: str):
    if field == "Q":
        return Fraction(x) + Fraction(y)
    return (x[0] + y[0], x[1] + y[1])


def f_sub(x, y, field: str):
    if field == "Q":
        return Fraction(x) - Fraction(y)
    return (x[0] - y[0], x[1] - y[1])


def f_neg(x, field: str):
    if field == "Q":
        return -Fraction(x)
    return (-x[0], -x[1])


def f_mul(x, y, field: str):
    if field == "Q":
        return Fraction(x) * Fraction(y)
    a, b = x[0], x[1]
    c, d = y[0], y[1]
    if field == "QZ3":
        # zeta_3^2 = -1 - zeta_3
        return (a * c - b * d, a * d + b * c - b * d)
    # QI: i^2 = -1
    return (a * c - b * d, a * d + b * c)


def f_conj(x, field: str):
    if field == "Q":
        return Fraction(x)
    a, b = x[0], x[1]
    if field == "QZ3":
        return (a - b, -b)
    return (a, -b)


def f_is_zero(x, field: str) -> bool:
    if field == "Q":
        return Fraction(x) == 0
    return x[0] == 0 and x[1] == 0


def f_inv(x, field: str):
    if field == "Q":
        return Fraction(1) / Fraction(x)
    a, b = x[0], x[1]
    if field == "QZ3":
        nrm = a * a - a * b + b * b
        return ((a - b) / nrm, (-b) / nrm)
    nrm = a * a + b * b
    return (a / nrm, (-b) / nrm)


def f_div(x, y, field: str):
    return f_mul(x, f_inv(y, field), field)


def frac_str(x) -> str:
    x = Fraction(x)
    if x.denominator == 1:
        return str(x.numerator)
    return "%d/%d" % (x.numerator, x.denominator)


def field_str(x, field: str) -> str:
    if field == "Q":
        return frac_str(x)
    a, b = x
    if b == 0:
        return frac_str(a)
    tag = "zeta3" if field == "QZ3" else "i"
    return "%s+%s*%s" % (frac_str(a), frac_str(b), tag)


def f_real_fraction(x, field: str):
    if field == "Q":
        return Fraction(x)
    if x[1] != 0:
        return None
    return Fraction(x[0])


# ---------------------------------------------------------------------------
# Exact linear algebra over Q, QI, QZ3
# ---------------------------------------------------------------------------

def mat_rank(M, field: str) -> int:
    if not M:
        return 0
    A = [[x for x in row] for row in M]
    n = len(A)
    m = len(A[0])
    r = 0
    for c in range(m):
        piv = None
        for i in range(r, n):
            if not f_is_zero(A[i][c], field):
                piv = i
                break
        if piv is None:
            continue
        if piv != r:
            A[r], A[piv] = A[piv], A[r]
        inv = f_inv(A[r][c], field)
        A[r] = [f_mul(x, inv, field) for x in A[r]]
        for i in range(n):
            if i != r and not f_is_zero(A[i][c], field):
                fac = A[i][c]
                A[i] = [f_sub(a, f_mul(fac, b, field), field)
                        for a, b in zip(A[i], A[r])]
        r += 1
        if r == n:
            break
    return r


def mat_det(M, field: str):
    n = len(M)
    if n == 0:
        return f_one(field)
    A = [[x for x in row] for row in M]
    det = f_one(field)
    for c in range(n):
        piv = None
        for r in range(c, n):
            if not f_is_zero(A[r][c], field):
                piv = r
                break
        if piv is None:
            return f_zero(field)
        if piv != c:
            A[c], A[piv] = A[piv], A[c]
            det = f_neg(det, field)
        det = f_mul(det, A[c][c], field)
        inv = f_inv(A[c][c], field)
        for r in range(c + 1, n):
            if not f_is_zero(A[r][c], field):
                fac = f_mul(A[r][c], inv, field)
                for j in range(c, n):
                    A[r][j] = f_sub(A[r][j], f_mul(fac, A[c][j], field), field)
    return det


def mat_mul(A, B, field: str):
    n = len(A)
    k = len(B)
    m = len(B[0]) if B else 0
    C = [[f_zero(field) for _ in range(m)] for _ in range(n)]
    for i in range(n):
        for t in range(k):
            a = A[i][t]
            if f_is_zero(a, field):
                continue
            Bt = B[t]
            for j in range(m):
                if not f_is_zero(Bt[j], field):
                    C[i][j] = f_add(C[i][j], f_mul(a, Bt[j], field), field)
    return C


def mat_add(A, B, field: str):
    return [[f_add(A[i][j], B[i][j], field) for j in range(len(A[0]))]
            for i in range(len(A))]


def mat_scale(A, s, field: str):
    return [[f_mul(A[i][j], s, field) for j in range(len(A[0]))]
            for i in range(len(A))]


def mat_identity(n: int, field: str):
    return [[f_one(field) if i == j else f_zero(field) for j in range(n)]
            for i in range(n)]


def mat_pow(A, e: int, field: str):
    n = len(A)
    R = mat_identity(n, field)
    B = [[x for x in row] for row in A]
    k = e
    while k > 0:
        if k & 1:
            R = mat_mul(R, B, field)
        B = mat_mul(B, B, field)
        k >>= 1
    return R


def mat_trace(A, field: str):
    s = f_zero(field)
    for i in range(len(A)):
        s = f_add(s, A[i][i], field)
    return s


def mat_kron(A, B, field: str):
    n = len(A)
    m = len(B)
    out = []
    for i in range(n * m):
        row = []
        for j in range(n * m):
            row.append(f_mul(A[i // m][j // m], B[i % m][j % m], field))
        out.append(row)
    return out


# ---------------------------------------------------------------------------
# Group models and cocycles
# ---------------------------------------------------------------------------

def add_c4(a: int, b: int) -> int:
    return (a + b) % 4


def neg_c4(a: int) -> int:
    return (-a) % 4


def add_f2(a: int, b: int) -> int:
    return a ^ b


def z3_elt(x: int) -> Tuple[int, int]:
    return (x % 3, x // 3)


def z3_enc(a0: int, a1: int) -> int:
    return (a0 % 3) + 3 * (a1 % 3)


def add_z3_2(a: int, b: int) -> int:
    x = z3_elt(a)
    y = z3_elt(b)
    return z3_enc((x[0] + y[0]) % 3, (x[1] + y[1]) % 3)


def neg_z3_2(a: int) -> int:
    x = z3_elt(a)
    return z3_enc((-x[0]) % 3, (-x[1]) % 3)


def z3_pow(k: int):
    k %= 3
    if k == 0:
        return (Fraction(1), Fraction(0))
    if k == 1:
        return (Fraction(0), Fraction(1))
    return (Fraction(-1), Fraction(-1))


def qi_pow(k: int):
    k %= 4
    if k == 0:
        return (Fraction(1), Fraction(0))
    if k == 1:
        return (Fraction(0), Fraction(1))
    if k == 2:
        return (Fraction(-1), Fraction(0))
    return (Fraction(0), Fraction(-1))


def mul_d4(i: int, j: int) -> int:
    """D_4 order 8: i = k + 4*e = r^k s^e, s r s = r^{-1}."""
    e1, k1 = divmod(i, 4)
    e2, k2 = divmod(j, 4)
    k = (k1 + (k2 if e1 == 0 else -k2)) % 4
    e = e1 ^ e2
    return k + 4 * e


def mul_q8(i: int, j: int) -> int:
    """Q_8 order 8: 0..3 = +1,+i,+j,+k; 4..7 = negatives."""
    s1 = 1 if i < 4 else -1
    a = i % 4
    s2 = 1 if j < 4 else -1
    b = j % 4
    table = [
        [(1, 0), (1, 1), (1, 2), (1, 3)],
        [(1, 1), (-1, 0), (1, 3), (-1, 2)],
        [(1, 2), (-1, 3), (-1, 0), (1, 1)],
        [(1, 3), (1, 2), (-1, 1), (-1, 0)],
    ]
    sg = s1 * s2 * table[a][b][0]
    idx = table[a][b][1]
    return idx if sg == 1 else idx + 4


def alpha_f2_factory(r: int, k: int):
    def alpha(a: int, b: int):
        s = 0
        for j in range(k):
            s += ((a >> (2 * j)) & 1) * ((b >> (2 * j + 1)) & 1)
        return Fraction(-1 if s % 2 else 1)
    return alpha


def alpha_z3_factory(nondeg: bool):
    def alpha(a: int, b: int):
        if not nondeg:
            return (Fraction(1), Fraction(0))
        q = (z3_elt(a)[0] * z3_elt(b)[1]) % 3
        return z3_pow(q)
    return alpha


def make_records() -> List[Dict[str, Any]]:
    """Return the 12 declared group/cocycle records with exact data.

    Every record carries ``order`` d, ``field`` (tensor/Gram field),
    ``abelian`` flag, a binary operation ``mul`` (addition for abelian groups),
    ``inv`` function, ``alpha(a,b)`` and declared algebra metadata.
    """
    recs: List[Dict[str, Any]] = []

    def add_abelian(key, group, d, field, mul, inv, alpha, algebra,
                    block_sizes, d_alg, radical_size, note):
        recs.append({
            "key": key, "group": group, "order": d, "field": field,
            "abelian": True, "mul": mul, "inv": inv, "alpha": alpha,
            "algebra": algebra, "block_sizes": block_sizes,
            "d_alg": d_alg, "radical_size": radical_size, "note": note,
        })

    add_abelian("T_C4_trivial", "C4", 4, "Q", add_c4, neg_c4,
                lambda a, b: Fraction(1), "C^4", [1, 1, 1, 1], 1, 4,
                "cyclic order 4 trivial cocycle")
    add_abelian("T_F2_2_trivial", "F_2^2", 4, "Q", add_f2, add_f2,
                alpha_f2_factory(2, 0), "C^4", [1, 1, 1, 1], 1, 4,
                "elementary abelian order 4 trivial cocycle")
    add_abelian("T_F2_2_pauli", "F_2^2", 4, "Q", add_f2, add_f2,
                alpha_f2_factory(2, 1), "M_2(C)", [2], 2, 1,
                "order-4 Pauli cocycle q=a_0 b_1")
    add_abelian("T_F2_3_trivial", "F_2^3", 8, "Q", add_f2, add_f2,
                alpha_f2_factory(3, 0), "C^8", [1] * 8, 1, 8,
                "elementary abelian order 8 trivial cocycle")
    add_abelian("T_F2_3_k1", "F_2^3", 8, "Q", add_f2, add_f2,
                alpha_f2_factory(3, 1), "M_2(C)^{oplus 2}", [2, 2], 2, 2,
                "F_2^3 k=1 bilinear cocycle q=a_0 b_1")
    add_abelian("T_F2_4_trivial", "F_2^4", 16, "Q", add_f2, add_f2,
                alpha_f2_factory(4, 0), "C^16", [1] * 16, 1, 16,
                "elementary abelian order 16 trivial cocycle")
    add_abelian("T_F2_4_k1", "F_2^4", 16, "Q", add_f2, add_f2,
                alpha_f2_factory(4, 1), "M_2(C)^{oplus 4}", [2, 2, 2, 2], 2, 4,
                "F_2^4 k=1 bilinear cocycle q=a_0 b_1")
    add_abelian("T_F2_4_k2", "F_2^4", 16, "Q", add_f2, add_f2,
                alpha_f2_factory(4, 2), "M_4(C)", [4], 4, 1,
                "F_2^4 k=2 nondegenerate cocycle q=a_0 b_1+a_2 b_3")
    add_abelian("T_Z3_2_trivial", "Z_3^2", 9, "QZ3", add_z3_2, neg_z3_2,
                alpha_z3_factory(False), "C^9", [1] * 9, 1, 9,
                "Z_3^2 trivial cocycle over Q(zeta_3)")
    add_abelian("T_Z3_2_nondeg", "Z_3^2", 9, "QZ3", add_z3_2, neg_z3_2,
                alpha_z3_factory(True), "M_3(C)", [3], 3, 1,
                "Z_3^2 nondegenerate cocycle q=a_0 b_1 mod 3 over Q(zeta_3)")

    # nonabelian trivial-cocycle records
    recs.append({
        "key": "T_D4_trivial", "group": "D_4", "order": 8, "field": "Q",
        "abelian": False, "mul": mul_d4, "inv": None,
        "alpha": lambda a, b: Fraction(1), "algebra": "C^4 + M_2(C)",
        "block_sizes": [1, 1, 1, 1, 2], "d_alg": None, "radical_size": None,
        "note": "dihedral order 8 trivial cocycle",
    })
    recs.append({
        "key": "T_Q8_trivial", "group": "Q_8", "order": 8, "field": "Q",
        "abelian": False, "mul": mul_q8, "inv": None,
        "alpha": lambda a, b: Fraction(1), "algebra": "C^4 + M_2(C)",
        "block_sizes": [1, 1, 1, 1, 2], "d_alg": None, "radical_size": None,
        "note": "quaternion order 8 trivial cocycle",
    })
    return recs


RECORDS = make_records()
RECORD_BY_KEY = {r["key"]: r for r in RECORDS}


def record_identity(rec: Dict[str, Any]) -> int:
    d = rec["order"]
    mul = rec["mul"]
    for e in range(d):
        if all(mul(e, b) == b and mul(b, e) == b for b in range(d)):
            return e
    raise ValueError("no identity in record %s" % rec["key"])


def record_inverse_table(rec: Dict[str, Any]) -> List[int]:
    d = rec["order"]
    mul = rec["mul"]
    e = record_identity(rec)
    out = []
    for a in range(d):
        sol = [b for b in range(d) if mul(a, b) == e and mul(b, a) == e]
        if len(sol) != 1:
            raise ValueError("bad inverse in record %s" % rec["key"])
        out.append(sol[0])
    return out


def verify_group_and_cocycle(rec: Dict[str, Any]) -> Dict[str, Any]:
    d = rec["order"]
    field = rec["field"]
    mul = rec["mul"]
    alpha = rec["alpha"]
    e = record_identity(rec)
    assoc_bad = 0
    for a in range(d):
        for b in range(d):
            ab = mul(a, b)
            for c in range(d):
                if mul(ab, c) != mul(a, mul(b, c)):
                    assoc_bad += 1
    invs = record_inverse_table(rec)
    inv_bad = sum(1 for a in range(d) if mul(a, invs[a]) != e or mul(invs[a], a) != e)
    cocycle_norm_bad = 0
    unit_bad = 0
    cocycle_bad = 0
    for a in range(d):
        for b in range(d):
            val = alpha(a, b)
            if f_is_zero(val, field) or f_mul(val, f_conj(val, field), field) != f_one(field):
                unit_bad += 1
            if a == e or b == e:
                if val != f_one(field):
                    cocycle_norm_bad += 1
            ab = mul(a, b)
            for c in range(d):
                lhs = f_mul(alpha(a, b), alpha(ab, c), field)
                rhs = f_mul(alpha(b, c), alpha(a, mul(b, c)), field)
                if lhs != rhs:
                    cocycle_bad += 1
    return {
        "key": rec["key"], "order": d, "abelian": rec["abelian"],
        "identity": e, "associativity_violations": assoc_bad,
        "inverse_violations": inv_bad, "cocycle_normalised_violations": cocycle_norm_bad,
        "cocycle_unit_modulus_violations": unit_bad, "cocycle_identity_violations": cocycle_bad,
        "ok": assoc_bad == 0 and inv_bad == 0 and cocycle_norm_bad == 0
        and unit_bad == 0 and cocycle_bad == 0,
    }


# ---------------------------------------------------------------------------
# Tensors, cut profiles, Gram flatness
# ---------------------------------------------------------------------------

def record_tensor(rec: Dict[str, Any]) -> Dict[Tuple[int, int, int, int], Any]:
    """Build T_{G,alpha} = sum alpha(a,b) |a,b,ab,ab>."""
    d = rec["order"]
    field = rec["field"]
    mul = rec["mul"]
    alpha = rec["alpha"]
    T = {}
    for a in range(d):
        for b in range(d):
            g = mul(a, b)
            T[(a, b, g, g)] = alpha(a, b)
    return T


def record_slice_matrices(rec: Dict[str, Any]):
    """Return list of d matrices M_c[a][b] = alpha(a,b) if a*b=c else 0."""
    d = rec["order"]
    field = rec["field"]
    mul = rec["mul"]
    alpha = rec["alpha"]
    mats = []
    for c in range(d):
        M = [[f_zero(field) for _ in range(d)] for _ in range(d)]
        for a in range(d):
            for b in range(d):
                if mul(a, b) == c:
                    M[a][b] = alpha(a, b)
        mats.append(M)
    return mats


class UnionFind:
    def __init__(self, items):
        self.parent = {x: x for x in items}

    def find(self, x):
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self.parent[rb] = ra


def cut_gram_blocks(rec: Dict[str, Any], mask: int):
    """Exact Gram block decomposition for a labelled cut ``mask``.

    The left side is the set of parties whose bit is set in ``mask`` (using
    the smaller side of the bipartition when both sides are comparable, so
    blocks stay small).  Returns exact block ranks, traces and flatness.
    """
    d = rec["order"]
    field = rec["field"]
    mask &= 15
    if mask == 0 or mask == 15:
        raise ValueError("trivial cut")
    # choose the side with fewer parties (pure-state complement reciprocity)
    def popcount(x):
        return bin(x).count("1")
    side = mask
    if popcount(mask) > 2:
        side = 15 ^ mask
    A = [i for i in range(4) if (side >> i) & 1]
    B = [i for i in range(4) if not ((side >> i) & 1)]
    T = record_tensor(rec)
    # right-key -> list of (left_key, coeff)
    fibers = {}
    for key, val in T.items():
        lk = tuple(key[i] for i in A)
        rk = tuple(key[i] for i in B)
        fibers.setdefault(rk, []).append((lk, val))
    left_keys = set()
    for lst in fibers.values():
        for lk, _ in lst:
            left_keys.add(lk)
    uf = UnionFind(sorted(left_keys))
    for lst in fibers.values():
        lks = [lk for lk, _ in lst]
        for i in range(1, len(lks)):
            uf.union(lks[0], lks[i])
    comps = {}
    for lk in sorted(left_keys):
        comps.setdefault(uf.find(lk), []).append(lk)
    total_trace = f_zero(field)
    blocks = []
    # accumulate block matrices
    comp_index = {}
    for root, lks in comps.items():
        comp_index[root] = {lk: i for i, lk in enumerate(lks)}
    for root, lks in sorted(comps.items()):
        # choose deterministic root ordering by sorted keys
        idx = {lk: i for i, lk in enumerate(lks)}
        K = [[f_zero(field) for _ in range(len(lks))] for _ in range(len(lks))]
        for rk, lst in fibers.items():
            if not lst:
                continue
            root0 = uf.find(lst[0][0])
            if root0 != root:
                continue
            for lk, v in lst:
                i = idx[lk]
                for lk2, v2 in lst:
                    j = idx[lk2]
                    K[i][j] = f_add(K[i][j], f_mul(v, f_conj(v2, field), field), field)
        rk_rank = mat_rank(K, field)
        tr = mat_trace(K, field)
        total_trace = f_add(total_trace, tr, field)
        flat = True
        eigen = None
        if rk_rank > 0:
            eigen = f_div(tr, f_from_int(rk_rank, field), field)
            K2 = mat_mul(K, K, field)
            for i in range(len(lks)):
                for j in range(len(lks)):
                    want = f_mul(eigen, K[i][j], field)
                    if K2[i][j] != want:
                        flat = False
        blocks.append({
            "size": len(lks), "rank": rk_rank,
            "trace": field_str(tr, field),
            "eigenvalue_unnormalized": None if eigen is None else field_str(eigen, field),
            "flat": flat,
        })
    total_rank = sum(b["rank"] for b in blocks)
    norm2 = f_from_int(d * d, field)
    global_flat = True
    for b in blocks:
        if b["rank"] == 0:
            continue
        # eigenvalue must equal norm2 / total_rank
        eig = b["eigenvalue_unnormalized"]
        want = field_str(f_div(norm2, f_from_int(total_rank, field), field), field)
        if (not b["flat"]) or eig != want:
            global_flat = False
    return {
        "mask": mask, "side_mask": side, "side_parties": A,
        "total_rank": total_rank, "total_trace": field_str(total_trace, field),
        "norm2": field_str(norm2, field), "blocks": blocks,
        "all_blocks_flat": all(b["flat"] for b in blocks),
        "global_flat": global_flat,
    }


def full_profile_report(rec: Dict[str, Any]) -> Dict[str, Any]:
    d = rec["order"]
    per_cut = {}
    for mask in range(1, 15):
        per_cut[str(mask)] = cut_gram_blocks(rec, mask)
    canonical_masks = [1, 3, 5, 7, 9, 11, 13]
    canonical_ranks = [per_cut[str(m)]["total_rank"] for m in canonical_masks]
    expected = [d, d, d * d, d, d * d, d, d]
    # complement reciprocity check (pure tensor: complementary cuts share spectra)
    comp_ok = True
    for mask in range(1, 15):
        a = per_cut[str(mask)]
        b = per_cut[str(15 ^ mask)]
        if a["total_rank"] != b["total_rank"] or a["global_flat"] != b["global_flat"]:
            comp_ok = False
            break
    singleton_masks = [1, 2, 4, 8]
    balanced = True
    concise = True
    for sm in singleton_masks:
        c = per_cut[str(sm)]
        if c["total_rank"] != d:
            concise = False
        if not c["global_flat"] or c["total_rank"] != d:
            balanced = False
    connected = all(per_cut[str(m)]["total_rank"] > 1 for m in range(1, 15))
    return {
        "key": rec["key"], "order": d, "field": rec["field"],
        "canonical_masks": canonical_masks,
        "canonical_ranks": canonical_ranks,
        "expected_canonical_ranks": expected,
        "canonical_ranks_match_formula": canonical_ranks == expected,
        "all_cuts_flat": all(per_cut[str(m)]["global_flat"] for m in range(1, 15)),
        "complement_reciprocity_consistent": comp_ok,
        "balanced": balanced, "concise": concise, "connected": connected,
        "cuts": per_cut,
    }


# ---------------------------------------------------------------------------
# Partial transpose invariants
# ---------------------------------------------------------------------------

def pt_matrix_direct_from_tensor(T, d: int, field: str):
    """Unnormalised partial transpose on party 1 of rho_{01}."""
    N = d * d
    M = [[f_zero(field) for _ in range(N)] for _ in range(N)]
    items = list(T.items())
    for k1, v1 in items:
        a, b, c, dd = k1
        for k2, v2 in items:
            a2, b2, c2, d2 = k2
            if c == c2 and dd == d2:
                i = a * d + b2
                j = a2 * d + b
                M[i][j] = f_add(M[i][j], f_mul(v1, f_conj(v2, field), field), field)
    return M


def pt_rank_direct(rec: Dict[str, Any]) -> int:
    T = record_tensor(rec)
    M = pt_matrix_direct_from_tensor(T, rec["order"], rec["field"])
    return mat_rank(M, rec["field"])


def pt_rank_abelian_block(rec: Dict[str, Any]) -> Dict[str, Any]:
    """Exact abelian block formula: d blocks indexed by r=b-a in G."""
    d = rec["order"]
    field = rec["field"]
    mul = rec["mul"]
    alpha = rec["alpha"]
    invs = record_inverse_table(rec)
    total = 0
    block_ranks = []
    for r in range(d):
        # r = b - a; use a' - r? additive notation: entry block r:
        # P_r[a][a'] = alpha(a, a'+r) conj(alpha(a', a+r))
        # where b = a+r, b' = a'+r.
        M = [[f_zero(field) for _ in range(d)] for _ in range(d)]
        for a in range(d):
            b = mul(a, r)  # a + r
            for ap in range(d):
                bp = mul(ap, r)  # a' + r
                lhs = alpha(a, bp)
                rhs = f_conj(alpha(ap, b), field)
                M[a][ap] = f_mul(lhs, rhs, field)
        block_ranks.append(mat_rank(M, field))
        total += block_ranks[-1]
    return {"pt_rank": total, "block_ranks": block_ranks}


def pt_charpoly_rational(M, field: str = "Q"):
    """Faddeev-LeVerrier characteristic polynomial (descending coefficients)."""
    n = len(M)
    B = mat_identity(n, field)
    coeffs = [f_one(field)]
    for k in range(1, n + 1):
        AB = mat_mul(M, B, field)
        ck = f_neg(f_div(mat_trace(AB, field), f_from_int(k, field), field), field)
        coeffs.append(ck)
        B = [[f_add(AB[i][j], ck if i == j else f_zero(field), field)
              for j in range(n)] for i in range(n)]
    return coeffs


def pt_cut_charpoly_rational(rec: Dict[str, Any], cut: Tuple[int, int]):
    """Partial transpose charpoly for a 2|2 cut of a d=4 rational record."""
    d = rec["order"]
    T = record_tensor(rec)
    A = list(cut)
    B = [i for i in range(4) if i not in A]
    items = list(T.items())
    byB = {}
    for k, v in items:
        Ak = (k[A[0]], k[A[1]])
        Bk = (k[B[0]], k[B[1]])
        byB.setdefault(Bk, []).append((Ak, v))
    N = d * d
    M = [[Fraction(0) for _ in range(N)] for _ in range(N)]
    for Bk, lst in byB.items():
        for (Ak, v1) in lst:
            x1, x2 = Ak
            for (Ak2, v2) in lst:
                y1, y2 = Ak2
                row = x1 * d + y2
                col = y1 * d + x2
                M[row][col] += Fraction(v1) * Fraction(v2)
    cp = pt_charpoly_rational(M, "Q")
    return [frac_str(c) for c in cp]


def pt_trace_powers_direct(rec: Dict[str, Any], powers: Sequence[int]):
    T = record_tensor(rec)
    M = pt_matrix_direct_from_tensor(T, rec["order"], rec["field"])
    out = {}
    P = mat_identity(len(M), rec["field"])
    for p in range(1, max(powers) + 1):
        P = mat_mul(P, M, rec["field"])
        if p in powers:
            out[str(p)] = field_str(mat_trace(P, rec["field"]), rec["field"])
    return out


# ---------------------------------------------------------------------------
# Explicit irreducible block representations and determinant checks
# ---------------------------------------------------------------------------

X2 = [[Fraction(0), Fraction(1)], [Fraction(1), Fraction(0)]]
Z2 = [[Fraction(1), Fraction(0)], [Fraction(0), Fraction(-1)]]


def p2_pauli(a0: int, a1: int):
    """2x2 representation with P(a)P(b)=(-1)^{a0 b1} P(a+b)."""
    return mat_mul(mat_pow(Z2, a1, "Q"), mat_pow(X2, a0, "Q"), "Q")


def rep_f2_k_block(r: int, k: int, signs: Tuple[int, ...], g: int, field: str):
    if r == 2 and k == 1:
        return p2_pauli(g & 1, (g >> 1) & 1)
    if k == 1:
        P = p2_pauli(g & 1, (g >> 1) & 1)
        s = 1
        for idx, bit in enumerate(range(2, r)):
            if (g >> bit) & 1:
                s *= signs[idx]
        return [[Fraction(s) * x for x in row] for row in P]
    if r == 4 and k == 2:
        P1 = p2_pauli(g & 1, (g >> 1) & 1)
        P2 = p2_pauli((g >> 2) & 1, (g >> 3) & 1)
        return mat_kron(P1, P2, "Q")
    raise ValueError("no block rep for r=%d k=%d" % (r, k))


def d4_rep_2d(g: int):
    k = g % 4
    e = g // 4
    R = [[Fraction(0), Fraction(-1)], [Fraction(1), Fraction(0)]]
    S = [[Fraction(1), Fraction(0)], [Fraction(0), Fraction(-1)]]
    return mat_mul(mat_pow(R, k, "Q"), mat_pow(S, e, "Q"), "Q")


def q8_rep_2d(g: int):
    s = 1 if g < 4 else -1
    a = g % 4
    I = (Fraction(0), Fraction(1))
    Ri = [[I, (Fraction(0), Fraction(0))], [(Fraction(0), Fraction(0)),
          (Fraction(0), Fraction(-1))]]
    Rj = [[(Fraction(0), Fraction(0)), (Fraction(1), Fraction(0))],
          [(Fraction(-1), Fraction(0)), (Fraction(0), Fraction(0))]]
    Rk = mat_mul(Ri, Rj, "QI")
    base = [mat_identity(2, "QI"), Ri, Rj, Rk]
    return mat_scale(base[a], (Fraction(s), Fraction(0)), "QI")


def z3_clock_shift_rep(g: int):
    """3x3 rep over Q(zeta_3) with P(a)P(b)=zeta_3^{a0 b1}P(a+b)."""
    a0, a1 = z3_elt(g)
    one = (Fraction(1), Fraction(0))
    zero = (Fraction(0), Fraction(0))
    Z = [[zero for _ in range(3)] for _ in range(3)]
    for j in range(3):
        Z[j][j] = z3_pow(j)
    X1 = [[zero for _ in range(3)] for _ in range(3)]
    for j in range(3):
        X1[(j + 1) % 3][j] = one
    X = mat_pow(X1, 2, "QZ3")
    return mat_mul(mat_pow(Z, a1, "QZ3"), mat_pow(X, a0, "QZ3"), "QZ3")


def record_blocks(rec: Dict[str, Any]):
    """Return explicit irreducible/projective block data for det checks."""
    key = rec["key"]
    d = rec["order"]
    field = rec["field"]
    blocks = []
    if rec["abelian"] and rec["d_alg"] == 1:
        # all characters are 1-dimensional; enumerate dual group
        if key == "T_C4_trivial":
            for kk in range(4):
                def make_char(kk=kk):
                    def rep(g):
                        return [[qi_pow(kk * g)]]
                    return rep
                blocks.append({"field": "QI", "dim": 1, "rep": make_char()})
        elif key.startswith("T_F2_") and rec["algebra"].startswith("C^"):
            r = {4: 2, 8: 3, 16: 4}[d]
            for x in range(d):
                def make_char(x=x):
                    def rep(g):
                        s = -1 if (bin(x & g).count("1") % 2) else 1
                        return [[Fraction(s)]]
                    return rep
                blocks.append({"field": "Q", "dim": 1, "rep": make_char()})
        elif key == "T_Z3_2_trivial":
            for u0 in range(3):
                for u1 in range(3):
                    def make_char(u0=u0, u1=u1):
                        def rep(g):
                            gg = z3_elt(g)
                            return [[z3_pow((u0 * gg[0] + u1 * gg[1]) % 3)]]
                        return rep
                    blocks.append({"field": "QZ3", "dim": 1, "rep": make_char()})
        else:
            raise ValueError("unhandled trivial abelian record %s" % key)
        return blocks
    if key == "T_F2_2_pauli":
        blocks.append({"field": "Q", "dim": 2,
                       "rep": lambda g: rep_f2_k_block(2, 1, (), g, "Q")})
        return blocks
    if key == "T_F2_3_k1":
        for signs in product([1, -1], repeat=1):
            def make_rep(signs=signs):
                return lambda g: rep_f2_k_block(3, 1, signs, g, "Q")
            blocks.append({"field": "Q", "dim": 2, "rep": make_rep()})
        return blocks
    if key == "T_F2_4_k1":
        for signs in product([1, -1], repeat=2):
            def make_rep(signs=signs):
                return lambda g: rep_f2_k_block(4, 1, signs, g, "Q")
            blocks.append({"field": "Q", "dim": 2, "rep": make_rep()})
        return blocks
    if key == "T_F2_4_k2":
        blocks.append({"field": "Q", "dim": 4,
                       "rep": lambda g: rep_f2_k_block(4, 2, (), g, "Q")})
        return blocks
    if key == "T_Z3_2_nondeg":
        # conjugate of the alpha-representation realizes alpha^{-1},
        # matching the shifted slice determinant formula.
        def conj_rep(g):
            R = z3_clock_shift_rep(g)
            return [[f_conj(x, "QZ3") for x in row] for row in R]
        blocks.append({"field": "QZ3", "dim": 3, "rep": conj_rep})
        return blocks
    if key in ("T_D4_trivial", "T_Q8_trivial"):
        # four 1-dimensional characters
        for a in (1, -1):
            for b in (1, -1):
                def make_char(a=a, b=b, key=key):
                    def rep(g):
                        if key == "T_D4_trivial":
                            kk = g % 4
                            e = g // 4
                            val = (a ** (kk % 2)) * (b ** e)
                        else:
                            aa = g % 4
                            if aa == 0:
                                val = 1
                            elif aa == 1:
                                val = a
                            elif aa == 2:
                                val = b
                            else:
                                val = a * b
                        return [[Fraction(val)]]
                    return rep
                blocks.append({"field": "Q", "dim": 1, "rep": make_char()})
        if key == "T_D4_trivial":
            blocks.append({"field": "Q", "dim": 2, "rep": d4_rep_2d})
        else:
            blocks.append({"field": "QI", "dim": 2, "rep": q8_rep_2d})
        return blocks
    raise ValueError("no blocks for record %s" % key)


def block_matrix_at(rep, g, field, dim):
    R = rep(g)
    return [[R[i][j] for j in range(len(R[0]))] for i in range(len(R))]


def block_pencil_det(block, lam, d):
    field = block["field"]
    dim = block["dim"]
    M = [[f_zero(field) for _ in range(dim)] for _ in range(dim)]
    rep = block["rep"]
    for g in range(d):
        R = rep(g)
        coeff = f_from_int(lam[g], field) if field == "Q" else (Fraction(lam[g]), Fraction(0))
        for i in range(dim):
            for j in range(dim):
                if not f_is_zero(R[i][j], field):
                    M[i][j] = f_add(M[i][j], f_mul(coeff, R[i][j], field), field)
    return mat_det(M, field)


def predicted_det_from_blocks(rec: Dict[str, Any], lam):
    d = rec["order"]
    blocks = record_blocks(rec)
    # common field for product
    has_qi = any(b["field"] == "QI" for b in blocks)
    has_z3 = any(b["field"] == "QZ3" for b in blocks)
    prod_field = "QI" if has_qi and not has_z3 else ("QZ3" if has_z3 else "Q")
    prod = f_one(prod_field)
    for b in blocks:
        det_b = block_pencil_det(b, lam, d)
        if prod_field == "Q" and b["field"] != "Q":
            if b["field"] == "QI":
                det_b = (det_b[0], det_b[1])
            else:
                det_b = (det_b[0], det_b[1])
        elif prod_field == "QI" and b["field"] == "Q":
            det_b = (det_b, Fraction(0))
        elif prod_field == "QZ3" and b["field"] == "Q":
            det_b = (det_b, Fraction(0))
        prod = f_mul(prod, mat_power_scalar(det_b, b["dim"], prod_field), prod_field)
    return prod, prod_field


def mat_power_scalar(x, e: int, field: str):
    out = f_one(field)
    for _ in range(e):
        out = f_mul(out, x, field)
    return out


def det_L_value(rec: Dict[str, Any], lam):
    d = rec["order"]
    field = rec["field"]
    mats = record_slice_matrices(rec)
    L = [[f_zero(field) for _ in range(d)] for _ in range(d)]
    for c in range(d):
        coeff = f_from_int(lam[c], field)
        Mc = mats[c]
        for i in range(d):
            for j in range(d):
                if not f_is_zero(Mc[i][j], field):
                    L[i][j] = f_add(L[i][j], f_mul(coeff, Mc[i][j], field), field)
    return mat_det(L, field)


def probe_vectors(d: int, count: int = 5):
    """Deterministic nonzero integer probe vectors of length d."""
    pool = []
    for t in range(24):
        v = tuple(((g * (t + 2) + 2 * t * t + 3) % 11) - 5 for g in range(d))
        if any(x != 0 for x in v):
            pool.append(v)
    return pool[:count] if len(pool) >= count else pool


def det_identity_probe_report(rec: Dict[str, Any], n_probe: int = 5):
    d = rec["order"]
    field = rec["field"]
    pool = probe_vectors(d, 24)
    used = []
    ratios = []
    zero_matches = 0
    for lam in pool:
        detL = det_L_value(rec, lam)
        pred, pf = predicted_det_from_blocks(rec, lam)
        # embed detL into prod_field
        if pf == "Q":
            dL = detL
        else:
            if field == "Q":
                dL = (Fraction(detL), Fraction(0))
            else:
                dL = detL
        if f_is_zero(pred, pf) and f_is_zero(dL, pf):
            zero_matches += 1
        elif f_is_zero(pred, pf) != f_is_zero(dL, pf):
            used.append({"probe_index": len(used), "consistent": False})
            return {"key": rec["key"], "consistent": False, "probes_used": used}
        else:
            ratio = f_div(dL, pred, pf)
            ratios.append(ratio)
            if len(ratios) == 1:
                first_ratio = ratio
            elif ratio != first_ratio:
                used.append({"probe_index": len(used), "consistent": False})
                return {"key": rec["key"], "consistent": False, "probes_used": used}
        used.append({"probe_index": len(used), "consistent": True})
        if len(ratios) >= n_probe:
            break
    if not ratios:
        return {"key": rec["key"], "consistent": False, "probes_used": used,
                "nonzero_probes": 0}
    return {
        "key": rec["key"], "consistent": True,
        "nonzero_probe_count": len(ratios),
        "zero_probe_matches": zero_matches,
        "constant_ratio": field_str(ratios[0], pf),
        "ratio_field": pf,
    }


# ---------------------------------------------------------------------------
# Character independence, quadratic-form irreducibility, determinant patterns
# ---------------------------------------------------------------------------

def linear_character_matrix(rec: Dict[str, Any]):
    blocks = [b for b in record_blocks(rec) if b["dim"] == 1]
    if not blocks:
        return [], "Q", 0
    field = blocks[0]["field"]
    M = []
    for b in blocks:
        row = []
        for g in range(rec["order"]):
            row.append(b["rep"](g)[0][0])
        M.append(row)
    return M, field, len(blocks)


def quadratic_block_report(rec: Dict[str, Any]):
    """For each 2-dimensional block compute the quadratic form det(rho(z))."""
    d = rec["order"]
    blocks = [b for b in record_blocks(rec) if b["dim"] == 2]
    out = []
    norms = []
    for bi, b in enumerate(blocks):
        field = b["field"]
        rep = b["rep"]
        def evalq(lam):
            M = [[f_zero(field) for _ in range(2)] for _ in range(2)]
            for g in range(d):
                R = rep(g)
                coeff = f_from_int(lam[g], field)
                for i in range(2):
                    for j in range(2):
                        if not f_is_zero(R[i][j], field):
                            M[i][j] = f_add(M[i][j], f_mul(coeff, R[i][j], field), field)
            return mat_det(M, field)
        diag = []
        for i in range(d):
            lam = [0] * d
            lam[i] = 1
            diag.append(evalq(lam))
        coeffs = {}
        for i in range(d):
            coeffs[(i, i)] = diag[i]
        for i in range(d):
            for j in range(i + 1, d):
                lam = [0] * d
                lam[i] = 1
                lam[j] = 1
                coeffs[(i, j)] = f_sub(f_sub(evalq(lam), diag[i], field), diag[j], field)
        # symmetric matrix rank (over the block field)
        S = [[f_zero(field) for _ in range(d)] for _ in range(d)]
        for (i, j), c in coeffs.items():
            if i == j:
                S[i][i] = c
            else:
                half = f_div(c, f_from_int(2, field), field)
                S[i][j] = half
                S[j][i] = half
        rk = mat_rank(S, field)
        # normalize coefficients for distinctness
        items = sorted(coeffs.items(), key=lambda kv: kv[0])
        pivot = None
        for _, val in items:
            if not f_is_zero(val, field):
                pivot = val
                break
        norm = tuple(sorted((k, field_str(f_div(val, pivot, field), field))
                            for k, val in items))
        norms.append(norm)
        out.append({"block_index": bi, "field": field, "symmetric_rank": rk,
                    "irreducible_over_C": rk >= 3,
                    "nonzero_quadratic": pivot is not None})
    distinct = len(set(norms)) == len(norms) if norms else False
    return {"key": rec["key"], "dim2_blocks": out,
            "pairwise_distinct_up_to_scalar": distinct,
            "all_irreducible": all(x["irreducible_over_C"] for x in out) if out else True}


def determinant_factor_pattern(rec: Dict[str, Any]) -> Dict[str, Any]:
    """Exact n=1 factor-multiplicity pattern from block structure."""
    key = rec["key"]
    d = rec["order"]
    blocks = record_blocks(rec)
    block_sizes = [b["dim"] for b in blocks]
    charM, char_field, nchar = linear_character_matrix(rec)
    char_indep = mat_rank(charM, char_field) == nchar if nchar else True
    # verify characters are pairwise non-proportional (follows if independent rows)
    quad = quadratic_block_report(rec)
    # perfect-power exponent guaranteed by block sizes (all equal for abelian twisted)
    if all(s == 1 for s in block_sizes):
        power_exp = 1
        squarefree = True
        max_mult_lb = 1
        det_is_square = False
        det_is_fourth = False
        det_is_cube = False
    else:
        squarefree = False
        if key in ("T_F2_2_pauli", "T_F2_3_k1", "T_F2_4_k1"):
            power_exp = 2
            det_is_square = True
            det_is_fourth = False
            det_is_cube = False
            max_mult_lb = 2
        elif key == "T_F2_4_k2":
            power_exp = 4
            det_is_square = True
            det_is_fourth = True
            det_is_cube = False
            max_mult_lb = 4
        elif key == "T_Z3_2_nondeg":
            power_exp = 3
            det_is_square = False
            det_is_fourth = False
            det_is_cube = True
            max_mult_lb = 3
        elif key in ("T_D4_trivial", "T_Q8_trivial"):
            power_exp = 1
            det_is_square = False
            det_is_fourth = False
            det_is_cube = False
            max_mult_lb = 2
        else:
            power_exp = 0
            det_is_square = False
            det_is_fourth = False
            det_is_cube = False
            max_mult_lb = 1
    # factor degree multiset at n=1 (only where certified)
    if key in ("T_C4_trivial", "T_F2_2_trivial", "T_F2_3_trivial",
               "T_F2_4_trivial", "T_Z3_2_trivial"):
        factor_pattern = {"distinct_linear_factors": d, "other_factors": []}
    elif key == "T_F2_2_pauli":
        factor_pattern = {"distinct_linear_factors": 0,
                          "other_factors": [{"degree": 2, "multiplicity": 2,
                                             "irreducible": quad["all_irreducible"]}]}
    elif key in ("T_F2_3_k1", "T_F2_4_k1"):
        n2 = len(blocks)
        factor_pattern = {"distinct_linear_factors": 0,
                          "other_factors": [{"degree": 2, "multiplicity": 2,
                                             "count": n2,
                                             "irreducible": quad["all_irreducible"],
                                             "distinct": quad["pairwise_distinct_up_to_scalar"]}]}
    elif key == "T_F2_4_k2":
        factor_pattern = {"distinct_linear_factors": 0,
                          "other_factors": [{"degree": 4, "multiplicity": 4,
                                             "count": 1,
                                             "note": "det(rho_4)^4; exact max exponent not claimed"}]}
    elif key == "T_Z3_2_nondeg":
        factor_pattern = {"distinct_linear_factors": 0,
                          "other_factors": [{"degree": 3, "multiplicity": 3,
                                             "count": 1,
                                             "note": "det(rho_gamma)^3; all factor multiplicities multiples of 3"}]}
    elif key in ("T_D4_trivial", "T_Q8_trivial"):
        factor_pattern = {"distinct_linear_factors": 4,
                          "other_factors": [{"degree": 2, "multiplicity": 2,
                                             "count": 1,
                                             "irreducible": quad["all_irreducible"]}]}
    else:
        factor_pattern = {}
    return {
        "key": key, "block_sizes": block_sizes,
        "number_of_blocks": len(blocks),
        "linear_character_rank": mat_rank(charM, char_field) if nchar else 0,
        "linear_character_independent": char_indep,
        "quadratic_blocks": quad,
        "squarefree_det": squarefree,
        "det_is_square": det_is_square,
        "det_is_fourth_power": det_is_fourth,
        "det_is_cube": det_is_cube,
        "guaranteed_power_exponent": power_exp,
        "max_factor_multiplicity_lower_bound": max_mult_lb,
        "factor_pattern_n1": factor_pattern,
    }


# ---------------------------------------------------------------------------
# Symbolic determinant polynomial identity for d=4 records
# ---------------------------------------------------------------------------

def poly_const(c, d):
    key = tuple([0] * d)
    return {key: Fraction(c)}


def poly_from_linear(coeffs):
    d = len(coeffs)
    out = {}
    for i, c in enumerate(coeffs):
        if c != 0:
            k = [0] * d
            k[i] = 1
            out[tuple(k)] = Fraction(c)
    return out


def poly_add(A, B):
    C = dict(A)
    for k, v in B.items():
        C[k] = C.get(k, Fraction(0)) + v
        if C[k] == 0:
            del C[k]
    return C


def poly_neg(A):
    return {k: -v for k, v in A.items()}


def poly_scale(A, s):
    s = Fraction(s)
    return {k: v * s for k, v in A.items() if v * s != 0}


def poly_mul(A, B):
    C = {}
    for ka, va in A.items():
        for kb, vb in B.items():
            k = tuple(x + y for x, y in zip(ka, kb))
            C[k] = C.get(k, Fraction(0)) + va * vb
    return {k: v for k, v in C.items() if v != 0}


def poly_perm_sign(perm) -> int:
    inv = 0
    n = len(perm)
    for i in range(n):
        for j in range(i + 1, n):
            if perm[i] > perm[j]:
                inv += 1
    return -1 if inv % 2 else 1


def symbolic_det_poly_d4(rec: Dict[str, Any]):
    """Exact polynomial det(sum lam_c M_c) for a rational d=4 record."""
    d = 4
    assert rec["field"] == "Q" and d == 4
    mats = record_slice_matrices(rec)
    # entry M[i][j] is alpha(i,j)*lambda_c where c=mul(i,j)
    mul = rec["mul"]
    alpha = rec["alpha"]
    total = {}
    for perm in product(range(4), repeat=4):
        if len(set(perm)) != 4:
            continue
        term = poly_const(1, d)
        sign = poly_perm_sign(perm)
        feasible = True
        for i in range(4):
            j = perm[i]
            c = mul(i, j)
            coef = alpha(i, j)
            if coef == 0:
                feasible = False
                break
            lin = poly_from_linear([0] * c + [coef] + [0] * (d - c - 1))
            term = poly_mul(term, lin)
        if feasible:
            total = poly_add(total, poly_scale(term, sign))
    return total


def expected_det_poly_from_blocks_d4(rec: Dict[str, Any]):
    """Build block-product polynomial for d=4 over Q/QI; return Q poly if rational."""
    d = 4
    blocks = record_blocks(rec)
    # We build separately for each field, then compare rational cases exactly.
    if rec["key"] in ("T_C4_trivial",):
        # product over QI characters: imaginary parts cancel
        # represent QI polynomial as dict monomial -> (re,im)
        def pmul(A, B):
            C = {}
            for ka, va in A.items():
                for kb, vb in B.items():
                    k = tuple(x + y for x, y in zip(ka, kb))
                    pr = (va[0] * vb[0] - va[1] * vb[1], va[0] * vb[1] + va[1] * vb[0])
                    cur = C.get(k, (Fraction(0), Fraction(0)))
                    C[k] = (cur[0] + pr[0], cur[1] + pr[1])
            return C
        P = {tuple([0] * d): (Fraction(1), Fraction(0))}
        for b in blocks:
            rep = b["rep"]
            lin = {}
            for g in range(d):
                val = rep(g)[0][0]
                k = [0] * d
                k[g] = 1
                lin[tuple(k)] = val
            P = pmul(P, lin)
        # check all imaginary zero and return rational dict
        im_zero = all(v[1] == 0 for v in P.values())
        if not im_zero:
            return None, False
        return {k: v[0] for k, v in P.items() if v[0] != 0}, True
    # Q-rational blocks (1-dim or 2-dim real)
    P = poly_const(1, d)
    for b in blocks:
        if b["field"] != "Q":
            raise ValueError("unexpected non-Q block in rational d=4 check")
        rep = b["rep"]
        dim = b["dim"]
        if dim == 1:
            lin = {}
            for g in range(d):
                val = rep(g)[0][0]
                k = [0] * d
                k[g] = 1
                lin[tuple(k)] = Fraction(val)
            P = poly_mul(P, lin)
        elif dim == 2:
            # det of 2x2 linear pencil directly by expansion
            M = [[{} for _ in range(2)] for _ in range(2)]
            for i in range(2):
                for j in range(2):
                    poly = {}
                    for g in range(d):
                        val = rep(g)[i][j]
                        if val != 0:
                            k = [0] * d
                            k[g] = 1
                            poly[tuple(k)] = Fraction(val)
                    M[i][j] = poly
            detp = poly_add(poly_mul(M[0][0], M[1][1]),
                            poly_neg(poly_mul(M[0][1], M[1][0])))
            P = poly_mul(P, poly_pow_poly(detp, dim))
        else:
            raise ValueError("unexpected block dim")
    return P, True


def poly_pow_poly(A, e):
    out = {tuple([0] * len(next(iter(A)))): Fraction(1)}
    for _ in range(e):
        out = poly_mul(out, A)
    return out


def symbolic_det_checks_d4():
    out = {}
    for key in ("T_C4_trivial", "T_F2_2_trivial", "T_F2_2_pauli"):
        rec = RECORD_BY_KEY[key]
        detP = symbolic_det_poly_d4(rec)
        predP, ok_field = expected_det_poly_from_blocks_d4(rec)
        # compare up to a nonzero scalar constant
        if predP is None:
            out[key] = {"ok": False, "reason": "non-rational block product"}
            continue
        keys = set(detP) | set(predP)
        nonzero_det = next((k for k in sorted(detP) if detP[k] != 0), None)
        if nonzero_det is None or not predP:
            out[key] = {"ok": False, "reason": "zero polynomial"}
            continue
        ratio = predP.get(nonzero_det, Fraction(0)) / detP[nonzero_det]
        equal_up_to_scalar = True
        for k in keys:
            if predP.get(k, Fraction(0)) != ratio * detP.get(k, Fraction(0)):
                equal_up_to_scalar = False
                break
        out[key] = {
            "ok": equal_up_to_scalar and ok_field,
            "det_monomial_count": len(detP),
            "pred_monomial_count": len(predP),
            "equal_up_to_scalar": equal_up_to_scalar,
            "scalar_ratio": frac_str(ratio),
        }
    return out


# ---------------------------------------------------------------------------
# Tensor-power structure and all-n invariant persistence
# ---------------------------------------------------------------------------

def tensor_power_support_properties():
    """Exact support/rank properties of T_{G,alpha} and its powers."""
    out = {}
    for rec in RECORDS:
        d = rec["order"]
        T = record_tensor(rec)
        # crossing cut keys bijection
        left = {}
        for key in T:
            a, b, c, dd = key
            left.setdefault((a, c), set()).add((b, dd))
        out[rec["key"]] = {
            "support_size": len(T), "d_squared": d * d,
            "crossing_bijection": len(left) == d * d and all(len(v) == 1 for v in left.values()),
            "rank_lower_bound": d * d,
            "rank_exact": d * d,
        }
    return out


def f2_2_power2_equivalence_check():
    """Verify T_F2^2_pauli^{x2} equals T_F2^4_k2 (and trivial likewise)."""
    out = {}
    for base_key, target_key in (("T_F2_2_trivial", "T_F2_4_trivial"),
                                 ("T_F2_2_pauli", "T_F2_4_k2")):
        rec1 = RECORD_BY_KEY[base_key]
        rec2 = RECORD_BY_KEY[target_key]
        T1 = record_tensor(rec1)
        T2 = record_tensor(rec2)
        T12 = {}
        d1 = rec1["order"]
        for k1, v1 in T1.items():
            for k2, v2 in T1.items():
                key = tuple(k1[i] + d1 * k2[i] for i in range(4))
                T12[key] = T12.get(key, Fraction(0)) + v1 * v2
        T12 = {k: v for k, v in T12.items() if v != 0}
        # Need reindexing: our T_F2^4 uses bit index bits0..3; the tensor
        # power index a1 + 4*a2 puts copy1 in bits 0,1 and copy2 in bits 2,3,
        # which matches q_k on F2^4 (a0 b1 + a2 b3) and trivial.
        same = (T12 == T2)
        out[base_key] = {
            "power2_support": len(T12),
            "equals_target": same,
            "target": target_key,
            "target_support": len(T2),
        }
    return out


def power_invariant_persistence_report():
    """All-n determinant-invariant persistence for matched pairs."""
    out = {}
    for rec in RECORDS:
        key = rec["key"]
        d = rec["order"]
        blocks = record_blocks(rec)
        sizes = [b["dim"] for b in blocks]
        if all(s == 1 for s in sizes):
            regime = "abelian_commutative_trivial"
            squarefree_all_n = True
            square_all_n = False
            maxmult_persists = False
        elif key in ("T_F2_2_pauli", "T_F2_3_k1", "T_F2_4_k1", "T_F2_4_k2"):
            regime = "abelian_twisted_all_equal_block"
            d_alg = rec["d_alg"]
            squarefree_all_n = False
            square_all_n = (d_alg % 2 == 0)
            maxmult_persists = True
        elif key == "T_Z3_2_nondeg":
            regime = "abelian_twisted_all_equal_block"
            squarefree_all_n = False
            square_all_n = False
            maxmult_persists = True
        elif key in ("T_D4_trivial", "T_Q8_trivial"):
            regime = "nonabelian_trivial"
            squarefree_all_n = False
            square_all_n = False
            maxmult_persists = True
        else:
            regime = "unknown"
            squarefree_all_n = False
            square_all_n = False
            maxmult_persists = False
        out[key] = {
            "regime": regime,
            "block_sizes_n1": sizes,
            "det_squarefree_all_n": squarefree_all_n,
            "det_square_all_n": square_all_n,
            "max_factor_multiplicity_persists_all_n": maxmult_persists,
        }
    return out


def equal_copy_separation_table(patterns=None):
    """Classify pairs by n=1 and all-n determinant GL invariants."""
    if patterns is None:
        patterns = {r["key"]: determinant_factor_pattern(r) for r in RECORDS}
    pers = power_invariant_persistence_report()
    pairs = []
    for i in range(len(RECORDS)):
        for j in range(i + 1, len(RECORDS)):
            r1 = RECORDS[i]
            r2 = RECORDS[j]
            if r1["order"] != r2["order"]:
                continue
            p1 = patterns[r1["key"]]
            p2 = patterns[r2["key"]]
            # n=1 GL separation by squarefree / square / fourth / cube or factor pattern
            n1_reasons = []
            if p1["squarefree_det"] != p2["squarefree_det"]:
                n1_reasons.append("squarefree_vs_not")
            if p1["det_is_square"] != p2["det_is_square"]:
                n1_reasons.append("square_vs_not_square")
            if p1["det_is_fourth_power"] != p2["det_is_fourth_power"]:
                n1_reasons.append("fourth_power_vs_not")
            if p1["det_is_cube"] != p2["det_is_cube"]:
                n1_reasons.append("cube_vs_not_cube")
            # factor pattern multiplicity/degree signature
            def sig(p):
                return (
                    p["squarefree_det"], p["det_is_square"],
                    p["det_is_fourth_power"], p["det_is_cube"],
                    p["max_factor_multiplicity_lower_bound"],
                    p["factor_pattern_n1"].get("distinct_linear_factors", 0),
                )
            same_squarefree = p1["squarefree_det"] == p2["squarefree_det"]
            same_square = p1["det_is_square"] == p2["det_is_square"]
            same_fourth = p1["det_is_fourth_power"] == p2["det_is_fourth_power"]
            same_cube = p1["det_is_cube"] == p2["det_is_cube"]
            if not n1_reasons and sig(p1) != sig(p2):
                n1_reasons.append("factor_pattern_signature")
            sep_n1 = bool(n1_reasons)
            # all-n: squarefree persistence; square persistence for non-squarefree cases
            a1 = pers[r1["key"]]
            a2 = pers[r2["key"]]
            alln_reasons = []
            if a1["det_squarefree_all_n"] != a2["det_squarefree_all_n"]:
                alln_reasons.append("squarefree_all_n")
            if a1["det_square_all_n"] != a2["det_square_all_n"]:
                alln_reasons.append("square_all_n")
            # also D4/Q8 vs F2^3 k1: not square vs square
            sep_alln = bool(alln_reasons)
            pairs.append({
                "pair": [r1["key"], r2["key"]],
                "order": r1["order"],
                "factors_differ_n1": sep_n1,
                "n1_reasons": n1_reasons,
                "factors_differ_all_n": sep_alln,
                "all_n_reasons": alln_reasons,
            })
    return pairs


# ---------------------------------------------------------------------------
# Degeneration obstruction from determinant multiplicity semicontinuity
# ---------------------------------------------------------------------------

def degeneration_obstruction_report(patterns=None):
    """Directed same-format degeneration obstructions from determinant data.

    If T degenerates to S (S in closure(GL.T)), then the slice determinant
    D_S is a limit of D_T up to invertible changes: guaranteed perfect-power
    exponents and max irreducible-factor multiplicities cannot decrease.
    """
    if patterns is None:
        patterns = {r["key"]: determinant_factor_pattern(r) for r in RECORDS}
    pairs = []
    for i in range(len(RECORDS)):
        for j in range(len(RECORDS)):
            if i == j:
                continue
            src = RECORDS[i]
            dst = RECORDS[j]
            if src["order"] != dst["order"]:
                continue
            ps = patterns[src["key"]]
            pd = patterns[dst["key"]]
            reasons = []
            exp_s = ps["guaranteed_power_exponent"]
            exp_d = pd["guaranteed_power_exponent"]
            if exp_s > exp_d and exp_d == 1:
                reasons.append("source_is_power_exp_%d_target_not" % exp_s)
            # more careful: if source guaranteed e-th power, target must be an e-th power.
            # We know target is not e-th power when its max possible exponent < e.
            # Use exact flags: source square => target must be square;
            # source fourth => target must be fourth; source cube => target cube.
            if ps["det_is_square"] and not pd["det_is_square"]:
                reasons.append("source_square_target_not_square")
            if ps["det_is_fourth_power"] and not pd["det_is_fourth_power"]:
                reasons.append("source_fourth_power_target_not_fourth")
            if ps["det_is_cube"] and not pd["det_is_cube"]:
                reasons.append("source_cube_target_not_cube")
            if ps["max_factor_multiplicity_lower_bound"] > pd["max_factor_multiplicity_lower_bound"]:
                reasons.append("max_factor_multiplicity_drop")
            pairs.append({
                "source": src["key"], "target": dst["key"],
                "order": src["order"],
                "obstructed": bool(reasons), "reasons": reasons,
            })
    return pairs


# ---------------------------------------------------------------------------
# Fourier / gauge dependence and class-K blindness
# ---------------------------------------------------------------------------

def cocycle_ok_f2_2(q):
    for a in range(4):
        for b in range(4):
            if a == 0 or b == 0:
                if q[(a, b)] != 0:
                    return False
    for a in range(4):
        for b in range(4):
            for c in range(4):
                lhs = (q[(a, b)] + q[(a ^ b, c)]) % 2
                rhs = (q[(b, c)] + q[(a, b ^ c)]) % 2
                if lhs != rhs:
                    return False
    return True


def enumerate_f2_2_cocycles():
    pairs = [(a, b) for a in range(1, 4) for b in range(1, 4)]
    out = []
    for bits in range(1 << 9):
        q = {(a, b): 0 for a in range(4) for b in range(4) if a == 0 or b == 0}
        for i, (a, b) in enumerate(pairs):
            q[(a, b)] = (bits >> i) & 1
        if cocycle_ok_f2_2(q):
            out.append(q)
    return out


def beta_rank_f2_2(q):
    return 0 if (q[(1, 2)] ^ q[(2, 1)]) == 0 else 2


def fourier_support_tensor_dict(T, d: int, field: str) -> int:
    """Exact character transform support count (Q/QZ3; Q(i) not used here)."""
    # build dense array of size d^4
    size = d ** 4
    idx = lambda t: (((t[0] * d) + t[1]) * d + t[2]) * d + t[3]
    arr = [f_zero(field) for _ in range(size)]
    for key, val in T.items():
        arr[idx(key)] = val
    # character matrix H[x][a]
    if field == "Q":
        H = [[Fraction(-1 if (bin(x & a).count("1") % 2) else 1) for a in range(d)]
             for x in range(d)]
    else:
        def z3_elt_local(x):
            return (x % 3, x // 3)
        H = []
        for x in range(d):
            x0, x1 = z3_elt_local(x)
            row = []
            for a in range(d):
                a0, a1 = z3_elt_local(a)
                row.append(z3_pow((x0 * a0 + x1 * a1) % 3))
            H.append(row)
    for axis in range(4):
        new = [f_zero(field) for _ in range(size)]
        for t in product(range(d), repeat=4):
            s = f_zero(field)
            for x in range(d):
                tt = list(t)
                tt[axis] = x
                s = f_add(s, f_mul(H[t[axis]][x], arr[idx(tt)], field), field)
            new[idx(t)] = s
        arr = new
    return sum(1 for v in arr if not f_is_zero(v, field))


def f2_2_cocycle_fourier_report():
    cocs = enumerate_f2_2_cocycles()
    support_dist = {}
    by_beta = {}
    for q in cocs:
        alpha = lambda a, b, q=q: Fraction(-1 if q[(a, b)] else 1)
        T = {}
        for a in range(4):
            for b in range(4):
                c = a ^ b
                T[(a, b, c, c)] = alpha(a, b)
        s = fourier_support_tensor_dict(T, 4, "Q")
        support_dist[str(s)] = support_dist.get(str(s), 0) + 1
        rk = beta_rank_f2_2(q)
        by_beta.setdefault(str(rk), {})
        by_beta[str(rk)][str(s)] = by_beta[str(rk)].get(str(s), 0) + 1
    return {
        "cocycle_count": len(cocs),
        "support_distribution": support_dist,
        "by_beta_rank": by_beta,
        "supports_in_beta_rank_0": sorted(by_beta.get("0", {}).keys(), key=int),
        "supports_in_beta_rank_2": sorted(by_beta.get("2", {}).keys(), key=int),
    }


def canonical_fourier_supports():
    out = {}
    for key in ("T_C4_trivial", "T_F2_2_trivial", "T_F2_2_pauli",
                "T_F2_3_trivial", "T_F2_3_k1", "T_Z3_2_trivial", "T_Z3_2_nondeg"):
        rec = RECORD_BY_KEY[key]
        field = rec["field"]
        T = record_tensor(rec)
        # C4 uses Q field; F2^3/A group exponents character matrix (±1) applies to C4 too? For C4 characters need QI. Skip C4 canonical here unless field Q.
        if key == "T_C4_trivial":
            # use Q(i) characters via direct transform
            out[key] = {"note": "Q(i) characters; support counted separately"}
            continue
        s = fourier_support_tensor_dict(T, rec["order"], field)
        out[key] = {"support": s}
    return out


def class_k_blindness_report():
    out = {}
    for rec in RECORDS:
        d = rec["order"]
        ranks = [d, d, d * d, d, d * d, d, d]
        # uniform over 7 canonical bipartitions: (1/7) sum log2 r_i
        # product of all 7 ranks is d^9
        prod_num = 1
        for r in ranks:
            prod_num *= r
        out[rec["key"]] = {
            "order": d, "canonical_ranks": ranks,
            "product_all_7_ranks": prod_num,
            "uniform_all_7_log2_rank": "%d/7 * log2(%d)" % (9, d),
            "uniform_three_2_2_log2_rank": "2 * log2(%d)" % d,
            "singleton_gauge_log2_rank": "log2(%d)" % d,
            "laminar_singleton_and_pair_log2_rank": "log2(%d)" % d,
            "all_cuts_flat_identity_attains_entropy_maximum": True,
        }
    return out


# ---------------------------------------------------------------------------
# Small helper for tests / sections
# ---------------------------------------------------------------------------

def records_by_key():
    return {r["key"]: r for r in RECORDS}


# ---------------------------------------------------------------------------
# Balanced-rigidity counterexample (exact)
# ---------------------------------------------------------------------------

def balanced_rigidity_counterexample_report():
    """Exact counterexample to the claimed balanced GL=>LU rigidity lemma.

    GHZ_n = |0...0> + |1...1> is balanced (every singleton marginal I/2) and
    is fixed by a non-unitary invertible local GL map: diag(1,2) on party 0,
    diag(1,1/2) on party 1 and identity elsewhere.
    """
    out = {}
    for n in (3, 4):
        # unnormalised tensor with two terms; balanced marginals I_2
        terms = {}
        terms[tuple([0] * n)] = Fraction(1)
        terms[tuple([1] * n)] = Fraction(1)
        # apply diagonal maps: party 0 scale [1,2]; party 1 scale [1,1/2]
        diag_maps = [[Fraction(1), Fraction(2)]]
        diag_maps.append([Fraction(1), Fraction(1, 2)])
        for _ in range(n - 2):
            diag_maps.append([Fraction(1), Fraction(1)])
        transformed = {}
        for key, val in terms.items():
            s = val
            for i in range(n):
                s *= diag_maps[i][key[i]]
            transformed[key] = s
        # check equality with original
        equality = transformed == terms
        # exact singleton reductions: rho_i = diag(1,1) (unnormalised)
        marg = []
        for i in range(n):
            # off-diagonal entry <0...0|rho|1...1> = 0 because other parties
            # differ; diagonal entries are both 1.
            marg.append({"diagonal": [1, 1], "off_diagonal": 0})
        # determinants of local maps
        dets = [diag_maps[0][0] * diag_maps[0][1],
                diag_maps[1][0] * diag_maps[1][1]] + [1] * (n - 2)
        non_unitary = (diag_maps[0][0] * diag_maps[0][0] !=
                       diag_maps[0][1] * diag_maps[0][1])
        out["GHZ_%d" % n] = {
            "n": n,
            "transformed_equals_original": equality,
            "balanced_singleton_marginals": marg,
            "local_determinants": [frac_str(x) for x in dets],
            "all_local_maps_invertible": all(x != 0 for x in dets),
            "party0_map_non_unitary": non_unitary,
            "ok": equality and all(x != 0 for x in dets) and non_unitary,
        }
    return out


def pt_filter_non_invariance_report():
    """Exact invertible local filter changing partial-transpose rank 4 -> 16."""
    rec = RECORD_BY_KEY["T_F2_2_trivial"]
    T = record_tensor(rec)
    base_rank = pt_rank_direct(rec)
    # diagonal invertible filter diag(1,2,1,1) on party 2 (det = 2)
    diag_map = [Fraction(1), Fraction(2), Fraction(1), Fraction(1)]
    T2 = {}
    for key, val in T.items():
        s = val
        # only party 2 scaled; other parties identity
        s *= diag_map[key[2]]
        T2[key] = s
    M2 = pt_matrix_direct_from_tensor(T2, 4, "Q")
    filt_rank = mat_rank(M2, "Q")
    # also diag(1,2,1,1) party 3
    T3 = {}
    for key, val in T.items():
        T3[key] = val * diag_map[key[3]]
    M3 = pt_matrix_direct_from_tensor(T3, 4, "Q")
    filt_rank3 = mat_rank(M3, "Q")
    return {
        "record": rec["key"], "base_pt_rank": base_rank,
        "filter_party2_diag": [frac_str(x) for x in diag_map],
        "filter_party2_det": frac_str(diag_map[0] * diag_map[1] * diag_map[2] * diag_map[3]),
        "filtered_pt_rank_party2": filt_rank,
        "filtered_pt_rank_party3": filt_rank3,
        "changed_party2": filt_rank != base_rank,
        "changed_party3": filt_rank3 != base_rank,
        "pt_rank_is_gl_invariant": filt_rank == base_rank and filt_rank3 == base_rank,
    }
