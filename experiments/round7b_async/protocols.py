"""Concrete handshake, backpressure, feedback, and synchronous-clock protocols.

Every protocol is built from finite asynchronous interface automata (``aia``)
with exact reachable-state analysis.  Bounded instances only; no randomness.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Hashable, Iterable, Sequence

from .aia import (
    Component,
    InterfaceError,
    Transition,
    closed_enabled_transitions,
    compose,
    compose_all,
    enabled_event_keys,
    fairness_summary,
    is_closed,
    leaf_states,
    make_component,
    reachable_states,
    rename_leaves,
    state_status,
    trace_language,
)

from .core import (
    CausalCycleError,
    EventStructure,
    make_es,
    quotient_identify,
    saturated_config_check,
    trace_language as es_trace_language,
)


# ---------------------------------------------------------------------------
# Handshake protocols: 2-phase toggle and 4-phase level
# ---------------------------------------------------------------------------

def phase2_sender(name: str = "S2") -> Component:
    """2-phase toggle sender: two controller states (1 phase bit)."""
    return make_component(
        name,
        states=(0, 1),
        initial=0,
        inputs=("ack",),
        outputs=("req",),
        transitions=[
            (0, ("!req",), 1, "send_req"),
            (1, ("?ack",), 0, "recv_ack"),
        ],
        accepting=(0, 1),
    )


def phase2_receiver(name: str = "R2") -> Component:
    return make_component(
        name,
        states=(0, 1),
        initial=0,
        inputs=("req",),
        outputs=("ack",),
        transitions=[
            (0, ("?req",), 1, "recv_req"),
            (1, ("!ack",), 0, "send_ack"),
        ],
        accepting=(0, 1),
    )


def phase4_sender(name: str = "S4") -> Component:
    """4-phase level sender with oriented (up/down) event labels: 4 states / 2 bits.

    Declared abstraction: ``req_up``/``req_down`` and ``ack_up``/``ack_down``
    are distinct interface events (phase orientation is in the event label).
    """
    return make_component(
        name,
        states=(0, 1, 2, 3),
        initial=0,
        inputs=("ack_up", "ack_down"),
        outputs=("req_up", "req_down"),
        transitions=[
            (0, ("!req_up",), 1, "send_req_up"),
            (1, ("?ack_up",), 2, "recv_ack_up"),
            (2, ("!req_down",), 3, "send_req_down"),
            (3, ("?ack_down",), 0, "recv_ack_down"),
        ],
        accepting=(0, 1, 2, 3),
    )


def phase4_receiver(name: str = "R4") -> Component:
    return make_component(
        name,
        states=(0, 1, 2, 3),
        initial=0,
        inputs=("req_up", "req_down"),
        outputs=("ack_up", "ack_down"),
        transitions=[
            (0, ("?req_up",), 1, "recv_req_up"),
            (1, ("!ack_up",), 2, "send_ack_up"),
            (2, ("?req_down",), 3, "recv_req_down"),
            (3, ("!ack_down",), 0, "send_ack_down"),
        ],
        accepting=(0, 1, 2, 3),
    )


def phase2_network() -> Component:
    return compose(phase2_sender(), phase2_receiver())


def phase4_network() -> Component:
    return compose(phase4_sender(), phase4_receiver())


# ---------------------------------------------------------------------------
# Backpressure buffers
# ---------------------------------------------------------------------------

def producer(n: int, name: str = "P") -> Component:
    """One-shot producer of exactly ``n`` tokens on output port ``put``."""
    if n < 1:
        raise ValueError("n >= 1")
    trans = [(k, ("!put",), k + 1, f"put_{k}") for k in range(n)]
    return make_component(
        name,
        states=tuple(range(n + 1)),
        initial=0,
        inputs=(),
        outputs=("put",),
        transitions=trans,
        accepting=(n,),
    )


def consumer(n: int, name: str = "C", port: str = "get") -> Component:
    """One-shot consumer of exactly ``n`` tokens on input port ``port``."""
    if n < 1:
        raise ValueError("n >= 1")
    trans = [(k, (f"?{port}",), k + 1, f"get_{k}") for k in range(n)]
    return make_component(
        name,
        states=tuple(range(n + 1)),
        initial=0,
        inputs=(port,),
        outputs=(),
        transitions=trans,
        accepting=(n,),
    )


def buffer_capacity(k: int, name: str = "B") -> Component:
    """Bounded FIFO buffer of capacity ``k >= 1``."""
    if k < 1:
        raise ValueError("k >= 1")
    trans: list[tuple[Any, Iterable[str], Any, str]] = []
    for occ in range(k + 1):
        if occ < k:
            trans.append((occ, ("?put",), occ + 1, f"recv_put_{occ}"))
        if occ > 0:
            trans.append((occ, ("!get",), occ - 1, f"send_get_{occ}"))
    return make_component(
        name,
        states=tuple(range(k + 1)),
        initial=0,
        inputs=("put",),
        outputs=("get",),
        transitions=trans,
        accepting=tuple(range(k + 1)),
    )


def buffer_network(n: int, k: int, prefix: str = "") -> Component:
    """Closed producer || capacity-k buffer || consumer network.

    ``k == 0`` is a direct rendezvous: producer and consumer synchronize on
    port ``put`` with no storage.
    """
    if k == 0:
        p = producer(n, name=f"{prefix}P")
        c = consumer(n, name=f"{prefix}C", port="put")
        return compose(p, c)
    p = producer(n, name=f"{prefix}P")
    b = buffer_capacity(k, name=f"{prefix}B")
    c = consumer(n, name=f"{prefix}C", port="get")
    return compose_all([p, b, c])


def buffer_state_projection(comp: Component, state: Any) -> dict[str, Any]:
    """Return leaf state by leaf name for a buffer network."""
    return {leaf.name: lstate for leaf, lstate in leaf_states(comp, state)}


# ---------------------------------------------------------------------------
# Capacity separation witnesses (observed external order env vs done)
# ---------------------------------------------------------------------------

def _controller(name: str = "T") -> Component:
    """Controller/env: offers env and accepts done in either order."""
    return make_component(
        name,
        states=(0, 1, 2, 3),
        initial=0,
        inputs=("done",),
        outputs=("env",),
        transitions=[
            (0, ("!env",), 1, "offer_env"),
            (0, ("?done",), 2, "accept_done_first"),
            (1, ("?done",), 3, "accept_done_after_env"),
            (2, ("!env",), 3, "offer_env_after_done"),
        ],
        accepting=(3,),
    )


def capacity_separation_network(n: int, k: int) -> Component:
    """Closed network observing whether ``done`` can precede ``env``."""
    if n not in (1, 2):
        raise ValueError("bounded witness supports n=1,2")
    if k < 0:
        raise ValueError("k >= 0")
    p = make_component(
        f"P{k}_{n}",
        states=tuple(range(n + 2)),
        initial=0,
        inputs=(),
        outputs=("put", "done"),
        transitions=[
            (i, ("!put",), i + 1, f"put_{i}") for i in range(n)
        ]
        + [(n, ("!done",), n + 1, "done")],
        accepting=(n + 1,),
    )
    c_port = "put" if k == 0 else "get"
    c_trans = [(0, ("?env",), 1, "recv_env")] + [
        (i + 1, (f"?{c_port}",), i + 2, f"get_{i}") for i in range(n)
    ]
    c = make_component(
        f"C{k}_{n}",
        states=tuple(range(n + 2)),
        initial=0,
        inputs=("env", c_port),
        outputs=(),
        transitions=c_trans,
        accepting=(n + 1,),
    )
    t = _controller(f"T{k}_{n}")
    if k == 0:
        return compose_all([p, c, t])
    b = buffer_capacity(k, name=f"B{k}_{n}")
    return compose_all([p, b, c, t])


# ---------------------------------------------------------------------------
# Feedback: zero-delay, one-slot channel with/without initial token
# ---------------------------------------------------------------------------

def transceiver_seq(name: str = "X") -> Component:
    """Input-before-output sequential transceiver: receive i, then send o."""
    return make_component(
        name,
        states=(0, 1),
        initial=0,
        inputs=("i",),
        outputs=("o",),
        transitions=[
            (0, ("?i",), 1, "recv_i"),
            (1, ("!o",), 0, "send_o"),
        ],
        accepting=(),
    )


def transceiver_emit(name: str = "Y") -> Component:
    """Output-before-input sequential transceiver: send o, then receive i."""
    return make_component(
        name,
        states=(0, 1),
        initial=0,
        inputs=("i",),
        outputs=("o",),
        transitions=[
            (0, ("!o",), 1, "send_o"),
            (1, ("?i",), 0, "recv_i"),
        ],
        accepting=(),
    )


def transceiver_atomic(name: str = "Z") -> Component:
    """Atomic two-port step: receive i and send o in the same event."""
    return make_component(
        name,
        states=(0,),
        initial=0,
        inputs=("i",),
        outputs=("o",),
        transitions=[(0, ("?i", "!o"), 0, "comb_step")],
        accepting=(0,),
    )


def channel1(initial: int = 0, name: str = "Ch1") -> Component:
    """One-slot channel: empty(0) -> full(1) on receiving o; full -> empty on sending i."""
    if initial not in (0, 1):
        raise ValueError("initial occupancy is 0 or 1")
    return make_component(
        name,
        states=(0, 1),
        initial=initial,
        inputs=("o",),
        outputs=("i",),
        transitions=[
            (0, ("?o",), 1, "store"),
            (1, ("!i",), 0, "deliver"),
        ],
        accepting=(0, 1),
    )


def feedback_channel_network(transceiver: Component, initial_token: int, tag: str = "") -> Component:
    """Closed transceiver connected by a one-slot channel (initial occupancy)."""
    tr = rename_leaves(transceiver, tag) if tag else transceiver
    ch = channel1(initial_token, name=f"Ch{tag}")
    return compose(tr, ch)


def feedback_zero_delay(comp: Component, out_port: str, in_port: str, name: str = "FB") -> Component:
    """Closed zero-delay feedback of a leaf component's output to its input.

    A transition is retained iff it uses both ``!out_port`` and ``?in_port``
    atomically or neither.  A transition that uses exactly one is a blocked
    obligation (dropped from the closed transition list).  Fully atomic
    transitions are relabeled to internal event ``*fb``.  This is the
    automaton analogue of identifying send and receive occurrences in the same
    causal instant.
    """
    if not comp.is_leaf():
        raise ValueError("feedback_zero_delay expects a leaf component")
    if out_port not in comp.outputs or in_port not in comp.inputs:
        raise ValueError("ports must be declared output/input of the component")
    remaining_in = comp.inputs - {in_port}
    remaining_out = comp.outputs - {out_port}
    trs: list[Transition] = []
    for tr in comp.transitions:
        op_out = f"!{out_port}"
        op_in = f"?{in_port}"
        has_out = op_out in tr.ops
        has_in = op_in in tr.ops
        if has_out != has_in:
            continue  # blocked in zero-delay closed feedback
        new_ops = set(tr.ops)
        if has_out and has_in:
            new_ops.discard(op_out)
            new_ops.discard(op_in)
            new_ops.add("*fb")
        trs.append(
            Transition(
                tr.src,
                tr.dst,
                frozenset(new_ops),
                tr.prov,
            )
        )
    return Component(
        name=name,
        states=comp.states,
        initial=comp.initial,
        inputs=frozenset(remaining_in),
        outputs=frozenset(remaining_out),
        accepting=frozenset(comp.accepting),
        transitions=tuple(trs),
        sealed=comp.sealed | frozenset({out_port, in_port}),
    )


# ---------------------------------------------------------------------------
# Quiescence vs deadlock indistinguishability witness
# ---------------------------------------------------------------------------

def quiescence_witness_pair() -> tuple[Component, Component]:
    """Return (success_network, deadlock_network) with identical req traces."""
    monitor_s = make_component(
        "Ms",
        states=(0, 1),
        initial=0,
        inputs=("req",),
        outputs=(),
        transitions=[(0, ("?req",), 1, "recv_req")],
        accepting=(1,),
    )
    p_success = make_component(
        "Ps",
        states=(0, 1),
        initial=0,
        inputs=(),
        outputs=("req",),
        transitions=[(0, ("!req",), 1, "send_req")],
        accepting=(1,),
    )
    success = compose(p_success, monitor_s)

    monitor_f = make_component(
        "Mf",
        states=(0, 1),
        initial=0,
        inputs=("req",),
        outputs=(),
        transitions=[(0, ("?req",), 1, "recv_req")],
        accepting=(1,),
    )
    p_fail = make_component(
        "Pf",
        states=(0, 1, 2),
        initial=0,
        inputs=("ack",),
        outputs=("req",),
        transitions=[
            (0, ("!req",), 1, "send_req"),
            (1, ("?ack",), 2, "wait_ack"),
        ],
        accepting=(2,),
    )
    helper = make_component(
        "Hf",
        states=(0,),
        initial=0,
        inputs=(),
        outputs=("ack",),
        transitions=[],
        accepting=(0,),
    )
    deadlock = compose_all([p_fail, helper, monitor_f])
    return success, deadlock


# ---------------------------------------------------------------------------
# Fairness witnesses and small deterministic LTS catalogue
# ---------------------------------------------------------------------------

def weak_not_strong_witness() -> Component:
    """2-state cyclic protocol: ``b`` enabled at one cycle state, never fired."""
    return make_component(
        "Fws",
        states=(0, 1),
        initial=0,
        inputs=(),
        outputs=(),
        transitions=[
            (0, ("tau",), 1, "a"),
            (1, ("tau",), 0, "a"),
            (1, ("tau",), 0, "b"),
        ],
        accepting=(0, 1),
    )


def weak_unfair_witness() -> Component:
    """2-state cycle firing ``a`` forever while ``b`` is enabled in every state."""
    return make_component(
        "Fwu",
        states=(0, 1),
        initial=0,
        inputs=(),
        outputs=(),
        transitions=[
            (0, ("tau",), 1, "a"),
            (1, ("tau",), 0, "a"),
            (0, ("tau",), 0, "b"),
            (1, ("tau",), 1, "b"),
        ],
        accepting=(0, 1),
    )


def global_fair_component_unfair_network() -> Component:
    """Two 1-state components: A's send(e) is blocked forever; B ticks."""
    a = make_component(
        "FA",
        states=(0,),
        initial=0,
        inputs=(),
        outputs=("e",),
        transitions=[(0, ("!e",), 0, "send_e")],
        accepting=(0,),
    )
    b = make_component(
        "FB",
        states=(0,),
        initial=0,
        inputs=("e",),
        outputs=(),
        transitions=[(0, ("tau",), 0, "tick")],
        accepting=(0,),
    )
    return compose(a, b)


def deterministic_tau_lts(n_states: int, actions: Sequence[str], table: dict[tuple[int, str], int]) -> Component:
    """Build a dimensionless deterministic action LTS as a single leaf component."""
    trans = []
    names_seen = set()
    for (src, act), dst in sorted(table.items()):
        trans.append((src, ("tau",), dst, f"{act}"))
    return make_component(
        "L",
        states=tuple(range(n_states)),
        initial=0,
        inputs=(),
        outputs=(),
        transitions=trans,
        accepting=tuple(range(n_states)),
    )


# ---------------------------------------------------------------------------
# Synchronous explicit-clock comparison
# ---------------------------------------------------------------------------

def clock_component(T: int, name: str = "Clk") -> Component:
    """Explicit clock port: T ordered tick events with distinct phase tags."""
    if T < 1:
        raise ValueError("T >= 1")
    outs = tuple(f"tick{t}" for t in range(T))
    trans = [(t, (f"!tick{t}",), t + 1, f"tick_{t}") for t in range(T)]
    return make_component(
        name,
        states=tuple(range(T + 1)),
        initial=0,
        inputs=(),
        outputs=outs,
        transitions=trans,
        accepting=(T,),
    )


def clocked_region(T: int, name: str = "Reg") -> Component:
    """Time-invariant single-state region synchronized to a clock port."""
    ins = tuple(f"tick{t}" for t in range(T))
    trans = [(0, (f"?tick{t}",), 0, f"on_tick_{t}") for t in range(T)]
    return make_component(
        name,
        states=(0,),
        initial=0,
        inputs=ins,
        outputs=(),
        transitions=trans,
        accepting=(0,),
    )


def unary_counter(T: int, name: str = "Cnt") -> Component:
    """Clock-free state-tracking counter: T states, unlabeled internal steps."""
    trans = [(k, ("tau",), k + 1, f"step_{k}") for k in range(T)]
    return make_component(
        name,
        states=tuple(range(T + 1)),
        initial=0,
        inputs=(),
        outputs=(),
        transitions=trans,
        accepting=(T,),
    )


def clocked_network(T: int) -> Component:
    return compose(clock_component(T), clocked_region(T))


# ---------------------------------------------------------------------------
# Event-structure witnesses and bridge instances
# ---------------------------------------------------------------------------

def buffer_poset(n: int, k: int) -> EventStructure:
    """Event structure of a capacity-k FIFO buffer, k >= 1, N tokens.

    Events: P_i = 2i (put i), G_i = 2i+1 (get i).  Causal order generated by
    P_i < P_{i+1}, G_i < G_{i+1}, P_i < G_i, and G_{i-k} < P_i for i >= k.
    """
    if n < 1 or k < 1:
        raise ValueError("n >= 1, k >= 1")
    labels = []
    for i in range(n):
        labels.append("put")
        labels.append("get")
    edges = []
    for i in range(n - 1):
        edges.append((2 * i, 2 * (i + 1)))          # P_i < P_{i+1}
        edges.append((2 * i + 1, 2 * (i + 1) + 1))  # G_i < G_{i+1}
    for i in range(n):
        edges.append((2 * i, 2 * i + 1))            # P_i < G_i
    for i in range(k, n):
        edges.append((2 * (i - k) + 1, 2 * i))      # G_{i-k} < P_i
    return make_es(2 * n, edges, labels=tuple(labels), inherit_conflicts=False)


def handshake_chain_events(phases: Sequence[str], n_transfers: int) -> EventStructure:
    """Total-order event structure for n_transfers handshake cycles."""
    labels = tuple(list(phases) * n_transfers)
    m = len(labels)
    edges = [(i, i + 1) for i in range(m - 1)]
    return make_es(m, edges, labels=labels, inherit_conflicts=False)


def sequential_io_event_structure(order: str = "input_first") -> EventStructure:
    """Two events (?i and !o) ordered as declared (or incomparable if atomic)."""
    if order == "input_first":
        return make_es(2, [(0, 1)], labels=("?i", "!o"), inherit_conflicts=False)
    if order == "output_first":
        return make_es(2, [(0, 1)], labels=("!o", "?i"), inherit_conflicts=False)
    if order == "atomic":
        return make_es(2, [], labels=("?i", "!o"), inherit_conflicts=False)
    raise ValueError("order must be input_first, output_first, or atomic")


def feedback_es_identification(order: str) -> tuple[EventStructure, Any]:
    """Identify ?i and !o occurrences in the same instant (zero-delay feedback)."""
    es = sequential_io_event_structure(order)
    # Find logs by label.
    idx_i = es.labels.index("?i")
    idx_o = es.labels.index("!o")
    return es, quotient_identify(es, [(idx_i, idx_o)])
