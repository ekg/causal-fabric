"""Finite asynchronous interface automata (AIA) with multi-port atomic steps.

A component ``C`` has finite states, an initial state, disjoint ``inputs`` and
``outputs`` port names, an ``accepting`` state set, and transitions
``(src, ops, dst)`` where ``ops`` is a set of atomic operations:

- ``"!p"``: send on output port ``p``;
- ``"?p"``: receive on input port ``p``;
- ``"tau"``: internal step;
- ``"*p"``: an already internalized handshake event on port ``p`` (composite
  components only).

A step carries at most one operation per port and at most one ``"tau"``.
There is no global step index: a closed network fires any enabled transition.

Parallel composition ``A || B`` synchronizes transitions on every port shared
between an output of one component and an input of the other.  Two transitions
synchronize iff they use exactly the same nonempty set of shared ports (with
opposite directions); the shared operations are replaced by ``"*p"``.  A
transition that uses no shared port fires alone while the partner stutters.
A local transition using shared ports that has no partner transition in the
current state is **blocked**.

Closed-network state classification:

- *enabled*: a composite transition with no remaining external port operation;
- *quiescent*: no enabled transition;
- *completed*: quiescent and the state is accepting;
- *deadlock*: quiescent and not accepting;
- *blocked*: quiescent while some leaf still has a locally available
  transition carrying a port operation (an unmatched obligation);
- *natural halt*: quiescent with no such leaf obligation.

Fairness on ultimately periodic runs is defined on event keys (provenance sets
of leaf transitions), separately for weak (justice) and strong (compassion)
fairness.  All computations are exact finite graph algorithms.
"""

from __future__ import annotations

from dataclasses import dataclass
from itertools import permutations
from typing import Any, Hashable, Iterable, Mapping, Sequence


class InterfaceError(ValueError):
    """Raised for incompatible port directions when composing components."""


def op_port(op: str) -> str | None:
    if op == "tau":
        return None
    if len(op) >= 2 and op[0] in "!?*":
        return op[1:]
    raise ValueError(f"bad atomic operation {op!r}")


def is_port_op(op: str) -> bool:
    return op != "tau" and op[0] in "!?"


def is_internal_op(op: str) -> bool:
    return op == "tau" or op[0] == "*"


def validate_ops(ops: Iterable[str]) -> frozenset[str]:
    ops = frozenset(ops)
    ports = []
    taus = 0
    for op in ops:
        p = op_port(op)
        if p is None:
            taus += 1
        else:
            ports.append(p)
    if taus > 1:
        raise ValueError("at most one tau per step")
    if len(ports) != len(set(ports)):
        raise ValueError("at most one operation per port per step")
    return ops


@dataclass(frozen=True)
class Transition:
    src: Any
    dst: Any
    ops: frozenset[str]
    prov: frozenset[tuple[Hashable, Hashable]]  # (leaf_name, leaf_transition_name)

    def sync_ports(self) -> tuple[str, ...]:
        return tuple(sorted(op[1:] for op in self.ops if op.startswith("*")))


@dataclass(frozen=True)
class Component:
    name: str
    states: tuple[Any, ...]
    initial: Any
    inputs: frozenset[str]
    outputs: frozenset[str]
    accepting: frozenset[Any]
    transitions: tuple[Transition, ...]
    left: "Component | None" = None
    right: "Component | None" = None
    sealed: frozenset[str] = frozenset()

    def is_leaf(self) -> bool:
        return self.left is None and self.right is None

    def leaf_names(self) -> tuple[str, ...]:
        if self.is_leaf():
            return (self.name,)
        assert self.left is not None and self.right is not None
        return self.left.leaf_names() + self.right.leaf_names()

    def leaves(self) -> tuple["Component", ...]:
        if self.is_leaf():
            return (self,)
        assert self.left is not None and self.right is not None
        return self.left.leaves() + self.right.leaves()

    def state_size(self) -> int:
        return len(self.states)


def make_component(
    name: str,
    states: Sequence[Any],
    initial: Any,
    inputs: Iterable[str],
    outputs: Iterable[str],
    transitions: Sequence[tuple[Any, Iterable[str], Any] | tuple[Any, Iterable[str], Any, str]],
    accepting: Iterable[Any] = (),
) -> Component:
    """Construct a validated leaf component."""
    states = tuple(states)
    if len(set(states)) != len(states):
        raise ValueError("duplicate states")
    if initial not in states:
        raise ValueError("initial state not in states")
    ins = frozenset(inputs)
    outs = frozenset(outputs)
    if ins & outs:
        raise ValueError("inputs and outputs must be disjoint")
    acc = frozenset(accepting)
    if not acc <= set(states):
        raise ValueError("accepting state outside states")
    trs: list[Transition] = []
    seen_src_name: set[tuple[Any, Hashable]] = set()
    for idx, item in enumerate(transitions):
        if len(item) == 4:
            src, ops_raw, dst, local_name = item  # type: ignore[misc]
        else:
            src, ops_raw, dst = item  # type: ignore[misc]
            ops_tuple = tuple(sorted(ops_raw))
            local_name = "|".join(ops_tuple) if ops_tuple else f"t{idx}"
        if src not in states or dst not in states:
            raise ValueError("transition endpoint outside states")
        ops = validate_ops(ops_raw)
        for op in ops:
            p = op_port(op)
            if p is not None:
                if op[0] == "!" and p not in outs:
                    raise ValueError(f"send on undeclared output {p}")
                if op[0] == "?" and p not in ins:
                    raise ValueError(f"receive on undeclared input {p}")
                if op[0] == "*":
                    raise ValueError("leaf component cannot contain internalized op")
        if (src, local_name) in seen_src_name:
            raise ValueError(f"duplicate local transition name {local_name!r} at {src!r}")
        seen_src_name.add((src, local_name))
        prov = frozenset({(name, local_name)})
        trs.append(Transition(src, dst, ops, prov))
    return Component(
        name=name,
        states=states,
        initial=initial,
        inputs=ins,
        outputs=outs,
        accepting=acc,
        transitions=tuple(trs),
    )


# ---------------------------------------------------------------------------
# Parallel composition
# ---------------------------------------------------------------------------

def compose(A: Component, B: Component) -> Component:
    """Asynchronous parallel composition with rendezvous on shared ports.

    Ports are exclusive binary channels: every internalized port connects
    exactly one output to one input.  A port that was already internalized in a
    child component (``sealed``) may not be used again; this makes parallel
    composition associative on well-formed networks.
    """
    overlapping = set(A.leaf_names()) & set(B.leaf_names())
    if overlapping:
        raise ValueError(f"leaf names must be disjoint in composition: {sorted(overlapping)}")
    sealed_clash = (A.sealed & B.sealed) | (A.sealed & (B.inputs | B.outputs)) | (
        B.sealed & (A.inputs | A.outputs)
    )
    if sealed_clash:
        raise InterfaceError(
            f"port already internalized (sealed) in another component: {sorted(sealed_clash)}"
        )
    if A.outputs & B.outputs or A.inputs & B.inputs:
        raise InterfaceError(
            "same-direction port conflict: "
            f"inputs {sorted(A.inputs & B.inputs)}, outputs {sorted(A.outputs & B.outputs)}"
        )
    shared = (A.outputs & B.inputs) | (A.inputs & B.outputs)
    states = tuple((sa, sb) for sa in A.states for sb in B.states)
    initial = (A.initial, B.initial)
    accepting = frozenset((sa, sb) for sa in A.accepting for sb in B.accepting)

    a_by_src: dict[Any, list[Transition]] = {}
    for tr in A.transitions:
        a_by_src.setdefault(tr.src, []).append(tr)
    b_by_src: dict[Any, list[Transition]] = {}
    for tr in B.transitions:
        b_by_src.setdefault(tr.src, []).append(tr)

    trs: list[Transition] = []

    def shared_port_set(ops: frozenset[str], shared_ports: frozenset[str]) -> frozenset[str]:
        return frozenset(p for p in (op_port(op) for op in ops if is_port_op(op)) if p in shared_ports)

    def shared_ops_port(ops: frozenset[str], shared_ports: frozenset[str]) -> frozenset[str]:
        return frozenset(op for op in ops if is_port_op(op) and op_port(op) in shared_ports)

    for sa in A.states:
        for sb in B.states:
            atrs = a_by_src.get(sa, [])
            btrs = b_by_src.get(sb, [])
            # A-only transitions (no shared-port ops)
            for ta in atrs:
                if not shared_port_set(ta.ops, shared):
                    trs.append(
                        Transition((sa, sb), (ta.dst, sb), ta.ops, ta.prov)
                    )
            # B-only transitions
            for tb in btrs:
                if not shared_port_set(tb.ops, shared):
                    trs.append(
                        Transition((sa, sb), (sa, tb.dst), tb.ops, tb.prov)
                    )
            # Joint transitions with nonempty identical shared port sets
            for ta in atrs:
                sp_a = shared_port_set(ta.ops, shared)
                if not sp_a:
                    continue
                for tb in btrs:
                    sp_b = shared_port_set(tb.ops, shared)
                    if sp_a != sp_b:
                        continue
                    # Same port set; directions are complementary by signatures.
                    removed = shared_ops_port(ta.ops, shared) | shared_ops_port(tb.ops, shared)
                    combined = frozenset((ta.ops | tb.ops) - removed) | frozenset(
                        f"*{p}" for p in sp_a
                    )
                    trs.append(
                        Transition(
                            (sa, sb),
                            (ta.dst, tb.dst),
                            validate_ops(combined),
                            ta.prov | tb.prov,
                        )
                    )

    inputs = (A.inputs | B.inputs) - shared
    outputs = (A.outputs | B.outputs) - shared
    return Component(
        name=f"({A.name}||{B.name})",
        states=states,
        initial=initial,
        inputs=frozenset(inputs),
        outputs=frozenset(outputs),
        accepting=accepting,
        transitions=tuple(trs),
        left=A,
        right=B,
        sealed=A.sealed | B.sealed | shared,
    )


def compose_all(components: Sequence[Component]) -> Component:
    if not components:
        raise ValueError("need at least one component")
    out = components[0]
    for c in components[1:]:
        out = compose(out, c)
    return out


def rename_leaves(comp: Component, prefix: str) -> Component:
    """Return a copy of a leaf component with a new leaf name."""
    if not comp.is_leaf():
        raise ValueError("rename_leaves expects a leaf component")
    return Component(
        name=f"{prefix}{comp.name}",
        states=comp.states,
        initial=comp.initial,
        inputs=comp.inputs,
        outputs=comp.outputs,
        accepting=comp.accepting,
        transitions=tuple(
            Transition(
                tr.src,
                tr.dst,
                tr.ops,
                frozenset({(f"{prefix}{leaf}", nm) for leaf, nm in tr.prov}),
            )
            for tr in comp.transitions
        ),
        sealed=comp.sealed,
    )


# ---------------------------------------------------------------------------
# State helpers and closed-network semantics
# ---------------------------------------------------------------------------

def raw_transitions(comp: Component, state: Any) -> tuple[Transition, ...]:
    return tuple(tr for tr in comp.transitions if tr.src == state)


def closed_enabled_transitions(comp: Component, state: Any) -> tuple[Transition, ...]:
    """Transitions with no remaining external port operation."""
    return tuple(
        tr
        for tr in comp.transitions
        if tr.src == state and all(is_internal_op(op) for op in tr.ops)
    )


def is_closed(comp: Component) -> bool:
    return not comp.inputs and not comp.outputs


def reachable_states(comp: Component, *, require_closed: bool = True) -> tuple[Any, ...]:
    """Reachable states by firing enabled transitions (closed network)."""
    if require_closed and not is_closed(comp):
        raise ValueError(
            f"network is not closed: inputs={sorted(comp.inputs)}, outputs={sorted(comp.outputs)}"
        )
    getter = closed_enabled_transitions if require_closed else raw_transitions
    seen = {comp.initial}
    todo = [comp.initial]
    while todo:
        s = todo.pop()
        for tr in getter(comp, s):
            if tr.dst not in seen:
                seen.add(tr.dst)
                todo.append(tr.dst)
    return tuple(sorted(seen, key=repr))


def leaf_states(comp: Component, state: Any) -> tuple[tuple[Component, Any], ...]:
    """Decompose a composite state into (leaf, leaf_state) pairs."""
    if comp.is_leaf():
        return ((comp, state),)
    assert comp.left is not None and comp.right is not None
    sa, sb = state
    return leaf_states(comp.left, sa) + leaf_states(comp.right, sb)


def leaf_available_transitions(comp: Component, state: Any) -> tuple[tuple[str, Transition], ...]:
    """All leaf transitions enabled in their local leaf state (ignoring partners)."""
    out: list[tuple[str, Transition]] = []
    for leaf, lstate in leaf_states(comp, state):
        for tr in leaf.transitions:
            if tr.src == lstate:
                out.append((leaf.name, tr))
    return tuple(out)


def state_status(comp: Component, state: Any) -> dict[str, Any]:
    """Classify a state of a closed network.

    ``blocked_leaf_obligations`` lists locally available leaf transitions with
    port operations that do not participate in any currently enabled global
    transition.  Blocking is reported in active states as well as quiescent
    ones (e.g. backpressure can block a producer while a consumer is enabled).
    """
    enabled = closed_enabled_transitions(comp, state)
    quiescent = not enabled
    accepting = state in comp.accepting
    leaf_avail = leaf_available_transitions(comp, state)
    participating = {
        (leaf_name, nm) for tr in enabled for (leaf_name, nm) in tr.prov
    }
    blocked_obligations = tuple(
        sorted(
            {
                (leaf_name, tuple(sorted(tr.ops)))
                for leaf_name, tr in leaf_avail
                if tr.ops and any((leaf_name, nm) not in participating for (_, nm) in tr.prov)
            },
            key=repr,
        )
    )
    if not quiescent:
        kind = "active"
    elif accepting:
        kind = "completed"
    else:
        kind = "deadlock"
    return {
        "kind": kind,
        "quiescent": quiescent,
        "accepting": accepting,
        "enabled": tuple(sorted(tuple(sorted(tr.ops)) for tr in enabled)),
        "blocked_leaf_obligations": blocked_obligations,
        "natural_halt": quiescent and not leaf_avail,
    }


def enabled_event_keys(comp: Component, state: Any) -> dict[frozenset[tuple[Hashable, Hashable]], tuple[Transition, ...]]:
    """Map event key (leaf-transition provenance) to enabled transitions."""
    out: dict[frozenset[tuple[Hashable, Hashable]], list[Transition]] = {}
    for tr in closed_enabled_transitions(comp, state):
        out.setdefault(tr.prov, []).append(tr)
    return {k: tuple(v) for k, v in out.items()}


def assert_deterministic_events(comp: Component) -> None:
    """Raise if one event key has two different successor states from a state."""
    for s in reachable_states(comp, require_closed=is_closed(comp)):
        for key, trs in enabled_event_keys(comp, s).items():
            dsts = {tr.dst for tr in trs}
            if len(dsts) > 1:
                raise ValueError(f"event {key} nondeterministic at state {s}: {dsts}")


# ---------------------------------------------------------------------------
# Trace languages
# ---------------------------------------------------------------------------

def transition_event(
    tr: Transition,
    observe_ports: frozenset[str] | None = None,
) -> tuple[str, ...]:
    ports = sorted(
        op[1:]
        for op in tr.ops
        if op.startswith("*") and (observe_ports is None or op[1:] in observe_ports)
    )
    return tuple(ports)


def trace_language(
    comp: Component,
    *,
    observe_ports: Iterable[str] | None = None,
    max_len: int | None = None,
    max_steps: int = 10000,
) -> set[tuple[tuple[str, ...], ...]]:
    """Set of observable handshake-event sequences reachable from the initial state.

    A transition contributes one observation event: the sorted tuple of its
    internalized ports (filtered by ``observe_ports``).  Transitions with no
    observed port are silent.  If ``max_len`` is given, enumeration stops
    extending traces beyond that many observed events (finite unrolling of a
    cyclic protocol).  `visited` includes state, so silent cycles terminate.
    """
    obs = frozenset(observe_ports) if observe_ports is not None else None
    result: set[tuple[tuple[str, ...], ...]] = set()
    seen: set[tuple[Any, tuple[tuple[str, ...], ...]]] = set()
    stack: list[tuple[Any, tuple[tuple[str, ...], ...], int]] = [(comp.initial, (), 0)]
    steps = 0
    while stack:
        steps += 1
        if steps > max_steps:
            raise RuntimeError("trace enumeration exceeded max_steps")
        state, trace, nsteps = stack.pop()
        node = (state, trace)
        if node in seen:
            continue
        seen.add(node)
        result.add(trace)
        for tr in closed_enabled_transitions(comp, state):
            ev = transition_event(tr, obs)
            if ev:
                if max_len is not None and len(trace) >= max_len:
                    continue
                new_trace = trace + (ev,)
            else:
                if max_len is not None and nsteps >= max_steps:
                    continue
                new_trace = trace
            stack.append((tr.dst, new_trace, nsteps + 1))
    return result


def maximal_finite_traces(comp: Component, *, max_len: int) -> set[tuple[tuple[str, ...], ...]]:
    """Observed event sequences ending in a quiescent state, bounded by max_len."""
    result: set[tuple[tuple[str, ...], ...]] = set()
    seen: set[tuple[Any, tuple[tuple[str, ...], ...], int]] = set()
    stack: list[tuple[Any, tuple[tuple[str, ...], ...], int]] = [(comp.initial, (), 0)]
    while stack:
        state, trace, length = stack.pop()
        node = (state, trace, length)
        if node in seen:
            continue
        seen.add(node)
        enabled = closed_enabled_transitions(comp, state)
        if not enabled:
            result.add(trace)
            continue
        if length >= max_len:
            continue
        for tr in enabled:
            ev = transition_event(tr)
            stack.append((tr.dst, trace + (ev,) if ev else trace, length + 1))
    return result


# ---------------------------------------------------------------------------
# Fairness on infinite runs
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class FairRunReport:
    """Fairness of an infinite run represented by its infinitely-often events.

    For a finite graph, the states visited infinitely often by an infinite run
    form a nonempty strongly connected subgraph, and the event keys fired
    infinitely often are a set of edges of that subgraph.  Conversely every
    nonempty strongly connected edge subgraph can be traversed infinitely often
    by a run whose infinitely-often states and fired events are exactly that
    subgraph (concatenate cycles covering all its edges).
    """

    states: tuple[Any, ...]
    fired_events: frozenset[frozenset[tuple[Hashable, Hashable]]]
    eventually_always_enabled: tuple[frozenset[tuple[Hashable, Hashable]], ...]
    infinitely_often_enabled: tuple[frozenset[tuple[Hashable, Hashable]], ...]
    weak_fair: bool
    strong_fair: bool
    edge_count: int


@dataclass(frozen=True)
class LassoReport:
    """Simple-cycle report for cycle-length/protocol liveness evidence."""

    cycle_states: tuple[Any, ...]
    cycle_events: tuple[frozenset[tuple[Hashable, Hashable]], ...]
    weak_fair: bool
    strong_fair: bool


def _reachable_graph(comp: Component) -> tuple[tuple[Any, ...], dict[Any, list[tuple[frozenset[tuple[Hashable, Hashable]], Any]]]]:
    if not is_closed(comp):
        raise ValueError("fairness analysis requires a closed network")
    states = reachable_states(comp, require_closed=True)
    adj: dict[Any, list[tuple[frozenset[tuple[Hashable, Hashable]], Any]]] = {}
    for s in states:
        edges: list[tuple[frozenset[tuple[Hashable, Hashable]], Any]] = []
        keys = enabled_event_keys(comp, s)
        for key, trs in keys.items():
            dsts = {tr.dst for tr in trs}
            if len(dsts) != 1:
                raise ValueError("fairness requires deterministic action successors")
            edges.append((key, next(iter(dsts))))
        edges.sort(key=lambda e: (repr(e[0]), repr(e[1])))
        adj[s] = edges
    return states, adj


def _simple_cycles_from(
    start: Any,
    adj: Mapping[Any, list[tuple[Any, Any]]],
    *,
    max_cycles: int = 10000,
) -> list[tuple[list[Any], list[Any]]]:
    """All simple directed cycles starting at a fixed start state."""
    out: list[tuple[list[Any], list[Any]]] = []
    stack: list[tuple[Any, list[Any], list[Any], set[Any]]] = [
        (start, [start], [], {start})
    ]
    while stack:
        u, nodes, events, visited = stack.pop()
        for ev, v in adj[u]:
            if v == start:
                out.append((nodes + [start], events + [ev]))
                if len(out) > max_cycles:
                    raise RuntimeError("too many cycles")
            elif v not in visited:
                stack.append((v, nodes + [v], events + [ev], visited | {v}))
    return out


def simple_cycle_reports(comp: Component) -> tuple[tuple[Any, ...], list[LassoReport]]:
    """Enumerate simple directed cycles of the reachable graph (reporting aid)."""
    states, adj = _reachable_graph(comp)
    reports: list[LassoReport] = []
    for s in states:
        for nodes, events in _simple_cycles_from(s, adj):
            cyc_states = tuple(nodes[:-1])
            cyc_events = tuple(events)
            enabled_sets = [set(enabled_event_keys(comp, st).keys()) for st in cyc_states]
            always = set.intersection(*enabled_sets) if enabled_sets else set()
            often = set.union(*enabled_sets) if enabled_sets else set()
            fired = set(cyc_events)
            reports.append(
                LassoReport(
                    cycle_states=cyc_states,
                    cycle_events=cyc_events,
                    weak_fair=always <= fired,
                    strong_fair=often <= fired,
                )
            )
    dedup: dict[tuple[tuple[str, str], ...], LassoReport] = {}
    for rep in reports:
        k = len(rep.cycle_states)
        rots = [
            tuple(
                (repr(rep.cycle_states[(i + t) % k]), repr(rep.cycle_events[(i + t) % k]))
                for t in range(k)
            )
            for i in range(k)
        ]
        canon = min(rots)
        dedup.setdefault(canon, rep)
    return states, sorted(dedup.values(), key=lambda r: (repr(r.cycle_states), repr(r.cycle_events)))


def _strongly_connected(nodes: set[Any], edges: list[tuple[Any, Any]]) -> bool:
    if not nodes:
        return False
    start = next(iter(nodes))
    out: dict[Any, list[Any]] = {u: [] for u in nodes}
    rev: dict[Any, list[Any]] = {u: [] for u in nodes}
    for u, v in edges:
        if u in nodes and v in nodes:
            out[u].append(v)
            rev[v].append(u)
    for adj in (out, rev):
        seen = {start}
        todo = [start]
        while todo:
            u = todo.pop()
            for v in adj[u]:
                if v not in seen:
                    seen.add(v)
                    todo.append(v)
        if seen != nodes:
            return False
    return True


def enumerate_fair_runs(comp: Component) -> tuple[tuple[Any, ...], list[FairRunReport]]:
    """Exact fairness analysis over all strongly connected fired-edge subgraphs.

    Weak fairness (justice): event keys enabled in *every* state of the
    infinitely-often state set must be fired infinitely often.
    Strong fairness (compassion): event keys enabled in *some* state of that
    set must be fired infinitely often.
    The subgraph size is bounded (<= 12 distinct graph edges); all our witness
    systems have at most 4-6 edges.
    """
    states, adj = _reachable_graph(comp)
    edge_list: list[tuple[Any, frozenset[tuple[Hashable, Hashable]], Any]] = []
    seen_edges = set()
    for s in states:
        for key, dst in adj[s]:
            sig = (s, key, dst)
            if sig not in seen_edges:
                seen_edges.add(sig)
                edge_list.append(sig)
    m = len(edge_list)
    if m > 12:
        raise ValueError(f"fairness subgraph enumeration supports <= 12 edges, got {m}")
    dedup: dict[tuple[tuple[str, ...], tuple[tuple[str, ...], ...]], FairRunReport] = {}
    for mask in range(1, 1 << m):
        sub = [edge_list[i] for i in range(m) if (mask >> i) & 1]
        nodes = set()
        for s, _, d in sub:
            nodes.add(s)
            nodes.add(d)
        if not _strongly_connected(nodes, [(s, d) for s, _, d in sub]):
            continue
        # Every node must have at least one incoming and outgoing edge in sub
        # (implied by strong connectivity except for a self-loop singleton).
        fired = frozenset(key for _, key, _ in sub)
        enabled_sets = [set(enabled_event_keys(comp, st).keys()) for st in nodes]
        always = set.intersection(*enabled_sets) if enabled_sets else set()
        often = set.union(*enabled_sets) if enabled_sets else set()
        weak = always <= fired
        strong = often <= fired
        rep = FairRunReport(
            states=tuple(sorted(nodes, key=repr)),
            fired_events=fired,
            eventually_always_enabled=tuple(sorted(always, key=repr)),
            infinitely_often_enabled=tuple(sorted(often, key=repr)),
            weak_fair=weak,
            strong_fair=strong,
            edge_count=len(sub),
        )
        key_sig = (
            tuple(repr(x) for x in rep.states),
            tuple(sorted(repr(k) for k in fired)),
        )
        if key_sig not in dedup or len(sub) < dedup[key_sig].edge_count:
            dedup[key_sig] = rep
    return states, sorted(dedup.values(), key=lambda r: (repr(r.states), repr(r.fired_events)))


def fairness_summary(comp: Component) -> dict[str, Any]:
    states, reports = enumerate_fair_runs(comp)
    weak_reports = [r for r in reports if r.weak_fair]
    strong_reports = [r for r in reports if r.strong_fair]
    wns = [r for r in reports if r.weak_fair and not r.strong_fair]
    unfair = [r for r in reports if not r.weak_fair]
    return {
        "reachable_states": len(states),
        "run_classes": len(reports),
        "has_weak_fair_infinite_run": bool(weak_reports),
        "has_strong_fair_infinite_run": bool(strong_reports),
        "has_weak_not_strong": bool(wns),
        "has_unfair_run": bool(unfair),
        "weak_implies_strong_on_all_runs": all((not r.weak_fair) or r.strong_fair for r in reports),
        "weak_not_strong_example": (
            {
                "states": [repr(s) for s in wns[0].states],
                "fired": sorted(repr(k) for k in wns[0].fired_events),
                "enabled_often": sorted(repr(k) for k in wns[0].infinitely_often_enabled),
            }
            if wns
            else None
        ),
        "reports": reports,
    }


# ---------------------------------------------------------------------------
# Confluence / local diamond for deterministic closed networks
# ---------------------------------------------------------------------------

def check_diamond(comp: Component) -> dict[str, Any]:
    """Check the local diamond (commuting enabled events) on a closed network.

    Requires deterministic event successors.  For every reachable state and
    every pair of distinct enabled event keys ``a, b``: after firing ``a``,
    ``b`` must be enabled; after firing ``b``, ``a`` must be enabled; and the
    two two-step destinations must coincide.  Returns diamond violations and
    whether every reachable maximal finite/sink outcome is unique (when the
    reachable graph is terminating).
    """
    assert_deterministic_events(comp)
    states, adj = _reachable_graph(comp)
    successor = {s: {ev: dst for ev, dst in adj[s]} for s in states}
    violations: list[tuple[Any, Any, Any]] = []
    for s in states:
        evs = sorted(successor[s], key=repr)
        for i in range(len(evs)):
            for j in range(i + 1, len(evs)):
                a, b = evs[i], evs[j]
                sa = successor[s][a]
                sb = successor[s][b]
                ok = (
                    b in successor.get(sa, {})
                    and a in successor.get(sb, {})
                    and successor[sa][b] == successor[sb][a]
                )
                if not ok:
                    violations.append((s, a, b))
    # Sink/successor outcome check for terminating graphs: every state reaches
    # a unique sink under all paths.
    def sinks_from(s: Any, seen: frozenset[Any] = frozenset()) -> frozenset[Any]:
        if not successor[s]:
            return frozenset({s})
        out: set[Any] = set()
        for dst in successor[s].values():
            out |= sinks_from(dst, seen | {s})
        return frozenset(out)

    cyclic = any(
        _has_path_back(s, s, successor, frozenset())
        for s in states
    )
    sink_sets = {s: sinks_from(s) for s in states} if not cyclic else {}
    unique_termination = bool(not cyclic and all(len(v) == 1 for v in sink_sets.values()))
    return {
        "reachable_states": len(states),
        "diamond": not violations,
        "violations": violations[:10],
        "terminating": not cyclic,
        "unique_terminal_state": unique_termination if not cyclic else None,
    }


def _has_path_back(start: Any, target: Any, successor: Mapping[Any, dict[Any, Any]], visited: frozenset[Any]) -> bool:
    for dst in successor[start].values():
        if dst == target:
            return True
        if dst not in visited and _has_path_back(dst, target, successor, visited | {start}):
            return True
    return False


# ---------------------------------------------------------------------------
# Exact canonical form for small open/closed components
# ---------------------------------------------------------------------------

def reachable_graph_raw(comp: Component) -> tuple[tuple[Any, ...], list[tuple[int, int, frozenset[str], frozenset[tuple[Hashable, Hashable]]]]]:
    """Reachable states using all transitions (open-step semantics), canonicalized by repr."""
    seen = {comp.initial}
    todo = [comp.initial]
    while todo:
        s = todo.pop()
        for tr in raw_transitions(comp, s):
            if tr.dst not in seen:
                seen.add(tr.dst)
                todo.append(tr.dst)
    states = tuple(sorted(seen, key=repr))
    idx = {s: i for i, s in enumerate(states)}
    edges: list[tuple[int, int, frozenset[str], frozenset[tuple[Hashable, Hashable]]]] = []
    for s in states:
        for tr in raw_transitions(comp, s):
            edges.append((idx[s], idx[tr.dst], tr.ops, tr.prov))
    edges.sort(key=lambda e: (e[0], e[1], repr(sorted(e[2])), repr(sorted(e[3]))))
    return states, edges


def canonical_key(comp: Component) -> Any:
    """Canonical isomorphism key for a small reachable transition system."""
    states, edges = reachable_graph_raw(comp)
    n = len(states)
    if n > 6:
        raise ValueError(f"canonical_key supports at most 6 reachable states, got {n}")
    acc = frozenset(states.index(s) for s in states if s in comp.accepting)
    initial = states.index(comp.initial)
    best = None
    for perm in permutations(range(n)):
        # perm maps old index -> new index
        new_acc = tuple(sorted(perm[a] for a in acc))
        new_init = perm[initial]
        new_edges = sorted(
            (perm[a], perm[b], tuple(sorted(ops)), tuple(sorted(prov, key=repr)))
            for a, b, ops, prov in edges
        )
        sig = (n, new_init, new_acc, tuple(new_edges))
        if best is None or repr(sig) < repr(best):
            best = sig
    return best


def component_signature(comp: Component) -> dict[str, Any]:
    """Small structural summary for reports (not a canonical isomorphism)."""
    raw_states, raw_edges = reachable_graph_raw(comp)
    return {
        "leaf_names": comp.leaf_names(),
        "declared_states": len(comp.states),
        "reachable_states_open": len(raw_states),
        "transitions_open": len(raw_edges),
        "inputs": sorted(comp.inputs),
        "outputs": sorted(comp.outputs),
        "is_closed": is_closed(comp),
    }
