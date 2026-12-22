"""Exact finite labelled Markov chains, lumpability, and causal abstraction.

All transitions and initial laws are exact `Fraction` vectors/matrices.  The
notions implemented here are:

* strong lumpability of a label-respecting partition (Kemeny--Snell) and the
  coarsest strong lumping / probabilistic-bisimulation partition;
* weak lumpability under a declared initial law (exact rational span
  decision procedure);
* trace-law equivalence of states and of whole chains (exact finite observable
  span certificate);
* input-driven Markov chains with an environment i.i.d. input law, whose
  effective kernel is the exact mixture of the per-input kernels.

Terminology used in ``notes.md``:
- uniform causal abstraction for a label-respecting partition == strong
  lumpability;
- exact causal abstraction for a fixed initial law == weak lumpability for
  that initial law.
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from typing import Hashable, Iterable, Iterator, Mapping, Sequence

from .exact_rational import VectorBasis, validate_distribution

Partition = tuple[tuple[int, ...], ...]


# ---------------------------------------------------------------------------
# Partitions
# ---------------------------------------------------------------------------

def canonical_partition(blocks: Iterable[Iterable[int]]) -> Partition:
    cleaned = []
    for b in blocks:
        s = tuple(sorted(b))
        if not s:
            raise ValueError("empty block in partition")
        cleaned.append(s)
    cleaned.sort(key=lambda t: t[0])
    flat = [x for b in cleaned for x in b]
    if len(flat) != len(set(flat)):
        raise ValueError("partition blocks overlap")
    return tuple(cleaned)


def all_partitions(items: Sequence[int]) -> Iterator[tuple[tuple[int, ...], ...]]:
    """All set partitions of the distinct integer items in canonical form."""
    items = list(items)
    if len(set(items)) != len(items):
        raise ValueError("items must be distinct")

    def rec(rest: list[int]):
        if not rest:
            yield []
            return
        first = rest[0]
        for sub in rec(rest[1:]):
            for i in range(len(sub)):
                yield sub[:i] + [[first] + sub[i]] + sub[i + 1 :]
            yield [[first]] + sub

    raw = rec(items)
    seen = set()
    for p in raw:
        cp = canonical_partition(p)
        if cp not in seen:
            seen.add(cp)
            yield cp


def label_respecting_partitions(
    labels: Sequence[Hashable], states: Sequence[int] | None = None
) -> Iterator[Partition]:
    """All partitions of `states` whose blocks are label-homogeneous."""
    states = list(range(len(labels))) if states is None else list(states)
    groups: dict[Hashable, list[int]] = {}
    for s in states:
        groups.setdefault(labels[s], []).append(s)
    ordered_groups = list(groups.values())
    group_parts = [list(all_partitions(g)) for g in ordered_groups]

    def product(idx: int, acc: list[tuple[int, ...]]):
        if idx == len(group_parts):
            yield canonical_partition(acc)
            return
        for part in group_parts[idx]:
            yield from product(idx + 1, acc + list(part))

    seen = set()
    for p in product(0, []):
        if p not in seen:
            seen.add(p)
            yield p


# ---------------------------------------------------------------------------
# Labelled Markov chain
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class LabelledMarkovChain:
    """Finite labelled Markov chain with states 0..n-1 and exact rational P.

    `labels[s]` is the observable label of state s at each time step.
    """

    name: str
    labels: tuple[Hashable, ...]
    P: tuple[tuple[Fraction, ...], ...]
    initial: tuple[Fraction, ...]

    @property
    def n(self) -> int:
        return len(self.labels)


def validate_chain(chain: LabelledMarkovChain) -> None:
    n = chain.n
    if n == 0:
        raise ValueError(f"{chain.name}: no states")
    if len(chain.P) != n:
        raise ValueError(f"{chain.name}: transition matrix has wrong number of rows")
    for i, row in enumerate(chain.P):
        if len(row) != n:
            raise ValueError(f"{chain.name}: row {i} has length {len(row)}, expected {n}")
        for x in row:
            if not isinstance(x, Fraction) or x < 0:
                raise ValueError(f"{chain.name}: invalid transition entry {x!r}")
        if sum(row) != 1:
            raise ValueError(f"{chain.name}: row {i} sums to {sum(row)}")
    validate_distribution(chain.initial, f"{chain.name}.initial")
    if len(chain.initial) != n:
        raise ValueError(f"{chain.name}: initial vector length mismatch")


def chain_to_dict(chain: LabelledMarkovChain) -> dict:
    return {
        "name": chain.name,
        "n": chain.n,
        "labels": list(chain.labels),
        "P": [[str(x) for x in row] for row in chain.P],
        "initial": [str(x) for x in chain.initial],
    }


def reachable_states(P: Sequence[Sequence[Fraction]], initial: Sequence[Fraction]) -> list[int]:
    n = len(P)
    reach = {s for s in range(n) if initial[s] > 0}
    frontier = list(reach)
    while frontier:
        s = frontier.pop()
        for t in range(n):
            if P[s][t] > 0 and t not in reach:
                reach.add(t)
                frontier.append(t)
    return sorted(reach)


def restrict_chain(chain: LabelledMarkovChain, states: Sequence[int]) -> LabelledMarkovChain:
    """Restrict to a closed reachable subset of states, reindexing from 0."""
    states = list(states)
    index = {s: i for i, s in enumerate(states)}
    for s in states:
        for t in range(chain.n):
            if chain.P[s][t] > 0 and t not in index:
                raise ValueError("restricted states are not closed under positive transitions")
    new_P = tuple(
        tuple(chain.P[s][t] for t in states) for s in states
    )
    new_initial = tuple(chain.initial[s] for s in states)
    new_labels = tuple(chain.labels[s] for s in states)
    validate_distribution(new_initial, f"{chain.name}.restricted.initial")
    return LabelledMarkovChain(
        name=f"{chain.name}[restricted]",
        labels=new_labels,
        P=new_P,
        initial=new_initial,
    )


def is_label_respecting(chain: LabelledMarkovChain, partition: Partition) -> bool:
    if canonical_partition(partition) != partition:
        return False
    flat = [s for b in partition for s in b]
    if set(flat) != set(range(chain.n)):
        return False
    return all(len({chain.labels[s] for s in block}) == 1 for block in partition)


def block_index(partition: Partition) -> dict[int, int]:
    return {s: i for i, block in enumerate(partition) for s in block}


def block_label(chain: LabelledMarkovChain, block: tuple[int, ...]) -> Hashable:
    labels = {chain.labels[s] for s in block}
    if len(labels) != 1:
        raise ValueError("block is not label-homogeneous")
    return next(iter(labels))


# ---------------------------------------------------------------------------
# Strong lumpability and probabilistic bisimulation
# ---------------------------------------------------------------------------

def is_strongly_lumpable(chain: LabelledMarkovChain, partition: Partition) -> bool:
    """Label-respecting strong lumpability (Kemeny--Snell)."""
    validate_chain(chain)
    partition = canonical_partition(partition)
    if not is_label_respecting(chain, partition):
        return False
    for block in partition:
        for s in block:
            for t in block:
                for target in partition:
                    lhs = sum(chain.P[s][x] for x in target)
                    rhs = sum(chain.P[t][x] for x in target)
                    if lhs != rhs:
                        return False
    return True


def coarsest_strong_lumping(chain: LabelledMarkovChain) -> Partition:
    """Coarsest label-respecting strong lumping by exact partition refinement."""
    validate_chain(chain)
    # Initial blocks are label classes.
    label_groups: dict[Hashable, list[int]] = {}
    for s, lab in enumerate(chain.labels):
        label_groups.setdefault(lab, []).append(s)
    partition = canonical_partition(label_groups.values())
    while True:
        new_blocks: list[tuple[int, ...]] = []
        for block in partition:
            signatures: dict[tuple[Fraction, ...], list[int]] = {}
            for s in block:
                sig = tuple(sum(chain.P[s][x] for x in target) for target in partition)
                signatures.setdefault(sig, []).append(s)
            new_blocks.extend(tuple(v) for v in signatures.values())
        new_partition = canonical_partition(new_blocks)
        if new_partition == partition:
            return partition
        partition = new_partition


def is_probabilistic_bisimulation_partition(
    chain: LabelledMarkovChain, partition: Partition
) -> bool:
    """Partition-level probabilistic bisimulation (Larsen--Skou on labels)."""
    return is_strongly_lumpable(chain, partition)


def coarsest_probabilistic_bisimulation(chain: LabelledMarkovChain) -> Partition:
    """Coarsest probabilistic-bisimulation equivalence (with labels)."""
    return coarsest_strong_lumping(chain)


def strong_quotient(chain: LabelledMarkovChain, partition: Partition) -> LabelledMarkovChain:
    """Macro chain for a strongly lumpable label-respecting partition."""
    partition = canonical_partition(partition)
    if not is_strongly_lumpable(chain, partition):
        raise ValueError("partition is not label-respecting strongly lumpable")
    m = len(partition)
    Q = [[Fraction(0)] * m for _ in range(m)]
    for bi, block in enumerate(partition):
        s = block[0]
        for bj, target in enumerate(partition):
            Q[bi][bj] = sum(chain.P[s][x] for x in target)
    initial = tuple(sum(chain.initial[s] for s in block) for block in partition)
    labels = tuple(block_label(chain, block) for block in partition)
    macro = LabelledMarkovChain(
        name=f"{chain.name}|quotient",
        labels=labels,
        P=tuple(tuple(row) for row in Q),
        initial=initial,
    )
    validate_chain(macro)
    return macro


# ---------------------------------------------------------------------------
# Weak lumpability (exact initial-law-dependent abstraction)
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class LumpabilityResult:
    ok: bool
    macro_kernel: tuple[tuple[Fraction, ...], ...] | None
    span_dimensions: tuple[int, ...]
    reason: str = ""


def _image_restricted(
    vec: Sequence[Fraction], P: Sequence[Sequence[Fraction]], block: Sequence[int]
) -> list[Fraction]:
    n = len(vec)
    out = [Fraction(0)] * n
    for s in range(n):
        if vec[s] == 0:
            continue
        for t in block:
            if P[s][t] != 0:
                out[t] += vec[s] * P[s][t]
    return out


def weak_lumpability(
    chain: LabelledMarkovChain,
    partition: Partition,
    initial: Sequence[Fraction] | None = None,
) -> LumpabilityResult:
    """Exact decision of weak lumpability under a declared initial distribution.

    The block process Y_t = tau(X_t) is Markov with some stochastic kernel Q
    under `initial` iff for every reachable block history h ending in block b,
    the conditional next-block distribution equals Q(b, .).

    Unnormalized sub-distributions u_h = initial D_{b_0} P D_{b_1} ... P D_{b_t}
    span a rational subspace W_b for each block b.  The condition is the linear
    identity  sum_s u[s] P(s, B_l) = Q(b,l) * sum_s u[s]  for all u in W_b.
    The reachable spans are computed exactly by closure under u -> u P D_l.
    """
    validate_chain(chain)
    partition = canonical_partition(partition)
    if not is_label_respecting(chain, partition):
        return LumpabilityResult(False, None, (), "partition is not label-respecting")
    pi = tuple(chain.initial if initial is None else initial)
    validate_distribution(pi, f"{chain.name}.weak_lumpability.initial")
    reach = reachable_states(chain.P, pi)
    if reach != list(range(chain.n)):
        raise ValueError("weak_lumpability requires all states reachable from initial")
    n = chain.n
    m = len(partition)
    spans = [VectorBasis(n) for _ in range(m)]
    queue: list[tuple[int, list[Fraction]]] = []

    for bi, block in enumerate(partition):
        u = [Fraction(0)] * n
        for s in block:
            u[s] = pi[s]
        spans[bi].add(u)
        if any(x != 0 for x in u):
            queue.append((bi, u))

    while queue:
        bi, u = queue.pop()
        # Reduce to a canonical basis representative not required; use actual vector u.
        for li, block in enumerate(partition):
            v = _image_restricted(u, chain.P, block)
            if any(x != 0 for x in v):
                if spans[li].add(v):
                    queue.append((li, v))

    span_dims = tuple(len(sp) for sp in spans)
    if any(dim == 0 for dim in span_dims):
        return LumpabilityResult(False, None, span_dims, "an unreachable block remained empty")

    Q: list[list[Fraction]] = []
    for bi, block in enumerate(partition):
        basis = list(spans[bi])
        pivot = next((u for u in basis if sum(u) != 0), None)
        if pivot is None:
            return LumpabilityResult(False, None, span_dims, "zero-mass span only")
        mass = sum(pivot)
        row: list[Fraction] = []
        for target in partition:
            num = sum(pivot[s] * sum(chain.P[s][t] for t in target) for s in range(n))
            row.append(num / mass)
        for u in basis:
            mu = sum(u)
            for j, target in enumerate(partition):
                num = sum(u[s] * sum(chain.P[s][t] for t in target) for s in range(n))
                if num != row[j] * mu:
                    return LumpabilityResult(
                        False, None, span_dims, "conditional next-block probability depends on history"
                    )
        if any(x < 0 for x in row) or sum(row) != 1:
            return LumpabilityResult(
                False, None, span_dims, "solution row is not a probability distribution"
            )
        Q.append(row)
    return LumpabilityResult(True, tuple(tuple(r) for r in Q), span_dims, "ok")


def weak_quotient(
    chain: LabelledMarkovChain,
    partition: Partition,
    initial: Sequence[Fraction] | None = None,
) -> LabelledMarkovChain:
    """Macro chain of a weakly lumpable partition under the declared initial law."""
    partition = canonical_partition(partition)
    result = weak_lumpability(chain, partition, initial)
    if not result.ok or result.macro_kernel is None:
        raise ValueError(f"partition is not weakly lumpable: {result.reason}")
    pi = chain.initial if initial is None else initial
    macro_initial = tuple(sum(pi[s] for s in block) for block in partition)
    macro_labels = tuple(block_label(chain, block) for block in partition)
    macro = LabelledMarkovChain(
        name=f"{chain.name}|weak-quotient",
        labels=macro_labels,
        P=result.macro_kernel,
        initial=macro_initial,
    )
    validate_chain(macro)
    return macro


# Wrappers named after the causal-abstraction distinction.
def uniform_causal_abstraction(
    chain: LabelledMarkovChain, partition: Partition
) -> LumpabilityResult:
    """Uniform abstraction (all initial laws, one macro kernel) == strong lumping."""
    if is_strongly_lumpable(chain, partition):
        macro = strong_quotient(chain, partition)
        return LumpabilityResult(True, macro.P, tuple(1 for _ in canonical_partition(partition)), "strong")
    return LumpabilityResult(False, None, (), "not strongly lumpable")


def exact_causal_abstraction(
    chain: LabelledMarkovChain,
    partition: Partition,
    initial: Sequence[Fraction],
) -> LumpabilityResult:
    """Exact abstraction for one fixed initial law == weak lumpability."""
    return weak_lumpability(chain, partition, initial)


# ---------------------------------------------------------------------------
# Block-trajectory laws (exact finite horizon)
# ---------------------------------------------------------------------------

def block_trajectory_distribution(
    chain: LabelledMarkovChain,
    partition: Partition,
    horizon: int,
) -> dict[tuple[int, ...], Fraction]:
    """Exact law of block sequences (Y_0,...,Y_horizon), with Y_t=tau(X_t)."""
    partition = canonical_partition(partition)
    b_of = block_index(partition)
    n = chain.n
    # prefix -> unnormalized vector supported on the last block
    current: dict[tuple[int, ...], list[Fraction]] = {}
    for bi, block in enumerate(partition):
        vec = [Fraction(0)] * n
        for s in block:
            vec[s] = chain.initial[s]
        if sum(vec) > 0:
            current[(bi,)] = vec
    for _ in range(horizon):
        nxt: dict[tuple[int, ...], list[Fraction]] = {}
        for prefix, vec in current.items():
            for bi, block in enumerate(partition):
                w = _image_restricted(vec, chain.P, block)
                if sum(w) > 0:
                    nxt[prefix + (bi,)] = w
        current = nxt
    return {prefix: sum(vec) for prefix, vec in current.items()}


# ---------------------------------------------------------------------------
# Trace-law equivalence via finite observable spans
# ---------------------------------------------------------------------------

def trace_observable_basis(chain: LabelledMarkovChain) -> list[list[Fraction]]:
    """Basis of span{f_w}, f_empty=1, f_{l w}=D_l P f_w.

    For any initial distribution mu, the probability of label word w is mu . f_w.
    """
    validate_chain(chain)
    n = chain.n
    labels = sorted(set(chain.labels))
    basis = VectorBasis(n)
    queue: list[list[Fraction]] = []

    ones = [Fraction(1)] * n
    basis.add(ones)
    queue.append(basis.basis[0])

    while queue:
        v = queue.pop()
        for lab in labels:
            # D_lab P v
            w = [Fraction(0)] * n
            for s in range(n):
                if chain.labels[s] == lab:
                    w[s] = sum(chain.P[s][t] * v[t] for t in range(n))
            if basis.add(w):
                queue.append(basis.basis[-1])
    return basis.basis


def same_trace_law(chain: LabelledMarkovChain, s: int, t: int) -> bool:
    basis = trace_observable_basis(chain)
    return all(b[s] == b[t] for b in basis)


def trace_equivalence_classes(chain: LabelledMarkovChain) -> list[list[int]]:
    basis = trace_observable_basis(chain)
    groups: dict[tuple[Fraction, ...], list[int]] = {}
    for s in range(chain.n):
        sig = tuple(b[s] for b in basis)
        groups.setdefault(sig, []).append(s)
    return sorted(groups.values(), key=lambda g: g[0])


def labelled_chains_same_law_all_horizons(
    chain1: LabelledMarkovChain,
    mu1: Sequence[Fraction],
    chain2: LabelledMarkovChain,
    mu2: Sequence[Fraction],
) -> tuple[bool, int]:
    """Exact all-horizon trace-law equality certificate for two initial laws.

    Builds the disjoint union chain and checks that delta = (mu1, -mu2) is
    orthogonal to the entire finite observable span.  Returns (equal, span_dim).
    """
    n1, n2 = chain1.n, chain2.n
    n = n1 + n2
    P = [[Fraction(0)] * n for _ in range(n)]
    for i in range(n1):
        for j in range(n1):
            P[i][j] = chain1.P[i][j]
    for i in range(n2):
        for j in range(n2):
            P[n1 + i][n1 + j] = chain2.P[i][j]
    labels = tuple(chain1.labels) + tuple(chain2.labels)
    # Scale the two halves by 1/2 only so the combined object passes
    # distribution validation; the span is independent of the initial vector.
    combined = LabelledMarkovChain(
        name=f"{chain1.name}+{chain2.name}",
        labels=labels,
        P=tuple(tuple(row) for row in P),
        initial=tuple(Fraction(1, 2) * x for x in mu1)
        + tuple(Fraction(1, 2) * x for x in mu2),
    )
    basis = trace_observable_basis(combined)
    delta = [Fraction(x) for x in mu1] + [-Fraction(x) for x in mu2]
    equal = all(sum(delta[i] * b[i] for i in range(n)) == 0 for b in basis)
    return equal, len(basis)


# ---------------------------------------------------------------------------
# Input-driven chains and distributional environment laws
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class InputDrivenChain:
    """Finite labelled Markov chain with interface inputs a in `inputs`.

    For each input a, kernel P_a is an n x n row-stochastic exact rational
    matrix.  The observable output at each step is the state label.  An
    environment context is an i.i.d. input law (or a richer input process);
    `mix_iid_law` marginalizes the hidden input into the effective kernel.
    """

    name: str
    inputs: tuple[Hashable, ...]
    labels: tuple[Hashable, ...]
    kernels: Mapping[Hashable, tuple[tuple[Fraction, ...], ...]]
    initial: tuple[Fraction, ...]

    @property
    def n(self) -> int:
        return len(self.labels)


def validate_input_driven(chain: InputDrivenChain) -> None:
    n = chain.n
    if n == 0 or not chain.inputs:
        raise ValueError(f"{chain.name}: need states and inputs")
    if set(chain.kernels) != set(chain.inputs):
        raise ValueError(f"{chain.name}: kernels/inputs mismatch")
    for a in chain.inputs:
        P = chain.kernels[a]
        if len(P) != n or any(len(row) != n for row in P):
            raise ValueError(f"{chain.name}: kernel {a!r} has wrong shape")
        for row in P:
            if any((not isinstance(x, Fraction)) or x < 0 for x in row):
                raise ValueError(f"{chain.name}: invalid kernel entry for {a!r}")
            if sum(row) != 1:
                raise ValueError(f"{chain.name}: kernel {a!r} row does not sum to 1")
    validate_distribution(chain.initial, f"{chain.name}.initial")


def mix_iid_law(
    chain: InputDrivenChain, law: Mapping[Hashable, Fraction]
) -> LabelledMarkovChain:
    """Marginalize an i.i.d. input law into an effective labelled Markov chain."""
    validate_input_driven(chain)
    if set(law) != set(chain.inputs):
        raise ValueError("input law must assign a probability to every input")
    probs = [law[a] for a in chain.inputs]
    validate_distribution(probs, "input_law")
    n = chain.n
    P = [[Fraction(0)] * n for _ in range(n)]
    for a, pa in zip(chain.inputs, probs):
        if pa == 0:
            continue
        K = chain.kernels[a]
        for i in range(n):
            for j in range(n):
                P[i][j] += pa * K[i][j]
    return LabelledMarkovChain(
        name=f"{chain.name}|law",
        labels=chain.labels,
        P=tuple(tuple(row) for row in P),
        initial=chain.initial,
    )


# ---------------------------------------------------------------------------
# Exact minimizer enumeration over label-respecting partitions
# ---------------------------------------------------------------------------

def enumerate_lumpable_partitions(
    chain: LabelledMarkovChain,
    initial: Sequence[Fraction] | None = None,
    kind: str = "weak",
) -> list[dict]:
    """Enumerate all label-respecting partitions (restricted to reachable states).

    Returns records sorted by block count then partition, containing the
    macro kernel when the partition is lumpable.
    """
    pi = chain.initial if initial is None else tuple(initial)
    validate_distribution(pi, "initial")
    if kind == "strong":
        # A uniform abstraction must survive point-mass initial laws at every
        # state, so the full state set is used, not only states reachable from
        # one particular declared initial law.
        restricted = chain
        restricted_pi = None
    elif kind == "weak":
        reach = reachable_states(chain.P, pi)
        restricted = restrict_chain(chain, reach)
        restricted_pi = tuple(restricted.initial)
    else:
        raise ValueError("kind must be 'strong' or 'weak'")
    records: list[dict] = []
    for part in label_respecting_partitions(restricted.labels, list(range(restricted.n))):
        if kind == "strong":
            ok = is_strongly_lumpable(restricted, part)
            Q = None
            if ok:
                Q = strong_quotient(restricted, part).P
        else:
            res = weak_lumpability(restricted, part, restricted_pi)
            ok = res.ok
            Q = res.macro_kernel
        records.append(
            {
                "partition": part,
                "blocks": len(part),
                "ok": ok,
                "macro_kernel": Q,
            }
        )
    records.sort(key=lambda r: (r["blocks"], r["partition"]))
    return records


def minimizers(
    chain: LabelledMarkovChain,
    initial: Sequence[Fraction] | None = None,
    kind: str = "weak",
) -> dict:
    """Minimum block count and all minimizing label-respecting partitions."""
    records = enumerate_lumpable_partitions(chain, initial, kind)
    feasible = [r for r in records if r["ok"]]
    if not feasible:
        raise ValueError("no lumpable partition (unexpected: discrete always works)")
    min_blocks = min(r["blocks"] for r in feasible)
    best = [r for r in feasible if r["blocks"] == min_blocks]
    return {"min_blocks": min_blocks, "minimizers": best, "all": records}
