"""Graph tensors of linear maps over GF(2): matroids, stabilizer profiles,
port relabelings, and exact connectivity tables.

Conventions follow the repository calibration:
  * a linear map ``F: GF(2)^N -> GF(2)^N`` is stored as ``N`` row bitmasks;
  * graph-tensor support code coordinates are ``0..N-1`` for inputs ``x_i``
    and ``N..2N-1`` for outputs ``y_i``;
  * the support code is ``C_F = {(x, F x)}`` of dimension ``N``.
"""

from __future__ import annotations

import math

from experiments.frames.gf2 import (
    mat_mul_rows,
    mat_pow,
    reflect_rows,
    ring_matrix_from_rule,
    shift_rows,
)
from experiments.frames.stabilizer import general_stabilizer_profile, graph_code
from experiments.matroids import gf2

from .gf2_tensors import gf2_rank_int_rows
from .partitions import cell_mask_to_qubit_mask


# ---------------------------------------------------------------------------
# Support code and matroid connectivity
# ---------------------------------------------------------------------------

def graph_support_basis(F_rows, N):
    """Canonical RREF basis of the graph code ``{(x, Fx)} <= GF(2)^(2N)``."""
    rows = []
    for j in range(N):
        v = 1 << j
        for i in range(N):
            if (F_rows[i] >> j) & 1:
                v |= 1 << (N + i)
        rows.append(v)
    return gf2.rref_basis(rows)


def projection_dim(code_basis, coord_mask, total):
    """Dimension of the projection of a binary code onto ``coord_mask``."""
    coords = [q for q in range(total) if (coord_mask >> q) & 1]
    rows = []
    for v in code_basis:
        w = 0
        for idx, q in enumerate(coords):
            if (v >> q) & 1:
                w |= 1 << idx
        rows.append(w)
    return gf2_rank_int_rows(rows)


def matroid_connectivity(code_basis, coord_mask, total, rank_dim):
    """Connectivity ``lambda(U) = r(U) + r(E\\U) - r(E)`` of the support code."""
    full = (1 << total) - 1
    return (
        projection_dim(code_basis, coord_mask, total)
        + projection_dim(code_basis, full ^ coord_mask, total)
        - rank_dim
    )


def qubit_cut_exponents(F_rows, N, coord_masks):
    """Connectivity lambda for each qubit coordinate mask (with caching)."""
    basis = graph_support_basis(F_rows, N)
    total = 2 * N
    full = (1 << total) - 1
    cache = {}

    def get(mask):
        if mask not in cache:
            cache[mask] = matroid_connectivity(basis, mask, total, N)
        return cache[mask]

    out = {}
    for mask in coord_masks:
        out[mask] = get(mask)
        out[full ^ mask] = get(full ^ mask)
    return out


def cell_cut_exponent_table(F_rows, N):
    """lambda for every subset of the ``N`` cell ports (each cell = x_i, y_i)."""
    basis = graph_support_basis(F_rows, N)
    full = (1 << (2 * N)) - 1
    cell_coords = [cell_mask_to_qubit_mask(cm, N) for cm in range(1 << N)]
    cache = {}

    def proj(qmask):
        if qmask not in cache:
            cache[qmask] = projection_dim(basis, qmask, 2 * N)
        return cache[qmask]

    out = []
    for qmask in cell_coords:
        out.append(proj(qmask) + proj(full ^ qmask) - N)
    return out


def all_subset_connectivity(F_rows, N):
    """Exact lambda(mask) for every subset of the ``2N`` qubit coordinates.

    Returns a list of length ``2**(2N)``.  Brute exact GF(2) projection ranks;
    intended for small ``N <= 9`` certificates only.
    """
    basis = graph_support_basis(F_rows, N)
    total = 2 * N
    full = (1 << total) - 1
    ranks = [0] * (1 << total)
    for mask in range(1, 1 << total):
        ranks[mask] = projection_dim(basis, mask, total)
    return [ranks[mask] + ranks[full ^ mask] - N for mask in range(1 << total)]


def apply_matrix_to_vec(F_rows, x):
    """Apply a GF(2) matrix given by row bitmasks to vector ``x``."""
    y = 0
    for i, row in enumerate(F_rows):
        if (row & x).bit_count() & 1:
            y |= 1 << i
    return y


# ---------------------------------------------------------------------------
# Stabilizer normal-form profile on arbitrary qubit parties
# ---------------------------------------------------------------------------

def stabilizer_profile_party_masks(F_rows, N, party_qubit_masks):
    """Return ``(g, e, svec)`` for a graph tensor and arbitrary party masks.

    Uses the repository's general pure-tripartite stabilizer count routine.
    The graph tensor has ``N`` input and ``N`` output qubits; each party mask
    is a mask over the ``2N`` qubit coordinates.
    """
    C, Cperp, total = graph_code(F_rows, N)
    L = list(C) + [v << total for v in Cperp]
    party_sets = [
        {q for q in range(total) if (mask >> q) & 1}
        for mask in party_qubit_masks
    ]
    g, e, svec = general_stabilizer_profile(L, party_sets, total)
    return g, e, svec


def normal_form_rank_interval(g, e, svec):
    """Certified log2 tensor-rank interval from normal-form counts.

    Lower bound: largest party flattening exponent ``max(svec)``.
    Upper bound: explicit GHZ/EPR/M2 decomposition bound
    ``g + sum(e) - 3*min(e) + min(e)*log2(7)``.
    The interval is exact when the bounds coincide.
    """
    lower = int(max(svec))
    k = min(e)
    upper = float(g + sum(e) - 3 * k + k * math.log2(7.0))
    if upper < lower - 1e-12:
        raise AssertionError(f"inconsistent interval lower={lower} upper={upper}")
    return {
        "lower_log2": lower,
        "upper_log2": upper,
        "exact_log2": float(lower) if abs(upper - lower) <= 1e-12 else None,
    }


def sorted_profile_summary(g, e, svec):
    """Deterministic summary tuple with sorted ``s`` and sorted ``e``."""
    s_sorted = tuple(sorted(svec))
    e_sorted = tuple(sorted(e))
    interval = normal_form_rank_interval(g, e, svec)
    return {
        "g": int(g),
        "e": list(e),
        "e_sorted": list(e_sorted),
        "s": list(svec),
        "s_sorted": list(s_sorted),
        "max_s": int(max(svec)),
        "sum_s": int(sum(svec)),
        "rank_interval": interval,
    }


# ---------------------------------------------------------------------------
# Explicit port relabeling between Rules 90 and 102
# ---------------------------------------------------------------------------

def port_permutation_90_to_102(t):
    """Explicit port permutation mapping Rule-90 time-t graph tensor to 102.

    For odd ``n = 3t``, let ``P`` be the coordinate permutation
    ``(P x)_i = x_{2i mod n}`` and ``S`` the cyclic shift.  Then
    ``P^{-1} S P = S^2`` and, on the ring of length ``n``,
    ``F90^t = S^{-t}(I+S^2)^t = S^{-t} P^{-1} (I+S)^t P
             = Q F102^t P``
    with ``Q = S^{-t} P^{-1}``.  Both ``P`` and ``Q`` are coordinate
    permutations, so the graph tensors are equal after relabeling the input
    ports by ``P`` and the output ports by ``Q`` (no local basis change).

    Returns a dictionary certificate, or ``None`` for even ``n`` where
    multiplication by 2 modulo ``n`` is not bijective.
    """
    n = 3 * t
    if n % 2 == 0:
        return None

    def perm_matrix(p):
        return [1 << (p[i] % n) for i in range(n)]

    p = [(2 * i) % n for i in range(n)]
    p_inv_list = [(pow(2, -1, n) * i) % n for i in range(n)]
    P = perm_matrix(p)
    Pinv = perm_matrix(p_inv_list)
    S = perm_matrix([(i + 1) % n for i in range(n)])
    Sminus_t = mat_pow(S, (-t) % n, n) if t % n else [1 << i for i in range(n)]
    Q = mat_mul_rows(Sminus_t, Pinv, n)

    F90 = ring_matrix_from_rule(90, n, steps=t)
    F102 = ring_matrix_from_rule(102, n, steps=t)
    matrix_equals = mat_mul_rows(mat_mul_rows(Q, F102, n), P, n) == F90

    q = []
    q_permutation = True
    for row in Q:
        if row.bit_count() != 1:
            q_permutation = False
            break
        q.append(row.bit_length() - 1)
    q_inv = [0] * n
    if q_permutation:
        for i, qi in enumerate(q):
            q_inv[qi] = i
    # old port j -> new port index
    old_x_to_new = p_inv_list
    old_y_to_new = q if q_permutation else None

    support_ok = False
    matched = 0
    if q_permutation:
        support_ok = True
        for x in range(1 << n):
            y90 = apply_matrix_to_vec(F90, x)
            u = 0
            for i in range(n):
                if (x >> p[i]) & 1:
                    u |= 1 << i
            v = 0
            for i in range(n):
                if (y90 >> q_inv[i]) & 1:
                    v |= 1 << i
            if apply_matrix_to_vec(F102, u) != v:
                support_ok = False
                break
            matched += 1
    return {
        "t": t,
        "n": n,
        "p": p,
        "p_inv": p_inv_list,
        "q": q if q_permutation else None,
        "q_inv": q_inv if q_permutation else None,
        "Q_is_permutation": q_permutation,
        "matrix_equality_F90_equals_Q_F102_P": matrix_equals,
        "support_map_verified_all_codewords": support_ok,
        "codewords_verified": matched,
        "total_codewords": 1 << n,
        "old_input_leg_to_new_index": old_x_to_new,
        "old_output_leg_to_new_index": old_y_to_new,
    }


def dihedral_output_frames_90_to_102(t):
    """Dihedral output frames (r, s) with S^s R^r F90 == F102 (small t)."""
    n = 3 * t
    F90 = ring_matrix_from_rule(90, n, steps=t)
    F102 = ring_matrix_from_rule(102, n, steps=t)
    found = []
    for r in (0, 1):
        for s in range(n):
            M = reflect_rows(F90) if r else F90
            M = shift_rows(M, s)
            if M == F102:
                found.append({"r": r, "s": s})
    return found


# ---------------------------------------------------------------------------
# Bell-product graph tensors: reduction witness for NP-hard partitioning
# ---------------------------------------------------------------------------

def bell_product_tensor(edges, n_vertices):
    """Explicit unnormalized Bell-product tensor on vertex ports.

    For each undirected edge ``(u, v)`` place an EPR pair
    ``|00> + |11>`` with one qubit at port ``u`` and one at port ``v``.
    Port ``v`` therefore has local dimension ``2**deg(v)``; its local basis
    state is the bit tuple of incident edge values in sorted edge order.

    Returns a dictionary keyed by the tuple of vertex local basis indices
    (integers), with integer amplitude 1 for each edge-bit assignment.
    """
    edges = [tuple(e) for e in edges]
    incident = [[] for _ in range(n_vertices)]
    for idx, (u, v) in enumerate(edges):
        incident[u].append((idx, 0))
        incident[v].append((idx, 1))
    tensor = {}
    for edge_bits in range(1 << len(edges)):
        key = []
        for v in range(n_vertices):
            local = 0
            for pos, (edge_idx, _) in enumerate(incident[v]):
                if (edge_bits >> edge_idx) & 1:
                    local |= 1 << pos
            key.append(local)
        tensor[tuple(key)] = 1
    return tensor


def graph_cut_size(n_vertices, edges, subset_mask):
    """Number of edges crossing subset ``subset_mask`` | complement."""
    count = 0
    for u, v in edges:
        if ((subset_mask >> u) & 1) != ((subset_mask >> v) & 1):
            count += 1
    return count


def pull_back_qubit_partition(part_masks, N, perm_cert):
    """Apply a Rule-90 -> Rule-102 port permutation to a qubit-port partition.

    ``perm_cert`` is the dictionary returned by
    :func:`port_permutation_90_to_102`.  ``part_masks`` are masks over the
    ``2N`` qubit coordinates of the Rule-90 tensor; the result is the image
    partition over the Rule-102 tensor's qubit coordinates.
    """
    old_x = perm_cert["old_input_leg_to_new_index"]
    old_y = perm_cert["old_output_leg_to_new_index"]
    out = []
    for mask in part_masks:
        new_mask = 0
        for q in range(2 * N):
            if (mask >> q) & 1:
                if q < N:
                    new_idx = old_x[q]
                else:
                    new_idx = N + old_y[q - N]
                new_mask |= 1 << new_idx
        out.append(new_mask)
    return tuple(sorted(out))
