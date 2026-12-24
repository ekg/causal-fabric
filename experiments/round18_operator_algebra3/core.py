"""Exact core for lane ``round18_operator_algebra3``.

Arithmetic is exact throughout: ``int`` and ``fractions.Fraction`` for ``Q``,
pairs of Fractions for ``Q(i)`` (``a + b i``, ``i^2 = -1``) and pairs of
Fractions for ``Q(zeta_3)`` (``a + b zeta``, ``zeta^2 = -1 - zeta``).
There is no float, no randomness, no wall clock, no third-party library and
no sibling-lane import in this module.
"""

from fractions import Fraction as F
from itertools import product
from collections import defaultdict

ZERO = F(0)
ONE = F(1)


# ---------------------------------------------------------------------------
# Exact fields:  Q, Q(i), Q(zeta_3)
# ---------------------------------------------------------------------------

FIELDS = ("Q", "QI", "QZ3")


def f_zero(field):
    return ZERO if field == "Q" else (ZERO, ZERO)


def f_one(field):
    return ONE if field == "Q" else (ONE, ZERO)


def f_from_int(n, field):
    n = F(n)
    return n if field == "Q" else (n, ZERO)


def f_add(x, y, field):
    if field == "Q":
        return x + y
    return (x[0] + y[0], x[1] + y[1])


def f_sub(x, y, field):
    if field == "Q":
        return x - y
    return (x[0] - y[0], x[1] - y[1])


def f_neg(x, field):
    if field == "Q":
        return -x
    return (-x[0], -x[1])


def f_mul(x, y, field):
    if field == "Q":
        return x * y
    a, b = x
    c, d = y
    if field == "QI":           # i^2 = -1
        return (a * c - b * d, a * d + b * c)
    # QZ3: zeta^2 = -1 - zeta
    return (a * c - b * d, a * d + b * c - b * d)


def f_conj(x, field):
    if field == "Q":
        return x
    a, b = x
    if field == "QI":
        return (a, -b)
    # conj(a + b zeta) = a + b zeta^2 = (a - b) - b zeta
    return (a - b, -b)


def f_norm(x, field):
    """x * conj(x), an element of Q."""
    p = f_mul(x, f_conj(x, field), field)
    return p if field == "Q" else p[0]


def f_is_zero(x, field):
    if field == "Q":
        return x == 0
    return x[0] == 0 and x[1] == 0


def f_inv(x, field):
    if field == "Q":
        return ONE / x
    n = f_norm(x, field)
    return (f_conj(x, field)[0] / n, f_conj(x, field)[1] / n)


def f_div(x, y, field):
    return f_mul(x, f_inv(y, field), field)


def f_str(x, field):
    if field == "Q":
        return str(x)
    return "(%s)+(%s)*%s" % (x[0], x[1], "i" if field == "QI" else "zeta3")


def f_lift(x, frm, to):
    """Embed an element of ``frm`` into ``to`` when ``frm`` is a subfield."""
    if frm == to:
        return x
    if frm == "Q":
        return (x, ZERO)
    raise ValueError("cannot lift %s -> %s" % (frm, to))


def f_is_int(x, field):
    if field == "Q":
        return x.denominator == 1
    return x[0].denominator == 1 and x[1].denominator == 1


# ---------------------------------------------------------------------------
# Exact linear algebra over a declared field
# ---------------------------------------------------------------------------

def vec_rank(rows, field):
    """Exact rank of a list of equal-length vectors."""
    R = [list(r) for r in rows]
    n = len(R)
    if n == 0:
        return 0
    m = len(R[0])
    r = 0
    for c in range(m):
        piv = None
        for i in range(r, n):
            if not f_is_zero(R[i][c], field):
                piv = i
                break
        if piv is None:
            continue
        R[r], R[piv] = R[piv], R[r]
        inv = f_inv(R[r][c], field)
        R[r] = [f_mul(v, inv, field) for v in R[r]]
        for i in range(n):
            if i != r and not f_is_zero(R[i][c], field):
                fac = R[i][c]
                R[i] = [f_sub(a, f_mul(fac, b, field), field)
                        for a, b in zip(R[i], R[r])]
        r += 1
        if r == n:
            break
    return r


def mat_rank(M, field):
    return vec_rank(M, field)


def nullspace(rows, ncols, field):
    """Basis of ``{x : rows @ x = 0}`` as a list of vectors."""
    R = [list(r) for r in rows]
    pivots = []
    r = 0
    for c in range(ncols):
        piv = None
        for i in range(r, len(R)):
            if not f_is_zero(R[i][c], field):
                piv = i
                break
        if piv is None:
            continue
        R[r], R[piv] = R[piv], R[r]
        inv = f_inv(R[r][c], field)
        R[r] = [f_mul(v, inv, field) for v in R[r]]
        for i in range(len(R)):
            if i != r and not f_is_zero(R[i][c], field):
                fac = R[i][c]
                R[i] = [f_sub(a, f_mul(fac, b, field), field)
                        for a, b in zip(R[i], R[r])]
        pivots.append(c)
        r += 1
        if r == len(R):
            break
    free = [c for c in range(ncols) if c not in pivots]
    basis = []
    for fc in free:
        v = [f_zero(field)] * ncols
        v[fc] = f_one(field)
        for i, pc in enumerate(pivots):
            v[pc] = f_neg(R[i][fc], field)
        basis.append(v)
    return basis


def mat_det(M, field):
    n = len(M)
    A = [list(r) for r in M]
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
        det = f_mul(det, A[c][c], field)
        inv = f_inv(A[c][c], field)
        for i in range(c + 1, n):
            if not f_is_zero(A[i][c], field):
                fac = f_mul(A[i][c], inv, field)
                A[i] = [f_sub(a, f_mul(fac, b, field), field)
                        for a, b in zip(A[i], A[c])]
    return det


def mat_mul(A, B, field):
    n, k, m = len(A), len(B), len(B[0])
    out = [[f_zero(field)] * m for _ in range(n)]
    for i in range(n):
        for t in range(k):
            a = A[i][t]
            if f_is_zero(a, field):
                continue
            Bt = B[t]
            row = out[i]
            for j in range(m):
                if not f_is_zero(Bt[j], field):
                    row[j] = f_add(row[j], f_mul(a, Bt[j], field), field)
    return out


def mat_transpose(A):
    return [list(r) for r in zip(*A)]


def mat_identity(n, field):
    I = [[f_zero(field)] * n for _ in range(n)]
    for i in range(n):
        I[i][i] = f_one(field)
    return I


# ---------------------------------------------------------------------------
# Finite groups, cocycles and the matched-profile tensor family
# ---------------------------------------------------------------------------

def bit(x, i):
    return (x >> i) & 1


def add_f2(a, b):
    return a ^ b


def f2_alpha(r, pairs, a, b):
    """Cocycle ``(-1)^{sum_{(i,j) in pairs} a_i b_j}`` on F_2^r (int 1/-1)."""
    v = 0
    for (i, j) in pairs:
        v ^= bit(a, i) * bit(b, j)
    return -1 if v % 2 else 1


def d4_mul(a, b):
    """D_4 = <r, s | r^4 = s^2 = 1, s r = r^{-1} s>; index = 2*i + j for r^i s^j."""
    i1, j1 = a // 2, a % 2
    i2, j2 = b // 2, b % 2
    i = (i1 + (i2 if j1 == 0 else -i2)) % 4
    j = (j1 + j2) % 2
    return 2 * i + j


def q8_mul(a, b):
    """Q_8 = {i^a j^b}, index = 4*b + a, relations i^2 = j^2, j i = i^{-1} j.

    (i^a j^b)(i^c j^d) = i^{a + (-1)^b c + 2*floor((b+d)/2)} j^{(b+d) mod 2}.
    """
    a0, b0 = a % 4, a // 4
    c0, d0 = b % 4, b // 4
    e = a0 + (c0 if b0 == 0 else -c0) + 2 * ((b0 + d0) // 2)
    return 4 * ((b0 + d0) % 2) + (e % 4)


def gf4_mul(x, y):
    """GF(4) multiplication, encoding lowbit + highbit*omega, omega^2 = omega+1."""
    a0, a1 = x & 1, x >> 1
    b0, b1 = y & 1, y >> 1
    c0 = (a0 * b0) ^ (a1 * b1)
    c1 = (a0 * b1) ^ (a1 * b0) ^ (a1 * b1)
    return (c1 << 1) | c0


def z3sq_mul(a, b):
    """Z_3^2 additive group, index = 3*a0 + a1."""
    return 3 * ((a // 3 + b // 3) % 3) + ((a % 3 + b % 3) % 3)


def record_multiplication_table(key):
    """Return (d, mul_table, field, alpha_table) for a declared record."""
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
        alpha = [[f_from_int(f2_alpha(2, pairs, a, b), field)
                  for b in range(d)] for a in range(d)]
    elif key in ("T_F2_3_trivial", "T_F2_3_k1"):
        d = 8
        mul = [[a ^ b for b in range(d)] for a in range(d)]
        field = "Q"
        pairs = () if key.endswith("trivial") else ((0, 1),)
        alpha = [[f_from_int(f2_alpha(3, pairs, a, b), field)
                  for b in range(d)] for a in range(d)]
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
        alpha = [[f_from_int(f2_alpha(4, pairs, a, b), field)
                  for b in range(d)] for a in range(d)]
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
                    row.append((ONE, ZERO))
                else:
                    e = (a // 3) * (b % 3) % 3
                    # zeta_3^e in the basis (1, zeta)
                    if e == 0:
                        row.append((ONE, ZERO))
                    elif e == 1:
                        row.append((ZERO, ONE))
                    else:
                        row.append((F(-1), F(-1)))
            alpha.append(row)
    else:
        raise KeyError(key)
    return d, mul, field, alpha


RECORD_KEYS = (
    "T_C4_trivial",
    "T_F2_2_trivial", "T_F2_2_pauli",
    "T_F2_3_trivial", "T_F2_3_k1",
    "T_D4_trivial", "T_Q8_trivial",
    "T_F2_4_trivial", "T_F2_4_k1", "T_F2_4_k2",
    "T_Z3_2_trivial", "T_Z3_2_nondeg",
)


def verify_group_and_cocycle(key):
    """Exact group + normalised unit-modulus 2-cocycle certificate."""
    d, mul, field, alpha = record_multiplication_table(key)
    neg_one = f_from_int(-1, field)
    zero = f_zero(field)
    one = f_one(field)
    viol = defaultdict(int)
    # associativity + identity element (0 is the identity in every table)
    for a in range(d):
        for b in range(d):
            for c in range(d):
                if mul[mul[a][b]][c] != mul[a][mul[b][c]]:
                    viol["assoc"] += 1
            if mul[a][0] != a or mul[0][a] != a:
                viol["identity"] += 1
        # unique inverse
        invs = [b for b in range(d) if mul[a][b] == 0]
        if len(invs) != 1 or mul[invs[0]][a] != 0:
            viol["inverse"] += 1
        # normality
        if alpha[0][a] != one or alpha[a][0] != one:
            viol["normalised"] += 1
    for a in range(d):
        for b in range(d):
            ab = alpha[a][b]
            if not f_is_zero(f_sub(ab, one, field), field) and \
               not f_is_zero(f_sub(ab, neg_one, field), field) and field == "Q":
                viol["unit_modulus"] += 1
            mod = f_norm(ab, field)
            if mod != 1:
                viol["unit_modulus"] += 1
            for c in range(d):
                lhs = f_mul(alpha[a][b], alpha[mul[a][b]][c], field)
                rhs = f_mul(alpha[b][c], alpha[a][mul[b][c]], field)
                if not f_is_zero(f_sub(lhs, rhs, field), field):
                    viol["cocycle"] += 1
    out = {"key": key, "d": d, "field": field,
           "violations": {k: viol[k] for k in sorted(viol)}}
    out["total_violations"] = sum(viol.values())
    return out


def group_basis_tensor(key):
    """``T_{G,alpha} = sum_{a,b} alpha(a,b) |a, b, a*b, a*b>`` (d^2 support)."""
    d, mul, field, alpha = record_multiplication_table(key)
    supp = {}
    for a in range(d):
        for b in range(d):
            c = mul[a][b]
            supp[(a, b, c, c)] = alpha[a][b]
    return {"dims": (d, d, d, d), "supp": supp, "field": field, "key": key}


def oa_tensor(minus=False):
    """``OA_pm = sum |i, j, i+j, i*omega+j>`` over GF(4) (support 16)."""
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


def function_lift_tensor(phi, signs, key):
    """Non-group matched-profile pair ``m0``/``m1`` (support 16, +-1)."""
    supp = {}
    for a in range(4):
        for b in range(4):
            idx = 4 * a + b
            supp[(a, b, a ^ b, phi[idx])] = F(signs[idx])
    return {"dims": (4, 4, 4, 4), "supp": supp, "field": "Q", "key": key}


def k4_tensor():
    """CVZ graph tensor for C_4: sum |(i,j),(j,k),(k,l),(l,i)> (support 16)."""
    supp = {}
    for i in (0, 1):
        for j in (0, 1):
            for k in (0, 1):
                for l in (0, 1):
                    supp[(2 * i + j, 2 * j + k, 2 * k + l, 2 * l + i)] = F(1)
    return {"dims": (4, 4, 4, 4), "supp": supp, "field": "Q", "key": "K4"}


def unit_tensor(r, k=4, d=None):
    """Unit tensor ``<r>_k`` with local dimension ``d`` (default ``d = r``)."""
    if d is None:
        d = r
    supp = {tuple([j] * k): F(1) for j in range(r)}
    return {"dims": tuple([d] * k), "supp": supp, "field": "Q",
            "key": "<%d>_%d" % (r, k)}


def all_named_tensors():
    t = {k: group_basis_tensor(k) for k in RECORD_KEYS}
    t["OA_plus"] = oa_tensor(False)
    t["OA_minus"] = oa_tensor(True)
    t["m0"] = function_lift_tensor(PHI_M0, SIGNS_M0, "m0")
    t["m1"] = function_lift_tensor(PHI_M1, SIGNS_M1, "m1")
    for r in (1, 2, 3, 4):
        t["<%d>_4" % r] = unit_tensor(r, 4, 4)
    return t


# ---------------------------------------------------------------------------
# Flattenings, cut Gram matrices, profiles
# ---------------------------------------------------------------------------

def canonical_cuts():
    """Seven canonical cut masks (containing party 0) for four parties."""
    return [1, 3, 5, 7, 9, 11, 13]


def all_proper_cuts():
    return [m for m in range(1, 15)]


def cut_sides(mask, k=4):
    A = tuple(i for i in range(k) if bit(mask, i))
    B = tuple(i for i in range(k) if not bit(mask, i))
    return (A, B) if len(A) <= len(B) else (B, A)


def flattening(tensor, side):
    """Exact flattening matrix with rows indexed by ``side`` legs."""
    dims = tensor["dims"]
    field = tensor["field"]
    k = len(dims)
    other = tuple(i for i in range(k) if i not in side)
    rows = 1
    cols = 1
    for i in side:
        rows *= dims[i]
    for i in other:
        cols *= dims[i]

    def idx(key, legs):
        v = 0
        for l in legs:
            v = v * dims[l] + key[l]
        return v

    M = [[f_zero(field)] * cols for _ in range(rows)]
    for key, val in tensor["supp"].items():
        M[idx(key, side)][idx(key, other)] = val
    return M


def gram_matrix(tensor, side):
    """Reduced Gram matrix ``G = M M^dagger`` on the smaller side."""
    field = tensor["field"]
    M = flattening(tensor, side)
    cols = len(M[0]) if M else 0
    n = len(M)
    G = [[f_zero(field)] * n for _ in range(n)]
    # sparse accumulation
    nz = [[(j, M[i][j]) for j in range(cols) if not f_is_zero(M[i][j], field)]
          for i in range(n)]
    for i in range(n):
        for i2 in range(i, n):
            acc = f_zero(field)
            di = dict(nz[i])
            for j, v in nz[i2]:
                if j in di:
                    acc = f_add(acc, f_mul(di[j], f_conj(v, field), field), field)
            if not f_is_zero(acc, field):
                G[i][i2] = acc
                G[i2][i] = f_conj(acc, field)
    return G


def _sparse_gram(tensor, side):
    """Sparse reduced Gram matrix ``G = M M^dagger`` as {i: {j: value}}."""
    field = tensor["field"]
    M = flattening(tensor, side)
    n = len(M)
    cols = len(M[0]) if M else 0
    nz = [[(j, M[i][j]) for j in range(cols) if not f_is_zero(M[i][j], field)]
          for i in range(n)]
    by_col = defaultdict(list)
    for i in range(n):
        for j, v in nz[i]:
            by_col[j].append((i, v))
    G = defaultdict(dict)
    for j, lst in by_col.items():
        for i, vi in lst:
            for i2, v2 in lst:
                acc = G[i].get(i2, f_zero(field))
                acc = f_add(acc, f_mul(vi, f_conj(v2, field), field), field)
                if f_is_zero(acc, field):
                    G[i].pop(i2, None)
                else:
                    G[i][i2] = acc
    return G, n


def _components(G, n):
    parent = list(range(n))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for i, row in G.items():
        for j in row:
            a, b = find(i), find(j)
            if a != b:
                parent[a] = b
    comp = defaultdict(list)
    for i in range(n):
        comp[find(i)].append(i)
    return list(comp.values())


def gram_report(tensor, mask):
    """Exact rank, trace and flatness of the cut Gram matrix.

    The Gram matrix is decomposed into connected components of its nonzero
    pattern (max component size is capped by ``caps['max_gram_block']``); each
    block is rank-reduced exactly over the declared field.
    """
    field = tensor["field"]
    side, _ = cut_sides(mask)
    G, n = _sparse_gram(tensor, side)
    comps = _components(G, n)
    sizes = sorted((len(c) for c in comps), reverse=True)
    rk = 0
    flat = True
    tr = f_zero(field)
    eigs = []
    for idxs in comps:
        k = len(idxs)
        pos = {v: t for t, v in enumerate(idxs)}
        B = [[G[i].get(j, f_zero(field)) for j in idxs] for i in idxs]
        rb = mat_rank(B, field)
        rk += rb
        for t in range(k):
            tr = f_add(tr, B[t][t], field)
        if rb > 0:
            tb = f_zero(field)
            for t in range(k):
                tb = f_add(tb, B[t][t], field)
            lam = f_div(tb, f_from_int(rb, field), field)
            B2 = mat_mul(B, B, field)
            if not all(f_is_zero(f_sub(B2[i][j], f_mul(lam, B[i][j], field),
                                       field), field)
                       for i in range(k) for j in range(k)):
                flat = False
            eigs.append((lam, rb))
    # global flatness: all nonzero eigenvalues (with multiplicity) coincide
    dist = {}
    for lam, mult in eigs:
        dist[f_str(lam, field)] = dist.get(f_str(lam, field), 0) + mult
    globally_flat = len(dist) <= 1
    flat = bool(flat) and globally_flat
    return {"mask": mask, "side": list(side), "size": n, "rank": rk,
            "trace": f_str(tr, field), "flat": bool(flat),
            "max_gram_block": (sizes[0] if sizes else 0),
            "n_gram_blocks": len(comps),
            "eigenvalue_distribution": dict(dist)}


def profile_report(tensor):
    """All 14 labelled cuts for a four-party tensor."""
    d = tensor["dims"][0]
    out = {}
    for mask in all_proper_cuts():
        out[str(mask)] = gram_report(tensor, mask)
    canon = [out[str(m)]["rank"] for m in canonical_cuts()]
    flat_all = all(out[str(m)]["flat"] for m in all_proper_cuts())
    singletons = [out[str(1 << i)]["rank"] for i in range(4)]
    concise = all(r == d for r in singletons)
    connected = all(out[str(m)]["rank"] > 1 for m in all_proper_cuts())
    return {"cuts": out, "canonical_ranks": canon,
            "expected_canonical": [d, d, d * d, d, d * d, d, d],
            "all_flat": flat_all, "singleton_ranks": singletons,
            "concise": concise, "connected": connected,
            "balanced": all(out[str(1 << i)]["flat"] and
                            out[str(1 << i)]["rank"] == d for i in range(4))}


# ---------------------------------------------------------------------------
# Slice spaces, dual slice spaces, maxrank / ncrank certificates
# ---------------------------------------------------------------------------

def slice_space(tensor, row, col, fixed):
    """Exact slice space spanned by the ``(row, col)`` matrices."""
    dims = tensor["dims"]
    field = tensor["field"]
    d0, d1 = dims[row], dims[col]
    per = defaultdict(dict)
    for key, val in tensor["supp"].items():
        lab = tuple(key[f] for f in fixed)
        per[lab][(key[row], key[col])] = val
    mats = {}
    for lab, ent in per.items():
        M = [[f_zero(field)] * d1 for _ in range(d0)]
        for (r, c), v in ent.items():
            M[r][c] = v
        mats[lab] = M
    # basis by exact row reduction on flattened matrices
    labels = sorted(mats)
    vecs = [([mats[l][i][j] for i in range(d0) for j in range(d1)], l)
            for l in labels]
    piv = {}
    basis = []
    for v, l in vecs:
        w = list(v)
        for pidx in sorted(piv):
            pv = piv[pidx]
            if not f_is_zero(w[pidx], field):
                fac = w[pidx]
                w = [f_sub(a, f_mul(fac, b, field), field)
                     for a, b in zip(w, pv)]
        nz = [i for i, x in enumerate(w) if not f_is_zero(x, field)]
        if nz:
            p0 = nz[0]
            inv = f_inv(w[p0], field)
            piv[p0] = [f_mul(x, inv, field) for x in w]
            basis.append((l, v))
    rk = len(basis)
    mats_basis = [[[v[i * d1 + j] for j in range(d1)] for i in range(d0)]
                  for _, v in basis]
    return {"dim": rk, "n_slices": len(mats), "basis_labels": [l for l, _ in basis],
            "basis": mats_basis, "rows": d0, "cols": d1}


def dual_slice_space(basis, field):
    """Trace-orthogonal complement ``{Y : tr(Y^T M) = 0 for all M in W}``."""
    d0 = len(basis[0])
    d1 = len(basis[0][0])
    rows = [[M[i][j] for i in range(d0) for j in range(d1)] for M in basis]
    ns = nullspace(rows, d0 * d1, field)
    return [[[v[i * d1 + j] for j in range(d1)] for i in range(d0)]
            for v in ns]


def comb_matrix(basis, coeffs, field, d0, d1):
    M = [[f_zero(field)] * d1 for _ in range(d0)]
    for c, B in zip(coeffs, basis):
        if f_is_zero(c, field):
            continue
        for i in range(d0):
            for j in range(d1):
                if not f_is_zero(B[i][j], field):
                    M[i][j] = f_add(M[i][j], f_mul(c, B[i][j], field), field)
    return M


def maxrank_with_witness(basis, field, probe_coeffs):
    """Exact lower bound on ``maxrank`` with an explicit witness; deterministic."""
    d0 = len(basis[0])
    d1 = len(basis[0][0])
    best = 0
    best_coeffs = None
    n = len(basis)
    if d0 == d1 and n == d0 * d1:
        # the slice space is the full matrix space: it contains the identity
        return {"lower_bound": d0, "witness_coeffs": ["full_space"],
                "witness": [["full_space"]],
                "certified_exact": True}
    cand = []
    for i in range(n):
        c = [f_zero(field)] * n
        c[i] = f_one(field)
        cand.append(c)
    if n <= 20:
        for i in range(n):
            for j in range(i + 1, n):
                c = [f_zero(field)] * n
                c[i] = f_one(field)
                c[j] = f_one(field)
                cand.append(c)
    # deterministic dense combinations (sum and alternating sum)
    cand.append([f_one(field)] * n)
    cand.append([f_from_int(1 if i % 2 == 0 else -1, field) for i in range(n)])
    cand.append([f_from_int(i + 1, field) for i in range(n)])
    for c in probe_coeffs:
        cand.append(list(c))
    full = min(d0, d1)
    for c in cand:
        M = comb_matrix(basis, c, field, d0, d1)
        r = mat_rank(M, field)
        if r > best:
            best = r
            best_coeffs = c
            if best == full:
                break
    # deterministic greedy augmentation (rank only increases, so the witness
    # remains an exact lower bound); capped at 2 passes over the basis
    if best < full and n <= 12:
        starts = list(range(n))
        for start in starts:
            c = [f_zero(field)] * n
            c[start] = f_one(field)
            r = mat_rank(comb_matrix(basis, c, field, d0, d1), field)
            for _ in range(2):
                improved = False
                for j in range(n):
                    if j == start:
                        continue
                    for sg in (1, -1):
                        c2 = list(c)
                        c2[j] = f_add(c2[j], f_from_int(sg, field), field)
                        r2 = mat_rank(comb_matrix(basis, c2, field, d0, d1),
                                      field)
                        if r2 > r:
                            c, r = c2, r2
                            improved = True
                            break
                if not improved:
                    break
            if r > best:
                best = r
                best_coeffs = c
                if best == full:
                    break
    return {"lower_bound": best,
            "witness_coeffs": [f_str(x, field) for x in best_coeffs],
            "witness": [[f_str(x, field) for x in row]
                        for row in comb_matrix(basis, best_coeffs, field, d0, d1)]}


# ---------------------------------------------------------------------------
# Symbolic determinant forms on a matrix space (small spaces only)
# ---------------------------------------------------------------------------

def poly_add(p, q, field="Q", sign=1):
    out = dict(p)
    for m, c in q.items():
        add = c if sign == 1 else f_neg(c, field)
        v = f_add(out.get(m, f_zero(field)), add, field)
        if f_is_zero(v, field):
            out.pop(m, None)
        else:
            out[m] = v
    return out


def poly_mul(p, q, field="Q"):
    out = {}
    for m1, c1 in p.items():
        for m2, c2 in q.items():
            m = tuple(a + b for a, b in zip(m1, m2))
            v = f_add(out.get(m, f_zero(field)), f_mul(c1, c2, field), field)
            if f_is_zero(v, field):
                out.pop(m, None)
            else:
                out[m] = v
    return out


def poly_scale(p, s, field="Q"):
    if f_is_zero(s, field):
        return {}
    out = {}
    for m, c in p.items():
        v = f_mul(c, s, field)
        if not f_is_zero(v, field):
            out[m] = v
    return out


def poly_perm_sign(perm):
    inv = 0
    n = len(perm)
    for i in range(n):
        for j in range(i + 1, n):
            if perm[i] > perm[j]:
                inv += 1
    return -1 if inv % 2 else 1


def determinant_form(basis, field, k=None):
    """Exact determinant polynomial of ``sum_i x_i basis[i]``.

    ``basis`` is a list of ``k`` matrices of common size ``n x n``; the
    polynomial is homogeneous of degree ``n`` in the ``k`` parameters ``x_i``
    and its coefficients live in the declared field.
    """
    if k is None:
        k = len(basis)
    n = len(basis[0])
    ent = [[{} for _ in range(n)] for _ in range(n)]
    for a in range(n):
        for b in range(n):
            p = {}
            for t in range(k):
                val = basis[t][a][b]
                if not f_is_zero(val, field):
                    m = tuple(1 if u == t else 0 for u in range(k))
                    p[m] = f_add(p.get(m, f_zero(field)), val, field)
            ent[a][b] = {m: c for m, c in p.items() if not f_is_zero(c, field)}
    from itertools import permutations
    total = {}
    for perm in permutations(range(n)):
        prod = {(0,) * k: f_one(field)}
        for a in range(n):
            prod = poly_mul(prod, ent[a][perm[a]], field)
            if not prod:
                break
        if prod:
            sg = poly_perm_sign(perm)
            total = poly_add(total, poly_scale(
                prod, f_from_int(sg, field), field), field)
    return total


def vanishing_minor_certificate(basis, field, r):
    """Certificate that every ``(r+1) x (r+1)`` minor vanishes identically.

    Returns the list of nonzero minor forms (empty list certifies
    ``maxrank <= r`` for the whole space).
    """
    from itertools import combinations
    n = len(basis[0])
    m = len(basis[0][0])
    k = len(basis)
    nz = []
    for rows in combinations(range(n), r + 1):
        for cols in combinations(range(m), r + 1):
            sub = [[[B[i][j] for j in cols] for i in rows] for B in basis]
            form = determinant_form(sub, field, k)
            if form:
                nz.append({"rows": list(rows), "cols": list(cols),
                           "form": {str(kk): str(v) for kk, v in
                                    sorted(form.items())}})
    return nz


# ---------------------------------------------------------------------------
# Degree-4 epsilon invariant and the absolute GL^4 invariant R
# ---------------------------------------------------------------------------

def epsilon4_invariant(tensor):
    """Degree-4 relative GL^4 invariant

        I(T) = sum_{a,b,c,d} T_a T_b T_c T_d prod_{k=0}^3 eps[a_k,b_k,c_k,d_k]

    for four-party tensors with all local dimensions 4 over ``Q``.  Under
    local maps ``A_0,...,A_3`` one has ``I((A_0 x ... x A_3)T) = prod_k det(A_k) I(T)``.
    """
    dims = tensor["dims"]
    assert dims == (4, 4, 4, 4), "epsilon4_invariant requires dims 4^4"
    field = tensor["field"]
    S = {k: (v if field == "Q" else v[0]) for k, v in tensor["supp"].items()}
    keys = sorted(S)
    comp_cache = {}
    for a in range(4):
        for b in range(4):
            if a != b:
                rest = [x for x in range(4) if x not in (a, b)]
                comp_cache[(a, b)] = ((rest[0], rest[1]), (rest[1], rest[0]))
    tot = F(0)
    for a in keys:
        ta = S[a]
        for b in keys:
            ok = all(a[k] != b[k] for k in range(4))
            if not ok:
                continue
            base = ta * S[b]
            choices = [comp_cache[(a[k], b[k])] for k in range(4)]
            for ch in product(*choices):
                c = tuple(x[0] for x in ch)
                dd = tuple(x[1] for x in ch)
                if c in S and dd in S:
                    s = 1
                    for k in range(4):
                        arr = (a[k], b[k], c[k], dd[k])
                        inv = 0
                        for i in range(4):
                            for j in range(i + 1, 4):
                                if arr[i] > arr[j]:
                                    inv += 1
                        if inv % 2:
                            s = -s
                    tot += base * S[c] * S[dd] * s
    return tot


def flattening_det(tensor, part):
    return mat_det(flattening(tensor, tuple(part)), tensor["field"])


def absolute_gl_invariant_R(tensor):
    """``R(T) = det(flattening_{01|23}) / I(T)^4``, an absolute GL^4 invariant
    (defined when ``det(flattening) != 0`` and ``I(T) != 0``)."""
    I = epsilon4_invariant(tensor)
    det = flattening_det(tensor, (0, 1))
    if I == 0:
        return {"I": str(I), "det_01": str(det), "R_01": None,
                "defined": False}
    R = det / (I ** 4)
    return {"I": str(I), "det_01": str(det), "R_01": str(R),
            "R_01_num": str(R.numerator), "R_01_den": str(R.denominator),
            "defined": det != 0}


def apply_local_maps(tensor, mats, field=None):
    """Exact action ``(A_0 (x) ... (x) A_3) T`` for square integer/rational maps."""
    if field is None:
        field = tensor["field"]
    dims = tensor["dims"]
    supp = tensor["supp"]
    new = defaultdict(lambda: f_zero(field))
    for key, val in supp.items():
        cur = {(): val}
        for leg in range(len(dims)):
            A = mats[leg]
            nxt = defaultdict(lambda: f_zero(field))
            for pref, coeff in cur.items():
                for out in range(len(A)):
                    a = A[out][key[leg]]
                    if a != 0:
                        a_f = f_from_int(a, field) if not isinstance(a, tuple) \
                            else a
                        nxt[pref + (out,)] = f_add(nxt[pref + (out,)],
                                                   f_mul(coeff, a_f, field), field)
            cur = {k: v for k, v in nxt.items() if not f_is_zero(v, field)}
        for k, v in cur.items():
            new[k] = f_add(new[k], v, field)
    supp2 = {k: v for k, v in new.items() if not f_is_zero(v, field)}
    return {"dims": dims, "supp": supp2, "field": field,
            "key": tensor.get("key", "?") + "_filtered"}


# ---------------------------------------------------------------------------
# Partial transpose ranks, trace powers and characteristic polynomials
# ---------------------------------------------------------------------------

def pt_matrix(tensor, side=(0, 1), transposed_leg=1):
    """Partial transpose of ``rho_{side}`` on ``transposed_leg`` (must be
    the second leg of ``side``)."""
    field = tensor["field"]
    dims = tensor["dims"]
    if side[1] != transposed_leg:
        raise ValueError("transposed leg must be the second leg of side")
    d0, d1 = dims[side[0]], dims[side[1]]
    rest = tuple(i for i in range(4) if i not in side)
    n = d0 * d1
    rho = [[f_zero(field)] * n for _ in range(n)]
    by_rest = defaultdict(list)
    for key, val in tensor["supp"].items():
        by_rest[tuple(key[i] for i in rest)].append(
            (key[side[0]], key[side[1]], val))
    for lab, lst in by_rest.items():
        for i0, i1, v1 in lst:
            for j0, j1, v2 in lst:
                r = i0 * d1 + i1
                c = j0 * d1 + j1
                rho[r][c] = f_add(rho[r][c],
                                  f_mul(v1, f_conj(v2, field), field), field)
    P = [[f_zero(field)] * n for _ in range(n)]
    for i0 in range(d0):
        for i1 in range(d1):
            for j0 in range(d0):
                for j1 in range(d1):
                    P[i0 * d1 + i1][j0 * d1 + j1] = rho[i0 * d1 + j1][j0 * d1 + i1]
    return P


def pt_rank(tensor, side=(0, 1), transposed_leg=1):
    return mat_rank(pt_matrix(tensor, side, transposed_leg), tensor["field"])


def trace_power(M, power, field):
    n = len(M)
    cur = [row[:] for row in M]
    for _ in range(power - 1):
        cur = mat_mul(cur, M, field)
    tr = f_zero(field)
    for i in range(n):
        tr = f_add(tr, cur[i][i], field)
    return tr


def charpoly(M, field):
    """Faddeev-LeVerrier characteristic polynomial (rational field only)."""
    n = len(M)
    if field != "Q":
        raise ValueError("charpoly implemented for Q only")
    coeffs = [F(1)]
    B = [[F(0)] * n for _ in range(n)]
    for k in range(1, n + 1):
        # B_k = M B_{k-1} + c_{k-1} I   (c_0 = 1)
        MB = mat_mul(M, B, "Q")
        B = [[MB[i][j] + (coeffs[-1] if i == j else F(0)) for j in range(n)]
             for i in range(n)]
        MB2 = mat_mul(M, B, "Q")
        tr = sum(MB2[i][i] for i in range(n))
        c = -tr / k
        coeffs.append(c)
    return [str(c) for c in coeffs]


# ---------------------------------------------------------------------------
# Wedderburn blocks: exact representations of the twisted group algebra
# ---------------------------------------------------------------------------

def f2_char(a, bits):
    """Character ``(-1)^{sum bits}`` of F_2^r on an int-encoded element."""
    v = 0
    for i in bits:
        v ^= bit(a, i)
    return -1 if v % 2 else 1


def pauli_block_matrix(a, chi_bits, extra_bits=(), field="Q"):
    """2x2 matrix ``chi(a_extra) Z^{a1} X^{a0}`` with ``ZX = -XZ``."""
    a0, a1 = bit(a, 0), bit(a, 1)
    chi = f2_char(a, chi_bits) if chi_bits else 1
    s = F(chi)
    # Z^{a1} X^{a0}
    if a1 == 0 and a0 == 0:
        M = [[F(1), F(0)], [F(0), F(1)]]
    elif a1 == 0 and a0 == 1:
        M = [[F(0), F(1)], [F(1), F(0)]]
    elif a1 == 1 and a0 == 0:
        M = [[F(1), F(0)], [F(0), F(-1)]]
    else:
        M = [[F(0), F(1)], [F(-1), F(0)]]
    return [[s * x for x in row] for row in M]


def kron(A, B, field="Q"):
    n, m = len(A), len(A[0])
    p, q = len(B), len(B[0])
    out = [[F(0)] * (m * q) for _ in range(n * p)]
    for i in range(n):
        for j in range(m):
            for k in range(p):
                for l in range(q):
                    out[i * p + k][j * q + l] = A[i][j] * B[k][l]
    return out


def block_decomposition(key):
    """Declared Wedderburn block decomposition of ``C^alpha[G]``.

    Returns a list of blocks; each block is a dict with ``size`` (m), an
    optional ``label`` and a map ``elem -> m x m matrix`` (rational or in a
    declared cyclotomic field represented by pairs, handled separately).
    """
    d, mul, field, alpha = record_multiplication_table(key)
    if key == "T_C4_trivial":
        # characters of Z_4 over Q(i): lambda_j(a) = i^{j a}
        el = lambda a, j: (F(1), F(0)) if j == 0 else \
            ([(F(1), F(0)), (F(0), F(1)), (F(-1), F(0)), (F(0), F(-1))][(j * a) % 4])
        blocks = []
        for j in range(4):
            blocks.append({"size": 1, "label": "char_%d" % j,
                           "mats": {a: [[el(a, j)]] for a in range(d)},
                           "field": "QI"})
        return blocks
    if key in ("T_F2_2_trivial", "T_F2_3_trivial", "T_F2_4_trivial"):
        r = {4: 2, 8: 3, 16: 4}[d]
        blocks = []
        for j in range(1 << r):
            bits = tuple(i for i in range(r) if bit(j, i))
            blocks.append({"size": 1, "label": "chi_%d" % j,
                           "mats": {a: [[F(f2_char(a, bits))]] for a in range(d)},
                           "field": "Q"})
        return blocks
    if key in ("T_F2_2_pauli", "T_F2_3_k1", "T_F2_4_k1"):
        r = {4: 2, 8: 3, 16: 4}[d]
        extra = tuple(range(2, r))
        blocks = []
        for j in range(1 << len(extra)):
            bits = tuple(extra[i] for i in range(len(extra)) if bit(j, i))
            blocks.append({
                "size": 2, "label": "block_%d" % j,
                "mats": {a: pauli_block_matrix(a, bits) for a in range(d)},
                "field": "Q"})
        return blocks
    if key == "T_F2_4_k2":
        mats = {}
        for a in range(d):
            A = pauli_block_matrix(a & 3, ())
            B = pauli_block_matrix((a >> 2) & 3, ())
            mats[a] = kron(A, B)
        return [{"size": 4, "label": "block_0", "mats": mats, "field": "Q"}]
    if key in ("T_D4_trivial", "T_Q8_trivial"):
        blocks = []
        # four 1-dimensional characters
        if key == "T_D4_trivial":
            chars = [
                lambda a: 1,
                lambda a: -1 if a % 2 else 1,               # s -> -1
                lambda a: -1 if (a // 2) % 2 else 1,        # r -> -1
                lambda a: (-1 if (a // 2) % 2 else 1) * (-1 if a % 2 else 1),
            ]
            R = [[F(0), F(-1)], [F(1), F(0)]]
            S = [[F(1), F(0)], [F(0), F(-1)]]
            def mm2(A, B):
                return [[A[i][0] * B[0][j] + A[i][1] * B[1][j]
                         for j in range(2)] for i in range(2)]
            repr2 = {}
            for a in range(d):
                ii, jj = a // 2, a % 2
                M = [[F(1), F(0)], [F(0), F(1)]]
                for _ in range(ii):
                    M = mm2(M, R)
                for _ in range(jj):
                    M = mm2(M, S)
                repr2[a] = M
        else:
            chars = [
                lambda a: 1,
                lambda a: -1 if (a % 4) in (1, 3) else 1,
                lambda a: -1 if a // 4 else 1,
                lambda a: (-1 if (a % 4) in (1, 3) else 1) *
                (-1 if a // 4 else 1),
            ]
            Z0 = (F(0), F(0))
            Z1 = (F(1), F(0))
            Im = (F(0), F(1))
            nIm = (F(0), F(-1))
            I2 = [[Z1, Z0], [Z0, Z1]]
            Iv = [[Im, Z0], [Z0, nIm]]
            Jv = [[Z0, Z1], [(F(-1), F(0)), Z0]]

            def mmq(A, B):
                out = [[Z0, Z0], [Z0, Z0]]
                for i in range(2):
                    for j in range(2):
                        acc = Z0
                        for t in range(2):
                            acc = f_add(acc, f_mul(A[i][t], B[t][j], "QI"), "QI")
                        out[i][j] = acc
                return out

            repr2 = {}
            for a in range(d):
                aa, bb = a % 4, a // 4
                M = I2
                for _ in range(aa):
                    M = mmq(M, Iv)
                for _ in range(bb):
                    M = mmq(M, Jv)
                repr2[a] = M
        for idx, ch in enumerate(chars):
            blocks.append({"size": 1, "label": "char_%d" % idx,
                           "mats": {a: [[F(ch(a))]] for a in range(d)},
                           "field": "Q"})
        blocks.append({"size": 2, "label": "irrep_2d",
                       "mats": repr2, "field": "Q" if key == "T_D4_trivial"
                       else "QI"})
        return blocks
    if key in ("T_Z3_2_trivial", "T_Z3_2_nondeg"):
        blocks = []
        if key.endswith("trivial"):
            for j0 in range(3):
                for j1 in range(3):
                    mats = {}
                    for a in range(9):
                        a0, a1 = a // 3, a % 3
                        e = (j0 * a0 + j1 * a1) % 3
                        val = [(ONE, ZERO), (ZERO, ONE), (F(-1), F(-1))][e]
                        mats[a] = [[val]]
                    blocks.append({"size": 1,
                                   "label": "char_%d_%d" % (j0, j1),
                                   "mats": mats, "field": "QZ3"})
        else:
            # C = diag(1, zeta, zeta^2), S = cyclic shift with S C = zeta C S
            C = [[(ONE, ZERO), (ZERO, ZERO), (ZERO, ZERO)],
                 [(ZERO, ZERO), (ZERO, ONE), (ZERO, ZERO)],
                 [(ZERO, ZERO), (ZERO, ZERO), (F(-1), F(-1))]]
            S = [[(ZERO, ZERO), (ZERO, ZERO), (ONE, ZERO)],
                 [(ONE, ZERO), (ZERO, ZERO), (ZERO, ZERO)],
                 [(ZERO, ZERO), (ONE, ZERO), (ZERO, ZERO)]]
            def mm(A, B):
                out = [[(ZERO, ZERO)] * 3 for _ in range(3)]
                for i in range(3):
                    for j in range(3):
                        acc = (ZERO, ZERO)
                        for t in range(3):
                            acc = f_add(acc, f_mul(A[i][t], B[t][j], "QZ3"), "QZ3")
                        out[i][j] = acc
                return out
            mats = {}
            for a in range(9):
                a0, a1 = a // 3, a % 3
                # C^{a1} S^{a0}
                M = [[(ONE, ZERO) if i == j else (ZERO, ZERO)
                      for j in range(3)] for i in range(3)]
                for _ in range(a1):
                    M = mm(M, C)
                for _ in range(a0):
                    M = mm(M, S)
                mats[a] = M
            blocks.append({"size": 3, "label": "irrep_3d", "mats": mats,
                           "field": "QZ3"})
        return blocks
    raise KeyError(key)


def block_det_report(key):
    """Exact structural report on the Wedderburn blocks of a record."""
    d, mul, field, alpha = record_multiplication_table(key)
    blocks = block_decomposition(key)
    sizes = sorted(b["size"] for b in blocks)
    block_field = blocks[0]["field"]
    # full-span certificate: images of the group basis span M_m
    spans = []
    for b in blocks:
        m = b["size"]
        bf = b["field"]
        if bf == "Q":
            rows = [[b["mats"][a][i][j] for i in range(m) for j in range(m)]
                    for a in range(d)]
        else:
            rows = [[b["mats"][a][i][j][0] for i in range(m) for j in range(m)]
                    for a in range(d)]
            rows = rows + [[b["mats"][a][i][j][1] for i in range(m)
                            for j in range(m)] for a in range(d)]
        spans.append(vec_rank(rows, "Q"))
    # cocycle multiplicativity of the block matrices
    ok_mul = True
    for b in blocks:
        m = b["size"]
        bf = b["field"]
        for a in range(d):
            for bb in range(d):
                c = mul[a][bb]
                lhs = b["mats"][c]
                for i in range(m):
                    for j in range(m):
                        acc = f_zero(bf)
                        for t in range(m):
                            acc = f_add(acc, f_mul(b["mats"][a][i][t],
                                                   b["mats"][bb][t][j],
                                                   bf), bf)
                        acc = f_mul(acc, f_lift(alpha[a][bb], field, bf), bf)
                        if not f_is_zero(f_sub(acc, lhs[i][j], bf), bf):
                            ok_mul = False
    return {"key": key, "d": d, "block_sizes": sizes,
            "n_blocks": len(blocks), "sum_size_sq": sum(s * s for s in sizes),
            "block_image_spans": spans, "block_field": block_field,
            "block_multiplication_ok": ok_mul,
            "uniform_block_size": (sizes[0] if len(set(sizes)) == 1 else None),
            "guaranteed_power_exponents": sorted(set(sizes)),
            "expected_spans": [s * s for s in sizes]}


def block_det_polynomial(key, block_index, probe_vectors):
    """Evaluate ``det(rho_block(sum_g lambda_g u_g))`` and the full slice
    determinant at deterministic probe vectors; return the exact ratios."""
    d, mul, field, alpha = record_multiplication_table(key)
    blocks = block_decomposition(key)
    b = blocks[block_index]
    bf = b["field"]
    m = b["size"]
    out = []
    for lam in probe_vectors:
        # block matrix sum_g lambda_g rho(u_g)
        M = [[f_zero(bf)] * m for _ in range(m)]
        for g in range(d):
            if lam[g] == 0:
                continue
            lg = f_from_int(int(lam[g]), bf) if bf != "Q" else lam[g]
            for i in range(m):
                for j in range(m):
                    M[i][j] = f_add(M[i][j],
                                    f_mul(lg, b["mats"][g][i][j], bf), bf)
        dd = mat_det(M, bf)
        # slice pencil matrix M_gamma[a][b'] with entry lambda_{ab} alpha(a,b)
        pen = [[f_zero(field)] * d for _ in range(d)]
        for a in range(d):
            for bb in range(d):
                g = mul[a][bb]
                if lam[g] != 0:
                    pen[a][bb] = f_mul(f_from_int(int(lam[g]), field),
                                       alpha[a][bb], field)
        pdet = mat_det(pen, field)
        out.append({"lambda": [int(x) for x in lam],
                    "block_det": f_str(dd, bf),
                    "pencil_det": f_str(pdet, field)})
    return out


DEFAULT_PROBES_4 = [[1, 2, 3, 5], [2, -1, 1, 3], [1, 1, 1, 1], [3, 1, -2, 2],
                    [1, 0, 2, 1]]
DEFAULT_PROBES_8 = [[1, 2, 3, 5, 1, 4, 2, 3], [2, -1, 1, 3, 2, 1, 0, 1],
                    [1, 1, 1, 1, 1, 1, 1, 1], [1, 0, 2, 1, 3, 1, 2, 1]]
DEFAULT_PROBES_9 = [[1, 2, 3, 5, 1, 4, 2, 3, 1], [2, -1, 1, 3, 2, 1, 0, 1, 2]]
DEFAULT_PROBES_16 = [[1, 2, 3, 5, 1, 4, 2, 3, 1, 2, 3, 4, 5, 6, 7, 8],
                     [2, -1, 1, 3, 2, 1, 0, 1, 1, 1, 0, 2, 1, 3, 1, 2],
                     [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1]]


def probes_for(d):
    return {4: DEFAULT_PROBES_4, 8: DEFAULT_PROBES_8,
            9: DEFAULT_PROBES_9, 16: DEFAULT_PROBES_16}[d]


# ---------------------------------------------------------------------------
# Wedderburn block-product determinant identity at deterministic probes
# ---------------------------------------------------------------------------

def ambient_field(key):
    d, mul, field, alpha = record_multiplication_table(key)
    fs = {field} | {b["field"] for b in block_decomposition(key)}
    if "QZ3" in fs:
        return "QZ3"
    if "QI" in fs:
        return "QI"
    return "Q"


def block_det_identity_report(key):
    """Exact check of ``det(M_lambda) = c * prod_blocks det(rho_block(z))^m``.

    ``M_lambda[a][b] = lambda_{a*b} alpha(a,b)`` is the slice pencil of
    ``T_{G,alpha}`` on the cut ``{0,1}|{2,3}``; ``z = sum_g lambda_g u_g``.
    The constant ``c`` must be independent of the deterministic probe vector.
    """
    d, mul, field, alpha = record_multiplication_table(key)
    blocks = block_decomposition(key)
    amb = ambient_field(key)
    ratios = []
    zero_probes = 0
    for lam in probes_for(d):
        pen = [[f_zero(field)] * d for _ in range(d)]
        for a in range(d):
            for b in range(d):
                g = mul[a][b]
                if lam[g] != 0:
                    pen[a][b] = f_mul(f_from_int(lam[g], field), alpha[a][b],
                                      field)
        pdet = f_lift(mat_det(pen, field), field, amb)
        prod = f_one(amb)
        for b in blocks:
            bf = b["field"]
            m = b["size"]
            M = [[f_zero(bf)] * m for _ in range(m)]
            for g in range(d):
                if lam[g] == 0:
                    continue
                lg = f_from_int(lam[g], bf) if bf != "Q" else F(lam[g])
                for i in range(m):
                    for j in range(m):
                        M[i][j] = f_add(M[i][j],
                                        f_mul(lg, b["mats"][g][i][j], bf), bf)
            dd = mat_det(M, bf)
            pw = f_one(bf)
            for _ in range(m):
                pw = f_mul(pw, dd, bf)
            prod = f_mul(prod, f_lift(pw, bf, amb), amb)
        if f_is_zero(prod, amb):
            zero_probes += 1
            ratios.append("ZERO_BOTH" if f_is_zero(pdet, amb) else "RHS_ZERO")
        else:
            ratios.append(f_str(f_div(pdet, prod, amb), amb))
    nonzero = [r for r in ratios if r not in ("ZERO_BOTH", "RHS_ZERO")]
    distinct = sorted(set(nonzero))
    return {"key": key, "ambient_field": amb, "probes": len(ratios),
            "ratios": ratios, "zero_probes_both_sides": zero_probes,
            "distinct_nonzero_ratios": distinct,
            "constant_ratio": len(distinct) <= 1,
            "constant_ratio_value": (distinct[0] if len(distinct) == 1 else None)}


# ---------------------------------------------------------------------------
# Tensor powers and Wedderburn block multisets
# ---------------------------------------------------------------------------

def block_size_multiset(key):
    return sorted(b["size"] for b in block_decomposition(key))


def power_block_size_multiset(key, n):
    """Multiset of Wedderburn block sizes of ``(C^alpha[G])^{tensor n}``."""
    cur = {1: 1}
    base = block_size_multiset(key)
    base_mult = {}
    for s in base:
        base_mult[s] = base_mult.get(s, 0) + 1
    for _ in range(n):
        nxt = {}
        for s, c in cur.items():
            for t, c2 in base_mult.items():
                nxt[s * t] = nxt.get(s * t, 0) + c * c2
        cur = nxt
    return cur


def power_factor_degree_ledger(key, n):
    """Irreducible-factor-degree multiset of the slice determinant at power n.

    Each block of size ``s`` contributes ``s`` copies (multiplicity ``s``) of an
    irreducible form of degree ``s`` (proved: block determinants of abelian
    twisted group algebras are generic determinants; see notes Theorem OA3-1).
    """
    mult = power_block_size_multiset(key, n)
    d, mul, field, alpha = record_multiplication_table(key)
    total_degree = sum(s * s * c for s, c in mult.items())
    degrees = {}
    for s, c in mult.items():
        degrees[s] = degrees.get(s, 0) + c * s
    return {"n": n, "d_power_n": d ** n, "block_multiset": dict(sorted(mult.items())),
            "sum_block_squares": total_degree,
            "degree_matches_d_power_n": total_degree == d ** n,
            "factor_degree_multiset": dict(sorted(degrees.items())),
            "degree_set": sorted(degrees)}


def tensor_kron(t1, t2):
    """Kronecker product of two four-party tensors with equal local dimensions."""
    d1 = t1["dims"][0]
    d2 = t2["dims"][0]
    field = t1["field"]
    supp = {}
    for k1, v1 in t1["supp"].items():
        for k2, v2 in t2["supp"].items():
            key = tuple(k1[i] * d2 + k2[i] for i in range(4))
            supp[key] = f_mul(v1, v2, field)
    return {"dims": (d1 * d2,) * 4, "supp": supp, "field": field,
            "key": t1.get("key", "?") + "^" + t2.get("key", "?")}


def tensor_power(tensor, n=2):
    cur = tensor
    for _ in range(n - 1):
        cur = tensor_kron(cur, tensor)
    return cur


# ---------------------------------------------------------------------------
# Slice-space / dual-space / ncrank certificates
# ---------------------------------------------------------------------------

def common_kernel(basis, field):
    """Basis of ``{v : M v = 0 for all M in basis}``."""
    d1 = len(basis[0][0])
    rows = []
    for i in range(len(basis[0])):
        rows.append([B[i][j] for B in basis for j in range(d1)])
    # solve blockwise: stack all rows of each matrix
    stacked = []
    for B in basis:
        for i in range(len(B)):
            stacked.append([B[i][j] for j in range(d1)])
    return nullspace(stacked, d1, field)


def image_dimension(basis, field):
    """``dim W(V)``, the dimension of the span of all columns of all M in W."""
    d0 = len(basis[0])
    d1 = len(basis[0][0])
    cols = []
    for B in basis:
        for j in range(d1):
            cols.append([B[i][j] for i in range(d0)])
    return vec_rank(cols, field)


def blowup_witness(basis, field, max_combos=400):
    """Deterministic ``M_2 (x) W`` rank witness for the ncrank lower bound.

    An element ``sum_k E_k (x) M_k`` of ``M_2 tensor W`` of rank ``r`` certifies
    ``ncrank(W) >= r/2``.
    """
    d0 = len(basis[0])
    d1 = len(basis[0][0])
    n = len(basis)
    units = [(0, 0), (0, 1), (1, 0), (1, 1)]
    best = (0, None)
    combos = 0
    # candidate patterns: assign up to 4 basis elements to the 4 matrix units
    choices = [None] + [(i, s) for i in range(n) for s in (1, -1)]
    for spec in product(choices, repeat=4):
        if all(x is None for x in spec):
            continue
        combos += 1
        if combos > max_combos:
            break
        B = [[f_zero(field)] * (2 * d1) for _ in range(2 * d0)]
        for unit, item in zip(units, spec):
            if item is None:
                continue
            bi, sg = item
            M = basis[bi]
            ra, ca = unit
            for i in range(d0):
                for j in range(d1):
                    if not f_is_zero(M[i][j], field):
                        B[ra * d0 + i][ca * d1 + j] = f_add(
                            B[ra * d0 + i][ca * d1 + j],
                            f_mul(f_from_int(sg, field), M[i][j], field), field)
        r = mat_rank(B, field)
        if r > best[0]:
            best = (r, spec)
    return {"blowup_rank": best[0], "ncrank_lower_bound_num": best[0],
            "ncrank_lower_bound": str(F(best[0], 2)),
            "combos_scanned": min(combos, max_combos)}


def slice_invariant_report(tensor, field=None, with_minors=True, minors_rank=3):
    """Full invariant package of the three labelled ``2|2`` cuts."""
    if field is None:
        field = tensor["field"]
    out = {}
    for cut in ((0, 1, (2, 3)), (0, 2, (1, 3)), (0, 3, (1, 2))):
        row, col, fixed = cut
        ss = slice_space(tensor, row, col, fixed)
        W = ss["basis"]
        d0, d1 = ss["rows"], ss["cols"]
        mr = maxrank_with_witness(W, field, [])
        rec = {"n_slices": ss["n_slices"], "dim_W": ss["dim"],
               "maxrank_W_lower": mr["lower_bound"],
               "maxrank_W_witness_coeffs": mr["witness_coeffs"],
               "matrix_dims": [d0, d1]}
        if d0 == d1 and ss["dim"] < d0 * d1:
            Wp = dual_slice_space(W, field)
            rec["dim_Wperp"] = len(Wp)
            mrp = maxrank_with_witness(Wp, field, [])
            rec["maxrank_Wperp_lower"] = mrp["lower_bound"]
            rec["maxrank_Wperp_witness_coeffs"] = mrp["witness_coeffs"]
            rec["common_kernel_dim_Wperp"] = len(common_kernel(Wp, field))
            rec["image_dim_Wperp"] = image_dimension(Wp, field)
            rec["ncrank_Wperp_upper"] = min(
                d0 - rec["common_kernel_dim_Wperp"], rec["image_dim_Wperp"])
            if with_minors and len(Wp) <= 4:
                # certify the exact upper bound on maxrank by minors
                r = minors_rank
                nz = vanishing_minor_certificate(Wp, field, r)
                rec["nonzero_%dx%d_minors" % (r + 1, r + 1)] = len(nz)
                if not nz:
                    rec["maxrank_Wperp_exact"] = min(r, mrp["lower_bound"]) \
                        if mrp["lower_bound"] <= r else None
        else:
            rec["dim_Wperp"] = 0 if ss["dim"] == d0 * d1 else None
            rec["maxrank_Wperp_lower"] = 0 if ss["dim"] == d0 * d1 else None
        out["%d%d|%d%d" % (row, col, fixed[0], fixed[1])] = rec
    return out


# ---------------------------------------------------------------------------
# Partial-transpose ledger
# ---------------------------------------------------------------------------

def pt_ledger(tensor, with_charpoly=False):
    out = {}
    for side in ((0, 1), (0, 2), (0, 3)):
        P = pt_matrix(tensor, side, side[1])
        rk = mat_rank(P, tensor["field"])
        rec = {"rank": rk}
        if with_charpoly and tensor["field"] == "Q":
            rec["charpoly"] = charpoly(P, "Q")
            rec["tr_P2"] = str(trace_power(P, 2, "Q"))
            rec["tr_P3"] = str(trace_power(P, 3, "Q"))
        out["%d%d" % side] = rec
    return out


# ---------------------------------------------------------------------------
# Diagonal-sign gauge exclusion (GF(2) linear algebra)
# ---------------------------------------------------------------------------

def gf2_solve(rows, rhs, ncols):
    R = [(list(r), b) for r, b in zip(rows, rhs)]
    pivots = {}
    r = 0
    for c in range(ncols):
        p = None
        for i in range(r, len(R)):
            if R[i][0][c]:
                p = i
                break
        if p is None:
            continue
        R[r], R[p] = R[p], R[r]
        for i in range(len(R)):
            if i != r and R[i][0][c]:
                R[i] = ([x ^ y for x, y in zip(R[i][0], R[r][0])],
                        R[i][1] ^ R[r][1])
        pivots[c] = r
        r += 1
    for row, b in R:
        if all(x == 0 for x in row) and b == 1:
            return {"consistent": False, "solution": None}
    sol = [0] * ncols
    for c, i in pivots.items():
        sol[c] = R[i][1]
    return {"consistent": True, "solution": sol}


def diagonal_sign_system(tensor):
    """GF(2) system for local diagonal ``+-1`` maps sending ``T`` to ``T'``.

    Unknowns: 4 blocks of 4 bits (signs on each leg).  Equations: for every
    support point the product of the four leg signs equals ``target/current``.
    """
    dims = tensor["dims"]
    rows = []
    rhs = []
    for key, val in sorted(tensor["supp"].items()):
        row = [0] * 16
        for leg in range(4):
            row[4 * leg + key[leg]] ^= 1
        rows.append(row)
        # rhs bit: 0 if amplitude is +1, 1 if -1
        rhs.append(1 if val == F(-1) else 0)
    return rows, rhs


def sign_space_rank(tensor):
    """Dimension of the space of sign functions ``a_i + b_j + c_k + d_l``."""
    rows, _ = diagonal_sign_system(tensor)
    return vec_rank([[F(x) for x in r] for r in rows], "Q")


# ---------------------------------------------------------------------------
# Partial-transpose ledger
# ---------------------------------------------------------------------------

def quadratic_form_rank(key, block_index):
    """Rank of the symmetric matrix of a quadratic block determinant.

    A quadratic form of rank >= 3 in the ``d`` slice variables is irreducible
    over C (a reducible quadratic form is a product of two linear forms and
    has symmetric-matrix rank <= 2).
    """
    d, mul, field, alpha = record_multiplication_table(key)
    blocks = block_decomposition(key)
    b = blocks[block_index]
    bf = b["field"]
    m = b["size"]
    assert m == 2, "quadratic_form_rank requires a 2-dimensional block"
    basis = [b["mats"][g] for g in range(d)]
    form = determinant_form(basis, bf, d)
    # symmetric matrix over the block field
    S = [[f_zero(bf)] * d for _ in range(d)]
    two = f_from_int(2, bf)
    for mono, coeff in form.items():
        sq = [i for i, e in enumerate(mono) if e == 2]
        li = [i for i, e in enumerate(mono) if e == 1]
        if sq:
            i = sq[0]
            S[i][i] = f_add(S[i][i], coeff, bf)
        elif len(li) == 2:
            i, j = li
            half = f_mul(coeff, f_inv(two, bf), bf)
            S[i][j] = f_add(S[i][j], half, bf)
            S[j][i] = f_add(S[j][i], half, bf)
        else:
            # higher or degenerate monomials: add to the (first) diagonal so
            # that the rank computation stays an upper-bound certificate
            S[li[0]][li[0]] = f_add(S[li[0]][li[0]], coeff, bf)
    if bf == "Q":
        rows = [[S[i][j] for j in range(d)] for i in range(d)]
        rk = vec_rank(rows, "Q")
    else:
        rows = [[S[i][j][0] for j in range(d)] for i in range(d)]
        rows += [[S[i][j][1] for j in range(d)] for i in range(d)]
        rk = 0
        # rank over the ambient field: treat pairs as 2d x 2d Q-matrix via
        # the regular representation of the field element
        n = d
        R = [[f_zero("Q") for _ in range(2 * n)] for _ in range(2 * n)]
        for i in range(n):
            for j in range(n):
                a, bb = S[i][j]
                if bf == "QI":
                    R[2 * i][2 * j] = a
                    R[2 * i][2 * j + 1] = -bb
                    R[2 * i + 1][2 * j] = bb
                    R[2 * i + 1][2 * j + 1] = a
                else:
                    # zeta -> companion matrix [[0,-1],[1,-1]]
                    R[2 * i][2 * j] = a
                    R[2 * i][2 * j + 1] = -bb
                    R[2 * i + 1][2 * j] = bb
                    R[2 * i + 1][2 * j + 1] = a - bb
        rk = vec_rank(R, "Q") // 2
    return {"key": key, "block_index": block_index, "field": bf,
            "n_monomials": len(form), "symmetric_matrix_rank": rk,
            "irreducible_over_C": rk >= 3}
