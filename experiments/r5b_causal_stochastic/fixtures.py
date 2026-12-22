"""Exact rational fixtures for Round 5B lane 6.

All probabilities are `Fraction` constants.  The three fixture families are:

1. `reset_hmm`: a 2-hidden-state edge-emitting HMM with rational kernels that
   generates a stationary 3-symbol process with 3 recurrent causal states and
   strictly smaller internal state entropy than statistical complexity.
2. `trace_bisim_chain`: a 5-state labelled Markov chain with two states (2 and
   3) that are trace-law equivalent for all finite words but not
   probabilistically bisimilar; merging them gives a 4-state trace-equivalent
   chain.
3. `controlled_input_chain`: a 3-state input-driven chain with labels
   (A, A, C) whose strong/weak lumpability minimizers depend on the i.i.d.
   input law and the initial-law context.
"""

from __future__ import annotations

from dataclasses import replace
from fractions import Fraction as F

from .hmm import EdgeHMM
from .markov import InputDrivenChain, LabelledMarkovChain

# ---------------------------------------------------------------------------
# 1. Reset HMM: 2 hidden states, 3 symbols, 3 recurrent causal states
# ---------------------------------------------------------------------------

RESET_SYMBOLS = ("A", "B", "C")
# Symbol emission distributions from hidden states 0 and 1.
RESET_M0 = (F(1, 20), F(9, 10), F(1, 20))
RESET_M1 = (F(1, 20), F(17, 20), F(1, 10))
# Rank-1 reset posteriors over next hidden state (state 0 probability):
# A resets to hidden state 1, B to (1/2,1/2), C to hidden state 0.
RESET_POSTERIORS = (
    (F(0), F(1)),
    (F(1, 2), F(1, 2)),
    (F(1), F(0)),
)


def _reset_kernels() -> dict:
    kernels = {}
    for oi, o in enumerate(RESET_SYMBOLS):
        K = []
        for s, e in enumerate((RESET_M0, RESET_M1)):
            K.append(tuple(e[oi] * RESET_POSTERIORS[oi][sp] for sp in range(2)))
        kernels[o] = tuple(K)
    return kernels


def reset_hmm() -> EdgeHMM:
    return EdgeHMM(
        name="reset_hmm_2hidden_3causal",
        n_states=2,
        symbols=RESET_SYMBOLS,
        kernels=_reset_kernels(),
        initial=(F(21, 41), F(20, 41)),
    )


RESET_HIDDEN_STATIONARY = (F(21, 41), F(20, 41))
RESET_CAUSAL_MASSES = (F(1, 20), F(359, 410), F(61, 820))
# Transition matrix on the three causal states ordered by belief
# (0,1), (1/2,1/2), (1,0); rows give next symbol probabilities A, B, C.
RESET_EPSILON_Q = (
    (F(1, 20), F(17, 20), F(1, 10)),
    (F(1, 20), F(7, 8), F(3, 40)),
    (F(1, 20), F(9, 10), F(1, 20)),
)


def reset_epsilon_hmm() -> EdgeHMM:
    """3-state unifilar epsilon-machine from the explicit rational constants."""
    kernels = {}
    for oi, o in enumerate(RESET_SYMBOLS):
        K = [[F(0)] * 3 for _ in range(3)]
        for c in range(3):
            K[c][oi] = RESET_EPSILON_Q[c][oi]
        kernels[o] = tuple(tuple(row) for row in K)
    return EdgeHMM(
        name="reset_epsilon_3state",
        n_states=3,
        symbols=RESET_SYMBOLS,
        kernels=kernels,
        initial=RESET_CAUSAL_MASSES,
    )


# ---------------------------------------------------------------------------
# 2. Trace-equivalent but not bisimilar labelled Markov chain (5 states)
# ---------------------------------------------------------------------------

TRACE_LABELS = (0, 0, 1, 1, 0)


def trace_bisim_chain() -> LabelledMarkovChain:
    P = (
        (F(3, 4), F(0), F(1, 4), F(0), F(0)),
        (F(1, 4), F(1, 4), F(0), F(1, 2), F(0)),
        (F(1, 4), F(0), F(0), F(1, 2), F(1, 4)),
        (F(0), F(1, 2), F(1, 4), F(1, 4), F(0)),
        (F(0), F(0), F(1, 2), F(1, 4), F(1, 4)),
    )
    return LabelledMarkovChain(
        name="trace_eq_not_bisim_5state",
        labels=TRACE_LABELS,
        P=P,
        initial=(F(1, 5),) * 5,
    )


TRACE_MERGED_MAP = {0: 0, 1: 1, 2: 2, 3: 2, 4: 3}
TRACE_MERGED_LABELS = (0, 0, 1, 0)


def trace_bisim_merged_chain() -> LabelledMarkovChain:
    """Merge trace-equivalent states 2 and 3 into new state 2 (4 states)."""
    P = (
        (F(3, 4), F(0), F(1, 4), F(0)),
        (F(1, 4), F(1, 4), F(1, 2), F(0)),
        (F(1, 4), F(0), F(1, 2), F(1, 4)),
        (F(0), F(0), F(3, 4), F(1, 4)),
    )
    # Pushforward of the uniform 1/5 law on the 5-state chain.
    initial = (F(1, 5), F(1, 5), F(2, 5), F(1, 5))
    return LabelledMarkovChain(
        name="trace_eq_merged_4state",
        labels=TRACE_MERGED_LABELS,
        P=P,
        initial=initial,
    )


# ---------------------------------------------------------------------------
# 3. Controlled input-driven chain: distributional context / lumpability
# ---------------------------------------------------------------------------

CONTROLLED_INPUTS = (0, 1)
CONTROLLED_LABELS = ("A", "A", "C")
CONTROLLED_P0 = (
    (F(1, 4), F(1, 4), F(1, 2)),
    (F(1, 2), F(1, 2), F(0)),
    (F(1, 2), F(1, 2), F(0)),
)
CONTROLLED_P1 = (
    (F(1, 2), F(1, 2), F(0)),
    (F(1, 4), F(1, 4), F(1, 2)),
    (F(1, 2), F(1, 2), F(0)),
)
CONTROLLED_INIT_STATIONARY = (F(2, 5), F(2, 5), F(1, 5))
CONTROLLED_INIT_SYM = (F(1, 2), F(1, 2), F(0))
CONTROLLED_INIT_DELTA0 = (F(1), F(0), F(0))
CONTROLLED_INIT_UNIFORM = (F(1, 3), F(1, 3), F(1, 3))
CONTROLLED_PARTITION = ((0, 1), (2,))
CONTROLLED_PARTITION_Q = (
    (F(3, 4), F(1, 4)),
    (F(1), F(0)),
)


def controlled_input_chain() -> InputDrivenChain:
    return InputDrivenChain(
        name="controlled_3state_AAC",
        inputs=CONTROLLED_INPUTS,
        labels=CONTROLLED_LABELS,
        kernels={0: CONTROLLED_P0, 1: CONTROLLED_P1},
        initial=CONTROLLED_INIT_STATIONARY,
    )


def controlled_effective_chain(
    p: Fraction, initial: tuple[Fraction, ...] | None = None
) -> LabelledMarkovChain:
    """Effective labelled chain for i.i.d. input law P(input=1)=p."""
    if p < 0 or p > 1:
        raise ValueError("p must be in [0,1]")
    q = F(1) - p
    P = tuple(
        tuple(q * CONTROLLED_P0[i][j] + p * CONTROLLED_P1[i][j] for j in range(3))
        for i in range(3)
    )
    base = LabelledMarkovChain(
        name=f"controlled_effective_p={p}",
        labels=CONTROLLED_LABELS,
        P=P,
        initial=CONTROLLED_INIT_STATIONARY,
    )
    if initial is not None:
        base = replace(base, initial=tuple(initial))
    return base
