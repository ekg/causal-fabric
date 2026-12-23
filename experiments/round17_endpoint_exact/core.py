"""Exact-arithmetic core for the Round-17 Wave-6 lane `endpoint_exact`.

Owned paths: ``experiments/round17_endpoint_exact/`` and
``tests/test_round17_endpoint_exact.py``.  No floating point, no randomness,
no wall clock and no sibling-lane import enters this module.

Arithmetic fields used:

* Python integers and ``fractions.Fraction``;
* the Gaussian rationals ``Q(i)`` represented as pairs ``(re, im)`` of
  ``Fraction`` objects;
* exact univariate polynomials in a formal degeneration parameter ``eps``
  with coefficients in ``Q(i)`` (used only for the exact Laurent-series
  degeneration certificate of ``T_rect`` to the four-party one-excitation
  tensor ``W_4``);
* exact GF(4) support arithmetic for the orthogonal-array tensors.

All finite computations are exact certificates; bounded finite checks never
prove an unbounded or asymptotic statement.  The asymptotic statements in
the lane notes rest on symbolic proofs plus named external theorems with
exact versions and theorem numbers recorded in ``sections.py``.
"""

from __future__ import annotations

from fractions import Fraction
from itertools import combinations, product
from typing import Any, Dict, Iterable, List, Sequence, Tuple

# ---------------------------------------------------------------------------
# Q(i) exact arithmetic: pairs (re, im) of Fractions
# ---------------------------------------------------------------------------

QI = Tuple[Fraction, Fraction]


def qi(a: Any = 0, b: Any = 0) -> QI:
    if isinstance(a, tuple):
        return (Fraction(a[0]), Fraction(a[1]))
    return (Fraction(a), Fraction(b))


Q0: QI = (Fraction(0), Fraction(0))
Q1: QI = (Fraction(1), Fraction(0))


def q_add(x: QI, y: QI) -> QI:
    return (x[0] + y[0], x[1] + y[1])


def q_sub(x: QI, y: QI) -> QI:
    return (x[0] - y[0], x[1] - y[1])


def q_neg(x: QI) -> QI:
    return (-x[0], -x[1])


def q_mul(x: QI, y: QI) -> QI:
    return (x[0] * y[0] - x[1] * y[1], x[0] * y[1] + x[1] * y[0])


def q_conj(x: QI) -> QI:
    return (x[0], -x[1])


def q_norm_sq(x: QI) -> Fraction:
    return x[0] * x[0] + x[1] * x[1]


def q_inv(x: QI) -> QI:
    n = q_norm_sq(x)
    if n == 0:
        raise ZeroDivisionError("zero Gaussian rational")
    return (x[0] / n, -x[1] / n)


def q_is_zero(x: QI) -> bool:
    return x[0] == 0 and x[1] == 0


def q_str(x: QI) -> str:
    a, b = x
    if b == 0:
        return str(a)
    if a == 0:
        return "%si" % (b,)
    if b > 0:
        return "%s+%si" % (a, b)
    return "%s%si" % (a, b)


Tensor = Dict[Tuple[int, ...], QI]


def t_from_int(d: Dict[Tuple[int, ...], int]) -> Tensor:
    return {k: qi(v) for k, v in d.items() if v != 0}


def t_support(T: Tensor) -> int:
    return len(T)


def t_equal(T: Tensor, S: Tensor) -> bool:
    keys = set(T) | set(S)
    return all(T.get(k, Q0) == S.get(k, Q0) for k in keys)


# ---------------------------------------------------------------------------
# GF(4) exact arithmetic for the AME(4,4) orthogonal-array support
# ---------------------------------------------------------------------------

def gf4_add(a: int, b: int) -> int:
    return a ^ b


def gf4_mul(a: int, b: int) -> int:
    a0, a1 = a & 1, (a >> 1) & 1
    b0, b1 = b & 1, (b >> 1) & 1
    c0 = a0 * b0
    c1 = a0 * b1 + a1 * b0
    c2 = a1 * b1
    return ((c0 + c2) % 2) | (((c1 + c2) % 2) << 1)


# ---------------------------------------------------------------------------
# Declared tensor catalog (definitions copied from the committed Wave-5
# catalog; no sibling import)
# ---------------------------------------------------------------------------

def oa_rows() -> List[Tuple[int, int, int, int]]:
    rows = []
    for i in range(4):
        for j in range(4):
            k = gf4_add(i, j)
            l = gf4_add(i, gf4_mul(2, j))
            rows.append((i, j, k, l))
    return rows


def oa_tensor(sign_minus: bool = False) -> Tensor:
    T: Dict[Tuple[int, int, int, int], int] = {}
    for r in oa_rows():
        v = -1 if (sign_minus and r == (0, 0, 0, 0)) else 1
        T[r] = T.get(r, 0) + v
    return t_from_int(T)


def twisted_tensor(kind: str = "trivial") -> Tensor:
    if kind not in ("trivial", "pauli"):
        raise ValueError("kind must be 'trivial' or 'pauli'")
    T: Dict[Tuple[int, int, int, int], int] = {}
    for a in range(4):
        for b in range(4):
            if kind == "pauli":
                a1 = (a >> 1) & 1
                b2 = b & 1
                s = -1 if (a1 * b2) % 2 else 1
            else:
                s = 1
            key = (a, b, a ^ b, a ^ b)
            T[key] = T.get(key, 0) + s
    return t_from_int(T)


def rect_tensor(conjugate: bool = False) -> Tensor:
    im = Fraction(-1) if conjugate else Fraction(1)
    c = (Fraction(1), im)
    return {
        (0, 0, 0, 0): c,
        (0, 0, 1, 1): Q1,
        (1, 1, 0, 0): Q1,
        (1, 1, 1, 1): c,
    }


def k4_tensor() -> Tensor:
    """K_4 = sum_{i,j,k,l} |(i,j),(j,k),(k,l),(l,i)>, the trace-of-four-
    matrices tensor on M_2(C)^{otimes 4}, local dims (4,4,4,4)."""
    T: Dict[Tuple[int, int, int, int], int] = {}
    for i, j, k, l in product((0, 1), repeat=4):
        key = (2 * i + j, 2 * j + k, 2 * k + l, 2 * l + i)
        T[key] = T.get(key, 0) + 1
    return t_from_int(T)


def w4_tensor() -> Tensor:
    """W_4 = |1000> + |0100> + |0010> + |0001> (four-party one-excitation)."""
    T: Dict[Tuple[int, int, int, int], int] = {}
    for i in range(4):
        key = [0, 0, 0, 0]
        key[i] = 1
        T[tuple(key)] = 1
    return t_from_int(T)


def t1_family(m: int) -> Tuple[Tensor, Tuple[int, ...]]:
    dims = [4 * (1 << m), 4, 4] + [2] * m
    T: Dict[Tuple[int, ...], int] = {}
    for i, j, k in product((0, 1), repeat=3):
        for q in range(1 << m):
            key = [(2 * i + j) * (1 << m) + q, 2 * j + k, 2 * k + i]
            key += [(q >> (m - 1 - r)) & 1 for r in range(m)]
            T[tuple(key)] = T.get(tuple(key), 0) + 1
    return t_from_int(T), tuple(dims)


def t2_family(m: int) -> Tuple[Tensor, Tuple[int, ...]]:
    dims = [4 * (1 << m), 4, 4] + [2] * m
    T: Dict[Tuple[int, ...], int] = {}
    for i in range(4):
        for q in range(1 << m):
            key = [i * (1 << m) + q, i, i]
            key += [(q >> (m - 1 - r)) & 1 for r in range(m)]
            T[tuple(key)] = T.get(tuple(key), 0) + 1
    return t_from_int(T), tuple(dims)


# ---------------------------------------------------------------------------
# Order-8 groups D4, Q8 and their group tensors
# ---------------------------------------------------------------------------

def group_d4() -> Tuple[List[List[int]], List[int]]:
    def mul_one(x: int, y: int) -> int:
        r1, s1 = x % 4, x // 4
        r2, s2 = y % 4, y // 4
        r = (r1 + (r2 if s1 == 0 else -r2)) % 4
        s = s1 ^ s2
        return s * 4 + r

    n = 8
    mul = [[mul_one(i, j) for j in range(n)] for i in range(n)]
    inv = [0] * n
    for i in range(n):
        for j in range(n):
            if mul[i][j] == 0 and mul[j][i] == 0:
                inv[i] = j
    return mul, inv


def group_q8() -> Tuple[List[List[int]], List[int]]:
    table = {(0, u): (0, u) for u in range(4)}
    for u in range(4):
        table[(u, 0)] = (0, u)
    table.update({
        (1, 1): (1, 0), (2, 2): (1, 0), (3, 3): (1, 0),
        (1, 2): (0, 3), (2, 1): (1, 3),
        (2, 3): (0, 1), (3, 2): (1, 1),
        (3, 1): (0, 2), (1, 3): (1, 2),
    })

    def mul_one(x: int, y: int) -> int:
        sx = 1 if x // 4 == 0 else -1
        ux = x % 4
        sy = 1 if y // 4 == 0 else -1
        uy = y % 4
        sgn, u = table[(ux, uy)]
        s = sx * sy * (1 if sgn == 0 else -1)
        return (0 if s == 1 else 1) * 4 + u

    n = 8
    mul = [[mul_one(i, j) for j in range(n)] for i in range(n)]
    inv = [0] * n
    for i in range(n):
        for j in range(n):
            if mul[i][j] == 0 and mul[j][i] == 0:
                inv[i] = j
    return mul, inv


def group_axioms(mul: List[List[int]], inv: List[int]) -> Dict[str, Any]:
    n = len(mul)
    ident = None
    for i in range(n):
        if all(mul[i][j] == j and mul[j][i] == j for j in range(n)):
            ident = i
            break
    assoc = all(mul[mul[a][b]][c] == mul[a][mul[b][c]]
                for a in range(n) for b in range(n) for c in range(n))
    inv_ok = all(mul[i][inv[i]] == ident and mul[inv[i]][i] == ident
                 for i in range(n))
    return {"identity": ident, "associative": assoc, "inverses": inv_ok,
            "ok": bool(ident is not None and assoc and inv_ok)}


def group_tensor(mul: List[List[int]], inv: List[int]) -> Tensor:
    n = len(mul)
    T: Dict[Tuple[int, int, int, int], int] = {}
    for a in range(n):
        for b in range(n):
            for c in range(n):
                d = inv[mul[mul[a][b]][c]]
                T[(a, b, c, d)] = 1
    return t_from_int(T)


# ---------------------------------------------------------------------------
# Exact Q(i) matrix rank and flattening profile (small matrices only)
# ---------------------------------------------------------------------------

def _rank_qi(mat: List[List[QI]]) -> int:
    if not mat or not mat[0]:
        return 0
    A = [row[:] for row in mat]
    m, n = len(A), len(A[0])
    rank = 0
    col = 0
    while rank < m and col < n:
        piv = None
        for r in range(rank, m):
            if not q_is_zero(A[r][col]):
                piv = r
                break
        if piv is None:
            col += 1
            continue
        A[rank], A[piv] = A[piv], A[rank]
        invp = q_inv(A[rank][col])
        for j in range(col, n):
            A[rank][j] = q_mul(A[rank][j], invp)
        for r in range(m):
            if r != rank and not q_is_zero(A[r][col]):
                f = A[r][col]
                for j in range(col, n):
                    A[r][j] = q_sub(A[r][j], q_mul(f, A[rank][j]))
        rank += 1
        col += 1
    return rank


def canonical_masks(k: int) -> List[int]:
    full = (1 << k) - 1
    return [m for m in range(1, full) if m & 1]


def flatten_matrix(T: Tensor, dims: Sequence[int], mask: int):
    k = len(dims)
    left = [i for i in range(k) if (mask >> i) & 1]
    right = [i for i in range(k) if not ((mask >> i) & 1)]
    rows = 1
    for i in left:
        rows *= dims[i]
    cols = 1
    for i in right:
        cols *= dims[i]
    mat = [[Q0 for _ in range(cols)] for _ in range(rows)]

    def lin_index(coord: Sequence[int], parties: Sequence[int]) -> int:
        val = 0
        for p in parties:
            val = val * dims[p] + coord[p]
        return val

    for coord, coeff in T.items():
        r = lin_index(coord, left)
        c = lin_index(coord, right)
        mat[r][c] = q_add(mat[r][c], coeff)
    return mat, rows, cols


def cut_rank(T: Tensor, dims: Sequence[int], mask: int) -> int:
    mat, _, _ = flatten_matrix(T, dims, mask)
    return _rank_qi(mat)


def cut_profile_ranks(T: Tensor, dims: Sequence[int]) -> List[int]:
    k = len(dims)
    return [cut_rank(T, dims, m) for m in canonical_masks(k)]


# ---------------------------------------------------------------------------
# Box restriction certificates and exact monomial box search (n = 1)
# ---------------------------------------------------------------------------

def box_restriction_certificate(T: Tensor, dims: Sequence[int],
                                 subsets: Sequence[Sequence[int]]) -> Dict[str, Any]:
    """Check that the only support terms inside the product box are one per
    label with matching label on every leg (a diagonal matching), with all
    coefficients nonzero; then the coordinate maps plus one row scaling give
    <r>_k <= T."""
    k = len(dims)
    r = len(subsets[0])
    ok_shape = all(len(s) == r for s in subsets) and all(
        0 <= x < dims[i] for i, s in enumerate(subsets) for x in s)
    box_terms = []
    inside_all = {}
    for coord, coeff in T.items():
        if all(coord[i] in subsets[i] for i in range(k)):
            inside_all[coord] = coeff
    matching = None
    if ok_shape:
        proj_sets = [set(coord[i] for coord in inside_all) for i in range(k)]
        # matching: |inside| = r and projections injective
        if len(inside_all) == r and all(len(s) == r for s in proj_sets):
            # diagonal means the tuples pair each chosen value exactly once;
            # coordinate maps to common label produce a sum of r rank-one
            # terms with distinct labels, which can be rescaled to <r>_k.
            matching = sorted(inside_all.items())
    all_nonzero = all(not q_is_zero(v) for _, v in (matching or []))
    return {
        "shape_ok": bool(ok_shape),
        "r": r,
        "inside_count": len(inside_all),
        "matching": [(list(kk), q_str(v)) for kk, v in (matching or [])],
        "matching_nonzero": bool(all_nonzero),
        "certified": bool(ok_shape and matching is not None and all_nonzero),
    }


def _is_matching(inside: List[Tuple[int, ...]], r: int, k: int) -> bool:
    if len(inside) != r:
        return False
    for i in range(k):
        if len(set(t[i] for t in inside)) != r:
            return False
    return True


def max_monomial_box_n1(T: Tensor, dims: Sequence[int]) -> Dict[str, Any]:
    """Exact finite search (n = 1) for the largest monomial box matching.

    Enumerates subset families of equal size r, inspecting the support terms
    in the box.  Bounded finite search only; no optimisation routine and no
    randomness."""
    k = len(dims)
    support = sorted(T.keys())
    best_r = 1
    best_witness = None
    for r in range(min(dims), 1, -1):
        subsets = [list(combinations(range(d), r)) for d in dims]
        found = None
        for choice in product(*subsets):
            sets = [set(s) for s in choice]
            inside = [t for t in support if all(t[i] in sets[i] for i in range(k))]
            if _is_matching(inside, r, k):
                found = (choice, inside)
                break
        if found is not None:
            best_r = r
            best_witness = found
            break
    return {
        "max_r": best_r,
        "witness_subsets": [list(s) for s in best_witness[0]] if best_witness else None,
        "witness_terms": [list(t) for t in best_witness[1]] if best_witness else None,
    }


# ---------------------------------------------------------------------------
# Exact univariate polynomials in a formal parameter eps over Q(i)
# ---------------------------------------------------------------------------

Poly = List[QI]  # coefficient of eps^d at index d


def poly_trim(p: Poly) -> Poly:
    q = list(p)
    while q and q_is_zero(q[-1]):
        q.pop()
    return q


def poly_add(p: Poly, q: Poly) -> Poly:
    n = max(len(p), len(q))
    out = []
    for i in range(n):
        a = p[i] if i < len(p) else Q0
        b = q[i] if i < len(q) else Q0
        out.append(q_add(a, b))
    return poly_trim(out)


def poly_mul(p: Poly, q: Poly) -> Poly:
    if not p or not q:
        return []
    out = [Q0] * (len(p) + len(q) - 1)
    for i, a in enumerate(p):
        if q_is_zero(a):
            continue
        for j, b in enumerate(q):
            if q_is_zero(b):
                continue
            out[i + j] = q_add(out[i + j], q_mul(a, b))
    return poly_trim(out)


def poly_const(c: QI) -> Poly:
    return [c] if not q_is_zero(c) else []


def poly_eps() -> Poly:
    return [Q0, Q1]


def poly_is_zero(p: Poly) -> bool:
    return len(poly_trim(p)) == 0


def poly_str(p: Poly) -> str:
    terms = []
    for d, c in enumerate(p):
        if q_is_zero(c):
            continue
        if d == 0:
            terms.append(q_str(c))
        elif d == 1:
            terms.append("(%s)*eps" % q_str(c))
        else:
            terms.append("(%s)*eps^%d" % (q_str(c), d))
    return " + ".join(terms) if terms else "0"


def _mat_poly_vec(M: List[List[Poly]], v: List[Poly]) -> List[Poly]:
    out = []
    for r in range(len(M)):
        s: Poly = []
        for c in range(len(v)):
            s = poly_add(s, poly_mul(M[r][c], v[c]))
        out.append(s)
    return out


def poly_mat_mul(A: List[List[Poly]], B: List[List[Poly]]) -> List[List[Poly]]:
    n = len(A)
    m = len(B[0])
    k = len(B)
    out = [[[] for _ in range(m)] for _ in range(n)]
    for i in range(n):
        for j in range(m):
            s: Poly = []
            for t in range(k):
                s = poly_add(s, poly_mul(A[i][t], B[t][j]))
            out[i][j] = s
    return out


def rect_degeneration_certificate(conjugate: bool = False) -> Dict[str, Any]:
    """Exact Laurent/polynomial certificate that T_rect (or its conjugate)
    degenerates to W_4, i.e. there are A_i(eps) in GL_2(Q(i)(eps)) with
        (A_1 (x) A_2 (x) A_3 (x) A_4) T_rect = eps * T_1(eps)
    and T_1(0) = T_1 locally equivalent over Q(i) to W_4."""
    T = rect_tensor(conjugate)
    one = poly_const(Q1)
    z = poly_const(Q0)
    e = poly_eps()
    neg1 = poly_const(qi(-1))
    # M = [[1, 1], [0, eps]], det = eps, invertible over Q(i)((eps))
    M = [[one, one], [z, e]]
    # A1 = A2 = A3 = M, A4 = M * diag(1, -1) = [[1, -1], [0, -eps]]
    A1 = M
    A2 = M
    A3 = M
    A4 = [[one, neg1], [z, poly_mul(e, neg1)]]

    # Expand (x) A_i T as a polynomial tensor: dict coord -> Poly
    poly_tensor: Dict[Tuple[int, int, int, int], Poly] = {}
    for (a1, a2, a3, a4), coeff in T.items():
        vecs = []
        for i, idx in enumerate((a1, a2, a3, a4)):
            basis = [one, z] if idx == 0 else [z, one]
            Ai = [A1, A2, A3, A4][i]
            vecs.append(_mat_poly_vec(Ai, basis))
        for i1 in range(2):
            for i2 in range(2):
                for i3 in range(2):
                    for i4 in range(2):
                        key = (i1, i2, i3, i4)
                        term = poly_const(coeff)
                        term = poly_mul(term, vecs[0][i1])
                        term = poly_mul(term, vecs[1][i2])
                        term = poly_mul(term, vecs[2][i3])
                        term = poly_mul(term, vecs[3][i4])
                        poly_tensor[key] = poly_add(poly_tensor.get(key, []), term)

    def coeff_tensor(deg: int) -> Tensor:
        out: Tensor = {}
        for key, p in poly_tensor.items():
            c = p[deg] if deg < len(p) else Q0
            if not q_is_zero(c):
                out[key] = c
        return out

    T0 = coeff_tensor(0)
    T1 = coeff_tensor(1)
    # Diagonal scaling maps T1 to W_4 = sum_i |e_i> (single 1)
    # Find nonzero scalars d_{l,1} (with d_{l,0}=1) turning every T1
    # coefficient into 1.
    scaling = {}
    ok_scaling = True
    target = w4_tensor()
    for key, coeff in T1.items():
        # W_4 support keys have exactly one coordinate 1
        ones = [l for l in range(4) if key[l] == 1]
        if len(ones) != 1 or any(key[l] not in (0, 1) for l in range(4)):
            ok_scaling = False
            break
        l = ones[0]
        # scaling factor product for this term is d_{l,1}; require d_{l,1}*coeff=1
        d = q_inv(coeff)
        if l in scaling and scaling[l] != d:
            ok_scaling = False
            break
        scaling[l] = d
    # verify scaled tensor equals W_4 exactly
    scaled: Tensor = {}
    if ok_scaling:
        for key, coeff in T1.items():
            l = [i for i in range(4) if key[i] == 1][0]
            scaled[key] = q_mul(coeff, scaling[l])
        ok_scaling = t_equal(scaled, target)
    return {
        "conjugate": bool(conjugate),
        "A1": "[[1,1],[0,eps]]",
        "A2": "[[1,1],[0,eps]]",
        "A3": "[[1,1],[0,eps]]",
        "A4": "[[1,-1],[0,-eps]]",
        "det_A1": "eps (nonzero in Q(i)((eps)))",
        "T_at_eps0_zero": bool(len(T0) == 0),
        "eps1_support": [list(k) for k in sorted(T1.keys())],
        "eps1_coefficients": {str(list(k)): q_str(v) for k, v in sorted(T1.items())},
        "diagonal_scaling_to_W4": {str(l): q_str(v) for l, v in sorted(scaling.items())},
        "locally_equivalent_to_W4": bool(ok_scaling),
    }


# ---------------------------------------------------------------------------
# Wedderburn / character-table certificates for D4 and Q8
# ---------------------------------------------------------------------------

def character_tables():
    """Exact 1-dimensional characters and the 2-dimensional irreps of D4 and
    Q8 (values in Q(i) encoded as pairs)."""
    mulD, invD = group_d4()
    mulQ, invQ = group_q8()
    # D4: elements r^r1 s^{s1}; characters from abelianisation (parity of
    # rotation and reflection).  Recall elements are s*4 + r.
    def d4_rot(x): return x % 4
    def d4_ref(x): return x // 4
    chars_D = []
    for eps_r in (1, -1):
        for eps_s in (1, -1):
            vals = []
            for g in range(8):
                r = d4_rot(g) % 2
                s = d4_ref(g) % 2
                val = (eps_r ** r) * (eps_s ** s)
                vals.append(val)
            chars_D.append(vals)
    # Q8: elements ±u with u in {0,1,2,3}; abelianisation Z2 x Z2:
    # u=0->(0,0), u=1->(1,0), u=2->(0,1), u=3->(1,1), sign bit ignored.
    chars_Q = []
    for eps_a in (1, -1):
        for eps_b in (1, -1):
            vals = []
            for g in range(8):
                u = g % 4
                a = 1 if u in (1, 3) else 0
                b = 1 if u in (2, 3) else 0
                vals.append((eps_a ** a) * (eps_b ** b))
            chars_Q.append(vals)
    # 2-dimensional irreps (matrices over Q(i)); D4: r -> [[0,-1],[1,0]],
    # s -> diag(1,-1).  Q8: i -> [[0,-1],[1,0]], j -> [[0,i],[i,0]].
    def mat_mul(A, B):
        return [[q_add(q_mul(A[0][0], B[0][0]), q_mul(A[0][1], B[1][0])),
                 q_add(q_mul(A[0][0], B[0][1]), q_mul(A[0][1], B[1][1]))],
                [q_add(q_mul(A[1][0], B[0][0]), q_mul(A[1][1], B[1][0])),
                 q_add(q_mul(A[1][0], B[0][1]), q_mul(A[1][1], B[1][1]))]]
    I2 = [[Q1, Q0], [Q0, Q1]]
    # D4 generator images: r (element 1) and s (element 4)
    rD = [[Q0, qi(-1)], [Q1, Q0]]
    sD = [[Q1, Q0], [Q0, qi(-1)]]
    # build homomorphism by multiplying words using group table: verify
    # rho(g) for all g via rho(mul) = rho * rho consistent; define recursively
    # using powers of r and s: group element = s^s1 * r^r1 (our mul_one:
    # s1 acts on r2).  Let us instead verify the defining relations of D4 and
    # construct rho(g) by brute word resolution (small).
    def build_rep(mul, inv, gens):
        # gens is dict element->matrix; find matrices by BFS from identity
        n = len(mul)
        rep = {0: I2}

        def bfs():
            changed = True
            while changed:
                changed = False
                for g in list(rep.keys()):
                    for h in range(n):
                        m = mul[g][h]
                        if m in gens and m not in rep:
                            rep[m] = gens[m]
                            changed = True
        bfs()
        # closure under multiplication as a cross-check: for all g,h with
        # rep known, rep[g*h] must equal rep[g]*rep[h]
        ok = True
        for g in range(n):
            for h in range(n):
                if g in rep and h in rep:
                    m = mul[g][h]
                    prod = mat_mul(rep[g], rep[h])
                    if m in rep:
                        if rep[m] != prod:
                            ok = False
                    else:
                        rep[m] = prod
        return rep, ok

    repD, okD = build_rep(mulD, invD, {1: rD, 4: sD})
    rhoD = [repD[g] for g in range(8)]
    # Q8: i = element 4+1? convention: g = sign*4 + u; u=1 is i, u=2 is j?
    # From group_q8 multiplication: u=1 element (1,0) squares to -1; u=2
    # squares to -1; (1,2)->(0,3) i.e. i*j = k (u=3).  Use i -> [[0,-1],[1,0]],
    # j -> [[0,i],[i,0]].
    rQ = [[Q0, qi(-1)], [Q1, Q0]]
    sQ = [[Q0, qi(0, 1)], [qi(0, 1), Q0]]
    repQ, okQ = build_rep(mulQ, invQ, {1: rQ, 2: sQ})
    rhoQ = [repQ[g] for g in range(8)]
    return {
        "D4": {"mul": mulD, "inv": invD, "chars": chars_D, "rho": rhoD,
               "hom_ok": bool(okD and len(repD) == 8)},
        "Q8": {"mul": mulQ, "inv": invQ, "chars": chars_Q, "rho": rhoQ,
               "hom_ok": bool(okQ and len(repQ) == 8)},
    }


def character_orthogonality(table: Dict[str, Any]) -> Dict[str, Any]:
    """Verify exact character orthogonality and Burnside span for the
    2-dimensional irreps."""
    out = {}
    for name in ("D4", "Q8"):
        data = table[name]
        n = 8
        chars = data["chars"]
        rho = data["rho"]
        # four 1-dim characters: orthonormal, and regular character identity
        # 4*1 + 2*chi_2(g) = 8 delta_{g,e}
        ortho = True
        for i in range(4):
            for j in range(4):
                s = sum(chars[i][g] * chars[j][g] for g in range(n))
                want = n if i == j else 0
                if s != want:
                    ortho = False
        chi2 = [q_add(rho[g][0][0], rho[g][1][1]) for g in range(n)]
        # trace values should be integers (0, ±2)
        reg_ok = True
        for g in range(n):
            sum_one = 0
            for i in range(4):
                sum_one += chars[i][g]
            lhs = q_add(qi(sum_one), q_mul(qi(2), chi2[g]))
            want = qi(n) if g == 0 else Q0
            if lhs != want:
                reg_ok = False
        # <chi2,chi2> = (1/8) sum |chi2|^2 = 1
        inner = Q0
        for g in range(n):
            inner = q_add(inner, q_mul(chi2[g], q_conj(chi2[g])))
        irrep_ok = (inner == qi(n))
        # Burnside: flattened representation matrices span M_2(C) (dim 4)
        # Represent each rho[g] as a length-4 vector; rank over Q(i) must be 4.
        vectors = []
        for g in range(n):
            M = rho[g]
            vectors.append([M[0][0], M[0][1], M[1][0], M[1][1]])
        # transpose to 4 x 8 matrix
        mat4 = [[vectors[g][i] for g in range(n)] for i in range(4)]
        span_rank = _rank_qi(mat4)
        out[name] = {
            "one_dim_chars_orthonormal": bool(ortho),
            "regular_character_decomposition": bool(reg_ok),
            "two_dim_irrep_norm": q_str(inner),
            "two_dim_irrep_orthonormal": bool(irrep_ok),
            "two_dim_irrep_span_rank": span_rank,
            "homomorphism_ok": bool(data["hom_ok"]),
            "dimension_count": 4 * 1 * 1 + 2 * 2,
            "ok": bool(ortho and reg_ok and irrep_ok and span_rank == 4
                       and data["hom_ok"]),
        }
    return out


# ---------------------------------------------------------------------------
# Small exact integer certificates for the algebraic bracket of 4/3^(3/4)
# ---------------------------------------------------------------------------

def algebraic_bracket_certificates() -> Dict[str, Any]:
    """Exact integer comparisons bracketing 4 / 3^(3/4):
       7/4 < 4/3^(3/4) < 9/5.
    Both are fourth-power comparisons of positive rationals."""
    # (7/4)^4 = 2401/256 < 256/27: cross multiply 2401*27 < 256*256.
    low_ok = 7 ** 4 * 27 < 256 * 256
    # (9/5)^4 = 6561/625 > 256/27  iff 6561*27 > 625*256.
    high_ok = 9 ** 4 * 27 > 5 ** 4 * 256
    return {
        "value_expression": "4 / 3^(3/4) = 2^h(1/4)",
        "lower_rational": "7/4",
        "upper_rational": "9/5",
        "lower_certificate": "7^4 * 27 = %d < 256 * 256 = %d" % (7 ** 4 * 27, 256 * 256),
        "upper_certificate": "9^4 * 27 = %d > 5^4 * 256 = %d" % (9 ** 4 * 27, 5 ** 4 * 256),
        "bracket_ok": bool(low_ok and high_ok),
    }


# ---------------------------------------------------------------------------
# W_n exact asymptotic subrank expression (symbolic, external theorem)
# ---------------------------------------------------------------------------

def w_n_asymptotic_subrank(n: int) -> Dict[str, Any]:
    """Exact algebraic expression Q~(W_n) = n / (n-1)^((n-1)/n), recorded as
    a symbolic string with integer certificates for the n=4 case."""
    if n == 4:
        return {
            "n": 4,
            "expression": "4 / 3^(3/4)",
            "entropy_form": "2^h(1/4)",
            "exact_irrational": True,
            "rational_bracket": ["7/4", "9/5"],
        }
    return {"n": n, "expression": "%d / %d^((%d)/%d)" % (n, n - 1, n - 1, n),
            "entropy_form": "2^h(1/n)", "exact_irrational": True}
