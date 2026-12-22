"""Exact edge-emitting HMMs, causal states, and statistical complexity.

Timing
------
`EdgeHMM` has hidden states X_t in 0..n-1.  At step t (t = 0, 1, ...), given
X_t = s, the model samples (O_t, X_{t+1}) jointly with exact rational
probability `kernels[o][s][s']`.  Thus

    P(O_0 = o_0, ..., O_{L-1} = o_{L-1}) = mu K[o_0] ... K[o_{L-1}] 1.

A belief b is a distribution over the current hidden state X_t before emitting
O_t.  Updating on symbol o gives b' proportional to b K[o] over X_{t+1}.

Causal states of a stationary process are equivalence classes of beliefs with
identical full future output distributions; equivalence for all finite words is
decided exactly with the finite observable span {K[o_0]...K[o_{k-1}] 1}.
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from typing import Hashable, Mapping, Sequence

from .exact_rational import (
    VectorBasis,
    validate_distribution,
    stationary_distribution,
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


def transition_matrix(hmm: EdgeHMM) -> tuple[tuple[Fraction, ...], ...]:
    validate_hmm(hmm)
    n = hmm.n_states
    return tuple(
        tuple(
            sum(hmm.kernels[o][s][sp] for o in hmm.symbols) for sp in range(n)
        )
        for s in range(n)
    )


def stationary_hidden_distribution(hmm: EdgeHMM) -> list[Fraction]:
    return stationary_distribution(transition_matrix(hmm))


def symbol_probabilities(hmm: EdgeHMM, belief: Sequence[Fraction]) -> dict[Hashable, Fraction]:
    validate_distribution(belief, "belief")
    out: dict[Hashable, Fraction] = {}
    for o in hmm.symbols:
        K = hmm.kernels[o]
        out[o] = sum(
            belief[s] * K[s][sp] for s in range(hmm.n_states) for sp in range(hmm.n_states)
        )
    return out


def belief_update(
    hmm: EdgeHMM, belief: Sequence[Fraction], symbol: Hashable
) -> Belief | None:
    validate_distribution(belief, "belief")
    K = hmm.kernels[symbol]
    n = hmm.n_states
    joint = [
        sum(belief[s] * K[s][sp] for s in range(n)) for sp in range(n)
    ]
    mass = sum(joint)
    if mass == 0:
        return None
    return tuple(x / mass for x in joint)


def unfiltered_prediction(
    hmm: EdgeHMM, belief: Sequence[Fraction], word: Sequence[Hashable]
) -> tuple[Fraction, list[Fraction]]:
    """Return (probability of word, unnormalized final state vector)."""
    n = hmm.n_states
    vec = [Fraction(x) for x in belief]
    for o in word:
        K = hmm.kernels[o]
        vec = [sum(vec[s] * K[s][sp] for s in range(n)) for sp in range(n)]
    return sum(vec), vec


def output_word_prob(
    hmm: EdgeHMM, word: Sequence[Hashable], initial: Sequence[Fraction] | None = None
) -> Fraction:
    validate_hmm(hmm)
    mu = hmm.initial if initial is None else initial
    prob, _ = unfiltered_prediction(hmm, mu, word)
    return prob


def output_word_distribution(
    hmm: EdgeHMM,
    length: int,
    initial: Sequence[Fraction] | None = None,
    include_zero: bool = False,
) -> dict[tuple[Hashable, ...], Fraction]:
    """Exact distribution over output words of exactly `length`."""
    validate_hmm(hmm)
    if length < 0:
        raise ValueError("length must be nonnegative")
    mu = tuple(hmm.initial if initial is None else initial)
    n = hmm.n_states
    current: dict[tuple[Hashable, ...], list[Fraction]] = {(): list(mu)}
    for _ in range(length):
        nxt: dict[tuple[Hashable, ...], list[Fraction]] = {}
        for word, vec in current.items():
            for o in hmm.symbols:
                K = hmm.kernels[o]
                new_vec = [sum(vec[s] * K[s][sp] for s in range(n)) for sp in range(n)]
                mass = sum(new_vec)
                if mass > 0 or include_zero:
                    nxt[word + (o,)] = new_vec
        current = nxt
    result = {word: sum(vec) for word, vec in current.items()}
    if not include_zero:
        result = {w: p for w, p in result.items() if p > 0}
    return result


def belief_after_prefix(
    hmm: EdgeHMM, prefix: Sequence[Hashable], initial: Sequence[Fraction] | None = None
) -> Belief:
    validate_hmm(hmm)
    belief = tuple(hmm.initial if initial is None else initial)
    validate_distribution(belief, "initial")
    for o in prefix:
        nxt = belief_update(hmm, belief, o)
        if nxt is None:
            raise ValueError(f"prefix {prefix!r} has zero probability")
        belief = nxt
    return belief


def conditional_symbol_distribution(
    hmm: EdgeHMM, prefix: Sequence[Hashable], initial: Sequence[Fraction] | None = None
) -> dict[Hashable, Fraction]:
    belief = belief_after_prefix(hmm, prefix, initial)
    return symbol_probabilities(hmm, belief)


# ---------------------------------------------------------------------------
# Future observable span and belief equivalence
# ---------------------------------------------------------------------------

def future_observable_basis(hmm: EdgeHMM) -> list[list[Fraction]]:
    """Basis of span{f_w}, f_empty=1, f_{o w}=K[o] f_w."""
    validate_hmm(hmm)
    n = hmm.n_states
    basis = VectorBasis(n)
    queue: list[list[Fraction]] = []
    ones = [Fraction(1)] * n
    basis.add(ones)
    queue.append(basis.basis[0])
    while queue:
        v = queue.pop()
        for o in hmm.symbols:
            K = hmm.kernels[o]
            w = [sum(K[i][j] * v[j] for j in range(n)) for i in range(n)]
            if basis.add(w):
                queue.append(basis.basis[-1])
    return basis.basis


def beliefs_future_equivalent(
    hmm: EdgeHMM, b1: Sequence[Fraction], b2: Sequence[Fraction], basis: list[list[Fraction]] | None = None
) -> bool:
    if basis is None:
        basis = future_observable_basis(hmm)
    return all(
        sum((b1[i] - b2[i]) * v[i] for i in range(hmm.n_states)) == 0
        for v in basis
    )


# ---------------------------------------------------------------------------
# Belief reachability and stationary belief chain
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
        for o in hmm.symbols:
            prob = symbol_probabilities(hmm, b)[o]
            if prob == 0:
                continue
            nb = belief_update(hmm, b, o)
            assert nb is not None
            if nb not in index:
                raise ValueError("belief list is not closed under updates")
            P[bi][index[nb]] += prob
    return tuple(tuple(row) for row in P)


def stationarity_on_beliefs(
    hmm: EdgeHMM, initial: Sequence[Fraction] | None = None
) -> tuple[list[Belief], list[Fraction]]:
    beliefs = reachable_beliefs(hmm, initial)
    P = belief_transition_matrix(hmm, beliefs)
    pi = stationary_distribution(P)
    return beliefs, pi


# ---------------------------------------------------------------------------
# Causal-state analysis and epsilon-machine extraction
# ---------------------------------------------------------------------------

def causal_states_analysis(
    hmm: EdgeHMM, initial: Sequence[Fraction] | None = None
) -> dict:
    """Exact causal-state count, stationary causal distribution, and C_mu data.

    Recurrent beliefs (positive stationary mass) are merged by equality of full
    future output distributions (exact observable span).  The resulting classes
    are the stationary causal states of the process.
    """
    validate_hmm(hmm)
    reachable = reachable_beliefs(hmm, initial)
    P_belief = belief_transition_matrix(hmm, reachable)
    pi_belief = stationary_distribution(P_belief)
    basis = future_observable_basis(hmm)

    recurrent = [b for b, p in zip(reachable, pi_belief) if p > 0]
    if not recurrent:
        raise ValueError("no recurrent beliefs")

    # Group recurrent beliefs by full future-law equivalence.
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

    # Map each recurrent belief to its class index.
    class_of = {}
    for ci, cls in enumerate(classes):
        for m in cls["members"]:
            class_of[m] = ci

    m = len(classes)
    # Build symbol-labelled transition kernels between causal states and verify
    # consistency across members of a class.
    kernels = {
        o: [[Fraction(0)] * m for _ in range(m)] for o in hmm.symbols
    }
    Q = [[Fraction(0)] * m for _ in range(m)]
    for ci, cls in enumerate(classes):
        rep = cls["representative"]
        probs = symbol_probabilities(hmm, rep)
        for o in hmm.symbols:
            p = probs[o]
            if p == 0:
                continue
            nb = belief_update(hmm, rep, o)
            assert nb is not None
            if nb not in class_of:
                raise ValueError("recurrent belief transitioned to a non-recurrent belief")
            cj = class_of[nb]
            kernels[o][ci][cj] += p
            Q[ci][cj] += p
        # Consistency: every member of the class must give the same symbol ->
        # next-class transition law (it follows from future-law equivalence).
        for member in cls["members"]:
            mprobs = symbol_probabilities(hmm, member)
            for o in hmm.symbols:
                if mprobs[o] != probs[o]:
                    raise ValueError("equivalent beliefs disagree on next-symbol probability")
                if mprobs[o] > 0:
                    mnb = belief_update(hmm, member, o)
                    assert mnb is not None
                    if class_of.get(mnb) != class_of[belief_update(hmm, rep, o)]:
                        raise ValueError("equivalent beliefs disagree on successor causal state")

    class_masses = tuple(cls["mass"] for cls in classes)
    epsilon_hmm = EdgeHMM(
        name=f"{hmm.name}|epsilon-machine",
        n_states=m,
        symbols=hmm.symbols,
        kernels={
            o: tuple(tuple(row) for row in kernels[o]) for o in hmm.symbols
        },
        initial=class_masses,
    )
    validate_hmm(epsilon_hmm)

    return {
        "reachable_beliefs": reachable,
        "stationary_belief_weights": pi_belief,
        "recurrent_belief_count": len(recurrent),
        "classes": classes,
        "causal_state_count": m,
        "class_masses": class_masses,
        "causal_transition_Q": tuple(tuple(row) for row in Q),
        "epsilon_hmm": epsilon_hmm,
        "observable_span_dim": len(basis),
    }


# ---------------------------------------------------------------------------
# Exact process equality for all horizons
# ---------------------------------------------------------------------------

def processes_equal_all_horizons(
    hmm1: EdgeHMM,
    initial1: Sequence[Fraction],
    hmm2: EdgeHMM,
    initial2: Sequence[Fraction],
) -> tuple[bool, int]:
    """Exact certificate that two HMMs give the same law on all finite words.

    Uses the disjoint-union observable span: delta = (mu1, -mu2) is orthogonal
    to every f_w = K[o_0]...K[o_{k-1}] 1.  Returns (equal, observable_span_dim).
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
    # The observable span does not depend on the initial vector; scale the two
    # halves by 1/2 only so the combined object passes distribution validation.
    combined = EdgeHMM(
        name=f"{hmm1.name}+{hmm2.name}",
        n_states=n,
        symbols=hmm1.symbols,
        kernels=combined_kernels,
        initial=tuple(Fraction(1, 2) * x for x in initial1)
        + tuple(Fraction(1, 2) * x for x in initial2),
    )
    basis = future_observable_basis(combined)
    delta = [Fraction(x) for x in initial1] + [-Fraction(x) for x in initial2]
    equal = all(sum(delta[i] * v[i] for i in range(n)) == 0 for v in basis)
    return equal, len(basis)


# ---------------------------------------------------------------------------
# IID comparison helper
# ---------------------------------------------------------------------------

def iid_violation(
    hmm: EdgeHMM, initial: Sequence[Fraction] | None = None, max_length: int = 3
) -> dict | None:
    """Return an exact word/length-1 witness that the output process is not iid.

    Checks P(word) == prod_t P(symbol_t) for all words of lengths 1..max_length.
    Returns None if no violation is found (not a proof of iid beyond max_length).
    """
    mu = hmm.initial if initial is None else initial
    symbol_marginals = {}
    for o in hmm.symbols:
        symbol_marginals[o] = output_word_prob(hmm, (o,), mu)
    for length in range(2, max_length + 1):
        dist = output_word_distribution(hmm, length, mu, include_zero=True)
        for word, prob in dist.items():
            product = Fraction(1)
            for o in word:
                product *= symbol_marginals[o]
            if prob != product:
                return {
                    "length": length,
                    "word": word,
                    "probability": prob,
                    "iid_product": product,
                    "marginals": symbol_marginals,
                }
    return None
