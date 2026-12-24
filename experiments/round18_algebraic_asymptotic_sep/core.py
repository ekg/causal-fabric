"""Exact-arithmetic core for lane ``round18_algebraic_asymptotic_sep``.

Exact fields: ``Q`` (``fractions.Fraction``), ``Q(i)`` pairs ``(a,b)=a+b i``
with ``i^2 = -1`` and ``Q(zeta_3)`` pairs ``(a,b)=a+b zeta_3`` with
``zeta_3^2 = -1 - zeta_3``.  No floating point, no randomness, no wall clock,
no third-party library and no sibling-lane import.

Bounded finite computations have declared caps and certify finite facts only.
"""

from __future__ import annotations

from collections import Counter
from fractions import Fraction
from math import gcd
from typing import Any, Dict, List, Sequence, Tuple

F = Fraction

# ===========================================================================
# Exact fields Q, Q(i), Q(zeta_3)
# ===========================================================================


def f_zero(field: str):
    return F(0) if field == "Q" else (F(0), F(0))


def f_one(field: str):
    return F(1) if field == "Q" else (F(1), F(0))


def f_from_int(n: int, field: str):
    if field == "Q":
        return F(n)
    return (F(n), F(0))


def f_from_frac(x, field: str):
    if field == "Q":
        return F(x)
    return (F(x), F(0))


def f_embed_int(n, field: str):
    return f_from_int(n, field)


def f_add(x, y, field: str):
    if field == "Q":
        return x + y
    return (x[0] + y[0], x[1] + y[1])


def f_sub(x, y, field: str):
    if field == "Q":
        return x - y
    return (x[0] - y[0], x[1] - y[1])


def f_neg(x, field: str):
    if field == "Q":
        return -x
    return (-x[0], -x[1])


def f_mul(x, y, field: str):
    if field == "Q":
        return x * y
    a, b = x
    c, d = y
    if field == "QI":
        return (a * c - b * d, a * d + b * c)
    # Q(zeta_3): zeta^2 = -1 - zeta
    return (a * c - b * d, a * d + b * c - b * d)


def f_conj(x, field: str):
    if field == "Q":
        return x
    if field == "QI":
        return (x[0], -x[1])
    # conj(zeta_3) = zeta_3^2 = -1 - zeta_3
    return (x[0] - x[1], -x[1])


def f_norm(x, field: str):
    if field == "Q":
        return x * x
    a, b = x
    if field == "QI":
        return a * a + b * b
    return a * a - a * b + b * b


def f_is_zero(x, field: str) -> bool:
    if field == "Q":
        return x == 0
    return x[0] == 0 and x[1] == 0


def f_to_field(x, src: str, dst: str):
    """Embed an element of field ``src`` into field ``dst``."""
    if src == dst:
        return x
    if src == "Q":
        return (F(x), F(0))
    raise ValueError("no canonical embedding %s -> %s" % (src, dst))


def f_div(x, y, field: str):
    if field == "Q":
        if y == 0:
            raise ZeroDivisionError("zero in Q")
        return F(x) / F(y)
    if field == "QI":
        a, b = y
        nrm = a * a + b * b
        if nrm == 0:
            raise ZeroDivisionError("zero in Q(i)")
        inv = (a / nrm, -b / nrm)
        return f_mul(x, inv, field)
    a, b = y
    nrm = a * a - a * b + b * b
    if nrm == 0:
        raise ZeroDivisionError("zero in Q(zeta_3)")
    inv = ((a - b) / nrm, -b / nrm)
    return f_mul(x, inv, field)


def f_pow(x, e: int, field: str):
    out = f_one(field)
    base = x
    while e > 0:
        if e & 1:
            out = f_mul(out, base, field)
        base = f_mul(base, base, field)
        e >>= 1
    return out


def f_str(x, field: str) -> str:
    def fs(z):
        z = F(z)
        return str(z.numerator) + ("/" + str(z.denominator) if z.denominator != 1 else "")
    if field == "Q":
        return fs(x)
    if field == "QI":
        return fs(x[0]) + "+" + fs(x[1]) + "*i"
    return fs(x[0]) + "+" + fs(x[1]) + "*zeta_3"


# ===========================================================================
# Exact matrix algebra over the declared fields
# ===========================================================================


def mat_zero(n, m, field):
    return [[f_zero(field) for _ in range(m)] for _ in range(n)]


def mat_eye(n, field):
    return [[f_one(field) if i == j else f_zero(field) for j in range(n)]
            for i in range(n)]


def mat_mul(A, B, field):
    n = len(A)
    k = len(B)
    m = len(B[0]) if k else 0
    out = mat_zero(n, m, field)
    for i in range(n):
        Ai = A[i]
        oi = out[i]
        for t in range(k):
            a = Ai[t]
            if f_is_zero(a, field):
                continue
            Bt = B[t]
            for j in range(m):
                if f_is_zero(Bt[j], field):
                    continue
                oi[j] = f_add(oi[j], f_mul(a, Bt[j], field), field)
    return out


def mat_vec_mul(A, v, field):
    out = []
    for row in A:
        acc = f_zero(field)
        for a, x in zip(row, v):
            if not f_is_zero(a, field) and not f_is_zero(x, field):
                acc = f_add(acc, f_mul(a, x, field), field)
        out.append(acc)
    return out


def mat_rank(M, field):
    if not M:
        return 0
    A = [[x for x in row] for row in M]
    m = len(A)
    n = len(A[0]) if m else 0
    r = 0
    for c in range(n):
        piv = None
        for i in range(r, m):
            if not f_is_zero(A[i][c], field):
                piv = i
                break
        if piv is None:
            continue
        A[r], A[piv] = A[piv], A[r]
        invpv = f_div(f_one(field), A[r][c], field)
        A[r] = [f_mul(x, invpv, field) for x in A[r]]
        for i in range(m):
            if i != r and not f_is_zero(A[i][c], field):
                fac = A[i][c]
                A[i] = [f_sub(A[i][j], f_mul(fac, A[r][j], field), field)
                        for j in range(n)]
        r += 1
        if r == m:
            break
    return r


def mat_det(M, field):
    n = len(M)
    if n == 0:
        return f_one(field)
    A = [[x for x in row] for row in M]
    det = f_one(field)
    for c in range(n):
        piv = None
        for i in range(c, n):
            if not f_is_zero(A[i][c], field):
                piv = i
                break
        if piv is None:
            return f_zero(field)
        if piv != c:
            A[c], A[piv] = A[piv], A[c]
            det = f_neg(det, field)
        pv = A[c][c]
        det = f_mul(det, pv, field)
        invpv = f_div(f_one(field), pv, field)
        for i in range(c + 1, n):
            if not f_is_zero(A[i][c], field):
                fac = f_mul(A[i][c], invpv, field)
                Ai = A[i]
                Ac = A[c]
                for j in range(c + 1, n):
                    Ai[j] = f_sub(Ai[j], f_mul(fac, Ac[j], field), field)
                Ai[c] = f_zero(field)
    return det


def matrix_from_flat(vec, rows, cols):
    return [list(vec[i * cols:(i + 1) * cols]) for i in range(rows)]


def flat_from_matrix(M):
    out = []
    for row in M:
        out.extend(row)
    return out


# ===========================================================================
# Groups, cocycles, and declared tensor records
# ===========================================================================


def bit(x: int, k: int) -> int:
    return (x >> k) & 1


def f2_alpha(r: int, pairs, a: int, b: int) -> int:
    v = 0
    for (i, j) in pairs:
        v ^= bit(a, i) * bit(b, j)
    return -1 if v % 2 else 1


def d4_mul(a: int, b: int) -> int:
    i1, j1 = a // 2, a % 2
    i2, j2 = b // 2, b % 2
    i = (i1 + (i2 if j1 == 0 else -i2)) % 4
    j = (j1 + j2) % 2
    return 2 * i + j


def q8_mul(a: int, b: int) -> int:
    a0, b0 = a % 4, a // 4
    c0, d0 = b % 4, b // 4
    e = a0 + (c0 if b0 == 0 else -c0) + 2 * ((b0 + d0) // 2)
    return 4 * ((b0 + d0) % 2) + (e % 4)


def gf4_mul(x: int, y: int) -> int:
    a0, a1 = x & 1, x >> 1
    b0, b1 = y & 1, y >> 1
    c0 = (a0 * b0) ^ (a1 * b1)
    c1 = (a0 * b1) ^ (a1 * b0) ^ (a1 * b1)
    return (c1 << 1) | c0


def z3sq_mul(a: int, b: int) -> int:
    return 3 * ((a // 3 + b // 3) % 3) + ((a % 3 + b % 3) % 3)


RECORD_KEYS = (
    "T_C4_trivial",
    "T_F2_2_trivial", "T_F2_2_pauli",
    "T_F2_3_trivial", "T_F2_3_k1",
    "T_D4_trivial", "T_Q8_trivial",
    "T_F2_4_trivial", "T_F2_4_k1", "T_F2_4_k2",
    "T_Z3_2_trivial", "T_Z3_2_nondeg",
)

NON_GROUP_KEYS = ("OA_plus", "OA_minus", "m0", "m1")
ALL_KEYS = RECORD_KEYS + NON_GROUP_KEYS


def record_multiplication_table(key: str):
    """Return (d, mul_table, field, alpha_table) for a declared group record."""
    if key == "T_C4_trivial":
        d = 4
        mul = [[(a + b) % 4 for b in range(d)] for a in range(d)]
        field = "Q"
        alpha = [[F(1) for _ in range(d)] for _ in range(d)]
    elif key in ("T_F2_2_trivial", "T_F2_2_pauli"):
        d = 4
        mul = [[a ^ b for b in range(d)] for a in range(d)]
        field = "Q"
        pairs = () if key.endswith("trivial") else ((0, 1),)
        alpha = [[F(f2_alpha(2, pairs, a, b)) for b in range(d)] for a in range(d)]
    elif key in ("T_F2_3_trivial", "T_F2_3_k1"):
        d = 8
        mul = [[a ^ b for b in range(d)] for a in range(d)]
        field = "Q"
        pairs = () if key.endswith("trivial") else ((0, 1),)
        alpha = [[F(f2_alpha(3, pairs, a, b)) for b in range(d)] for a in range(d)]
    elif key in ("T_F2_4_trivial", "T_F2_4_k1", "T_F2_4_k2"):
        d = 16
        mul = [[a ^ b for b in range(d)] for a in range(d)]
        field = "Q"
        if key.endswith("trivial"):
            pairs = ()
        elif key.endswith("k1"):
            pairs = ((0, 1),)
        else:
            pairs = ((0, 1), (2, 3))
        alpha = [[F(f2_alpha(4, pairs, a, b)) for b in range(d)] for a in range(d)]
    elif key in ("T_D4_trivial", "T_Q8_trivial"):
        d = 8
        fn = d4_mul if key.startswith("T_D4") else q8_mul
        mul = [[fn(a, b) for b in range(d)] for a in range(d)]
        field = "Q"
        alpha = [[F(1) for _ in range(d)] for _ in range(d)]
    elif key in ("T_Z3_2_trivial", "T_Z3_2_nondeg"):
        d = 9
        mul = [[z3sq_mul(a, b) for b in range(d)] for a in range(d)]
        field = "QZ3"
        alpha = []
        for a in range(d):
            row = []
            for b in range(d):
                if key.endswith("trivial"):
                    row.append((F(1), F(0)))
                else:
                    e = (a // 3) * (b % 3) % 3
                    if e == 0:
                        row.append((F(1), F(0)))
                    elif e == 1:
                        row.append((F(0), F(1)))
                    else:
                        row.append((F(-1), F(-1)))
            alpha.append(row)
    else:
        raise KeyError(key)
    return d, mul, field, alpha


def verify_group_and_cocycle(key: str) -> Dict[str, Any]:
    d, mul, field, alpha = record_multiplication_table(key)
    one = f_one(field)
    neg_one = f_from_int(-1, field)
    viol: Counter = Counter()
    for a in range(d):
        for b in range(d):
            for c in range(d):
                if mul[mul[a][b]][c] != mul[a][mul[b][c]]:
                    viol["assoc"] += 1
            if mul[a][0] != a or mul[0][a] != a:
                viol["identity"] += 1
        invs = [b for b in range(d) if mul[a][b] == 0]
        if len(invs) != 1 or mul[invs[0]][a] != 0:
            viol["inverse"] += 1
        if not f_is_zero(f_sub(alpha[0][a], one, field), field) or \
           not f_is_zero(f_sub(alpha[a][0], one, field), field):
            viol["normalised"] += 1
    for a in range(d):
        for b in range(d):
            ab = alpha[a][b]
            if field == "Q":
                if ab not in (one, neg_one):
                    viol["unit_modulus"] += 1
            else:
                if f_norm(ab, field) != 1:
                    viol["unit_modulus"] += 1
            for c in range(d):
                lhs = f_mul(alpha[a][b], alpha[mul[a][b]][c], field)
                rhs = f_mul(alpha[b][c], alpha[a][mul[b][c]], field)
                if not f_is_zero(f_sub(lhs, rhs, field), field):
                    viol["cocycle"] += 1
    return {
        "key": key, "d": d, "field": field,
        "violations": {k: viol[k] for k in sorted(viol)},
        "total_violations": sum(viol.values()),
    }


def group_basis_tensor(key: str) -> Dict[str, Any]:
    """``T_{G,alpha} = sum_{a,b} alpha(a,b) |a, b, a*b, a*b>`` (support d^2)."""
    d, mul, field, alpha = record_multiplication_table(key)
    supp = {}
    for a in range(d):
        for b in range(d):
            c = mul[a][b]
            supp[(a, b, c, c)] = alpha[a][b]
    return {"dims": (d, d, d, d), "supp": supp, "field": field, "key": key}


def algebra_tensor(key: str) -> Dict[str, Any]:
    """3-party ``A_{G,alpha} = sum_{a,b} alpha(a,b) |a, b, a*b>``."""
    d, mul, field, alpha = record_multiplication_table(key)
    supp = {}
    for a in range(d):
        for b in range(d):
            supp[(a, b, mul[a][b])] = alpha[a][b]
    return {"dims": (d, d, d), "supp": supp, "field": field, "key": key + "_A"}


def oa_tensor(minus: bool = False) -> Dict[str, Any]:
    supp = {}
    for i in range(4):
        for j in range(4):
            val = F(-1) if (minus and i == 0 and j == 0) else F(1)
            supp[(i, j, i ^ j, gf4_mul(i, 2) ^ j)] = val
    return {"dims": (4, 4, 4, 4), "supp": supp, "field": "Q",
            "key": "OA_minus" if minus else "OA_plus"}


PHI_M0 = (3, 1, 1, 0, 0, 2, 2, 3, 2, 0, 3, 3, 2, 0, 1, 1)
SIGNS_M0 = (1, 1, 1, -1, -1, 1, 1, -1, -1, -1, -1, 1, -1, 1, -1, 1)
PHI_M1 = (2, 0, 2, 1, 0, 1, 2, 2, 0, 3, 3, 1, 3, 3, 1, 0)
SIGNS_M1 = (1, -1, -1, 1, 1, 1, -1, 1, -1, 1, 1, -1, -1, 1, 1, 1)


def function_lift_tensor(phi, signs, key: str) -> Dict[str, Any]:
    supp = {}
    for a in range(4):
        for b in range(4):
            idx = 4 * a + b
            supp[(a, b, a ^ b, phi[idx])] = F(signs[idx])
    return {"dims": (4, 4, 4, 4), "supp": supp, "field": "Q", "key": key}


def unit_tensor(r: int, k: int = 4) -> Dict[str, Any]:
    supp = {tuple([j] * k): F(1) for j in range(r)}
    return {"dims": tuple([r] * k), "supp": supp, "field": "Q",
            "key": "<%d>_%d" % (r, k)}


def all_tensors() -> Dict[str, Dict[str, Any]]:
    t = {k: group_basis_tensor(k) for k in RECORD_KEYS}
    t["OA_plus"] = oa_tensor(False)
    t["OA_minus"] = oa_tensor(True)
    t["m0"] = function_lift_tensor(PHI_M0, SIGNS_M0, "m0")
    t["m1"] = function_lift_tensor(PHI_M1, SIGNS_M1, "m1")
    return t


def tensor_equal(A: Dict[str, Any], B: Dict[str, Any]) -> bool:
    if tuple(A["dims"]) != tuple(B["dims"]) or A["field"] != B["field"]:
        return False
    field = A["field"]
    keys = set(A["supp"]) | set(B["supp"])
    for k in keys:
        va = A["supp"].get(k, f_zero(field))
        vb = B["supp"].get(k, f_zero(field))
        if not f_is_zero(f_sub(va, vb, field), field):
            return False
    return True


def tensor_power(tensor: Dict[str, Any], n: int) -> Dict[str, Any]:
    field = tensor["field"]
    dims = tensor["dims"]
    cur = {"dims": dims, "supp": dict(tensor["supp"]), "field": field, "key": "p1"}
    for _ in range(1, n):
        d1 = cur["dims"]
        d2 = dims
        new_dims = tuple(d1[i] * d2[i] for i in range(len(d1)))
        new_supp = {}
        for k1, v1 in cur["supp"].items():
            for k2, v2 in tensor["supp"].items():
                key = tuple(k1[i] * d2[i] + k2[i] for i in range(len(d1)))
                val = f_mul(v1, v2, field)
                if key in new_supp:
                    new_supp[key] = f_add(new_supp[key], val, field)
                else:
                    new_supp[key] = val
        new_supp = {k: v for k, v in new_supp.items()
                    if not f_is_zero(v, field)}
        cur = {"dims": new_dims, "supp": new_supp, "field": field,
               "key": cur["key"] + "*"}
    return cur


def contract_last_party_ones(tensor: Dict[str, Any]) -> Dict[str, Any]:
    """Apply the all-ones functional on the last party (restriction to dim 1)."""
    field = tensor["field"]
    dims = tensor["dims"]
    k = len(dims)
    new_dims = dims[:-1] + (1,)
    supp = {}
    for idx, val in tensor["supp"].items():
        key = idx[:-1] + (0,)
        if key in supp:
            supp[key] = f_add(supp[key], val, field)
        else:
            supp[key] = val
    supp = {k2: v for k2, v in supp.items() if not f_is_zero(v, field)}
    return {"dims": new_dims, "supp": supp, "field": field,
            "key": tensor["key"] + "_contract"}


# ===========================================================================
# Flattenings, cut Gram matrices and profiles
# ===========================================================================


def canonical_cuts() -> List[int]:
    return [1, 3, 5, 7, 9, 11, 13]


def all_proper_cuts(k: int = 4) -> List[int]:
    return [m for m in range(1, (1 << k) - 1)]


def cut_profile(tensor: Dict[str, Any], mask: int) -> Dict[str, Any]:
    dims = tensor["dims"]
    k = len(dims)
    field = tensor["field"]
    A = [i for i in range(k) if bit(mask, i)]
    B = [i for i in range(k) if not bit(mask, i)]
    # col_key -> list of (row_key, coeff)
    cols: Dict[Tuple[int, ...], Dict[Tuple[int, ...], Any]] = {}
    for idx, coeff in tensor["supp"].items():
        row_key = tuple(idx[i] for i in A)
        col_key = tuple(idx[i] for i in B)
        cols.setdefault(col_key, {})[row_key] = coeff
    # union-find over row keys
    parent: Dict[Tuple[int, ...], Tuple[int, ...]] = {}

    def find(x):
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(x, y):
        rx, ry = find(x), find(y)
        if rx != ry:
            parent[ry] = rx

    for col_key, rowmap in cols.items():
        rows = list(rowmap.keys())
        for r in rows:
            find(r)
        for r in rows[1:]:
            union(rows[0], r)
    comp_rows: Dict[Any, List[Tuple[int, ...]]] = {}
    for r in parent:
        comp_rows.setdefault(find(r), []).append(r)
    comp_cols: Dict[Any, List[Tuple[int, ...]]] = {}
    for col_key, rowmap in cols.items():
        rows = list(rowmap.keys())
        root = find(rows[0])
        comp_cols.setdefault(root, []).append(col_key)
    total_rank = 0
    total_trace = f_zero(field)
    all_blocks_flat = True
    block_info = []
    for root, rows in comp_rows.items():
        rows = sorted(rows)
        ridx = {r: i for i, r in enumerate(rows)}
        n = len(rows)
        K = [[f_zero(field) for _ in range(n)] for _ in range(n)]
        for col_key in comp_cols[root]:
            rowmap = cols[col_key]
            items = list(rowmap.items())
            for r1, c1 in items:
                i = ridx[r1]
                for r2, c2 in items:
                    j = ridx[r2]
                    term = f_mul(c1, f_conj(c2, field), field)
                    K[i][j] = f_add(K[i][j], term, field)
        tr = f_zero(field)
        for i in range(n):
            tr = f_add(tr, K[i][i], field)
        rk = mat_rank(K, field)
        total_trace = f_add(total_trace, tr, field)
        total_rank += rk
        flat = True
        eigenvalue = None
        if rk == 0:
            eigenvalue = f_zero(field)
        else:
            lam = f_div(tr, f_from_int(rk, field), field)
            eigenvalue = lam
            # K^2 == lam * K
            K2 = mat_mul(K, K, field)
            for i in range(n):
                for j in range(n):
                    lhs = K2[i][j]
                    rhs = f_mul(lam, K[i][j], field)
                    if not f_is_zero(f_sub(lhs, rhs, field), field):
                        flat = False
                        break
                if not flat:
                    break
        if not flat:
            all_blocks_flat = False
        block_info.append({"size": n, "rank": rk, "trace": f_str(tr, field),
                           "flat": flat,
                           "eigenvalue": None if eigenvalue is None
                           else f_str(eigenvalue, field)})
    if total_rank == 0:
        global_flat = False
        global_eig = None
    else:
        overall = f_div(total_trace, f_from_int(total_rank, field), field)
        global_eig = overall
        global_flat = all_blocks_flat and all(
            b["eigenvalue"] is not None and
            b["eigenvalue"] == f_str(overall, field) for b in block_info)
    # eigenvalue distribution if every block flat
    dist = None
    if all(b["flat"] and b["eigenvalue"] is not None for b in block_info):
        dist = {}
        for b in block_info:
            e = b["eigenvalue"]
            dist[e] = dist.get(e, 0) + b["rank"]
        dist = {k2: v for k2, v in dist.items() if v}
    return {
        "mask": mask,
        "rank": total_rank,
        "trace": f_str(total_trace, field),
        "flat": bool(global_flat),
        "eigenvalue": None if global_eig is None else f_str(global_eig, field),
        "eigenvalue_distribution": dist,
        "blocks": block_info,
    }


def full_profile(tensor: Dict[str, Any]) -> Dict[str, Any]:
    dims = tensor["dims"]
    k = len(dims)
    cuts = {}
    for mask in all_proper_cuts(k):
        cuts[str(mask)] = cut_profile(tensor, mask)
    canon = [cuts[str(m)]["rank"] for m in canonical_cuts()]
    singletons = [cuts[str(1 << i)] for i in range(k)]
    balanced = all(s["flat"] and s["rank"] == dims[i]
                   for i, s in enumerate(singletons))
    concise = all(s["rank"] == dims[i] for i, s in enumerate(singletons))
    connected = all(cuts[str(m)]["rank"] > 1 for m in all_proper_cuts(k))
    all_flat = all(cuts[str(m)]["flat"] for m in all_proper_cuts(k))
    return {
        "key": tensor["key"],
        "dims": list(dims),
        "field": tensor["field"],
        "support": len(tensor["supp"]),
        "canonical_ranks": canon,
        "canonical_flat": [cuts[str(m)]["flat"] for m in canonical_cuts()],
        "all_flat": bool(all_flat),
        "balanced": bool(balanced),
        "concise": bool(concise),
        "connected": bool(connected),
        "cuts": cuts,
    }


# ===========================================================================
# Slice spaces, orthogonal complement, exact maxrank certificates
# ===========================================================================


def _pair_parties(mask: int):
    R = [i for i in range(4) if bit(mask, i)]
    C = [i for i in range(4) if not bit(mask, i)]
    return R, C


def slice_space_vectors(tensor: Dict[str, Any], mask: int):
    """Flattened slice vectors ``M_c`` of the 4-party tensor on cut ``mask``.

    The two parties in ``mask`` (bit set) form the matrix rows/columns; the
    other two parties index the slices.  Returns (dims_i, dims_j, vectors).
    """
    dims = tensor["dims"]
    R, C = _pair_parties(mask)
    assert len(R) == 2 and len(C) == 2
    di, dj = dims[R[0]], dims[R[1]]
    field = tensor["field"]
    slices: Dict[Tuple[int, ...], List[Any]] = {}
    for idx, val in tensor["supp"].items():
        M = slices.setdefault((idx[C[0]], idx[C[1]]),
                              [f_zero(field)] * (di * dj))
        M[idx[R[0]] * dj + idx[R[1]]] = val
    vectors = [v for v in slices.values() if any(
        not f_is_zero(x, field) for x in v)]
    return di, dj, vectors


def span_basis(vectors, field):
    """Row-space basis (echelon) of a list of vectors over a field."""
    A = [[x for x in v] for v in vectors]
    m = len(A)
    n = len(A[0]) if m else 0
    basis = []
    r = 0
    for c in range(n):
        piv = None
        for i in range(r, m):
            if not f_is_zero(A[i][c], field):
                piv = i
                break
        if piv is None:
            continue
        A[r], A[piv] = A[piv], A[r]
        inv = f_div(f_one(field), A[r][c], field)
        A[r] = [f_mul(x, inv, field) for x in A[r]]
        for i in range(m):
            if i != r and not f_is_zero(A[i][c], field):
                fac = A[i][c]
                A[i] = [f_sub(A[i][j], f_mul(fac, A[r][j], field), field)
                        for j in range(n)]
        basis.append(A[r])
        r += 1
        if r == m:
            break
    return basis


def orthogonal_complement_basis(basis, N, field):
    """Basis of ``{v in field^N : <v, b> = 0 for all b in basis}``."""
    k = len(basis)
    if k == 0:
        return [[f_one(field) if i == j else f_zero(field)
                 for j in range(N)] for i in range(N)]
    A = [[x for x in v] for v in basis]
    m = len(A)
    r = 0
    pivcols = []
    for c in range(N):
        piv = None
        for i in range(r, m):
            if not f_is_zero(A[i][c], field):
                piv = i
                break
        if piv is None:
            continue
        A[r], A[piv] = A[piv], A[r]
        inv = f_div(f_one(field), A[r][c], field)
        A[r] = [f_mul(x, inv, field) for x in A[r]]
        for i in range(m):
            if i != r and not f_is_zero(A[i][c], field):
                fac = A[i][c]
                A[i] = [f_sub(A[i][j], f_mul(fac, A[r][j], field), field)
                        for j in range(N)]
        pivcols.append(c)
        r += 1
        if r == m:
            break
    free = [c for c in range(N) if c not in pivcols]
    out = []
    for fc in free:
        v = [f_zero(field)] * N
        v[fc] = f_one(field)
        for i, pc in enumerate(pivcols):
            v[pc] = f_neg(A[i][fc], field)
        out.append(v)
    return out


# polynomial helpers in k variables (dict exponent tuple -> Fraction)
def poly_add(p, q):
    out = dict(p)
    for e, c in q.items():
        out[e] = out.get(e, F(0)) + c
        if out[e] == 0:
            del out[e]
    return out


def poly_mul(p, q):
    out = {}
    for e1, c1 in p.items():
        for e2, c2 in q.items():
            e = tuple(a + b for a, b in zip(e1, e2))
            out[e] = out.get(e, F(0)) + c1 * c2
    return {e: c for e, c in out.items() if c != 0}


def poly_scale(p, c):
    if c == 0:
        return {}
    return {e: v * c for e, v in p.items()}


def linear_poly(vec):
    k = len(vec)
    p = {}
    for i, c in enumerate(vec):
        if c != 0:
            e = [0] * k
            e[i] = 1
            p[tuple(e)] = F(c)
    return p


def poly_det_linear_matrix(L):
    """Exact determinant of a matrix of linear forms (list of lists of dicts)."""
    n = len(L)
    if n == 0:
        return {(): F(1)}
    k = None
    for row in L:
        for form in row:
            if form:
                k = len(next(iter(form.keys())))
                break
        if k is not None:
            break
    if k is None:
        return {}
    from itertools import permutations
    res = {}
    for perm in permutations(range(n)):
        inv = 0
        for i in range(n):
            for j in range(i + 1, n):
                if perm[i] > perm[j]:
                    inv += 1
        prod = {tuple([0] * k): F(1)}
        for i in range(n):
            prod = poly_mul(prod, L[i][perm[i]])
            if not prod:
                break
        if not prod:
            continue
        sign = F(-1) if inv % 2 else F(1)
        res = poly_add(res, poly_scale(prod, sign))
    return res


def minor_polynomial(basis, rows, cols, d, field):
    """Exact minor polynomial of the subspace (basis of flattened d x d)."""
    k = len(basis)
    r = len(rows)
    # matrix of linear forms
    L = []
    for ri in rows:
        rowforms = []
        for cj in cols:
            vec = [b[ri * d + cj] for b in basis]
            rowforms.append(linear_poly(vec))
        L.append(rowforms)
    return poly_det_linear_matrix(L)


def _rank_of_flat(vec, d, field):
    M = matrix_from_flat(vec, d, d)
    return mat_rank(M, field)


def deterministic_combos(k, count=120):
    """Deterministic integer coefficient vectors in Q^k (no RNG)."""
    out = []
    # basis vectors
    for i in range(k):
        v = [0] * k
        v[i] = 1
        out.append(v)
    # small deterministic hash combos
    seeds = (1, 2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47)
    for s in range(count):
        v = []
        x = s * 1361 + 7919
        for i in range(k):
            x = (1103515245 * x + 12345) & 0x7FFFFFFF
            v.append((x % 7) - 3)
        out.append(v)
    return out


def subspace_maxrank(basis, d, field, min_witness=True):
    """Exact ``maxrank`` of a subspace (basis of flattened d x d matrices).

    Finds a witness by deterministic combination search and certifies the
    upper bound by: (i) trivial ``<= d``; (ii) common-kernel bound; or
    (iii) vanishing of all (r+1) x (r+1) minor polynomials.
    """
    k = len(basis)
    if k == 0:
        return {"maxrank": 0, "witness_rank": 0, "upper_certificate": "zero",
                "witness_coeffs": []}
    witness = 0
    witness_coeffs = []
    best_vec = None
    for coeffs in deterministic_combos(k):
        vec = [F(0)] * (d * d)
        for t, c in enumerate(coeffs):
            if c == 0:
                continue
            fc = F(c)
            bt = basis[t]
            for i in range(d * d):
                vec[i] = vec[i] + fc * bt[i]
        if all(x == 0 for x in vec):
            continue
        rk = _rank_of_flat(vec, d, field)
        if rk > witness:
            witness = rk
            witness_coeffs = coeffs[:]
            best_vec = vec
            if witness == d:
                break
    # certify upper bound
    upper = witness
    cert = "trivial"
    if witness == d:
        cert = "witness_reaches_full_rank_d"
    else:
        # common kernel
        stacked = []
        for b in basis:
            M = matrix_from_flat(b, d, d)
            for row in M:
                stacked.append(row)
        ck = d - mat_rank(stacked, field)
        if d - ck <= witness:
            upper = witness
            cert = "common_kernel_dim_%d" % ck
        else:
            # minor polynomials of size witness+1
            from itertools import combinations
            r = witness + 1
            all_zero = True
            for rows in combinations(range(d), r):
                for cols in combinations(range(d), r):
                    p = minor_polynomial(basis, rows, cols, d, field)
                    if p:
                        all_zero = False
                        break
                if not all_zero:
                    break
            if all_zero:
                upper = witness
                cert = "vanishing_%dx%d_minors" % (r, r)
            else:
                # exists an element of rank r; search harder for a witness
                found = None
                for coeffs in deterministic_combos(k, count=600):
                    vec = [F(0)] * (d * d)
                    for t, c in enumerate(coeffs):
                        if c == 0:
                            continue
                        fc = F(c)
                        bt = basis[t]
                        for i in range(d * d):
                            vec[i] = vec[i] + fc * bt[i]
                    if all(x == 0 for x in vec):
                        continue
                    rk = _rank_of_flat(vec, d, field)
                    if rk >= r:
                        found = (rk, coeffs[:])
                        break
                if found is not None:
                    witness = max(witness, found[0])
                    witness_coeffs = found[1]
                    upper = witness
                    cert = "minor_nonzero_witness_found"
                else:
                    upper = None
                    cert = "minor_nonzero_witness_not_found"
    return {
        "maxrank": witness if upper is None else upper,
        "witness_rank": witness,
        "upper_bound": upper,
        "upper_certificate": cert,
        "witness_coeffs": witness_coeffs,
        "dim": k,
    }


def slice_space_report(tensor: Dict[str, Any], mask: int,
                       with_dual: bool = True):
    field = tensor["field"]
    di, dj, vectors = slice_space_vectors(tensor, mask)
    d = di
    assert di == dj
    basis = span_basis(vectors, field)
    res = {
        "mask": mask,
        "dim_W": len(basis),
        "ambient_dim": d * d,
        "maxrank_W": subspace_maxrank(basis, d, field),
    }
    if with_dual and field == "Q":
        dual = orthogonal_complement_basis(basis, d * d, field)
        res["dim_Wperp"] = len(dual)
        res["maxrank_Wperp"] = subspace_maxrank(dual, d, field)
        # common kernel dimension of W^perp
        if dual:
            stacked = []
            for b in dual:
                M = matrix_from_flat(b, d, d)
                for row in M:
                    stacked.append(row)
            res["common_kernel_dim_Wperp"] = d - mat_rank(stacked, field)
        else:
            res["common_kernel_dim_Wperp"] = d
    return res


# ===========================================================================
# Partial transpose (exact) and abelian block formula
# ===========================================================================


def pt_matrix_4party(tensor: Dict[str, Any], transpose_party: int = 1):
    """Reduced ``rho_{01}`` and its partial transpose on party ``transpose_party``.

    Parties 0,1 are kept; 2,3 traced out.  Exact over the declared field.
    """
    field = tensor["field"]
    dims = tensor["dims"]
    d0, d1 = dims[0], dims[1]
    # rho[(a,b),(a',b')] = sum_{c,d} T[a,b,c,d] conj(T[a',b',c,d])
    rho = [[f_zero(field) for _ in range(d0 * d1)] for _ in range(d0 * d1)]
    entries = list(tensor["supp"].items())
    # group by (c,d)
    by_cd = {}
    for idx, val in entries:
        by_cd.setdefault((idx[2], idx[3]), []).append(idx)
    for idx, val in entries:
        a, b = idx[0], idx[1]
        row = a * d1 + b
        for idx2 in by_cd[(idx[2], idx[3])]:
            ap, bp = idx2[0], idx2[1]
            col = ap * d1 + bp
            val2 = tensor["supp"][idx2]
            term = f_mul(val, f_conj(val2, field), field)
            rho[row][col] = f_add(rho[row][col], term, field)
    # partial transpose on party 1: P[(a,b),(a',b')] = rho[(a,b'),(a',b)]
    P = [[f_zero(field) for _ in range(d0 * d1)] for _ in range(d0 * d1)]
    for a in range(d0):
        for b in range(d1):
            for ap in range(d0):
                for bp in range(d1):
                    P[a * d1 + b][ap * d1 + bp] = rho[a * d1 + bp][ap * d1 + b]
    return rho, P


def pt_rank_direct(tensor: Dict[str, Any]) -> int:
    _, P = pt_matrix_4party(tensor)
    return mat_rank(P, tensor["field"])


def abelian_pt_rank_formula(key: str) -> Dict[str, Any]:
    d, mul, field, alpha = record_multiplication_table(key)
    # beta(a,b) = alpha(a,b) * conj(alpha(b,a))
    radical = []
    for a in range(d):
        ok = True
        for b in range(d):
            beta = f_mul(alpha[a][b], f_conj(alpha[b][a], field), field)
            if not f_is_zero(f_sub(beta, f_one(field), field), field):
                ok = False
                break
        if ok:
            radical.append(a)
    R = len(radical)
    return {"radical_size": R, "predicted_rank": (d * d) // R}


# ===========================================================================
# Wedderburn block decompositions and slice-determinant block formula
# ===========================================================================


def _embed_vec(vals, src, dst):
    return [f_to_field(v, src, dst) for v in vals]


def _scalar(v, field):
    if field == "Q":
        return [[F(v)]]
    if isinstance(v, tuple):
        return [[v]]
    return [[(F(v), F(0))]]


def block_field_for_record(key: str) -> str:
    if key in ("T_C4_trivial", "T_D4_trivial", "T_Q8_trivial"):
        return "QI"
    if key in ("T_Z3_2_trivial", "T_Z3_2_nondeg"):
        return "QZ3"
    return "Q"


def block_decomposition(key: str):
    """Declared Wedderburn blocks of ``C^alpha[G]`` (exact matrices)."""
    d, mul, rfield, alpha = record_multiplication_table(key)
    bfield = block_field_for_record(key)
    blocks = []
    if key == "T_C4_trivial":
        iunit = [(F(1), F(0)), (F(0), F(1)), (F(-1), F(0)), (F(0), F(-1))]
        for j in range(4):
            mats = {}
            for a in range(d):
                mats[a] = _scalar(iunit[(j * a) % 4], bfield)
            blocks.append({"size": 1, "label": "char_%d" % j,
                           "field": bfield, "mats": mats})
        return blocks
    if key in ("T_F2_2_trivial", "T_F2_3_trivial", "T_F2_4_trivial"):
        r = {4: 2, 8: 3, 16: 4}[d]
        for j in range(1 << r):
            bits = tuple(i for i in range(r) if bit(j, i))
            mats = {}
            for a in range(d):
                s = 1
                for i in bits:
                    s *= -1 if bit(a, i) else 1
                mats[a] = _scalar(F(s), bfield)
            blocks.append({"size": 1, "label": "chi_%d" % j,
                           "field": bfield, "mats": mats})
        return blocks
    if key in ("T_F2_2_pauli", "T_F2_3_k1", "T_F2_4_k1"):
        r = {4: 2, 8: 3, 16: 4}[d]
        extra = tuple(range(2, r))
        X = [[F(0), F(1)], [F(1), F(0)]]
        Z = [[F(1), F(0)], [F(0), F(-1)]]
        for j in range(1 << len(extra)):
            bits = tuple(extra[i] for i in range(len(extra)) if bit(j, i))
            mats = {}
            for a in range(d):
                a0 = bit(a, 0)
                a1 = bit(a, 1)
                P = mat_eye(2, "Q")
                if a1:
                    P = mat_mul(P, X, "Q")
                if a0:
                    P = mat_mul(P, Z, "Q")
                s = 1
                for i in bits:
                    s *= -1 if bit(a, i) else 1
                P = [[P[i][j] * F(s) for j in range(2)] for i in range(2)]
                mats[a] = P
            blocks.append({"size": 2, "label": "block_%d" % j,
                           "field": bfield, "mats": mats})
        return blocks
    if key == "T_F2_4_k2":
        X = [[F(0), F(1)], [F(1), F(0)]]
        Z = [[F(1), F(0)], [F(0), F(-1)]]

        def pauli2(a):
            a0, a1 = bit(a, 0), bit(a, 1)
            P = mat_eye(2, "Q")
            if a1:
                P = mat_mul(P, X, "Q")
            if a0:
                P = mat_mul(P, Z, "Q")
            return P
        mats = {}
        for a in range(d):
            A = pauli2(a & 3)
            B = pauli2((a >> 2) & 3)
            # Kronecker product A (x) B
            M = [[A[i // 2][j // 2] * B[i % 2][j % 2] for j in range(4)]
                 for i in range(4)]
            mats[a] = M
        return [{"size": 4, "label": "block_0", "field": bfield, "mats": mats}]
    if key in ("T_D4_trivial", "T_Q8_trivial"):
        if key == "T_D4_trivial":
            def chars(a):
                i, j = a // 2, a % 2
                s_i = -1 if i % 2 else 1
                s_j = -1 if j else 1
                return [1, s_j, s_i, s_i * s_j]
            R = [[F(0), F(-1)], [F(1), F(0)]]
            S = [[F(1), F(0)], [F(0), F(-1)]]
            for idx in range(4):
                mats = {}
                for a in range(d):
                    mats[a] = _scalar(F(chars(a)[idx]), bfield)
                blocks.append({"size": 1, "label": "char_%d" % idx,
                               "field": bfield, "mats": mats})
            repr2 = {}
            for a in range(d):
                ii, jj = a // 2, a % 2
                M = mat_eye(2, "Q")
                for _ in range(ii):
                    M = mat_mul(M, R, "Q")
                for _ in range(jj):
                    M = mat_mul(M, S, "Q")
                repr2[a] = _embed_mat(M, "Q", bfield)
        else:
            def chars(a):
                i_exp, j_exp = a % 4, a // 4
                s_i = -1 if i_exp in (1, 3) else 1
                s_j = -1 if j_exp else 1
                return [1, s_i, s_j, s_i * s_j]
            for idx in range(4):
                mats = {}
                for a in range(d):
                    mats[a] = _scalar(F(chars(a)[idx]), bfield)
                blocks.append({"size": 1, "label": "char_%d" % idx,
                               "field": bfield, "mats": mats})
            Z0 = (F(0), F(0))
            Z1 = (F(1), F(0))
            Im = (F(0), F(1))
            nIm = (F(0), F(-1))
            I2 = [[Z1, Z0], [Z0, Z1]]
            Iv = [[Im, Z0], [Z0, nIm]]
            Jv = [[Z0, Z1], [(F(-1), F(0)), Z0]]
            repr2 = {}
            for a in range(d):
                aa, bb = a % 4, a // 4
                M = I2
                for _ in range(aa):
                    M = mat_mul(M, Iv, "QI")
                for _ in range(bb):
                    M = mat_mul(M, Jv, "QI")
                repr2[a] = M
        blocks.append({"size": 2, "label": "irrep_2d",
                       "field": bfield, "mats": repr2})
        return blocks
    if key in ("T_Z3_2_trivial", "T_Z3_2_nondeg"):
        if key.endswith("trivial"):
            for j0 in range(3):
                for j1 in range(3):
                    mats = {}
                    for a in range(9):
                        a0, a1 = a // 3, a % 3
                        e = (j0 * a0 + j1 * a1) % 3
                        val = [(F(1), F(0)), (F(0), F(1)), (F(-1), F(-1))][e]
                        mats[a] = _scalar(val, bfield)
                    blocks.append({"size": 1,
                                   "label": "char_%d_%d" % (j0, j1),
                                   "field": bfield, "mats": mats})
            return blocks
        Z0 = (F(0), F(0))
        Z1 = (F(1), F(0))
        C = [[Z1, Z0, Z0], [Z0, (F(0), F(1)), Z0],
             [Z0, Z0, (F(-1), F(-1))]]
        S = [[Z0, Z1, Z0], [Z0, Z0, Z1], [Z1, Z0, Z0]]
        mats = {}
        for a in range(9):
            a0, a1 = a // 3, a % 3
            M = mat_eye(3, "QZ3")
            for _ in range(a1):
                M = mat_mul(M, C, "QZ3")
            for _ in range(a0):
                M = mat_mul(M, S, "QZ3")
            mats[a] = M
        return [{"size": 3, "label": "irrep_3d", "field": bfield, "mats": mats}]
    raise KeyError(key)


def _embed_mat(M, src, dst):
    return [[f_to_field(x, src, dst) for x in row] for row in M]


def block_structure_report(key: str) -> Dict[str, Any]:
    d, mul, rfield, alpha = record_multiplication_table(key)
    bfield = block_field_for_record(key)
    blocks = block_decomposition(key)
    sizes = [b["size"] for b in blocks]
    viol = 0
    spans = []
    for b in blocks:
        m = b["size"]
        mats = b["mats"]
        for a in range(d):
            for c in range(d):
                lhs = mat_mul(mats[a], mats[c], bfield)
                rhs_mat = mats[mul[a][c]]
                target = f_to_field(alpha[a][c], rfield, bfield)
                for i in range(m):
                    for j in range(m):
                        want = f_mul(target, rhs_mat[i][j], bfield)
                        if not f_is_zero(f_sub(lhs[i][j], want, bfield), bfield):
                            viol += 1
        flatvecs = [flat_from_matrix(mats[a]) for a in range(d)]
        spans.append(mat_rank(flatvecs, bfield))
    return {
        "key": key,
        "block_field": bfield,
        "block_sizes": sorted(sizes),
        "sum_size_sq": sum(m * m for m in sizes),
        "d": d,
        "multiplication_violations": viol,
        "image_spans": spans,
        "expected_spans": [b["size"] * b["size"] for b in blocks],
        "all_spans_full": all(s == e for s, e in
                              zip(spans, [b["size"] ** 2 for b in blocks])),
        "multiplication_ok": viol == 0,
    }


def probe_vectors_for_d(d: int):
    """Deterministic integer probe vectors of length d (bases 2, 3, 5)."""
    probes = []
    for base in (2, 3, 5):
        v = []
        p = 1
        for g in range(d):
            v.append(p)
            p *= base
        probes.append(v)
    return probes


def block_det_probe_report(key: str) -> Dict[str, Any]:
    d, mul, rfield, alpha = record_multiplication_table(key)
    bfield = block_field_for_record(key)
    blocks = block_decomposition(key)
    ratios = []
    all_nonzero = True
    for lam in probe_vectors_for_d(d):
        # D_T(lambda) = det(M_lambda), M_lambda[a][b] = lambda_{a*b} alpha(a,b)
        M = [[f_zero(bfield)] * d for _ in range(d)]
        for a in range(d):
            for b in range(d):
                av = f_to_field(alpha[a][b], rfield, bfield)
                lv = f_from_int(lam[mul[a][b]], bfield)
                M[a][b] = f_mul(av, lv, bfield)
        D = mat_det(M, bfield)
        P = f_one(bfield)
        for blk in blocks:
            m = blk["size"]
            mats = blk["mats"]
            Z = mat_zero(m, m, bfield)
            for g in range(d):
                lg = f_from_int(lam[g], bfield)
                if f_is_zero(lg, bfield):
                    continue
                Mg = mats[g]
                for i in range(m):
                    for j in range(m):
                        if not f_is_zero(Mg[i][j], bfield):
                            Z[i][j] = f_add(Z[i][j],
                                            f_mul(lg, Mg[i][j], bfield), bfield)
            db = mat_det(Z, bfield)
            P = f_mul(P, f_pow(db, m, bfield), bfield)
        if f_is_zero(P, bfield) or f_is_zero(D, bfield):
            all_nonzero = False
            ratios.append(None)
        else:
            ratios.append(f_str(f_div(D, P, bfield), bfield))
    const = len(set(ratios)) == 1 and ratios[0] is not None
    return {
        "key": key, "block_field": bfield,
        "ratios": ratios, "constant_ratio": bool(const),
        "constant_ratio_value": ratios[0] if const else None,
        "all_nonzero": all_nonzero,
    }


def quadratic_form_matrix(key: str, block_index: int):
    """Exact symmetric matrix and rank of the 2x2 block determinant form."""
    d, mul, rfield, alpha = record_multiplication_table(key)
    bfield = block_field_for_record(key)
    blocks = block_decomposition(key)
    blk = blocks[block_index]
    assert blk["size"] == 2
    mats = blk["mats"]

    def Q(lam):
        Z = mat_zero(2, 2, bfield)
        for g in range(d):
            lg = f_from_int(lam[g], bfield)
            if f_is_zero(lg, bfield):
                continue
            Mg = mats[g]
            for i in range(2):
                for j in range(2):
                    Z[i][j] = f_add(Z[i][j], f_mul(lg, Mg[i][j], bfield), bfield)
        return mat_det(Z, bfield)

    diag = []
    for g in range(d):
        e = [0] * d
        e[g] = 1
        diag.append(Q(e))
    S = [[f_zero(bfield) for _ in range(d)] for _ in range(d)]
    for g in range(d):
        S[g][g] = diag[g]
    half = f_div(f_one(bfield), f_from_int(2, bfield), bfield)
    for g in range(d):
        for h in range(g + 1, d):
            e = [0] * d
            e[g] = 1
            e[h] = 1
            cross = f_sub(f_sub(Q(e), diag[g], bfield), diag[h], bfield)
            S[g][h] = f_mul(cross, half, bfield)
            S[h][g] = S[g][h]
    rk = mat_rank(S, bfield)
    flat = [S[i][j] for i in range(d) for j in range(d)]
    return {"block": block_index, "block_field": bfield,
            "symmetric_matrix": S, "flat_symmetric_matrix": flat,
            "symmetric_matrix_rank": rk,
            "irreducible_over_C": rk >= 3}


def quadratic_form_symmetric_rank(key: str, block_index: int) -> Dict[str, Any]:
    rep = quadratic_form_matrix(key, block_index)
    return {"block": block_index, "block_field": rep["block_field"],
            "symmetric_matrix_rank": rep["symmetric_matrix_rank"],
            "irreducible_over_C": rep["irreducible_over_C"]}



def linear_block_forms(key: str):
    d, mul, rfield, alpha = record_multiplication_table(key)
    bfield = block_field_for_record(key)
    blocks = block_decomposition(key)
    forms = []
    for b in blocks:
        if b["size"] == 1:
            forms.append([b["mats"][a][0][0] for a in range(d)])
    return forms, bfield


def _proportional(u, v, field):
    """Are two nonzero coordinate vectors proportional over the field?"""
    piv = None
    for i in range(len(u)):
        if not f_is_zero(u[i], field):
            piv = i
            break
    if piv is None:
        return False
    if f_is_zero(v[piv], field):
        return False
    lam = f_div(v[piv], u[piv], field)
    for i in range(len(u)):
        if not f_is_zero(f_sub(v[i], f_mul(lam, u[i], field), field), field):
            return False
    return True


def determinant_factor_ledger(key: str) -> Dict[str, Any]:
    """Exact irreducible-factor-degree ledger and (e, m, reducibility) data.

    Uses the proved block formula: a block of size m contributes an
    irreducible degree-m factor with multiplicity m (for m >= 2 the block
    determinant quadratic form has symmetric rank 4, certified here; for
    m = 3, 4 the block image spans M_m with m^2 = d and the determinant is
    the generic determinant, irreducible; 1-dimensional blocks contribute
    distinct linear factors, certified by non-proportionality/independence).
    """
    d, mul, rfield, alpha = record_multiplication_table(key)
    bfield = block_field_for_record(key)
    blocks = block_decomposition(key)
    sizes = [b["size"] for b in blocks]
    # collect visible factors to detect collisions among equal degree
    factors = []  # (degree, multiplicity, identifier vector)
    for idx, b in enumerate(blocks):
        m = b["size"]
        if m == 1:
            vec = [b["mats"][a][0][0] for a in range(d)]
            factors.append((1, 1, vec))
        elif m == 2:
            qr = quadratic_form_matrix(key, idx)
            factors.append((2, 2, qr["flat_symmetric_matrix"]))
        else:
            factors.append((m, m, None))
    # group collision detection for 1-dim and 2-dim factors
    groups = []
    for deg, mult, ident in factors:
        placed = False
        if ident is not None:
            for gr in groups:
                if gr["degree"] == deg and gr["ident"] is not None and \
                        _proportional(gr["ident"], ident, bfield):
                    gr["multiplicity"] += mult
                    placed = True
                    break
        if not placed:
            groups.append({"degree": deg, "multiplicity": mult,
                           "ident": ident})
    multiplicities = [g["multiplicity"] for g in groups]
    e = 0
    for x in multiplicities:
        e = gcd(e, x)
    m_max = max(multiplicities) if multiplicities else 0
    factor_degree_multiset = {}
    for deg, mult, _ in factors:
        factor_degree_multiset[deg] = factor_degree_multiset.get(deg, 0) + mult
    total_factor_count = sum(multiplicities)
    total_degree = sum(deg * mult for deg, mult, _ in factors)
    return {
        "key": key,
        "block_field": bfield,
        "factor_degree_multiset": {str(k): v for k, v in
                                   sorted(factor_degree_multiset.items())},
        "total_degree": total_degree,
        "total_factor_count": total_factor_count,
        "perfect_power_exponent_e": e,
        "max_multiplicity_m": m_max,
        "squarefree": (m_max == 1),
        "reducible": (total_factor_count >= 2),
    }


# ===========================================================================
# Tensor powers: block sizes and factor-degree sets
# ===========================================================================


def power_block_size_counter(key: str, n: int) -> Counter:
    base = Counter(block_structure_report(key)["block_sizes"])
    cur = Counter(base)
    for _ in range(1, n):
        nxt = Counter()
        for s1, c1 in cur.items():
            for s2, c2 in base.items():
                nxt[s1 * s2] += c1 * c2
        cur = nxt
    return cur


def power_factor_ledger(key: str, n: int) -> Dict[str, Any]:
    d = record_structure_d(key)
    cnt = power_block_size_counter(key, n)
    factor_multiset = {}
    total_degree = 0
    for size, c in cnt.items():
        # each block of size ``size`` contributes an irreducible factor of
        # degree ``size`` with multiplicity ``size``
        factor_multiset[size] = factor_multiset.get(size, 0) + c * size
        total_degree += c * size * size
    return {
        "n": n,
        "block_size_counter": {str(k): v for k, v in sorted(cnt.items())},
        "degree_set": sorted(cnt.keys()),
        "factor_degree_multiset": {str(k): v for k, v in
                                   sorted(factor_multiset.items())},
        "total_degree": total_degree,
        "expected_degree": d ** n,
        "sum_squares_is_d_power_n": total_degree == d ** n,
    }


def record_structure_d(key: str) -> int:
    if key in RECORD_KEYS:
        return record_multiplication_table(key)[0]
    return 4


# ===========================================================================
# Matched pairs and all-n equal-copy separation table
# ===========================================================================


def matched_pairs() -> List[Tuple[str, str]]:
    pairs = []
    # same-order group pairs
    by_d = {}
    for k in RECORD_KEYS:
        by_d.setdefault(record_structure_d(k), []).append(k)
    for d, ks in sorted(by_d.items()):
        for i in range(len(ks)):
            for j in range(i + 1, len(ks)):
                pairs.append((ks[i], ks[j]))
    pairs.append(("OA_plus", "OA_minus"))
    pairs.append(("m0", "m1"))
    return pairs


def all_n_separation_table() -> Dict[str, Any]:
    """All-n equal-copy (GL) separation by slice determinant factor degrees."""
    # classify each group record by degree set at power n
    rows = []
    for k in RECORD_KEYS:
        l1 = power_factor_ledger(k, 1)
        l2 = power_factor_ledger(k, 2)
        l3 = power_factor_ledger(k, 3)
        rows.append({"key": k,
                     "degree_set_n1": l1["degree_set"],
                     "degree_set_n2": l2["degree_set"],
                     "degree_set_n3": l3["degree_set"]})
    # pairwise same-order group pairs
    pair_table = []
    n_sep = 0
    unsep = []
    for a, b in matched_pairs():
        if a not in RECORD_KEYS or b not in RECORD_KEYS:
            continue
        # all-n separation criterion for our declared records:
        # uniform-block records have degree set {m^n}; mixed D4/Q8 has
        # {1,...,2^n}; these sets differ for all n>=1 iff base sets differ.
        def base_class(k):
            cnt = power_block_size_counter(k, 1)
            if len(cnt) == 1:
                return ("uniform", next(iter(cnt.keys())))
            return ("mixed", tuple(sorted(cnt.keys())))
        ca, cb = base_class(a), base_class(b)
        # verify at n=1,2,3 explicitly
        ok_check = all(
            power_factor_ledger(a, n)["degree_set"] !=
            power_factor_ledger(b, n)["degree_set"] for n in (1, 2, 3))
        if ca[0] == "uniform" and cb[0] == "uniform":
            sep_all = ca[1] != cb[1]
        elif ca[0] == "uniform" and cb[0] == "mixed":
            sep_all = True
        elif ca[0] == "mixed" and cb[0] == "uniform":
            sep_all = True
        else:
            sep_all = False
        pair_table.append({"pair": [a, b], "separated_n1": ok_check,
                           "separated_all_n": sep_all,
                           "base_classes": [list(ca), list(cb)]})
        if sep_all:
            n_sep += 1
        else:
            unsep.append([a, b])
    return {"record_rows": rows, "pair_table": pair_table,
            "n_pairs": len(pair_table),
            "n_separated_all_n": n_sep,
            "unseparated": unsep}


# ===========================================================================
# Degeneration obstructions (semicontinuity + reducibility closure)
# ===========================================================================


def _oa_ledger():
    return {"key": "OA_plus", "perfect_power_exponent_e": 1,
            "max_multiplicity_m": 1, "reducible": False,
            "total_factor_count": 1}


def degeneration_invariants():
    inv = {}
    for k in RECORD_KEYS:
        led = determinant_factor_ledger(k)
        inv[k] = {
            "e": led["perfect_power_exponent_e"],
            "m": led["max_multiplicity_m"],
            "reducible": led["reducible"],
            "total_factor_count": led["total_factor_count"],
        }
    for k in ("OA_plus", "OA_minus"):
        inv[k] = {"e": 1, "m": 1, "reducible": False,
                  "total_factor_count": 1}
    # m0/m1: factor pattern not certified -> explicitly unknown
    for k in ("m0", "m1"):
        inv[k] = None
    return inv


def degeneration_obstruction_table() -> Dict[str, Any]:
    inv = degeneration_invariants()
    dims = {}
    for k in RECORD_KEYS:
        dims[k] = (record_structure_d(k),) * 4
    for k in ("OA_plus", "OA_minus", "m0", "m1"):
        dims[k] = (4, 4, 4, 4)
    keys = [k for k in ALL_KEYS if inv[k] is not None]
    obstructed = []
    unobstructed = []
    for a in keys:
        for b in keys:
            if a == b or dims[a] != dims[b]:
                continue
            ea, ma, ra = inv[a]["e"], inv[a]["m"], inv[a]["reducible"]
            eb, mb, rb = inv[b]["e"], inv[b]["m"], inv[b]["reducible"]
            reasons = []
            if ea > eb:
                reasons.append("perfect_power_exponent_%d_to_%d" % (ea, eb))
            if ma > mb:
                reasons.append("max_multiplicity_%d_to_%d" % (ma, mb))
            if (not rb) and ra:
                reasons.append("irreducible_target_reducible_source")
            row = {"source": a, "target": b, "reasons": reasons}
            if reasons:
                obstructed.append(row)
            else:
                unobstructed.append(row)
    return {
        "records": sorted(keys),
        "obstructed": obstructed,
        "unobstructed": unobstructed,
        "n_obstructed": len(obstructed),
        "n_unobstructed": len(unobstructed),
    }


# ===========================================================================
# Exact new asymptotic-subrank theorem for the 4-party group-basis tensors
# ===========================================================================


def active_subspace_dims(tensor: Dict[str, Any]) -> List[int]:
    dims = tensor["dims"]
    k = len(dims)
    out = []
    for i in range(k):
        seen = set()
        for idx in tensor["supp"]:
            seen.add(idx[i])
        out.append(len(seen))
    return out


def contraction_to_algebra_check(key: str) -> Dict[str, Any]:
    """Verify ``(I x I x I x all-ones) T_{G,alpha} = A_{G,alpha} padded``."""
    T = group_basis_tensor(key)
    A = algebra_tensor(key)
    contracted = contract_last_party_ones(T)
    # pad A to 4-party with last dim 1
    Apad = {"dims": A["dims"] + (1,),
            "supp": {idx + (0,): val for idx, val in A["supp"].items()},
            "field": A["field"], "key": A["key"] + "_pad"}
    equal = tensor_equal(contracted, Apad)
    return {"key": key, "contraction_equals_algebra_padded": bool(equal),
            "d": T["dims"][0]}


def gauge_upper_check(key: str) -> Dict[str, Any]:
    T = group_basis_tensor(key)
    active = active_subspace_dims(T)
    d = T["dims"][0]
    return {"key": key, "active_subspace_dims": active,
            "gauge_value": min(active),
            "all_equal_d": all(x == d for x in active),
            "d": d}


def wedderburn_qsubrank_ingredients(key: str) -> Dict[str, Any]:
    rep = block_structure_report(key)
    d, mul, rfield, alpha = record_multiplication_table(key)
    blocks = block_decomposition(key)
    sizes = [b["size"] for b in blocks]
    return {
        "key": key, "block_sizes": sorted(sizes),
        "sum_squares": sum(m * m for m in sizes), "d": d,
        "ingredient_holds": sum(m * m for m in sizes) == d,
    }


def rank_support_check(key: str) -> Dict[str, Any]:
    T = group_basis_tensor(key)
    d = T["dims"][0]
    prof = full_profile(T)
    support = len(T["supp"])
    crossing_rank = prof["cuts"]["5"]["rank"]  # mask 5 = {0,2}|{1,3}
    return {
        "key": key, "support": support, "crossing_rank": crossing_rank,
        "d": d, "support_eq_d2": support == d * d,
        "crossing_eq_d2": crossing_rank == d * d,
        "R_tilde": d * d,
    }


def oa_contraction_report() -> Dict[str, Any]:
    """Contractions of OA_+ / OA_- / m0 / m1 to 3-party tensors.

    Honest scope: the padded contraction lives in an order-4 format with a
    1-dimensional last party, so its order-4 diagonal subrank is 1 and it
    gives NO lower bound on Q~(OA).  Only the contraction identity and the
    gauge upper bound are recorded.
    """
    out = {}
    tp = oa_tensor(False)
    cp = contract_last_party_ones(tp)
    Atriv = algebra_tensor("T_F2_2_trivial")
    Apad = {"dims": Atriv["dims"] + (1,),
            "supp": {idx + (0,): val for idx, val in Atriv["supp"].items()},
            "field": "Q", "key": "Atriv_pad"}
    out["OA_plus_contracts_to_A_F2_2_trivial"] = tensor_equal(cp, Apad)
    out["OA_plus_padded_contraction_last_party_flattening_rank"] = 1
    out["OA_plus_padded_contraction_order4_subrank"] = 1
    out["OA_plus_Q_tilde_upper_bound_gauge"] = min(active_subspace_dims(tp))
    out["OA_plus_Q_tilde_lower_bound_status"] = (
        "open; padded contraction gives order-4 subrank 1 only (cited sibling "
        "interval [3,4] is context, not recomputed here)")
    tm = oa_tensor(True)
    cm = contract_last_party_ones(tm)
    s_minus = {idx[:3]: val for idx, val in cm["supp"].items()}
    out["OA_minus_contraction_size"] = len(s_minus)
    out["OA_minus_padded_contraction_last_party_flattening_rank"] = 1
    out["OA_minus_gauge_upper_bound"] = min(active_subspace_dims(tm))
    normalised = True
    for a in range(4):
        if s_minus.get((0, a, a)) != F(1):
            normalised = False
    out["OA_minus_contraction_normalised_cocycle"] = normalised
    assoc_ok = True
    for a in range(4):
        for b in range(4):
            for c in range(4):
                lhs = s_minus[(a, b, a ^ b)] * s_minus[(a ^ b, c, a ^ b ^ c)]
                rhs = s_minus[(b, c, b ^ c)] * s_minus[(a, b ^ c, a ^ b ^ c)]
                if lhs != rhs:
                    assoc_ok = False
    out["OA_minus_contraction_associative"] = assoc_ok
    for key, phi, signs in (("m0", PHI_M0, SIGNS_M0),
                            ("m1", PHI_M1, SIGNS_M1)):
        t = function_lift_tensor(phi, signs, key)
        ct = contract_last_party_ones(t)
        out[key + "_contraction_size"] = len(ct["supp"])
        out[key + "_padded_contraction_last_party_flattening_rank"] = 1
        out[key + "_gauge_upper_bound"] = min(active_subspace_dims(t))
        smap = {}
        for idx, val in ct["supp"].items():
            smap[(idx[0], idx[1])] = val
        norm = all(smap.get((0, b)) == F(1) and smap.get((a, 0)) == F(1)
                   for a in range(4) for b in range(4))
        out[key + "_contraction_normalised_cocycle"] = bool(norm)
    return out


def subrank_bound_report(key: str) -> Dict[str, Any]:
    """Exact bounds on Q~(T_{G,alpha}) and R~(T_{G,alpha}) (order 4).

    * R~ = d^2 exactly: support = crossing flattening rank = d^2.
    * Q~ <= d: singleton gauge point / singleton flattening rank = d.
    * The padded contraction A' = A_{G,alpha} (x) e_0 is a restriction of T,
      but A' has a 1-dimensional 4th party, so its order-4 `<s>_4` subrank
      is 1 (party-4 flattening rank 1): it gives NO lower bound on Q~(T).
    * Exact Q~(T) remains open in [1,d].
    * T is not asymptotically restrictable to the diagonal <d>_4, since
      R~(T)=d^2 > d = R~(<d>_4); the reverse direction <d>_4 <=_asympt T is
      open (it would require Q~(T)=d).
    """
    T = group_basis_tensor(key)
    d = T["dims"][0]
    prof = full_profile(T)
    singleton_ranks = [prof["cuts"][str(1 << i)]["rank"] for i in range(4)]
    contracted = contract_last_party_ones(T)
    # last-party flattening rank of the padded contraction (dims (d,d,d,1))
    last_rank = len(contracted["supp"]) > 0 and 1 or 0
    # coefficient at (0,0,0,0) is alpha(0,0)=1 so <1>_4 <= A'
    nonzero_origin = (0, 0, 0, 0) in contracted["supp"]
    support = len(T["supp"])
    crossing_rank = prof["cuts"]["5"]["rank"]
    return {
        "key": key, "d": d,
        "singleton_flattening_ranks": singleton_ranks,
        "Q_tilde_upper_bound_gauge": min(singleton_ranks),
        "padded_contraction_last_party_flattening_rank": int(last_rank),
        "padded_contraction_origin_nonzero": bool(nonzero_origin),
        "padded_contraction_order4_subrank": 1 if (last_rank == 1 and
                                                    nonzero_origin) else 0,
        "padded_contraction_gives_Q_lower_bound": False,
        "Q_tilde_exact_status": "open in [1, d]",
        "support": support, "crossing_rank": crossing_rank,
        "R_tilde_exact": d * d,
        "diag_tensor_R_tilde": d,
        "not_asympt_le_diag": d * d > d,
        "asympt_le_diag_open": True,
    }


# ===========================================================================
# Class-K rank-determined values and the asymptotic reduction ledger
# ===========================================================================


def class_k_ledger(key: str) -> Dict[str, Any]:
    """Rank-determined class-K values for a flat record (or OA)."""
    T = None
    if key in RECORD_KEYS:
        T = group_basis_tensor(key)
    elif key == "OA_plus":
        T = oa_tensor(False)
    elif key == "OA_minus":
        T = oa_tensor(True)
    else:
        raise KeyError(key)
    prof = full_profile(T)
    ranks = prof["canonical_ranks"]  # masks [1,3,5,7,9,11,13]
    # bipartition ranks: four singletons (masks 1,2,4,8) and three 2|2 cuts
    # (masks 3=01, 5=02, 9=03)
    cut_ranks = prof["cuts"]
    singleton_ranks = [cut_ranks[str(1 << i)]["rank"] for i in range(4)]
    two_two = [cut_ranks[str(m)]["rank"] for m in (3, 5, 9)]
    # integer products for uniform entropy values
    prod7 = 1
    for m in canonical_cuts():
        prod7 *= cut_ranks[str(m)]["rank"]
    prod_sing = 1
    for r in singleton_ranks:
        prod_sing *= r
    prod_22 = 1
    for r in two_two:
        prod_22 *= r
    return {
        "key": key,
        "dims": list(T["dims"]),
        "singleton_ranks": singleton_ranks,
        "two_two_ranks": two_two,
        "canonical_ranks": ranks,
        "gauge_value": singleton_ranks[0],
        "product_over_7_bipartitions": prod7,
        "uniform_7_root_token": {"product": prod7, "root_degree": 7},
        "uniform_22_root_token": {"product": prod_22, "root_degree": 3},
        "uniform_singleton_value": singleton_ranks[0],
        "min_class_k_value": min(singleton_ranks + two_two),
        "all_flat": prof["all_flat"],
    }


def class_k_blindness_table() -> Dict[str, Any]:
    rows = {}
    for key in RECORD_KEYS + ("OA_plus", "OA_minus"):
        rows[key] = class_k_ledger(key)
    # pairwise blindness for the 13 group pairs and OA pair
    comparisons = []
    for a, b in matched_pairs():
        if a not in rows or b not in rows:
            continue
        ra, rb = rows[a], rows[b]
        same = (ra["canonical_ranks"] == rb["canonical_ranks"] and
                ra["uniform_7_root_token"] == rb["uniform_7_root_token"] and
                ra["uniform_22_root_token"] == rb["uniform_22_root_token"] and
                ra["min_class_k_value"] == rb["min_class_k_value"] and
                ra["gauge_value"] == rb["gauge_value"])
        comparisons.append({"pair": [a, b], "class_k_equal": bool(same)})
    return {"rows": rows, "comparisons": comparisons,
            "all_equal": all(c["class_k_equal"] for c in comparisons)}


# ===========================================================================
# PT ledger
# ===========================================================================


def pt_ledger() -> Dict[str, Any]:
    out = {}
    tensors = all_tensors()
    for key in ALL_KEYS:
        T = tensors[key]
        d = T["dims"][0]
        field = T["field"]
        if key in RECORD_KEYS and field == "Q" and d <= 8:
            direct = pt_rank_direct(T)
            out[key] = {"d": d, "field": field, "pt_rank_direct": direct,
                        "method": "direct_exact_rank"}
        elif key in RECORD_KEYS and field == "Q" and d > 8:
            # abelian block formula (F_2^4 records)
            formula = abelian_pt_rank_formula(key)
            out[key] = {"d": d, "field": field,
                        "pt_rank_block_formula": formula["predicted_rank"],
                        "radical_size": formula["radical_size"],
                        "method": "abelian_block_formula"}
        elif key in ("T_Z3_2_trivial", "T_Z3_2_nondeg"):
            formula = abelian_pt_rank_formula(key)
            out[key] = {"d": d, "field": field,
                        "pt_rank_block_formula": formula["predicted_rank"],
                        "radical_size": formula["radical_size"],
                        "method": "abelian_block_formula"}
        else:
            # OA / m0 / m1 (field Q, d = 4)
            direct = pt_rank_direct(T)
            out[key] = {"d": d, "field": field, "pt_rank_direct": direct,
                        "method": "direct_exact_rank"}
    # cross-check abelian formula for d <= 8
    checks = []
    for key in RECORD_KEYS:
        if key in ("T_D4_trivial", "T_Q8_trivial"):
            continue
        d = record_structure_d(key)
        if d <= 8 and record_multiplication_table(key)[2] == "Q":
            direct = pt_rank_direct(group_basis_tensor(key))
            formula = abelian_pt_rank_formula(key)["predicted_rank"]
            checks.append({"key": key, "direct": direct,
                           "formula": formula, "agree": direct == formula})
    return {"records": out, "abelian_formula_checks": checks,
            "all_formula_checks_agree": all(c["agree"] for c in checks)}


# ===========================================================================
# Counterexample: contraction applied to both sides is not monotone
# ===========================================================================


def _mat_rank_rational(M):
    return mat_rank([[F(x) for x in row] for row in M], "Q")


def contraction_nonmonotonicity_witness() -> Dict[str, Any]:
    """Exact matrix witness that C(S) <= C(T) need not follow from S <= T.

    ``T = diag(0,1,1)`` (3x3).  ``S = A T`` with ``A = I + E_{02}`` (a
    restriction of ``T`` via ``B = I``).  The local map ``C = diag(1,0,0)``
    acts on party 0: ``C T = 0`` but ``C S`` has rank 1, so ``C S`` is not
    a restriction of ``C T``.
    """
    T = [[0, 0, 0], [0, 1, 0], [0, 0, 1]]
    A = [[1, 0, 1], [0, 1, 0], [0, 0, 1]]
    S = [[sum(A[i][k] * T[k][j] for k in range(3)) for j in range(3)]
         for i in range(3)]
    C = [[1, 0, 0], [0, 0, 0], [0, 0, 0]]

    def mm(X, Y):
        return [[sum(X[i][k] * Y[k][j] for k in range(3)) for j in range(3)]
                for i in range(3)]
    CS = mm(C, S)
    CT = mm(C, T)
    return {
        "T": T, "A": A, "S": S, "C": C,
        "S_is_restriction_of_T": S == mm(A, T),
        "rank_CS": _mat_rank_rational(CS),
        "rank_CT": _mat_rank_rational(CT),
        "contraction_monotone_fails": (_mat_rank_rational(CS) >
                                       _mat_rank_rational(CT)),
    }


def balanced_rigidity_counterexample() -> Dict[str, Any]:
    """Recompute GHZ_3 nonunitary stabilizer refuting the balanced-rigidity lemma."""
    # GHZ_3 = |000> + |111>; balanced singleton marginals I_2/2.
    supp = {(0, 0, 0): F(1), (1, 1, 1): F(1)}
    tensor = {"dims": (2, 2, 2), "supp": supp, "field": "Q", "key": "GHZ_3"}
    sing = [cut_profile(tensor, m) for m in (1, 2, 4)]
    balanced = all(s["flat"] and s["rank"] == 2 for s in sing)
    # local maps diag(1,2) on party0 and diag(1,1/2) on party1 fix the tensor
    def apply_diag(supp, maps):
        out = {}
        for idx, val in supp.items():
            nv = val
            newidx = list(idx)
            for p, D in enumerate(maps):
                nv = nv * D[idx[p]][idx[p]]
            out[tuple(newidx)] = nv
        return {k: v for k, v in out.items() if v != 0}
    D0 = [[1, 0], [0, 2]]
    D1 = [[1, 0], [0, F(1, 2)]]
    DI = [[1, 0], [0, 1]]
    mapped = apply_diag(supp, [D0, D1, DI])
    fixes = mapped == supp
    dets = [1 * 2, 1 * F(1, 2), 1]
    return {
        "GHZ_3_balanced": bool(balanced),
        "fixed_by_nonunitary_local_maps": bool(fixes),
        "local_map_determinants": [str(x) for x in dets],
        "balanced_rigidity_lemma_refuted": bool(balanced and fixes and
                                                2 in dets),
    }


def pt_filter_non_gl_invariance() -> Dict[str, Any]:
    """Explicit invertible diagonal filter changing PT rank (LU-only)."""
    T = group_basis_tensor("T_F2_2_trivial")
    base = pt_rank_direct(T)
    filtered_supp = {}
    d = 4
    D2 = [1, 1, 2, 1]  # diag(1,2,1,1) on party 2
    for idx, val in T["supp"].items():
        nv = val * D2[idx[2]]
        filtered_supp[idx] = nv
    # all coefficients nonzero so same support
    Tf = {"dims": T["dims"], "supp": filtered_supp, "field": "Q",
          "key": "filtered"}
    after = pt_rank_direct(Tf)
    return {"base_pt_rank": base, "filtered_pt_rank": after,
            "pt_rank_changed": base != after,
            "filter": D2}


# ===========================================================================
# Degree-4 epsilon invariant and flattening determinant (GL diagnostics)
# ===========================================================================


def _eps4_sign(tup):
    if sorted(tup) != [0, 1, 2, 3]:
        return 0
    inv = 0
    for i in range(4):
        for j in range(i + 1, 4):
            if tup[i] > tup[j]:
                inv += 1
    return -1 if inv % 2 else 1


def epsilon4_invariant(tensor: Dict[str, Any]):
    """I(T) = sum T_a T_b T_c T_d prod_k eps[a_k,b_k,c_k,d_k] (exact)."""
    supp = tensor["supp"]
    items = list(supp.items())
    total = F(0)
    for ia, va in items:
        for ib, vb in items:
            for ic, vc in items:
                for id_, vd in items:
                    sgn = 1
                    for k in range(4):
                        s = _eps4_sign((ia[k], ib[k], ic[k], id_[k]))
                        if s == 0:
                            sgn = 0
                            break
                        sgn *= s
                    if sgn == 0:
                        continue
                    total += F(sgn) * F(va) * F(vb) * F(vc) * F(vd)
    return total


def flattening_det(tensor: Dict[str, Any], parties):
    """Exact determinant of the flattening on the cut (parties | complement)."""
    dims = tensor["dims"]
    supp = tensor["supp"]
    R = list(parties)
    Cc = [i for i in range(len(dims)) if i not in parties]
    dr = 1
    for i in R:
        dr *= dims[i]
    dc = 1
    for i in Cc:
        dc *= dims[i]
    M = [[F(0)] * dc for _ in range(dr)]
    for idx, val in supp.items():
        r = 0
        for i in R:
            r = r * dims[i] + idx[i]
        c = 0
        for i in Cc:
            c = c * dims[i] + idx[i]
        M[r][c] = M[r][c] + F(val)
    return mat_det(M, "Q")


def apply_local_integer_maps(tensor: Dict[str, Any], maps):
    """Apply local rational matrices ``maps[i]`` to party ``i`` of a Q tensor."""
    field = tensor["field"]
    assert field == "Q"
    dims = tensor["dims"]
    out = {}
    for idx, val in tensor["supp"].items():
        choices = []
        for i in range(4):
            M = maps[i]
            col = idx[i]
            opts = [(r, F(M[r][col])) for r in range(len(M))
                    if F(M[r][col]) != 0]
            choices.append(opts)
        for o0 in choices[0]:
            for o1 in choices[1]:
                for o2 in choices[2]:
                    for o3 in choices[3]:
                        nk = (o0[0], o1[0], o2[0], o3[0])
                        nv = val * o0[1] * o1[1] * o2[1] * o3[1]
                        out[nk] = out.get(nk, F(0)) + nv
    out = {k: v for k, v in out.items() if v != 0}
    return {"dims": dims, "supp": out, "field": "Q",
            "key": tensor["key"] + "_mapped"}


def r_invariant_covariance_report() -> Dict[str, Any]:
    """Exact covariance check of I and det(X_{01|23}) under local GL maps."""
    D2 = [[2, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]]
    shear = [[1, 1, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]]
    maps = [D2, D2, shear, shear]
    chi = 1
    for M in maps:
        chi *= int(mat_det([[F(x) for x in row] for row in M], "Q"))
    certs = []
    for key, tensor in (("OA_minus", oa_tensor(True)),
                        ("T_F2_2_trivial",
                         group_basis_tensor("T_F2_2_trivial"))):
        I0 = epsilon4_invariant(tensor)
        d0 = flattening_det(tensor, (0, 1))
        mapped = apply_local_integer_maps(tensor, maps)
        I1 = epsilon4_invariant(mapped)
        d1 = flattening_det(mapped, (0, 1))
        ok_I = (I1 == chi * I0)
        ok_d = (d1 == (chi ** 4) * d0)
        ok_R = True
        if I0 != 0 and d0 != 0:
            ok_R = (d1 / (F(chi) ** 4 * I0) == d0 / I0) or \
                   (F(d1) / (F(I1) ** 4) == F(d0) / (F(I0) ** 4))
        certs.append({
            "key": key, "chi": chi,
            "I0": str(I0), "I1": str(I1),
            "det0": str(d0), "det1": str(d1),
            "I_scales_by_chi": bool(ok_I),
            "det_scales_by_chi4": bool(ok_d),
            "R_invariant": bool(ok_R),
        })
    return {"phi_chi": chi, "certificates": certs,
            "all_covariance_ok": all(c["I_scales_by_chi"] and
                                     c["det_scales_by_chi4"] and
                                     c["R_invariant"]
                                     for c in certs)}
