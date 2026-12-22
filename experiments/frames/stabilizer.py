"""Tripartite stabilizer normal-form counts for graph tensors over GF(2).

For a linear map F: GF(2)^N -> GF(2)^N, the graph tensor
    T_F = sum_x |x>|F x>
has computational-basis support the subspace C = {(x, F x)} of dimension N
(6t qubits total when N = 3t).  Ignoring phases, its stabilizer generator
space is L = C x C^perp inside GF(2)^{2n}, with n = 2N qubits.

The three-party Bravyi-Fattal-Gottesman counts used here are
    g = dim L - dim(L_hatA + L_hatB + L_hatC)
    e_AB = (s_A + s_B - s_C - g) / 2
where L_hatA is the subspace of L acting trivially on party A, and
s_A = log2 Schmidt rank across A | BC.  For a graph tensor, s_A is computed
exactly from binary projection dimensions:
    s_A = dim proj_A C + dim proj_{A^c} C - dim C.
"""

import math

from experiments.frames.gf2 import orthogonal_basis, rank_bits, nullspace_basis


def graph_code(F, n):
    """Support code C of the graph tensor of an n x n binary matrix F.

    Code coordinates are 0..n-1 for x and n..2n-1 for y.
    Returns (C_basis, C_perp_basis, total_qubits=2n).
    """
    C = []
    for j in range(n):
        v = 1 << j
        for i in range(n):
            if (F[i] >> j) & 1:
                v |= 1 << (n + i)
        C.append(v)
    total = 2 * n
    Cperp = orthogonal_basis(C, total)
    return C, Cperp, total


def _party_coordinates(t):
    """Coordinate sets for three contiguous blocks of t input+output bits."""
    n = 3 * t
    parties = []
    for p in range(3):
        a = p * t
        b = a + t
        parties.append(set(list(range(a, b)) + list(range(n + a, n + b))))
    return parties


def _projection_dim(C, coords, ncols):
    rows = []
    for v in C:
        w = 0
        for idx, bit in enumerate(coords):
            if (v >> bit) & 1:
                w |= 1 << idx
        rows.append(w)
    return rank_bits(rows, len(coords))


def _trivial_subspace(L, coords, total_qubits):
    """Subspace of L whose Pauli vector is zero on all coordinates in coords.

    A vector L_i lives in GF(2)^{2*total_qubits}: low total_qubits bits are
    the X part, high total_qubits bits are the Z part.
    """
    positions = []
    for q in coords:
        positions.append(q)
        positions.append(total_qubits + q)
    constraints = []
    for pos in positions:
        row = 0
        for i, v in enumerate(L):
            if (v >> pos) & 1:
                row |= 1 << i
        if row:
            constraints.append(row)
    coeffs = nullspace_basis(constraints, len(L))
    out = []
    for coeff in coeffs:
        v = 0
        for i in range(len(L)):
            if (coeff >> i) & 1:
                v ^= L[i]
        out.append(v)
    return out


def stabilizer_profile(F, t):
    """Return {'g', 'e', 's'} for the three contiguous blocks of size t.

    Requires len(F) == 3*t.  e is ordered (e_AB, e_BC, e_CA).
    """
    n = len(F)
    if n != 3 * t:
        raise ValueError("party blocks require len(F) == 3*t")
    C, Cperp, total = graph_code(F, n)
    L = list(C) + [v << total for v in Cperp]
    parties = _party_coordinates(t)

    Lh = [_trivial_subspace(L, parties[p], total) for p in range(3)]
    dim_sum = rank_bits(Lh[0] + Lh[1] + Lh[2], 2 * total)
    g = len(L) - dim_sum

    svec = []
    all_coords = set(range(total))
    for p in range(3):
        S = sorted(parties[p])
        T = sorted(all_coords - parties[p])
        svec.append(_projection_dim(C, S, total) + _projection_dim(C, T, total) - n)
    svec = tuple(svec)

    def e_pair(i, j, k):
        num = svec[i] + svec[j] - svec[k] - g
        if num % 2 != 0:
            raise ValueError("non-integral e count")
        val = num // 2
        if val < 0:
            raise ValueError("negative e count")
        return val

    e = (e_pair(0, 1, 2), e_pair(1, 2, 0), e_pair(0, 2, 1))
    if g < 0:
        raise ValueError("negative g")
    return {"g": g, "e": e, "s": svec}


def normal_form_price_bounds(g, e, svec):
    """Certified [lower, upper] log2 tensor-rank bounds from normal-form counts.

    Lower bound: max flattening rank exponent = max(svec).
    Upper bound: GHZ triples have rank 2; each EPR pair has rank 2; a triple
    of one EPR per edge is the 2x2 matrix-multiplication tensor M2, which has
    an explicit rank-7 decomposition (Strassen; verified in tensors.py).
    Group k = min(e) triangles, leaving single-edge EPR pairs and GHZ triples:
        rank <= 2^{g + sum(e) - 3k} * 7^k.
    """
    lower = float(max(svec))
    k = min(e)
    upper = float(g + sum(e) - 3 * k + k * math.log2(7.0))
    if upper < lower - 1e-12:
        raise ValueError(f"inconsistent bounds: lower={lower}, upper={upper}")
    return lower, upper


def general_stabilizer_profile(L, party_qubits, n):
    """Compute (g, e, s) for a general pure tripartite stabilizer state.

    L is a list of 2n-bit Pauli vectors (low n bits X, high n bits Z).
    party_qubits is a list of three sets of qubit indices.  This general
    implementation is used to test local-Clifford invariance; the graph-tensor
    routine above is the optimized specialization.
    """
    width = 2 * n
    dimL = len(L)

    def trivial_on(coords):
        positions = []
        for q in coords:
            positions.append(q)
            positions.append(n + q)
        constraints = []
        for pos in positions:
            row = 0
            for i, v in enumerate(L):
                if (v >> pos) & 1:
                    row |= 1 << i
            if row:
                constraints.append(row)
        coeffs = nullspace_basis(constraints, dimL)
        out = []
        for coeff in coeffs:
            v = 0
            for i in range(dimL):
                if (coeff >> i) & 1:
                    v ^= L[i]
            out.append(v)
        return out

    Lh = [trivial_on(party_qubits[p]) for p in range(3)]
    dim_sum = rank_bits(Lh[0] + Lh[1] + Lh[2], width)
    g = dimL - dim_sum
    svec = []
    for p in range(3):
        other = [i for i in range(3) if i != p]
        supported_only_p = trivial_on(party_qubits[other[0]] | party_qubits[other[1]])
        svec.append(len(party_qubits[p]) - len(supported_only_p))
    svec = tuple(svec)
    if (svec[0] + svec[1] - svec[2] - g) % 2:
        raise ValueError("non-integral e")
    e = (
        (svec[0] + svec[1] - svec[2] - g) // 2,
        (svec[1] + svec[2] - svec[0] - g) // 2,
        (svec[0] + svec[2] - svec[1] - g) // 2,
    )
    return g, e, svec


def _local_gl2_group():
    """The six invertible 2x2 matrices over GF(2) (local Cliffords mod Pauli)."""
    group = []
    for m00, m01, m10, m11 in (
        (1, 0, 0, 1),
        (0, 1, 1, 0),
        (1, 1, 0, 1),
        (1, 0, 1, 1),
        (0, 1, 1, 1),
        (1, 1, 1, 0),
    ):
        group.append(((m00, m01), (m10, m11)))
    return group


LOCAL_CLIFFORDS = _local_gl2_group()


def apply_local_clifford(L, n, transforms):
    """Apply local single-qubit GL(2,2) maps to a stabilizer generator basis.

    transforms is a list of n matrices acting on (x_bit, z_bit) of each qubit.
    """
    out = []
    for v in L:
        w = 0
        for q in range(n):
            x = (v >> q) & 1
            z = (v >> (n + q)) & 1
            M = transforms[q]
            nx = (M[0][0] * x) ^ (M[0][1] * z)
            nz = (M[1][0] * x) ^ (M[1][1] * z)
            if nx:
                w |= 1 << q
            if nz:
                w |= 1 << (n + q)
        out.append(w)
    return out
