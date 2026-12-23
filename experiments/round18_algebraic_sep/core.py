"""Exact-arithmetic core for the Round-18 lane ``round18_algebraic_sep``.

Owned paths: ``experiments/round18_algebraic_sep/`` and
``tests/test_round18_algebraic_sep.py``.  No floating point, no randomness,
no wall clock and no sibling-lane import enters this module.

Central arithmetic is exact over:

* ``Q`` (Python ``int`` / ``fractions.Fraction``),
* ``GF(2)`` and ``GF(3)`` linear algebra on bit masks / residues,
* ``Q(zeta_3)`` represented as pairs ``(a, b) = a + b*zeta_3`` with
  ``zeta_3^2 = -1 - zeta_3`` (integer/Fraction coefficients).

Bounded finite computations with declared caps certify finite facts only;
they are never promoted to unbounded or asymptotic theorems.

Conventions
-----------
For a finite group ``G`` of order ``d`` and a normalised unit-modulus
2-cocycle ``alpha`` the 4-party group-basis (duplicated-output) tensor is

    T_{G,alpha} = sum_{a,b in G} alpha(a,b) |a, b, a*b, (a*b)^{-1}>

with support of size ``d^2``.  The associated 3-party algebra tensor is

    A_{G,alpha} = sum_{a,b in G} alpha(a,b) |a, b, a*b>,

which is the multiplication tensor of the twisted group algebra
``C^alpha[G]`` in the group basis ``u_a u_b = alpha(a,b) u_{ab}``.
"""

from __future__ import annotations

from collections import defaultdict
from fractions import Fraction
from itertools import product
from typing import Any, Dict, Iterable, List, Sequence, Tuple


# ---------------------------------------------------------------------------
# Field helpers: Q and Q(zeta_3)
# ---------------------------------------------------------------------------

Z3_ZERO = (Fraction(0), Fraction(0))
Z3_ONE = (Fraction(1), Fraction(0))
Z3_ZETA = (Fraction(0), Fraction(1))


def z3_add(x, y):
    return (x[0] + y[0], x[1] + y[1])


def z3_sub(x, y):
    return (x[0] - y[0], x[1] - y[1])


def z3_mul(x, y):
    a, b = x
    c, d = y
    return (a * c - b * d, a * d + b * c - b * d)


def z3_conj(x):
    a, b = x
    return (a - b, -b)


def z3_inv(x):
    a, b = x
    nrm = a * a - a * b + b * b
    return ((a - b) / nrm, (-b) / nrm)


def z3_div(x, y):
    return z3_mul(x, z3_inv(y))


def z3_pow(k):
    k = k % 3
    if k == 0:
        return Z3_ONE
    if k == 1:
        return Z3_ZETA
    return (Fraction(-1), Fraction(-1))


def is_zero_field(x, field):
    if field == "Q":
        return Fraction(x) == 0
    return x[0] == 0 and x[1] == 0


def zero_field(field):
    if field == "Q":
        return Fraction(0)
    return Z3_ZERO


def one_field(field):
    if field == "Q":
        return Fraction(1)
    return Z3_ONE


def scalar_field(n, field):
    if field == "Q":
        return Fraction(n)
    return (Fraction(n), Fraction(0))


def add_field(x, y, field):
    if field == "Q":
        return Fraction(x) + Fraction(y)
    return z3_add(x, y)


def sub_field(x, y, field):
    if field == "Q":
        return Fraction(x) - Fraction(y)
    return z3_sub(x, y)


def mul_field(x, y, field):
    if field == "Q":
        return Fraction(x) * Fraction(y)
    return z3_mul(x, y)


def div_field(x, y, field):
    if field == "Q":
        return Fraction(x) / Fraction(y)
    return z3_div(x, y)


def conj_field(x, field):
    if field == "Q":
        return Fraction(x)
    return z3_conj(x)


def frac_str(x: Fraction) -> str:
    x = Fraction(x)
    if x.denominator == 1:
        return str(x.numerator)
    return "%d/%d" % (x.numerator, x.denominator)


def elem_str(x, field):
    if field == "Q":
        return frac_str(x)
    if x[1] == 0:
        return frac_str(x[0])
    return "%s + (%s)*zeta_3" % (frac_str(x[0]), frac_str(x[1]))


def elem_to_serial(x, field):
    """Exact JSON-safe (string/int) serialisation of a field element."""
    if field == "Q":
        return frac_str(x)
    return [frac_str(x[0]), frac_str(x[1])]


# ---------------------------------------------------------------------------
# Exact linear algebra
# ---------------------------------------------------------------------------


def rank_fraction(mat: Sequence[Sequence[Any]]) -> int:
    if not mat or not mat[0]:
        return 0
    A = [[Fraction(x) for x in row] for row in mat]
    m, n = len(A), len(A[0])
    rank = 0
    for col in range(n):
        piv = None
        for i in range(rank, m):
            if A[i][col] != 0:
                piv = i
                break
        if piv is None:
            continue
        A[rank], A[piv] = A[piv], A[rank]
        pv = A[rank][col]
        A[rank] = [z / pv for z in A[rank]]
        for i in range(m):
            if i != rank and A[i][col] != 0:
                f = A[i][col]
                A[i] = [A[i][j] - f * A[rank][j] for j in range(n)]
        rank += 1
        if rank == m:
            break
    return rank


def rank_qz3(mat: Sequence[Sequence[Any]]) -> int:
    if not mat or not mat[0]:
        return 0
    A = [[(Fraction(x[0]), Fraction(x[1])) for x in row] for row in mat]
    m, n = len(A), len(A[0])
    rank = 0
    for col in range(n):
        piv = None
        for i in range(rank, m):
            if not (A[i][col][0] == 0 and A[i][col][1] == 0):
                piv = i
                break
        if piv is None:
            continue
        A[rank], A[piv] = A[piv], A[rank]
        pv = A[rank][col]
        A[rank] = [z3_div(z, pv) for z in A[rank]]
        for i in range(m):
            if i != rank and not (A[i][col][0] == 0 and A[i][col][1] == 0):
                f = A[i][col]
                A[i] = [z3_sub(A[i][j], z3_mul(f, A[rank][j])) for j in range(n)]
        rank += 1
        if rank == m:
            break
    return rank


def rank_field(mat: Sequence[Sequence[Any]], field: str) -> int:
    if field == "Q":
        return rank_fraction(mat)
    return rank_qz3(mat)


def mat_mul_fraction(A, B):
    n = len(A)
    m = len(B[0])
    k = len(B)
    out = [[Fraction(0)] * m for _ in range(n)]
    for i in range(n):
        for t in range(k):
            a = Fraction(A[i][t])
            if a == 0:
                continue
            for j in range(m):
                out[i][j] += a * Fraction(B[t][j])
    return out


def trace_fraction(A):
    return sum((Fraction(A[i][i]) for i in range(len(A))), Fraction(0))


def charpoly_faddeev_leverrier(A):
    """Monic characteristic polynomial, descending coefficients, over Q."""
    n = len(A)
    A = [[Fraction(x) for x in row] for row in A]
    B = [[Fraction(1 if i == j else 0) for j in range(n)] for i in range(n)]
    coeffs = [Fraction(1)]
    for k in range(1, n + 1):
        AB = mat_mul_fraction(A, B)
        ck = -trace_fraction(AB) / k
        coeffs.append(ck)
        B = [[AB[i][j] + (ck if i == j else 0) for j in range(n)] for i in range(n)]
    return coeffs


# ---------------------------------------------------------------------------
# GF(2) linear algebra
# ---------------------------------------------------------------------------


def gf2_rank(rows: Iterable[int]) -> int:
    basis = {}
    for x in rows:
        y = int(x)
        while y:
            b = y.bit_length() - 1
            if b in basis:
                y ^= basis[b]
            else:
                basis[b] = y
                break
    return len(basis)


def gf2_rref_nullspace(eqs: Iterable[int], nvars: int):
    """Return (rank, list of nullspace bit-vectors) over GF(2)."""
    rows = [int(x) for x in eqs if int(x)]
    pivots = []
    r = 0
    for col in range(nvars):
        piv = None
        for i in range(r, len(rows)):
            if (rows[i] >> col) & 1:
                piv = i
                break
        if piv is None:
            continue
        rows[r], rows[piv] = rows[piv], rows[r]
        for i in range(len(rows)):
            if i != r and ((rows[i] >> col) & 1):
                rows[i] ^= rows[r]
        pivots.append(col)
        r += 1
        if r == len(rows):
            break
    pivot_set = set(pivots)
    free = [c for c in range(nvars) if c not in pivot_set]
    basis = []
    for f in free:
        vec = 1 << f
        for idx, col in enumerate(pivots):
            if (rows[idx] >> f) & 1:
                vec |= 1 << col
        basis.append(vec)
    return r, basis


# ---------------------------------------------------------------------------
# Finite group models
# ---------------------------------------------------------------------------


def bits_of(x: int, r: int) -> Tuple[int, ...]:
    return tuple((x >> j) & 1 for j in range(r))


def xor_tuple(a, b):
    return tuple(x ^ y for x, y in zip(a, b))


def add_mod3(a, b):
    return ((a[0] + b[0]) % 3, (a[1] + b[1]) % 3)


def z3_elt(x: int) -> Tuple[int, int]:
    return (x % 3, x // 3)


def z3_enc(a0: int, a1: int) -> int:
    return (a0 % 3) + 3 * (a1 % 3)


def z3_add_encoded(a: int, b: int) -> int:
    x = add_mod3(z3_elt(a), z3_elt(b))
    return z3_enc(x[0], x[1])


def z3_sub_encoded(a: int, b: int) -> int:
    x = z3_elt(a)
    y = z3_elt(b)
    return z3_enc((x[0] - y[0]) % 3, (x[1] - y[1]) % 3)


def f2_add_encoded(a: int, b: int, r: int) -> int:
    return (a ^ b) % (1 << r)


def mul_d4(i: int, j: int) -> int:
    """D_4 order 8: element k + 4*e = r^k s^e, s r s = r^{-1}."""
    e1, k1 = divmod(i, 4)
    e2, k2 = divmod(j, 4)
    k = (k1 + (k2 if e1 == 0 else -k2)) % 4
    e = e1 ^ e2
    return k + 4 * e


def mul_q8(i: int, j: int) -> int:
    """Q_8 order 8: elements 0..3 = +1,+i,+j,+k; 4..7 = negatives."""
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


def group_inverse(mul, d: int, a: int) -> int:
    sol = [j for j in range(d) if mul(a, j) == 0 and mul(j, a) == 0]
    if len(sol) != 1:
        raise ValueError("bad group inverse")
    return sol[0]


def check_group_model(mul, d: int) -> dict:
    ident = [a for a in range(d) if all(mul(a, b) == b and mul(b, a) == b for b in range(d))]
    assoc_ok = all(
        mul(mul(a, b), c) == mul(a, mul(b, c))
        for a in range(d) for b in range(d) for c in range(d)
    )
    inv_ok = all(
        len([j for j in range(d) if mul(a, j) == 0 and mul(j, a) == 0]) == 1
        for a in range(d)
    )
    abelian = all(mul(a, b) == mul(b, a) for a in range(d) for b in range(d))
    return {
        "order": d,
        "identity": ident[0] if len(ident) == 1 else None,
        "identity_unique": len(ident) == 1,
        "associative": assoc_ok,
        "inverses": inv_ok,
        "abelian": abelian,
    }


def mod_add_group(n: int):
    def add(a, b):
        return (a + b) % n
    return add


# ---------------------------------------------------------------------------
# Cocycles on F_2^r
# ---------------------------------------------------------------------------


def q_f2_bilinear(a, b, k: int) -> int:
    """Bilinear cocycle q(a,b) = sum_{j<k} a_{2j} b_{2j+1} on F_2^r."""
    s = 0
    for j in range(k):
        s += a[2 * j] * b[2 * j + 1]
    return s % 2


def q_f2_table(k: int, r: int):
    d = 1 << r
    Q = {}
    for a in range(d):
        ab = bits_of(a, r)
        for b in range(d):
            bb = bits_of(b, r)
            Q[(a, b)] = q_f2_bilinear(ab, bb, k)
    return Q


def cocycle_f2_from_bits(bits_vec: int, r: int):
    d = 1 << r
    pairs = [(a, b) for a in range(1, d) for b in range(1, d)]
    Q = {(a, b): 0 for a in range(d) for b in range(d)}
    for i, (a, b) in enumerate(pairs):
        if (bits_vec >> i) & 1:
            Q[(a, b)] = 1
    return Q


def f2_cocycle_equations(r: int):
    d = 1 << r
    pairs = [(a, b) for a in range(1, d) for b in range(1, d)]
    idx = {p: i for i, p in enumerate(pairs)}

    def var(a, b):
        if a == 0 or b == 0:
            return None
        return idx[(a, b)]

    eqs = set()
    for a in range(d):
        for b in range(d):
            for c in range(d):
                mask = 0
                for x, y in ((a, b), (a ^ b, c), (b, c), (a, b ^ c)):
                    ii = var(x, y)
                    if ii is not None:
                        mask ^= 1 << ii
                if mask:
                    eqs.add(mask)
    return pairs, eqs


def f2_cocycle_space(r: int) -> dict:
    pairs, eqs = f2_cocycle_equations(r)
    rank, basis = gf2_rref_nullspace(eqs, len(pairs))
    return {"dim": len(basis), "basis": basis, "rank": rank, "nvars": len(pairs)}


def f2_beta_matrix_from_q(Q, r: int) -> List[List[int]]:
    """Alternating form beta(e_i,e_j)=q(e_i,e_j)+q(e_j,e_i) over GF(2)."""
    d = 1 << r
    M = [[0] * r for _ in range(r)]
    for i in range(r):
        ei = 1 << i
        for j in range(r):
            ej = 1 << j
            M[i][j] = (Q[(ei, ej)] + Q[(ej, ei)]) % 2
    return M


def alternating_rank_counts(r: int) -> dict:
    pairs = [(i, j) for i in range(r) for j in range(i + 1, r)]
    counts = {}
    for mask in range(1 << len(pairs)):
        M = [[0] * r for _ in range(r)]
        for idx, (i, j) in enumerate(pairs):
            bit = (mask >> idx) & 1
            M[i][j] = bit
            M[j][i] = bit
        # rank over GF(2)
        rows = []
        for i in range(r):
            row = 0
            for j in range(r):
                if M[i][j]:
                    row |= 1 << j
            rows.append(row)
        rk = gf2_rank(rows)
        counts[rk] = counts.get(rk, 0) + 1
    return {str(k): counts[k] for k in sorted(counts)}


def beta_rank_from_matrix(M) -> int:
    r = len(M)
    rows = []
    for i in range(r):
        row = 0
        for j in range(r):
            if M[i][j] % 2:
                row |= 1 << j
        rows.append(row)
    return gf2_rank(rows)


def beta_map_linear_rank(r: int) -> dict:
    """Rank/surjectivity of the |GF(2)-linear map q -> beta on Z^2."""
    d = 1 << r
    pairs, eqs = f2_cocycle_equations(r)
    rank_z, basis = gf2_rref_nullspace(eqs, len(pairs))
    idx = {p: i for i, p in enumerate(pairs)}
    beta_pairs = [(i, j) for i in range(r) for j in range(i + 1, r)]
    forms = []
    for (i, j) in beta_pairs:
        row = 0
        for (a, b, sign) in ((1 << i, 1 << j, 1), (1 << j, 1 << i, 1)):
            if a and b:
                row ^= 1 << idx[(a, b)]
        forms.append(row)
    # rank of images of the cocycle basis
    images = []
    for v in basis:
        img = 0
        for k, form in enumerate(forms):
            if bin(form & v).count("1") % 2:
                img |= 1 << k
        images.append(img)
    rank_map = gf2_rank(images)
    return {
        "cocycle_dim": len(basis),
        "alt_dim": len(forms),
        "map_rank": rank_map,
        "surjective": rank_map == len(forms),
        "kernel_dim": len(basis) - rank_map,
        "kernel_size": 1 << (len(basis) - rank_map),
        "cocycle_count": 1 << len(basis),
    }


def enumerate_f2_cocycles(r: int):
    info = f2_cocycle_space(r)
    basis = info["basis"]
    out = []
    for mask in range(1 << len(basis)):
        v = 0
        for j, b in enumerate(basis):
            if (mask >> j) & 1:
                v ^= b
        out.append(cocycle_f2_from_bits(v, r))
    return out


def lu_q_i_solutions_r2(cocycles):
    """Exact Q(i) diagonal-unitary certificates tau(a)=i^{t(a)} for beta=0 cocycles."""
    d = 4
    records = []
    for Q in cocycles:
        beta0 = all((Q[(a, b)] + Q[(b, a)]) % 2 == 0 for a in range(d) for b in range(d))
        sol = None
        for ts in product(range(4), repeat=3):
            t = [0] + list(ts)
            if all((t[a] + t[b] - t[a ^ b] - 2 * Q[(a, b)]) % 4 == 0
                   for a in range(d) for b in range(d)):
                sol = t
                break
        records.append({
            "q_bits": [[a, b, Q[(a, b)]] for a in range(1, d) for b in range(1, d)],
            "beta_zero": beta0,
            "tau_exponents_mod4": sol,
            "phase_in_Q_i": sol is not None,
        })
    return records


# ---------------------------------------------------------------------------
# Tensors: 4-party T and 3-party A
# ---------------------------------------------------------------------------

Tensor = Dict[Tuple[int, ...], Any]


def tensor_T_f2(r: int, k: int) -> Tensor:
    d = 1 << r
    Q = q_f2_table(k, r)
    T = {}
    for a in range(d):
        for b in range(d):
            c = a ^ b
            T[(a, b, c, c)] = Fraction(-1) if Q[(a, b)] else Fraction(1)
    return T


def tensor_A_f2(r: int, k: int) -> Tensor:
    d = 1 << r
    Q = q_f2_table(k, r)
    T = {}
    for a in range(d):
        for b in range(d):
            c = a ^ b
            T[(a, b, c)] = Fraction(-1) if Q[(a, b)] else Fraction(1)
    return T


def tensor_T_cyclic4() -> Tensor:
    T = {}
    for a in range(4):
        for b in range(4):
            c = (a + b) % 4
            T[(a, b, c, c)] = Fraction(1)
    return T


def tensor_A_cyclic4() -> Tensor:
    T = {}
    for a in range(4):
        for b in range(4):
            c = (a + b) % 4
            T[(a, b, c)] = Fraction(1)
    return T


def q_z3(a: int, b: int) -> int:
    """Bilinear F_3 cocycle q(a,b)=a0*b1 mod 3 on Z_3^2."""
    aa = z3_elt(a)
    bb = z3_elt(b)
    return (aa[0] * bb[1]) % 3


def tensor_T_z3(nondeg: bool) -> Tensor:
    T = {}
    for a in range(9):
        for b in range(9):
            c = z3_add_encoded(a, b)
            ph = z3_pow(q_z3(a, b) if nondeg else 0)
            T[(a, b, c, c)] = ph
    return T


def tensor_A_z3(nondeg: bool) -> Tensor:
    T = {}
    for a in range(9):
        for b in range(9):
            c = z3_add_encoded(a, b)
            ph = z3_pow(q_z3(a, b) if nondeg else 0)
            T[(a, b, c)] = ph
    return T


def tensor_T_nonabelian(mul, inv, d: int) -> Tensor:
    T = {}
    for a in range(d):
        for b in range(d):
            g = mul(a, b)
            T[(a, b, g, inv[g])] = Fraction(1)
    return T


def tensor_A_nonabelian(mul, d: int) -> Tensor:
    T = {}
    for a in range(d):
        for b in range(d):
            T[(a, b, mul(a, b))] = Fraction(1)
    return T


def tensor_power_support_check_T(T: Tensor, dim1: int) -> dict:
    """Build T (x) T (labels x + dim1*y) and verify support is nondegenerate product."""
    out = {}
    for k1, v1 in T.items():
        for k2, v2 in T.items():
            key = tuple(k1[i] + dim1 * k2[i] for i in range(4))
            out[key] = out.get(key, 0) + v1 * v2
    nonzero = {k: v for k, v in out.items() if v != 0}
    # crossing flattening {0,2} vs {1,3}: check unique right key per left key
    byleft = defaultdict(set)
    for key in nonzero:
        lk = (key[0], key[2])
        rk = (key[1], key[3])
        byleft[lk].add(rk)
    injective = all(len(v) == 1 for v in byleft.values())
    return {
        "support_count": len(nonzero),
        "expected_support": len(T) ** 2,
        "distinct_keys": len(out) == len(T) ** 2,
        "crossing_unique_right_per_left": injective,
        "crossing_left_keys": len(byleft),
        "all_coefficients_nonzero": len(nonzero) == len(out),
    }


# ---------------------------------------------------------------------------
# Cut spectral profiles (balanced / concise / connected / flatness)
# ---------------------------------------------------------------------------


def _party_positions(mask: int, arity: int):
    return [i for i in range(arity) if (mask >> i) & 1]


def _project(key, positions):
    return tuple(key[i] for i in positions)


def gram_cut_profile(terms: Tensor, dims: Sequence[int], mask: int, field: str) -> dict:
    """Exact reduced-density Gram rank/flatness on labelled cut ``mask``.

    The unreduced Gram matrix K on the left party set A is
    K[x,y] = sum_r T[x,r] conj(T[y,r]).  It is decomposed by connected
    components of left keys sharing right keys; each component matrix is
    handled exactly over the declared field.
    """
    arity = len(dims)
    left_pos = _party_positions(mask, arity)
    right_pos = [i for i in range(arity) if i not in left_pos]
    byright = defaultdict(dict)
    left_keys = set()
    for key, val in terms.items():
        lk = _project(key, left_pos)
        rk = _project(key, right_pos)
        left_keys.add(lk)
        if lk in byright[rk]:
            byright[rk][lk] = add_field(byright[rk][lk], val, field)
        else:
            byright[rk][lk] = val

    parent = {x: x for x in left_keys}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(x, y):
        rx, ry = find(x), find(y)
        if rx != ry:
            parent[ry] = rx

    for rk, mp in byright.items():
        ks = sorted(mp.keys())
        for x in ks[1:]:
            union(ks[0], x)

    comps = defaultdict(list)
    for x in left_keys:
        comps[find(x)].append(x)

    norm_sq = zero_field(field)
    for v in terms.values():
        norm_sq = add_field(norm_sq, mul_field(v, conj_field(v, field), field), field)

    dim_left = 1
    for p in left_pos:
        dim_left *= dims[p]
    dims_right = 1
    for p in right_pos:
        dims_right *= dims[p]

    block_ranks = []
    block_traces = []
    block_cs = []
    flat_ok_all = True
    total_trace = zero_field(field)
    rank_total = 0
    zero_mult = dim_left - len(left_keys)

    for root in sorted(comps.keys()):
        comp = sorted(comps[root])
        idx = {x: i for i, x in enumerate(comp)}
        n = len(comp)
        K = [[zero_field(field) for _ in range(n)] for _ in range(n)]
        for rk, mp in byright.items():
            ks = [x for x in mp.keys() if x in idx]
            for x in ks:
                for y in ks:
                    K[idx[x]][idx[y]] = add_field(
                        K[idx[x]][idx[y]],
                        mul_field(mp[x], conj_field(mp[y], field), field),
                        field,
                    )
        rk_block = rank_field(K, field)
        block_ranks.append(rk_block)
        rank_total += rk_block
        tr = zero_field(field)
        for i in range(n):
            tr = add_field(tr, K[i][i], field)
        block_traces.append(tr)
        total_trace = add_field(total_trace, tr, field)
        if rk_block > 0:
            # verify K^2 = (tr/rk) K exactly in the declared field
            c = div_field(tr, scalar_field(rk_block, field), field)
            K2 = [[zero_field(field) for _ in range(n)] for _ in range(n)]
            for i in range(n):
                for j in range(n):
                    acc = zero_field(field)
                    for t in range(n):
                        acc = add_field(acc, mul_field(K[i][t], K[t][j], field), field)
                    K2[i][j] = acc
            flat_here = True
            for i in range(n):
                for j in range(n):
                    rhs = mul_field(c, K[i][j], field)
                    if not is_zero_field(sub_field(K2[i][j], rhs, field), field):
                        flat_here = False
                        break
                if not flat_here:
                    break
            if not flat_here:
                flat_ok_all = False
            block_cs.append(c)

    rank = rank_total
    zero_mult = dim_left - rank
    trace_eq_norm_sq = is_zero_field(sub_field(total_trace, norm_sq, field), field)
    flat = False
    normalized_eig = None
    if rank > 0 and flat_ok_all and trace_eq_norm_sq:
        target_c = div_field(norm_sq, scalar_field(rank, field), field)
        same_c = all(
            is_zero_field(sub_field(c, target_c, field), field) for c in block_cs
        )
        flat = bool(same_c)
        if flat:
            normalized_eig = "1/%d" % rank
    return {
        "mask": mask,
        "left_parties": left_pos,
        "dim_left": dim_left,
        "rank": rank,
        "flat": flat,
        "normalized_nonzero_eigenvalue": normalized_eig,
        "zero_multiplicity": zero_mult,
        "component_count": len(comps),
        "block_ranks": sorted(block_ranks),
        "flat_square_identity_ok": bool(flat_ok_all),
        "trace_equals_norm_sq": bool(trace_eq_norm_sq),
    }


def full_labelled_cut_report(terms: Tensor, dims: Sequence[int], field: str = "Q") -> dict:
    """All labelled nontrivial cuts (complement spectra equal for pure states)."""
    arity = len(dims)
    full = (1 << arity) - 1
    out = {}
    for mask in range(1, full):
        pc = bin(mask).count("1")
        if pc > arity // 2:
            comp_mask = full ^ mask
            rep = gram_cut_profile(terms, dims, comp_mask, field)
            rep = dict(rep)
            rep["mask"] = mask
            rep["computed_on_complement_mask"] = comp_mask
        else:
            rep = gram_cut_profile(terms, dims, mask, field)
            rep["computed_on_complement_mask"] = None
        out[str(mask)] = rep
    complement_ok = True
    for mask in range(1, full):
        comp = full ^ mask
        a = out[str(mask)]
        b = out[str(comp)]
        if a["rank"] != b["rank"] or a["flat"] != b["flat"]:
            complement_ok = False
        if a["flat"] and a["normalized_nonzero_eigenvalue"] != b["normalized_nonzero_eigenvalue"]:
            complement_ok = False
    return {
        "arity": arity,
        "cuts": out,
        "complement_pair_consistent": complement_ok,
    }


def balanced_concise_connected_report(report: dict, dims: Sequence[int]) -> dict:
    cuts = report["cuts"]
    arity = len(dims)
    full = (1 << arity) - 1
    singleton_ok = True
    balanced = True
    concise = True
    for p in range(arity):
        mask = 1 << p
        c = cuts[str(mask)]
        if c["rank"] != dims[p]:
            concise = False
        if not (c["flat"] and c["normalized_nonzero_eigenvalue"] == "1/%d" % dims[p]):
            balanced = False
            singleton_ok = False
    connected = True
    for m in range(1, full):
        if cuts[str(m)]["rank"] <= 1:
            connected = False
    return {
        "balanced": bool(balanced),
        "concise": bool(concise),
        "connected": bool(connected),
        "all_singleton_flat_rank_d": bool(singleton_ok),
    }


def canonical_masks(arity: int):
    full = (1 << arity) - 1
    return [m for m in range(1, full) if m & 1]


def profile_rank_signature(report: dict, canonical_only: bool = True):
    arity = report["arity"]
    full = (1 << arity) - 1
    if canonical_only:
        masks = canonical_masks(arity)
    else:
        masks = list(range(1, full))
    return [report["cuts"][str(m)]["rank"] for m in masks]


# ---------------------------------------------------------------------------
# Partial transpose invariants
# ---------------------------------------------------------------------------


def tensor_coeff_dict_T(terms: Tensor, field: str) -> dict:
    coeff = {}
    for key, v in terms.items():
        coeff[(key[0], key[1])] = v
    return coeff


def pt_matrix_direct_rational(terms: Tensor, d: int):
    """Full partial-transpose matrix of rho_{01}, party 1 transposed (Q entries)."""
    # map (party0, party1) -> (party2, party3, coeff) for support terms
    table = {}
    for key, v in terms.items():
        table[(key[0], key[1])] = (key[2], key[3], Fraction(v))
    N = d * d

    def idx(a, b):
        return a * d + b

    P = [[Fraction(0)] * N for _ in range(N)]
    for a in range(d):
        for b in range(d):
            for ap in range(d):
                for bp in range(d):
                    e1 = table.get((a, bp))
                    e2 = table.get((ap, b))
                    if e1 is not None and e2 is not None:
                        if e1[0] == e2[0] and e1[1] == e2[1]:
                            P[idx(a, b)][idx(ap, bp)] = e1[2] * e2[2]
    return P


def pt_rank_direct_rational(terms: Tensor, d: int) -> int:
    return rank_fraction(pt_matrix_direct_rational(terms, d))


def pt_rank_block_abelian(terms: Tensor, d: int, add, field: str = "Q") -> dict:
    """Block formula for abelian G: block r=b-a, size d; sum of exact ranks."""
    coeff = tensor_coeff_dict_T(terms, field)
    block_ranks = []
    for r in range(d):
        M = [[zero_field(field) for _ in range(d)] for _ in range(d)]
        for a in range(d):
            b = add(a, r)
            for ap in range(d):
                bp = add(ap, r)
                if (a, bp) in coeff and (ap, b) in coeff:
                    M[a][ap] = mul_field(coeff[(a, bp)], conj_field(coeff[(ap, b)], field), field)
        block_ranks.append(rank_field(M, field))
    return {
        "block_ranks": block_ranks,
        "pt_rank": sum(block_ranks),
        "block_count": d,
    }


# ---------------------------------------------------------------------------
# Twisted group algebras: associativity, centre, explicit representations
# ---------------------------------------------------------------------------


def algebra_alpha_table_f2(r: int, k: int):
    d = 1 << r
    Q = q_f2_table(k, r)
    return [[Fraction(-1) if Q[(a, b)] else Fraction(1) for b in range(d)] for a in range(d)]


def algebra_alpha_table_z3(nondeg: bool):
    d = 9
    return [[z3_pow(q_z3(a, b) if nondeg else 0) for b in range(d)] for a in range(d)]


def algebra_associativity(alpha, mul, d: int, field: str) -> dict:
    triples = 0
    violations = 0
    for a in range(d):
        for b in range(d):
            ab = mul(a, b)
            for c in range(d):
                triples += 1
                lhs = mul_field(alpha[a][b], alpha[ab][c], field)
                rhs = mul_field(alpha[b][c], alpha[a][mul(b, c)], field)
                if not is_zero_field(sub_field(lhs, rhs, field), field):
                    violations += 1
    return {"triples": triples, "violations": violations}


def algebra_center_dimension(alpha, mul, d: int, field: str) -> dict:
    """Centre of C^alpha[G]: solve z e_b = e_b z for all b (unknowns c_a)."""
    rows = []
    for b in range(d):
        for g in range(d):
            row = [zero_field(field) for _ in range(d)]
            # left: sum_{a: a*b = g} c_a alpha(a,b)
            for a in range(d):
                if mul(a, b) == g:
                    row[a] = add_field(row[a], alpha[a][b], field)
            # right: sum_{a: b*a = g} c_a alpha(b,a)
            for a in range(d):
                if mul(b, a) == g:
                    row[a] = sub_field(row[a], alpha[b][a], field)
            if any(not is_zero_field(x, field) for x in row):
                rows.append(row)
    rk = rank_field(rows, field)
    return {"equation_rows": len(rows), "constraint_rank": rk, "center_dim": d - rk}


def verify_abelian_trivial_characters(d: int, add, field: str, chars: List[List[Any]]) -> dict:
    """Verify there are d distinct multiplicative characters into the field."""
    checks = 0
    violations = 0
    for chi in chars:
        for a in range(d):
            for b in range(d):
                checks += 1
                lhs = mul_field(chi[a], chi[b], field)
                rhs = chi[add(a, b)]
                if not is_zero_field(sub_field(lhs, rhs, field), field):
                    violations += 1
    distinct = len({tuple(elem_str(x, field) for x in chi) for chi in chars})
    return {
        "character_count": len(chars),
        "distinct_characters": distinct,
        "product_checks": checks,
        "violations": violations,
    }


def f2_character_table(r: int):
    d = 1 << r
    chars = []
    for k in range(d):
        row = []
        for a in range(d):
            parity = bin(a & k).count("1") % 2
            row.append(Fraction(-1) if parity else Fraction(1))
        chars.append(row)
    return chars


def z3_character_table():
    d = 9
    chars = []
    for k in range(d):
        kk = z3_elt(k)
        row = []
        for a in range(d):
            aa = z3_elt(a)
            exp = (kk[0] * aa[0] + kk[1] * aa[1]) % 3
            row.append(z3_pow(exp))
        chars.append(row)
    return chars


def mat2_mul(A, B):
    return [
        [A[0][0] * B[0][0] + A[0][1] * B[1][0], A[0][0] * B[0][1] + A[0][1] * B[1][1]],
        [A[1][0] * B[0][0] + A[1][1] * B[1][0], A[1][0] * B[0][1] + A[1][1] * B[1][1]],
    ]


def pauli_2x2(a0: int, a1: int):
    """P(a0,a1) = X^{a1} Z^{a0}: P(a)P(b) = (-1)^{a0 b1} P(a+b)."""
    X = [[Fraction(0), Fraction(1)], [Fraction(1), Fraction(0)]]
    Z = [[Fraction(1), Fraction(0)], [Fraction(0), Fraction(-1)]]
    I = [[Fraction(1), Fraction(0)], [Fraction(0), Fraction(1)]]
    A = X if a1 else I
    B = Z if a0 else I
    # multiply A*B (signed permutation matrices)
    out = [[Fraction(0), Fraction(0)], [Fraction(0), Fraction(0)]]
    for i in range(2):
        for j in range(2):
            out[i][j] = A[i][0] * B[0][j] + A[i][1] * B[1][j]
    return out


def verify_f2_pauli_rep(r: int, k: int, central_blocks: int = 0) -> dict:
    """Verify the explicit Wedderburn block representation for F_2^r, k<=2.

    k=0: characters (handled elsewhere).
    k=1: M_2(C) tensor C^{2^{r-2}} (central bits a2..a_{r-1}).
    k=2: M_4(C) for r=4 (two independent Pauli pairs).
    """
    d = 1 << r
    Q = q_f2_table(k, r)
    if k == 1:
        block_signs = []
        for mask in range(1 << (r - 2)):
            block_signs.append([(mask >> j) & 1 for j in range(r - 2)])
        checks = 0
        violations = 0
        for signs in block_signs:
            for a in range(d):
                ab = bits_of(a, r)
                for b in range(d):
                    bb = bits_of(b, r)
                    c = a ^ b
                    cb = bits_of(c, r)
                    pa = pauli_2x2(ab[0], ab[1])
                    pb = pauli_2x2(bb[0], bb[1])
                    pc = pauli_2x2(cb[0], cb[1])
                    lhs0 = mat2_mul(pa, pb)
                    sgn_a = sum(signs[j] * ab[j + 2] for j in range(r - 2)) % 2
                    sgn_b = sum(signs[j] * bb[j + 2] for j in range(r - 2)) % 2
                    sgn_c = sum(signs[j] * cb[j + 2] for j in range(r - 2)) % 2
                    alpha = -1 if Q[(a, b)] else 1
                    sgn_l = -1 if (sgn_a + sgn_b) % 2 else 1
                    sgn_r = (-1 if sgn_c % 2 else 1) * alpha
                    for i in range(2):
                        for j in range(2):
                            checks += 1
                            lhs = sgn_l * lhs0[i][j]
                            rhs = sgn_r * pc[i][j]
                            if lhs != rhs:
                                violations += 1
        return {
            "kind": "M_2^{oplus %d}" % len(block_signs),
            "blocks": len(block_signs),
            "matrix_size": 2,
            "product_entry_checks": checks,
            "violations": violations,
        }
    if k == 2 and r == 4:
        def p4(a):
            ab = bits_of(a, 4)
            A = pauli_2x2(ab[0], ab[1])
            B = pauli_2x2(ab[2], ab[3])
            out = [[Fraction(0)] * 4 for _ in range(4)]
            for i in range(2):
                for j in range(2):
                    for kk in range(2):
                        for ll in range(2):
                            out[2 * i + kk][2 * j + ll] = A[i][j] * B[kk][ll]
            return out
        mats = [p4(a) for a in range(d)]
        checks = 0
        violations = 0
        for a in range(d):
            for b in range(d):
                c = a ^ b
                lhs = [[Fraction(0)] * 4 for _ in range(4)]
                for i in range(4):
                    for j in range(4):
                        s = Fraction(0)
                        for t in range(4):
                            s += mats[a][i][t] * mats[b][t][j]
                        lhs[i][j] = s
                alpha = -1 if Q[(a, b)] else 1
                for i in range(4):
                    for j in range(4):
                        checks += 1
                        if lhs[i][j] != alpha * mats[c][i][j]:
                            violations += 1
        vecs = []
        for M in mats:
            vecs.append([M[i][j] for i in range(4) for j in range(4)])
        span_rank = rank_fraction(vecs)
        return {
            "kind": "M_4(C)",
            "blocks": 1,
            "matrix_size": 4,
            "product_entry_checks": checks,
            "violations": violations,
            "basis_matrix_rank": span_rank,
        }
    raise ValueError("unsupported k/r")


def verify_z3_nondeg_rep() -> dict:
    """Explicit M_3(C) representation over Q(zeta_3) for Z_3^2 nondegenerate cocycle."""
    d = 3
    # X shift, Z clock diag(1,zeta^{-1},zeta^{-2}) so XZ = zeta ZX
    X = [[Z3_ZERO] * 3 for _ in range(3)]
    for j in range(3):
        X[(j + 1) % 3][j] = Z3_ONE
    Z = [[Z3_ZERO] * 3 for _ in range(3)]
    for j in range(3):
        Z[j][j] = z3_pow(-j)
    def matmul3(A, B):
        out = [[Z3_ZERO] * 3 for _ in range(3)]
        for i in range(3):
            for j in range(3):
                acc = Z3_ZERO
                for t in range(3):
                    acc = z3_add(acc, z3_mul(A[i][t], B[t][j]))
                out[i][j] = acc
        return out
    def matpow(M, e):
        R = [[Z3_ZERO] * 3 for _ in range(3)]
        for j in range(3):
            R[j][j] = Z3_ONE
        for _ in range(e % 3):
            R = matmul3(R, M)
        return R
    mats = []
    for a in range(9):
        a0, a1 = z3_elt(a)
        # P(a) = Z^{a1} X^{a0}
        mats.append(matmul3(matpow(Z, a1), matpow(X, a0)))
    checks = 0
    violations = 0
    for a in range(9):
        for b in range(9):
            c = z3_add_encoded(a, b)
            lhs = matmul3(mats[a], mats[b])
            alpha = z3_pow(q_z3(a, b))
            for i in range(3):
                for j in range(3):
                    checks += 1
                    rhs = z3_mul(alpha, mats[c][i][j])
                    if z3_sub(lhs[i][j], rhs) != Z3_ZERO:
                        violations += 1
    vecs = []
    for M in mats:
        vecs.append([M[i][j] for i in range(3) for j in range(3)])
    span_rank = rank_qz3(vecs)
    return {
        "kind": "M_3(C)",
        "blocks": 1,
        "matrix_size": 3,
        "product_entry_checks": checks,
        "violations": violations,
        "basis_matrix_rank": span_rank,
    }


def alder_strassen_window(dim_a: int, center_dim: int, kind: str) -> dict:
    lower = 2 * dim_a - center_dim
    if kind == "C^d":
        upper = dim_a
        exact = True
    elif kind.startswith("M_2^{oplus"):
        blocks = int(kind.split("oplus ")[1].rstrip("}"))
        upper = 7 * blocks
        exact = True
    elif kind == "C^4+M_2":
        upper = 4 + 7
        exact = True
    elif kind == "M_3":
        upper = 27
        exact = False
    elif kind == "M_4":
        upper = 49
        exact = False
    else:
        upper = None
        exact = False
    out = {
        "dimension": dim_a,
        "center_dimension_max_ideals": center_dim,
        "alder_strassen_lower": lower,
        "upper": upper,
        "exact": bool(exact and upper == lower),
    }
    return out


# ---------------------------------------------------------------------------
# Fourier (Walsh/character basis) diagnostic
# ---------------------------------------------------------------------------


def fourier_support_f2(terms: Tensor, r: int) -> dict:
    d = 1 << r
    # character table
    chars = f2_character_table(r)
    support = 0
    mags = {}
    signed = {}
    for x0 in range(d):
        for x1 in range(d):
            for x2 in range(d):
                for x3 in range(d):
                    total = 0
                    for (a, b, c, d4), v in terms.items():
                        # Walsh characters; d4=c in this support
                        sign = (
                            (-1 if chars[x0][a] == -1 else 1)
                            * (-1 if chars[x1][b] == -1 else 1)
                            * (-1 if chars[x2][c] == -1 else 1)
                            * (-1 if chars[x3][d4] == -1 else 1)
                        )
                        total += int(v) * sign
                    if total != 0:
                        support += 1
                        key = str(abs(total))
                        mags[key] = mags.get(key, 0) + 1
                        skey = str(total)
                        signed[skey] = signed.get(skey, 0) + 1
    return {
        "support": support,
        "coefficient_abs_magnitudes": mags,
        "coefficient_value_counts": signed,
    }


def fourier_support_z3(terms: Tensor, nondeg: bool) -> dict:
    d = 9
    # precompute character exponent chi_x(a) = x . a (mod 3) for x,a in Z_3^2
    chi_exp = [[0] * d for _ in range(d)]
    for x in range(d):
        xx = z3_elt(x)
        for a in range(d):
            aa = z3_elt(a)
            chi_exp[x][a] = (xx[0] * aa[0] + xx[1] * aa[1]) % 3
    term_list = []
    for (a, b, c, d4), v in terms.items():
        # exponent of the coefficient v: q or 0
        qexp = q_z3(a, b) if nondeg else 0
        term_list.append((a, b, c, d4, qexp))
    support = 0
    mags = {}
    for x0 in range(d):
        for x1 in range(d):
            for x2 in range(d):
                for x3 in range(d):
                    counts = [0, 0, 0]
                    for a, b, c, d4, qexp in term_list:
                        exp = (
                            qexp + chi_exp[x0][a] + chi_exp[x1][b]
                            + chi_exp[x2][c] + chi_exp[x3][d4]
                        ) % 3
                        counts[exp] += 1
                    tot = Z3_ZERO
                    for e in range(3):
                        if counts[e]:
                            tot = z3_add(tot, z3_mul((Fraction(counts[e]), Fraction(0)), z3_pow(e)))
                    if tot != Z3_ZERO:
                        support += 1
                        key = elem_str(tot, "QZ3")
                        mags[key] = mags.get(key, 0) + 1
    return {"support": support, "coefficient_values": mags}


# ---------------------------------------------------------------------------
# Exact radical cube-root brackets and monomial constants
# ---------------------------------------------------------------------------


def integer_cube_bracket(num: int, den: int, scale: int = 10 ** 6):
    """Find a with (a/scale)^3 <= num/den < ((a+1)/scale)^3 by integer search."""
    # compare (a/scale)^3 <= num/den  <=>  den*a^3 <= num*scale^3
    target = num * (scale ** 3)

    def ok(a):
        return den * (a ** 3) <= target

    lo, hi = 0, scale * 100
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if ok(mid):
            lo = mid
        else:
            hi = mid - 1
    return {
        "a": lo,
        "b": lo + 1,
        "lower": "%d/%d" % (lo, scale),
        "upper": "%d/%d" % (lo + 1, scale),
        "lower_certificate": "%d * %d^3 <= %d * %d^3" % (den, lo, num, scale),
        "upper_certificate": "%d * %d^3 > %d * %d^3" % (den, lo + 1, num, scale),
    }


def monomial_constants_report() -> dict:
    # c_r = 2^{r H_2(1/3)}; c_r^3 = 2^{3r(log2 3 - 2/3)} = 3^{3r} / 2^{2r}
    out = {}
    for r in range(1, 5):
        num = 3 ** (3 * r)
        den = 2 ** (2 * r)
        br = integer_cube_bracket(num, den)
        upper = 1 << r
        out[str(r)] = {
            "c_cubed_num": num,
            "c_cubed_den": den,
            "cube_bracket": br,
            "local_dimension_upper": upper,
            "c_less_than_upper": num < (upper ** 3) * den,
        }
    # exact rational r=3
    out["3"]["exact_rational"] = "27/4"
    return out


def class_k_log2_rank_sums(r: int) -> dict:
    # canonical ranks [d,d,d^2,d,d^2,d,d] with d=2^r: exponents [r,r,2r,r,2r,r,r]
    exps = [r, r, 2 * r, r, 2 * r, r, r]
    return {
        "r": r,
        "canonical_exponents": exps,
        "uniform_all_7": frac_str(Fraction(sum(exps), 7)),
        "uniform_three_2_2": frac_str(Fraction(exps[2] + exps[4] + exps[1], 3)),
        "uniform_four_singletons": frac_str(Fraction(r)),
        "laminar_pair_0_and_01": frac_str(Fraction(exps[0] + exps[1], 2)),
    }


# ---------------------------------------------------------------------------
# Exhaustive n=1 monomial box maxima for tiny abelian groups (bounded caps)
# ---------------------------------------------------------------------------


def monomial_box_max_n1_f2(r: int) -> dict:
    """Exact maximum coordinate box diagonal size for T_{F_2^r,trivial} at n=1."""
    d = 1 << r
    support = set()
    for a in range(d):
        for b in range(d):
            c = a ^ b
            support.add((a, b, c, c))
    best = 0
    boxes = 0
    valid = 0
    # enumerate all subsets of each party; cap only for r<=2
    if d > 4:
        raise ValueError("cap: exhaustive subsets only for d<=4")
    substs = [range(1 << d) for _ in range(4)]
    for s1 in substs[0]:
        A = [i for i in range(d) if (s1 >> i) & 1]
        if not A:
            continue
        for s2 in substs[1]:
            B = [i for i in range(d) if (s2 >> i) & 1]
            if not B:
                continue
            for s3 in substs[2]:
                C = [i for i in range(d) if (s3 >> i) & 1]
                if not C:
                    continue
                for s4 in substs[3]:
                    D = [i for i in range(d) if (s4 >> i) & 1]
                    if not D:
                        continue
                    boxes += 1
                    inside = [t for t in support if t[0] in A and t[1] in B and t[2] in C and t[3] in D]
                    # projections size equal count => matching
                    if not inside:
                        continue
                    if (len({t[0] for t in inside}) == len(inside)
                            and len({t[1] for t in inside}) == len(inside)
                            and len({t[2] for t in inside}) == len(inside)
                            and len({t[3] for t in inside}) == len(inside)):
                        valid += 1
                        if len(inside) > best:
                            best = len(inside)
    return {"d": d, "boxes_enumerated": boxes, "valid_matching_boxes": valid, "max_size": best}


def verify_cyclic4_characters() -> dict:
    """Characters chi_k(a)=i^{k*a} over Q(i) represented by exponent mod 4."""
    checks = 0
    violations = 0
    distinct = set()
    for k in range(4):
        row = [(k * a) % 4 for a in range(4)]
        distinct.add(tuple(row))
        for a in range(4):
            for b in range(4):
                checks += 1
                lhs = (row[a] + row[b]) % 4
                rhs = row[(a + b) % 4]
                if lhs != rhs:
                    violations += 1
    return {
        "character_count": 4,
        "distinct_characters": len(distinct),
        "product_checks": checks,
        "violations": violations,
        "ring": "Q(i), exponent mod 4",
    }


def lu_q_i_cocycle_classes_r2(cocycles) -> dict:
    """Explicit Q(i) diagonal-unitary reduction of all 16 F_2^2 cocycles to base representatives."""
    d = 4
    q_triv = {(a, b): 0 for a in range(d) for b in range(d)}
    q_pauli = q_f2_table(1, 2)
    records = []
    for Q in cocycles:
        M = f2_beta_matrix_from_q(Q, 2)
        br = beta_rank_from_matrix(M)
        base = q_pauli if br != 0 else q_triv
        sol = None
        for ts in product(range(4), repeat=3):
            t = [0] + list(ts)
            if all((t[a] + t[b] - t[a ^ b] - 2 * ((Q[(a, b)] + base[(a, b)]) % 2)) % 4 == 0
                   for a in range(d) for b in range(d)):
                sol = t
                break
        records.append({
            "beta_rank": br,
            "base": "pauli" if br != 0 else "trivial",
            "tau_exponents_mod4": sol,
            "ok": sol is not None,
        })
    return {
        "records": records,
        "total": len(records),
        "solved": sum(1 for r in records if r["ok"]),
        "by_beta_rank": {
            "0": sum(1 for r in records if r["beta_rank"] == 0),
            "2": sum(1 for r in records if r["beta_rank"] == 2),
        },
    }
