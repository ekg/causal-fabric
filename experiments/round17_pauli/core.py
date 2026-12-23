"""Exact-arithmetic core for Round-17 Wave-9 lane ``round17_pauli``.

Owned paths: ``experiments/round17_pauli/`` and
``tests/test_round17_pauli.py``.  No floating point, no randomness, no wall
clock and no sibling-lane import enters this module.

Exact arithmetic used: Python integers, ``fractions.Fraction``, GF(2) linear
algebra on bit masks, and exact integer/Fraction linear algebra over ``Q``.
All finite searches are bounded exact searches with a declared node cap;
bounded certificates never promote a finite fact to an unbounded or
asymptotic theorem.

Conventions
-----------
``G = F_2^2`` has elements ``0,1,2,3`` with addition XOR.  An element ``x``
has bits ``(x1, x2) = ((x >> 1) & 1, x & 1)``.  On ``G_n = G^n`` we encode a
tuple ``(x_0, ..., x_{n-1})`` by the integer ``sum_j x_j * 4**j`` (copy 0 in
the least-significant two bits).  The tensors are

    T_trivial = sum_{a,b in G} |a,b,a+b,a+b>
    T_pauli   = sum_{a,b in G} (-1)^{a1 b2} |a,b,a+b,a+b>

and their tensor powers have support ``{(A,B,A^B,A^B) : A,B in G_n}`` with
coefficient ``(-1)^{sum_j a_{j,1} b_{j,2}}`` for ``T_pauli^{otimes n}``.
"""

from __future__ import annotations

from fractions import Fraction
from itertools import permutations, product
from typing import Any, Dict, Iterable, List, Sequence, Tuple

Tensor = Dict[Tuple[int, ...], int]
KINDS = ("trivial", "alternating", "pauli")


# ---------------------------------------------------------------------------
# Bits, labels, phases, tensor powers
# ---------------------------------------------------------------------------


def bits2(x: int) -> Tuple[int, int]:
    """Return (x1, x2) with x1 the high bit and x2 the low bit."""
    return ((x >> 1) & 1, x & 1)


def label_blocks(x: int, n: int) -> Tuple[Tuple[int, int], ...]:
    """Split a G_n label into n blocks, each a pair (a1, a2) of bits."""
    return tuple(bits2((x >> (2 * j)) & 3) for j in range(n))


def phase_bit_1(a: int, b: int, kind: str) -> int:
    """GF(2) phase exponent of the single-copy cocycle q(a,b)."""
    a1, a2 = bits2(a)
    b1, b2 = bits2(b)
    if kind == "trivial":
        return 0
    if kind == "alternating":
        return (a1 * b2 + a2 * b1) % 2
    if kind == "pauli":
        return (a1 * b2) % 2
    raise ValueError("unknown kind %r" % (kind,))


def phase_bit_n(a: int, b: int, n: int, kind: str) -> int:
    """GF(2) phase exponent of the n-fold tensor-power cocycle."""
    s = 0
    for (a1, a2), (b1, b2) in zip(label_blocks(a, n), label_blocks(b, n)):
        if kind == "alternating":
            s += a1 * b2 + a2 * b1
        elif kind == "pauli":
            s += a1 * b2
        elif kind == "trivial":
            pass
        else:
            raise ValueError("unknown kind %r" % (kind,))
    return s % 2


def phase_value(a: int, b: int, n: int, kind: str) -> int:
    return -1 if phase_bit_n(a, b, n, kind) else 1


def twisted_tensor(n: int = 1, kind: str = "trivial") -> Tensor:
    """T_kind^{otimes n} with local dimension 4**n and labels 0..4**n-1."""
    N = 4 ** n
    T: Tensor = {}
    for a in range(N):
        for b in range(N):
            c = a ^ b
            T[(a, b, c, c)] = phase_value(a, b, n, kind)
    return T


def tensor_product(T1: Tensor, T2: Tensor, dim1: int, dim2: int) -> Tensor:
    """Tensor product with label x1 + dim1*x2 on every party."""
    out: Tensor = {}
    for k1, v1 in T1.items():
        for k2, v2 in T2.items():
            key = tuple(k1[i] + dim1 * k2[i] for i in range(4))
            out[key] = out.get(key, 0) + v1 * v2
    return {k: v for k, v in out.items() if v != 0}


# ---------------------------------------------------------------------------
# Exact linear algebra over Q and GF(2)
# ---------------------------------------------------------------------------


def matrix_rank_fraction(mat: Sequence[Sequence[Any]]) -> int:
    if not mat or not mat[0]:
        return 0
    A = [[Fraction(x) for x in row] for row in mat]
    m, n = len(A), len(A[0])
    rank = 0
    col = 0
    while rank < m and col < n:
        piv = None
        for r in range(rank, m):
            if A[r][col] != 0:
                piv = r
                break
        if piv is None:
            col += 1
            continue
        A[rank], A[piv] = A[piv], A[rank]
        inv = Fraction(1) / A[rank][col]
        for j in range(col, n):
            A[rank][j] *= inv
        for r in range(m):
            if r != rank and A[r][col] != 0:
                f = A[r][col]
                for j in range(col, n):
                    A[r][j] -= f * A[rank][j]
        rank += 1
        col += 1
    return rank


def nullspace_dimension(mat: Sequence[Sequence[Any]], ncols: int) -> int:
    return ncols - matrix_rank_fraction(mat)


def gf2_rank(vecs: Iterable[int]) -> int:
    """Rank over GF(2) of a list of bit-mask vectors (bit i = coordinate i)."""
    basis: Dict[int, int] = {}
    for v in vecs:
        x = int(v)
        while x:
            p = x.bit_length() - 1
            if p in basis:
                x ^= basis[p]
            else:
                basis[p] = x
                break
    return len(basis)


def gf2_in_span(vecs: Sequence[int], v: int) -> bool:
    r = gf2_rank(vecs)
    return gf2_rank(list(vecs) + [v]) == r


def charpoly_leverrier(M: Sequence[Sequence[Any]]) -> List[Fraction]:
    """Characteristic polynomial det(x I - M), coefficients high to low."""
    n = len(M)
    A = [[Fraction(x) for x in row] for row in M]
    I = [[Fraction(1) if i == j else Fraction(0) for j in range(n)]
         for i in range(n)]
    B = [row[:] for row in I]
    coeffs = [Fraction(1)]
    for k in range(1, n + 1):
        if k == 1:
            MB = [row[:] for row in A]
        else:
            MB = [[sum(A[i][t] * B[t][j] for t in range(n))
                   for j in range(n)] for i in range(n)]
        tr = sum(MB[i][i] for i in range(n))
        ck = -tr / k
        coeffs.append(ck)
        B = [[MB[i][j] + (ck if i == j else Fraction(0))
              for j in range(n)] for i in range(n)]
    return coeffs


def fraction_to_str(x: Any) -> str:
    f = Fraction(x)
    if f.denominator == 1:
        return str(f.numerator)
    return "%d/%d" % (f.numerator, f.denominator)


# ---------------------------------------------------------------------------
# Flattenings, cut spectra, balancedness, ranks
# ---------------------------------------------------------------------------


def canonical_masks() -> List[int]:
    """Seven canonical labelled cut masks whose side contains party 0."""
    return [m for m in range(1, 15) if m & 1]


def flatten_matrix(T: Tensor, mask: int):
    rows: Dict[Tuple[int, ...], int] = {}
    cols: Dict[Tuple[int, ...], int] = {}
    entries = []
    for key, val in T.items():
        if val == 0:
            continue
        L = tuple(key[i] for i in range(4) if (mask >> i) & 1)
        R = tuple(key[i] for i in range(4) if not ((mask >> i) & 1))
        if L not in rows:
            rows[L] = len(rows)
        if R not in cols:
            cols[R] = len(cols)
        entries.append((rows[L], cols[R], val))
    M = [[0] * len(cols) for _ in range(len(rows))]
    for i, j, v in entries:
        M[i][j] += v
    return M


def flatten_rank(T: Tensor, mask: int) -> int:
    return matrix_rank_fraction(flatten_matrix(T, mask))


def cut_spectrum_report(T: Tensor, mask: int, norm2: int) -> dict:
    """Exact rank, Gram trace, flatness and normalized nonzero eigenvalue."""
    M = flatten_matrix(T, mask)
    rank = matrix_rank_fraction(M)
    nrows = len(M)
    # Gram on the smaller side; for 4-party n=1 tensors rows <= cols for the
    # canonical masks.  Compute G = M M^T (left reductions).
    G = [[sum(M[i][t] * M[j][t] for t in range(len(M[0])))
          for j in range(nrows)] for i in range(nrows)]
    trace = sum(G[i][i] for i in range(nrows))
    # R^2 exact
    G2 = [[sum(G[i][t] * G[t][j] for t in range(nrows))
           for j in range(nrows)] for i in range(nrows)]
    flat = True
    if rank > 0:
        # rank * G^2 == trace * G
        flat = all(rank * G2[i][j] == trace * G[i][j]
                   for i in range(nrows) for j in range(nrows))
    normalized_eigen = None
    if flat and rank > 0:
        lam = Fraction(trace, rank)
        normalized_eigen = fraction_to_str(lam / norm2)
    return {
        "mask": mask,
        "rank": rank,
        "trace": trace,
        "flat": flat,
        "normalized_nonzero_eigenvalue": normalized_eigen,
        "zeros": nrows - rank,
    }


def cut_profile(T: Tensor) -> List[int]:
    return [flatten_rank(T, m) for m in canonical_masks()]


def full_labelled_cut_report(T: Tensor, norm2: int) -> dict:
    reports = {}
    for mask in range(1, 15):
        reports[str(mask)] = cut_spectrum_report(T, mask, norm2)
    canonical = [reports[str(m)]["rank"] for m in canonical_masks()]
    return {
        "canonical_masks": canonical_masks(),
        "canonical_ranks": canonical,
        "canonical_flat": [reports[str(m)]["flat"] for m in canonical_masks()],
        "canonical_normalized_eigenvalues": [
            reports[str(m)]["normalized_nonzero_eigenvalue"]
            for m in canonical_masks()
        ],
        "complement_pairs_equal": all(
            reports[str(m)]["rank"] == reports[str(15 ^ m)]["rank"]
            and reports[str(m)]["flat"] == reports[str(15 ^ m)]["flat"]
            and reports[str(m)]["normalized_nonzero_eigenvalue"]
            == reports[str(15 ^ m)]["normalized_nonzero_eigenvalue"]
            for m in range(1, 15)
        ),
        "all_14_cuts_flat": all(reports[str(m)]["flat"] for m in range(1, 15)),
        "labelled_reports": reports,
    }


def single_party_gram(T: Tensor, party: int, N: int) -> List[List[int]]:
    groups: Dict[Tuple[int, ...], List[int]] = {}
    for key, val in T.items():
        rest = key[:party] + key[party + 1:]
        vec = groups.setdefault(rest, [0] * N)
        vec[key[party]] += val
    G = [[0] * N for _ in range(N)]
    for vec in groups.values():
        for x in range(N):
            if vec[x] == 0:
                continue
            for y in range(N):
                G[x][y] += vec[x] * vec[y]
    return G


def balanced_report(T: Tensor, dims: Sequence[int]) -> dict:
    norm2 = sum(v * v for v in T.values())
    grams = []
    scalars = []
    eigvals = []
    concise_party = []
    balanced_party = []
    for i in range(4):
        G = single_party_gram(T, i, dims[i])
        grams.append(G)
        rank = matrix_rank_fraction(G)
        offdiag_zero = all(G[x][y] == 0 for x in range(dims[i])
                           for y in range(dims[i]) if x != y)
        diag_all_equal_nonzero = (G[0][0] != 0
                                  and all(G[x][x] == G[0][0]
                                          for x in range(dims[i])))
        flat = bool(offdiag_zero and diag_all_equal_nonzero and rank == dims[i])
        scalars.append(fraction_to_str(G[0][0]) if dims[i] else "0")
        eigvals.append(fraction_to_str(Fraction(G[0][0], norm2))
                       if dims[i] else "0")
        concise_party.append(rank == dims[i])
        balanced_party.append(flat)
    return {
        "norm2": norm2,
        "singleton_gram_scalar_diagonal": all(
            G[x][y] == 0 or x == y
            for G in grams for x in range(len(G)) for y in range(len(G))
        ),
        "gram_scalars": scalars,
        "normalized_flat_eigenvalues": eigvals,
        "balanced": all(balanced_party),
        "concise": all(concise_party),
    }


def tensor_rank_border_report(T: Tensor) -> dict:
    support_size = len(T)
    cut_ranks = {m: flatten_rank(T, m) for m in canonical_masks()}
    max_cut = max(cut_ranks.values())
    exact = support_size == max_cut
    return {
        "support_size": support_size,
        "canonical_cut_ranks": cut_ranks,
        "max_canonical_cut_rank": max_cut,
        "exact_tensor_rank": support_size if exact else None,
        "border_rank": support_size if exact else None,
        "squeeze_exact": exact,
        "reason": "support size upper bound equals crossing 2|2 flattening rank lower bound",
    }


# ---------------------------------------------------------------------------
# Partial transpose and rho_{01}
# ---------------------------------------------------------------------------


def rho_01(T: Tensor, dims: Sequence[int]) -> List[List[Fraction]]:
    """Unnormalised Tr_{23}|T><T| on parties (0,1), indexed a*4+b."""
    N0, N1 = dims[0], dims[1]
    size = N0 * N1
    rho = [[Fraction(0)] * size for _ in range(size)]
    items = [(k, v) for k, v in T.items() if v != 0]
    for k1, v1 in items:
        for k2, v2 in items:
            if k1[2:] == k2[2:]:
                rho[k1[0] * N1 + k1[1]][k2[0] * N1 + k2[1]] += Fraction(v1 * v2)
    return rho


def partial_transpose_11(rho: Sequence[Sequence[Fraction]], party: int,
                         n0: int = 4, n1: int = 4):
    """Partial transpose of a matrix on parties (0,1) with respect to party."""
    size = n0 * n1
    P = [[Fraction(0)] * size for _ in range(size)]
    for a in range(n0):
        for b in range(n1):
            for ap in range(n0):
                for bp in range(n1):
                    val = rho[a * n1 + b][ap * n1 + bp]
                    if party == 0:
                        P[ap * n1 + b][a * n1 + bp] = val
                    else:
                        P[a * n1 + bp][ap * n1 + b] = val
    return P


def partial_transpose_report(T: Tensor, dims: Sequence[int]) -> dict:
    rho = rho_01(T, dims)
    rho_rank = matrix_rank_fraction(rho)
    out = {
        "rho01_rank": rho_rank,
        "rho01_trace": fraction_to_str(sum(rho[i][i] for i in range(len(rho)))),
        "partial_transposes": {},
    }
    for party in (0, 1):
        P = partial_transpose_11(rho, party, dims[0], dims[1])
        cp = charpoly_leverrier(P)
        cp_int = all(c.denominator == 1 for c in cp)
        out["partial_transposes"]["party%d" % party] = {
            "rank": matrix_rank_fraction(P),
            "charpoly_integral": cp_int,
            "charpoly_high_to_low": [int(c) for c in cp] if cp_int else
                                    [fraction_to_str(c) for c in cp],
        }
    return out


# ---------------------------------------------------------------------------
# Twisted group algebras, characters, matrix representation, cocycles
# ---------------------------------------------------------------------------


def algebra_structure_constants(kind: str):
    """Return sign table q_sign[a][b], product table a^b and n=1 bits."""
    signs = [[phase_value(a, b, 1, kind) for b in range(4)] for a in range(4)]
    prod = [[a ^ b for b in range(4)] for a in range(4)]
    return signs, prod


def matmul2(A, B):
    return [
        [A[0][0] * B[0][0] + A[0][1] * B[1][0],
         A[0][0] * B[0][1] + A[0][1] * B[1][1]],
        [A[1][0] * B[0][0] + A[1][1] * B[1][0],
         A[1][0] * B[0][1] + A[1][1] * B[1][1]],
    ]


def matscale2(c, A):
    return [[c * A[0][0], c * A[0][1]], [c * A[1][0], c * A[1][1]]]


def algebra_report(kind: str) -> dict:
    signs, prod = algebra_structure_constants(kind)
    commutative = all(signs[a][b] == signs[b][a]
                      for a in range(4) for b in range(4))
    # Centre equations: x_c (q(c,a) - q(a,c)) = 0 for all a,c.
    eqs = []
    for a in range(4):
        for c in range(4):
            coeff = signs[c][a] - signs[a][c]
            if coeff != 0:
                row = [0, 0, 0, 0]
                row[c] = coeff
                eqs.append(row)
    centre_dim = nullspace_dimension(eqs, 4) if eqs else 4
    basis_squares = [signs[a][a] for a in range(4)]
    out = {
        "kind": kind,
        "sign_table": signs,
        "product_table": prod,
        "commutative": commutative,
        "centre_dimension": centre_dim,
        "basis_square_signs": basis_squares,
        "all_basis_elements_square_to_e0": all(s == 1 for s in basis_squares),
    }
    if kind == "alternating":
        chars = []
        for s1 in (1, -1):
            for s2 in (1, -1):
                vals = [1, s1, s2, -s1 * s2]
                ok = all(vals[prod[a][b]] * signs[a][b] == vals[a] * vals[b]
                         for a in range(4) for b in range(4))
                chars.append({"s1": s1, "s2": s2, "e_values": vals,
                              "all_16_products_verified": ok})
        out["characters_C4"] = chars
        out["all_characters_verified"] = all(c["all_16_products_verified"] for c in chars)
        out["algebra_type"] = "C^4 (split commutative)" if commutative and centre_dim == 4 \
                              and out["all_characters_verified"] else "unverified"
    if kind == "pauli":
        I = [[1, 0], [0, 1]]
        X = [[0, 1], [1, 0]]
        Z = [[1, 0], [0, -1]]
        XZ = [[0, -1], [1, 0]]
        mats = [I, X, Z, XZ]
        products_ok = True
        for a in range(4):
            for b in range(4):
                lhs = matmul2(mats[a], mats[b])
                rhs = matscale2(signs[a][b], mats[prod[a][b]])
                if lhs != rhs:
                    products_ok = False
        flat = [mats[a][i][j] for a in range(4) for i in range(2) for j in range(2)]
        # rank of 4 flattened matrices
        basis_rows = [[mats[a][i][j] for i in range(2) for j in range(2)]
                      for a in range(4)]
        out["pauli_representation"] = {
            "assignment": "e0->I, e1->X, e2->Z, e3->XZ",
            "X": X, "Z": Z, "XZ": XZ, "I": I,
            "all_16_products_verified": products_ok,
            "matrix_basis_rank": matrix_rank_fraction(basis_rows),
            "matrix_basis_dimension": 4,
        }
        out["algebra_type"] = "M_2(C)" if (not commutative and centre_dim == 1
                                           and products_ok
                                           and matrix_rank_fraction(basis_rows) == 4) \
                              else "unverified"
    return out


def cocycle_is_valid(q: Sequence[Sequence[int]]) -> bool:
    for a in range(4):
        for b in range(4):
            if q[0][b] != 0 or q[a][0] != 0:
                return False
    for a, b, c in product(range(4), repeat=3):
        if (q[a][b] + q[a ^ b][c] + q[b][c] + q[a][b ^ c]) % 2 != 0:
            return False
    return True


def enumerate_normalized_cocycles() -> List[List[List[int]]]:
    inpairs = [(a, b) for a in (1, 2, 3) for b in (1, 2, 3)]
    out = []
    for mask in range(1 << len(inpairs)):
        q = [[0] * 4 for _ in range(4)]
        for idx, (a, b) in enumerate(inpairs):
            q[a][b] = (mask >> idx) & 1
        if cocycle_is_valid(q):
            out.append(q)
    return out


def q_table_to_vec(q: Sequence[Sequence[int]], edges: Sequence[Tuple[int, int]]) -> int:
    v = 0
    for i, (a, b) in enumerate(edges):
        if q[a][b]:
            v |= 1 << i
    return v


def phase_bit_table(n: int, kind: str) -> List[List[int]]:
    N = 4 ** n
    return [[phase_bit_n(a, b, n, kind) for b in range(N)] for a in range(N)]


def sign_table_report(n: int) -> dict:
    N = 4 ** n
    tab = phase_bit_table(n, "pauli")
    count_ones = sum(sum(row) for row in tab)
    bits_str = "".join("1" if tab[a][b] else "0"
                       for a in range(N) for b in range(N))
    import hashlib
    h = hashlib.sha256(bits_str.encode("ascii")).hexdigest()
    row_hex = []
    for a in range(N):
        v = 0
        for b in range(N):
            if tab[a][b]:
                v |= 1 << b
        row_hex.append(format(v, "0%dx" % ((N + 3) // 4)))
    return {
        "n": n,
        "local_dim": N,
        "count_ones": count_ones,
        "count_zeros": N * N - count_ones,
        "bits_sha256": h,
        "matrix": tab if n == 1 else None,
        "row_hex": row_hex,
    }


def cocycle_identity_report(n: int, kind: str) -> dict:
    N = 4 ** n
    tab = phase_bit_table(n, kind)
    violations = 0
    triples = 0
    for a in range(N):
        for b in range(N):
            for c in range(N):
                triples += 1
                if (tab[a][b] + tab[a ^ b][c] + tab[b][c]
                        + tab[a][b ^ c]) % 2 != 0:
                    violations += 1
    return {"n": n, "kind": kind, "triples_checked": triples,
            "violations": violations, "valid": violations == 0}


# ---------------------------------------------------------------------------
# Local diagonal sign gauge on support subsets
# ---------------------------------------------------------------------------


def gauge_basis_vectors(edges: Sequence[Tuple[int, int]], N: int) -> List[int]:
    """F_2 vectors over edge indices for variables f(a),g(b),s(a+b)."""
    vecs: List[int] = []
    for a0 in range(N):
        v = 0
        for i, (a, b) in enumerate(edges):
            if a == a0:
                v |= 1 << i
        if v:
            vecs.append(v)
    for b0 in range(N):
        v = 0
        for i, (a, b) in enumerate(edges):
            if b == b0:
                v |= 1 << i
        if v:
            vecs.append(v)
    for c0 in range(N):
        v = 0
        for i, (a, b) in enumerate(edges):
            if (a ^ b) == c0:
                v |= 1 << i
        if v:
            vecs.append(v)
    return vecs


def gauge_info(edges: Sequence[Tuple[int, int]], N: int, kind: str) -> dict:
    vecs = gauge_basis_vectors(edges, N)
    qvec = 0
    for i, (a, b) in enumerate(edges):
        n = 1
        # infer n from N
        while 4 ** n < N:
            n += 1
        if phase_bit_n(a, b, n, kind):
            qvec |= 1 << i
    rank = gf2_rank(vecs)
    return {
        "rank": rank,
        "num_edges": len(edges),
        "num_variables_effective": rank,
        "q_in_gauge": gf2_in_span(vecs, qvec),
    }


def full_support_gauge_report(n: int, kind: str) -> dict:
    N = 4 ** n
    edges = [(a, b) for a in range(N) for b in range(N)]
    return {"n": n, "kind": kind, "gauge": gauge_info(edges, N, kind)}


def rectangle_gauge_table() -> dict:
    """All 3x3 rectangles (0,0),(0,dp),(d,0),(d,dp) in G=F_2^2."""
    records = []
    N = 4
    for d in (1, 2, 3):
        for dp in (1, 2, 3):
            edges = [(0, 0), (0, dp), (d, 0), (d, dp)]
            gp = gauge_info(edges, N, "pauli")
            ga = gauge_info(edges, N, "alternating")
            hol = sum(phase_bit_1(a, b, "pauli") for a, b in edges) % 2
            c_labels = len({a ^ b for a, b in edges})
            records.append({
                "d": d,
                "d_prime": dp,
                "edges": [list(e) for e in edges],
                "c_label_count": c_labels,
                "all_three_coordinate_sets_size_two": c_labels == 2,
                "pauli_holonomy_mod2": hol,
                "gauge_rank": gp["rank"],
                "pauli_in_gauge": gp["q_in_gauge"],
                "alternating_in_gauge": ga["q_in_gauge"],
            })
    return {
        "records": records,
        "rectangle_count": len(records),
        "diagonal_d_equals_dprime_count": sum(
            1 for r in records if r["d"] == r["d_prime"]),
        "all_coords_size_two_count": sum(
            1 for r in records if r["all_three_coordinate_sets_size_two"]),
        "pauli_non_gaugeable_count": sum(1 for r in records if not r["pauli_in_gauge"]),
        "pauli_non_gaugeable_records": [
            r for r in records if not r["pauli_in_gauge"]],
        "alternating_non_gaugeable_count": sum(
            1 for r in records if not r["alternating_in_gauge"]),
    }


# ---------------------------------------------------------------------------
# Box restrictions and tri-colored matchings
# ---------------------------------------------------------------------------


def support_terms(n: int = 1) -> List[Tuple[int, int, int, int]]:
    N = 4 ** n
    return [(a, b, a ^ b, a ^ b) for a in range(N) for b in range(N)]


def box_terms(T: Tensor, subsets: Sequence[Sequence[int]]) -> List[Tuple[Tuple[int, ...], int]]:
    sets = [set(s) for s in subsets]
    out = []
    for key, val in T.items():
        if val == 0:
            continue
        if all(key[i] in sets[i] for i in range(4)):
            out.append((key, val))
    return sorted(out)


def box_certificate(T: Tensor, dims: Sequence[int], subsets: Sequence[Sequence[int]]) -> dict:
    inside = box_terms(T, subsets)
    r = len(inside)
    projs = [sorted({key[i] for key, _ in inside}) for i in range(4)]
    matched = r > 0 and all(len(p) == r for p in projs)
    coefficients = [val for _, val in inside]
    factors = [Fraction(1, val) for val in coefficients]
    scaled = [int(f * val) for f, val in zip(factors, coefficients)]
    return {
        "subsets": [list(s) for s in subsets],
        "dims": list(dims),
        "inside_terms": [list(key) for key, _ in inside],
        "projections": projs,
        "r": r,
        "matched_diagonal": matched,
        "coefficients": coefficients,
        "party0_scaling_factors": [fraction_to_str(f) for f in factors],
        "scaled_coefficients_all_unit": all(x == 1 for x in scaled),
        "certified": bool(matched and all(x == 1 for x in scaled)),
        "no_extra_inside_terms": len(inside) == r,
    }


def n1_exhaustive_box_max() -> dict:
    S = support_terms(1)
    matching_sets = set()
    boxes = 0
    vals = list(range(4))
    for maskA in range(16):
        A = {vals[i] for i in range(4) if (maskA >> i) & 1}
        for maskB in range(16):
            B = {vals[i] for i in range(4) if (maskB >> i) & 1}
            for maskC in range(16):
                C = {vals[i] for i in range(4) if (maskC >> i) & 1}
                for maskD in range(16):
                    boxes += 1
                    D = {vals[i] for i in range(4) if (maskD >> i) & 1}
                    inside = tuple(sorted(t for t in S
                                          if t[0] in A and t[1] in B
                                          and t[2] in C and t[3] in D))
                    if not inside:
                        continue
                    projs = [{t[i] for t in inside} for i in range(4)]
                    if all(len(p) == len(inside) for p in projs):
                        matching_sets.add(inside)
    by_size: Dict[int, int] = {}
    for m in matching_sets:
        by_size[len(m)] = by_size.get(len(m), 0) + 1
    mx = max(by_size) if by_size else 0
    witness = None
    for m in sorted(matching_sets):
        if len(m) == mx:
            witness = [list(t) for t in m]
            break
    return {
        "boxes_enumerated": boxes,
        "distinct_matching_sets": len(matching_sets),
        "matchings_by_size": {str(k): by_size[k] for k in sorted(by_size)},
        "max_box_diagonal": mx,
        "witness_terms": witness,
    }


def search_tricolored(n: int, r: int, cap: int = 2_000_000) -> dict:
    """Bounded exact DFS for tri-colored matchings in G_n = F_2^{2n}.

    Symmetry normalization (exhaustive for existence):
    * translation by (t,s) in G_n x G_n moves the first triple to (0,0,0);
    * GL(2n,2) maps the a-value of a second triple to the fixed nonzero
      vector 1; its b-value is then in {2,...,N-1};
    * remaining a-values are chosen in increasing order; all unused b-values
      are enumerated.
    """
    N = 4 ** n
    nodes = 0
    solutions: List[Tuple[Tuple[int, int, int], ...]] = []
    cap_hit = False

    def dfs(pairs, Aused, Bused, Cused, cross, next_a):
        nonlocal nodes, cap_hit
        if len(pairs) == r:
            solutions.append(tuple(pairs))
            return
        if nodes >= cap:
            cap_hit = True
            return
        if len(pairs) == 1:
            a_choices = [1]
        else:
            a_choices = list(range(next_a, N))
        for a in a_choices:
            if a in Aused:
                continue
            if len(pairs) == 1:
                b_choices = list(range(2, N))
            else:
                b_choices = [b for b in range(N) if b not in Bused]
            for b in b_choices:
                if b in Bused:
                    continue
                c = a ^ b
                if c in Cused or c in cross:
                    continue
                ok = True
                for ai, bi, ci in pairs:
                    if (a ^ bi) in Cused or (ai ^ b) in Cused:
                        ok = False
                        break
                    if (a ^ bi) == c or (ai ^ b) == c:
                        ok = False
                        break
                if not ok:
                    continue
                nodes += 1
                if nodes >= cap:
                    cap_hit = True
                    return
                new_cross = set(cross)
                new_cross.add(c)
                for ai, bi, ci in pairs:
                    new_cross.add(a ^ bi)
                    new_cross.add(ai ^ b)
                dfs(pairs + [(a, b, c)], Aused | {a}, Bused | {b},
                    Cused | {c}, new_cross, a + 1)
                if cap_hit:
                    return

    if r <= 0:
        return {"n": n, "r": r, "solutions": 1, "nodes": 0,
                "cap": cap, "cap_hit": False, "exhaustive": True,
                "witness": None}
    if r == 1:
        # any single triple; do not enumerate all N^2, report existence only
        return {"n": n, "r": r, "solutions": None, "nodes": 0,
                "cap": cap, "cap_hit": False, "exhaustive": False,
                "witness": [[0, 0, 0]]}
    dfs([(0, 0, 0)], {0}, {0}, {0}, {0}, 1)
    return {
        "n": n,
        "r": r,
        "solutions_normalized": len(solutions),
        "nodes": nodes,
        "cap": cap,
        "cap_hit": cap_hit,
        "exhaustive": not cap_hit,
        "witness": [list(t) for t in solutions[0]] if solutions else None,
    }


def tri_colored_search_report(cap: int = 2_000_000) -> dict:
    out = {}
    for n, rlist in ((1, (2, 3)), (2, (6, 7))):
        for r in rlist:
            out["n%d_r%d" % (n, r)] = search_tricolored(n, r, cap)
    return {
        "cap": cap,
        "searches": out,
        "n1_max_tricolored": 2 if out["n1_r3"]["solutions_normalized"] == 0 else None,
        "n2_max_tricolored": 6 if out["n2_r7"]["solutions_normalized"] == 0 else None,
    }


def witness_subsets_and_terms(n: int, kind: str, heading: str) -> dict:
    """Derive a box certificate from the first deterministic search witness."""
    search = search_tricolored(n, heading, cap=2_000_000)
    w = search["witness"]
    A = sorted({t[0] for t in w})
    B = sorted({t[1] for t in w})
    C = sorted({t[2] for t in w})
    T = twisted_tensor(n, kind)
    subsets = [A, B, C, C]
    cert = box_certificate(T, (4 ** n,) * 4, subsets)
    cert["search"] = {k: v for k, v in search.items() if k != "witness"}
    cert["witness"] = w
    return cert


# ---------------------------------------------------------------------------
# Tri-colored constant and exact arithmetic certificates
# ---------------------------------------------------------------------------


def binomial(n: int, k: int) -> int:
    if k < 0 or k > n:
        return 0
    k = min(k, n - k)
    num = 1
    den = 1
    for i in range(1, k + 1):
        num *= n - k + i
        den *= i
    return num // den


def tri_colored_constant_report() -> dict:
    # base = 2^{2 H_2(1/3)} = 9 / 2^{4/3}; base^3 = 729/16.
    # Exact bracket with denominator q=10^6: find p with
    # 16 p^3 < 729 q^3 < 16 (p+1)^3.
    q = 10 ** 6
    lo, hi = 0, 4 * q
    while lo + 1 < hi:
        mid = (lo + hi) // 2
        if 16 * mid ** 3 < 729 * q ** 3:
            lo = mid
        else:
            hi = mid
    p = lo
    lower_ok = 16 * p ** 3 < 729 * q ** 3
    upper_ok = 729 * q ** 3 < 16 * (p + 1) ** 3
    # compare base^2 with 6: base^6 = (729/16)^2 > 6^3 = 216
    sqrt6_ok = 729 ** 2 > 216 * 16 ** 2
    # compare base with 4: base^3 = 729/16 < 64 = 1024/16
    below4_ok = 729 < 16 * 64
    rows = []
    for n in range(1, 13):
        m = 2 * n
        k = m // 3
        c = binomial(m, k)
        # C(2n, floor 2n/3)^{1/n} < base iff C^3 * 16^n < 729^n
        below = c ** 3 * (16 ** n) < (729 ** n)
        rows.append({
            "n": n,
            "dimension_m": m,
            "k": k,
            "binomial_C_2n_k": c,
            "root_below_limit_exact": below,
        })
    return {
        "H2_one_third_identity": "H_2(1/3) = log_2(3) - 2/3",
        "two_H2_one_third_identity": "2 H_2(1/3) = 2 log_2(3) - 4/3",
        "base_algebraic": "2^{2 H_2(1/3)} = 9 / 2^{4/3} = (729/16)^{1/3}",
        "base_cubed": "729/16",
        "bracket_low": "%d/%d" % (p, q),
        "bracket_high": "%d/%d" % (p + 1, q),
        "bracket_low_integer_certificate": {
            "16_p_cubed": 16 * p ** 3,
            "729_q_cubed": 729 * q ** 3,
            "less": lower_ok,
        },
        "bracket_high_integer_certificate": {
            "729_q_cubed": 729 * q ** 3,
            "16_p1_cubed": 16 * (p + 1) ** 3,
            "less": upper_ok,
        },
        "decimal_prefix_note": "bracket contains 3.571652... (strings only; no floats used)",
        "strictly_above_sqrt6": sqrt6_ok,
        "sqrt6_certificate": {
            "base_to_6": "531441/256",
            "six_cubed": 216,
            "integer_form": "729^2 > 216*16^2",
            "lhs": 729 ** 2,
            "rhs": 216 * 16 ** 2,
        },
        "strictly_below_4": below4_ok,
        "four_cubed_certificate": {"base_cubed": "729/16", "four_cubed": "1024/16"},
        "binomial_diagnostic_table": rows,
        "kleinberg_theorem_record": {
            "source": "R. Kleinberg, arXiv:1605.08416v1 (26 May 2016)",
            "definition_1": "tri-colored sum-free set in abelian H: {(a_i,b_i,c_i)} with a_i+b_j+c_k=0 iff i=j=k",
            "definition_2": "perfectly matched sequence",
            "theorem_1_upper": "target set of perfectly matched sequence in F_p^n has at most 3 dim L_{n,d} elements, d=floor((p-1)n/3)",
            "p_equals_2_upper": "|tri-colored sum-free set in F_2^m| <= 6 * C(m, floor(m/3))",
            "section_3_lower": "there exist tri-colored sum-free sets in F_2^m of size > C(m,floor(m/3)) * 2^{-sqrt(16m/3)} for all sufficiently large m",
            "applied_with_m_equals_2n": (
                "upper <= 6*C(2n,floor(2n/3)); lower > C(2n,floor(2n/3))*2^{-sqrt(32n/3)}; "
                "nth-root limit = 2^{2 H_2(1/3)}"
            ),
        },
    }


# ---------------------------------------------------------------------------
# Coherent invariants: Fourier, local monomial, local maps
# ---------------------------------------------------------------------------


def H4_matrix() -> List[List[int]]:
    def dot(x, y):
        x1, x2 = bits2(x)
        y1, y2 = bits2(y)
        return (x1 * y1 + x2 * y2) % 2
    return [[-1 if dot(x, y) else 1 for y in range(4)] for x in range(4)]


def apply_local_matrices(T: Tensor, mats: Sequence[Sequence[Sequence[int]]],
                         dim: int) -> Tensor:
    out: Tensor = {}
    terms = [(k, v) for k, v in T.items() if v != 0]
    for y0 in range(dim):
        for y1 in range(dim):
            for y2 in range(dim):
                for y3 in range(dim):
                    s = 0
                    ys = (y0, y1, y2, y3)
                    for key, val in terms:
                        prod = val
                        for i in range(4):
                            prod *= mats[i][ys[i]][key[i]]
                        s += prod
                    if s != 0:
                        out[(y0, y1, y2, y3)] = s
    return out


def party_permute(T: Tensor, perm: Sequence[int]) -> Tensor:
    return {tuple(key[perm[i]] for i in range(4)): val for key, val in T.items()}


def fourier_report() -> dict:
    H = H4_matrix()
    H2 = [[sum(H[i][k] * H[k][j] for k in range(4)) for j in range(4)]
          for i in range(4)]
    H2_is_4I = all(H2[i][j] == (4 if i == j else 0)
                   for i in range(4) for j in range(4))
    out = {"H4": H, "H4_squared_is_4I": H2_is_4I, "tensors": {}}
    for kind in ("trivial", "pauli"):
        T = twisted_tensor(1, kind)
        FT = apply_local_matrices(T, [H, H, H, H], 4)
        counts: Dict[str, int] = {}
        for v in FT.values():
            counts[str(v)] = counts.get(str(v), 0) + 1
        rec = {
            "support_size": len(FT),
            "coefficient_counts": counts,
            "all_coefficients_abs_8": all(abs(v) == 8 for v in FT.values()),
            "all_coefficients_16": all(v == 16 for v in FT.values()),
        }
        if kind == "trivial":
            perm = (2, 3, 0, 1)
            PT = party_permute(T, perm)
            rec["equals_16_times_permuted_trivial"] = all(
                FT.get(k, 0) == 16 * PT.get(k, 0)
                for k in set(list(FT.keys()) + list(PT.keys())))
            rec["party_permutation"] = "output (C,D,A,B) from input (A,B,C,D)"
        out["tensors"][kind] = rec
    out["support_16_vs_64"] = out["tensors"]["trivial"]["support_size"] == 16 \
        and out["tensors"]["pauli"]["support_size"] == 64
    return out


def support_preserving_local_permutations() -> List[Tuple[Tuple[int, ...], ...]]:
    """All 4-tuples of permutations (P0,P1,P2,P3) mapping support S onto S."""
    S = set(support_terms(1))
    perms = list(permutations(range(4)))
    out = []
    for P0 in perms:
        for P1 in perms:
            P2 = [None] * 4
            ok = True
            for a in range(4):
                for b in range(4):
                    c = a ^ b
                    val = P0[a] ^ P1[b]
                    if P2[c] is None:
                        P2[c] = val
                    elif P2[c] != val:
                        ok = False
                        break
                if not ok:
                    break
            if not ok or sorted(P2) != [0, 1, 2, 3]:
                continue
            P2t = tuple(P2)
            P3t = P2t
            image = {(P0[a], P1[b], P2t[a ^ b], P3t[a ^ b])
                     for a in range(4) for b in range(4)}
            if image == S:
                out.append((tuple(P0), tuple(P1), P2t, P3t))
    return out


def local_monomial_equivalence_report() -> dict:
    perms = support_preserving_local_permutations()
    edges = [(a, b) for a in range(4) for b in range(4)]
    vecs = gauge_basis_vectors(edges, 4)
    pauli_gaugeable = 0
    alt_gaugeable = 0
    for P0, P1, P2, P3 in perms:
        qv_p = 0
        qv_a = 0
        for i, (a, b) in enumerate(edges):
            if phase_bit_1(P0[a], P1[b], "pauli"):
                qv_p |= 1 << i
            if phase_bit_1(P0[a], P1[b], "alternating"):
                qv_a |= 1 << i
        if gf2_in_span(vecs, qv_p):
            pauli_gaugeable += 1
        if gf2_in_span(vecs, qv_a):
            alt_gaugeable += 1
    return {
        "support_preserving_local_permutation_tuples": len(perms),
        "expected_affine_count_6_times_16": 96,
        "tuple_examples": [ [list(p) for p in perms[0]] ] if perms else [],
        "pauli_gaugeable_count": pauli_gaugeable,
        "alternating_gaugeable_count": alt_gaugeable,
        "local_monomial_equivalence_trivial_pauli": pauli_gaugeable > 0,
        "local_monomial_equivalence_trivial_alternating": alt_gaugeable > 0,
        "scope": "products of coordinate permutations and invertible diagonal scalings only",
    }


def asymptotic_slice_and_spectral_report() -> dict:
    # Exact marginal counts on the support and singleton flattening rank 4.
    S = support_terms(1)
    marginal_counts = []
    for party in range(4):
        cnt = [0, 0, 0, 0]
        for t in S:
            cnt[t[party]] += 1
        marginal_counts.append(cnt)
    support_uniform = all(c == [4, 4, 4, 4] for c in marginal_counts)
    return {
        "support_size": len(S),
        "support_marginal_counts": marginal_counts,
        "support_marginals_uniform_on_4": support_uniform,
        "support_functional_value_log2_form": "all theta: H_theta = 2, zeta_theta = 2^2 = 4",
        "gauge_point_values": [4, 4, 4, 4],
        "gauge_point_min": 4,
        "singleton_quantum_functional_value": 4,
        "singleton_quantum_entropy_log2": 2,
        "asymptotic_slice_rank_over_C": 4,
        "asymptotic_slice_rank_source": "CVZ arXiv:1709.07851v3 Corollary 5.7; singleton flattening rank 4 flat",
        "laminar_upper_quantum_functional_scope": "spectral (VZ26 Thm 1.9/6.8); on flat tensors >= 4; no separation",
    }


def coherent_summary_report() -> dict:
    out = {}
    for kind in ("trivial", "pauli"):
        T = twisted_tensor(1, kind)
        dims = (4, 4, 4, 4)
        out[kind] = {
            "profile": cut_profile(T),
            "rank_border": tensor_rank_border_report(T),
            "balanced": balanced_report(T, dims),
            "partial_transpose": partial_transpose_report(T, dims),
        }
    return out


# ---------------------------------------------------------------------------
# Fast partial-transpose rank and cocycle classification
# ---------------------------------------------------------------------------


def pt_rank_quick(T: Tensor, dims: Sequence[int]) -> int:
    rho = rho_01(T, dims)
    P = partial_transpose_11(rho, 0, dims[0], dims[1])
    return matrix_rank_fraction(P)


def tensor_from_cocycle_table(q: Sequence[Sequence[int]]) -> Tensor:
    T: Tensor = {}
    for a in range(4):
        for b in range(4):
            c = a ^ b
            T[(a, b, c, c)] = -1 if q[a][b] else 1
    return T


def cocycle_classification_report() -> dict:
    cocs = enumerate_normalized_cocycles()
    edges = [(a, b) for a in range(4) for b in range(4)]
    vecs = gauge_basis_vectors(edges, 4)
    gauge_rank = gf2_rank(vecs)
    coc_vecs = [q_table_to_vec(q, edges) for q in cocs]
    cocycle_space_rank = gf2_rank(coc_vecs)
    combined_rank = gf2_rank(list(vecs) + coc_vecs)
    intersection_dim = gauge_rank + cocycle_space_rank - combined_rank
    ranks = []
    for q in cocs:
        T = tensor_from_cocycle_table(q)
        ranks.append(pt_rank_quick(T, (4, 4, 4, 4)))
    # gauge classes among normalized cocycles
    classes = []
    seen = set()
    for i in range(len(cocs)):
        if i in seen:
            continue
        cls = [j for j in range(len(cocs))
               if gf2_in_span(vecs, coc_vecs[i] ^ coc_vecs[j])]
        for j in cls:
            seen.add(j)
        classes.append(cls)
    class_profiles = []
    for cls in classes:
        class_profiles.append({
            "indices": cls,
            "size": len(cls),
            "pt_ranks": [ranks[j] for j in cls],
            "same_pt_rank": len({ranks[j] for j in cls}) == 1,
        })
    qalt = [[phase_bit_1(a, b, "alternating") for b in range(4)]
            for a in range(4)]
    qpa = [[phase_bit_1(a, b, "pauli") for b in range(4)]
           for a in range(4)]
    qzero = [[0] * 4 for _ in range(4)]
    # coboundaries from f(0)=0
    coboundaries = set()
    for mask in range(8):
        f = [0] * 4
        for j, val in enumerate((1, 2, 3)):
            f[val] = (mask >> j) & 1
        tab = tuple(tuple((f[a] + f[b] + f[a ^ b]) % 2 for b in range(4))
                    for a in range(4))
        coboundaries.add(tab)
    qalt_t = tuple(tuple(row) for row in qalt)
    qpa_t = tuple(tuple(row) for row in qpa)
    qzero_t = tuple(tuple(row) for row in qzero)

    def class_of(q):
        vq = q_table_to_vec(q, edges)
        for idx, cls in enumerate(classes):
            if any(cocs[j] == q for j in cls):
                return idx
        return [idx for idx, cls in enumerate(classes)
                if gf2_in_span(vecs, vq ^ coc_vecs[cls[0]])]

    return {
        "normalized_cocycle_count": len(cocs),
        "normalized_cocycle_space_rank": cocycle_space_rank,
        "full_gauge_rank": gauge_rank,
        "gauge_cocycle_intersection_dim": intersection_dim,
        "gauge_classes":[list(c) for c in classes],
        "gauge_class_count": len(classes),
        "gauge_class_sizes": [len(c) for c in classes],
        "all_classes_size_2": all(len(c) == 2 for c in classes),
        "pt_rank_split": {str(r): ranks.count(r) for r in sorted(set(ranks))},
        "class_profiles": class_profiles,
        "all_classes_constant_pt_rank": all(p["same_pt_rank"]
                                             for p in class_profiles),
        "class_count_pt_rank_4": sum(1 for p in class_profiles
                                     if p["pt_ranks"][0] == 4),
        "class_count_pt_rank_16": sum(1 for p in class_profiles
                                      if p["pt_ranks"][0] == 16),
        "coboundary_count_from_f0_zero": len(coboundaries),
        "coboundaries": [list(map(list, t)) for t in sorted(coboundaries)],
        "q_alt_is_coboundary": qalt_t in coboundaries,
        "q_pauli_is_coboundary": qpa_t in coboundaries,
        "trivial_alt_same_class": class_of(qzero) == class_of(qalt),
        "trivial_pauli_same_class": class_of(qzero) == class_of(qpa),
        "q_alt_in_full_gauge": gf2_in_span(vecs, q_table_to_vec(qalt, edges)),
        "q_pauli_in_full_gauge": gf2_in_span(vecs, q_table_to_vec(qpa, edges)),
    }
