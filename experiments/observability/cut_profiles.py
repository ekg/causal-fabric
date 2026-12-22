"""Exact graph-tensor cut profiles for general (including nonlinear) CA maps.

For a deterministic map y = F(x) on n bits, the graph tensor is
T_F = sum_{x in GF(2)^n} |x, F(x)> (unnormalized, amplitudes 1).

A party cut groups port bits (x_i, y_i) by cells in a chosen block U vs the
remaining cells V.  The flattening matrix M has rows indexed by port
assignments on U and columns by assignments on V, with a 1 for each x whose
support entry (x, F(x)) has those projections.  We certify:

* rank over Q from the integer Gram matrix G = M M^T (rank G = rank M);
* flatness exactly: G^2 = c G with c = trace(G)/rank(G) iff all nonzero
  singular values squared equal c.  Trace(G) = 2^n (number of tensor entries),
  so normalized squared singular values are 1/rank repeated rank times.

No numerical tolerances or SVD are used in the certificate.
"""

from __future__ import annotations

from fractions import Fraction

from .nonlinear import apply_rule


def rational_rank_int(matrix: list[list[int]]) -> int:
    """Exact rank over Q of a small integer matrix (Gaussian elimination)."""
    if not matrix:
        return 0
    m = len(matrix)
    n = len(matrix[0])
    a = [[Fraction(v) for v in row] for row in matrix]
    rank = 0
    col = 0
    while rank < m and col < n:
        pivot = None
        for r in range(rank, m):
            if a[r][col] != 0:
                pivot = r
                break
        if pivot is None:
            col += 1
            continue
        a[rank], a[pivot] = a[pivot], a[rank]
        pv = a[rank][col]
        a[rank] = [v / pv for v in a[rank]]
        for r in range(m):
            if r != rank and a[r][col] != 0:
                factor = a[r][col]
                a[r] = [a[r][c] - factor * a[rank][c] for c in range(n)]
        rank += 1
        col += 1
    return rank


def _project(v: int, qubits: list[int]) -> int:
    out = 0
    for k, q in enumerate(qubits):
        if (v >> q) & 1:
            out |= 1 << k
    return out


def graph_cut_profile_general(
    rule: int, n: int, party_cells: list[int], steps: int = 1
) -> dict:
    """Exact flattening rank and flatness certificate for a party cut."""
    in_party_qubits = []
    for i in party_cells:
        in_party_qubits.extend([i, n + i])
    party_set = set(in_party_qubits)
    rest_qubits = [q for q in range(2 * n) if q not in party_set]
    num_rows = 1 << len(in_party_qubits)
    row_supports: list[set[int]] = [set() for _ in range(num_rows)]
    total_entries = 0
    for x in range(1 << n):
        y = x
        for _ in range(steps):
            y = apply_rule(rule, n, y)
        v = x | (y << n)
        u = _project(v, in_party_qubits)
        w = _project(v, rest_qubits)
        row_supports[u].add(w)
        total_entries += 1
    # Integer Gram matrix G[i][j] = |support_i & support_j|.
    grams = [
        [len(row_supports[i] & row_supports[j]) for j in range(num_rows)]
        for i in range(num_rows)
    ]
    rank = rational_rank_int(grams)
    trace = sum(grams[i][i] for i in range(num_rows))
    assert trace == total_entries
    flat = False
    normalized_value = None
    multiplicity = rank
    if rank > 0 and trace % rank == 0:
        c = trace // rank
        # Check G^2 == c G exactly.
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
            normalized_value = c / trace  # = 1 / rank
    return {
        "rule": rule,
        "n": n,
        "steps": steps,
        "party_cells": list(party_cells),
        "num_rows": num_rows,
        "total_entries": total_entries,
        "flattening_rank": rank,
        "flat_certified": flat,
        "normalized_squared_singular_value": normalized_value,
        "multiplicity": multiplicity,
        "gram": grams,
    }


def tripartite_cut_profile_general(
    rule: int, n: int, blocks: list[list[int]], steps: int = 1
) -> dict:
    profiles = [
        graph_cut_profile_general(rule, n, block, steps) for block in blocks
    ]
    return {
        "rule": rule,
        "n": n,
        "steps": steps,
        "blocks": [list(b) for b in blocks],
        "profiles": profiles,
        "log2_ranks": [
            p["flattening_rank"].bit_length() - 1
            if (p["flattening_rank"] & (p["flattening_rank"] - 1)) == 0
            else None
            for p in profiles
        ],
        "flat_flags": [p["flat_certified"] for p in profiles],
    }
