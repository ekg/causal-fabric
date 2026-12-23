"""Exact-arithmetic core for the Round-17 Wave-7 lane `round17_k4_subrank`.

Owned paths: ``experiments/round17_k4_subrank/`` and
``tests/test_round17_k4_subrank.py``.  No floating point, no randomness, no
wall clock and no sibling-lane import enters this module.

Arithmetic fields used:

* Python integers and ``fractions.Fraction``;
* the Gaussian rationals ``Q(i)``, represented as pairs ``(re, im)`` of
  ``Fraction`` objects (needed for the Q8 Wedderburn/irrep certificate and
  the complex-flavoured twist structures; the D4 certificate is rational).

All finite computations here are exact certificates of finite identities and
rank/ordering statements.  Bounded finite checks never prove an unbounded or
asymptotic statement: the asymptotic statements in ``notes.md`` rest on
symbolic proofs in this lane plus named external theorems with exact
versions / theorem numbers recorded in ``sections.py``.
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
        return (Fraction(a[0]), Fraction(b if b else a[1]))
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


def q_is_zero(x: QI) -> bool:
    return x[0] == 0 and x[1] == 0


def q_inv(x: QI) -> QI:
    n = x[0] * x[0] + x[1] * x[1]
    if n == 0:
        raise ZeroDivisionError("zero Gaussian rational")
    return (x[0] / n, -x[1] / n)


def q_str(x: QI) -> str:
    a, b = x
    if b == 0:
        return str(a)
    if a == 0:
        return "%si" % (b,)
    return "%s%+si" % (a, b)


Tensor = Dict[Tuple[int, ...], QI]


def t_from_int(d: Dict[Tuple[int, ...], int]) -> Tensor:
    return {k: qi(v) for k, v in d.items() if v != 0}


def t_from_qi(d: Dict[Tuple[int, ...], QI]) -> Tensor:
    return {k: v for k, v in d.items() if not q_is_zero(v)}


def t_support(T: Tensor) -> int:
    return len(T)


def t_scale(T: Tensor, c: QI) -> Tensor:
    return t_from_qi({k: q_mul(v, c) for k, v in T.items()})


def t_square(T: Tensor, dims: Sequence[int]) -> Tuple[Tensor, Tuple[int, ...]]:
    """Kronecker square of a 4-party tensor with local basis label i*d+j."""
    out: Dict[Tuple[int, ...], QI] = {}
    for k1, v1 in T.items():
        for k2, v2 in T.items():
            nk = tuple(dims[t] * k1[t] + k2[t] for t in range(len(dims)))
            out[nk] = q_add(out.get(nk, Q0), q_mul(v1, v2))
    return t_from_qi(out), tuple(d * d for d in dims)


# ---------------------------------------------------------------------------
# Exact linear algebra over Q(i) (small matrices only)
# ---------------------------------------------------------------------------

def rank_qi(rows: Sequence[Sequence[QI]]) -> int:
    A = [list(r) for r in rows]
    if not A:
        return 0
    m, n = len(A), len(A[0])
    r = 0
    for c in range(n):
        if r >= m:
            break
        piv = None
        for i in range(r, m):
            if not q_is_zero(A[i][c]):
                piv = i
                break
        if piv is None:
            continue
        A[r], A[piv] = A[piv], A[r]
        inv = q_inv(A[r][c])
        A[r] = [q_mul(x, inv) for x in A[r]]
        for i in range(m):
            if i != r and not q_is_zero(A[i][c]):
                f = A[i][c]
                A[i] = [q_sub(x, q_mul(f, y)) for x, y in zip(A[i], A[r])]
        r += 1
    return r


def nullspace_qi(rows: Sequence[Sequence[int]]) -> Tuple[int, List[List[Fraction]], int]:
    """Exact rational nullspace of an integer matrix: (dim, basis, rank)."""
    A = [[Fraction(x) for x in r] for r in rows]
    if not A:
        return 0, [], 0
    m, n = len(A), len(A[0])
    pivots: List[int] = []
    r = 0
    for c in range(n):
        if r >= m:
            break
        piv = None
        for i in range(r, m):
            if A[i][c] != 0:
                piv = i
                break
        if piv is None:
            continue
        A[r], A[piv] = A[piv], A[r]
        inv = Fraction(1) / A[r][c]
        A[r] = [x * inv for x in A[r]]
        for i in range(m):
            if i != r and A[i][c] != 0:
                f = A[i][c]
                A[i] = [x - f * y for x, y in zip(A[i], A[r])]
        pivots.append(c)
        r += 1
    free = [c for c in range(n) if c not in pivots]
    basis = []
    for fc in free:
        v = [Fraction(0)] * n
        v[fc] = Fraction(1)
        for ri, pc in enumerate(pivots):
            v[pc] = -A[ri][fc]
        basis.append(v)
    return len(free), basis, r


# ---------------------------------------------------------------------------
# Declared tensor catalog (definitions copied as data from committed lanes;
# no sibling import)
# ---------------------------------------------------------------------------

def gf4_mul(a: int, b: int) -> int:
    a0, a1 = a & 1, (a >> 1) & 1
    b0, b1 = b & 1, (b >> 1) & 1
    c0 = a0 * b0
    c1 = a0 * b1 + a1 * b0
    c2 = a1 * b1
    return ((c0 + c2) % 2) | (((c1 + c2) % 2) << 1)


def oa_rows() -> List[Tuple[int, int, int, int]]:
    return [(i, j, i ^ j, i ^ gf4_mul(2, j)) for i in range(4) for j in range(4)]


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


def twisted_cocycle(a: int, b: int) -> int:
    """Pauli cocycle omega(a,b) = (-1)^{a_1 b_2} on Z_2 x Z_2."""
    return -1 if (((a >> 1) & 1) * (b & 1)) % 2 else 1


def k4_tensor() -> Tensor:
    """K_4 = sum_{i,j,k,l in {0,1}} |(i,j),(j,k),(k,l),(l,i)> on M_2^{x4}."""
    T: Dict[Tuple[int, int, int, int], int] = {}
    for i, j, k, l in product((0, 1), repeat=4):
        key = (2 * i + j, 2 * j + k, 2 * k + l, 2 * l + i)
        T[key] = T.get(key, 0) + 1
    return t_from_int(T)


def cvz_graph_tensor_cycle4() -> Tensor:
    """T_2(C_4) of CVZ arXiv:1609.07476v2 Def. 1.1.1 (parties = vertices)."""
    T: Dict[Tuple[int, int, int, int], int] = {}
    for i1, i2, i3, i4 in product((0, 1), repeat=4):
        # CVZ parties are vertices; local basis at party 0 orders the two
        # incident cycle edges opposite to the K_4 label convention.
        key = (2 * i2 + i1, 2 * i2 + i3, 2 * i3 + i4, 2 * i4 + i1)
        T[key] = T.get(key, 0) + 1
    return t_from_int(T)


def k_general(N: int) -> Tensor:
    """K^{(N)} = sum_{i,j,k,l in [N]} |(i,j),(j,k),(k,l),(l,i)> = tensor of
    tr(X_1 X_2 X_3 X_4) on M_N, local dim N^2 with basis label i*N+j."""
    T: Dict[Tuple[int, int, int, int], int] = {}
    for i in range(N):
        for j in range(N):
            for k in range(N):
                for l in range(N):
                    key = (i * N + j, j * N + k, k * N + l, l * N + i)
                    T[key] = T.get(key, 0) + 1
    return t_from_int(T)


def k_power(n: int) -> Tuple[Tensor, Tuple[int, ...]]:
    """K_4^{otimes n} via exact repeated Kronecker squaring."""
    T = k4_tensor()
    dims = (4, 4, 4, 4)
    if n == 0:
        return t_from_int({(0, 0, 0, 0): 1}), (1, 1, 1, 1)
    for _ in range(n - 1):
        T, dims = t_square(T, dims)
    return T, dims


# ---------------------------------------------------------------------------
# Flattening ranks and support data
# ---------------------------------------------------------------------------

CANONICAL_MASKS_4 = [1, 3, 5, 7, 9, 11, 13]


def flattening_ranks(T: Tensor, k: int = 4) -> List[int]:
    out = []
    for m in CANONICAL_MASKS_4:
        if k != 4:
            raise ValueError("only k=4 supported")
        A = [i for i in range(k) if (m >> i) & 1]
        B = [i for i in range(k) if not (m >> i) & 1]
        rows: Dict[Tuple[int, ...], int] = {}
        cols: Dict[Tuple[int, ...], int] = {}
        ent = []
        for key, val in T.items():
            r = tuple(key[i] for i in A)
            c = tuple(key[i] for i in B)
            if r not in rows:
                rows[r] = len(rows)
            if c not in cols:
                cols[c] = len(cols)
            ent.append((rows[r], cols[c], val))
        M = [[Q0] * len(cols) for _ in range(len(rows))]
        for r, c, v in ent:
            M[r][c] = q_add(M[r][c], v)
        out.append(rank_qi(M))
    return out


def flattening_profile(T: Tensor) -> Dict[str, Any]:
    rk = flattening_ranks(T)
    return {
        "masks": CANONICAL_MASKS_4,
        "ranks": rk,
        "min_cut_rank": min(rk),
        "max_cut_rank": max(rk),
        "support": t_support(T),
    }


def pair_multiplicity_profile(T: Tensor, dims: Sequence[int]) -> List[int]:
    """Sorted multiplicities of the distinct (party i, party j) value pairs in
    the support: a basis-change invariant for *monomial* local maps."""
    out = []
    for i, j in combinations(range(4), 2):
        cnt: Dict[Tuple[int, int], int] = {}
        for key in T:
            cnt[(key[i], key[j])] = cnt.get((key[i], key[j]), 0) + 1
        out.append(sorted(cnt.values()))
    return out


# ---------------------------------------------------------------------------
# Monomial box restriction certificates
# ---------------------------------------------------------------------------

def apply_local_maps(T: Tensor, maps: Sequence[List[List[QI]]]) -> Tensor:
    """Apply local linear maps A_t (rows = output coords, cols = input basis)."""
    cur: Tensor = dict(T)
    for t, A in enumerate(maps):
        r = len(A)
        new: Dict[Tuple[int, ...], QI] = {}
        for key, val in cur.items():
            old = key[t]
            for p in range(r):
                c = A[p][old]
                if not q_is_zero(c):
                    nk = list(key)
                    nk[t] = p
                    nk = tuple(nk)
                    new[nk] = q_add(new.get(nk, Q0), q_mul(val, c))
        cur = t_from_qi(new)
    return cur


def coordinate_maps(dims: Sequence[int], subsets: Sequence[Sequence[int]]) -> List[List[List[QI]]]:
    maps = []
    for t, S in enumerate(subsets):
        r = len(S)
        A = [[Q0] * dims[t] for _ in range(r)]
        for p, lab in enumerate(S):
            A[p][lab] = Q1
        maps.append(A)
    return maps


def box_restriction_certificate(
    T: Tensor,
    dims: Sequence[int],
    subsets: Sequence[Sequence[int]],
) -> Dict[str, Any]:
    """Exact monomial (coordinate-selection) box certificate for <r>_4 <= T.

    The certificate checks that the only support terms of T in the product
    box are r diagonal terms, that every chosen basis vector is used exactly
    once on every leg, and that rescaling the first leg's rows by the inverse
    diagonal coefficients yields exactly <r>_4.
    """
    r = len(subsets[0])
    if any(len(S) != r for S in subsets):
        raise ValueError("subsets must have equal size")
    pos = [{v: i for i, v in enumerate(S)} for S in subsets]
    inside = [(key, val) for key, val in T.items()
              if all(key[t] in subsets[t] for t in range(4))]
    ok = len(inside) == r
    # every chosen basis vector must be used exactly once on every leg
    for t in range(4):
        labs = sorted(pos[t][key[t]] for key, _val in inside)
        if labs != list(range(r)):
            ok = False
    maps = coordinate_maps(dims, subsets)
    res = apply_local_maps(T, maps)
    # the selected terms must form a monomial matching (one term per output label
    # on every leg); reindex legs 2,3,4 by the matching, then normalise leg 1.
    matching_ok = len(res) == r and all(
        sorted(k[t] for k in res) == list(range(r)) for t in range(4))
    coefs: List[QI] = []
    perm_rows: List[List[int]] = [list(range(r)) for _ in range(4)]
    if matching_ok:
        for p in range(r):
            want = [None] * r
            found = False
            for key, val in res.items():
                if key[0] == p:
                    want = list(key)
                    found = True
                    break
            if not found:
                matching_ok = False
                break
            coefs.append(res[tuple(want)])
            for t in range(1, 4):
                # send output label want[t] to p
                perm_rows[t][p] = want[t]
    certified = bool(ok and matching_ok and all(not q_is_zero(c) for c in coefs))
    maps2: List[List[List[QI]]] = []
    for t in range(4):
        A = [list(maps[t][perm_rows[t][p]]) for p in range(r)]
        maps2.append(A)
    if certified:
        for p in range(r):
            inv = q_inv(coefs[p])
            maps2[0][p] = [q_mul(x, inv) for x in maps2[0][p]]
        res2 = apply_local_maps(T, maps2)
        certified = (len(res2) == r
                     and all(res2.get(tuple([p] * 4), Q0) == Q1 for p in range(r)))
    return {
        "r": r,
        "subsets": [list(S) for S in subsets],
        "inside_count": len(inside),
        "diagonal_coefficients": [q_str(c) for c in coefs],
        "certified": bool(certified),
    }


# ---------------------------------------------------------------------------
# Monomorphic slice data: <r>_4 <= K^{(N)}  <->  tr(M_1^p M_2^q M_3^r M_4^s)=delta
# ---------------------------------------------------------------------------

def mat_mul(A: List[List[QI]], B: List[List[QI]]) -> List[List[QI]]:
    n = len(A)
    C = [[Q0] * n for _ in range(n)]
    for i in range(n):
        for k in range(n):
            if not q_is_zero(A[i][k]):
                aik = A[i][k]
                for j in range(n):
                    if not q_is_zero(B[k][j]):
                        C[i][j] = q_add(C[i][j], q_mul(aik, B[k][j]))
    return C


def mat_trace(A: List[List[QI]]) -> QI:
    acc = Q0
    for i in range(len(A)):
        acc = q_add(acc, A[i][i])
    return acc


def matrix_unit(N: int, a: int, b: int) -> List[List[QI]]:
    M = [[Q0] * N for _ in range(N)]
    M[a][b] = Q1
    return M


def slices_from_families(N: int, families: Sequence[Sequence[Tuple[int, int]]]) -> List[List[List[List[QI]]]]:
    """families[t][p] = (a,b) meaning local basis element E_{ab} of M_N."""
    return [[matrix_unit(N, a, b) for (a, b) in fam] for fam in families]


def delta_slice_certificate(
    N: int,
    families: Sequence[Sequence[Tuple[int, int]]],
) -> Dict[str, Any]:
    """Check tr(M_1^p M_2^q M_3^r M_4^s) = delta_{pqrs} for all 4-tuples."""
    S = slices_from_families(N, families)
    r = len(families[0])
    if any(len(f) != r for f in families):
        raise ValueError("families must have equal size")
    ok = True
    checked = 0
    for p, q, rr, s in product(range(r), repeat=4):
        val = mat_trace(mat_mul(mat_mul(mat_mul(S[0][p], S[1][q]), S[2][rr]), S[3][s]))
        want = Q1 if (p == q == rr == s) else Q0
        if val != want:
            ok = False
        checked += 1
    # rank of the slice families (they must be linearly independent)
    fam_ranks = []
    for t in range(4):
        rows = []
        for M in S[t]:
            rows.append([M[i][j] for i in range(N) for j in range(N)])
        fam_ranks.append(rank_qi(rows))
    return {
        "N": N,
        "r": r,
        "checked_tuples": checked,
        "delta_certified": bool(ok),
        "family_ranks": fam_ranks,
        "families": [[list(p) for p in fam] for fam in families],
    }


def cycle_box_families(N: int) -> List[List[Tuple[int, int]]]:
    """Diagonal of M_N plus one closed 4-cycle of extra entries: r = N + 1."""
    return [
        [(i, i) for i in range(N)] + [(0, 1)],
        [(i, i) for i in range(N)] + [(1, 2)],
        [(i, i) for i in range(N)] + [(2, 3)],
        [(i, i) for i in range(N)] + [(3, 0)],
    ]


def disjoint_cycle_box_families(N: int) -> List[List[Tuple[int, int]]]:
    """Diagonal of M_N plus c = N // 4 disjoint closed 4-cycles: r = N + N // 4."""
    c = N // 4
    fams: List[List[Tuple[int, int]]] = [[(i, i) for i in range(N)] for _ in range(4)]
    for b in range(c):
        v = 4 * b
        fams[0].append((v, v + 1))
        fams[1].append((v + 1, v + 2))
        fams[2].append((v + 2, v + 3))
        fams[3].append((v + 3, v))
    return fams


def family_to_subsets(N: int, families: Sequence[Sequence[Tuple[int, int]]]) -> List[List[int]]:
    return [[a * N + b for (a, b) in fam] for fam in families]


def k4square_label_map(N: int) -> List[int]:
    """Kronecker identification M_N (x) M_N -> M_{N*N}.  The tensor-square
    basis label (i*N+j), with i = a*N+b and j = c*N+d, maps to the K^{(N*N)}
    basis label (a*N+c)*(N*N) + (b*N+d); this is an algebra isomorphism since
    (E_ab (x) E_cd)(E_a'b' (x) E_c'd') = delta_{b a'} delta_{d c'} E_ab (x) E_cd.
    """
    M = N * N
    out = []
    for i in range(N * N):
        a, b = divmod(i, N)
        for j in range(N * N):
            c, d = divmod(j, N)
            out.append((a * N + c) * M + (b * N + d))
    return out


def transfer_subsets_along_labels(subsets: Sequence[Sequence[int]], iso: Sequence[int]) -> List[List[int]]:
    """Given subsets in the target labelling, return the corresponding
    subsets in the source labelling (iso[src] = target)."""
    inv = {t: s for s, t in enumerate(iso)}
    return [sorted(inv[x] for x in S) for S in subsets]


# For the n=2 twisted/tensor-square "labelled by d*i+j" convention:
BOX_K4_POWER2 = [[0, 1, 5, 10, 15], [0, 5, 6, 10, 15], [0, 5, 10, 11, 15], [0, 5, 10, 12, 15]]
BOX_TWISTED_POWER2 = [[0, 1, 2, 4, 8], [0, 6, 9, 14, 13], [0, 7, 11, 10, 5], [0, 7, 11, 10, 5]]
BOX_K4_POWER1 = [[0, 1], [0, 3], [0, 3], [0, 2]]


# ---------------------------------------------------------------------------
# Tightness (Strassen / CVZ Definition 4.1, Definition 1.1.27)
# ---------------------------------------------------------------------------

def tightness_system(T: Tensor) -> List[List[int]]:
    """Rows: sum_t u_t(x_t) = 0 for each support point; 16 unknowns u(t,x)."""
    rows = []
    for key in sorted(T.keys()):
        row = [0] * 16
        for t in range(4):
            row[t * 4 + key[t]] += 1
        rows.append(row)
    return rows


def tightness_report(T: Tensor) -> Dict[str, Any]:
    rows = tightness_system(T)
    dim, basis, rk = nullspace_qi(rows)
    # Is the projection onto party t contained in the constants?
    const_parties = []
    for t in range(4):
        const = all(len(set(v[t * 4 + x] for x in range(4))) <= 1 for v in basis)
        const_parties.append(bool(const))
    # A tensor with a constant party map can never be tight (injective maps needed)
    blocked = any(const_parties)
    return {
        "support_size": len(rows),
        "system_rank": rk,
        "solution_dim": dim,
        "party_projection_constant": const_parties,
        "tight_in_standard_basis_possible": (not blocked),
    }


def tightness_explicit_certificate(T: Tensor, u: Sequence[Sequence[int]]) -> Dict[str, Any]:
    """Verify that u_t are injective and sum to zero on the support."""
    inj = all(len(set(part)) == len(part) for part in u)
    zero = all(sum(u[t][key[t]] for t in range(4)) == 0 for key in T)
    return {"injective": bool(inj), "support_zero_sum": bool(zero),
            "certified": bool(inj and zero), "u": [list(part) for part in u]}


K4_TIGHT_MAPS = [[8 * i - 4 * j for (i, j) in [(a // 2, a % 2) for a in range(4)]],
                 [4 * j - 2 * k for (j, k) in [(a // 2, a % 2) for a in range(4)]],
                 [2 * k - l for (k, l) in [(a // 2, a % 2) for a in range(4)]],
                 [l - 8 * i for (l, i) in [(a // 2, a % 2) for a in range(4)]]]


# ---------------------------------------------------------------------------
# Stabilizer Lie algebra dimension (a local-GL invariant)
# ---------------------------------------------------------------------------

def stabilizer_lie_dim(T: Tensor, d: int = 4) -> Dict[str, Any]:
    """dim { (X_1,...,X_4) in gl_d^4 : sum_t (id..X_t..id) T = 0 } exactly."""
    idx = {key: i for i, key in enumerate(product(range(d), repeat=4))}
    n_eq = d ** 4
    n_var = 4 * d * d
    M = [[0] * n_var for _ in range(n_eq)]
    for key, val in T.items():
        if q_is_zero(val) or val[1] != 0:
            raise ValueError("stabilizer routine expects rational coefficients")
        v = int(val[0])
        for t in range(4):
            for b in range(d):
                nk = list(key)
                nk[t] = b
                row = idx[tuple(nk)]
                M[row][t * d * d + b * d + key[t]] += v
    dim, _basis, rk = nullspace_qi(M)
    return {"equations": n_eq, "unknowns": n_var, "rank": rk, "stabilizer_dim": dim}


# ---------------------------------------------------------------------------
# Order-8 groups D4, Q8: tables, characters, irreps, explicit Wedderburn maps
# ---------------------------------------------------------------------------

def group_d4() -> List[List[int]]:
    """Elements encoded s*4 + r, s in {0,1}, r in Z/4; (s1,r1)(s2,r2) =
    (s1 xor s2, r1 + (-1)^{s1} r2)."""
    out = []
    for x in range(8):
        row = []
        for y in range(8):
            r1, s1 = x % 4, x // 4
            r2, s2 = y % 4, y // 4
            r = (r1 + (r2 if s1 == 0 else -r2)) % 4
            row.append((s1 ^ s2) * 4 + r)
        out.append(row)
    return out


def group_q8() -> List[List[int]]:
    tab = {(0, u): (0, u) for u in range(4)}
    for u in range(4):
        tab[(u, 0)] = (0, u)
    tab.update({(1, 1): (1, 0), (2, 2): (1, 0), (3, 3): (1, 0),
                (1, 2): (0, 3), (2, 1): (1, 3), (2, 3): (0, 1),
                (3, 2): (1, 1), (3, 1): (0, 2), (1, 3): (1, 2)})
    out = []
    for x in range(8):
        row = []
        for y in range(8):
            sx = 1 if x // 4 == 0 else -1
            ux = x % 4
            sy = 1 if y // 4 == 0 else -1
            uy = y % 4
            sgn, u = tab[(ux, uy)]
            s = sx * sy * (1 if sgn == 0 else -1)
            row.append((0 if s == 1 else 1) * 4 + u)
        out.append(row)
    return out


def group_inverses(M: List[List[int]]) -> List[int]:
    n = len(M)
    inv = []
    for g in range(n):
        ident = None
        for h in range(n):
            if M[g][h] == 0 and M[h][g] == 0:
                ident = h
                break
        inv.append(ident)
    return inv


def group_axioms(M: List[List[int]]) -> Dict[str, Any]:
    n = len(M)
    assoc = all(M[M[a][b]][c] == M[a][M[b][c]]
                for a in range(n) for b in range(n) for c in range(n))
    inv = group_inverses(M)
    inv_ok = all(inv[i] is not None and M[i][inv[i]] == 0 and M[inv[i]][i] == 0
                 for i in range(n))
    return {"associative": bool(assoc), "inverses": bool(inv_ok), "ok": bool(assoc and inv_ok)}


def mm2(A, B):
    return [[q_add(q_mul(A[i][0], B[0][j]), q_mul(A[i][1], B[1][j])) for j in range(2)]
            for i in range(2)]


def _pow2(A, n):
    out = [[Q1, Q0], [Q0, Q1]]
    for _ in range(n):
        out = mm2(A, out)
    return out


def d4_irrep(g: int):
    """R^r S^s with R = [[0,-1],[1,0]], S = [[1,0],[0,-1]] over Q."""
    s, r = g // 4, g % 4
    R = [[Q0, qi(-1)], [Q1, Q0]]
    S = [[Q1, Q0], [Q0, qi(-1)]]
    A = _pow2(R, r)
    if s:
        A = mm2(A, S)
    return A


def d4_chars() -> List[List[int]]:
    return [[(-1) ** (a * (g // 4) + b * (g % 4)) for g in range(8)]
            for a in (0, 1) for b in (0, 1)]


def _quaternion_labeling(M: List[List[int]]) -> List[Tuple[int, str]]:
    """Assign quaternion units to the 8 table elements consistently with M."""
    units = [(1, 'I'), (-1, 'I'), (1, 'i'), (-1, 'i'),
             (1, 'j'), (-1, 'j'), (1, 'k'), (-1, 'k')]

    def wmul(a, b):
        s1, u1 = a
        s2, u2 = b
        tab = {('i', 'i'): (-1, 'I'), ('i', 'j'): (1, 'k'), ('i', 'k'): (-1, 'j'),
               ('j', 'i'): (-1, 'k'), ('j', 'j'): (-1, 'I'), ('j', 'k'): (1, 'i'),
               ('k', 'i'): (1, 'j'), ('k', 'j'): (-1, 'i'), ('k', 'k'): (-1, 'I')}
        if u1 == 'I':
            return (s1 * s2, u2)
        if u2 == 'I':
            return (s1 * s2, u1)
        sgn, u = tab[(u1, u2)]
        return (s1 * s2 * sgn, u)

    from itertools import permutations
    for perm in permutations(units[1:]):
        cand = [(1, 'I')] + list(perm)
        if all(wmul(cand[a], cand[b]) == cand[M[a][b]]
               for a in range(8) for b in range(8)):
            return cand
    raise ValueError("no quaternion labeling found")


def q8_irrep(g: int, labeling: List[Tuple[int, str]]):
    s, u = labeling[g]
    Mi = [[qi(0, 1), Q0], [Q0, qi(0, -1)]]
    Mj = [[Q0, Q1], [qi(-1), Q0]]
    base = [[qi(s), Q0], [Q0, qi(s)]]
    if u == 'i':
        return mm2(base, Mi)
    if u == 'j':
        return mm2(base, Mj)
    if u == 'k':
        return mm2(mm2(base, Mi), Mj)
    return base


def q8_chars() -> List[List[int]]:
    M = group_q8()
    out = []
    for f in product((1, -1), repeat=8):
        if all(f[M[a][b]] == f[a] * f[b] for a in range(8) for b in range(8)):
            out.append(list(f))
    return out


def group_representation_check(M, irreps, chars) -> Dict[str, Any]:
    ch = [[qi(x) for x in row] for row in chars]
    hom = all(irreps[M[a][b]] == mm2(irreps[a], irreps[b])
              for a in range(8) for b in range(8))
    chom = all(ch[k][M[a][b]] == q_mul(ch[k][a], ch[k][b])
               for k in range(len(ch)) for a in range(8) for b in range(8))
    span = [[irreps[g][a][b] for (a, b) in [(0, 0), (0, 1), (1, 0), (1, 1)]]
            for g in range(8)]
    inv = group_inverses(M)
    ortho = True
    for (a, b) in [(0, 0), (0, 1), (1, 0), (1, 1)]:
        for (c, d) in [(0, 0), (0, 1), (1, 0), (1, 1)]:
            acc = Q0
            for g in range(8):
                acc = q_add(acc, q_mul(irreps[g][a][b], irreps[inv[g]][c][d]))
            want = qi(4) if (a == d and b == c) else Q0
            if acc != want:
                ortho = False
    return {
        "num_chars": len(ch),
        "irrep_homomorphism": bool(hom),
        "character_homomorphisms": bool(chom),
        "irrep_span_rank": rank_qi(span),
        "schur_orthogonality": bool(ortho),
    }


def wedderburn_matrix(chars: Sequence[Sequence[int]], irreps: Sequence[Any]) -> List[List[QI]]:
    rows = [[qi(c) for c in ch] for ch in chars]
    for (a, b) in [(0, 0), (0, 1), (1, 0), (1, 1)]:
        rows.append([irreps[g][a][b] for g in range(8)])
    return rows


def group_tensor(M: List[List[int]]) -> Tensor:
    inv = group_inverses(M)
    T: Dict[Tuple[int, int, int, int], int] = {}
    for a in range(8):
        for b in range(8):
            for c in range(8):
                T[(a, b, c, inv[M[M[a][b]][c]])] = 1
    return t_from_int(T)


def apply_wedderburn(T: Tensor, Phi: List[List[QI]]) -> Tensor:
    return apply_local_maps(T, [Phi, Phi, Phi, Phi])


def wedderburn_block_report(T: Tensor, Phi: List[List[QI]]) -> Dict[str, Any]:
    """After (Phi^{x4}) T: verify 'all-character' block = 512 <4>_4 and
    'all-matrix' block = 64 K_4 (in matrix-unit coordinates), zero mixed."""
    That = apply_wedderburn(T, Phi)
    char_ok = True
    mat_ok = True
    mixed = 0
    n_char = 0
    n_mat = 0
    for key, val in That.items():
        is_char = all(x < 4 for x in key)
        is_mat = all(x >= 4 for x in key)
        if is_char:
            n_char += 1
            want = qi(512) if len(set(key)) == 1 else Q0
            if val != want:
                char_ok = False
        elif is_mat:
            n_mat += 1
            kk = [x - 4 for x in key]
            ij = [(x // 2, x % 2) for x in kk]
            cond = all(ij[t][1] == ij[(t + 1) % 4][0] for t in range(4))
            want = qi(64) if cond else Q0
            if val != want:
                mat_ok = False
        else:
            mixed += 1
    return {
        "total_nonzero": len(That),
        "char_block_nonzero": n_char,
        "matrix_block_nonzero": n_mat,
        "mixed_nonzero": mixed,
        "char_block_is_512_unit4": bool(char_ok and n_char == 4),
        "matrix_block_is_64_K4": bool(mat_ok and n_mat == 16),
        "phi_rank": rank_qi(Phi),
    }


SIX_BOX = [[0, 1], [0, 3], [0, 3], [0, 2]]


def six_restriction_maps(Phi: List[List[QI]]) -> List[List[List[QI]]]:
    """Maps C^8 -> C^6: 4 character rows + the K_4 <2>_4 box rows of the
    matrix block (rows 4+label)."""
    maps = []
    for t in range(4):
        A = [[Q0] * 8 for _ in range(6)]
        for j in range(4):
            A[j] = list(Phi[j])
        for idx, lab in enumerate(SIX_BOX[t]):
            A[4 + idx] = list(Phi[4 + lab])
        maps.append(A)
    return maps


def six_restriction_certificate(T: Tensor, Phi: List[List[QI]]) -> Dict[str, Any]:
    maps = six_restriction_maps(Phi)
    res = apply_local_maps(T, maps)
    diag = {}
    ok_diag_only = True
    for key, val in res.items():
        if len(set(key)) != 1:
            ok_diag_only = False
        else:
            diag[key[0]] = val
    coefs = [diag.get(p, Q0) for p in range(6)]
    ok = ok_diag_only and all(not q_is_zero(c) for c in coefs) and len(diag) == 6
    return {
        "entries": len(res),
        "diagonal_only": bool(ok_diag_only),
        "diagonal_coefficients": [q_str(c) for c in coefs],
        "certified_lt6_restriction": bool(ok),
    }


# ---------------------------------------------------------------------------
# Elementary linear-algebra facts used by the subrank theorem
# ---------------------------------------------------------------------------

def determinant_form_rank() -> Dict[str, Any]:
    """det(ad-bc) on M_2 is a nondegenerate quadratic form: compute the rank
    of the associated symmetric bilinear form on the 4-dim space (exact)."""
    def det(v):
        a, b, c, d = v
        return a * d - b * c

    basis = [(1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)]
    G = []
    for i in range(4):
        row = []
        for j in range(4):
            ei, ej = basis[i], basis[j]
            s = [ei[t] + ej[t] for t in range(4)]
            row.append(Fraction(det(s) - det(ei) - det(ej)))
        G.append(row)
    rk = rank_qi([[qi(x) for x in row] for row in G])
    return {"gram_matrix": [[str(x) for x in row] for row in G],
            "rank": rk, "nondegenerate": bool(rk == 4)}


def sylvester_rank_check() -> Dict[str, Any]:
    """Exact instances of rank(Z M W^T) >= rank(Z)+rank(W)-4 for 3x4 / 4x4."""
    # Z = rows e_0, e_1, e_2 ; W = rows e_1, e_2, e_3 ; M = cyclic permutation
    Z = [[Q1 if j == i else Q0 for j in range(4)] for i in range(3)]
    W = [[Q1 if j == i + 1 else Q0 for j in range(4)] for i in range(3)]
    M = [[Q1 if j == (i + 1) % 4 else Q0 for j in range(4)] for i in range(4)]

    def mul(A, B):
        n, m, p = len(A), len(B), len(B[0])
        C = [[Q0] * p for _ in range(n)]
        for i in range(n):
            for k in range(m):
                if not q_is_zero(A[i][k]):
                    for j in range(p):
                        C[i][j] = q_add(C[i][j], q_mul(A[i][k], B[k][j]))
        return C

    A = mul(Z, M)
    B = mul(A, [[W[j][i] for j in range(3)] for i in range(4)])
    return {
        "rank_Z": rank_qi(Z), "rank_W": rank_qi(W),
        "rank_ZMWt": rank_qi(B),
        "sylvester_bound": None,  # filled by caller arithmetic
        "singular_subspace_max_dim_M2": 2,
    }


def character_vectors() -> List[List[QI]]:
    """Rows chi_u(a) = (-1)^{u . a} with a = 2 a1 + a2, u = 2 u1 + u2 and
    u . a = u1 a2 + u2 a1 on G = Z_2 x Z_2."""
    rows = []
    for u in range(4):
        u1, u2 = u // 2, u % 2
        row = []
        for a in range(4):
            a1, a2 = a // 2, a % 2
            row.append(qi(-1 if (u1 * a2 + u2 * a1) % 2 else 1))
        rows.append(row)
    return rows


def fourier_identity_checks() -> Dict[str, Any]:
    """Exact checks of the two Fourier identities used in the T_trivial proof.

    (A) Self-duality of the 4-linear form of T_trivial:
        Phi(FZ, FW, FX, FY) = 16 Phi(X, Y, Z, W),  equivalently the tensor
        identity  perm(F^{x4} T) = 16 T  for the swap (0,1) <-> (2,3).
    (B) Pointwise product under Fourier:  F(X . Y) = (1/4) (Xhat star Yhat)
        verified on all 16 pairs of basis vectors, i.e. (chi_a star chi_b) =
        4 delta_{ab} chi_b.
    """
    F = character_vectors()
    T = twisted_tensor("trivial")
    That = apply_local_maps(T, [F, F, F, F])
    swapped = {}
    for key, val in That.items():
        nk = (key[2], key[3], key[0], key[1])
        swapped[nk] = val
    ident_A = all(swapped.get(k, Q0) == q_mul(qi(16), v) for k, v in T.items()) \
        and len(swapped) == len(T)
    # (B) correlation star of two character vectors
    ok_B = True
    for a in range(4):
        for b in range(4):
            star = []
            for xi in range(4):
                acc = Q0
                for eta in range(4):
                    acc = q_add(acc, q_mul(F[a][eta], F[b][xi ^ eta]))
                star.append(acc)
            want = [q_mul(qi(4), F[b][xi]) if a == b else Q0 for xi in range(4)]
            if star != want:
                ok_B = False
    return {"self_duality_16x": bool(ident_A), "correlation_of_characters": bool(ok_B)}


# ---------------------------------------------------------------------------
# Pairing-rank / dimensions helper for the subrank theorem (finite checks)
# ---------------------------------------------------------------------------

def pairing_rank_report(pairs: Sequence[Tuple[Sequence[int], Sequence[int]]]) -> Dict[str, Any]:
    """pairs[k] = (row vector, col vector) over Q; returns rank of the pairing
    matrix implied by a supplied list of (row, col) pairs (identity form)."""
    n = len(pairs)
    M = []
    for i in range(n):
        row = []
        for j in range(n):
            row.append(qi(sum(a * b for a, b in zip(pairs[i][0], pairs[j][1]))))
        M.append(row)
    return {"size": n, "rank": rank_qi(M)}
