"""Independent linear contextual-rank checkers (Round 3, lane 7).

Definitions
-----------
For a finite field F (here GF(2) or Q), a linear transfer matrix T: V -> Y,
an allowed input subspace U <= V (given a spanning list of column vectors),
and an observed output quotient W: Y -> Z (given row vectors), define

    r(T | U, W) = rank_F(W T |_U) = rank_F([W T u for u in basis(U)]).

Theorem (unrestricted dense replacement): the minimum rank of any matrix S
over F satisfying W S u = W T u for all u in U equals r(T | U, W).  The lower
bound is rank(W S|_U) <= rank(S); a lift through W gives a rank-r dense S.

This module checks the theorem by bounded exhaustive GF(2) enumeration, gives
an explicit structured-sparsity counterexample, and compares the contextual
rank with observability, reachability, Hankel, and Kalman ranks of small
linear state-space systems.
"""

from __future__ import annotations

from fractions import Fraction
from itertools import product
from typing import Dict, Iterable, List, Sequence, Tuple


def gf2_rank(matrix: Sequence[Sequence[int]]) -> int:
    if not matrix:
        return 0
    rows = [list(r) for r in matrix]
    nr = len(rows)
    nc = len(rows[0])
    rank = 0
    for c in range(nc):
        pivot = next((i for i in range(rank, nr) if rows[i][c] & 1), None)
        if pivot is None:
            continue
        rows[rank], rows[pivot] = rows[pivot], rows[rank]
        for i in range(nr):
            if i != rank and rows[i][c] & 1:
                rows[i] = [(rows[i][j] ^ rows[rank][j]) & 1 for j in range(nc)]
        rank += 1
        if rank == nr:
            break
    return rank


def q_rank(matrix: Sequence[Sequence[object]]) -> int:
    if not matrix:
        return 0
    rows = [[Fraction(x) for x in r] for r in matrix]
    nr = len(rows)
    nc = len(rows[0])
    rank = 0
    for c in range(nc):
        pivot = next((i for i in range(rank, nr) if rows[i][c] != 0), None)
        if pivot is None:
            continue
        rows[rank], rows[pivot] = rows[pivot], rows[rank]
        pv = rows[rank][c]
        rows[rank] = [x / pv for x in rows[rank]]
        for i in range(nr):
            if i != rank and rows[i][c] != 0:
                factor = rows[i][c]
                rows[i] = [rows[i][j] - factor * rows[rank][j] for j in range(nc)]
        rank += 1
        if rank == nr:
            break
    return rank


def rank(matrix: Sequence[Sequence[object]], field: str = "gf2") -> int:
    if field == "gf2":
        return gf2_rank(matrix)
    if field == "q":
        return q_rank(matrix)
    raise ValueError(field)


def add(x: object, y: object, field: str) -> object:
    if field == "gf2":
        return (int(x) + int(y)) & 1
    return x + y


def mul(x: object, y: object, field: str) -> object:
    if field == "gf2":
        return (int(x) * int(y)) & 1
    return x * y


def zero(field: str):
    return 0 if field == "gf2" else Fraction(0)


def one(field: str):
    return 1 if field == "gf2" else Fraction(1)


def matmul(A: Sequence[Sequence[object]], B: Sequence[Sequence[object]], field: str):
    if not A or not B:
        return []
    n = len(A)
    k = len(B)
    m = len(B[0])
    out = [[zero(field) for _ in range(m)] for _ in range(n)]
    for i in range(n):
        for t in range(k):
            a = A[i][t]
            if a == 0:
                continue
            for j in range(m):
                out[i][j] = add(out[i][j], mul(a, B[t][j], field), field)
    return out


def identity(n: int, field: str):
    return [[one(field) if i == j else zero(field) for j in range(n)] for i in range(n)]


def matpow(A, k: int, field: str):
    n = len(A)
    res = identity(n, field)
    base = [[x for x in row] for row in A]
    e = k
    while e > 0:
        if e & 1:
            res = matmul(res, base, field)
        base = matmul(base, base, field)
        e >>= 1
    return res


def matrix_vec(M, v, field: str):
    return [
        sum((mul(M[i][j], v[j], field) for j in range(len(v))), zero(field))
        if field == "q"
        else _gf2_row_dot(M[i], v)
        for i in range(len(M))
    ]


def _gf2_row_dot(row, v):
    x = 0
    for a, b in zip(row, v):
        if (int(a) & 1) and (int(b) & 1):
            x ^= 1
    return x


def restricted_outputs(T, U, W, field: str = "gf2"):
    """Observed outputs W T u for each u in the spanning list U."""
    out = []
    for u in U:
        Tu = matrix_vec(T, u, field)
        out.append(tuple(matrix_vec(W, Tu, field)))
    return tuple(out)


def contextual_rank(T, U, W, field: str = "gf2") -> int:
    outputs = restricted_outputs(T, U, W, field)
    return rank([list(v) for v in outputs], field)


def all_gf2_vectors(n: int) -> List[Tuple[int, ...]]:
    return [v for v in product((0, 1), repeat=n)]


def gf2_subspaces_2():
    subs = []
    for a in all_gf2_vectors(2):
        for b in all_gf2_vectors(2):
            if a == (0, 0) and b == (0, 0):
                continue
            span = set()
            for x, y in product((0, 1), repeat=2):
                span.add(tuple((x * a[i] + y * b[i]) % 2 for i in range(2)))
            subs.append(tuple(sorted(span)))
    return list(dict.fromkeys(subs))


def all_gf2_2x2_matrices():
    mats = []
    for bits in product((0, 1), repeat=4):
        mats.append([[bits[0], bits[1]], [bits[2], bits[3]]])
    return mats


def verify_unrestricted_rank_theorem_gf2():
    """Enumerate all 2x2 GF(2) T, subspaces U, and four W choices."""
    Ts = all_gf2_2x2_matrices()
    Us = [sub for sub in gf2_subspaces_2() if any(any(v) for v in sub)]
    Ws = [
        ("I", [[1, 0], [0, 1]]),
        ("row0", [[1, 0]]),
        ("row1", [[0, 1]]),
        ("row_sum", [[1, 1]]),
    ]
    Ss = all_gf2_2x2_matrices()
    checked = 0
    mismatches = 0
    for T in Ts:
        for U in Us:
            for _, W in Ws:
                target = restricted_outputs(T, U, W, "gf2")
                r = contextual_rank(T, U, W, "gf2")
                allowed = []
                for S in Ss:
                    if restricted_outputs(S, U, W, "gf2") == target:
                        allowed.append(rank(S, "gf2"))
                min_allowed = min(allowed) if allowed else None
                checked += 1
                if min_allowed != r:
                    mismatches += 1
    return {
        "matrices_T": len(Ts),
        "subspaces_U": len(Us),
        "observations_W": len(Ws),
        "cases_checked": checked,
        "mismatches": mismatches,
        "theorem_holds": mismatches == 0,
    }


def structured_diagonal_failure_gf2():
    """Exact min rank over unrestricted S is 1; over diagonal S it is 2."""
    T = [[0, 0], [1, 1]]
    U = [(1, 0), (0, 1)]
    W = [[1, 1]]
    target = restricted_outputs(T, U, W, "gf2")
    unrestricted_r = contextual_rank(T, U, W, "gf2")
    diagonal = []
    for a, b in product((0, 1), repeat=2):
        S = [[a, 0], [0, b]]
        if restricted_outputs(S, U, W, "gf2") == target:
            diagonal.append({"matrix": S, "rank": rank(S, "gf2")})
    return {
        "T": T,
        "U_basis": [list(u) for u in U],
        "W_rows": W,
        "observed_outputs": [list(v) for v in target],
        "unrestricted_contextual_rank": unrestricted_r,
        "unrestricted_rank_1_replacement": T,
        "diagonal_matching_replacements": diagonal,
        "min_rank_over_diagonal_allowed_blocks": min(
            (d["rank"] for d in diagonal), default=None
        ),
        "note": (
            "The formula is exact for dense unrestricted S; a declared diagonal "
            "(coordinate-wise) block constraint forces S=I of rank 2 while the "
            "unrestricted lower bound is 1."
        ),
    }


def state_space_ranks(A, B, C, H: int, field: str = "gf2") -> dict:
    """Ranks of transfer, Hankel, observability, reachability, Kalman maps."""
    n = len(A)
    m = len(B[0])
    p = len(C)
    powers = [identity(n, field)]
    for _ in range(max(2 * H - 2, H - 1)):
        powers.append(matmul(powers[-1], A, field))

    def markov(k: int):
        return matmul(matmul(C, powers[k], field), B, field)

    zero_block = [[zero(field) for _ in range(m)] for _ in range(p)]

    # Lower block Toeplitz finite-horizon transfer matrix T_H.
    T = [[None for _ in range(H)] for _ in range(H)]
    for i in range(H):
        for j in range(H):
            T[i][j] = zero_block if i < j else markov(i - j)
    Tmat = _block_join(T)

    # Block Hankel matrix H_{i,j}=C A^{i+j} B, i,j=0..H-1.
    Hblk = [[markov(i + j) for j in range(H)] for i in range(H)]
    Hmat = _block_join(Hblk)

    # Observability stack C A^k, k=0..H-1.
    O = []
    for k in range(H):
        O.extend(matmul(C, powers[k], field))

    # Reachability [B, AB, ..., A^{H-1}B].
    Reach = [[zero(field) for _ in range(H * m)] for _ in range(n)]
    for k in range(H):
        blk = matmul(powers[k], B, field)
        for i in range(n):
            for j in range(m):
                Reach[i][k * m + j] = blk[i][j]

    OR = matmul(O, Reach, field)
    return {
        "field": field,
        "H": H,
        "transfer_matrix": _stringify(Tmat),
        "transfer_rank": rank(Tmat, field),
        "hankel_matrix": _stringify(Hmat),
        "hankel_rank": rank(Hmat, field),
        "observability_rank": rank(O, field),
        "reachability_rank": rank(Reach, field),
        "kalman_reachable_observable_dim": rank(OR, field),
    }


def _block_join(blocks):
    br = len(blocks)
    bc = len(blocks[0])
    h = len(blocks[0][0])
    w = len(blocks[0][0][0])
    out = [[0] * (bc * w) for _ in range(br * h)]
    for i in range(br):
        for j in range(bc):
            for r in range(h):
                for c in range(w):
                    out[i * h + r][j * w + c] = blocks[i][j][r][c]
    return out


def _stringify(M):
    return [[str(x) for x in row] for row in M]


def linear_system_examples():
    """Small state-space systems where contextual rank separates known ranks."""
    systems = [
        (
            "integrator_1d",
            [[1]],
            [[1]],
            [[1]],
            3,
            "A=1, B=1, C=1; SISO integrator, 1 state",
        ),
        (
            "delayed_diag",
            [[0, 0], [0, 1]],
            [[1], [1]],
            [[1, 1]],
            2,
            "A=diag(0,1), B=[1,1]^T, C=[1,1]; 2 states",
        ),
        (
            "autonomous_observable",
            [[1]],
            [[0]],
            [[1]],
            2,
            "A=1, B=0, C=1; no input, observable state",
        ),
        (
            "driven_unobservable",
            [[1]],
            [[1]],
            [[0]],
            2,
            "A=1, B=1, C=0; input, no observed output",
        ),
    ]
    out = {}
    for name, A, B, C, H, desc in systems:
        out[name] = {
            "description": desc,
            "A": A,
            "B": B,
            "C": C,
            "H": H,
            "gf2": state_space_ranks(A, B, C, H, "gf2"),
            "q": state_space_ranks(A, B, C, H, "q"),
        }
    return out


def integrator_context_sweep():
    """Rank(W T_H U) changes with declared context while memory stays 1."""
    A, B, C, H = [[1]], [[1]], [[1]], 3
    field = "gf2"
    powers = [identity(1, field)]
    for _ in range(H):
        powers.append(matmul(powers[-1], A, field))
    markov = [matmul(matmul(C, powers[k], field), B, field)[0][0] for k in range(H)]
    T = [
        [1 if i >= j else 0 for j in range(H)] for i in range(H)
    ]  # lower-triangular ones for M_k=1
    assert [m for m in markov] == [1, 1, 1]
    Ufull = [(1, 0, 0), (0, 1, 0), (0, 0, 1)]
    Wfull = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
    cases = {
        "full_input_full_output": contextual_rank(T, Ufull, Wfull, field),
        "full_input_observe_y0": contextual_rank(T, Ufull, [[1, 0, 0]], field),
        "input_u0_full_output": contextual_rank(T, [(1, 0, 0)], Wfull, field),
        "zero_input": contextual_rank(T, [], Wfull, field),
    }
    return {
        "system": "integrator_1d H=3 over GF(2)",
        "transfer_rank_values": cases,
        "observability_rank": 1,
        "reachability_rank": 1,
        "hankel_rank": 1,
        "kalman_dim": 1,
        "note": (
            "The same 1-state system has contextual matrix rank 3, 1, or 0 "
            "depending on declared U and W; memory/state dimension is 1."
        ),
    }
