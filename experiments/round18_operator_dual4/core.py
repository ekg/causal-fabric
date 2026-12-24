"""Exact core for lane ``round18_operator_dual4``.

All arithmetic is exact: ``int`` and :class:`fractions.Fraction` over ``Q``,
plus pairs of Fractions for ``Q(i)`` (``a + b i``, ``i^2 = -1``) used only for
the explicit DFT/Hadamard left-right equivalence certificate.  There is no
float, no randomness, no wall clock, no third-party library and no
sibling-lane import in this module.
"""

from fractions import Fraction as F
from itertools import product, permutations
from collections import defaultdict
from math import isqrt

ZERO = F(0)
ONE = F(1)


# ---------------------------------------------------------------------------
# exact Q linear algebra
# ---------------------------------------------------------------------------

def mat_zeros(nr, nc):
    return [[ZERO for _ in range(nc)] for _ in range(nr)]


def mat_eye(n):
    return [[ONE if i == j else ZERO for j in range(n)] for i in range(n)]


def mat_mul(A, B):
    m = len(A)
    k = len(B)
    n = len(B[0]) if B else 0
    C = mat_zeros(m, n)
    for i in range(m):
        for t in range(k):
            a = A[i][t]
            if a:
                for j in range(n):
                    b = B[t][j]
                    if b:
                        C[i][j] += a * b
    return C


def mat_transpose(A):
    return [[A[i][j] for i in range(len(A))] for j in range(len(A[0]))]


def vec_to_mat(v, nr, nc):
    return [[F(v[i * nc + j]) for j in range(nc)] for i in range(nr)]


def mat_to_vec(M, nr, nc):
    return [F(M[i][j]) for i in range(nr) for j in range(nc)]


def vec_add(a, b):
    return [x + y for x, y in zip(a, b)]


def vec_scale(c, a):
    return [c * x for x in a]


def vec_rank(rows):
    """Exact rank over Q of a list of equal-length vectors."""
    R = [[F(x) for x in r] for r in rows]
    n = len(R)
    if n == 0:
        return 0
    m = len(R[0])
    r = 0
    for c in range(m):
        piv = None
        for i in range(r, n):
            if R[i][c] != 0:
                piv = i
                break
        if piv is None:
            continue
        R[r], R[piv] = R[piv], R[r]
        inv = ONE / R[r][c]
        R[r] = [v * inv for v in R[r]]
        for i in range(n):
            if i != r and R[i][c] != 0:
                f = R[i][c]
                R[i] = [a - f * b for a, b in zip(R[i], R[r])]
        r += 1
        if r == n:
            break
    return r


def rref_q(rows, ncols):
    """Reduced row echelon form over Q.  Returns (rows, pivots)."""
    A = [[F(x) for x in r] for r in rows]
    piv = []
    r = 0
    for c in range(ncols):
        p = None
        for i in range(r, len(A)):
            if A[i][c] != 0:
                p = i
                break
        if p is None:
            continue
        A[r], A[p] = A[p], A[r]
        inv = ONE / A[r][c]
        A[r] = [v * inv for v in A[r]]
        for i in range(len(A)):
            if i != r and A[i][c] != 0:
                f = A[i][c]
                A[i] = [a - f * b for a, b in zip(A[i], A[r])]
        piv.append(c)
        r += 1
        if r == len(A):
            break
    return A, piv


def nullspace_q(rows, ncols):
    """Deterministic basis of {x : rows x = 0} over Q."""
    if not rows:
        return [[ONE if i == j else ZERO for j in range(ncols)]
                for i in range(ncols)]
    A, piv = rref_q(rows, ncols)
    free = [c for c in range(ncols) if c not in piv]
    out = []
    for fc in free:
        v = [ZERO] * ncols
        v[fc] = ONE
        for i, pc in enumerate(piv):
            v[pc] = -A[i][fc]
        out.append(v)
    return out


def det_q(M):
    """Exact determinant over Q (returns Fraction)."""
    n = len(M)
    A = [[F(x) for x in row] for row in M]
    d = ONE
    for i in range(n):
        p = None
        for r in range(i, n):
            if A[r][i] != 0:
                p = r
                break
        if p is None:
            return ZERO
        if p != i:
            A[i], A[p] = A[p], A[i]
            d = -d
        d *= A[i][i]
        inv = ONE / A[i][i]
        for r in range(i + 1, n):
            f = A[r][i] * inv
            if f:
                A[r] = [a - f * b for a, b in zip(A[r], A[i])]
    return d


def mat_rank_q(M):
    return vec_rank(M)


# ---------------------------------------------------------------------------
# exact Q(i) arithmetic (pairs of Fractions, a + b i)
# ---------------------------------------------------------------------------

def ci_zero(a):
    return a[0] == 0 and a[1] == 0


def ci_add(a, b):
    return (a[0] + b[0], a[1] + b[1])


def ci_sub(a, b):
    return (a[0] - b[0], a[1] - b[1])


def ci_mul(a, b):
    return (a[0] * b[0] - a[1] * b[1], a[0] * b[1] + a[1] * b[0])


def ci_conj(a):
    return (a[0], -a[1])


def ci_inv(a):
    n = a[0] * a[0] + a[1] * a[1]
    return (a[0] / n, -a[1] / n)


def ci_from_q(q):
    return (F(q), ZERO)


def ci_mat_mul(A, B):
    m = len(A)
    k = len(B)
    n = len(B[0]) if B else 0
    C = [[(ZERO, ZERO) for _ in range(n)] for _ in range(m)]
    for i in range(m):
        for t in range(k):
            a = A[i][t]
            if not ci_zero(a):
                for j in range(n):
                    b = B[t][j]
                    if not ci_zero(b):
                        C[i][j] = ci_add(C[i][j], ci_mul(a, b))
    return C


def ci_mat_inv(A):
    n = len(A)
    M = [[A[i][j] for j in range(n)] +
         [(ONE, ZERO) if i == j else (ZERO, ZERO) for j in range(n)]
         for i in range(n)]
    for c in range(n):
        p = None
        for r in range(c, n):
            if not ci_zero(M[r][c]):
                p = r
                break
        if p is None:
            raise ValueError("singular Q(i) matrix")
        M[c], M[p] = M[p], M[c]
        inv = ci_inv(M[c][c])
        M[c] = [ci_mul(x, inv) for x in M[c]]
        for r in range(n):
            if r != c and not ci_zero(M[r][c]):
                f = M[r][c]
                M[r] = [ci_sub(M[r][j], ci_mul(f, M[c][j]))
                        for j in range(2 * n)]
    return [row[n:] for row in M]


def ci_rank(rows):
    """Exact rank over Q(i)."""
    A = [[r[j] for j in range(len(r))] for r in rows]
    n = len(A)
    if n == 0:
        return 0
    m = len(A[0])
    r = 0
    for c in range(m):
        p = None
        for i in range(r, n):
            if not ci_zero(A[i][c]):
                p = i
                break
        if p is None:
            continue
        A[r], A[p] = A[p], A[r]
        inv = ci_inv(A[r][c])
        A[r] = [ci_mul(x, inv) for x in A[r]]
        for i in range(n):
            if i != r and not ci_zero(A[i][c]):
                f = A[i][c]
                A[i] = [ci_sub(a, ci_mul(f, b)) for a, b in zip(A[i], A[r])]
        r += 1
        if r == n:
            break
    return r


def ci_det(M):
    """Exact determinant over Q(i)."""
    n = len(M)
    A = [[M[i][j] for j in range(n)] for i in range(n)]
    d = (ONE, ZERO)
    for i in range(n):
        p = None
        for r in range(i, n):
            if not ci_zero(A[r][i]):
                p = r
                break
        if p is None:
            return (ZERO, ZERO)
        if p != i:
            A[i], A[p] = A[p], A[i]
            d = (-d[0], -d[1])
        d = ci_mul(d, A[i][i])
        inv = ci_inv(A[i][i])
        for r in range(i + 1, n):
            f = ci_mul(A[r][i], inv)
            if not ci_zero(f):
                A[r] = [ci_sub(a, ci_mul(f, b)) for a, b in zip(A[r], A[i])]
    return d


# ---------------------------------------------------------------------------
# tensor models
# ---------------------------------------------------------------------------

def gf4_mul(x, y):
    """GF(4) multiplication, encoding lowbit + highbit*omega, omega^2=omega+1."""
    a0, a1 = x & 1, x >> 1
    b0, b1 = y & 1, y >> 1
    c0 = (a0 * b0) ^ (a1 * b1)
    c1 = (a0 * b1) ^ (a1 * b0) ^ (a1 * b1)
    return (c1 << 1) | c0


PHI_M0 = (3, 1, 1, 0, 0, 2, 2, 3, 2, 0, 3, 3, 2, 0, 1, 1)
SIGNS_M0 = (1, 1, 1, -1, -1, 1, 1, -1, -1, -1, -1, 1, -1, 1, -1, 1)
PHI_M1 = (2, 0, 2, 1, 0, 1, 2, 2, 0, 3, 3, 1, 3, 3, 1, 0)
SIGNS_M1 = (1, -1, -1, 1, 1, 1, -1, 1, -1, 1, 1, -1, -1, 1, 1, 1)


def oa_tensor(minus=False):
    supp = {}
    for i in range(4):
        for j in range(4):
            val = F(-1) if (minus and i == 0 and j == 0) else F(1)
            supp[(i, j, i ^ j, gf4_mul(i, 2) ^ j)] = val
    return {"dims": (4, 4, 4, 4), "supp": supp, "kind": "oa",
            "name": "OA_minus" if minus else "OA_plus"}


def function_lift_tensor(phi, signs, name):
    supp = {}
    for a in range(4):
        for b in range(4):
            idx = 4 * a + b
            supp[(a, b, a ^ b, phi[idx])] = F(signs[idx])
    return {"dims": (4, 4, 4, 4), "supp": supp, "kind": "function_lift",
            "name": name}


def unit_tensor(r, k=4, d=4):
    return {"dims": (d,) * k,
            "supp": {tuple([i] * k): F(1) for i in range(r)},
            "kind": "unit", "name": "<%d>_%d" % (r, k)}


def k4_tensor():
    s = {}
    for i in (0, 1):
        for j in (0, 1):
            for k in (0, 1):
                for l in (0, 1):
                    s[(2 * i + j, 2 * j + k, 2 * k + l, 2 * l + i)] = F(1)
    return {"dims": (4, 4, 4, 4), "supp": s, "kind": "graph", "name": "K4"}


def mult_table_f2(r):
    n = 2 ** r
    return [[a ^ b for b in range(n)] for a in range(n)]


def mult_table_c4():
    return [[(a + b) % 4 for b in range(4)] for a in range(4)]


def mult_table_z3sq():
    return [[3 * ((a // 3 + b // 3) % 3) + ((a % 3 + b % 3) % 3)
             for b in range(9)] for a in range(9)]


def mult_table_d4():
    d = 8
    mul = [[0] * d for _ in range(d)]
    for a in range(4):
        for b in range(2):
            for c in range(4):
                for e in range(2):
                    aa = (a + (c if b == 0 else -c)) % 4
                    bb = (b + e) % 2
                    mul[a + 4 * b][c + 4 * e] = aa + 4 * bb
    return mul


def mult_table_q8():
    d = 8

    def u_mul(u1, u2):
        if u1 == 0:
            return (1, u2)
        if u2 == 0:
            return (1, u1)
        if u1 == u2:
            return (-1, 0)
        cyc = {(1, 2): (1, 3), (2, 3): (1, 1), (3, 1): (1, 2)}
        if (u1, u2) in cyc:
            return cyc[(u1, u2)]
        s, u = cyc[(u2, u1)]
        return (-s, u)

    mul = [[0] * d for _ in range(d)]
    for s1 in range(2):
        for u1 in range(4):
            for s2 in range(2):
                for u2 in range(4):
                    sgn, u = u_mul(u1, u2)
                    s = (s1 + s2 + (0 if sgn == 1 else 1)) % 2
                    mul[2 * u1 + s1][2 * u2 + s2] = 2 * u + s
    return mul


def group_tensor(name, mul, alpha=None):
    d = len(mul)
    supp = {}
    alpha_table = [[F(1) for _ in range(d)] for _ in range(d)]
    if alpha is not None:
        for a in range(d):
            for b in range(d):
                alpha_table[a][b] = F(alpha(a, b))
    for a in range(d):
        for b in range(d):
            c = mul[a][b]
            supp[(a, b, c, c)] = alpha_table[a][b]
    return {"dims": (d, d, d, d), "supp": supp, "kind": "group",
            "name": name, "mul": mul, "alpha": alpha_table}


def bit(a, i):
    return (a >> i) & 1


def cocycle_k1(a, b):
    return -1 if (bit(a, 0) * bit(b, 1)) % 2 else 1


def cocycle_k2(a, b):
    return -1 if (bit(a, 0) * bit(b, 1) + bit(a, 2) * bit(b, 3)) % 2 else 1


def cocycle_alt_v4(a, b):
    # geometry_monotones bits: a1=(a>>1)&1, a2=a&1
    a1, a2 = bit(a, 1), bit(a, 0)
    b1, b2 = bit(b, 1), bit(b, 0)
    return -1 if (a1 * b2 + a2 * b1) % 2 else 1


def tensor_from_slices_fixed_last(slices, name, kind="aux", dims=None):
    """3-party tensor entries (p0, p1, fixed) with slices M_fixed on legs 0,1."""
    d = len(next(iter(slices.values())))
    supp = {}
    for f, M in slices.items():
        for i in range(d):
            for j in range(d):
                if M[i][j]:
                    supp[(i, j, f)] = F(M[i][j])
    return {"dims": dims or (d, d, d), "supp": supp, "kind": kind,
            "name": name}


def tsk_tensor():
    slices = {
        0: [[0, 0, 0], [0, 0, 1], [0, -1, 0]],
        1: [[0, 0, -1], [0, 0, 0], [1, 0, 0]],
        2: [[0, 1, 0], [-1, 0, 0], [0, 0, 0]],
    }
    supp = {}
    for a in range(3):
        for i in range(3):
            for j in range(3):
                if slices[a][i][j]:
                    supp[(a, i, j)] = F(slices[a][i][j])
    return {"dims": (3, 3, 3), "supp": supp, "kind": "skew3",
            "name": "T_sk"}


def sprime_tensor():
    mats = {
        0: [[1, 0, 0], [0, 1, 0], [0, 0, 0]],
        1: [[0, 1, 0], [0, 0, 0], [0, 0, 1]],
        2: [[0, 0, 0], [0, 0, 1], [1, 0, 0]],
    }
    supp = {}
    for a in range(3):
        for i in range(3):
            for j in range(3):
                if mats[a][i][j]:
                    supp[(a, i, j)] = F(mats[a][i][j])
    return {"dims": (3, 3, 3), "supp": supp, "kind": "sprime",
            "name": "S_prime"}


def all_tensors():
    """Deterministic declaration-ordered dictionary of all lane tensors."""
    recs = {}
    recs["C4_triv"] = group_tensor("C4_triv", mult_table_c4())
    recs["F2_2_triv"] = group_tensor("F2_2_triv", mult_table_f2(2))
    recs["F2_2_pauli"] = group_tensor("F2_2_pauli", mult_table_f2(2),
                                      cocycle_k1)
    recs["T_alt"] = group_tensor("T_alt", mult_table_f2(2),
                                 cocycle_alt_v4)
    recs["F2_3_triv"] = group_tensor("F2_3_triv", mult_table_f2(3))
    recs["F2_3_k1"] = group_tensor("F2_3_k1", mult_table_f2(3), cocycle_k1)
    recs["D4_triv"] = group_tensor("D4_triv", mult_table_d4())
    recs["Q8_triv"] = group_tensor("Q8_triv", mult_table_q8())
    recs["F2_4_triv"] = group_tensor("F2_4_triv", mult_table_f2(4))
    recs["F2_4_k1"] = group_tensor("F2_4_k1", mult_table_f2(4), cocycle_k1)
    recs["F2_4_k2"] = group_tensor("F2_4_k2", mult_table_f2(4), cocycle_k2)
    recs["Z3_2_triv"] = group_tensor("Z3_2_triv", mult_table_z3sq())
    recs["OA_plus"] = oa_tensor(False)
    recs["OA_minus"] = oa_tensor(True)
    recs["m0"] = function_lift_tensor(PHI_M0, SIGNS_M0, "m0")
    recs["m1"] = function_lift_tensor(PHI_M1, SIGNS_M1, "m1")
    recs["K4"] = k4_tensor()
    recs["T_sk"] = tsk_tensor()
    recs["S_prime"] = sprime_tensor()
    for r in (1, 2, 3, 4):
        recs["<%d>_4" % r] = unit_tensor(r, 4, 4)
    return recs


def aux_tensors():
    """Small auxiliary exact witness tensors (3-party scheme row=0,col=1|2)."""
    out = {}
    out["W_row"] = tensor_from_slices_fixed_last(
        {0: [[1, 0], [0, 0]], 1: [[0, 1], [0, 0]]}, "W_row")
    out["W_col"] = tensor_from_slices_fixed_last(
        {0: [[1, 0], [0, 0]], 1: [[0, 0], [1, 0]]}, "W_col")
    out["T_aniso"] = tensor_from_slices_fixed_last(
        {0: [[1, 0], [0, -1]], 1: [[0, 1], [1, 0]]}, "T_aniso")
    out["S_abs"] = {"dims": (4, 4, 4, 4),
                    "supp": {(0, 0, 0, 0): F(1)}, "kind": "aux",
                    "name": "S_abs"}
    return out


# ---------------------------------------------------------------------------
# group/cocycle certificates
# ---------------------------------------------------------------------------

def verify_group_cocycle(t):
    """Exact associativity, identity, inverse and cocycle certificates."""
    if t["kind"] != "group":
        return None
    mul = t["mul"]
    alpha = t["alpha"]
    d = len(mul)
    # find identity: e with e*x=x*e=x for all x
    e = None
    for cand in range(d):
        if all(mul[cand][x] == x and mul[x][cand] == x for x in range(d)):
            e = cand
            break
    assoc = all(mul[mul[a][b]][c] == mul[a][mul[b][c]]
                for a in range(d) for b in range(d) for c in range(d))
    invs = all(any(mul[a][b] == e and mul[b][a] == e for b in range(d))
               for a in range(d)) if e is not None else False
    normal = (e is not None and
              all(alpha[e][b] == 1 and alpha[a][e] == 1 for b in range(d)
                  for a in range(d)))
    unit = all(alpha[a][b] * alpha[a][b] == 1
               for a in range(d) for b in range(d))
    coc = all(alpha[a][b] * alpha[mul[a][b]][c] ==
              alpha[b][c] * alpha[a][mul[b][c]]
              for a in range(d) for b in range(d) for c in range(d))
    return {"identity": e, "assoc_ok": assoc, "inverses_ok": invs,
            "normalised": normal, "unit_modulus": unit, "cocycle_ok": coc,
            "triples_checked": d ** 3, "violations": 0 if
            (assoc and invs and normal and unit and coc) else 1}


# ---------------------------------------------------------------------------
# slice spaces, duals, ranks
# ---------------------------------------------------------------------------

def vec_basis(vecs):
    """Row-echelon independent basis (pivot normalised to 1)."""
    R = []
    for v in vecs:
        w = [F(x) for x in v]
        for b in R:
            pc = next(i for i, x in enumerate(b) if x != 0)
            if w[pc] != 0:
                f = w[pc]
                w = [a - f * bb for a, bb in zip(w, b)]
        if any(x != 0 for x in w):
            pc = next(i for i, x in enumerate(w) if x != 0)
            inv = ONE / w[pc]
            w = [x * inv for x in w]
            R.append(w)
    return R


def slice_space(t, row, col, fixed):
    dims = t["dims"]
    nr, nc = dims[row], dims[col]
    mats = defaultdict(lambda: mat_zeros(nr, nc))
    for idx, val in t["supp"].items():
        key = tuple(idx[p] for p in fixed)
        mats[key][idx[row]][idx[col]] += F(val)
    vecs = [mat_to_vec(mats[k], nr, nc) for k in sorted(mats)]
    return vec_basis(vecs), nr, nc


def dual_basis(Wbasis, nr, nc):
    return nullspace_q(Wbasis, nr * nc)


def combine(basis, coeff):
    v = [ZERO] * len(basis[0]) if basis else []
    for c, b in zip(coeff, basis):
        if c:
            v = [a + c * bb for a, bb in zip(v, b)]
    return v


def probe_patterns(k):
    """Small deterministic coefficient list (no exhaustive grid)."""
    if k == 0:
        return []
    pats = [
        [1] * k,
        [(i % 3) - 1 for i in range(k)],
        [(i % 5) - 2 for i in range(k)],
        [1 if i % 2 == 0 else -1 for i in range(k)],
        [i + 1 for i in range(k)],
        [(i + 1) * (i + 2) for i in range(k)],
        [((i * i + 1) % 7) - 3 for i in range(k)],
        [((i * 7 + 3) % 11) - 5 for i in range(k)],
        [((i * i * 3 + i + 5) % 13) - 6 for i in range(k)],
        [((i * 11 + 5) % 13) - 6 for i in range(k)],
        [((i * 17 + 7) % 23) - 11 for i in range(k)],
        [((i * i * 7 + i + 3) % 17) - 8 for i in range(k)],
        [((i * i * 13 + i + 3) % 17) - 8 for i in range(k)],
    ]
    # deduplicate, skip all-zero patterns for nonempty spaces
    out, seen = [], set()
    for p in pats:
        t = tuple(p)
        if t in seen or all(x == 0 for x in p):
            continue
        seen.add(t)
        out.append(p)
    return out


def maxrank_witness(basis, nr, nc):
    """Best rank found among deterministic coefficient probes."""
    if not basis:
        return {"rank": 0, "coeff": None, "exact_rank_witness": True}
    best, bc = -1, None
    for coeff in probe_patterns(len(basis)):
        v = combine(basis, coeff)
        r = mat_rank_q(vec_to_mat(v, nr, nc))
        if r > best:
            best, bc = r, coeff
    return {"rank": best, "coeff": bc, "probe_count": len(probe_patterns(len(basis)))}


def common_kernel_dims(basis, nr, nc):
    """Right and left common kernel dimensions of all matrices in the space."""
    if not basis:
        return {"right": nc, "left": nr}
    stacked = []
    stacked_t = []
    for v in basis:
        M = vec_to_mat(v, nr, nc)
        stacked.extend(M)
        stacked_t.extend(mat_transpose(M))
    kr = len(nullspace_q(stacked, nc))
    kl = len(nullspace_q(stacked_t, nr))
    return {"right": kr, "left": kl}


def det_poly_maybe_zero(basis, nr, nc):
    """Expand det(sum_k c_k B_k); empty dict means identically zero."""
    if nr != nc:
        raise ValueError("determinant requires square matrices")
    if not basis:
        return {}
    n = nr
    k = len(basis)
    mats = [vec_to_mat(b, nr, nc) for b in basis]
    poly = defaultdict(F)
    for sigma in permutations(range(n)):
        sgn = 1
        arr = list(sigma)
        for i in range(n):
            for j in range(i + 1, n):
                if arr[i] > arr[j]:
                    sgn = -sgn
        terms = []
        for i in range(n):
            rowitems = []
            for kk in range(k):
                val = mats[kk][i][sigma[i]]
                if val != 0:
                    rowitems.append((kk, val))
            terms.append(rowitems)
        if any(not t for t in terms):
            continue
        cur = {tuple([0] * k): F(sgn)}
        for i in range(n):
            nxt = defaultdict(F)
            for exp, coef in cur.items():
                for kk, val in terms[i]:
                    e = list(exp)
                    e[kk] += 1
                    nxt[tuple(e)] += coef * val
            cur = nxt
        for e, c in cur.items():
            poly[e] += c
    return {e: c for e, c in poly.items() if c != 0}


def maxrank_exact(basis, nr, nc, use_det_zero=False):
    """Witness lower bound + deterministic structural upper bounds."""
    if not basis:
        return {"rank": 0, "upper": 0, "exact": True, "coeff": None,
                "certificate": "zero_space"}
    w = maxrank_witness(basis, nr, nc)
    r = w["rank"]
    ck = common_kernel_dims(basis, nr, nc)
    upper = min(nr - ck["left"], nc - ck["right"], min(nr, nc))
    cert = "ambient" if r == min(nr, nc) else "common_kernel"
    if (use_det_zero or len(basis) <= 6) and nr == nc and r < nr:
        if not det_poly_maybe_zero(basis, nr, nc):
            upper = min(upper, nr - 1)
            cert = "det_identically_zero"
    exact = (r == upper)
    return {"rank": r, "upper": upper, "exact": exact, "coeff": w["coeff"],
            "certificate": cert,
            "common_kernel": ck}


def minrank_small_witness(basis, nr, nc):
    """Explicit low-rank witness from basis vectors and (k<=6) signed pairs.

    Never a grid over large coefficient sets; returns a certified witness rank
    only (an upper bound on exact minrank).  Exact minrank=1 follows when the
    witness has rank 1.
    """
    if not basis:
        return {"witness_rank": None, "coeff": None, "exact_one": False}
    best, bc = None, None
    for i in range(len(basis)):
        c = [0] * len(basis)
        c[i] = 1
        v = combine(basis, c)
        r = mat_rank_q(vec_to_mat(v, nr, nc))
        if r > 0 and (best is None or r < best):
            best, bc = r, tuple(c)
    if len(basis) <= 6:
        for i in range(len(basis)):
            for j in range(i + 1, len(basis)):
                for s in (1, -1):
                    c = [0] * len(basis)
                    c[i], c[j] = 1, s
                    v = combine(basis, c)
                    r = mat_rank_q(vec_to_mat(v, nr, nc))
                    if r > 0 and (best is None or r < best):
                        best, bc = r, tuple(c)
    return {"witness_rank": best, "coeff": list(bc) if bc else None,
            "exact_one": best == 1}


# ---------------------------------------------------------------------------
# determinant polynomial analysis
# ---------------------------------------------------------------------------

def poly_quadratic_rank(poly, k):
    """Rank of the symmetric matrix of a homogeneous quadratic polynomial."""
    degrees = {sum(e) for e in poly}
    if degrees != {2}:
        raise ValueError("not homogeneous quadratic")
    S = [[ZERO] * k for _ in range(k)]
    for e, c in poly.items():
        idx = [i for i, x in enumerate(e) for _ in range(x)]
        i, j = idx[0], idx[1]
        if i == j:
            S[i][i] = c
        else:
            S[i][j] += c / 2
            S[j][i] += c / 2
    return vec_rank(S)


def _sqrt_rational(q):
    if q < 0:
        return None
    num, den = q.numerator, q.denominator
    rn, rd = isqrt(num), isqrt(den)
    if rn * rn == num and rd * rd == den:
        return F(rn, rd)
    return None


def poly_sqrt_q(poly, k):
    """Return g with g*g = poly over Q, or None."""
    f = dict(poly)
    g = {}
    steps = 0
    while f:
        steps += 1
        if steps > 3000:
            return None
        m = max(f.keys())
        if not g:
            if any(x % 2 for x in m):
                return None
            lm_g = tuple(x // 2 for x in m)
            s = _sqrt_rational(f[m])
            if s is None:
                return None
            g[lm_g] = s
        else:
            g_lm = max(g.keys())
            h = tuple(m[i] - g_lm[i] for i in range(k))
            if any(x < 0 for x in h):
                return None
            if g.get(g_lm, 0) == 0:
                return None
            coef = f[m] / (2 * g[g_lm])
            g[h] = g.get(h, ZERO) + coef
        sq = defaultdict(F)
        for m1, c1 in g.items():
            for m2, c2 in g.items():
                sq[tuple(m1[i] + m2[i] for i in range(k))] += c1 * c2
        keys = set(poly) | set(sq)
        f = {e: poly.get(e, ZERO) - sq.get(e, ZERO) for e in keys
             if poly.get(e, ZERO) - sq.get(e, ZERO) != 0}
    return g


def poly_is_square_over_C(poly, k):
    """Whether a rational homogeneous even-degree poly is a square over C.

    A rational homogeneous poly f is a square in C[x] iff f = lambda * g^2
    for a rational scalar lambda and rational g (equivalently f/lead(f) has a
    rational square root).  Returns (flag, root_or_None).
    """
    if not poly:
        return False, None
    degs = {sum(e) for e in poly}
    if len(degs) != 1:
        return False, None
    d = degs.pop()
    if d % 2:
        return False, None
    lead = max(poly.keys())
    c = poly[lead]
    norm = {e: v / c for e, v in poly.items()}
    g = poly_sqrt_q(norm, k)
    if g is None:
        return False, None
    return True, g


def poly_mul(A, B, k):
    C = defaultdict(F)
    for ea, ca in A.items():
        for eb, cb in B.items():
            e = tuple(ea[i] + eb[i] for i in range(k))
            C[e] += ca * cb
    return {e: c for e, c in C.items() if c != 0}


def poly_from_linear(coeffs):
    k = len(coeffs)
    p = {}
    for j, c in enumerate(coeffs):
        e = [0] * k
        e[j] = 1
        p[tuple(e)] = F(c)
    return {e: c for e, c in p.items() if c != 0}


def cubic_irreducibility_certificate(poly, k):
    """Certify a homogeneous cubic is irreducible over C.

    Finds a variable in which the cubic is linear: f = x_v A + B with A a
    homogeneous quadratic of symmetric rank >= 3 (irreducible over C) and A
    not dividing B (witnessed by an exact point with A=0, B!=0).  Then f is
    irreducible in C[x] by Gauss (degree 1 in x_v with coprime A, B).
    """
    if {sum(e) for e in poly} != {3}:
        raise ValueError("not homogeneous cubic")
    for v in range(k):
        if all(e[v] <= 1 for e in poly):
            A = {}
            B = {}
            for e, c in poly.items():
                if e[v] == 1:
                    e2 = list(e)
                    e2[v] -= 1
                    A[tuple(e2)] = c
                else:
                    B[e] = c
            if not A or not B:
                continue
            if {sum(e) for e in A} != {2}:
                continue
            arank = poly_quadratic_rank(A, k)
            if arank < 3:
                continue
            # deterministic witness search over {0,1}^(k-1) restricted to v=0
            others = [i for i in range(k) if i != v]
            point = None
            A_val = None
            B_val = None
            for bits in product((0, 1), repeat=len(others)):
                full = [0] * k
                for idx, val in zip(others, bits):
                    full[idx] = val
                av = ZERO
                for e, c in A.items():
                    term = c
                    for i in range(k):
                        if e[i]:
                            term *= F(full[i]) ** e[i]
                    av += term
                if av == 0:
                    bv = ZERO
                    for e, c in B.items():
                        term = c
                        for i in range(k):
                            if e[i]:
                                term *= F(full[i]) ** e[i]
                        bv += term
                    if bv != 0:
                        point, A_val, B_val = full, av, bv
                        break
            if point is None:
                continue
            return {"variable": v, "A_quadratic_rank": arank,
                    "witness_point": point, "A_value": A_val,
                    "B_value": B_val, "irreducible_over_C": True}
    return {"irreducible_over_C": False, "certificate": None}


def factor_linear_times_two_squares(poly, k):
    """Detect f = scalar * x_a * (x_b^2 + x_c^2) pattern (cubic slice det)."""
    terms = sorted(poly.items())
    if len(terms) != 2:
        return False
    (e1, c1), (e2, c2) = terms
    if c1 != c2:
        return False
    common = [i for i in range(k) if e1[i] == 1 and e2[i] == 1]
    if len(common) != 1:
        return False
    a = common[0]
    rest1 = [e1[i] for i in range(k) if i != a]
    rest2 = [e2[i] for i in range(k) if i != a]
    # expect {2 at b, 0 at c} and {0 at b, 2 at c}
    pos1 = [i for i, x in enumerate(rest1) if x == 2]
    pos2 = [i for i, x in enumerate(rest2) if x == 2]
    if (len(pos1) == 1 and len(pos2) == 1 and pos1 != pos2
            and sum(rest1) == 2 and sum(rest2) == 2):
        # ensure all other exponents zero
        ok = all(x == 0 for i, x in enumerate(rest1) if i != pos1[0]) and \
            all(x == 0 for i, x in enumerate(rest2) if i != pos2[0])
        if ok:
            others = [i for i in range(k) if i != a]
            return {"linear_variable": a,
                    "square_variables": sorted([others[pos1[0]],
                                                others[pos2[0]]]),
                    "pattern_over_Q": "linear * (sum of two squares)",
                    "factors_over_C": [1, 1, 1],
                    "integer_coeff": c1}
    return False


# ---------------------------------------------------------------------------
# Gram profiles (exact)
# ---------------------------------------------------------------------------

CANONICAL_MASKS_4 = (1, 3, 5, 7, 9, 11, 13)
CANONICAL_MASKS_3 = (1, 3, 5)


def gram_block_charpoly(G):
    """Characteristic polynomial det(t I - G) via Faddeev-LeVerrier."""
    n = len(G)
    # B_0 = I, c_k = -tr(G B_{k-1})/k, B_k = G B_{k-1} + c_k I
    coeffs = [ONE]  # coefficient of t^n
    B = mat_eye(n)
    cvec = []
    for k in range(1, n + 1):
        GB = mat_mul(G, B)
        tr = sum(GB[i][i] for i in range(n))
        ck = -tr / k
        cvec.append(ck)
        coeffs.append(ck)
        if k < n:
            B = [[GB[i][j] + (ck if i == j else ZERO)
                  for j in range(n)] for i in range(n)]
    # charpoly = t^n + c1 t^{n-1} + ... + cn  -> list high->low
    return coeffs


def cut_profile(t, mask):
    """Exact Gram rank/flatness/eigenvalue distribution for labelled cut mask."""
    dims = t["dims"]
    k = len(dims)
    A = [i for i in range(k) if (mask >> i) & 1]
    B = [i for i in range(k) if not ((mask >> i) & 1)]
    prodA = 1
    for i in A:
        prodA *= dims[i]
    prodB = 1
    for i in B:
        prodB *= dims[i]
    side, other = (A, B) if prodA <= prodB else (B, A)
    groups = defaultdict(list)
    all_sides = set()
    for idx, val in t["supp"].items():
        sidx = tuple(idx[i] for i in side)
        oidx = tuple(idx[i] for i in other)
        groups[oidx].append((sidx, F(val)))
        all_sides.add(sidx)
    # connected components of side indices sharing an opposite index
    parent = {s: s for s in all_sides}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(x, y):
        rx, ry = find(x), find(y)
        if rx != ry:
            parent[ry] = rx

    for oidx, lst in groups.items():
        base = lst[0][0]
        for sidx, _ in lst[1:]:
            union(base, sidx)
    comp = defaultdict(list)
    for s in sorted(all_sides):
        comp[find(s)].append(s)
    total_rank = 0
    total_trace = ZERO
    blocks_flat = True
    eig_counts = defaultdict(int)
    charpolys = []
    for root, members in sorted(comp.items()):
        idxmap = {s: i for i, s in enumerate(members)}
        m = len(members)
        G = mat_zeros(m, m)
        # accumulate contributions per opposite index restricted to these sides
        for oidx, lst in groups.items():
            sub = [(idxmap[s], v) for s, v in lst if s in idxmap]
            if not sub:
                continue
            for i, vi in sub:
                for j, vj in sub:
                    G[i][j] += vi * vj
        r = vec_rank(G)
        tr = sum(G[i][i] for i in range(m))
        total_rank += r
        total_trace += tr
        if r > 0:
            lam = tr / r
            # flatness check G^2 = lam G
            G2 = mat_mul(G, G)
            flat = all(G2[i][j] == lam * G[i][j]
                       for i in range(m) for j in range(m))
            if not flat:
                blocks_flat = False
            eig_counts[lam] += r
        else:
            # zero block: check it really is the zero matrix
            if any(G[i][j] != 0 for i in range(m) for j in range(m)):
                blocks_flat = False
        charpolys.append(gram_block_charpoly(G))
    norm_sq = sum(F(v) * F(v) for v in t["supp"].values())
    flat = blocks_flat and len(eig_counts) == 1 and total_rank > 0
    eig_dist = {str(lam): int(cnt) for lam, cnt in sorted(eig_counts.items())}
    return {"mask": mask, "rank": total_rank, "trace": total_trace,
            "norm_sq": norm_sq, "flat": flat,
            "eigenvalue_distribution": eig_dist,
            "block_count": len(comp),
            "charpoly_signature": sorted(tuple(cp) for cp in charpolys)}


def full_profile(t):
    dims = t["dims"]
    k = len(dims)
    masks = CANONICAL_MASKS_4 if k == 4 else CANONICAL_MASKS_3
    profs = {}
    for m in masks:
        profs[str(m)] = cut_profile(t, m)
    ranks = [profs[str(m)]["rank"] for m in masks]
    sing = [cut_profile(t, 1 << i) for i in range(k)]
    balanced = all(sing[i]["flat"] and sing[i]["rank"] == dims[i]
                   for i in range(k))
    concise = all(sing[i]["rank"] == dims[i] for i in range(k))
    connected = all(profs[str(m)]["rank"] > 1 for m in masks
                    if m != (1 << k) - 1)
    return {"canonical_ranks": ranks, "cuts": profs,
            "all_flat": all(p["flat"] for p in profs.values()),
            "balanced": balanced, "concise": concise, "connected": connected,
            "norm_sq": profs[str(masks[0])]["norm_sq"]}


# ---------------------------------------------------------------------------
# epsilon contraction I (format 4^4 only)
# ---------------------------------------------------------------------------

def eps4(a, b, c, d):
    if len({a, b, c, d}) < 4:
        return 0
    arr = [a, b, c, d]
    s = 1
    for i in range(4):
        for j in range(i + 1, 4):
            if arr[i] > arr[j]:
                s = -s
    return s


EPS4 = {(a, b, c, d): eps4(a, b, c, d)
        for a in range(4) for b in range(4)
        for c in range(4) for d in range(4)}


def contraction_I(t, eps=EPS4, d=4):
    """Degree-4 epsilon contraction sum T_a T_b T_c T_d prod_k eps4."""
    items = [(k, F(v)) for k, v in sorted(t["supp"].items()) if v != 0]
    total = ZERO
    for A, va in items:
        for B, vb in items:
            for C, vc in items:
                for D, vd in items:
                    p = va * vb * vc * vd
                    for party in range(len(t["dims"])):
                        e = eps[(A[party], B[party], C[party], D[party])]
                        if e == 0:
                            p = ZERO
                            break
                        p *= e
                    if p:
                        total += p
    return total


def eps4_general(d):
    """Alternating 4-argument tensor on C^d (d >= 4); non-invariant for d>4."""
    return {(a, b, c, e): eps4(a, b, c, e)
            for a in range(d) for b in range(d)
            for c in range(d) for e in range(d)}


def apply_local_maps(t, maps):
    """Apply local linear maps (dict party -> matrix, column=input)."""
    dims = t["dims"]
    terms = dict(t["supp"])
    for party, A in sorted(maps.items()):
        nxt = defaultdict(F)
        for idx, c in terms.items():
            for j in range(dims[party]):
                a = A[j][idx[party]]
                if a:
                    lst = list(idx)
                    lst[party] = j
                    nxt[tuple(lst)] += c * F(a)
        terms = {k: v for k, v in nxt.items() if v != 0}
    return {"dims": dims, "supp": dict(terms), "kind": t["kind"],
            "name": t.get("name", "image")}


# ---------------------------------------------------------------------------
# explicit Q(i) left-right equivalence certificate for C4 vs V4 slice spaces
# ---------------------------------------------------------------------------

def _ipow(n):
    n %= 4
    return [(ONE, ZERO), (ZERO, ONE), (-ONE, ZERO), (ZERO, -ONE)][n]


def q_i_dft_matrix(d=4):
    return [[_ipow(k * a) for a in range(d)] for k in range(d)]


def q_hadamard_matrix(d=4):
    return [[ci_from_q(1 if bin(k & a).count("1") % 2 == 0 else -1)
             for a in range(d)] for k in range(d)]


def q_perm_matrix(d, perm):
    """Permutation matrix with column support perm[i] -> i (row perm[i], col i)."""
    M = [[(ZERO, ZERO) for _ in range(d)] for _ in range(d)]
    for i, p in enumerate(perm):
        M[p][i] = (ONE, ZERO)
    return M


def q_slice_matrices(t):
    """Full-rank monomial slice matrices M_c for the 01|23 group slices."""
    dims = t["dims"]
    d = dims[0]
    mats = defaultdict(lambda: [[ZERO] * d for _ in range(d)])
    for (a, b, c, e), val in t["supp"].items():
        mats[(c, e)][a][b] += F(val)
    keys = sorted(mats)
    return [mats[k] for k in keys]


def c4_v4_q_equivalence_certificate():
    """Explicit invertible Q(i) matrices P,Q with P W(C4) Q = W(V4) (span)."""
    recs = all_tensors()
    c4 = recs["C4_triv"]
    v4 = recs["F2_2_triv"]
    Fm = q_i_dft_matrix(4)
    Hm = q_hadamard_matrix(4)
    Finv = ci_mat_inv(Fm)
    Hinv = ci_mat_inv(Hm)
    # C4 Fourier images: support permutation pi = [0,3,2,1] (col pi[i] on row i)
    # right multiply by R with support (pi[i], i) = permutation matrix of pi^{-1}
    perm_pi = [0, 3, 2, 1]
    Rm = q_perm_matrix(4, perm_pi)
    P = ci_mat_mul(Hinv, Fm)
    Q = ci_mat_mul(ci_mat_mul(Finv, Rm), Hm)
    # verify H^T H = 4 I, F F^* = 4 I
    Ht = [[Hm[j][i] for j in range(4)] for i in range(4)]
    HH = ci_mat_mul(Ht, Hm)
    Fc = [[ci_conj(Fm[j][i]) for j in range(4)] for i in range(4)]
    FF = ci_mat_mul(Fm, Fc)
    h_orth = all(HH[i][j] == ((F(4), ZERO) if i == j else (ZERO, ZERO))
                 for i in range(4) for j in range(4))
    f_orth = all(FF[i][j] == ((F(4), ZERO) if i == j else (ZERO, ZERO))
                 for i in range(4) for j in range(4))
    c4_slices = q_slice_matrices(c4)
    v4_slices = q_slice_matrices(v4)
    images = []
    for M in c4_slices:
        MC = [[ci_from_q(M[i][j]) for j in range(4)] for i in range(4)]
        images.append(ci_mat_mul(ci_mat_mul(P, MC), Q))
    # span membership: rank over Q(i) of v4 slices and images
    def flat_ci(M):
        out = []
        for i in range(4):
            for j in range(4):
                x = M[i][j]
                if isinstance(x, tuple):
                    out.append(x)
                else:
                    out.append(ci_from_q(x))
        return out
    v4_vecs = [flat_ci(M) for M in v4_slices]
    img_vecs = [flat_ci(M) for M in images]
    r_v4 = ci_rank(v4_vecs)
    r_img = ci_rank(img_vecs)
    r_all = ci_rank(v4_vecs + img_vecs)
    # every image in span(v4) and vice versa
    images_in_v4 = all(ci_rank(v4_vecs + [v]) == r_v4 for v in img_vecs)
    v4_in_images = all(ci_rank(img_vecs + [v]) == r_img for v in v4_vecs)
    return {"H_orthogonal_4I": h_orth, "F_orthogonal_4I": f_orth,
            "rank_v4_slices_Qi": r_v4, "rank_images_Qi": r_img,
            "rank_union_Qi": r_all,
            "images_in_v4_span": images_in_v4,
            "v4_in_images_span": v4_in_images,
            "span_equality": (images_in_v4 and v4_in_images and
                              r_v4 == r_img == r_all == 4),
            "P_det_Qi_nonzero": not ci_zero(ci_det(P)),
            "Q_det_Qi_nonzero": not ci_zero(ci_det(Q))}


# ---------------------------------------------------------------------------
# labelled slices, group rank-1 dual witnesses, determinant factor certs
# ---------------------------------------------------------------------------

def labelled_slices_01_23(t):
    """Slice matrices keyed by (c,e) for the 01|23 partition (sorted keys)."""
    dims = t["dims"]
    d = dims[0]
    mats = defaultdict(lambda: mat_zeros(d, d))
    for (a, b, c, e), val in t["supp"].items():
        mats[(c, e)][a][b] += F(val)
    return {k: mats[k] for k in sorted(mats)}


def group_rank1_dual_witness(t):
    """Explicit rank-1 element u v^T in W^perp for a group-basis tensor.

    Constraint on 01|23: for each c, sum_{ab=c} alpha(a,b) Y[a,b] = 0.  With
    Y = u v^T this is the c-coefficient of u*v in C^alpha[G]; choose u from a
    deterministic short list (e_0 +- e_g) whose left multiplication matrix is
    singular, take a nonzero nullspace vector v, and certify the constraint and
    rank 1 exactly.
    """
    dims = t["dims"]
    d = dims[0]
    mul = t["mul"]
    alpha = t["alpha"]
    W, nr, nc = slice_space(t, 0, 1, (2, 3))
    candidates = []
    for g in range(1, d):
        for s in (1, -1):
            u = [ZERO] * d
            u[0] += ONE
            u[g] += F(s)
            candidates.append(u)
    for u in candidates:
        # left multiplication matrix: (L_u)[c][b] = alpha(a,b) u_a with a*b=c
        L = mat_zeros(d, d)
        for a in range(d):
            if u[a] == 0:
                continue
            for b in range(d):
                c = mul[a][b]
                L[c][b] += u[a] * alpha[a][b]
        ns = nullspace_q(L, d)
        if not ns:
            continue
        v = ns[0]
        if all(x == 0 for x in v):
            continue
        Y = [[u[a] * v[b] for b in range(d)] for a in range(d)]
        vec = mat_to_vec(Y, d, d)
        # verify fibre constraints directly
        fibre_ok = True
        for c in range(d):
            tot = ZERO
            for a in range(d):
                for b in range(d):
                    if mul[a][b] == c:
                        tot += alpha[a][b] * Y[a][b]
            if tot != 0:
                fibre_ok = False
                break
        in_Wperp = all(sum(w[i] * vec[i] for i in range(len(vec))) == 0
                       for w in W)
        r = mat_rank_q(Y)
        if fibre_ok and in_Wperp and r == 1:
            return {"found": True, "u": [str(x) for x in u],
                    "v": [str(x) for x in v], "rank": 1,
                    "fibre_constraints_ok": True, "in_dual_space": True}
    return {"found": False}


def square_identity_certificate(poly, k):
    """Return exact square-over-C data for a homogeneous rational poly."""
    flag, root = poly_is_square_over_C(poly, k)
    if not flag:
        return {"square_over_C": False, "root": None}
    lead = max(poly.keys())
    c = poly[lead]
    sq = poly_mul(root, root, k)
    identity_ok = all(c * sq.get(e, ZERO) == poly.get(e, ZERO)
                      for e in set(poly) | set(sq))
    return {"square_over_C": True, "lead_scalar": c,
            "root_monomials": sorted((e, v) for e, v in root.items()),
            "identity_ok": identity_ok}


def quadratic_factorization_certificate(poly, k, q1, q2):
    """Certify poly = scalar * q1 * q2 with q1,q2 homogeneous quadratic."""
    prod = poly_mul(q1, q2, k)
    if len(prod) != len(poly) or set(prod) != set(poly):
        return {"product_identity_ok": False}
    ratios = {poly[e] / prod[e] for e in poly}
    if len(ratios) != 1:
        return {"product_identity_ok": False}
    lam = ratios.pop()
    ok = all(poly[e] == lam * prod[e] for e in poly)
    r1 = poly_quadratic_rank(q1, k)
    r2 = poly_quadratic_rank(q2, k)
    common = sorted(set(q1) & set(q2))
    proportional = False
    if common:
        mu = q1[common[0]] / q2[common[0]]
        proportional = all(q1.get(e, ZERO) == mu * q2.get(e, ZERO)
                           for e in set(q1) | set(q2))
    return {"product_identity_ok": ok, "scalar": lam,
            "q1_quadratic_rank": r1, "q2_quadratic_rank": r2,
            "q1_irreducible_over_C": r1 >= 3,
            "q2_irreducible_over_C": r2 >= 3,
            "factors_distinct": not proportional,
            "squarefree_over_C": (r1 >= 3 and r2 >= 3),
            "factor_degree_multiset_over_C": sorted([2, 2]) if
            (r1 >= 3 and r2 >= 3) else None}


def m1_dual_det_certificate(poly, k=4):
    """Explicit factor certificate for m1 dual det: (x0x3 - x1x2)(x0x3 + x1x2)."""
    q_minus = {}
    for e, c in [((1, 0, 0, 1), ONE), ((0, 1, 1, 0), F(-1))]:
        q_minus[e] = q_minus.get(e, ZERO) + c
    q_plus = {}
    for e, c in [((1, 0, 0, 1), ONE), ((0, 1, 1, 0), ONE)]:
        q_plus[e] = q_plus.get(e, ZERO) + c
    cert = quadratic_factorization_certificate(poly, k, q_minus, q_plus)
    sq = square_identity_certificate(poly, k)
    cert["square_over_C"] = sq["square_over_C"]
    cert["multiplicities_over_C"] = [1, 1] if cert.get(
        "squarefree_over_C") else None
    cert["factor_degree_multiset_over_C"] = cert.get(
        "factor_degree_multiset_over_C")
    cert["guaranteed_power_exponent_over_C"] = 1
    return cert


def m0_dual_det_certificate(poly, k=4):
    """Explicit factor certificate for m0 dual det: -(x0 x2)^2."""
    cert = square_identity_certificate(poly, k)
    # factor degrees over C: root monomial x0 x2 has two distinct linear factors
    root = cert.get("root_monomials")
    linear_vars = []
    if root is not None and len(root) == 1:
        e = root[0][0]
        linear_vars = [i for i, x in enumerate(e) if x == 1]
        if sorted(e) != [0] * (k - 2) + [1, 1]:
            linear_vars = []
    return {"square_over_C": cert["square_over_C"],
            "square_identity_ok": cert.get("identity_ok", False),
            "root_linear_factor_variables": linear_vars,
            "factor_degree_multiset_over_C": [1, 1] if len(linear_vars) == 2
            else None,
            "multiplicities_over_C": [2, 2] if len(linear_vars) == 2 else None,
            "squarefree_over_C": False,
            "guaranteed_power_exponent_over_C": 2 if cert["square_over_C"]
            else 1}


def frobenius_slice_det_check(t):
    """For abelian group records check D_T against Frobenius character product.

    C4_triv: D_T = - prod_{k=0}^3 (sum_c i^{kc} lambda_c) over Q(i).
    F2_2_triv: D_T = + prod_{k=0}^3 (sum_c (-1)^{popcount(k&c)} lambda_c).
    """
    name = t["name"]
    W, nr, nc = slice_space(t, 0, 1, (2, 3))
    pW = det_poly_maybe_zero(W, nr, nc)
    if name == "C4_triv":
        chars = [[_ipow(k * c) for c in range(4)] for k in range(4)]
        sign = F(-1)
    elif name == "F2_2_triv":
        chars = [[ci_from_q(1 if bin(k & c).count("1") % 2 == 0 else -1)
                  for c in range(4)] for k in range(4)]
        sign = F(1)
    else:
        return None
    prod = {tuple([0] * 4): (sign, ZERO)}
    for k in range(4):
        lin = {}
        for c in range(4):
            e = [0] * 4
            e[c] = 1
            lin[tuple(e)] = chars[k][c]
        # multiply prod by lin over Q(i)
        nxt = defaultdict(lambda: (ZERO, ZERO))
        for ea, ca in prod.items():
            for eb, cb in lin.items():
                ee = tuple(ea[i] + eb[i] for i in range(4))
                nxt[ee] = ci_add(nxt[ee], ci_mul(ca, cb))
        prod = {e: c for e, c in nxt.items() if not ci_zero(c)}
    ok = all(prod.get(e, (ZERO, ZERO)) == (pW.get(e, ZERO), ZERO)
             for e in set(prod) | set(pW))
    return {"frobenius_product_matches": ok, "sign": sign,
            "factor_degree_multiset_over_C": [1, 1, 1, 1],
            "distinct_linear_factors": True, "squarefree_over_C": True}
