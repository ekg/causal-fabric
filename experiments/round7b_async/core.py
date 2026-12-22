"""Finite event structures, partial-order semantics, and synchronous wiring.

Model
-----
A finite labelled event structure is ``ES = (E, <, #, label)`` where

- ``<`` is a strict partial order on the finite event set ``E`` (causal order;
  ``i < j`` means event ``i`` causally precedes event ``j``);
- ``#`` is a symmetric conflict relation on ``E`` (reflexive pairs ``i # i``
  are allowed only in *generalized* structures produced by a contradictory
  synchronization; such an event can never occur in a configuration);
- ``label: E -> strings`` names port operations (``"!p"`` = send, ``"?p"`` =
  receive, ``"sync(p)"`` = internalized handshake, or any internal label).

Configurations are conflict-free downward-closed subsets of ``E``:
``X`` is a configuration iff (i) ``j in X`` and ``i < j`` implies ``i in X``
and (ii) no ``i, j in X`` satisfy ``i # j``.  Enabled events at ``X`` are
events ``e not in X`` such that ``X union {e}`` is a configuration.  Firing
enabled events produces executions; finite executions end in maximal
configurations.  No global clock or step index appears.

Wiring/synchronization
----------------------
Given a disjoint union of event structures and a *matching* ``M`` (a set of
disjoint pairs of events with complementary port labels ``"!p"`` / ``"?p"``)
the synchronized structure is the quotient identifying each matched pair.  A
matching may pair events in two different components (parallel composition) or
two events of one component (feedback).  Identification is well-defined as a
causal partial order iff the quotient dependence graph on equivalence classes
is acyclic.  The module also reports contradictory synchronizations (a class
containing conflicting events) and dead classes produced by hereditary
conflict closure.
"""

from __future__ import annotations

import functools
import itertools
from dataclasses import dataclass
from itertools import combinations, product
from typing import Hashable, Iterable, Iterator, Mapping, Sequence


# ---------------------------------------------------------------------------
# Strict partial orders and transitive closure
# ---------------------------------------------------------------------------

class CausalCycleError(ValueError):
    """Raised when a proposed causal order is not acyclic."""

    def __init__(self, witness: tuple[int, ...]):
        super().__init__(f"causal cycle: {witness}")
        self.witness = witness


def find_cycle(n: int, edges: Iterable[tuple[int, int]]) -> tuple[int, ...] | None:
    """Return a simple directed cycle as a tuple of vertices, or None."""
    adj: dict[int, list[int]] = {i: [] for i in range(n)}
    for a, b in edges:
        if a == b:
            return (a,)
        adj[a].append(b)
    color = [0] * n
    stack: list[int] = []
    pos: dict[int, int] = {}

    def dfs(u: int) -> tuple[int, ...] | None:
        color[u] = 1
        pos[u] = len(stack)
        stack.append(u)
        for v in adj[u]:
            if color[v] == 0:
                got = dfs(v)
                if got is not None:
                    return got
            elif color[v] == 1:
                return tuple(stack[pos[v]:] + [v])
        stack.pop()
        pos.pop(u)
        color[u] = 2
        return None

    for u in range(n):
        if color[u] == 0:
            got = dfs(u)
            if got is not None:
                return got
    return None


def transitive_closure(n: int, edges: Iterable[tuple[int, int]]) -> tuple[frozenset[tuple[int, int]], tuple[int, ...] | None]:
    """Transitive closure of a relation; returns (closure, cycle witness)."""
    base = set(edges)
    # Floyd-Warshall on n <= 8 in all uses of this module.
    reach = [[False] * n for _ in range(n)]
    for a, b in base:
        if a == b:
            return frozenset(), (a,)
        reach[a][b] = True
    for k in range(n):
        for i in range(n):
            if reach[i][k]:
                for j in range(n):
                    if reach[k][j]:
                        reach[i][j] = True
    for i in range(n):
        if reach[i][i]:
            # Reconstruct a cycle using the base graph (closure witness by DFS).
            witness = find_cycle(n, base)
            assert witness is not None
            return frozenset(), witness
    closed = frozenset((i, j) for i in range(n) for j in range(n) if reach[i][j])
    return closed, None


def compose_labels(labels: Sequence[str]) -> str:
    """Merge labels of events identified into one class."""
    uniq = sorted(set(labels))
    if len(uniq) == 1:
        return uniq[0]
    if len(uniq) == 2:
        a, b = uniq
        if (a.startswith("!") and b == "?" + a[1:]) or (
            b.startswith("!") and a == "?" + b[1:]
        ):
            port = a[1:]
            return f"sync({port})"
    return "&".join(uniq)


def complementary_labels(l1: str, l2: str) -> bool:
    """True iff l1 and l2 are complementary send/receive labels on one port."""
    return (
        len(l1) == len(l2)
        and l1[0] in "!?"
        and l2[0] in "!?"
        and l1[0] != l2[0]
        and l1[1:] == l2[1:]
    )


@dataclass(frozen=True)
class EventStructure:
    n: int
    lt: frozenset[tuple[int, int]]
    conflicts: frozenset[tuple[int, int]]
    labels: tuple[str, ...]

    def __post_init__(self) -> None:
        if self.n != len(self.labels):
            raise ValueError("event count and label count differ")
        for a, b in self.lt:
            if not (0 <= a < self.n and 0 <= b < self.n):
                raise ValueError("order endpoint out of range")
            if a == b:
                raise ValueError("strict order must be irreflexive")
        for a, b in self.conflicts:
            if not (0 <= a < self.n and 0 <= b < self.n):
                raise ValueError("conflict endpoint out of range")
            if (b, a) not in self.conflicts:
                raise ValueError("conflict relation must be symmetric")

    def leq(self, a: int, b: int) -> bool:
        return a == b or (a, b) in self.lt

    def with_labels(self, labels: Sequence[str]) -> "EventStructure":
        return EventStructure(self.n, self.lt, self.conflicts, tuple(labels))

    def heredity_closed_conflicts(self) -> frozenset[tuple[int, int]]:
        """Upward closure: a#b and a<=a' or b<=b' implies a'#b'."""
        conflicts = set(self.conflicts)
        changed = True
        while changed:
            changed = False
            for a, b in list(conflicts):
                ups_a = [a2 for a2 in range(self.n) if self.leq(a, a2)]
                ups_b = [b2 for b2 in range(self.n) if self.leq(b, b2)]
                for a2 in ups_a:
                    for b2 in ups_b:
                        if (a2, b2) not in conflicts:
                            conflicts.add((a2, b2))
                            conflicts.add((b2, a2))
                            changed = True
        return frozenset(conflicts)

    def is_hereditary(self) -> bool:
        return self.heredity_closed_conflicts() == self.conflicts

    def is_standard(self) -> bool:
        """Strict partial order, symmetric irreflexive hereditary conflicts."""
        if any(a == b for a, b in self.conflicts):
            return False
        return self.is_hereditary()


def make_es(
    n: int,
    order_edges: Iterable[tuple[int, int]] = (),
    conflict_pairs: Iterable[tuple[int, int]] = (),
    labels: Sequence[str] | None = None,
    *,
    inherit_conflicts: bool = True,
) -> EventStructure:
    """Build a finite event structure, validating acyclicity."""
    edges = set(order_edges)
    lt, witness = transitive_closure(n, edges)
    if witness is not None:
        raise CausalCycleError(witness)
    cons: set[tuple[int, int]] = set()
    for a, b in conflict_pairs:
        cons.add((a, b))
        cons.add((b, a))
    if labels is None:
        labels = tuple(f"e{i}" for i in range(n))
    if len(labels) != n:
        raise ValueError("labels length mismatch")
    es = EventStructure(n, lt, frozenset(cons), tuple(labels))
    if inherit_conflicts:
        es = EventStructure(n, lt, es.heredity_closed_conflicts(), tuple(labels))
    return es


# ---------------------------------------------------------------------------
# Configurations, enabledness, executions
# ---------------------------------------------------------------------------

def is_configuration(es: EventStructure, events: Iterable[int]) -> bool:
    X = frozenset(events)
    for j in X:
        if not (0 <= j < es.n):
            return False
        for i in range(es.n):
            if (i, j) in es.lt and i not in X:
                return False
    for a in X:
        for b in X:
            if (a, b) in es.conflicts:
                return False
    return True


def is_downset(es: EventStructure, X: frozenset[int]) -> bool:
    for j in X:
        for i in range(es.n):
            if (i, j) in es.lt and i not in X:
                return False
    return True


def all_configurations(es: EventStructure) -> frozenset[frozenset[int]]:
    """Exact enumeration of all conflict-free downsets by subset scan."""
    out = set()
    for mask in range(1 << es.n):
        X = frozenset(i for i in range(es.n) if (mask >> i) & 1)
        if is_configuration(es, X):
            out.add(X)
    return frozenset(out)


def enabled_events(es: EventStructure, X: frozenset[int]) -> tuple[int, ...]:
    return tuple(
        e
        for e in range(es.n)
        if e not in X and is_configuration(es, X | {e})
    )


def configs_by_firing(es: EventStructure) -> frozenset[frozenset[int]]:
    """Reachability closure from the empty configuration by firing enabled events."""
    start = frozenset()
    if not is_configuration(es, start):
        return frozenset()
    seen = {start}
    todo = [start]
    while todo:
        X = todo.pop()
        for e in enabled_events(es, X):
            Y = X | {e}
            if Y not in seen:
                seen.add(Y)
                todo.append(Y)
    return frozenset(seen)


def maximal_configurations(es: EventStructure, configs: frozenset[frozenset[int]] | None = None) -> tuple[frozenset[int], ...]:
    if configs is None:
        configs = all_configurations(es)
    return tuple(
        sorted(
            (X for X in configs if not enabled_events(es, X)),
            key=lambda X: (len(X), tuple(sorted(X))),
        )
    )


def linear_extensions(es: EventStructure, X: frozenset[int]) -> tuple[tuple[int, ...], ...]:
    """All event sequences that are linear extensions of the order on X.

    For a configuration X of a (possibly generalized) event structure, these
    are exactly the firing sequences whose final configuration is X.
    """
    elems = tuple(sorted(X))
    out: list[tuple[int, ...]] = []

    def rec(prefix: tuple[int, ...], remaining: frozenset[int]) -> None:
        if not remaining:
            out.append(prefix)
            return
        for e in sorted(remaining):
            if all(not ((j, e) in es.lt and j in remaining) for j in remaining):
                rec(prefix + (e,), remaining - {e})

    rec((), frozenset(elems))
    return tuple(out)


def firing_traces(es: EventStructure) -> dict[frozenset[int], set[tuple[int, ...]]]:
    """BFS over firing sequences, grouped by final configuration."""
    result: dict[frozenset[int], set[tuple[int, ...]]] = {}

    def rec(X: frozenset[int], seq: tuple[int, ...]) -> None:
        result.setdefault(X, set()).add(seq)
        for e in enabled_events(es, X):
            rec(X | {e}, seq + (e,))

    if is_configuration(es, frozenset()):
        rec(frozenset(), ())
    return result


def trace_language(
    es: EventStructure,
    *,
    maximal_only: bool = False,
) -> set[tuple[str, ...]]:
    """Label sequences of all linear extensions (of all / maximal configurations)."""
    configs = all_configurations(es)
    if maximal_only:
        configs = frozenset(maximal_configurations(es, configs))
    traces: set[tuple[str, ...]] = set()
    for X in configs:
        for seq in linear_extensions(es, X):
            traces.add(tuple(es.labels[e] for e in seq))
    return traces


def event_set_language(es: EventStructure) -> set[frozenset[int]]:
    """Executed event sets (configurations reachable by firing)."""
    return set(configs_by_firing(es))


# ---------------------------------------------------------------------------
# Quotient by event identification (parallel composition / feedback wiring)
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class QuotientResult:
    status: str  # "well_defined" | "causal_cycle" | "contradictory_sync" | "dead_class"
    es: EventStructure | None
    class_of_old: tuple[int, ...] | None
    classes: tuple[tuple[int, ...], ...]
    cycle_witness: tuple[int, ...] | None
    self_conflict_classes: tuple[int, ...]
    inherited_self_conflict_classes: tuple[int, ...]


def _union_find_classes(n: int, pairs: Sequence[tuple[int, int]]) -> tuple[tuple[int, ...], ...]:
    parent = list(range(n))

    def find(x: int) -> int:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a: int, b: int) -> None:
        ra, rb = find(a), find(b)
        if ra != rb:
            if ra > rb:
                ra, rb = rb, ra
            parent[rb] = ra

    for a, b in pairs:
        union(a, b)
    groups: dict[int, list[int]] = {}
    for i in range(n):
        groups.setdefault(find(i), []).append(i)
    return tuple(tuple(sorted(v)) for _, v in sorted(groups.items(), key=lambda kv: min(kv[1])))


def quotient_identify(
    es: EventStructure,
    pairs: Sequence[tuple[int, int]],
    *,
    close_conflicts: bool = True,
) -> QuotientResult:
    """Identify disjoint event pairs; build the quotient event structure.

    ``status`` is:

    - ``"causal_cycle"``: the quotient strict order has a cycle (including a
      matched pair whose events were causally comparable, or a multi-class
      alternating <= / ~ cycle).  No causal partial-order semantics exists.
    - ``"contradictory_sync"``: order is acyclic, but a matched class contains
      events in conflict (the class can never occur); or inherited conflict
      closure produces a self-conflicted dead class.
    - ``"well_defined"``: order acyclic, no class contains conflicting events
      and hereditary conflict closure has no self-conflict.

    The configuration correspondence holds whenever the order is acyclic,
    including the ``"dead_class"`` / ``"contradictory_sync"`` cases (the
    affected classes simply never appear in a configuration).
    """
    classes = _union_find_classes(es.n, pairs)
    m = len(classes)
    class_of = [0] * es.n
    for ci, members in enumerate(classes):
        for old in members:
            class_of[old] = ci

    # Quotient order edges from original strict order projections.
    edge_set: set[tuple[int, int]] = set()
    internal_cycle: tuple[int, ...] | None = None
    for a, b in es.lt:
        ca, cb = class_of[a], class_of[b]
        if ca == cb:
            if internal_cycle is None:
                internal_cycle = (ca,)
        else:
            edge_set.add((ca, cb))
    qlt, cycle = transitive_closure(m, edge_set)
    q_witness: tuple[int, ...] | None = None
    if internal_cycle is not None:
        q_witness = internal_cycle
    elif cycle is not None:
        q_witness = cycle

    # Projected conflicts and class-internal conflicts.
    qconf_proj: set[tuple[int, int]] = set()
    self_conflict: set[int] = set()
    for a, b in es.conflicts:
        ca, cb = class_of[a], class_of[b]
        qconf_proj.add((ca, cb))
        qconf_proj.add((cb, ca))
        if ca == cb:
            self_conflict.add(ca)

    labels = tuple(compose_labels([es.labels[i] for i in members]) for members in classes)

    if q_witness is not None:
        return QuotientResult(
            status="causal_cycle",
            es=None,
            class_of_old=None,
            classes=classes,
            cycle_witness=q_witness,
            self_conflict_classes=tuple(sorted(self_conflict)),
            inherited_self_conflict_classes=(),
        )

    qes = EventStructure(m, qlt, frozenset(qconf_proj), labels)
    inherited_conflicts = qes.heredity_closed_conflicts() if close_conflicts else qconf_proj
    inherited_self = tuple(sorted({a for a, b in inherited_conflicts if a == b}))
    if not close_conflicts:
        inherited_self = tuple(sorted(self_conflict))

    if self_conflict:
        status = "contradictory_sync"
    elif inherited_self:
        status = "dead_class"
    else:
        status = "well_defined"

    if close_conflicts:
        qes = EventStructure(m, qlt, inherited_conflicts, labels)

    return QuotientResult(
        status=status,
        es=qes,
        class_of_old=tuple(class_of),
        classes=classes,
        cycle_witness=None,
        self_conflict_classes=tuple(sorted(self_conflict)),
        inherited_self_conflict_classes=inherited_self,
    )


def saturated_config_check(
    es: EventStructure,
    classes: tuple[tuple[int, ...], ...],
    qes: EventStructure,
) -> tuple[bool, int]:
    """Check bijection: quotient configs <-> saturated original configs."""
    class_of = {}
    for ci, members in enumerate(classes):
        for old in members:
            class_of[old] = ci

    def known_saturated() -> set[frozenset[int]]:
        out: set[frozenset[int]] = set()
        for X in all_configurations(es):
            ok = True
            for members in classes:
                inside = [m in X for m in members]
                if any(inside) and not all(inside):
                    ok = False
                    break
            if ok:
                out.add(frozenset(class_of[m] for m in X))
        return out

    sat = known_saturated()
    qcfg = set(all_configurations(qes))
    return sat == qcfg, len(qcfg)


# ---------------------------------------------------------------------------
# Parallel composition of event structures via matchings
# ---------------------------------------------------------------------------

def disjoint_union(es1: EventStructure, es2: EventStructure) -> EventStructure:
    n1, n2 = es1.n, es2.n
    lt = set(es1.lt) | {(a + n1, b + n1) for a, b in es2.lt}
    conflicts = set(es1.conflicts) | {(a + n1, b + n1) for a, b in es2.conflicts}
    labels = es1.labels + es2.labels
    return EventStructure(n1 + n2, frozenset(lt), frozenset(conflicts), labels)


def complementary_pairs(es1: EventStructure, es2: EventStructure) -> list[tuple[int, int]]:
    """Candidate wiring pairs (index in es1, index in es2) with complementary labels."""
    out = []
    for i in range(es1.n):
        for j in range(es2.n):
            if complementary_labels(es1.labels[i], es2.labels[j]):
                out.append((i, j))
    return out


def all_matchings_from_pairs(
    pairs: Sequence[tuple[int, int]],
    *,
    require_complete_on_ports: bool = False,
    es1: EventStructure | None = None,
    es2: EventStructure | None = None,
) -> tuple[tuple[tuple[int, int], ...], ...]:
    """Enumerate all partial matchings (disjoint pairs) from candidate pairs."""
    pairs = tuple(pairs)
    results: list[tuple[tuple[int, int], ...]] = []

    def rec(idx: int, used1: set[int], used2: set[int], chosen: list[tuple[int, int]]) -> None:
        if idx == len(pairs):
            results.append(tuple(chosen))
            return
        a, b = pairs[idx]
        # skip
        rec(idx + 1, used1, used2, chosen)
        # take
        if a not in used1 and b not in used2:
            chosen.append((a, b))
            rec(idx + 1, used1 | {a}, used2 | {b}, chosen)
            chosen.pop()

    rec(0, set(), set(), [])

    if require_complete_on_ports and es1 is not None and es2 is not None:
        # Filter to matchings that cover every event on ports shared between es1/es2.
        shared_ports = set()
        for i in range(es1.n):
            p = es1.labels[i][1:]
            if es1.labels[i][:1] in "!?":
                for j in range(es2.n):
                    if complementary_labels(es1.labels[i], es2.labels[j]):
                        shared_ports.add(p)
        def complete(M: tuple[tuple[int, int], ...]) -> bool:
            matched1 = {a for a, _ in M}
            matched2 = {b for _, b in M}
            for i in range(es1.n):
                lab = es1.labels[i]
                if lab[:1] in "!?" and lab[1:] in shared_ports and i not in matched1:
                    return False
            for j in range(es2.n):
                lab = es2.labels[j]
                if lab[:1] in "!?" and lab[1:] in shared_ports and j not in matched2:
                    return False
            return True
        results = [M for M in results if complete(M)]
    return tuple(results)


@dataclass(frozen=True)
class ComposeResult:
    matching: tuple[tuple[int, int], ...]
    quotient: QuotientResult
    union: EventStructure
    config_bijection: bool
    config_count: int


def compose_es(
    es1: EventStructure,
    es2: EventStructure,
    matching: Sequence[tuple[int, int]] = (),
) -> ComposeResult:
    """Parallel composition with matching between es1 event i and es2 event j."""
    union = disjoint_union(es1, es2)
    n1 = es1.n
    pairs = [(a, n1 + b) for a, b in matching]
    q = quotient_identify(union, pairs)
    if q.es is None or q.class_of_old is None:
        return ComposeResult(tuple(matching), q, union, False, 0)
    ok, count = saturated_config_check(union, q.classes, q.es)
    return ComposeResult(tuple(matching), q, union, ok, count)


# ---------------------------------------------------------------------------
# Exhaustive finite catalogues
# ---------------------------------------------------------------------------

def all_strict_partial_orders(n: int) -> list[frozenset[tuple[int, int]]]:
    """All labelled strict partial orders on {0, ..., n-1} as transitive sets."""
    all_pairs = [(i, j) for i in range(n) for j in range(n) if i != j]
    out: list[frozenset[tuple[int, int]]] = []
    # Enumerate transitive relations by brute force over subsets of ordered pairs.
    # n <= 4: at most 2^12 = 4096 candidates.
    if len(all_pairs) > 16:
        raise ValueError("bounded catalogue supports n <= 4")
    for mask in range(1 << len(all_pairs)):
        edges = [all_pairs[k] for k in range(len(all_pairs)) if (mask >> k) & 1]
        closure, cyc = transitive_closure(n, edges)
        if cyc is not None:
            continue
        if closure == frozenset(edges):
            out.append(closure)
    out.sort(key=lambda r: (len(r), sorted(r)))
    return out


def all_hereditary_conflicts_for_order(n: int, lt: frozenset[tuple[int, int]]) -> list[frozenset[tuple[int, int]]]:
    """All symmetric irreflexive hereditary conflict relations over a fixed order."""
    undirected = [(i, j) for i in range(n) for j in range(i + 1, n)]
    base: list[EventStructure] = []
    seen = set()
    for mask in range(1 << len(undirected)):
        cons: set[tuple[int, int]] = set()
        for k, (a, b) in enumerate(undirected):
            if (mask >> k) & 1:
                cons.add((a, b))
                cons.add((b, a))
        es = EventStructure(n, lt, frozenset(cons), tuple(f"e{i}" for i in range(n)))
        closed = es.heredity_closed_conflicts()
        if closed == frozenset(cons):
            if frozenset(cons) not in seen:
                seen.add(frozenset(cons))
                base.append(es)
    base.sort(key=lambda e: sorted(e.conflicts))
    return [e.conflicts for e in base]


def enumerate_hereditary_event_structures(n: int) -> list[EventStructure]:
    out: list[EventStructure] = []
    for lt in all_strict_partial_orders(n):
        for conflicts in all_hereditary_conflicts_for_order(n, lt):
            out.append(EventStructure(n, lt, conflicts, tuple(f"e{i}" for i in range(n))))
    return out


def set_partitions(n: int) -> list[tuple[tuple[int, ...], ...]]:
    """All set partitions of {0, ..., n-1} as sorted tuple of blocks."""
    if n == 0:
        return [()]

    def rec(i: int, blocks: list[list[int]]) -> Iterator[list[list[int]]]:
        if i == n:
            yield [list(b) for b in blocks]
            return
        for b in blocks:
            b.append(i)
            yield from rec(i + 1, blocks)
            b.pop()
        blocks.append([i])
        yield from rec(i + 1, blocks)
        blocks.pop()

    seen = set()
    for blocks in rec(0, []):
        canon = tuple(sorted((tuple(sorted(b)) for b in blocks), key=lambda b: b[0]))
        seen.add(canon)
    return sorted(seen, key=lambda p: (len(p), p))


def partition_pairs(part: tuple[tuple[int, ...], ...]) -> tuple[tuple[int, int], ...]:
    pairs = []
    for block in part:
        for i in range(1, len(block)):
            pairs.append((block[0], block[i]))
    return tuple(pairs)


@functools.lru_cache(maxsize=None)
def canonical_es_key(es: EventStructure) -> tuple:
    """Canonical isomorphism key by brute force over event permutations (n <= 6)."""
    n = es.n
    if n > 6:
        raise ValueError("canonical_es_key supports n <= 6")
    if n == 0:
        return ((), (), ())
    best = None
    for perm in itertools.permutations(range(n)):
        # new event k corresponds to old event perm[k]
        labels = tuple(es.labels[perm[k]] for k in range(n))
        order = tuple(
            sorted(
                (k, l)
                for k in range(n)
                for l in range(n)
                if (perm[k], perm[l]) in es.lt
            )
        )
        conflicts = tuple(
            sorted(
                (k, l)
                for k in range(n)
                for l in range(n)
                if (perm[k], perm[l]) in es.conflicts
            )
        )
        key = (labels, order, conflicts)
        if best is None or key < best:
            best = key
    assert best is not None
    return best


def es_isomorphic(es1: EventStructure, es2: EventStructure) -> bool:
    return es1.n == es2.n and canonical_es_key(es1) == canonical_es_key(es2)

