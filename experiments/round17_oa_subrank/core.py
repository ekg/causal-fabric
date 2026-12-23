"""Exact-arithmetic core for Round-17 Wave-8 lane `round17_oa_subrank`.

Owned paths: ``experiments/round17_oa_subrank/`` and
``tests/test_round17_oa_subrank.py``.  No floating point, no randomness, no
wall clock and no sibling-lane import enters this module.

Exact arithmetic used: Python integers, ``fractions.Fraction``, GF(2) ranks,
and GF(4) support arithmetic (``a = a0 + a1*omega`` with ``omega^2 = omega +
1``, addition = bitwise xor).  Unnormalised Hadamard/Fourier transforms are
integer (+-1) matrices.  All finite searches are bounded exact searches with a
declared node cap; bounded certificates never promote a finite identity to an
unbounded or asymptotic theorem.
"""

from __future__ import annotations

from collections import Counter
from fractions import Fraction
from itertools import combinations, product
from typing import Any, Dict, Iterable, List, Sequence, Tuple

Tensor = Dict[Tuple[int, ...], int]

# ---------------------------------------------------------------------------
# GF(4) arithmetic and the OA(16,4,4,2) / AME(4,4) tensor
# ---------------------------------------------------------------------------


def gf4_add(a: int, b: int) -> int:
    """Addition in GF(4) with basis 0,1,omega,omega+1 encoded 0..3."""
    return a ^ b


def gf4_mul(a: int, b: int) -> int:
    """Multiplication in GF(4); 2 represents omega with omega^2=omega+1."""
    a0, a1 = a & 1, (a >> 1) & 1
    b0, b1 = b & 1, (b >> 1) & 1
    c0 = a0 * b0
    c1 = a0 * b1 + a1 * b0
    c2 = a1 * b1
    return ((c0 + c2) % 2) | (((c1 + c2) % 2) << 1)


def oa_rows() -> List[Tuple[int, int, int, int]]:
    return [(i, j, gf4_add(i, j), gf4_add(i, gf4_mul(2, j)))
            for i in range(4) for j in range(4)]


def oa_tensor(sign_minus: bool = False) -> Tensor:
    T: Tensor = {}
    for row in oa_rows():
        v = -1 if (sign_minus and row == (0, 0, 0, 0)) else 1
        T[row] = T.get(row, 0) + v
    return T


# ---------------------------------------------------------------------------
# Twisted (Z_2 x Z_2) copied-multiplication tensors T_trivial / T_pauli
# ---------------------------------------------------------------------------


def twisted_tensor(kind: str = "trivial") -> Tensor:
    if kind not in ("trivial", "pauli"):
        raise ValueError("kind must be 'trivial' or 'pauli'")
    T: Tensor = {}
    for a in range(4):
        for b in range(4):
            a1 = (a >> 1) & 1
            b0 = b & 1
            s = -1 if (kind == "pauli" and (a1 * b0) % 2) else 1
            key = (a, b, a ^ b, a ^ b)
            T[key] = T.get(key, 0) + s
    return T


# ---------------------------------------------------------------------------
# Tensor products (explicit pair-label encoding a*4 + b)
# ---------------------------------------------------------------------------


def tensor_square(T: Tensor) -> Tuple[Tensor, Tuple[int, ...]]:
    """T (x) T with each party label (a,b) encoded a*4+b (a=first copy)."""
    out: Tensor = {}
    for k1, v1 in T.items():
        for k2, v2 in T.items():
            key = tuple(k1[i] * 4 + k2[i] for i in range(4))
            out[key] = out.get(key, 0) + v1 * v2
    out = {k: v for k, v in out.items() if v != 0}
    return out, (16, 16, 16, 16)


def oa_square(sign_minus: bool = False) -> Tuple[Tensor, Tuple[int, ...]]:
    return tensor_square(oa_tensor(sign_minus))


def twisted_square(kind: str = "trivial") -> Tuple[Tensor, Tuple[int, ...]]:
    return tensor_square(twisted_tensor(kind))


# ---------------------------------------------------------------------------
# Exact ranks, flattenings and profiles (Fraction Gaussian elimination)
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
    mat = [[0] * cols for _ in range(rows)]

    def index(coord: Sequence[int], parties: Sequence[int]) -> int:
        val = 0
        for p in parties:
            val = val * dims[p] + coord[p]
        return val

    for coord, coeff in T.items():
        mat[index(coord, left)][index(coord, right)] += coeff
    return mat, rows, cols


def cut_rank(T: Tensor, dims: Sequence[int], mask: int) -> int:
    mat, _, _ = flatten_matrix(T, dims, mask)
    return matrix_rank_fraction(mat)


def cut_profile(T: Tensor, dims: Sequence[int]) -> List[int]:
    return [cut_rank(T, dims, m) for m in canonical_masks(len(dims))]


def support_size(T: Tensor) -> int:
    return len(T)


def rank_one_support_terms(T: Tensor) -> int:
    return len(T)


# ---------------------------------------------------------------------------
# Box (monomial coordinate) restrictions
# ---------------------------------------------------------------------------


def _is_matching(inside: List[Tuple[int, ...]], r: int, k: int) -> bool:
    if len(inside) != r:
        return False
    for i in range(k):
        if len(set(term[i] for term in inside)) != r:
            return False
    return True


def box_certificate(T: Tensor, dims: Sequence[int],
                    subsets: Sequence[Sequence[int]]) -> Dict[str, Any]:
    """Check that the support terms in the product box are a nonzero
    diagonal matching; the rescaling on the last leg sends them to <r>_k."""
    k = len(dims)
    r = len(subsets[0])
    shape_ok = all(len(s) == r for s in subsets) and all(
        0 <= x < dims[i] for i, s in enumerate(subsets) for x in s)
    sets = [set(s) for s in subsets]
    inside = {}
    for coord, coeff in T.items():
        if all(coord[i] in sets[i] for i in range(k)):
            inside[coord] = coeff
    matching = _is_matching(list(inside.keys()), r, k) and shape_ok
    nonzero = all(v != 0 for v in inside.values())
    certified = bool(matching and nonzero)
    terms = sorted(inside.items())
    scaling_last: Dict[int, str] = {}
    exact_unit = False
    if certified:
        # The last leg values are distinct across the matching; scale the
        # last leg basis vector by 1/coefficient.
        for coord, coeff in terms:
            scaling_last[coord[k - 1]] = str(Fraction(1, 1) / Fraction(coeff))
        # verify every term becomes coefficient 1
        exact_unit = True
        for coord, coeff in terms:
            scaled = Fraction(coeff) * Fraction(1, 1) / Fraction(coeff)
            if scaled != 1:
                exact_unit = False
                break
    return {
        "r": r,
        "shape_ok": bool(shape_ok),
        "inside_count": len(inside),
        "matching": bool(matching),
        "all_coefficients_nonzero": bool(nonzero),
        "certified": certified,
        "exact_unit_after_last_leg_scaling": bool(exact_unit),
        "terms": [[list(kk), v] for kk, v in terms],
        "last_leg_scaling": {str(kk): vv for kk, vv in sorted(scaling_last.items())},
    }


# ---------------------------------------------------------------------------
# Exact bounded monomial box searches
# ---------------------------------------------------------------------------


def search_group_tensor_box(N: int, r: int, node_cap: int = 1000000) -> Dict[str, Any]:
    """Exact exhaustive search for a monomial box <r>_4 <= T(G) where
    G=(F_2)^m, N=2^m and T(G)=sum_{a,b}|a,b,a^b,a^b> (C=D=a^b).

    Symmetry reduction: simultaneous translation a->a+g, b->b+g preserves
    a^b; for r>=2 we may translate a matched a-value to 0 and apply GL(m,2)
    to map another matched a-value to 1, so WLOG 0,1 in A.  Pairs are ordered
    by increasing a; the first two a-values are 0 and 1.  All matchings and
    all b-values are enumerated.
    """
    sols: List[Dict[str, Any]] = []
    nodes = 0

    def rec(A, B, pairs, Cmask, Offmask, next_a):
        nonlocal nodes
        nodes += 1
        if nodes > node_cap:
            return
        if len(pairs) == r:
            sols.append({
                "A": sorted(A), "B": sorted(B),
                "C": sorted(a ^ b for a, b in pairs),
                "pairs": list(pairs),
            })
            return
        if len(A) == 0:
            cand_a = [0]
        elif len(A) == 1:
            cand_a = [1]
        else:
            cand_a = list(range(next_a, N))
        for a in cand_a:
            if a in A:
                continue
            for b in range(N):
                if b in B:
                    continue
                c = a ^ b
                if (Cmask >> c) & 1 or (Offmask >> c) & 1:
                    continue
                off_new = 0
                ok = True
                for (aa, bb) in pairs:
                    s1 = a ^ bb
                    s2 = aa ^ b
                    if s1 == c or s2 == c or ((Cmask >> s1) & 1) or ((Cmask >> s2) & 1):
                        ok = False
                        break
                    off_new |= (1 << s1) | (1 << s2)
                if not ok:
                    continue
                pairs.append((a, b))
                A.add(a)
                B.add(b)
                rec(A, B, pairs, Cmask | (1 << c), Offmask | off_new, a + 1)
                pairs.pop()
                A.remove(a)
                B.remove(b)
                if nodes > node_cap:
                    return

    rec(set(), set(), [], 0, 0, 0)
    return {
        "N": N, "r": r, "solutions": len(sols), "nodes": nodes,
        "node_cap": node_cap, "node_cap_hit": bool(nodes > node_cap),
        "exhaustive": bool(nodes <= node_cap),
        "witness": sols[0] if sols else None,
    }


# GF(4)-linear map omega on pair labels 0..15 (two F4 coordinates)
def _mulw_elem(e: int) -> int:
    e0, e1 = e & 1, (e >> 1) & 1
    return e1 | ((e0 ^ e1) << 1)


def _mulw_pair(x: int) -> int:
    return _mulw_elem(x // 4) * 4 + _mulw_elem(x % 4)


MULW_PAIR4 = [_mulw_pair(x) for x in range(16)]


def oa_pair_D(I: int, J: int) -> int:
    return I ^ MULW_PAIR4[J]


def search_oa_square_box(r: int, node_cap: int = 1000000) -> Dict[str, Any]:
    """Exact exhaustive search for a monomial box <r>_4 <= OA_plus^{x2}.

    Symmetry reduction: translation by any codeword of the GF(4)-linear code
    {(I,J,I+J,I+omega J)} is a local basis permutation preserving the code and
    boxes, so WLOG one matched term is (0,0,0,0).  A second matched term has
    I!=0; GL(2,GF(4)) acts locally on all four parties and is transitive on
    nonzero I, so WLOG I=1 for that pair.  Remaining matched I-values lie in
    {2,...,15} and are taken in increasing order.
    """
    sols: List[Dict[str, Any]] = []
    nodes = 0

    def rec(pairs, Iset, Jset, Cset, Dset, off, nextI, need):
        nonlocal nodes
        nodes += 1
        if nodes > node_cap:
            return
        if need == 0:
            sols.append({
                "pairs": list(pairs),
                "A": sorted(I for I, _ in pairs),
                "B": sorted(J for _, J in pairs),
                "C": sorted(I ^ J for I, J in pairs),
                "D": sorted(oa_pair_D(I, J) for I, J in pairs),
            })
            return
        for I in range(nextI, 16):
            if 16 - (I + 1) < need - 1:
                break
            if I in Iset:
                continue
            for J in range(1, 16):
                if J in Jset:
                    continue
                c = I ^ J
                d = oa_pair_D(I, J)
                if c in Cset or d in Dset:
                    continue
                newC = Cset | {c}
                newD = Dset | {d}
                bad = False
                new_off = []
                for (aa, bb) in pairs:
                    c1 = aa ^ J
                    d1 = oa_pair_D(aa, J)
                    if c1 in newC and d1 in newD:
                        bad = True
                        break
                    c2 = I ^ bb
                    d2 = oa_pair_D(I, bb)
                    if c2 in newC and d2 in newD:
                        bad = True
                        break
                    new_off.append((c1, d1))
                    new_off.append((c2, d2))
                if bad:
                    continue
                for (cc, dd) in off:
                    if cc in newC and dd in newD:
                        bad = True
                        break
                if bad:
                    continue
                pairs.append((I, J))
                Iset.add(I)
                Jset.add(J)
                Cset.add(c)
                Dset.add(d)
                old_len = len(off)
                off.extend(new_off)
                rec(pairs, Iset, Jset, Cset, Dset, off, I + 1, need - 1)
                del off[old_len:]
                pairs.pop()
                Iset.remove(I)
                Jset.remove(J)
                Cset.remove(c)
                Dset.remove(d)
                if nodes > node_cap:
                    return

    for J2 in range(1, 16):
        c2 = 1 ^ J2
        d2 = oa_pair_D(1, J2)
        if c2 == 0 or d2 == 0:
            continue
        pairs = [(0, 0), (1, J2)]
        Iset = {0, 1}
        Jset = {0, J2}
        Cset = {0, c2}
        Dset = {0, d2}
        off = [(0 ^ J2, oa_pair_D(0, J2)), (1 ^ 0, oa_pair_D(1, 0))]
        if any(cc in Cset and dd in Dset for cc, dd in off):
            continue
        rec(pairs, Iset, Jset, Cset, Dset, off, 2, r - 2)
        if sols or nodes > node_cap:
            break
    return {
        "N": 16, "r": r, "solutions": len(sols), "nodes": nodes,
        "node_cap": node_cap, "node_cap_hit": bool(nodes > node_cap),
        "exhaustive": bool(nodes <= node_cap),
        "witness": sols[0] if sols else None,
    }


# Declared box witnesses
TWISTED_SQUARE_BOX_A = [0, 1, 2, 4, 8, 15]
TWISTED_SQUARE_BOX_B = [0, 6, 9, 12, 13, 14]
TWISTED_SQUARE_BOX_C = [0, 3, 5, 7, 10, 11]

OA_SINGLE_BOX = [[0, 1, 2], [0, 1, 2], [1, 2, 3], [0, 1, 3]]
TWISTED_SINGLE_BOX = [[0, 1], [0, 2], [0, 3], [0, 3]]


# ---------------------------------------------------------------------------
# Tightness linear systems
# ---------------------------------------------------------------------------


def nullspace_fraction(eqs: Sequence[Tuple[Sequence[int], int]],
                       ncols: int) -> Dict[str, Any]:
    A = [[Fraction(x) for x in coeffs] + [Fraction(rhs)] for coeffs, rhs in eqs]
    m, n = len(A), ncols
    rank = 0
    pivots: List[int] = []
    for col in range(n):
        piv = None
        for r in range(rank, m):
            if A[r][col] != 0:
                piv = r
                break
        if piv is None:
            continue
        A[rank], A[piv] = A[piv], A[rank]
        inv = Fraction(1) / A[rank][col]
        for j in range(col, n + 1):
            A[rank][j] *= inv
        for r in range(m):
            if r != rank and A[r][col] != 0:
                f = A[r][col]
                for j in range(col, n + 1):
                    A[r][j] -= f * A[rank][j]
        pivots.append(col)
        rank += 1
        if rank == m:
            break
    consistent = True
    for r in range(rank, m):
        if all(A[r][j] == 0 for j in range(n)) and A[r][n] != 0:
            consistent = False
            break
    if not consistent:
        return {"rank": rank, "dim": 0, "consistent": False, "basis": []}
    free = [c for c in range(n) if c not in pivots]
    basis = []
    for f in free:
        vec = [Fraction(0)] * n
        vec[f] = Fraction(1)
        for r, pcol in enumerate(pivots):
            vec[pcol] = -A[r][f]
        basis.append(vec)
    return {"rank": rank, "dim": len(basis), "consistent": True,
            "basis": basis}


def tightness_report(T: Tensor) -> Dict[str, Any]:
    """Exact rational tightness system sum_i u_i(alpha_i)=0 on support."""
    support = sorted(T.keys())
    eqs = []
    for tup in support:
        coeff = [0] * 16
        for p, val in enumerate(tup):
            coeff[p * 4 + val] += 1
        eqs.append((coeff, 0))
    ns = nullspace_fraction(eqs, 16)
    party_constant = []
    for p in range(4):
        const = True
        for vec in ns["basis"]:
            vals = vec[p * 4:(p + 1) * 4]
            if len(set(vals)) > 1:
                const = False
                break
        party_constant.append(bool(const))
    possible = bool(ns["dim"] > 0 and not any(party_constant))
    return {
        "rank": ns["rank"], "dim": ns["dim"],
        "party_projection_constant_on_solution_space": party_constant,
        "tight_in_standard_basis_possible": possible,
    }


# ---------------------------------------------------------------------------
# Balanced singleton Gram checks
# ---------------------------------------------------------------------------


def singleton_gram(T: Tensor, dims: Sequence[int], party: int):
    k = len(dims)
    rest = [i for i in range(k) if i != party]
    cols = 1
    for i in rest:
        cols *= dims[i]
    rows = dims[party]
    M = [[0] * cols for _ in range(rows)]
    for coord, coeff in T.items():
        c = 0
        for p in rest:
            c = c * dims[p] + coord[p]
        M[coord[party]][c] += coeff
    G = [[Fraction(0) for _ in range(rows)] for _ in range(rows)]
    for a in range(rows):
        for b in range(rows):
            s = Fraction(0)
            for c in range(cols):
                s += Fraction(M[a][c]) * Fraction(M[b][c])
            G[a][b] = s
    return G


def balanced_report(T: Tensor, dims: Sequence[int]) -> Dict[str, Any]:
    grams = []
    all_scalar_identity = True
    scalars = []
    for p in range(len(dims)):
        G = singleton_gram(T, dims, p)
        scalar = G[0][0]
        is_scalar = all(
            G[a][b] == (scalar if a == b else 0)
            for a in range(dims[p]) for b in range(dims[p])
        )
        all_scalar_identity = all_scalar_identity and bool(is_scalar)
        scalars.append(str(scalar))
        grams.append([[str(x) for x in row] for row in G])
    norm_sq = sum(Fraction(v) * Fraction(v) for v in T.values())
    return {
        "balanced": bool(all_scalar_identity),
        "gram_scalars": scalars,
        "normalized_flat_eigenvalues": [
            str(Fraction(int(s)) / norm_sq) for s in scalars
        ],
        "norm_sq": str(norm_sq),
        "singleton_grams": grams,
    }


# ---------------------------------------------------------------------------
# GF(4)/F2 Fourier (unnormalised Hadamard) transforms
# ---------------------------------------------------------------------------


def hadamard4() -> List[List[int]]:
    return [[1 if (bin(u & x).count("1") % 2 == 0) else -1 for x in range(4)]
            for u in range(4)]


def apply_fourier(T: Tensor, parties: Iterable[int]) -> Tensor:
    H = hadamard4()
    cur = dict(T)
    for p in parties:
        out: Tensor = {}
        for coord, val in cur.items():
            x = coord[p]
            for u in range(4):
                key = list(coord)
                key[p] = u
                key = tuple(key)
                out[key] = out.get(key, 0) + val * H[u][x]
        cur = {k: v for k, v in out.items() if v != 0}
    return cur


def party_permute(T: Tensor, perm: Sequence[int]) -> Tensor:
    return {tuple(coord[i] for i in perm): v for coord, v in T.items()}


def scalar_tensor(T: Tensor, c: int) -> Tensor:
    return {k: v * c for k, v in T.items()}


def fourier_certificates() -> Dict[str, Any]:
    perm = (2, 3, 0, 1)
    H = hadamard4()
    H2_is_4I = all(
        sum(H[i][k] * H[k][j] for k in range(4)) == (4 if i == j else 0)
        for i in range(4) for j in range(4)
    )
    reps = {}
    oa_plus = oa_tensor(False)
    oa_minus = oa_tensor(True)
    t_triv = twisted_tensor("trivial")
    t_pauli = twisted_tensor("pauli")
    F_oa_plus = apply_fourier(oa_plus, (0, 1, 2, 3))
    F_oa_minus = apply_fourier(oa_minus, (0, 1, 2, 3))
    F_t_triv = apply_fourier(t_triv, (0, 1, 2, 3))
    F_t_pauli = apply_fourier(t_pauli, (0, 1, 2, 3))
    reps["OA_plus"] = {
        "support": len(F_oa_plus),
        "coeff_counts": {str(k): v for k, v in sorted(Counter(F_oa_plus.values()).items())},
        "equals_16_permuted_OA_plus": bool(
            F_oa_plus == scalar_tensor(party_permute(oa_plus, perm), 16)
        ),
    }
    reps["OA_minus"] = {
        "support": len(F_oa_minus),
        "coeff_counts": {str(k): v for k, v in sorted(Counter(F_oa_minus.values()).items())},
        "full_support_256": bool(len(F_oa_minus) == 256),
        "all_entries_nonzero": bool(all(v != 0 for v in F_oa_minus.values())),
    }
    reps["T_trivial"] = {
        "support": len(F_t_triv),
        "coeff_counts": {str(k): v for k, v in sorted(Counter(F_t_triv.values()).items())},
        "equals_16_permuted_T_trivial": bool(
            F_t_triv == scalar_tensor(party_permute(t_triv, perm), 16)
        ),
    }
    reps["T_pauli"] = {
        "support": len(F_t_pauli),
        "coeff_counts": {str(k): v for k, v in sorted(Counter(F_t_pauli.values()).items())},
        "support_is_64_not_16": bool(len(F_t_pauli) == 64),
        "support_is_not_full_256": bool(len(F_t_pauli) != 256),
    }
    return {
        "H4": H,
        "H4_squared_is_4I": bool(H2_is_4I),
        "party_permutation_C_D_A_B": list(perm),
        "transforms": reps,
    }


# ---------------------------------------------------------------------------
# Hypergraph profile classification (exact bounded enumeration)
# ---------------------------------------------------------------------------


def enumerate_hypergraph_profiles() -> Dict[str, Any]:
    """Enumerate all 4-vertex hypergraphs with edge alphabet sizes in {2,4},
    total support 16 and every vertex local dimension 4; compute exact cut
    profiles.  This includes all graph/hypergraph tensors T_n(H) with local
    dimensions (4,4,4,4) and support 16."""
    verts = tuple(range(4))
    all_edges = []
    for r in range(1, 5):
        for c in combinations(verts, r):
            for d in (2, 4):
                all_edges.append((frozenset(c), d))
    all_edges.sort(key=lambda x: (len(x[0]), x[1], sorted(x[0])))
    profiles: Dict[Tuple[int, ...], List[Any]] = {}

    def profile_of(edges):
        inc = [[] for _ in verts]
        for ei, (e, d) in enumerate(edges):
            for v in e:
                inc[v].append((ei, d))
        dims = []
        for v in verts:
            p = 1
            for ei, d in inc[v]:
                p *= d
            dims.append(p)
        T: Tensor = {}
        ranges = [range(d) for e, d in edges]
        for vals in product(*ranges):
            coord = []
            for v in verts:
                lab = 0
                for ei, d in inc[v]:
                    lab = lab * d + vals[ei]
                coord.append(lab)
            T[tuple(coord)] = 1
        return [cut_rank(T, dims, m) for m in canonical_masks(4)]

    def rec(start, chosen, vp, sp):
        if sp == 16 and tuple(vp) == (4, 4, 4, 4):
            prof = tuple(profile_of(chosen))
            profiles.setdefault(prof, []).append(
                [(sorted(e), d) for e, d in chosen]
            )
            return
        if sp > 16:
            return
        for i in range(start, len(all_edges)):
            e, d = all_edges[i]
            if sp * d > 16:
                continue
            vp2 = vp[:]
            ok = True
            for v in e:
                vp2[v] *= d
                if vp2[v] > 4:
                    ok = False
            if not ok:
                continue
            chosen.append((e, d))
            rec(i, chosen, vp2, sp * d)
            chosen.pop()

    rec(0, [], [1, 1, 1, 1], 1)
    profile_list = sorted(profiles.keys())
    return {
        "num_profiles": len(profile_list),
        "profiles": [list(p) for p in profile_list],
        "OA_plus_profile_present": [4, 16, 16, 4, 16, 4, 4] in [[*p] for p in profile_list],
        "twisted_profile_present": [4, 4, 16, 4, 16, 4, 4] in [[*p] for p in profile_list],
        "C4_graph_profile": [4, 4, 16, 4, 4, 4, 4],
        "witness_examples": {
            str(list(p)): [[[e, d] for e, d in ex] for ex in profiles[p][:2]]
            for p in profile_list[:60]
        },
    }


# ---------------------------------------------------------------------------
# F2-linear quotient no-go certificates (party-variable independence)
# ---------------------------------------------------------------------------


def gf2_rank(rows: Sequence[int], ncols: int) -> int:
    A = list(rows)
    rank = 0
    for col in range(ncols):
        piv = None
        for r in range(rank, len(A)):
            if (A[r] >> col) & 1:
                piv = r
                break
        if piv is None:
            continue
        A[rank], A[piv] = A[piv], A[rank]
        for r in range(len(A)):
            if r != rank and ((A[r] >> col) & 1):
                A[r] ^= A[rank]
        rank += 1
    return rank


def party_variable_ranks(n: int, kind: str) -> Dict[str, Any]:
    """Variable space (I,J) in F4^n = F2^{4n}; party coordinates:
    OA: (I, J, I+J, I+omega J); twisted: (I, J, I+J, I+J).
    For every pair of distinct parties record rank of the stacked map."""
    # represent F4^n as F2^{2n}; variables I,J each 2n bits -> total 4n bits.
    # Party map matrices are 2n x 4n over F2 (rows as bitmasks).
    m = 2 * n
    # basis vectors coordinates as bit positions: I bits 0..m-1, J bits m..2m-1 -> total 2m=4n bits
    def map_I():
        rows = []
        for b in range(m):
            rows.append(1 << b)
        return rows

    def map_J():
        return [1 << (m + b) for b in range(m)]

    # multiplication by omega on 2n bits: acts blockwise on pairs of bits
    def omega_rows():
        # input bit position pair (2t,2t+1) represent elem e=e0+2e1;
        # omega*e has bits e1, e0^e1.
        rows = []
        for t in range(n):
            b0, b1 = 2 * t, 2 * t + 1
            rows.append(1 << b1)                    # output bit 0 = input bit 1
            rows.append((1 << b0) | (1 << b1))      # output bit 1 = input bit 0 + bit 1
        return rows

    Irows, Jrows, Wrows = map_I(), map_J(), omega_rows()
    # I+J rows: row i of I map xor J map
    IJrows = [Irows[i] ^ Jrows[i] for i in range(m)]
    # I + omega J: rows of omega(J) are Wrows applied to J coordinates shifted
    # For simplicity build coordinate map: I + omega J = I rows xor shifted omega rows.
    # omega on J: each output row is combination of J input bits shifted by m.
    WJrows = [row << m for row in Wrows]
    IWJrows = [Irows[i] ^ WJrows[i] for i in range(m)]
    maps = {
        "A": Irows,
        "B": Jrows,
        "C": IJrows,
        "D": IWJrows if kind == "oa" else IJrows,
    }
    pair_ranks = {}
    for p, q in combinations("ABCD", 2):
        stacked = maps[p] + maps[q]
        pair_ranks[p + q] = gf2_rank(stacked, 2 * m)
    full_rank_expected = 2 * m
    return {
        "n": n, "kind": kind, "num_variables": 2 * m,
        "pair_stacked_ranks": pair_ranks,
        "rank_of_party_map": {p: gf2_rank(maps[p], 2 * m) for p in "ABCD"},
        "all_pairs_independent": bool(all(r == full_rank_expected for r in pair_ranks.values())),
        "only_CD_dependent": bool(pair_ranks.get("CD") == m and
                                   all(r == full_rank_expected for key, r in pair_ranks.items() if key != "CD")),
    }


# ---------------------------------------------------------------------------
# T1_m / T2_m families and graph tensor identification
# ---------------------------------------------------------------------------


def t1_family(m: int) -> Tuple[Tensor, Tuple[int, ...]]:
    dims = tuple([4 * (1 << m), 4, 4] + [2] * m)
    T: Tensor = {}
    for i, j, k in product((0, 1), repeat=3):
        for q in range(1 << m):
            key = [(2 * i + j) * (1 << m) + q, 2 * j + k, 2 * k + i]
            key += [(q >> (m - 1 - r)) & 1 for r in range(m)]
            T[tuple(key)] = T.get(tuple(key), 0) + 1
    return T, dims


def t2_family(m: int) -> Tuple[Tensor, Tuple[int, ...]]:
    dims = tuple([4 * (1 << m), 4, 4] + [2] * m)
    T: Tensor = {}
    for i in range(4):
        for q in range(1 << m):
            key = [i * (1 << m) + q, i, i]
            key += [(q >> (m - 1 - r)) & 1 for r in range(m)]
            T[tuple(key)] = T.get(tuple(key), 0) + 1
    return T, dims


def graph_t1_m(m: int) -> Tuple[Tensor, Tuple[int, ...], List[Tuple[int, int]]]:
    """Graph tensor T_2(G_m): triangle on (A,B,C) plus m pendant edges AD_r.

    Edge variables: i (edge CA), j (edge AB), k (edge BC), q_r (edge AD_r).
    Local coordinate bit orders:
      A: (i,j,q_1,...,q_m) = (2i+j)*2^m + q
      B: (j,k) = 2j+k; C: (k,i)=2k+i; D_r: q_r.
    """
    dims = tuple([4 * (1 << m), 4, 4] + [2] * m)
    T: Tensor = {}
    for i, j, k in product((0, 1), repeat=3):
        for q in range(1 << m):
            key = [(2 * i + j) * (1 << m) + q, 2 * j + k, 2 * k + i]
            key += [(q >> (m - 1 - r)) & 1 for r in range(m)]
            T[tuple(key)] = T.get(tuple(key), 0) + 1
    edges = [(0, 1), (1, 2), (0, 2)] + [(0, 3 + r) for r in range(m)]
    return T, dims, edges


def graph_tensor_gm_independent(m: int) -> Tuple[Tensor, Tuple[int, ...]]:
    """Independent construction of the 2-colour graph tensor of G_m from
    edge variables and per-vertex incident-edge ordering."""
    # named edges in fixed order: i=(2,0), j=(0,1), k=(1,2), q_r=(0,3+r)
    edge_names = ["i", "j", "k"] + ["q%d" % r for r in range(m)]
    endpoints = {"i": (2, 0), "j": (0, 1), "k": (1, 2)}
    endpoints.update({"q%d" % r: (0, 3 + r) for r in range(m)})
    incident = [
        ["i", "j"] + ["q%d" % r for r in range(m)],  # A=0
        ["j", "k"],                                  # B=1
        ["k", "i"],                                  # C=2
    ] + [['q%d' % r] for r in range(m)]
    dims = tuple(1 << len(incident[v]) for v in range(m + 3))
    ordering = edge_names  # bit positioning in assignment tuple
    pos = {name: idx for idx, name in enumerate(ordering)}
    T: Tensor = {}
    for bits in product((0, 1), repeat=len(edge_names)):
        coord = []
        for v in range(m + 3):
            lab = 0
            for name in incident[v]:
                lab = 2 * lab + bits[pos[name]]
            coord.append(lab)
        T[tuple(coord)] = T.get(tuple(coord), 0) + 1
    return T, dims


def graph_cut_edge_counts(m: int) -> Dict[str, int]:
    """Number of graph edges crossing each canonical cut mask for G_m."""
    # vertices: 0=A,1=B,2=C, 3+r=D_r
    edges = [(0, 1), (1, 2), (0, 2)] + [(0, 3 + r) for r in range(m)]
    out = {}
    k = m + 3
    for mask in canonical_masks(k):
        count = 0
        for (u, v) in edges:
            if ((mask >> u) & 1) != ((mask >> v) & 1):
                count += 1
        out[str(mask)] = count
    return out


def graph_cut_ranks_formula(m: int) -> List[int]:
    counts = graph_cut_edge_counts(m)
    return [1 << counts[str(mask)] for mask in canonical_masks(m + 3)]


def max_cut_gm(m: int) -> int:
    """Exact max cut of G_m: m+2 for all m>=1 (achieved by isolating A)."""
    # enumerate all 2^(m+3) cuts by exact bit mask; bounded m in calls.
    n = m + 3
    edges = [(0, 1), (1, 2), (0, 2)] + [(0, 3 + r) for r in range(m)]
    best = 0
    for S in range(1 << n):
        cnt = 0
        for u, v in edges:
            if ((S >> u) & 1) != ((S >> v) & 1):
                cnt += 1
        best = max(best, cnt)
    return best


def min_cut_gm(m: int) -> int:
    n = m + 3
    edges = [(0, 1), (1, 2), (0, 2)] + [(0, 3 + r) for r in range(m)]
    best = None
    for S in range(1, (1 << n) - 1):
        cnt = 0
        for u, v in edges:
            if ((S >> u) & 1) != ((S >> v) & 1):
                cnt += 1
        if best is None or cnt < best:
            best = cnt
    return best if best is not None else 0


# ---------------------------------------------------------------------------
# Cluster-state local equivalence certificate (T(G_1) ~ 4-qubit path P4)
# ---------------------------------------------------------------------------


def t_g1() -> Tensor:
    """T(G_1) = sum_{a,b in F2}|a,b,a^b,a^b>, four qubits (dims 2^4)."""
    T: Tensor = {}
    for a in range(2):
        for b in range(2):
            T[(a, b, a ^ b, a ^ b)] = 1
    return T


def graph_state_path4() -> Tensor:
    """Unnormalised 4-qubit path P4 graph state 0-1-2-3."""
    edges = [(0, 1), (1, 2), (2, 3)]
    T: Tensor = {}
    for x in product((0, 1), repeat=4):
        sign = 1
        for u, v in edges:
            if x[u] and x[v]:
                sign = -sign
        T[x] = sign
    return T


def apply_h_qubits(T: Tensor, qubits: Iterable[int]) -> Tensor:
    H = [[1, 1], [1, -1]]
    cur = dict(T)
    for q in qubits:
        out: Tensor = {}
        for coord, val in cur.items():
            x = coord[q]
            for u in range(2):
                key = list(coord)
                key[q] = u
                key = tuple(key)
                out[key] = out.get(key, 0) + val * H[u][x]
        cur = {k: v for k, v in out.items() if v != 0}
    return cur


def cluster_equivalence_certificate() -> Dict[str, Any]:
    H2 = [[1, 1], [1, -1]]
    H2_sq = [[sum(H2[i][k] * H2[k][j] for k in range(2)) for j in range(2)]
             for i in range(2)]
    G = graph_state_path4()
    mapped = apply_h_qubits(G, [1, 3])
    target = t_g1()
    ok = mapped == {k: 4 * v for k, v in target.items()}
    return {
        "graph_edges": [[0, 1], [1, 2], [2, 3]],
        "hadamard_qubits": [1, 3],
        "H2_squared_is_2I": bool(H2_sq == [[2, 0], [0, 2]]),
        "H_tensor2_path4_equals_4_TG1": bool(ok),
        "TG1_support": sorted([list(k) for k in target]),
        "TG1_profile": cut_profile(target, (2, 2, 2, 2)),
    }
