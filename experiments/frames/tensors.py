"""Exact small-tensor identities used by the calibration and frame tests.

All arrays here are exact Python integers/amplitudes (no floating point or SVD).
Local basis convention for one cell (one party at t=1):
    |x, y> indexed by 2*x + y.
"""

from itertools import product

from experiments.frames.gf2 import rank_bits


def _zero3(d0, d1, d2):
    return [[[0 for _ in range(d2)] for _ in range(d1)] for _ in range(d0)]


def _copy3(T):
    return [[row[:] for row in mat] for mat in T]


def apply_local(T, mats):
    """Apply local matrices to a 3-party tensor.

    mats[i] is a list-of-lists matrix with row = new local basis index,
    column = old local basis index.  Tensor entries transform as
    T'[a',b',c'] = sum_{a,b,c} M0[a',a] M1[b',b] M2[c',c] T[a,b,c].
    """
    d0 = len(mats[0])
    d1 = len(mats[1])
    d2 = len(mats[2])
    out = _zero3(d0, d1, d2)
    for a in range(len(T)):
        for b in range(len(T[a])):
            for c in range(len(T[a][b])):
                amp = T[a][b][c]
                if amp == 0:
                    continue
                for na in range(d0):
                    ma = mats[0][na][a]
                    if not ma:
                        continue
                    for nb in range(d1):
                        mb = mats[1][nb][b]
                        if not mb:
                            continue
                        for nc in range(d2):
                            mc = mats[2][nc][c]
                            if mc:
                                out[na][nb][nc] += amp * ma * mb * mc
    return out


def local_map_matrix(mapping):
    """Permutation amplitude: new basis a' <- old basis a if mapping[a]==a'."""
    dim = len(mapping)
    M = [[0] * dim for _ in range(dim)]
    for old, new in enumerate(mapping):
        M[new][old] = 1
    return M


def evolve_bits(x, rule, steps):
    n = len(x)
    x = tuple(x)
    for _ in range(steps):
        nxt = []
        for i in range(n):
            l = x[(i - 1) % n]
            c = x[i]
            h = x[(i + 1) % n]
            nxt.append((rule >> (4 * l + 2 * c + h)) & 1)
        x = tuple(nxt)
    return x


def graph_tensor_t1(rule):
    """Dense 4x4x4 graph tensor for a ring of three cells, one step."""
    T = _zero3(4, 4, 4)
    for x in product((0, 1), repeat=3):
        y = evolve_bits(x, rule, 1)
        idxs = [(x[p] << 1) | y[p] for p in range(3)]
        T[idxs[0]][idxs[1]][idxs[2]] += 1
    return T


def _cnot_matrix():
    """4x4 local map |x, y> -> |x, y xor x> (self-inverse)."""
    mapping = []
    for x in range(2):
        for y in range(2):
            old = 2 * x + y
            new = 2 * x + (y ^ x)
            mapping.append((old, new))
    M = [[0] * 4 for _ in range(4)]
    for old, new in mapping:
        M[new][old] = 1
    return M


def _swap_output_class_matrix():
    """Local 4x4 swap on a party indexed (i, j) -> (j, i)."""
    M = [[0] * 4 for _ in range(4)]
    for i in range(2):
        for j in range(2):
            M[2 * j + i][2 * i + j] = 1
    return M


def rule102_to_rule170():
    """Verify Rule 102 graph tensor maps to Rule 170 by local CNOTs."""
    T102 = graph_tensor_t1(102)
    T170 = graph_tensor_t1(170)
    C = _cnot_matrix()
    transformed = apply_local(T102, [C, C, C])
    return transformed == T170


def strassen_terms():
    """The seven Strassen rank-1 terms for 2x2 matrix multiplication.

    Each entry is (alpha, beta, gamma), dictionaries on matrix indices:
      alpha on A[(i,j)], beta on B[(j,k)], gamma on C[(i,k)].
    Sum_r alpha_r(A) beta_r(B) gamma_r(C) = sum_{i,j,k} A_ij B_jk C_ik.
    """
    terms = []

    def add(alpha, beta, gamma):
        terms.append((alpha, beta, gamma))

    # M1 = (a00+a11)(b00+b11), contributes C00 + C11
    add({(0, 0): 1, (1, 1): 1}, {(0, 0): 1, (1, 1): 1}, {(0, 0): 1, (1, 1): 1})
    # M2 = (a10+a11)b00, contributes C10 - C11
    add({(1, 0): 1, (1, 1): 1}, {(0, 0): 1}, {(1, 0): 1, (1, 1): -1})
    # M3 = a00(b01-b11), contributes C01 + C11
    add({(0, 0): 1}, {(0, 1): 1, (1, 1): -1}, {(0, 1): 1, (1, 1): 1})
    # M4 = a11(b10-b00), contributes C00 + C10
    add({(1, 1): 1}, {(1, 0): 1, (0, 0): -1}, {(0, 0): 1, (1, 0): 1})
    # M5 = (a00+a01)b11, contributes -C00 + C01
    add({(0, 0): 1, (0, 1): 1}, {(1, 1): 1}, {(0, 0): -1, (0, 1): 1})
    # M6 = (a10-a00)(b00+b01), contributes C11
    add({(1, 0): 1, (0, 0): -1}, {(0, 0): 1, (0, 1): 1}, {(1, 1): 1})
    # M7 = (a01-a11)(b10+b11), contributes C00
    add({(0, 1): 1, (1, 1): -1}, {(1, 0): 1, (1, 1): 1}, {(0, 0): 1})
    return terms


def _index2(i, j):
    return 2 * i + j


def _standard_matmul_tensor():
    T = _zero3(4, 4, 4)
    for i in range(2):
        for j in range(2):
            for k in range(2):
                T[_index2(i, j)][_index2(j, k)][_index2(i, k)] += 1
    return T


def _strassen_tensor():
    T = _zero3(4, 4, 4)
    for alpha, beta, gamma in strassen_terms():
        va = [0] * 4
        vb = [0] * 4
        vc = [0] * 4
        for (i, j), coef in alpha.items():
            va[_index2(i, j)] += coef
        for (j, k), coef in beta.items():
            vb[_index2(j, k)] += coef
        for (i, k), coef in gamma.items():
            vc[_index2(i, k)] += coef
        for a in range(4):
            for b in range(4):
                for c in range(4):
                    T[a][b][c] += va[a] * vb[b] * vc[c]
    return T


def strassen_rank7_check():
    """Verify Strassen's seven product terms equal the 2x2 matmul tensor
    and that a local leg swap on party C gives the Rule 170 graph tensor."""
    standard = _standard_matmul_tensor()
    decomposition = _strassen_tensor()
    swapped = apply_local(
        decomposition, [[[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]]] * 2 + [_swap_output_class_matrix()]
    )
    T170 = graph_tensor_t1(170)
    return {
        "strassen_matches_matmul": standard == decomposition,
        "rule170_matches_swapped_matmul": T170 == swapped,
        "num_terms": len(strassen_terms()),
    }


def rule90_hadamard_check():
    """Verify the seed's Rule 90 local transform: after local (x,y)->(x,y^x),
    integer Hadamard on x, and sign (-1)^{b0 z0}, the tensor equals
    4 * sum_{q in {0,1}^2} |q>_A |q>_B |q>_C  (= 4 * G tensor G)."""
    transformed = _zero3(4, 4, 4)
    support = []
    for x in product((0, 1), repeat=3):
        y = evolve_bits(x, 90, 1)
        support.append((x, y))
        z = tuple(a ^ b for a, b in zip(x, y))
        if z != (sum(x) % 2,) * 3:
            return {"parity_constant": False, "matches_4_ghz2": False}
        for b in product((0, 1), repeat=3):
            phase = sum(i * j for i, j in zip(x, b)) + b[0] * z[0]
            local = [(b[p] << 1) | z[p] for p in range(3)]
            transformed[local[0]][local[1]][local[2]] += (-1) ** phase
    expected = _zero3(4, 4, 4)
    for q in range(4):
        expected[q][q][q] = 4
    return {
        "parity_constant": True,
        "matches_4_ghz2": transformed == expected,
    }


def flattening_matrix_t1(rule, party):
    """4 x 16 party-cut flattening matrix of the unnormalized t=1 graph tensor."""
    support = []
    for x in product((0, 1), repeat=3):
        y = evolve_bits(x, rule, 1)
        support.append([(x[p] << 1) | y[p] for p in range(3)])
    others = [p for p in range(3) if p != party]
    M = [[0] * 16 for _ in range(4)]
    for idxs in support:
        col = idxs[others[0]] * 4 + idxs[others[1]]
        M[idxs[party]][col] += 1
    return M


def _matmul_int(A, B):
    n = len(A)
    m = len(B[0])
    p = len(B)
    C = [[0] * m for _ in range(n)]
    for i in range(n):
        for k in range(p):
            aik = A[i][k]
            if aik:
                for j in range(m):
                    C[i][j] += aik * B[k][j]
    return C


def flat_schmidt_check_t1(rule):
    """Check that every party cut has rank 4 and four equal normalized
    squared Schmidt coefficients 1/4, using exact integer Gram matrices."""
    results = []
    for party in range(3):
        M = flattening_matrix_t1(rule, party)
        # Gram matrix G = M M^T (4x4)
        G = [[sum(M[i][c] * M[j][c] for c in range(16)) for j in range(4)] for i in range(4)]
        # Find integer c with G^2 = c G (flat nonzero spectrum)
        G2 = _matmul_int(G, G)
        best = None
        for i in range(4):
            for j in range(4):
                if G[i][j] != 0:
                    num = G2[i][j]
                    den = G[i][j]
                    if num % den == 0:
                        best = num // den
                    break
            if best is not None:
                break
        ok_flat = best is not None and best > 0 and all(
            G2[i][j] == best * G[i][j] for i in range(4) for j in range(4)
        )
        trace = sum(G[i][i] for i in range(4))
        rank = trace // best if ok_flat and best and trace % best == 0 else None
        # normalized by 2^{-N/2}, N=3; squared singular value = best / 2^3
        ok_norm = ok_flat and rank is not None and best * rank == 2 ** 3
        from fractions import Fraction

        results.append(
            {
                "party": party,
                "rank": rank,
                "flat_constant": best,
                "normalized_squared_value": str(Fraction(best, 8)) if ok_norm else None,
                "ok_flat": ok_flat,
                "ok_norm": ok_norm,
            }
        )
    return results
