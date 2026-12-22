"""Matroid views of binary codes and stabilizer spaces.

Two labeled matroids appear in this lane:

1. The column matroid of a generator matrix of a stabilizer space ``L`` on
   ``2n`` labeled Pauli coordinates, with ``r(S) = dim proj_S L``.
2. The labeled matroid of a support code ``C <= GF(2)^n`` on ``n`` qubit
   coordinates, with the same rank formula.

Over GF(2), a full labeled rank oracle determines the represented rowspace
uniquely (binary matroids are uniquely GF(2)-representable up to row
operations and column scalings; scalings are trivial over GF(2)).  Block-only
matroid ranks do not determine the tripartite GHZ count ``g``.
"""

from __future__ import annotations

from experiments.matroids import gf2, stabilizer


def support_code_stabilizer_basis(C_basis, n_qubits):
    """Stabilizer space of the equal superposition on ``C <= GF(2)^n``.

    Uses X generators from ``C`` and Z generators from the orthogonal
    complement ``C^perp`` (standard dot product).  Returns a canonical basis of
    ``L = X_C + Z_{C^perp}`` in the x/z layout of ``stabilizer.py``.
    """
    C_basis = tuple(C_basis)
    n = n_qubits
    c_perp = gf2.nullspace(C_basis, n)
    rows = list(C_basis) + [d << n for d in c_perp]
    return gf2.rref_basis(rows)


def _block_rank_profile_masks(basis, block_masks):
    ranks = {}
    single = [gf2.projection_dim(basis, m) for m in block_masks]
    for idx, name in enumerate(("A", "B", "C")):
        ranks[name] = single[idx]
    for i, j, name in ((0, 1, "AB"), (1, 2, "BC"), (2, 0, "CA")):
        ranks[name] = gf2.projection_dim(basis, block_masks[i] | block_masks[j])
    full = 0
    for m in block_masks:
        full |= m
    ranks["ABC"] = gf2.projection_dim(basis, full)
    return ranks


def pauli_block_rank_profile(L_basis, parties, n_qubits):
    """Block ranks of the labeled Pauli matroid of ``L``."""
    masks = [stabilizer.pauli_coord_mask(p, n_qubits) for p in parties]
    return _block_rank_profile_masks(L_basis, masks)


def code_block_rank_profile(C_basis, parties_qubits, n_qubits):
    """Block ranks of the support-code matroid on qubit coordinates."""
    masks = []
    for party in parties_qubits:
        mask = 0
        for q in party:
            mask |= 1 << q
        masks.append(mask)
    return _block_rank_profile_masks(C_basis, masks)


def recover_g_from_pauli_matroid(L_basis, parties, n_qubits):
    """Reconstruct ``L`` from its full labeled Pauli matroid and compute counts."""
    oracle = gf2.rank_oracle_from_basis(L_basis, 2 * n_qubits)
    reconstructed = gf2.reconstruct_from_rank_oracle(oracle, 2 * n_qubits)
    counts = stabilizer.tripartite_counts(reconstructed, parties, n_qubits)
    return reconstructed, counts


def recover_g_from_support_matroid(C_basis, parties_qubits, n_qubits):
    """Reconstruct ``C`` from its full labeled matroid, form ``L``, compute counts."""
    oracle = gf2.rank_oracle_from_basis(C_basis, n_qubits)
    c_recon = gf2.reconstruct_from_rank_oracle(oracle, n_qubits)
    L_basis = support_code_stabilizer_basis(c_recon, n_qubits)
    counts = stabilizer.tripartite_counts(L_basis, parties_qubits, n_qubits)
    return c_recon, L_basis, counts


def naive_inclusion_exclusion(L_basis, parties, n_qubits):
    """Dimension inclusion-exclusion using only the three L_hatP and pair intersections.

    For a pure tripartite stabilizer space this quantity equals dim L
    identically, so it carries no information about g.
    """
    U = stabilizer.trivial_on_party_basis(L_basis, parties[0], n_qubits)
    V = stabilizer.trivial_on_party_basis(L_basis, parties[1], n_qubits)
    W = stabilizer.trivial_on_party_basis(L_basis, parties[2], n_qubits)
    dU, dV, dW = len(U), len(V), len(W)
    dUV = len(gf2.subspace_intersection_basis(U, V))
    dVW = len(gf2.subspace_intersection_basis(V, W))
    dWU = len(gf2.subspace_intersection_basis(W, U))
    # Triple intersection: basis of U∩V∩W
    inter_UV = gf2.subspace_intersection_basis(U, V)
    dT = len(gf2.subspace_intersection_basis(inter_UV, W))
    return {
        "sum_dims": dU + dV + dW,
        "pair_intersections": (dUV, dVW, dWU),
        "triple_intersection": dT,
        "inclusion_exclusion": dU + dV + dW - dUV - dVW - dWU + dT,
        "dim_L": len(gf2.echelon_basis(L_basis)),
        "U": U, "V": V, "W": W,
    }


def intersection_formula_g(L_basis, parties, n_qubits):
    """Cheap formula g = dim((U+V)∩W) - dim(U∩W) - dim(V∩W)."""
    U = stabilizer.trivial_on_party_basis(L_basis, parties[0], n_qubits)
    V = stabilizer.trivial_on_party_basis(L_basis, parties[1], n_qubits)
    W = stabilizer.trivial_on_party_basis(L_basis, parties[2], n_qubits)
    UV = gf2.subspace_sum_basis(U, V)
    d_UV_W = len(gf2.subspace_intersection_basis(UV, W))
    d_UW = len(gf2.subspace_intersection_basis(U, W))
    d_VW = len(gf2.subspace_intersection_basis(V, W))
    return d_UV_W - d_UW - d_VW
