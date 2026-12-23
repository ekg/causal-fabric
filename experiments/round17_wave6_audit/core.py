"""Independent exact-arithmetic core for the Round-17 Wave-6 audit lane.

Owned paths: ``experiments/round17_wave6_audit/`` and
``tests/test_round17_wave6_audit.py``.  No sibling-lane imports, no floating
point, no randomness and no wall clock.  Sibling lanes are read as committed
JSON/TSV/manifest/notes data only by ``run_all.py`` (never imported here).

Field arithmetic: Python ``int``, ``fractions.Fraction``, Gaussian rationals
``QI`` (Q(i)) and ``QS`` (Q(sqrt(2), i)), plus exact polynomials in a formal
degeneration parameter over Q(i).  All certificates are finite exact checks.
"""

from __future__ import annotations

from fractions import Fraction
from itertools import combinations, product
from math import gcd
from typing import Any, Dict, List, Sequence, Tuple

F = Fraction


# ---------------------------------------------------------------------------
# Q(i) and Q(sqrt(2), i)
# ---------------------------------------------------------------------------


class QI:
    __slots__ = ("re", "im")

    def __init__(self, re: Any = 0, im: Any = 0):
        self.re = F(re)
        self.im = F(im)

    def __add__(self, o):
        o = o if isinstance(o, QI) else QI(o)
        return QI(self.re + o.re, self.im + o.im)

    def __sub__(self, o):
        o = o if isinstance(o, QI) else QI(o)
        return QI(self.re - o.re, self.im - o.im)

    def __neg__(self):
        return QI(-self.re, -self.im)

    def __mul__(self, o):
        o = o if isinstance(o, QI) else QI(o)
        return QI(self.re * o.re - self.im * o.im,
                  self.re * o.im + self.im * o.re)

    __rmul__ = __mul__

    def conj(self):
        return QI(self.re, -self.im)

    def norm(self) -> Fraction:
        return self.re * self.re + self.im * self.im

    def inv(self):
        n = self.norm()
        if n == 0:
            raise ZeroDivisionError("zero Q(i)")
        return QI(self.re / n, -self.im / n)

    def is_zero(self) -> bool:
        return self.re == 0 and self.im == 0

    def __eq__(self, o):
        o = o if isinstance(o, QI) else QI(o)
        return self.re == o.re and self.im == o.im

    def __repr__(self):
        return "QI(%s,%s)" % (self.re, self.im)

    def tup(self):
        return [str(self.re), str(self.im)]


class QS:
    """a + b*sqrt(2) + c*i + d*i*sqrt(2)."""

    __slots__ = ("a", "b", "c", "d")

    def __init__(self, a: Any = 0, b: Any = 0, c: Any = 0, d: Any = 0):
        self.a = F(a)
        self.b = F(b)
        self.c = F(c)
        self.d = F(d)

    def __add__(self, o):
        o = o if isinstance(o, QS) else QS(o)
        return QS(self.a + o.a, self.b + o.b, self.c + o.c, self.d + o.d)

    def __sub__(self, o):
        o = o if isinstance(o, QS) else QS(o)
        return QS(self.a - o.a, self.b - o.b, self.c - o.c, self.d - o.d)

    def __neg__(self):
        return QS(-self.a, -self.b, -self.c, -self.d)

    def __mul__(self, o):
        o = o if isinstance(o, QS) else QS(o)
        a, b, c, d = self.a, self.b, self.c, self.d
        A, B, C, D = o.a, o.b, o.c, o.d
        r0 = (a * A + 2 * b * B) - (c * C + 2 * d * D)
        r1 = (a * B + b * A) - (c * D + d * C)
        i0 = (a * C + 2 * b * D) + (c * A + 2 * d * B)
        i1 = (a * D + b * C) + (c * B + d * A)
        return QS(r0, r1, i0, i1)

    __rmul__ = __mul__

    def conj(self):
        return QS(self.a, self.b, -self.c, -self.d)

    def is_zero(self) -> bool:
        return self.a == 0 and self.b == 0 and self.c == 0 and self.d == 0

    def norm(self) -> Fraction:
        # (a+b r + c i + d i r)(a+b r - c i - d i r): exact rational
        p = self * self.conj()
        return p.a

    def __eq__(self, o):
        o = o if isinstance(o, QS) else QS(o)
        return (self.a == o.a and self.b == o.b
                and self.c == o.c and self.d == o.d)

    def __repr__(self):
        return "QS(%s,%s,%s,%s)" % (self.a, self.b, self.c, self.d)


def qi_str(x: QI) -> str:
    if x.im == 0:
        return str(x.re)
    re_s = "" if x.re == 0 else str(x.re)
    if x.re != 0:
        sign = "+" if x.im > 0 else "-"
        return "%s%s%si" % (re_s, sign, frac_str(abs(x.im)))
    return "%si" % x.im


def frac_str(x: Fraction) -> str:
    return str(x.numerator) if x.denominator == 1 else "%s/%s" % (
        x.numerator, x.denominator)


# ---------------------------------------------------------------------------
# exact ranks / linear algebra
# ---------------------------------------------------------------------------


def rank_int(M: Sequence[Sequence[int]]) -> int:
    if not M or not M[0]:
        return 0
    A = [[F(x) for x in row] for row in M]
    m, n = len(A), len(A[0])
    r = 0
    for col in range(n):
        piv = None
        for i in range(r, m):
            if A[i][col]:
                piv = i
                break
        if piv is None:
            continue
        A[r], A[piv] = A[piv], A[r]
        invp = 1 / A[r][col]
        rowr = A[r]
        for j in range(col, n):
            rowr[j] *= invp
        for i in range(m):
            if i != r and A[i][col]:
                fac = A[i][col]
                rowi = A[i]
                for j in range(col, n):
                    rowi[j] -= fac * rowr[j]
        r += 1
        if r == m:
            break
    return r


def rank_qi(M: Sequence[Sequence[QI]]) -> int:
    if not M or not M[0]:
        return 0
    A = [[QI(x.re, x.im) for x in row] for row in M]
    m, n = len(A), len(A[0])
    r = 0
    for col in range(n):
        piv = None
        for i in range(r, m):
            if not A[i][col].is_zero():
                piv = i
                break
        if piv is None:
            continue
        A[r], A[piv] = A[piv], A[r]
        invp = A[r][col].inv()
        for j in range(col, n):
            A[r][j] = A[r][j] * invp
        for i in range(m):
            if i != r and not A[i][col].is_zero():
                fac = A[i][col]
                for j in range(col, n):
                    A[i][j] = A[i][j] - fac * A[r][j]
        r += 1
        if r == m:
            break
    return r


def qs_matmul(A, B):
    n, m, p = len(A), len(B), len(B[0])
    C = [[QS(0) for _ in range(p)] for _ in range(n)]
    for i in range(n):
        for t in range(m):
            a = A[i][t]
            if not a.is_zero():
                for j in range(p):
                    C[i][j] = C[i][j] + a * B[t][j]
    return C


def qs_dagger(A):
    return [[A[j][i].conj() for j in range(len(A))] for i in range(len(A[0]))]


def qs_is_unitary(U) -> bool:
    n = len(U)
    P = qs_matmul(qs_dagger(U), U)
    return all(P[i][j] == QS(1 if i == j else 0)
               for i in range(n) for j in range(n))


# ---------------------------------------------------------------------------
# tensor helpers
# ---------------------------------------------------------------------------


def tensor_zero(val):
    return QI(0) if isinstance(val, QI) else (QS(0) if isinstance(val, QS) else 0)


def tensor_add_val(a, b):
    return a + b


def flatten(T: Dict[Tuple[int, ...], Any], dims: Sequence[int], mask: int):
    k = len(dims)
    left = [i for i in range(k) if (mask >> i) & 1]
    right = [i for i in range(k) if not ((mask >> i) & 1)]
    nr = 1
    for i in left:
        nr *= dims[i]
    nc = 1
    for i in right:
        nc *= dims[i]
    proto = tensor_zero(next(iter(T.values())))
    M = [[proto for _ in range(nc)] for _ in range(nr)]

    def idx_of(coord, parties):
        v = 0
        for p in parties:
            v = v * dims[p] + coord[p]
        return v

    for coord, val in T.items():
        r = idx_of(coord, left)
        c = idx_of(coord, right)
        M[r][c] = M[r][c] + val
    return M, nr, nc


def rank_tensor_flattening(T, dims, mask) -> int:
    M, _, _ = flatten(T, dims, mask)
    if not M or not M[0]:
        return 0
    first = next(iter(T.values()))
    if isinstance(first, QI):
        return rank_qi(M)
    if isinstance(first, QS):
        raise ValueError("rank over QS not implemented")
    return rank_int([[int(x) for x in row] for row in M])


def canonical_masks(k: int) -> List[int]:
    full = (1 << k) - 1
    return [m for m in range(1, full) if m & 1]


def cut_profile(T, dims) -> List[int]:
    return [rank_tensor_flattening(T, dims, m)
            for m in canonical_masks(len(dims))]


def party_mask(k: int, i: int) -> int:
    full = (1 << k) - 1
    m = 1 << i
    return m if (m & 1) else (full ^ m)


def is_balanced(T, dims) -> bool:
    for i in range(len(dims)):
        m = party_mask(len(dims), i)
        if rank_tensor_flattening(T, dims, m) != dims[i]:
            return False
        if not is_flat_int(T, dims, m):
            return False
    return True


def gram_generic(M):
    n = len(M)
    m = len(M[0])
    first = M[0][0]
    if isinstance(first, QI):
        G = [[QI(0) for _ in range(n)] for _ in range(n)]
        for i in range(n):
            for j in range(n):
                s = QI(0)
                for c in range(m):
                    s = s + M[i][c] * M[j][c].conj()
                G[i][j] = s
        return G
    G = [[0] * n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            s = 0
            for c in range(m):
                s += M[i][c] * M[j][c]
            G[i][j] = s
    return G


def is_flat_int(T, dims, mask):
    M, nr, nc = flatten(T, dims, mask)
    G = gram_generic(M)
    r = rank_tensor_flattening(T, dims, mask)
    first = M[0][0]
    if isinstance(first, QI):
        tr = QI(0)
        for i in range(nr):
            tr = tr + G[i][i]
        G2 = [[QI(0) for _ in range(nr)] for _ in range(nr)]
        for i in range(nr):
            for j in range(nr):
                s = QI(0)
                for t in range(nr):
                    s = s + G[i][t] * G[t][j]
                G2[i][j] = s
        return all(r * G2[i][j] == tr * G[i][j]
                   for i in range(nr) for j in range(nr))
    tr = sum(G[i][i] for i in range(nr))
    G2 = [[sum(G[i][t] * G[t][j] for t in range(nr)) for j in range(nr)]
          for i in range(nr)]
    return all(r * G2[i][j] == tr * G[i][j] for i in range(nr)
               for j in range(nr))


def box_certificate(T, dims, sets) -> Dict[str, Any]:
    k = len(dims)
    r = len(sets[0])
    shape_ok = all(len(s) == r for s in sets) and all(
        0 <= x < dims[i] for i, s in enumerate(sets) for x in s)
    set_sets = [set(s) for s in sets]
    inside = {coord: val for coord, val in T.items()
              if all(coord[i] in set_sets[i] for i in range(k))}
    proj_ok = all(len(set(coord[i] for coord in inside)) == r
                  for i in range(k))
    nonzero = all((not v.is_zero()) if hasattr(v, "is_zero") else (v != 0)
                  for v in inside.values())
    transmitted = shape_ok and len(inside) == r and proj_ok and nonzero
    return {
        "r": r,
        "shape_ok": shape_ok,
        "inside_count": len(inside),
        "inside": [(list(coord), qi_str(val) if isinstance(val, QI) else val)
                   for coord, val in sorted(inside.items())],
        "projections_size": [len(set(coord[i] for coord in inside))
                             for i in range(k)],
        "all_nonzero": nonzero,
        "certified": bool(transmitted),
    }


def max_monomial_box_n1(T, dims) -> Dict[str, Any]:
    k = len(dims)
    for r in range(min(dims), 1, -1):
        choices = [list(combinations(range(d), r)) for d in dims]
        for choice in product(*choices):
            cert = box_certificate(T, dims, [list(s) for s in choice])
            if cert["certified"]:
                return {"max_r": r,
                        "witness_subsets": [list(s) for s in choice],
                        "witness_inside": cert["inside"]}
    return {"max_r": 1, "witness_subsets": None, "witness_inside": None}


# ---------------------------------------------------------------------------
# polynomial arithmetic in eps over QI (for rectangle degeneration)
# ---------------------------------------------------------------------------

Poly = List[QI]


def p_trim(p: Poly) -> Poly:
    q = list(p)
    while q and q[-1].is_zero():
        q.pop()
    return q


def p_add(p: Poly, q: Poly) -> Poly:
    n = max(len(p), len(q))
    return p_trim([(p[i] if i < len(p) else QI(0))
                   + (q[i] if i < len(q) else QI(0)) for i in range(n)])


def p_mul(p: Poly, q: Poly) -> Poly:
    if not p or not q:
        return []
    out = [QI(0)] * (len(p) + len(q) - 1)
    for i, a in enumerate(p):
        if a.is_zero():
            continue
        for j, b in enumerate(q):
            if not b.is_zero():
                out[i + j] = out[i + j] + a * b
    return p_trim(out)


def p_const(c: QI) -> Poly:
    return [] if c.is_zero() else [c]


def p_scale_vec(M, vec):
    out = []
    for i in range(len(M)):
        s: Poly = []
        for j in range(len(vec)):
            s = p_add(s, p_mul(M[i][j], vec[j]))
        out.append(s)
    return out


# ---------------------------------------------------------------------------
# endpoints catalogue constructors
# ---------------------------------------------------------------------------


def k4_tensor():
    T = {}
    for i, j, k, l in product((0, 1), repeat=4):
        key = (2 * i + j, 2 * j + k, 2 * k + l, 2 * l + i)
        T[key] = T.get(key, 0) + 1
    return T, (4, 4, 4, 4)


def w4_tensor():
    T = {}
    for i in range(4):
        c = [0, 0, 0, 0]
        c[i] = 1
        T[tuple(c)] = 1
    return T, (2, 2, 2, 2)


def gf4_add(a, b):
    return a ^ b


def gf4_mul(a, b):
    a0, a1 = a & 1, (a >> 1) & 1
    b0, b1 = b & 1, (b >> 1) & 1
    c0 = a0 * b0
    c1 = a0 * b1 + a1 * b0
    c2 = a1 * b1
    return ((c0 + c2) % 2) | (((c1 + c2) % 2) << 1)


def oa_tensor(sign_minus=False):
    T = {}
    for i in range(4):
        for j in range(4):
            k = gf4_add(i, j)
            l = gf4_add(i, gf4_mul(2, j))
            v = -1 if (sign_minus and (i, j, k, l) == (0, 0, 0, 0)) else 1
            T[(i, j, k, l)] = T.get((i, j, k, l), 0) + v
    return T, (4, 4, 4, 4)


def twisted_tensor(kind="trivial"):
    T = {}
    for a in range(4):
        for b in range(4):
            s = 1
            if kind == "pauli":
                if (((a >> 1) & 1) & (b & 1)):
                    s = -1
            key = (a, b, a ^ b, a ^ b)
            T[key] = T.get(key, 0) + s
    return T, (4, 4, 4, 4)


def rect_tensor(conjugate=False):
    c = QI(1, -1 if conjugate else 1)
    one = QI(1)
    T = {
        (0, 0, 0, 0): c,
        (0, 0, 1, 1): one,
        (1, 1, 0, 0): one,
        (1, 1, 1, 1): c,
    }
    return T, (2, 2, 2, 2)


def t1_family(m):
    dims = tuple([4 * (1 << m), 4, 4] + [2] * m)
    T = {}
    for i, j, k in product((0, 1), repeat=3):
        for q in range(1 << m):
            key = [(2 * i + j) * (1 << m) + q, 2 * j + k, 2 * k + i]
            key += [(q >> (m - 1 - r)) & 1 for r in range(m)]
            key = tuple(key)
            T[key] = T.get(key, 0) + 1
    return T, dims


def t2_family(m):
    dims = tuple([4 * (1 << m), 4, 4] + [2] * m)
    T = {}
    for i in range(4):
        for q in range(1 << m):
            key = [i * (1 << m) + q, i, i]
            key += [(q >> (m - 1 - r)) & 1 for r in range(m)]
            key = tuple(key)
            T[key] = T.get(key, 0) + 1
    return T, dims


def group_d4():
    def mul_one(x, y):
        r1, s1 = x % 4, x // 4
        r2, s2 = y % 4, y // 4
        r = (r1 + (r2 if s1 == 0 else -r2)) % 4
        s = s1 ^ s2
        return s * 4 + r

    mul = [[mul_one(i, j) for j in range(8)] for i in range(8)]
    inv = [0] * 8
    for i in range(8):
        for j in range(8):
            if mul[i][j] == 0 and mul[j][i] == 0:
                inv[i] = j
    return mul, inv


def group_q8():
    table = {(0, u): (0, u) for u in range(4)}
    for u in range(4):
        table[(u, 0)] = (0, u)
    table.update({
        (1, 1): (1, 0), (2, 2): (1, 0), (3, 3): (1, 0),
        (1, 2): (0, 3), (2, 1): (1, 3),
        (2, 3): (0, 1), (3, 2): (1, 1),
        (3, 1): (0, 2), (1, 3): (1, 2),
    })

    def mul_one(x, y):
        sx = 1 if x // 4 == 0 else -1
        ux = x % 4
        sy = 1 if y // 4 == 0 else -1
        uy = y % 4
        sgn, u = table[(ux, uy)]
        s = sx * sy * (1 if sgn == 0 else -1)
        return (0 if s == 1 else 1) * 4 + u

    mul = [[mul_one(i, j) for j in range(8)] for i in range(8)]
    inv = [0] * 8
    for i in range(8):
        for j in range(8):
            if mul[i][j] == 0 and mul[j][i] == 0:
                inv[i] = j
    return mul, inv


def group_tensor(mul, inv):
    T = {}
    for a in range(8):
        for b in range(8):
            for c in range(8):
                d = inv[mul[mul[a][b]][c]]
                T[(a, b, c, d)] = 1
    return T, (8, 8, 8, 8)


def group_axioms(mul, inv):
    ident = None
    for i in range(8):
        if all(mul[i][j] == j and mul[j][i] == j for j in range(8)):
            ident = i
            break
    assoc = all(mul[mul[a][b]][c] == mul[a][mul[b][c]]
                for a in range(8) for b in range(8) for c in range(8))
    inv_ok = all(mul[i][inv[i]] == ident and mul[inv[i]][i] == ident
                 for i in range(8))
    return bool(ident is not None and assoc and inv_ok)


def _mat2_mul(A, B):
    return [[A[0][0] * B[0][0] + A[0][1] * B[1][0],
             A[0][0] * B[0][1] + A[0][1] * B[1][1]],
            [A[1][0] * B[0][0] + A[1][1] * B[1][0],
             A[1][0] * B[0][1] + A[1][1] * B[1][1]]]


def irrep_data(group: str):
    """One-dimensional characters and a 2-dimensional representation over QI."""
    mul, inv = group_d4() if group == "D4" else group_q8()
    if group == "D4":
        chars = []
        for er in (1, -1):
            for es in (1, -1):
                row = []
                for g in range(8):
                    rr = (g % 4) % 2
                    ss = (g // 4) % 2
                    row.append((er ** rr) * (es ** ss))
                chars.append(row)
        rho_r = [[QI(0), QI(-1)], [QI(1), QI(0)]]
        rho_s = [[QI(1), QI(0)], [QI(0), QI(-1)]]
        gens = {1: rho_r, 4: rho_s}
    else:
        chars = []
        for ea in (1, -1):
            for eb in (1, -1):
                row = []
                for g in range(8):
                    u = g % 4
                    a = 1 if u in (1, 3) else 0
                    b = 1 if u in (2, 3) else 0
                    row.append((ea ** a) * (eb ** b))
                chars.append(row)
        rho_i = [[QI(0), QI(-1)], [QI(1), QI(0)]]
        rho_j = [[QI(0), QI(0, 1)], [QI(0, 1), QI(0)]]
        gens = {1: rho_i, 2: rho_j}
    # build matrices for all group elements from generators using group table
    rep = {0: [[QI(1), QI(0)], [QI(0), QI(1)]]}
    changed = True
    while changed:
        changed = False
        for g in list(rep.keys()):
            for h in gens:
                prod = _mat2_mul(rep[g], gens[h])
                if h not in rep:
                    rep[h] = gens[h]
                    changed = True
                m = mul[g][h]
                if m not in rep:
                    rep[m] = prod
                    changed = True
    # verify homomorphism and completeness
    hom = True
    for g in range(8):
        for h in range(8):
            if g in rep and h in rep:
                if _mat2_mul(rep[g], rep[h]) != rep[mul[g][h]]:
                    hom = False
    complete = len(rep) == 8
    rho = [rep.get(g) for g in range(8)]
    return {
        "group": group,
        "mul": mul,
        "inv": inv,
        "chars": chars,
        "rho": rho,
        "homomorphism_ok": bool(hom and complete),
    }


def group_certificates(group: str):
    data = irrep_data(group)
    mul, inv = data["mul"], data["inv"]
    chars = data["chars"]
    rho = data["rho"]
    n = 8
    # group axioms
    ax_ok = group_axioms(mul, inv)
    # character orthonormality
    ortho = True
    for i in range(4):
        for j in range(4):
            s = sum(chars[i][g] * chars[j][g] for g in range(n))
            if s != (n if i == j else 0):
                ortho = False
    # regular character decomposition sum_rho d_rho chi_rho(g) = n delta
    reg_ok = True
    traces = []
    for g in range(n):
        tr = rho[g][0][0] + rho[g][1][1]
        traces.append(tr)
        s = QI(sum(chars[i][g] for i in range(4)))
        s = s + QI(2) * tr
        if s != QI(n if g == 0 else 0):
            reg_ok = False
    # 2-dim irrep norm (1/8) sum |chi2|^2 = 1 and span rank 4
    inner = QI(0)
    for g in range(n):
        inner = inner + traces[g] * traces[g].conj()
    irrep_ok = (inner == QI(n))
    vecs = [[rho[g][0][0], rho[g][0][1], rho[g][1][0], rho[g][1][1]]
            for g in range(n)]
    mat4 = [[vecs[g][i] for g in range(n)] for i in range(4)]
    span_rank = rank_qi(mat4)
    # trace identity: sum_rho d_rho chi_rho(abcd) = 8 * [abcd = e]
    trace_identity = True
    for a, b, c, d in product(range(n), repeat=4):
        m1 = mul[mul[a][b]][c]
        prod_el = mul[m1][d]
        lhs = QI(sum(chars[i][prod_el] for i in range(4)))
        # Tr(rho(a)rho(b)rho(c)rho(d)) = chi(abcd)
        lhs = lhs + QI(2) * traces[prod_el]
        want = QI(n if prod_el == 0 else 0)
        if lhs != want:
            trace_identity = False
            break
    # algebra isomorphism from group algebra to direct sum of End(V_rho)
    # verified through homomorphism + dimension count + irreducibility span
    return {
        "group": group,
        "group_axioms_ok": bool(ax_ok),
        "one_dim_chars_orthonormal": bool(ortho),
        "regular_character_decomposition": bool(reg_ok),
        "two_dim_irrep_norm": qi_str(inner),
        "two_dim_irrep_orthonormal": bool(irrep_ok),
        "two_dim_irrep_span_rank": span_rank,
        "homomorphism_ok": bool(data["homomorphism_ok"]),
        "dimension_count": 4 * 1 * 1 + 2 * 2,
        "trace_identity_all_4096_tuples": bool(trace_identity),
        "ok": bool(ax_ok and ortho and reg_ok and irrep_ok and span_rank == 4
                   and data["homomorphism_ok"] and trace_identity),
    }


def fourier_unitary(group: str) -> Dict[str, Any]:
    data = irrep_data(group)
    chars, rho = data["chars"], data["rho"]
    # Q(sqrt(2))/4 for 1-dim rows, 1/2 for 2-dim rows
    c1 = QS(0, F(1, 4), 0, 0)
    rows = []
    for i in range(4):
        rows.append([QS(chars[i][g], 0, 0, 0) * c1 for g in range(8)])
    for a in (0, 1):
        for b in (0, 1):
            row = []
            for g in range(8):
                x = rho[g][a][b] * QI(F(1, 2), 0)
                row.append(QS(x.re, 0, x.im, 0))
            rows.append(row)
    return {
        "group": group,
        "F": rows,
        "unitary": qs_is_unitary(rows),
    }


def fourier_u_d4_to_q8():
    FD = fourier_unitary("D4")
    FQ = fourier_unitary("Q8")
    U = qs_matmul(qs_dagger(FQ["F"]), FD["F"])
    return {
        "FD_unitary": FD["unitary"],
        "FQ_unitary": FQ["unitary"],
        "U_unitary": qs_is_unitary(U),
        "U": U,
    }


# ---------------------------------------------------------------------------
# endpoint recomputations
# ---------------------------------------------------------------------------


def endpoint_recompute() -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    k4, d4dims = k4_tensor()
    k4_prof = cut_profile(k4, d4dims)
    out["K4"] = {
        "support": len(k4),
        "dims": list(d4dims),
        "profile": k4_prof,
        "max_cut_rank": max(k4_prof),
        "min_cut_rank": min(k4_prof),
        "R_tilde_squeeze_ok": len(k4) == max(k4_prof) == 16,
        "box2_notes_subsets": box_certificate(
            k4, d4dims, [[0, 1], [0, 3], [0, 3], [0, 2]]),
        "box2_diag_subsets": box_certificate(
            k4, d4dims, [[0, 3], [0, 3], [0, 3], [0, 3]]),
    }
    oa_plus, odims = oa_tensor(False)
    oa_minus, _ = oa_tensor(True)
    oa_sets = [[0, 1, 2], [0, 1, 2], [1, 2, 3], [0, 1, 3]]
    out["OA"] = {
        "dims": list(odims),
        "support_plus": len(oa_plus),
        "support_minus": len(oa_minus),
        "profile_plus": cut_profile(oa_plus, odims),
        "profile_minus": cut_profile(oa_minus, odims),
        "box3_plus": box_certificate(oa_plus, odims, oa_sets),
        "box3_minus": box_certificate(oa_minus, odims, oa_sets),
        "cut2_2_mask3_rank": rank_tensor_flattening(oa_plus, odims, 3),
        "unit4_mask3_rank": rank_tensor_flattening(
            {tuple([j] * 4): 1 for j in range(4)}, (4, 4, 4, 4), 3),
    }
    t_triv, tdims = twisted_tensor("trivial")
    t_pauli, _ = twisted_tensor("pauli")
    tw_sets = [[0, 1], [0, 2], [0, 3], [0, 3]]
    out["twisted"] = {
        "dims": list(tdims),
        "support_trivial": len(t_triv),
        "support_pauli": len(t_pauli),
        "profile_trivial": cut_profile(t_triv, tdims),
        "profile_pauli": cut_profile(t_pauli, tdims),
        "box2_trivial": box_certificate(t_triv, tdims, tw_sets),
        "box2_pauli": box_certificate(t_pauli, tdims, tw_sets),
        "cut2_2_mask5_rank": rank_tensor_flattening(t_triv, tdims, 5),
    }
    trect, rdims = rect_tensor(False)
    trectc, _ = rect_tensor(True)
    out["rect"] = {
        "dims": list(rdims),
        "support": len(trect),
        "profile": cut_profile(trect, rdims),
        "profile_conj": cut_profile(trectc, rdims),
        "max_cut_rank": max(cut_profile(trect, rdims)),
        "min_cut_rank": min(cut_profile(trect, rdims)),
        "balanced": is_balanced(trect, rdims),
        "singleton_cut_ranks": [
            rank_tensor_flattening(trect, rdims, party_mask(4, i))
            for i in range(4)],
        "first_four_profile_ranks_bug": cut_profile(trect, rdims)[:4],
    }
    # unit <2>_4 profile and balanced check
    u2 = {tuple([j] * 4): 1 for j in range(2)}
    out["unit2"] = {
        "profile": cut_profile(u2, (2, 2, 2, 2)),
        "balanced": is_balanced(u2, (2, 2, 2, 2)),
    }
    # W4 and algebraic bracket
    w4, wdims = w4_tensor()
    out["W4"] = {
        "profile": cut_profile(w4, wdims),
        "singleton_masks_flat": [is_flat_int(w4, wdims, m)
                                 for m in [1, 7, 11, 13]],
        "non_singleton_masks_flat": [is_flat_int(w4, wdims, m)
                                     for m in [3, 5, 9]],
        "balanced": is_balanced(w4, wdims),
    }
    low_ok = 7 ** 4 * 27 < 256 * 256
    high_ok = 9 ** 4 * 27 > 5 ** 4 * 256
    out["bracket"] = {
        "lower_certificate": "%d < %d" % (7 ** 4 * 27, 256 * 256),
        "upper_certificate": "%d > %d" % (9 ** 4 * 27, 5 ** 4 * 256),
        "bracket_ok": bool(low_ok and high_ok),
    }
    # n=1 monomial maxima catalogue
    n1 = {}
    for name, (T, dims) in [
        ("T_trivial", (t_triv, tdims)),
        ("T_pauli", (t_pauli, tdims)),
        ("OA_plus", (oa_plus, odims)),
        ("OA_minus", (oa_minus, odims)),
        ("K_4_trace4", (k4, d4dims)),
        ("T_rect", (trect, rdims)),
    ]:
        n1[name] = max_monomial_box_n1(T, dims)
    out["monomial_n1"] = n1
    # T1/T2 family profiles used by the spectral lane declared-pair table
    fam = {}
    for m in (1, 2):
        for name, fn in (("T1", t1_family), ("T2", t2_family)):
            T, dims = fn(m)
            fam["%s_m%d" % (name, m)] = {
                "dims": list(dims),
                "support": len(T),
                "profile": cut_profile(T, dims),
            }
    out["families"] = fam
    # groups D4/Q8: profiles, support, character data, Fourier unitary
    groups = {}
    for gname, gfn in (("D4", group_d4), ("Q8", group_q8)):
        mul, inv = gfn()
        T, dims = group_tensor(mul, inv)
        prof = cut_profile(T, dims)
        groups[gname] = {
            "support": len(T),
            "profile": prof,
            "flat_mask5": is_flat_int(T, dims, 5),
            "certificates": group_certificates(gname),
        }
    uinfo = fourier_u_d4_to_q8()
    groups["fourier_d4_to_q8"] = {
        "FD_unitary": uinfo["FD_unitary"],
        "FQ_unitary": uinfo["FQ_unitary"],
        "U_unitary": uinfo["U_unitary"],
    }
    out["groups"] = groups
    return out


def endpoint_packing_counterexample() -> Dict[str, Any]:
    """Exact refutation of r <= 2^n for monomial box restrictions at n=2."""

    def code_power(n, pauli=False):
        T: Dict[Tuple[int, int, int, int], int] = {}
        N = 1 << (2 * n)
        for x in range(N):
            for y in range(N):
                s = 1
                if pauli:
                    for t in range(n):
                        a = (x >> (2 * t)) & 3
                        b = (y >> (2 * t)) & 3
                        if ((a >> 1) & 1) & (b & 1):
                            s = -s
                T[(x, y, x ^ y, x ^ y)] = s
        return T, N

    n = 2
    X = [0, 1, 2, 4, 8]
    Y = [0, 6, 9, 14, 13]
    W = [0, 7, 11, 10, 5]
    sets = [X, Y, W, W]
    res = {"n": n, "group": "F_2^{2n} = F_2^4", "subsets": sets}
    for kind, pauli in (("T_trivial", False), ("T_pauli", True)):
        T, N = code_power(n, pauli)
        cert = box_certificate(T, (N, N, N, N), sets)
        res[kind] = {
            "support": len(T),
            "inside_count": cert["inside_count"],
            "projections_size": cert["projections_size"],
            "inside": cert["inside"],
            "certified_5_restriction": cert["certified"],
            "certified": bool(cert["certified"] and cert["inside_count"] == 5
                              and cert["projections_size"] == [5, 5, 5, 5]),
        }
    res["r"] = 5
    res["bound_claimed"] = 4
    res["r_squared"] = 25
    res["group_order"] = 16
    res["refutes_r_le_2_pow_n_and_r_squared_le_4_pow_n"] = bool(
        res["T_trivial"]["certified"] and res["T_pauli"]["certified"]
        and res["r"] > 2 ** n and res["r_squared"] > 4 ** n)
    res["improved_lower_bound"] = (
        "Q~(T)^2 = Q~(T^{x2}) >= Q(T^{x2}) >= 5, i.e. Q~(T) >= sqrt(5) > 2")
    res["audit_improved_lower_bound_squared"] = 5
    res["audit_improved_lower_bound_gt_2_squared"] = 5 > 4
    return res


def rect_degeneration_recompute() -> Dict[str, Any]:
    one = QI(1)
    z = QI(0)
    eps = [z, one]
    # A1=A2=A3=M=[[1,1],[0,eps]], A4=[[1,-1],[0,-eps]]
    M = [[[one], [one]], [[], eps]]
    neg = QI(-1)
    A4 = [[[one], [neg]], [[], p_mul(eps, [neg])]]
    out = {}
    for conj in (False, True):
        c = QI(1, -1 if conj else 1)
        T = {
            (0, 0, 0, 0): c,
            (0, 0, 1, 1): one,
            (1, 1, 0, 0): one,
            (1, 1, 1, 1): c,
        }
        mats = [M, M, M, A4]
        poly_tensor: Dict[Tuple[int, int, int, int], Poly] = {}
        for (a1, a2, a3, a4), coeff in T.items():
            images = []
            for i, ai in enumerate((a1, a2, a3, a4)):
                basis = [[one], []] if ai == 0 else [[], [one]]
                images.append(p_scale_vec(mats[i], basis))
            for i1 in range(2):
                for i2 in range(2):
                    for i3 in range(2):
                        for i4 in range(2):
                            term = p_const(coeff)
                            term = p_mul(term, images[0][i1])
                            term = p_mul(term, images[1][i2])
                            term = p_mul(term, images[2][i3])
                            term = p_mul(term, images[3][i4])
                            key = (i1, i2, i3, i4)
                            poly_tensor[key] = p_add(
                                poly_tensor.get(key, []), term)

        def coeff_tensor(deg):
            d = {}
            for key, p in poly_tensor.items():
                if deg < len(p) and not p[deg].is_zero():
                    d[key] = p[deg]
            return d

        T0 = coeff_tensor(0)
        T1 = coeff_tensor(1)
        expected_keys = [(1, 0, 0, 0), (0, 1, 0, 0),
                         (0, 0, 1, 0), (0, 0, 0, 1)]
        support_ok = sorted(T1.keys()) == sorted(expected_keys)
        scaling = {}
        scale_ok = support_ok
        if support_ok:
            for key, val in T1.items():
                l = [i for i in range(4) if key[i] == 1][0]
                scaling[l] = val.inv()
            # verify scaled coefficient = 1 for all four W4 terms
            scaled_ok = all(
                (T1[key] * scaling[[i for i in range(4) if key[i] == 1][0]])
                == QI(1) for key in expected_keys)
            scale_ok = bool(scale_ok and scaled_ok)
        out["T_rect" if not conj else "T_rect_conj"] = {
            "T0_empty": len(T0) == 0,
            "T1_support": [list(k) for k in sorted(T1.keys())],
            "T1_coefficients": {
                str(list(k)): qi_str(v) for k, v in sorted(T1.items())},
            "diagonal_scaling": {str(l): qi_str(v)
                                 for l, v in sorted(scaling.items())},
            "locally_equivalent_to_W4": bool(scale_ok),
        }
    out["both_ok"] = bool(out["T_rect"]["locally_equivalent_to_W4"]
                          and out["T_rect_conj"]["locally_equivalent_to_W4"]
                          and out["T_rect"]["T0_empty"]
                          and out["T_rect_conj"]["T0_empty"])
    return out


# ---------------------------------------------------------------------------
# spectral_status recomputations
# ---------------------------------------------------------------------------


def rational_eigenvalues(G):
    """All eigenvalues when rational; exact Fraction charpoly + rational roots."""
    n = len(G)
    if n == 0:
        return []
    M = [[F(G[i][j]) for j in range(n)] for i in range(n)]
    # Faddeev-LeVerrier: det(xI-M)=sum c_j x^j
    coeffs = [F(0)] * (n + 1)
    coeffs[n] = F(1)
    B = [[F(0)] * n for _ in range(n)]
    for k in range(1, n + 1):
        AB = [[F(0)] * n for _ in range(n)]
        for i in range(n):
            for t in range(n):
                a = M[i][t]
                if a:
                    for j in range(n):
                        if B[t][j]:
                            AB[i][j] += a * B[t][j]
        ck1 = coeffs[n - k + 1]
        Bk = [[AB[i][j] + (ck1 if i == j else F(0)) for j in range(n)]
              for i in range(n)]
        tr = sum(M[i][j] * Bk[j][i] for i in range(n) for j in range(n))
        coeffs[n - k] = -tr / k
        B = Bk
    # clear denominators
    L = 1
    for c in coeffs:
        L = L * c.denominator // gcd(L, c.denominator)
    ints = [int(c * L) for c in coeffs]
    roots = []
    while ints and ints[0] == 0:
        roots.append(F(0))
        ints = ints[1:]
    if ints:
        def evalp(p, x):
            v = F(0)
            for c in reversed(p):
                v = v * x + c
            return v

        def divp(p, x):
            q = []
            acc = F(0)
            for c in reversed(p):
                acc = acc * x + c
                q.append(acc)
            q = list(reversed(q))[1:]
            Lq = 1
            for c in q:
                Lq = Lq * c.denominator // gcd(Lq, c.denominator)
            return [int(c * Lq) for c in q]

        def divisors(v):
            v = abs(v)
            ds = []
            i = 1
            while i * i <= v:
                if v % i == 0:
                    ds.append(i)
                    if i != v // i:
                        ds.append(v // i)
                i += 1
            return sorted(ds)

        while len(ints) > 1:
            a0, an = ints[0], ints[-1]
            found = None
            for p in divisors(a0):
                for q in divisors(an):
                    for s in (1, -1):
                        x = F(s * p, q)
                        if evalp(ints, x) == 0:
                            found = x
                            break
                    if found is not None:
                        break
                if found is not None:
                    break
            if found is None:
                raise ValueError("characteristic polynomial does not split")
            roots.append(found)
            ints = divp(ints, found)
            while ints and ints[0] == 0:
                roots.append(F(0))
                ints = ints[1:]
    if len(roots) != n:
        raise ValueError("not all eigenvalues rational")
    return sorted(roots, reverse=True)


def rho_probs(T, dims, mask):
    M, nr, _ = flatten(T, dims, mask)
    G = [[int(x) for x in row] for row in gram_generic(M)]
    tr = sum(G[i][i] for i in range(nr))
    eigs = rational_eigenvalues(G)
    return [e / tr for e in eigs if e != 0]


def two_to_entropy_power(probs):
    L = 1
    for p in probs:
        L = L * p.denominator // gcd(L, p.denominator)
    a = [int(p * L) for p in probs]
    num = L ** L
    den = 1
    for x in a:
        if x > 0:
            den *= x ** x
    g = gcd(num, den)
    return num // g, den // g, L


def entropy_cmp(probs, q: Fraction) -> int:
    num, den, L = two_to_entropy_power(probs)
    u, v = q.numerator, q.denominator
    lhs = num ** v
    rhs = (den ** v) * (2 ** (u * L))
    return -1 if lhs < rhs else (1 if lhs > rhs else 0)


def s_p_integer():
    T = {(0, 0, 0, 0): 1, (1, 1, 1, 1): 1,
         (0, 1, 0, 1): 2, (1, 0, 1, 0): 2}
    return T, (2, 2, 2, 2)


def q_int_tensor():
    T = {(0, 0, 0, 0): 4, (1, 1, 1, 1): 4,
         (0, 1, 0, 1): 3, (1, 0, 1, 0): 3,
         (0, 1, 1, 0): 1, (1, 0, 0, 1): 1}
    return T, (2, 2, 2, 2)


def unit_tensor(r, k):
    return {tuple([j] * k): 1 for j in range(r)}, tuple([r] * k)


def tx():
    return {(0, 0, 0): 1, (0, 1, 1): 1}, (2, 2, 2)


def ty():
    return {(0, 0, 0): 1, (1, 0, 1): 1}, (2, 2, 2)


def tz():
    return {(0, 0, 0): 1, (1, 1, 0): 1}, (2, 2, 2)


def w3():
    return {(0, 0, 1): 1, (0, 1, 0): 1, (1, 0, 0): 1}, (2, 2, 2)


def profile_322():
    T = {(0, 0, 0): 1, (1, 1, 1): 1}
    for a in (0, 1):
        for b in (0, 1):
            T[(2, a, b)] = 1
    return T, (3, 2, 2)


def profile_223():
    T, dims = profile_322()
    return {(c, b, a): v for (a, b, c), v in T.items()}, (2, 2, 3)


def a1_flat():
    return {(0, j, j): 1 for j in range(4)}, (2, 4, 4)


def a2_flat():
    return {(j, j, 0): 1 for j in range(4)}, (4, 4, 2)


def direct_sum(A, B):
    TA, da = A
    TB, db = B
    dims = tuple(da[i] + db[i] for i in range(len(da)))
    T = dict(TA)
    for coord, val in TB.items():
        key = tuple(coord[i] + da[i] for i in range(len(da)))
        T[key] = T.get(key, 0) + val
    return T, dims


def kron_tensor(A, B):
    TA, da = A
    TB, db = B
    dims = tuple(da[i] * db[i] for i in range(len(da)))
    T = {}
    for ia, va in TA.items():
        for ib, vb in TB.items():
            key = tuple(ia[i] * db[i] + ib[i] for i in range(len(dims)))
            T[key] = T.get(key, 0) + va * vb
    T = {k: v for k, v in T.items() if v}
    return T, dims


def apply_int_map(T, dims, maps):
    out = {}
    for coord, val in T.items():
        partial = [((), 1)]
        for leg in range(len(dims)):
            A = maps[leg]
            col = coord[leg]
            nxt = []
            for prefix, coeff in partial:
                for r in range(len(A)):
                    a = A[r][col]
                    if a:
                        nxt.append((prefix + (r,), coeff * a))
            partial = nxt
        for out_idx, coeff in partial:
            out[out_idx] = out.get(out_idx, 0) + val * coeff
    out = {k: v for k, v in out.items() if v}
    return out


def entrywise_square(M):
    return [[x * x for x in row] for row in M]


def kron_int(A, B):
    ra, ca = len(A), len(A[0])
    rb, cb = len(B), len(B[0])
    out = [[0] * (ca * cb) for _ in range(ra * rb)]
    for i in range(ra):
        for k in range(rb):
            row = out[i * rb + k]
            for j in range(ca):
                a = A[i][j]
                if a:
                    for l in range(cb):
                        b = B[k][l]
                        if b:
                            row[j * cb + l] = a * b
    return out


def kron_power_int(A, n):
    out = [[1]]
    for _ in range(n):
        out = kron_int(out, A)
    return out


def det_int(M):
    n = len(M)
    if n == 0:
        return 1
    A = [[int(x) for x in row] for row in M]
    sign = 1
    prev = 1
    for k in range(n - 1):
        if A[k][k] == 0:
            sw = None
            for i in range(k + 1, n):
                if A[i][k] != 0:
                    sw = i
                    break
            if sw is None:
                return 0
            A[k], A[sw] = A[sw], A[k]
            sign = -sign
        piv = A[k][k]
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                A[i][j] = A[i][j] * piv - A[i][k] * A[k][j]
                if k > 0:
                    A[i][j] //= prev
        prev = piv
    return sign * A[n - 1][n - 1]


def spectral_recompute() -> Dict[str, Any]:
    out: Dict[str, Any] = {}

    # k=3 masks/party masks
    km = canonical_masks(3)
    pm = []
    for i in range(3):
        full = 7
        m = 1 << i
        pm.append(m if m & 1 else full ^ m)
    out["k3_masks"] = sorted(km) == sorted(pm)
    out["k3_canonical_masks"] = km
    out["k3_party_masks"] = sorted(pm)

    # unit normalisation k=3,4
    norm = []
    for k in (3, 4):
        for r in (1, 2, 3, 4):
            T, dims = unit_tensor(r, k)
            prof = cut_profile(T, dims)
            norm.append({"k": k, "r": r, "profile": prof,
                         "all_eq_r": all(x == r for x in prof)})
    out["normalization"] = norm

    # a1, a1^2, tx, tz, direct sums
    a1 = a1_flat()
    a2 = a2_flat()
    a1sq = kron_tensor(a1, a1)
    out["a1"] = {"profile": cut_profile(a1[0], a1[1])}
    out["a1_square"] = cut_profile(a1sq[0], a1sq[1])
    out["a1_rank_product_masks1_5_sq"] = (
        out["a1"]["profile"][0] * out["a1"]["profile"][2])
    out["a1_square_rank_product_masks1_5_sq"] = (
        out["a1_square"][0] * out["a1_square"][2])
    out["a2_profile"] = cut_profile(a2[0], a2[1])
    ad = direct_sum(a1, a2)
    out["a1_plus_a2_profile"] = cut_profile(ad[0], ad[1])
    out["superadditivity_Mtheta_squared"] = (
        out["a1_plus_a2_profile"][0] * out["a1_plus_a2_profile"][2])

    # tx/ty/tz and products
    for name, fn in (("tx", tx), ("ty", ty), ("tz", tz)):
        T, d = fn()
        out[name] = {"profile": cut_profile(T, d)}
    txT, txd = tx()
    tzT, tzd = tz()
    txz = kron_tensor((txT, txd), (tzT, tzd))
    out["tx_tz_profile"] = cut_profile(txz[0], txz[1])
    tyT, tyd = ty()
    txty = kron_tensor((txT, txd), (tyT, tyd))
    out["tx_ty_profile"] = cut_profile(txty[0], txty[1])
    u2 = unit_tensor(2, 3)
    txu2 = direct_sum((txT, txd), u2)
    out["tx_plus_unit2_profile"] = cut_profile(txu2[0], txu2[1])
    # pointwise max pair
    p322 = profile_322()
    p223 = profile_223()
    pprod = kron_tensor(p322, p223)
    out["p322_profile"] = cut_profile(p322[0], p322[1])
    out["p223_profile"] = cut_profile(p223[0], p223[1])
    out["p322_p223_profile"] = cut_profile(pprod[0], pprod[1])

    # catalogue profiles and flatness for S, Q, W4, S^2
    S = s_p_integer()
    Q = q_int_tensor()
    W4, wd = w4_tensor()
    for name, (T, d) in (("S_1_5", S), ("Q_12_13", Q), ("W_4", (W4, wd))):
        prof = cut_profile(T, d)
        flats = [is_flat_int(T, d, m) for m in canonical_masks(4)]
        out[name] = {
            "profile": prof,
            "flat_masks": [m for m, fl in zip(canonical_masks(4), flats)
                           if fl],
            "nonflat_masks": [m for m, fl in zip(canonical_masks(4), flats)
                              if not fl],
            "balanced": is_balanced(T, d),
        }
    pS = rho_probs(S[0], S[1], 3)
    pQ = rho_probs(Q[0], Q[1], 3)
    nS, dS, LS = two_to_entropy_power(pS)
    nQ, dQ, LQ = two_to_entropy_power(pQ)
    out["S_entropy"] = {
        "probs": [frac_str(x) for x in pS],
        "num_den_L": [nS, dS, LS],
        "bracket_17_10_9_5": (entropy_cmp(pS, F(17, 10)) > 0
                              and entropy_cmp(pS, F(9, 5)) < 0),
    }
    out["Q_entropy"] = {
        "probs": [frac_str(x) for x in pQ],
        "num_den_L": [nQ, dQ, LQ],
        "bracket_9_5_19_10": (entropy_cmp(pQ, F(9, 5)) > 0
                              and entropy_cmp(pQ, F(19, 10)) < 0),
        "is_log2_13_minus_24_over_13": (nQ == 13 ** 13
                                        and dQ == 2 ** 24 and LQ == 13),
    }
    # S^2 profile and spectrum products
    S2 = kron_tensor(S, S)
    pS2 = rho_probs(S2[0], S2[1], 3)
    out["S2"] = {
        "profile": cut_profile(S2[0], S2[1]),
        "mask3_probs": [frac_str(x) for x in pS2],
        "pairwise_products_ok": sorted(pS2) == sorted(
            [a * b for a in pS for b in pS]),
        "rank16": rank_tensor_flattening(S2[0], S2[1], 3) == 16,
    }
    n2, d2, L2 = two_to_entropy_power(pS2)
    lhs = (n2 ** LS) * (dS ** (2 * L2))
    rhs = (d2 ** LS) * (nS ** (2 * L2))
    out["S2"]["entropy_additive_integer_identity"] = (lhs == rhs)

    # determinant bounds
    rows = {}
    for name, (T, d) in (("S_1_5", S), ("Q_12_13", Q)):
        M, nr, nc = flatten(T, d, 3)
        detM = det_int([[int(x) for x in row] for row in M])
        nrm = sum(v * v for v in T.values())
        c = F(detM * detM, nrm ** nr)
        rows[name] = {
            "d_flattening": nr,
            "det": detM,
            "det_sq": detM * detM,
            "norm_sq": nrm,
            "c": frac_str(c),
            "c_lt_1_over_256": c < F(1, 256),
            "uniform_1_over_4_pow_4": "1/256",
        }
    out["determinant_bounds"] = rows
    out["Q_tightness"] = {
        "gamma": "12/13",
        "spectrum_matches": sorted(pQ) == sorted(
            [F(1, 13), F(4, 13), F(4, 13), F(4, 13)]),
        "product_saturates": (F(4, 13) ** 3 * F(1, 13)) == F(64, 13 ** 4),
        "F_theta_exact": "13*2^{-24/13}",
        "strict_F_theta_lt_4": 13 ** 13 < 2 ** 50,
        "thirteen_pow_13": 13 ** 13,
        "two_pow_50": 2 ** 50,
    }

    # tensor-power c_n
    tp = {}
    for name, (T, d) in (("S_1_5", S), ("Q_12_13", Q)):
        M, nr, _ = flatten(T, d, 3)
        detM = det_int([[int(x) for x in row] for row in M])
        nrm = sum(v * v for v in T.values())
        c1 = F(detM * detM, nrm ** nr)
        checks = {}
        for n in (1, 2):
            exp = n * (nr ** (n - 1))
            cn = c1 ** exp
            unf = F(1, (nr ** n) ** (nr ** n))
            checks["n=%d" % n] = {
                "exponent": exp,
                "c_n": frac_str(cn),
                "c_n_lt_uniform": bool(cn < unf),
            }
        tp[name] = {"c1": frac_str(c1), "c1_lt_1_256": c1 < F(1, 256),
                    "checks": checks}
    out["tensor_powers"] = tp

    # candidate no-gos
    Tbig = {(0, 0, 0): 1, (1, 1, 1): 2}
    A = [[2, 0], [0, 1]]
    I2 = [[1, 0], [0, 1]]
    Tfilt = apply_int_map(Tbig, (2, 2, 2), [A, I2, I2])
    pbig = rho_probs(Tbig, (2, 2, 2), 1)
    pfilt = rho_probs(Tfilt, (2, 2, 2), 1)
    ng = {
        "filter_entropy_monotonicity_fails": (
            core_tensor_eq(Tfilt, {(0, 0, 0): 2, (1, 1, 1): 2})
            and entropy_cmp(pbig, F(1)) < 0
            and entropy_cmp(pfilt, F(1)) == 0),
        "Tbig_probs": [frac_str(x) for x in pbig],
        "Tfilt_probs": [frac_str(x) for x in pfilt],
    }
    # geometric mean additivity
    r_a1 = out["a1"]["profile"]
    r_ad = out["a1_plus_a2_profile"]
    ng["gm_cut_rank_additivity_fails"] = (
        r_ad[0] * r_ad[2] > 36
        and r_a1[0] * r_a1[2] == 4
        and out["a2_profile"][0] * out["a2_profile"][2] == 16)
    # pointwise min on tx,tz
    r_tx = out["tx"]["profile"]
    r_tz = out["tz"]["profile"]
    r_txz = out["tx_tz_profile"]
    ng["pointwise_min_fails"] = (
        min(r_txz) != min(r_tx) * min(r_tz))
    # pointwise max
    ng["pointwise_max_fails"] = (
        max(out["p322_p223_profile"]) !=
        max(out["p322_profile"]) * max(out["p223_profile"]))
    # convex combination h=(R1+R5)/2 on tx,ty
    r_ty = out["ty"]["profile"]
    r_txty = out["tx_ty_profile"]
    h_tx = F(r_tx[0] + r_tx[2], 2)
    h_ty = F(r_ty[0] + r_ty[2], 2)
    h_prod = F(r_txty[0] + r_txty[2], 2)
    ng["convex_defect"] = frac_str(h_prod - h_tx * h_ty)
    ng["convex_fails"] = (h_prod != h_tx * h_ty)
    # geometric combination g=sqrt(R1 R5) on tx (+) unit2
    r_txu = out["tx_plus_unit2_profile"]
    ng["geometric_additivity_fails"] = (
        r_txu[0] * r_txu[2] == 12
        and r_tx[0] * r_tx[2] == 2
        and r_txu[0] * r_txu[2] > 6
        and (r_txu[0] * r_txu[2] - 6) ** 2 > 32)
    out["no_gos"] = ng

    # Choi family ranks and M=I qualification counterexample
    M = [[1, 2], [2, 1]]
    W = entrywise_square(M)
    ranks = {}
    for n in (1, 2, 3):
        ranks["n=%d" % n] = rank_int(kron_power_int(W, n))
    M1 = [[1, 1], [1, 1]]
    Tm = {(i, j, i, j): M[i][j] for i in range(2) for j in range(2)
          if M[i][j]}
    Tm1 = {(i, j, i, j): 1 for i in range(2) for j in range(2)}
    TMi = {(0, 0, 0, 0): 1, (1, 1, 1, 1): 1}
    out["choi"] = {
        "M": M,
        "M_circ2": W,
        "det_W": det_int(W),
        "rank_W": rank_int(W),
        "ranks_powers_1_2_3": ranks,
        "M1_rank_W": rank_int(entrywise_square(M1)),
        "T_M1_flat_mask3": is_flat_int(Tm1, (2, 2, 2, 2), 3),
        "T_M1_probs_mask3": [frac_str(x)
                             for x in rho_probs(Tm1, (2, 2, 2, 2), 3)],
        "T_M_flat_mask3": is_flat_int(Tm, (2, 2, 2, 2), 3),
        "T_M_probs_mask3": [frac_str(x)
                            for x in rho_probs(Tm, (2, 2, 2, 2), 3)],
        "qualification_M_identity": {
            "M": [[1, 0], [0, 1]],
            "M_circ2_rank": rank_int([[1, 0], [0, 1]]),
            "T_M_flat_mask3": is_flat_int(TMi, (2, 2, 2, 2), 3),
            "T_M_probs_mask3": [frac_str(x)
                                for x in rho_probs(TMi, (2, 2, 2, 2), 3)],
            "counterexample_to_unqualified_iff": (
                is_flat_int(TMi, (2, 2, 2, 2), 3)
                and rank_int([[1, 0], [0, 1]]) != 1),
        },
    }

    # cyclotomic unitary certificates
    a = QS(0, F(1, 2), 0, 0)
    H2 = [[a, a], [a, QS(0, -F(1, 2), 0, 0)]]
    omega = [QI(1, 0), QI(0, 1), QI(-1, 0), QI(0, -1)]
    U4 = [[omega[(j * k) % 4] * QI(F(1, 2), 0) for k in range(4)]
          for j in range(4)]
    SWAP = [[QI(0), QI(1)], [QI(1), QI(0)]]
    out["unitaries"] = {
        "H2_Qsqrt2i_unitary": qs_is_unitary(H2),
        "U4_Qi_unitary": all(
            sum((U4[k][i].conj() * U4[k][j] for k in range(4)),
                QI(0)) == QI(1 if i == j else 0)
            for i in range(4) for j in range(4)),
        "SWAP_Qi_unitary": (SWAP[0][0] * SWAP[0][0].conj()
                            + SWAP[1][0] * SWAP[1][0].conj() == QI(1)),
    }
    return out


def core_tensor_eq(A, B):
    keys = set(A) | set(B)
    return all(A.get(k, 0) == B.get(k, 0) for k in keys)


def declared_pairs_recompute() -> Dict[str, Any]:
    pairs = {
        "OA_plus_vs_OA_minus": [4, 16, 16, 4, 16, 4, 4],
        "T1_m1_vs_T2_m1": [8, 8, 8, 2, 4, 4, 4],
        "T1_m2_vs_T2_m2": [16, 16, 16, 4, 8, 8, 8, 2, 8, 8, 8, 2, 4, 4, 4],
        "Twisted_Z2xZ2_pair": [4, 4, 16, 4, 16, 4, 4],
        "D4_vs_Q8": [8, 8, 20, 8, 8, 8, 8],
    }

    def pow2_exp(n):
        e = 0
        while n % 2 == 0:
            n //= 2
            e += 1
        return e if n == 1 else None

    out = {}
    for name, ranks in pairs.items():
        prod = 1
        for r in ranks:
            prod *= r
        e = pow2_exp(prod)
        out[name] = {
            "ranks": ranks,
            "rank_product": prod,
            "uniform_value": (("2^%d/%d" % (e, len(ranks)))
                              if e is not None else "%d^(1/%d)" % (prod, len(ranks))),
            "exponent": str(F(e, len(ranks))) if e is not None else None,
        }
    # rebuild T1/T2 profiles from our constructors (not from cited data)
    rebuilt = {}
    for m in (1, 2):
        for nm, fn in (("T1", t1_family), ("T2", t2_family)):
            T, d = fn(m)
            rebuilt["%s_m%d" % (nm, m)] = cut_profile(T, d)
    out["rebuilt_family_profiles"] = rebuilt
    out["rebuilt_matches_committed"] = (
        rebuilt["T1_m1"] == pairs["T1_m1_vs_T2_m1"]
        and rebuilt["T2_m1"] == pairs["T1_m1_vs_T2_m1"]
        and rebuilt["T1_m2"] == pairs["T1_m2_vs_T2_m2"]
        and rebuilt["T2_m2"] == pairs["T1_m2_vs_T2_m2"])
    # D4/Q8 uniform value exact comparison 5242880 > 2^18
    out["D4_uniform_vs_2_18_7"] = {
        "rank_product": 8 ** 6 * 20,
        "two_pow_18": 2 ** 18,
        "strict_gt": 8 ** 6 * 20 > 2 ** 18,
        "equal_20_times_2_pow_18": 8 ** 6 * 20 == 20 * (2 ** 18),
    }
    return out
