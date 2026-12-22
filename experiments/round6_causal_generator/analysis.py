"""Exact causal-state and generator-size analysis for first-order Markov laws."""

from __future__ import annotations

from fractions import Fraction
from typing import Sequence

from .exact import (
    matrix_multiply,
    rank,
    row_vector_matrix,
    validate_distribution,
    validate_stochastic_matrix,
)
from .families import reset_edge_hmm
from .hmm import EdgeHMM


def pair_joint_matrix(
    P: Sequence[Sequence[Fraction]], pi: Sequence[Fraction]
) -> list[list[Fraction]]:
    """Joint law J[o, o'] = P(O_0=o, O_1=o') = pi_o P[o, o']."""
    q = validate_stochastic_matrix(P)
    validate_distribution(pi, "pi")
    if len(pi) != q:
        raise ValueError("pi/P size mismatch")
    return [[pi[o] * P[o][op] for op in range(q)] for o in range(q)]


def first_order_causal_analysis(
    P: Sequence[Sequence[Fraction]], pi: Sequence[Fraction]
) -> dict:
    """Exact causal-state partition of a stationary first-order Markov chain.

    Requires every symbol to have positive stationary probability.  Causal
    states are the distinct rows of P; masses sum pi over symbols sharing a
    row; C_mu is the entropy of those class masses.
    """
    q = validate_stochastic_matrix(P)
    validate_distribution(pi, "pi")
    if len(pi) != q:
        raise ValueError("pi/P size mismatch")
    if any(x <= 0 for x in pi):
        raise ValueError("positive stationary support required")
    for j in range(q):
        lhs = sum(pi[i] * P[i][j] for i in range(q))
        if lhs != pi[j]:
            raise ValueError("pi is not stationary for P")

    row_to_class: dict[tuple[Fraction, ...], int] = {}
    classes: list[dict] = []
    for o in range(q):
        row_key = tuple(P[o])
        if row_key not in row_to_class:
            row_to_class[row_key] = len(classes)
            classes.append({"row": row_key, "symbols": [], "mass": Fraction(0)})
        ci = row_to_class[row_key]
        classes[ci]["symbols"].append(o)
        classes[ci]["mass"] += pi[o]

    masses = tuple(cls["mass"] for cls in classes)
    return {
        "symbol_count": q,
        "distinct_row_count": len(classes),
        "causal_state_count": len(classes),
        "classes": [
            {
                "symbols": tuple(cls["symbols"]),
                "row": tuple(cls["row"]),
                "mass": cls["mass"],
            }
            for cls in classes
        ],
        "class_masses": masses,
        "c_mu_distribution": masses,
    }


def validate_stochastic_factorization(
    P: Sequence[Sequence[Fraction]],
    V: Sequence[Sequence[Fraction]],
    M: Sequence[Sequence[Fraction]],
) -> int:
    """Validate P = V M with V (q x k) and M (k x q) both row-stochastic."""
    q = validate_stochastic_matrix(P)
    if not V or not M:
        raise ValueError("empty factor")
    if len(V) != q:
        raise ValueError("V must have q rows")
    k = len(V[0])
    if k == 0 or len(M) != k or any(len(row) != q for row in M):
        raise ValueError("factor dimensions inconsistent")
    for i, row in enumerate(V):
        if len(row) != k:
            raise ValueError(f"V row {i} has wrong length")
        validate_distribution(row, f"V[{i}]")
    for s, row in enumerate(M):
        validate_distribution(row, f"M[{s}]")
    if matrix_multiply(V, M) != [list(row) for row in P]:
        raise ValueError("V*M != P")
    return k


def reset_hmm_from_factorization(
    name: str,
    P: Sequence[Sequence[Fraction]],
    pi: Sequence[Fraction],
    V: Sequence[Sequence[Fraction]],
    M: Sequence[Sequence[Fraction]],
) -> EdgeHMM:
    """Build the k-hidden-state reset HMM induced by P = V M."""
    k = validate_stochastic_factorization(P, V, M)
    q = len(P)
    validate_distribution(pi, "pi")
    if len(pi) != q:
        raise ValueError("pi/P size mismatch")
    symbols = tuple(range(q))
    mu = row_vector_matrix(pi, V)
    validate_distribution(mu, f"{name}.initial")
    if len(mu) != k:
        raise ValueError("hidden initial has wrong length")
    return reset_edge_hmm(
        name=name,
        symbols=symbols,
        emission_rows=M,
        posteriors=V,
        initial=mu,
    )


def generator_lower_bound(
    P: Sequence[Sequence[Fraction]], pi: Sequence[Fraction]
) -> dict:
    q = validate_stochastic_matrix(P)
    validate_distribution(pi, "pi")
    if len(pi) != q:
        raise ValueError("pi/P size mismatch")
    J = pair_joint_matrix(P, pi)
    return {
        "pair_matrix_rank": rank(J),
        "transition_matrix_rank": rank(P),
        "lower_bound_states": rank(J),
    }


def min_generator_bounds(
    P: Sequence[Sequence[Fraction]],
    pi: Sequence[Fraction],
    factorization: tuple[Sequence[Sequence[Fraction]], Sequence[Sequence[Fraction]]]
    | None = None,
) -> dict:
    """Exact rank lower bound and stochastic-factorization upper bound."""
    q = validate_stochastic_matrix(P)
    lb = generator_lower_bound(P, pi)
    upper = q
    factorization_inner = None
    if factorization is not None:
        V, M = factorization
        factorization_inner = validate_stochastic_factorization(P, V, M)
        upper = min(upper, factorization_inner)
    return {
        "lower_bound_states": lb["lower_bound_states"],
        "pair_matrix_rank": lb["pair_matrix_rank"],
        "transition_matrix_rank": lb["transition_matrix_rank"],
        "factorization_inner_dim": factorization_inner,
        "upper_bound_states": upper,
        "exact_min_states": lb["lower_bound_states"]
        if lb["lower_bound_states"] == upper
        else None,
    }
