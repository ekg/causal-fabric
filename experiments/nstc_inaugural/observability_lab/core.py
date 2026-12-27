"""Exact finite causal/observational universes for the inaugural NSTC lab.

A universe is a *finite extensional poset* with a binary record at each event.
The order is the only causal/temporal structure.  In particular, event indices
are storage conveniences, not a clock, a lattice, or an observer-visible label.

All structure recovery in this module is exact.  Canonical forms are obtained
by exhaustive permutation, all observations are canonical multisets, and all
reported accuracies are rational numbers.  The production enumeration is
intentionally capped at five events; a deadline guard aborts rather than
returning a partial catalogue.
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache
from itertools import combinations, permutations, product
import json
import time
from typing import Hashable, Iterable, Mapping, Sequence

MAX_EVENTS = 5
DEFAULT_TIMEOUT_SECONDS = 120


class EnumerationTimeout(RuntimeError):
    """Raised when exhaustive generation would exceed its declared guard."""


@dataclass(frozen=True, order=True)
class Universe:
    """A finite labeled poset.

    ``order[i][j]`` means i <= j (reflexive).  ``labels[i]`` is the local
    binary record at event i.  Neither field includes a time coordinate.
    """

    order: tuple[tuple[bool, ...], ...]
    labels: tuple[int, ...]

    def __post_init__(self) -> None:
        n = len(self.labels)
        if len(self.order) != n or any(len(row) != n for row in self.order):
            raise ValueError("order must be an n by n matrix")
        if any(label not in (0, 1) for label in self.labels):
            raise ValueError("local records are binary")
        if not is_poset(self.order):
            raise ValueError("order is not reflexive, antisymmetric, transitive")

    @property
    def n(self) -> int:
        return len(self.labels)


@dataclass(frozen=True)
class Observation:
    """An anonymous observation with an explicit access scheme."""

    scheme: str
    n: int
    payload: Hashable

    def to_json(self) -> dict:
        return {
            "scheme": self.scheme,
            "n": self.n,
            "payload": thaw(self.payload),
        }


# Internal canonical keys are (matrix, labels, root-positions).  Tokens are
# injective compact strings, not hashes: equal tokens therefore mean exactly
# equal canonical structures (no collision assumption).
CanonicalKey = tuple[
    tuple[tuple[bool, ...], ...], tuple[int, ...], tuple[int, ...]
]


def is_poset(order: Sequence[Sequence[bool]]) -> bool:
    n = len(order)
    if any(len(row) != n for row in order):
        return False
    for i in range(n):
        if not order[i][i]:
            return False
        for j in range(n):
            if i != j and order[i][j] and order[j][i]:
                return False
            if order[i][j]:
                for k in range(n):
                    if order[j][k] and not order[i][k]:
                        return False
    return True


def transitive_closure(n: int, strict_edges: Iterable[tuple[int, int]]) -> tuple[tuple[bool, ...], ...]:
    reach = [[i == j for j in range(n)] for i in range(n)]
    for i, j in strict_edges:
        if i == j:
            raise ValueError("a strict orientation cannot contain a loop")
        reach[i][j] = True
    for k in range(n):
        for i in range(n):
            if reach[i][k]:
                for j in range(n):
                    if reach[k][j]:
                        reach[i][j] = True
    return tuple(tuple(row) for row in reach)


def canonical_key(
    order: Sequence[Sequence[bool]],
    labels: Sequence[int],
    roots: Sequence[int] = (),
) -> CanonicalKey:
    """Return the exact isomorphism canonical form, including root positions.

    A permutation ``p`` maps new position i to old event p[i].  This pulls
    back order, records, and roots.  Exhausting all n! permutations makes the
    result independent of storage indices.
    """

    n = len(labels)
    if n > MAX_EVENTS:
        raise ValueError("production canonicalization is capped at five events")
    if len(order) != n or any(len(row) != n for row in order):
        raise ValueError("bad order dimensions")
    if any(root < 0 or root >= n for root in roots):
        raise ValueError("root outside event set")
    best: CanonicalKey | None = None
    for p in permutations(range(n)):
        inverse = [0] * n
        for new, old in enumerate(p):
            inverse[old] = new
        candidate: CanonicalKey = (
            tuple(tuple(bool(order[p[i]][p[j]]) for j in range(n)) for i in range(n)),
            tuple(int(labels[p[i]]) for i in range(n)),
            tuple(inverse[root] for root in roots),
        )
        if best is None or candidate < best:
            best = candidate
    assert best is not None  # n=0 has exactly one permutation
    return best


def key_token(key: CanonicalKey) -> str:
    """Injective serialization of a canonical key (not a digest)."""

    matrix, labels, roots = key
    n = len(labels)
    bits = "".join("1" if matrix[i][j] else "0" for i in range(n) for j in range(n))
    lab = "".join(str(x) for x in labels)
    root = ",".join(str(x) for x in roots)
    return f"{n}:{bits}:{lab}:{root}"


def token_key(token: str) -> CanonicalKey:
    """Decode :func:`key_token`; used by the independent checker as a format aid."""

    n_text, bits, labels, roots = token.split(":")
    n = int(n_text)
    if len(bits) != n * n or len(labels) != n:
        raise ValueError("bad canonical token dimensions")
    matrix = tuple(
        tuple(bits[i * n + j] == "1" for j in range(n)) for i in range(n)
    )
    lab = tuple(int(x) for x in labels)
    root = tuple() if roots == "" else tuple(int(x) for x in roots.split(","))
    return matrix, lab, root


def universe_from_key(key: CanonicalKey) -> Universe:
    matrix, labels, roots = key
    if roots:
        raise ValueError("a universe certificate cannot have roots")
    return Universe(matrix, labels)


def canonical_universe(universe: Universe) -> CanonicalKey:
    return canonical_key(universe.order, universe.labels)


def _raw_unlabeled_posets(n: int, deadline: float) -> set[tuple[tuple[bool, ...], ...]]:
    """Enumerate all labeled posets via three-way pair orientations, then quotient."""

    pairs = list(combinations(range(n), 2))
    found: set[tuple[tuple[bool, ...], ...]] = set()
    for code in range(3 ** len(pairs)):
        if time.monotonic() > deadline:
            raise EnumerationTimeout(f"unlabeled enumeration exceeded guard at n={n}")
        x = code
        strict: list[tuple[int, int]] = []
        for i, j in pairs:
            x, choice = divmod(x, 3)
            if choice == 1:
                strict.append((i, j))
            elif choice == 2:
                strict.append((j, i))
        order = transitive_closure(n, strict)
        if not is_poset(order):
            continue
        key = canonical_key(order, (0,) * n)
        found.add(key[0])
    return found


def enumerate_catalog(
    max_n: int = MAX_EVENTS,
    timeout_seconds: int = DEFAULT_TIMEOUT_SECONDS,
) -> tuple[Universe, ...]:
    """Exhaustively enumerate binary-recorded posets through ``max_n``.

    The quotient is by order-and-record-preserving isomorphism.  The expected
    counts for n=0..5 are (1, 2, 7, 32, 192, 1490), totaling 1724.  These are
    checks, not assumptions used to prune enumeration.
    """

    if max_n < 0 or max_n > MAX_EVENTS:
        raise ValueError("this laboratory is deliberately capped at n<=5")
    if timeout_seconds <= 0:
        raise ValueError("timeout guard must be positive")
    deadline = time.monotonic() + timeout_seconds
    universes: set[CanonicalKey] = set()
    for n in range(max_n + 1):
        unlabeled = _raw_unlabeled_posets(n, deadline)
        for matrix in unlabeled:
            for labels in product((0, 1), repeat=n):
                if time.monotonic() > deadline:
                    raise EnumerationTimeout(f"record enumeration exceeded guard at n={n}")
                universes.add(canonical_key(matrix, labels))
    return tuple(sorted(universe_from_key(key) for key in universes))


def assign_ids(universes: Sequence[Universe]) -> dict[Universe, str]:
    """Assign stable IDs after sorting by full canonical certificate."""

    ordered = sorted(universes, key=canonical_universe)
    counters: dict[int, int] = {}
    result: dict[Universe, str] = {}
    for universe in ordered:
        n = universe.n
        index = counters.get(n, 0)
        counters[n] = index + 1
        result[universe] = f"U{n}_{index:04d}"
    return result


def permute_universe(universe: Universe, p: Sequence[int]) -> Universe:
    """Return storage-relabeled copy: new i is old p[i]."""

    n = universe.n
    if sorted(p) != list(range(n)):
        raise ValueError("p must be a permutation")
    return Universe(
        tuple(tuple(universe.order[p[i]][p[j]]) for i in range(n)),
        tuple(universe.labels[p[i]] for i in range(n)),
    )


def principal_view(universe: Universe, event: int, future: bool = False) -> CanonicalKey:
    if future:
        members = [i for i in range(universe.n) if universe.order[event][i]]
    else:
        members = [i for i in range(universe.n) if universe.order[i][event]]
    position = {old: new for new, old in enumerate(members)}
    suborder = tuple(
        tuple(universe.order[i][j] for j in members) for i in members
    )
    labels = tuple(universe.labels[i] for i in members)
    return canonical_key(suborder, labels, (position[event],))


def interval_view(universe: Universe, lower: int, upper: int) -> CanonicalKey:
    if not universe.order[lower][upper]:
        raise ValueError("interval endpoints must be comparable")
    members = [
        i for i in range(universe.n)
        if universe.order[lower][i] and universe.order[i][upper]
    ]
    position = {old: new for new, old in enumerate(members)}
    suborder = tuple(
        tuple(universe.order[i][j] for j in members) for i in members
    )
    labels = tuple(universe.labels[i] for i in members)
    return canonical_key(
        suborder, labels, (position[lower], position[upper])
    )


def relation_count(universe: Universe) -> int:
    return sum(
        bool(universe.order[i][j])
        for i in range(universe.n) for j in range(universe.n) if i != j
    )


def cover_count(universe: Universe) -> int:
    n = universe.n
    count = 0
    for i in range(n):
        for j in range(n):
            if i == j or not universe.order[i][j]:
                continue
            if not any(
                universe.order[i][k] and universe.order[k][j]
                for k in range(n) if k != i and k != j
            ):
                count += 1
    return count


def height(universe: Universe) -> int:
    """Number of events in a longest chain (zero for the empty universe)."""

    n = universe.n
    best = 0
    for size in range(n + 1):
        for chain in combinations(range(n), size):
            if all(
                universe.order[i][j] or universe.order[j][i]
                for i, j in combinations(chain, 2)
            ):
                best = size
    return best


def width(universe: Universe) -> int:
    """Size of a largest antichain, exhaustively for n<=5."""

    n = universe.n
    best = 0
    for size in range(n + 1):
        for antichain in combinations(range(n), size):
            if all(
                not universe.order[i][j] and not universe.order[j][i]
                for i, j in combinations(antichain, 2)
            ):
                best = size
    return best


def component_count(universe: Universe) -> int:
    n = universe.n
    unseen = set(range(n))
    components = 0
    while unseen:
        components += 1
        stack = [unseen.pop()]
        while stack:
            i = stack.pop()
            adjacent = {
                j for j in unseen
                if universe.order[i][j] or universe.order[j][i]
            }
            unseen.difference_update(adjacent)
            stack.extend(sorted(adjacent))
    return components


def target_values(universe: Universe) -> dict[str, int | bool]:
    """Withheld structural and informational target properties."""

    return {
        "relation_count": relation_count(universe),
        "height": height(universe),
        "width": width(universe),
        "component_count": component_count(universe),
        "label_sum": sum(universe.labels),
        "is_chain": relation_count(universe) == universe.n * (universe.n - 1) // 2,
        "has_comparable_pair": relation_count(universe) > 0,
    }


TARGET_NAMES = (
    "relation_count",
    "height",
    "width",
    "component_count",
    "label_sum",
    "is_chain",
    "has_comparable_pair",
)

EXTRA_SCHEMES = (
    "future_census",
    "paired_past_future",
    "degree_census",
    "interval_census",
    "relation_count",
    "height",
    "width",
    "component_count",
    "label_sum",
)

BASE_SCHEME = "past_census"


@lru_cache(maxsize=None)
def observe(universe: Universe, scheme: str) -> Observation:
    """Produce only the information licensed by ``scheme``.

    Censuses are anonymous multisets.  The collection operation is an
    atemporal mathematical interface: it does not assert simultaneous reads,
    synchronized observers, event addresses, or a global clock.
    """

    n = universe.n
    if scheme == "past_census":
        payload: Hashable = tuple(sorted(
            key_token(principal_view(universe, event)) for event in range(n)
        ))
    elif scheme == "future_census":
        payload = tuple(sorted(
            key_token(principal_view(universe, event, future=True))
            for event in range(n)
        ))
    elif scheme == "paired_past_future":
        payload = tuple(sorted(
            (
                key_token(principal_view(universe, event)),
                key_token(principal_view(universe, event, future=True)),
            )
            for event in range(n)
        ))
    elif scheme == "degree_census":
        payload = tuple(sorted(
            (
                sum(universe.order[i][event] and i != event for i in range(n)),
                sum(universe.order[event][i] and i != event for i in range(n)),
                universe.labels[event],
            )
            for event in range(n)
        ))
    elif scheme == "interval_census":
        payload = tuple(sorted(
            key_token(interval_view(universe, i, j))
            for i in range(n) for j in range(n) if universe.order[i][j]
        ))
    elif scheme == "relation_count":
        payload = relation_count(universe)
    elif scheme == "hasse_cover_count":
        payload = cover_count(universe)
    elif scheme == "height":
        payload = height(universe)
    elif scheme == "width":
        payload = width(universe)
    elif scheme == "component_count":
        payload = component_count(universe)
    elif scheme == "label_sum":
        payload = sum(universe.labels)
    else:
        raise ValueError(f"unknown observation scheme: {scheme}")
    return Observation(scheme, n, payload)


def joint_observation(universe: Universe, schemes: Sequence[str]) -> tuple[Observation, ...]:
    return tuple(observe(universe, scheme) for scheme in schemes)


def observation_for_schemes(universe: Universe, schemes: Sequence[str]) -> Hashable:
    """Hashable joint access signature; scheme names remain explicit."""

    return tuple(
        (scheme, observe(universe, scheme).n, observe(universe, scheme).payload)
        for scheme in schemes
    )


def group_fibers(
    universes: Sequence[Universe],
    schemes: Sequence[str],
) -> dict[Hashable, tuple[Universe, ...]]:
    groups: dict[Hashable, list[Universe]] = {}
    for universe in universes:
        signature = observation_for_schemes(universe, schemes)
        groups.setdefault(signature, []).append(universe)
    return {key: tuple(sorted(value, key=canonical_universe)) for key, value in groups.items()}


def infer_equivalence_class(
    observation: Observation | tuple[Observation, ...],
    catalog: Sequence[Universe],
    schemes: Sequence[str] = (BASE_SCHEME,),
) -> tuple[Universe, ...]:
    """Exact inverse: all and only catalog universes with this observation."""

    if isinstance(observation, Observation):
        if tuple(schemes) != (observation.scheme,):
            raise ValueError("observation/scheme mismatch")
        wanted: Hashable = ((observation.scheme, observation.n, observation.payload),)
    else:
        if tuple(item.scheme for item in observation) != tuple(schemes):
            raise ValueError("joint observation/scheme mismatch")
        wanted = tuple(
            (item.scheme, item.n, item.payload) for item in observation
        )
    return tuple(
        universe for universe in catalog
        if observation_for_schemes(universe, schemes) == wanted
    )


def minimal_structure(candidates: Sequence[Universe]) -> tuple[Universe, ...]:
    """Minimum strict relations, then covers, then exact canonical order."""

    if not candidates:
        raise ValueError("empty candidate class")
    ranked = sorted(
        candidates,
        key=lambda u: (relation_count(u), cover_count(u), canonical_universe(u)),
    )
    best = (relation_count(ranked[0]), cover_count(ranked[0]))
    return tuple(
        u for u in ranked if (relation_count(u), cover_count(u)) == best
    )


def forced_minimal_representative(candidates: Sequence[Universe]) -> Universe:
    return minimal_structure(candidates)[0]


def fraction_json(value: Fraction) -> dict[str, int | str]:
    return {
        "numerator": value.numerator,
        "denominator": value.denominator,
        "exact": f"{value.numerator}/{value.denominator}",
    }


def thaw(value: Hashable):
    """Convert tuples to JSON arrays without losing exact integers/bools."""

    if isinstance(value, tuple):
        return [thaw(item) for item in value]
    if isinstance(value, list):
        return [thaw(item) for item in value]
    return value


def freeze(value) -> Hashable:
    if isinstance(value, list):
        return tuple(freeze(item) for item in value)
    return value


def observation_from_json(data: Mapping) -> Observation:
    return Observation(data["scheme"], int(data["n"]), freeze(data["payload"]))


def universe_to_json(universe: Universe, uid: str) -> dict:
    return {
        "uid": uid,
        "n": universe.n,
        "labels": list(universe.labels),
        "order": [
            [1 if universe.order[i][j] else 0 for j in range(universe.n)]
            for i in range(universe.n)
        ],
        "strict_relations": [
            [i, j] for i in range(universe.n) for j in range(universe.n)
            if i != j and universe.order[i][j]
        ],
        "canonical_token": key_token(canonical_universe(universe)),
    }


def universe_from_json(data: Mapping) -> Universe:
    return Universe(
        tuple(tuple(bool(x) for x in row) for row in data["order"]),
        tuple(int(x) for x in data["labels"]),
    )


def json_dumps(data) -> str:
    return json.dumps(data, indent=2, sort_keys=True, ensure_ascii=True) + "\n"