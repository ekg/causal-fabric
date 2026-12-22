"""Exact finite edge-emitting HMMs, beliefs, causal states, and word laws.

Conventions match Round 5B lane 6 (`experiments/r5b_causal_stochastic/hmm.py`)
so the 2-vs-3 witness can be imported and rechecked without changing the model:

    P(O_0 = o_0, ..., O_{L-1} = o_{L-1}) = mu K[o_0] ... K[o_{L-1}] 1.

`EdgeHMM` has hidden states X_t in 0..n-1; conditioned on X_t=s, it samples
(O_t, X_{t+1}) jointly with exact rational probability `kernels[o][s][s']`.
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from typing import Hashable, Mapping, Sequence

from .exact import (
    VectorBasis,
    stationary_distribution,
    validate_distribution,
)

Belief = tuple[Fraction, ...]


@dataclass(frozen=True)
class EdgeHMM:
    name: str
    n_states: int
    symbols: tuple[Hashable, ...]
    kernels: Mapping[Hashable, tuple[tuple[Fraction, ...], ...]]
    initial: tuple[Fraction, ...]


def validate_hmm(hmm: EdgeHMM) -> None:
    n = hmm.n_states
    if n == 0 or not hmm.symbols:
        raise ValueError(f"{hmm.name}: need states and symbols")
    if set(hmm.kernels) != set(hmm.symbols):
        raise ValueError(f"{hmm.name}: kernels/symbols mismatch")
    if len(set(hmm.symbols)) != len(hmm.symbols):
        raise ValueError(f"{hmm.name}: duplicate symbols")
    validate_distribution(hmm.initial, f"{hmm.name}.initial")
    if len(hmm.initial) != n:
        raise ValueError(f"{hmm.name}: initial length mismatch")
    for o in hmm.symbols:
        K = hmm.kernels[o]
        if len(K) != n or any(len(row) != n for row in K):
            raise ValueError(f"{hmm.name}: kernel {o!r} shape mismatch")
        for row in K:
            for x in row:
                if not isinstance(x, Fraction) or x < 0:
                    raise ValueError(f"{hmm.name}: invalid kernel entry {x!r}")
    for s in range(n):
        total = sum(hmm.kernels[o][s][sp] for o in hmm.symbols for sp in range(n))
        if total != 1:
            raise ValueError(f"{hmm.name}: joint kernel row {s} sums to {total}")


def symbol_probabilities(
    hmm: EdgeHMM, belief: Sequence[Fraction]
) -> dict[Hashable, Fraction]:
    validate_distribution(belief, "belief")
    n = hmm.n_states
    out: dict[Hashable, Fraction] = {}
    for o in hmm.symbols:
        K = hmm.kernels[o]
        out[o] = sum(
            belief[s] * K[s][sp] for s in range(n) for sp in range(n)
        )
    return out


def belief_update(
    hmm: EdgeHMM, belief: Sequence[Fraction], symbol: Hashable
) -> Belief | None:
    validate_distribution(belief, "belief")
    K = hmm.kernels[symbol]
    n = hmm.n_states
    joint = [sum(belief[s] * K[s][sp] for s in range(n)) for sp in range(n)]
    mass = sum(joint)
    if mass == 0:
        return None
    return tuple(x / mass for x in joint)


def output_word_prob(
    hmm: EdgeHMM,
    word: Sequence[Hashable],
    initial: Sequence[Fraction] | None = None,
) -> Fraction:
    validate_hmm(hmm)
    mu = tuple(hmm.initial if initial is None else initial)
    validate_distribution(mu, "initial")
    vec = list(mu)
    n = hmm.n_states
    for o in word:
        K = hmm.kernels[o]
        vec = [sum(vec[s] * K[s][sp] for s in range(n)) for sp in range(n)]
    return sum(vec)


def output_word_distribution(
    hmm: EdgeHMM,
    length: int,
    initial: Sequence[Fraction] | None = None,
    include_zero: bool = False,
) -> dict[tuple[Hashable, ...], Fraction]:
    validate_hmm(hmm)
    if length < 0:
        raise ValueError("length must be nonnegative")
    mu = tuple(hmm.initial if initial is None else initial)
    validate_distribution(mu, "initial")
    n = hmm.n_states
    current: dict[tuple[Hashable, ...], list[Fraction]] = {(): list(mu)}
    for _ in range(length):
        nxt: dict[tuple[Hashable, ...], list[Fraction]] = {}
        for word, vec in current.items():
            for o in hmm.symbols:
                K = hmm.kernels[o]
                new_vec = [
                    sum(vec[s] * K[s][sp] for s in range(n)) for sp in range(n)
                ]
                mass = sum(new_vec)
                if mass > 0 or include_zero:
                    nxt[word + (o,)] = new_vec
        current = nxt
    result = {word: sum(vec) for word, vec in current.items()}
    if not include_zero:
        result = {w: p for w, p in result.items() if p > 0}
    return result


# ---------------------------------------------------------------------------
# Future observable span and belief equivalence
# ---------------------------------------------------------------------------

def future_observable_basis(hmm: EdgeHMM) -> list[list[Fraction]]:
    validate_hmm(hmm)
    n = hmm.n_states
    basis = VectorBasis(n)
    basis.add([Fraction(1)] * n)
    queue = [basis.basis[0]]
    while queue:
        v = queue.pop()
        for o in hmm.symbols:
            K = hmm.kernels[o]
            w = [sum(K[i][j] * v[j] for j in range(n)) for i in range(n)]
            if basis.add(w):
                queue.append(basis.basis[-1])
    return basis.basis


def beliefs_future_equivalent(
    hmm: EdgeHMM,
    b1: Sequence[Fraction],
    b2: Sequence[Fraction],
    basis: list[list[Fraction]] | None = None,
) -> bool:
    if basis is None:
        basis = future_observable_basis(hmm)
    return all(
        sum((b1[i] - b2[i]) * v[i] for i in range(hmm.n_states)) == 0
        for v in basis
    )


# ---------------------------------------------------------------------------
# Reachable beliefs, belief chain, causal-state summary
# ---------------------------------------------------------------------------

def reachable_beliefs(
    hmm: EdgeHMM,
    initial: Sequence[Fraction] | None = None,
    max_states: int = 200,
) -> list[Belief]:
    validate_hmm(hmm)
    start = tuple(Fraction(x) for x in (hmm.initial if initial is None else initial))
    validate_distribution(start, "initial")
    seen: dict[Belief, None] = {start: None}
    queue: list[Belief] = [start]
    while queue:
        b = queue.pop(0)
        for o in hmm.symbols:
            nb = belief_update(hmm, b, o)
            if nb is not None and nb not in seen:
                seen[nb] = None
                queue.append(nb)
                if len(seen) > max_states:
                    raise ValueError(
                        "reachable belief set did not close within max_states; "
                        "causal states may be infinite"
                    )
    return sorted(seen.keys())


def belief_transition_matrix(
    hmm: EdgeHMM, beliefs: Sequence[Belief]
) -> tuple[tuple[Fraction, ...], ...]:
    index = {b: i for i, b in enumerate(beliefs)}
    m = len(beliefs)
    P = [[Fraction(0)] * m for _ in range(m)]
    for bi, b in enumerate(beliefs):
        probs = symbol_probabilities(hmm, b)
        for o in hmm.symbols:
            prob = probs[o]
            if prob == 0:
                continue
            nb = belief_update(hmm, b, o)
            assert nb is not None
            if nb not in index:
                raise ValueError("belief list is not closed under updates")
            P[bi][index[nb]] += prob
    return tuple(tuple(row) for row in P)


def causal_state_analysis(
    hmm: EdgeHMM, initial: Sequence[Fraction] | None = None
) -> dict:
    """Recurrent belief classes by exact full-future-law equivalence."""
    validate_hmm(hmm)
    reachable = reachable_beliefs(hmm, initial)
    P_belief = belief_transition_matrix(hmm, reachable)
    pi_belief = stationary_distribution(P_belief)
    basis = future_observable_basis(hmm)
    recurrent = [b for b, p in zip(reachable, pi_belief) if p > 0]
    if not recurrent:
        raise ValueError("no recurrent beliefs")

    classes: list[dict] = []
    assigned: set[Belief] = set()
    for b in recurrent:
        if b in assigned:
            continue
        members = [b]
        assigned.add(b)
        for c in recurrent:
            if c in assigned:
                continue
            if beliefs_future_equivalent(hmm, b, c, basis):
                members.append(c)
                assigned.add(c)
        mass = sum(pi_belief[reachable.index(m)] for m in members)
        classes.append({"members": members, "representative": b, "mass": mass})
    classes.sort(key=lambda d: d["representative"])

    return {
        "reachable_beliefs": reachable,
        "stationary_belief_weights": tuple(pi_belief),
        "reachable_belief_count": len(reachable),
        "recurrent_belief_count": len(recurrent),
        "classes": classes,
        "causal_state_count": len(classes),
        "class_masses": tuple(cls["mass"] for cls in classes),
        "observable_span_dim": len(basis),
    }


# ---------------------------------------------------------------------------
# All-horizon process equality certificate
# ---------------------------------------------------------------------------

def processes_equal_all_horizons(
    hmm1: EdgeHMM,
    initial1: Sequence[Fraction],
    hmm2: EdgeHMM,
    initial2: Sequence[Fraction],
) -> tuple[bool, int]:
    """Exact certificate of equality of output laws for all finite words.

    Builds the disjoint-union block-diagonal kernels and checks that
    delta = (mu1, -mu2) is orthogonal to the finite observable span.  Returns
    (equal, span_dimension).
    """
    validate_hmm(hmm1)
    validate_hmm(hmm2)
    if set(hmm1.symbols) != set(hmm2.symbols):
        raise ValueError("HMMs must share an observation alphabet")
    n1, n2 = hmm1.n_states, hmm2.n_states
    n = n1 + n2
    combined_kernels: dict[Hashable, tuple[tuple[Fraction, ...], ...]] = {}
    for o in hmm1.symbols:
        K = [[Fraction(0)] * n for _ in range(n)]
        for i in range(n1):
            for j in range(n1):
                K[i][j] = hmm1.kernels[o][i][j]
        for i in range(n2):
            for j in range(n2):
                K[n1 + i][n1 + j] = hmm2.kernels[o][i][j]
        combined_kernels[o] = tuple(tuple(row) for row in K)
    combined_initial = tuple(
        Fraction(1, 2) * x for x in initial1
    ) + tuple(Fraction(1, 2) * x for x in initial2)
    combined = EdgeHMM(
        name=f"{hmm1.name}+{hmm2.name}",
        n_states=n,
        symbols=hmm1.symbols,
        kernels=combined_kernels,
        initial=combined_initial,
    )
    basis = future_observable_basis(combined)
    delta = [Fraction(x) for x in initial1] + [-Fraction(x) for x in initial2]
    equal = all(sum(delta[i] * v[i] for i in range(n)) == 0 for v in basis)
    return equal, len(basis)
