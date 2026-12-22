"""Static tensor contextual rank and replacement-class bridges over GF(2).

Conventions
-----------
A linear map M: F_2^p -> F_2^q is given by q row masks over p input bits.
Allowed input subspace U is given by an independent basis of p-bit vectors.
Observed output quotient W is given by independent row masks over q output
bits.

The static contextual rank is
    r(M | U, W) = rank(W M |_U),
where W M is the q_obs-by-p composed linear map and |_U restricts its domain
to span(U).  The graph tensor of the restricted/composed map has a 0/1
flattening matrix with rows indexed by u in U and columns by observed output
values; its rank over Q (equivalently over C) is 2^{r(M | U, W)}.
"""

from __future__ import annotations

from itertools import combinations
from typing import Dict, List, Optional, Sequence, Tuple

from experiments.observability.cut_profiles import rational_rank_int
from experiments.observability.gf2 import (
    mat_vec,
    parity,
    rank,
    rowspace_basis,
    xor_selected,
)

from .linear_bridge import (
    control_image_columns,
    future_observability_rows,
    identity_rows,
    input_state_effect,
    span_vectors,
)


# ---------------------------------------------------------------------------
# Static linear contextual rank
# ---------------------------------------------------------------------------

def contextual_linear_rank(
    m_rows: Sequence[int],
    u_basis: Sequence[int],
    w_rows: Sequence[int],
) -> dict:
    """r(M | U, W) = rank(W M |_U) for M: F_2^p -> F_2^q."""
    m_rows = list(m_rows)
    q = len(m_rows)
    u_basis = rowspace_basis(list(u_basis))
    w_rows = rowspace_basis(list(w_rows))
    composed_rows = [xor_selected(m_rows, w) for w in w_rows]
    restricted_rows: List[int] = []
    for row in composed_rows:
        mask = 0
        for j, u in enumerate(u_basis):
            if parity(row & u):
                mask |= 1 << j
        restricted_rows.append(mask)
    r = rank(restricted_rows)
    return {
        "composed_rows": composed_rows,
        "restricted_rows": restricted_rows,
        "r": r,
        "u_basis": u_basis,
        "w_rows": w_rows,
        "q": q,
    }


def compose_linear_rows(m_rows: Sequence[int], w_rows: Sequence[int]) -> List[int]:
    w_norm = rowspace_basis(list(w_rows))
    return [xor_selected(list(m_rows), w) for w in w_norm]


def observed_codes_for_inputs(
    m_rows: Sequence[int],
    u_basis: Sequence[int],
    w_rows: Sequence[int],
) -> Dict[int, int]:
    """Map each u in span(U) to the observed output code W M u."""
    m_rows = list(m_rows)
    w_norm = rowspace_basis(list(w_rows))
    u_span = span_vectors(rowspace_basis(list(u_basis)))
    codes: Dict[int, int] = {}
    for u in u_span:
        y = mat_vec(m_rows, u)
        code = 0
        for i, w in enumerate(w_norm):
            if parity(w & y):
                code |= 1 << i
        codes[u] = code
    return codes


def graph_tensor_flattening_matrix(
    m_rows: Sequence[int],
    u_basis: Sequence[int],
    w_rows: Sequence[int],
) -> dict:
    """Exact 0/1 flattening matrix of the graph tensor of W M restricted to U.

    Rows are indexed by u in span(U); columns are indexed by all observed
    output values z in F_2^{q_obs}.  Entry (u,z) is 1 iff W M u = z.
    Its rational rank equals 2^{rank(W M|_U)}.
    """
    m_rows = list(m_rows)
    w_norm = rowspace_basis(list(w_rows))
    u_norm = rowspace_basis(list(u_basis))
    q_obs = len(w_norm)
    codes = observed_codes_for_inputs(m_rows, u_norm, w_norm)
    u_span = sorted(codes.keys())
    n_cols = 1 << q_obs
    matrix = [[1 if codes[u] == z else 0 for z in range(n_cols)] for u in u_span]
    r = contextual_linear_rank(m_rows, u_norm, w_norm)["r"]
    rq = rational_rank_int(matrix)
    return {
        "matrix": matrix,
        "u_span": u_span,
        "codes": [codes[u] for u in u_span],
        "q_obs": q_obs,
        "r": r,
        "rank_over_Q": rq,
        "expected_rank_over_Q": 1 << r,
        "rank_formula_holds": rq == (1 << r),
    }


# ---------------------------------------------------------------------------
# Replacement classes for r(M | U, W)
# ---------------------------------------------------------------------------

def unconstrained_replacement_lift(
    m_rows: Sequence[int],
    u_basis: Sequence[int],
    w_rows: Sequence[int],
    p: Optional[int] = None,
) -> dict:
    """Construct a linear S: F_2^p -> F_2^q with W S|_U = W M|_U and rank r.

    The section of W is chosen to satisfy W y_j = e_j for each observed output
    coordinate j; S(u) is the section applied to W M u on U and zero on a
    complement of U.  Rank(S) = rank(W M|_U) = r attains the lower bound
    rank(S) >= rank(W S|_U) = r for unrestricted linear operators.
    """
    m_rows = list(m_rows)
    if p is None:
        p = max((row.bit_length() for row in m_rows), default=0)
        if u_basis:
            p = max(p, max(u.bit_length() for u in u_basis))
    q = len(m_rows)
    u_norm = rowspace_basis(list(u_basis))
    w_norm = rowspace_basis(list(w_rows))
    q_obs = len(w_norm)
    r = contextual_linear_rank(m_rows, u_norm, w_norm)["r"]

    # Right-inverse section s: F_2^{q_obs} -> F_2^q with W s = identity.
    section_images: List[int] = []
    for j in range(q_obs):
        found = None
        for y in range(1 << q):
            if all(parity(w_norm[i] & y) == (1 if i == j else 0) for i in range(q_obs)):
                found = y
                break
        if found is None:
            raise AssertionError("independent rows of W must be surjective")
        section_images.append(found)

    # Values S(u_j) on the U basis.
    u_images: List[int] = []
    for u in u_norm:
        y = mat_vec(m_rows, u)
        code = 0
        for i, w in enumerate(w_norm):
            if parity(w & y):
                code |= 1 << i
        lift = 0
        for j, bit in enumerate(section_images):
            if (code >> j) & 1:
                lift ^= bit
        u_images.append(lift)

    # Extend u_norm to a basis of F_2^p; define S = 0 on complement vectors.
    full_basis: List[int] = list(u_norm)
    full_values: List[int] = list(u_images)
    current_rank = rank(full_basis)
    for k in range(p):
        e = 1 << k
        new_rank = rank(full_basis + [e])
        if new_rank > current_rank:
            full_basis.append(e)
            full_values.append(0)
            current_rank = new_rank
    if len(full_basis) != p:
        raise AssertionError("failed to extend input basis to full space")

    # Enumerate coefficients of every standard basis vector in full_basis.
    coeff_of: Dict[int, int] = {}
    for mask in range(1 << p):
        v = 0
        for j in range(p):
            if (mask >> j) & 1:
                v ^= full_basis[j]
        coeff_of[v] = mask
    standard_images: List[int] = []
    for k in range(p):
        mask = coeff_of[1 << k]
        val = 0
        for j in range(p):
            if (mask >> j) & 1:
                val ^= full_values[j]
        standard_images.append(val)

    # Row representation of S: row i bit k is bit i of S(e_k).
    s_rows: List[int] = []
    for i in range(q):
        row = 0
        for k in range(p):
            if (standard_images[k] >> i) & 1:
                row |= 1 << k
        s_rows.append(row)

    # Check equality W S|_U = W M|_U.
    s_restricted = contextual_linear_rank(s_rows, u_norm, w_norm)
    m_restricted = contextual_linear_rank(m_rows, u_norm, w_norm)
    equality = s_restricted["restricted_rows"] == m_restricted["restricted_rows"]
    rank_s = rank(s_rows)
    return {
        "S_rows": s_rows,
        "rank_S": rank_s,
        "r": r,
        "equality_on_U_after_W": equality,
        "attains_lower_bound": equality and rank_s == r,
        "section_images": section_images,
    }


def exhaustive_min_replacement_rank(
    m_rows: Sequence[int],
    u_basis: Sequence[int],
    w_rows: Sequence[int],
    p: int,
    q: Optional[int] = None,
) -> dict:
    """Exhaustive minimum rank over all linear S: F_2^p -> F_2^q (small cases)."""
    m_rows = list(m_rows)
    if q is None:
        q = len(m_rows)
    u_norm = rowspace_basis(list(u_basis))
    target = contextual_linear_rank(m_rows, u_norm, w_rows)["restricted_rows"]
    total = 1 << (p * q)
    best_rank: Optional[int] = None
    best_examples: List[List[int]] = []
    for code in range(total):
        s_rows = []
        shift = 0
        for _ in range(q):
            s_rows.append((code >> shift) & ((1 << p) - 1))
            shift += p
        if contextual_linear_rank(s_rows, u_norm, w_rows)["restricted_rows"] == target:
            rk = rank(s_rows)
            if best_rank is None or rk < best_rank:
                best_rank = rk
                best_examples = [s_rows]
            elif rk == best_rank and len(best_examples) < 3:
                best_examples.append(s_rows)
    return {
        "matrices_checked": total,
        "min_rank": best_rank,
        "examples": best_examples,
        "r": contextual_linear_rank(m_rows, u_norm, w_rows)["r"],
    }


# ---------------------------------------------------------------------------
# Product / local replacement counterexample on two qubits
# ---------------------------------------------------------------------------

def _bvec_bit(v: int, i: int) -> int:
    return (v >> i) & 1


def tensor_product_operator_rows(a_rows: Sequence[int], b_rows: Sequence[int]) -> List[int]:
    """Kronecker product A ⊗ B as a 4x4 row list over GF(2) (2-qubit operator)."""
    # Row index (i,j) = 2*i+j; column index (k,l) = 2*k+l.
    out_rows: List[int] = []
    for i in range(2):
        for j in range(2):
            mask = 0
            for k in range(2):
                for l in range(2):
                    entry = ((a_rows[i] >> k) & 1) & ((b_rows[j] >> l) & 1)
                    if entry:
                        mask |= 1 << (2 * k + l)
            out_rows.append(mask)
    return out_rows


def bell_state_local_replacement_counterexample() -> dict:
    """Product/local replacement constraints can destroy attainment of r.

    T = identity on F_2^4 = F_2^2 ⊗ F_2^2; U = span(v), v = e00 + e11
    (entangled Bell vector); W = identity.  r(T|U,W) = rank(T v) = 1, and an
    unrestricted rank-1 linear operator attains W S|_U = W T|_U.  Under the
    declared party-local class S = A ⊗ B, every exact replacement (A⊗B)v = v
    has rank 4; no product replacement of rank 1 or 2 exists.
    """
    v = 0b1001  # |00> + |11>
    t_rows = identity_rows(4)
    u_basis = [v]
    w_rows = identity_rows(4)
    static = contextual_linear_rank(t_rows, u_basis, w_rows)
    lift = unconstrained_replacement_lift(t_rows, u_basis, w_rows)
    product_ranks: Dict[int, int] = {}
    product_examples: List[dict] = []
    for a_code in range(16):
        a_rows = [a_code & 0b11, (a_code >> 2) & 0b11]
        for b_code in range(16):
            b_rows = [b_code & 0b11, (b_code >> 2) & 0b11]
            s_rows = tensor_product_operator_rows(a_rows, b_rows)
            # Check S v = v (W=I, T v = v).
            if mat_vec(s_rows, v) != v:
                continue
            rk = rank(s_rows)
            product_ranks[rk] = product_ranks.get(rk, 0) + 1
            if len(product_examples) < 3:
                product_examples.append(
                    {"A_rows": a_rows, "B_rows": b_rows, "rank": rk}
                )
    return {
        "name": "bell_local_replacement",
        "r": static["r"],
        "unconstrained_rank": lift["rank_S"],
        "unconstrained_attains": lift["attains_lower_bound"],
        "product_replacement_rank_counts": product_ranks,
        "product_min_rank": min(product_ranks) if product_ranks else None,
        "product_examples": product_examples,
        "local_rank_obstruction": (
            bool(product_ranks) and min(product_ranks) > static["r"]
        ),
    }


# ---------------------------------------------------------------------------
# W-state: flattening rank 2, tensor/CP rank 3 over GF(2)
# ---------------------------------------------------------------------------

def w_state_tensor() -> List[int]:
    """W = |100> + |010> + |001> as 8 entries indexed by (a<<2)|(b<<1)|c."""
    entries = [0] * 8
    entries[(1 << 2) | 0 | 0] = 1
    entries[(0 << 2) | (1 << 1) | 0] = 1
    entries[(0 << 2) | 0 | 1] = 1
    return entries


def _rank1_2x2x2(u: int, v: int, w: int) -> List[int]:
    entries = [0] * 8
    for a in range(2):
        for b in range(2):
            for c in range(2):
                entries[(a << 2) | (b << 1) | c] = (
                    _bvec_bit(u, a) & _bvec_bit(v, b) & _bvec_bit(w, c)
                )
    return entries


def _xor_entries(x: Sequence[int], y: Sequence[int]) -> List[int]:
    return [a ^ b for a, b in zip(x, y)]


def w_state_cp_rank_report() -> dict:
    """W-state flattening rank 2; explicit brute-force check CP rank 3 over GF(2)."""
    w_state = w_state_tensor()
    # A|BC flattening: rows A in {0,1}; cols BC in {00,01,10,11}.
    # Index bc = 2*b+c.
    rows = []
    for a in range(2):
        mask = 0
        for b in range(2):
            for c in range(2):
                idx = (a << 2) | (b << 1) | c
                if w_state[idx]:
                    mask |= 1 << (2 * b + c)
        rows.append(mask)
    flat_rank = rank(rows)
    nonzero = [1, 2, 3]
    rank1 = [
        _rank1_2x2x2(u, v, w)
        for u in nonzero
        for v in nonzero
        for w in nonzero
    ]
    rank1_set = {tuple(t) for t in rank1}
    found_rank1 = tuple(w_state) in rank1_set
    found_rank2 = False
    pairs_checked = 0
    for i in range(len(rank1)):
        for j in range(i, len(rank1)):
            pairs_checked += 1
            if _xor_entries(rank1[i], rank1[j]) == w_state:
                found_rank2 = True
                break
        if found_rank2:
            break
    decomposition = [
        _rank1_2x2x2(2, 1, 1),  # |1>|0>|0>
        _rank1_2x2x2(1, 2, 1),  # |0>|1>|0>
        _rank1_2x2x2(1, 1, 2),  # |0>|0>|1>
    ]
    sum3 = [0] * 8
    for term in decomposition:
        sum3 = _xor_entries(sum3, term)
    return {
        "name": "w_state_cp_rank",
        "w_state": w_state,
        "flattening_rows": rows,
        "flattening_rank": flat_rank,
        "rank1_tensors": len(rank1),
        "sums_of_1_or_2_rank1": pairs_checked,
        "representable_with_le_2_terms": found_rank1 or found_rank2,
        "three_term_decomposition_matches": sum3 == w_state,
        "cp_rank_over_GF2": 3 if (not (found_rank1 or found_rank2) and sum3 == w_state) else None,
    }


# ---------------------------------------------------------------------------
# Full trajectory map and static-vs-memory separation
# ---------------------------------------------------------------------------

def trajectory_input_output_map_rows(
    a_rows: Sequence[int],
    b_cols: Sequence[int],
    c_rows: Sequence[int],
    T: int,
    w_rows: Sequence[int],
    observed_times: Sequence[int],
) -> List[int]:
    """Rows of the map from input trajectory (u_0..u_{T-1}) to observed y_t.

    Zero initial state assumed.  Coordinates are grouped as (time j, input bit
    k) with bit index j*p + k.  Output rows are all observed output coordinates
    at all observed times, in time/row order.
    """
    a_rows = list(a_rows)
    c_rows = list(c_rows)
    p = len(b_cols)
    w_norm = rowspace_basis(list(w_rows))
    observed = set(observed_times)
    rows: List[int] = []
    for t in range(T + 1):
        if t not in observed:
            continue
        base = [xor_selected(c_rows, w) for w in w_norm]
        for row0 in base:
            input_mask = 0
            for j in range(t):
                # x_t contribution of u_j is A^{t-1-j} B u_j.
                row = row0
                for _ in range(t - 1 - j):
                    row = xor_selected(a_rows, row)
                for k, b in enumerate(b_cols):
                    if parity(row & b):
                        input_mask |= 1 << (j * p + k)
            rows.append(input_mask)
    return rows


def trajectory_input_basis_rows(p: int, T: int, u_step_basis: Sequence[int]) -> List[int]:
    """Basis of the product trajectory subspace U^T in coordinates j*p+k."""
    u_basis = rowspace_basis(list(u_step_basis))
    basis: List[int] = []
    for j in range(T):
        for u in u_basis:
            basis.append(u << (j * p))
    return basis


def delay_chain_static_vs_memory(T: int = 2) -> dict:
    """Scalar delay chain: static trajectory rank T, causal memory 1 bit.

    Model x_{t+1} = u_t (A=0, B=1, C=1), x_0=0, observed all y_0..y_T.
    Output map is y_t = u_{t-1} for t>=1.  The static input-to-output map rank
    is T (raw flattening rank 2^T), while the contextual Hankel rank is 1 at
    every layer t>=1, so persistent bits = 1.
    """
    from .linear_bridge import compare_linear_quotient_and_rank, contextual_hankel_matrix

    a_rows = [0]
    b_cols = [1]
    c_rows = [1]
    observed_times = tuple(range(T + 1))
    comp = compare_linear_quotient_and_rank(
        a_rows, b_cols, c_rows, T, x0_basis=[], observed_times=observed_times
    )
    rank_profile = [layer["contextual_rank"] for layer in comp["profile"]["layers"]]
    memory_bits = comp["profile"]["persistent_bits"]
    hankel_ranks = [
        contextual_hankel_matrix(
            a_rows, b_cols, c_rows, T, t_cut=t, x0_basis=[], observed_times=observed_times
        )["rank"]
        for t in range(T + 1)
    ]
    map_rows = trajectory_input_output_map_rows(
        a_rows, b_cols, c_rows, T, w_rows=[1], observed_times=observed_times
    )
    # Output coordinate count is number of observed times (C=1); W identity.
    q_obs = len(observed_times)
    # Build graph tensor flattening with full input trajectory basis.
    input_basis = identity_rows(T)  # one scalar input per step, p=1
    static = graph_tensor_flattening_matrix(
        map_rows, input_basis, identity_rows(q_obs)
    )
    return {
        "name": "delay_chain_T" + str(T),
        "T": T,
        "contextual_rank_profile": rank_profile,
        "persistent_bits": memory_bits,
        "hankel_ranks": hankel_ranks,
        "input_output_map_rank": rank(map_rows),
        "static_log2_tensor_rank": static["r"],
        "static_raw_tensor_rank": static["rank_over_Q"],
        "static_rank_holds": static["rank_formula_holds"],
        "strict_gap": static["r"] > memory_bits,
        "memory_le_static_log_rank": memory_bits <= static["r"],
    }
