"""Exact rational family: a 2-hidden-state reset HMM with q causal states.

For every integer q >= 2 the family has:

* hidden states {0, 1}, output symbols {0, ..., q-1};
* state-0 emission  m_0(o) = 2(o+1) / (q(q+1));
* state-1 emission  m_1(o) = 2(q-o) / (q(q+1));
* reset posterior  v_o = ((o+1)/(q+1), (q-o)/(q+1)) after emitting o;
* edge kernels    K[o][s][s'] = m_s(o) * v_o(s');
* initial law     mu = (1/2, 1/2).

The stationary output process is the first-order Markov chain with transition
P = V M and uniform stationary law pi.  The reset HMM has rank-2 kernels and
is an exact generator for all finite words.
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from typing import Hashable, Sequence

from .exact import matrix_multiply, validate_distribution, validate_stochastic_matrix
from .hmm import EdgeHMM, validate_hmm


def reset_edge_hmm(
    name: str,
    symbols: Sequence[Hashable],
    emission_rows: Sequence[Sequence[Fraction]],
    posteriors: Sequence[Sequence[Fraction]],
    initial: Sequence[Fraction],
) -> EdgeHMM:
    """Build a reset edge-HMM from emission rows m_s(o) and posteriors v_o."""
    q = len(symbols)
    k = len(emission_rows)
    if len(posteriors) != q:
        raise ValueError("posteriors must be indexed by symbols")
    if any(len(row) != q for row in emission_rows):
        raise ValueError("emission rows must have one entry per symbol")
    if any(len(row) != k for row in posteriors):
        raise ValueError("posteriors must have one entry per hidden state")
    validate_distribution(initial, f"{name}.initial")
    if len(initial) != k:
        raise ValueError("initial law has wrong length")
    kernels: dict[Hashable, tuple[tuple[Fraction, ...], ...]] = {}
    for oi, o in enumerate(symbols):
        K = []
        for s in range(k):
            K.append(tuple(emission_rows[s][oi] * posteriors[oi][sp] for sp in range(k)))
        kernels[o] = tuple(K)
    hmm = EdgeHMM(
        name=name,
        n_states=k,
        symbols=tuple(symbols),
        kernels=kernels,
        initial=tuple(initial),
    )
    validate_hmm(hmm)
    return hmm


def observed_markov_edge_hmm(
    name: str,
    P: Sequence[Sequence[Fraction]],
    initial: Sequence[Fraction],
    symbols: Sequence[Hashable] | None = None,
) -> EdgeHMM:
    """Edge-HMM whose hidden state is the observed symbol (q-state generator)."""
    q = validate_stochastic_matrix(P)
    validate_distribution(initial, f"{name}.initial")
    if len(initial) != q:
        raise ValueError("initial law length mismatch")
    if symbols is None:
        symbols = tuple(range(q))
    else:
        symbols = tuple(symbols)
        if len(symbols) != q or len(set(symbols)) != q:
            raise ValueError("symbols must be distinct and have length q")
    kernels: dict[Hashable, tuple[tuple[Fraction, ...], ...]] = {}
    for oi, o in enumerate(symbols):
        K = [
            tuple(P[s][sp] if s == oi else Fraction(0) for sp in range(q))
            for s in range(q)
        ]
        kernels[o] = tuple(K)
    hmm = EdgeHMM(
        name=name,
        n_states=q,
        symbols=symbols,
        kernels=kernels,
        initial=tuple(initial),
    )
    validate_hmm(hmm)
    return hmm


def expected_uniform_reset_P(q: int) -> list[list[Fraction]]:
    """Closed-form transition matrix P = V M used as an exact cross-check."""
    if q < 2:
        raise ValueError("q must be >= 2")
    return [
        [
            Fraction(
                2 * ((o + 1) * (op + 1) + (q - o) * (q - op)),
                q * (q + 1) * (q + 1),
            )
            for op in range(q)
        ]
        for o in range(q)
    ]


@dataclass(frozen=True)
class UniformResetFamily:
    q: int
    symbols: tuple[int, ...]
    m0: tuple[Fraction, ...]
    m1: tuple[Fraction, ...]
    posteriors: tuple[tuple[Fraction, Fraction], ...]
    V: tuple[tuple[Fraction, ...], ...]
    M: tuple[tuple[Fraction, ...], ...]
    P: tuple[tuple[Fraction, ...], ...]
    stationary: tuple[Fraction, ...]
    reset_hmm: EdgeHMM
    observed_chain_hmm: EdgeHMM


def uniform_reset_family(q: int) -> UniformResetFamily:
    if not isinstance(q, int) or q < 2:
        raise ValueError("q must be an integer >= 2")
    symbols = tuple(range(q))
    m0 = tuple(Fraction(2 * (o + 1), q * (q + 1)) for o in range(q))
    m1 = tuple(Fraction(2 * (q - o), q * (q + 1)) for o in range(q))
    posteriors = tuple(
        (Fraction(o + 1, q + 1), Fraction(q - o, q + 1)) for o in range(q)
    )
    V = posteriors
    M = (m0, m1)
    P = tuple(tuple(row) for row in expected_uniform_reset_P(q))
    # Cross-check the closed form against P = V M.
    if tuple(tuple(row) for row in matrix_multiply(V, M)) != P:
        raise AssertionError("closed-form P disagrees with V*M")
    stationary = tuple(Fraction(1, q) for _ in range(q))
    reset_hmm = reset_edge_hmm(
        name=f"uniform_reset_q{q}_2hidden",
        symbols=symbols,
        emission_rows=M,
        posteriors=V,
        initial=(Fraction(1, 2), Fraction(1, 2)),
    )
    observed_hmm = observed_markov_edge_hmm(
        name=f"observed_markov_q{q}",
        P=P,
        initial=stationary,
    )
    return UniformResetFamily(
        q=q,
        symbols=symbols,
        m0=m0,
        m1=m1,
        posteriors=posteriors,
        V=V,
        M=M,
        P=P,
        stationary=stationary,
        reset_hmm=reset_hmm,
        observed_chain_hmm=observed_hmm,
    )


def round5b_reset_data() -> dict:
    """Exact constants of the Round-5B lane-6 2-hidden/3-causal witness.

    Imported lazily from the integrated Round-5B package so the lane rechecks
    the original witness without duplicating or mutating its source.
    """
    from experiments.r5b_causal_stochastic import fixtures as r5b_fx

    symbols = tuple(r5b_fx.RESET_SYMBOLS)
    m0 = tuple(r5b_fx.RESET_M0)
    m1 = tuple(r5b_fx.RESET_M1)
    posteriors = tuple(tuple(row) for row in r5b_fx.RESET_POSTERIORS)
    V = posteriors
    M = (m0, m1)
    P = tuple(tuple(row) for row in matrix_multiply(V, M))
    reset = reset_edge_hmm(
        name="round5b_reset_2hidden_3causal_rechecked",
        symbols=symbols,
        emission_rows=M,
        posteriors=V,
        initial=tuple(r5b_fx.RESET_HIDDEN_STATIONARY),
    )
    observed = observed_markov_edge_hmm(
        name="round5b_observed_markov_3state",
        P=P,
        initial=tuple(r5b_fx.RESET_CAUSAL_MASSES),
        symbols=symbols,
    )
    return {
        "symbols": symbols,
        "m0": m0,
        "m1": m1,
        "posteriors": posteriors,
        "V": V,
        "M": M,
        "P": P,
        "stationary": tuple(r5b_fx.RESET_CAUSAL_MASSES),
        "hidden_stationary": tuple(r5b_fx.RESET_HIDDEN_STATIONARY),
        "reset_hmm": reset,
        "observed_chain_hmm": observed,
    }
