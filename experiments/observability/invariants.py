"""Static cut profiles and tripartite stabilizer g for linear graph tensors.

Conventions
-----------
For one CA step (or an iterated linear map) y = F x on n bits, the graph
tensor is T_F = sum_x |x_0, y_0> ... |x_{n-1}, y_{n-1}> (unnormalized,
amplitudes 1).  Its support is the binary subspace

    C_F = {(x, F x) : x in GF(2)^n}  subset GF(2)^(2n)

of dimension n (qubit ordering: input x_i at qubit i, output y_i at qubit
n + i).

For a party block partitioning the cells, a cut U | V groups port bits
(x_i, y_i) by cells in U and V.  The flattening matrix M_{U,V} has rows
indexed by port assignments on U and columns by port assignments on V, with
entry 1 exactly on C_F.

Exact flatness certificate used here: for a linear subspace C, nonzero rows
of M_{U,V} are either identical or have disjoint support.  Deduplicating
identical rows gives R pairwise disjoint rows of equal weight w, so
M M^T has rank R over any field and singular values sqrt(w) repeated R.
The normalized squared singular values (Frobenius norm^2 = 2^n) are
w / (R w) = 1/R repeated R: rank R = 2^r and a flat spectrum.  This is
checked exactly with integer bit operations; no numerical SVD is used.

g uses the binary stabilizer-space formula from the brief (local
reimplementation for comparison; lane 2 owns the normal-form audit):

    g = dim L - dim(L_hatA + L_hatB + L_hatC)
    e_AB = (s_A + s_B - s_C - g) / 2

where L is the binary symplectic generator space of the stabilizer state
(equal superposition on C_F), L_hatA acts trivially on party A, and
s_A = log2(flattening rank across party A | BC).
"""

from __future__ import annotations

from .gf2 import mat_vec, nullspace, rank, rowspace_basis


def graph_support_basis(f_rows: list[int]) -> list[int]:
    """Basis of C_F = {(x, F x)} in 2n-bit coordinates (x low, y high)."""
    n = len(f_rows)
    rows = []
    for i in range(n):
        y = mat_vec(f_rows, 1 << i)
        rows.append((1 << i) | (y << n))
    basis = rowspace_basis(rows)
    assert len(basis) == n, "graph of a function must have dimension n"
    return basis


def party_cut_profile(
    f_rows: list[int], n: int, party_cells: list[int]
) -> dict:
    """Exact flattening data for the cut party_cells | remaining cells.

    Port qubit indices for cell i are x_i = i (0..n-1) and y_i = n + i.
    The flattening matrix M has one row per port assignment on party_cells
    (zero rows allowed) and one column per assignment on the rest; entries are
    0/1 support indicators.  G = M M^T is an exact integer Gram matrix.
    We certify rank(G) = rank(M) over Q and flatness by G^2 = c G with
    c = trace(G)/rank(G); trace(G) = 2^n.  Then the normalized squared
    singular values are c/2^n = 1/rank repeated rank times.
    """
    from .cut_profiles import rational_rank_int

    in_party_qubits = []
    for i in party_cells:
        in_party_qubits.extend([i, n + i])
    rest_qubits = [q for q in range(2 * n) if q not in set(in_party_qubits)]

    def project(v: int, qubits: list[int]) -> int:
        out = 0
        for k, q in enumerate(qubits):
            if (v >> q) & 1:
                out |= 1 << k
        return out

    num_rows = 1 << len(in_party_qubits)
    row_bitmasks = [0] * num_rows
    total_entries = 0
    for x in range(1 << n):
        y = mat_vec(f_rows, x)
        v = x | (y << n)
        u = project(v, in_party_qubits)
        w = project(v, rest_qubits)
        row_bitmasks[u] |= 1 << w
        total_entries += 1

    grams = [
        [ (row_bitmasks[i] & row_bitmasks[j]).bit_count()
          for j in range(num_rows) ]
        for i in range(num_rows)
    ]
    trace = sum(grams[i][i] for i in range(num_rows))
    assert trace == total_entries
    rank_flat = rational_rank_int(grams)
    flat = False
    normalized_value = None
    if rank_flat > 0 and trace % rank_flat == 0:
        c = trace // rank_flat
        g2 = [
            [
                sum(grams[i][k] * grams[k][j] for k in range(num_rows))
                for j in range(num_rows)
            ]
            for i in range(num_rows)
        ]
        flat = all(
            g2[i][j] == c * grams[i][j]
            for i in range(num_rows)
            for j in range(num_rows)
        )
        if flat:
            normalized_value = c / trace  # = 1 / rank_flat
    unique_rows = sorted(set(r for r in row_bitmasks if r))
    weights = [r.bit_count() for r in unique_rows]
    pairwise_disjoint = True
    for i in range(len(unique_rows)):
        for j in range(i + 1, len(unique_rows)):
            if unique_rows[i] & unique_rows[j]:
                pairwise_disjoint = False
                break
        if not pairwise_disjoint:
            break
    r_log2 = rank_flat.bit_length() - 1 if rank_flat > 0 else 0
    return {
        "party_cells": list(party_cells),
        "num_nonzero_rows": sum(1 for r in row_bitmasks if r),
        "unique_nonzero_rows": len(unique_rows),
        "row_weights": sorted(set(weights)),
        "pairwise_disjoint_unique_rows": pairwise_disjoint,
        "flat_certified": flat,
        "flattening_rank": rank_flat,
        "log2_rank": r_log2 if (1 << r_log2) == rank_flat else None,
        "normalized_squared_singular_value": normalized_value,
        "multiplicity": rank_flat,
        "total_entries": total_entries,
    }


def tripartite_cut_profiles(
    f_rows: list[int], n: int, blocks: list[list[int]]
) -> list[dict]:
    """Flattenings for each of three parties | other two."""
    profiles = []
    for block in blocks:
        p = party_cut_profile(f_rows, n, block)
        profiles.append(p)
        assert p["flat_certified"], "expected flat linear-graph cut spectrum"
    return profiles


def _symplectic_masks(
    f_rows: list[int], n: int
) -> tuple[list[int], list[int], list[int]]:
    """Return (C basis, symplectic generator list, L dimension) for graph state.

    Qubits: 0..n-1 input, n..2n-1 output (2n qubits).  Symplectic vectors are
    4n-bit ints: low 2n bits X support, high 2n bits Z support.
    """
    support = graph_support_basis(f_rows)
    orth = nullspace(support, 2 * n)
    # X^c generators for c in support, Z^d for d in C^perp.
    gens = [c for c in support] + [d << (2 * n) for d in orth]
    l_dim = rank(gens)
    assert l_dim == 2 * n, "stabilizer space dimension must equal number of qubits"
    return support, gens, l_dim


def g_tripartite(
    f_rows: list[int], n: int, blocks: list[list[int]]
) -> dict:
    """Compute g, Schmidt ranks s_A,s_B,s_C, and EPR counts e_AB,e_BC,e_CA."""
    if len(blocks) != 3:
        raise ValueError("g_tripartite requires exactly three parties")
    assert sorted(c for b in blocks for c in b) == list(range(n))
    support, gens, l_dim = _symplectic_masks(f_rows, n)
    m = len(gens)  # number of stabilizer generators; coefficient space F2^m
    symplectic_bits = 4 * n
    # Local qubit sets per party (indices in 0..2n-1).
    party_qubits = []
    for block in blocks:
        qs = []
        for cell in block:
            qs.extend([cell, n + cell])
        party_qubits.append(qs)

    def local_trivial_subspace(qubits: list[int]) -> list[int]:
        """Basis (as symplectic 4n-bit vectors) of l in L vanishing on qubits."""
        constraints: list[int] = []
        for q in qubits:
            x_row = 0
            z_row = 0
            for k, g in enumerate(gens):
                if (g >> q) & 1:
                    x_row |= 1 << k
                if (g >> (2 * n + q)) & 1:
                    z_row |= 1 << k
            if x_row:
                constraints.append(x_row)
            if z_row:
                constraints.append(z_row)
        coeff_basis = nullspace(constraints, m)
        out = []
        for alpha in coeff_basis:
            v = 0
            for k, g in enumerate(gens):
                if (alpha >> k) & 1:
                    v ^= g
            out.append(v)
        return rowspace_basis(out)

    l_hats = [local_trivial_subspace(qs) for qs in party_qubits]
    sum_dim = rank([v for space in l_hats for v in space])
    g = l_dim - sum_dim
    if g < 0:
        raise AssertionError("g must be nonnegative")

    s = []
    for block in blocks:
        prof = party_cut_profile(f_rows, n, block)
        assert prof["log2_rank"] is not None
        s.append(prof["log2_rank"])
    s_a, s_b, s_c = s
    nums = {
        "e_AB": s_a + s_b - s_c - g,
        "e_BC": s_b + s_c - s_a - g,
        "e_CA": s_c + s_a - s_b - g,
    }
    e = {}
    for key, val in nums.items():
        if val < 0 or val % 2:
            raise AssertionError(f"non-integral or negative EPR count {key}={val}/2")
        e[key] = val // 2
    return {
        "g": g,
        "s_schmidt": s,
        "e": e,
        "l_dim": l_dim,
        "l_hat_dims": [len(x) for x in l_hats],
        "l_hat_sum_dim": sum_dim,
        "support_dim": len(support),
    }


def scaled_cut_certificate(rule: int, t: int) -> dict:
    """Cut-profile certificate for the brief's scaled ring: N=3t, evolve t steps.

    blocks are three consecutive blocks of t cells.
    """
    from .linear import ca_matrix, linear_coefficients
    from .gf2 import mat_pow

    if linear_coefficients(rule) is None:
        raise ValueError("rule must be GF(2)-linear")
    n = 3 * t
    a_rows = ca_matrix(rule, n)
    f_rows = mat_pow(a_rows, t)
    blocks = [list(range(0, t)), list(range(t, 2 * t)), list(range(2 * t, 3 * t))]
    profiles = tripartite_cut_profiles(f_rows, n, blocks)
    return {
        "rule": rule,
        "t": t,
        "n": n,
        "blocks": blocks,
        "party_profiles": profiles,
    }
