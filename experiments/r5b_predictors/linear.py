"""Linear Mealy regions over GF(2): exact observability-rank prediction theorem.

Restricted class
----------------
State space S = F_2^n, input alphabet A = F_2^m, raw output alphabet
B = F_2^p.  A linear region has zero initial state and linear tables

    delta(s, a) = M s + N a,        lambda(s, a) = P s + Q a        (GF(2)),

where M is n x n, N is n x m, P is p x n, Q is p x m.

Context: active interface inputs A_E subseteq A are a linear subspace U of
F_2^m, and the observation map mu : B -> F_2^q is linear, mu(b) = R b for a
q x p matrix R over GF(2).  All finite words over A_E are allowed.

The theorem proved in notes.md is:
    C_arb(R|E) states = 2^rank(O_obs restricted to W),
    C_arb bits = rank(O_obs restricted to W),
    C_quot(R|E) states = 2^rank(O_full restricted to W),
    C_quot bits = rank(O_full restricted to W),
where
    W = span{ M^k N u : k >= 0, u in U }   (reachable-state direction space),
    O_full = stack_{t=0..n-1}(P M^t),
    O_obs  = stack_{t=0..n-1}(R P M^t).

All matrices are represented by row bitmasks (integer whose bit j is the
coefficient of coordinate j).  The implementation is exact GF(2) arithmetic.
"""

from __future__ import annotations

from itertools import product
from typing import Iterable, Sequence

from experiments.context4_partial.semantics import MealyMachine, PartialObservationContext

from .core import gf2_rank


# ---------------------------------------------------------------------------
# GF(2) vector/matrix helpers (bitmask rows)
# ---------------------------------------------------------------------------


def mat_vec(rows: Sequence[int], v: int) -> int:
    out = 0
    for i, row in enumerate(rows):
        if (row & v).bit_count() & 1:
            out |= 1 << i
    return out


def row_times_mat(row: int, rows: Sequence[int], ncols: int) -> int:
    """Row vector (bitmask over rows of M) times matrix M (row bitmasks)."""
    # Result coordinate j = sum_i row_i * M[i][j].
    out = 0
    for j in range(ncols):
        # column j of M as bitmask over input coordinates i
        col = 0
        for i, r in enumerate(rows):
            if (r >> j) & 1:
                col |= 1 << i
        if (row & col).bit_count() & 1:
            out |= 1 << j
    return out


def compose_matrices(R: Sequence[int], P: Sequence[int], n_inner: int) -> list[int]:
    """Rows of R (q x p) times P (p x n), returning q row bitmasks over n."""
    out = []
    for r in R:
        acc = 0
        for i in range(n_inner):
            if (r >> i) & 1:
                acc ^= P[i]
        out.append(acc)
    return out


def linear_span_basis(vectors: Iterable[int]) -> list[int]:
    """Canonical GF(2) basis (row-echelon pivot dict values sorted)."""
    basis: dict[int, int] = {}
    for v in vectors:
        x = int(v)
        while x:
            pivot = x.bit_length() - 1
            if pivot in basis:
                x ^= basis[pivot]
            else:
                basis[pivot] = x
                break
    return [basis[k] for k in sorted(basis, reverse=True)]


def is_linear_subspace(inputs: Sequence[int]) -> bool:
    """True iff a subset of F_2^m (integers) is a linear subspace."""
    vals = set(int(a) for a in inputs)
    if 0 not in vals:
        return False
    for a in vals:
        for b in vals:
            if (a ^ b) not in vals:
                return False
    return True


def observability_rows(C: Sequence[int], M: Sequence[int], n: int, order: int | None = None) -> list[int]:
    """Stack rows C M^t for t = 0..order-1 (default order=n)."""
    if order is None:
        order = n
    rows: list[int] = []
    cur = list(C)
    for _ in range(order):
        rows.extend(cur)
        cur = [row_times_mat(r, M, n) for r in cur]
    return rows


def restricted_rank(row_functionals: Sequence[int], W_basis: Sequence[int]) -> int:
    """Rank of the linear functionals restricted to span(W_basis)."""
    if not W_basis or not row_functionals:
        return 0
    matrix = [
        [(row & w).bit_count() & 1 for w in W_basis]
        for row in row_functionals
    ]
    return gf2_rank(matrix)


def reachable_direction_basis(
    M: Sequence[int],
    N: Sequence[int],
    active_inputs: Sequence[int],
    n: int,
) -> list[int]:
    """Span of {M^k N u : k >= 0, u in active_inputs} in F_2^n."""
    gens: list[int] = []
    for a in active_inputs:
        v = mat_vec(N, a)
        for _ in range(n):
            gens.append(v)
            v = mat_vec(M, v)
    return linear_span_basis(gens)


def linear_cost_prediction(
    n: int,
    m: int,
    p: int,
    M: Sequence[int],
    N: Sequence[int],
    P: Sequence[int],
    Q: Sequence[int],
    active_inputs: Sequence[int],
    R_obs: Sequence[int],
) -> dict[str, int]:
    """Exact observability-rank prediction for C_arb and C_quot on a linear region."""
    if not is_linear_subspace(active_inputs):
        raise ValueError("active_inputs must be a linear subspace for the linear theorem")
    W = reachable_direction_basis(M, N, active_inputs, n)
    O_full = observability_rows(P, M, n)
    C_obs = compose_matrices(R_obs, P, p)
    O_obs = observability_rows(C_obs, M, n)
    r_full = restricted_rank(O_full, W)
    r_obs = restricted_rank(O_obs, W)
    return {
        "W_dim": len(W),
        "obs_rank": r_obs,
        "full_rank": r_full,
        "predicted_c_arb_bits": r_obs,
        "predicted_c_quot_bits": r_full,
        "predicted_c_arb_states": 1 << r_obs,
        "predicted_c_quot_states": 1 << r_full,
    }


# ---------------------------------------------------------------------------
# Construct the ordinary finite Mealy region/context from linear data
# ---------------------------------------------------------------------------


def build_linear_region(
    n: int,
    m: int,
    p: int,
    M: Sequence[int],
    N: Sequence[int],
    P: Sequence[int],
    Q: Sequence[int],
    name: str = "R_linear",
) -> MealyMachine:
    states = tuple(range(1 << n))
    inputs = tuple(range(1 << m))
    outputs = tuple(range(1 << p))
    trans = {}
    out = {}
    for s in states:
        for a in inputs:
            trans[(s, a)] = mat_vec(M, s) ^ mat_vec(N, a)
            out[(s, a)] = mat_vec(P, s) ^ mat_vec(Q, a)
    return MealyMachine(
        name=name,
        states=states,
        inputs=inputs,
        outputs=outputs,
        transition=trans,
        output=out,
        initial=(0,),
    )


def build_linear_context(
    k: int,
    p: int,
    R_obs: Sequence[int],
    active_inputs: Sequence[int],
    name: str = "E_linear",
) -> PartialObservationContext:
    """Observation labels are integers 0..2^k-1 from mu(b)=R_obs b."""
    observation_map = {
        b: mat_vec(R_obs, b) for b in range(1 << p)
    }
    return PartialObservationContext(
        name=name,
        allowed_inputs=tuple(active_inputs),
        observation_map=observation_map,
    )


# ---------------------------------------------------------------------------
# Exhaustive / deterministic linear-domain checks
# ---------------------------------------------------------------------------


def _all_matrices(nrows: int, ncols: int) -> list[tuple[int, ...]]:
    """All nrows x ncols binary matrices as row bitmask tuples."""
    rows = []
    for bits in product((0, 1), repeat=nrows * ncols):
        rows_list = []
        for i in range(nrows):
            mask = 0
            for j in range(ncols):
                if bits[i * ncols + j]:
                    mask |= 1 << j
            rows_list.append(mask)
        rows.append(tuple(rows_list))
    return rows


def check_linear_theorem_domain(
    max_n: int = 2,
    *,
    include_p2: bool = True,
) -> dict[str, int]:
    """Compare the observability-rank theorem to exact generic costs.

    Exhaustive over n=1..max_n, m=1, p=1 (and p=2 when include_p2), all
    matrices, both active subspaces {0} and {0,1}, and declared linear
    observation maps (identity, coordinate projections, parity sum, zero).
    """
    from .core import cost_summary

    systems = 0
    contexts = 0
    mismatches = 0
    mismatch_examples: list[dict] = []

    def obs_maps(p: int) -> list[tuple[int, ...]]:
        if p == 1:
            return [(0,), (1,)]
        # p == 2, q in {1,2}
        maps = [
            (0,),        # q=1 all-zero
            (1,),        # q=1 first coordinate
            (2,),        # q=1 second coordinate
            (3,),        # q=1 parity
            (1, 2),      # q=2 identity (row masks for coordinate bits 0 and 1)
            (3, 2),      # q=2 invertible mix
        ]
        return maps

    for n in range(1, max_n + 1):
        m = 1
        L = range(1 << m)  # input vectors 0,1; context inputs are integers
        active_sets = [(0,), (0, 1)]
        ps = [1, 2] if include_p2 else [1]
        for p in ps:
            for M in _all_matrices(n, n):
                for N in _all_matrices(n, m):
                    for P in _all_matrices(p, n):
                        for Q in _all_matrices(p, m):
                            region = build_linear_region(n, m, p, M, N, P, Q)
                            systems += 1
                            for active in active_sets:
                                for R_obs in obs_maps(p):
                                    ctx = build_linear_context(len(R_obs), p, R_obs, active)
                                    exact = cost_summary(region, ctx)
                                    pred = linear_cost_prediction(
                                        n, m, p, M, N, P, Q, active, R_obs
                                    )
                                    contexts += 1
                                    if (
                                        exact["c_arb_bits"] != pred["predicted_c_arb_bits"]
                                        or exact["c_arb_states"] != pred["predicted_c_arb_states"]
                                        or exact["c_quot_bits"] != pred["predicted_c_quot_bits"]
                                        or exact["c_quot_states"] != pred["predicted_c_quot_states"]
                                    ):
                                        mismatches += 1
                                        if len(mismatch_examples) < 5:
                                            mismatch_examples.append(
                                                {
                                                    "n": n, "p": p,
                                                    "M": list(M), "N": list(N),
                                                    "P": list(P), "Q": list(Q),
                                                    "active": list(active),
                                                    "R_obs": list(R_obs),
                                                    "exact": exact,
                                                    "prediction": pred,
                                                }
                                            )
    return {
        "systems": systems,
        "context_instances": contexts,
        "mismatches": mismatches,
        "mismatch_examples": mismatch_examples,
    }
