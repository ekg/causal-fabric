"""Exact behavioral quotient, composition, and cost accounting for finite transducers.

Conventions declared in this lane
---------------------------------
ECA rule convention: f_R(l, c, h) = (R >> (4*l + 2*c + h)) & 1.

A width-`w` open block transducer has state `x in {0,1}^w` (bit i is cell i,
stored as integer sum_i x_i 2^i), external boundary inputs `u=(u_L, u_R)` and
output readout `out(x)=(x_0, x_{w-1})` (for w=1 both ports carry x_0).
Two output timing conventions are implemented explicitly:

* "current" (pre-update / current-edge readout):
      y_t = out(x_t),   x_{t+1} = step(x_t, u_t).
  Observations over T boundary-input steps u_0,...,u_{T-1} are
  y_0,...,y_T (T+1 output symbols).  This is a Mealy machine with
  lambda(q,u)=out(q).
* "next" (post-update / next-edge readout):
      x_{t+1} = step(x_t, u_t),   y_t = out(x_{t+1}).
  This is a Mealy machine with lambda(q,u)=out(delta(q,u)).

Generic Mealy machine timing convention:
    out_t = lam(q_t, in_t),   q_{t+1} = delta(q_t, in_t)
for input word in_0,...,in_{L-1} (output word of length L).

All arithmetic and minimization are exact finite deterministic computations.
State labels in minimized quotients are canonical behavioral colors produced
by sorted refinement signatures, so they are invariant under input state
relabeling.
"""
from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from itertools import permutations, product
from typing import Any, Dict, Iterable, List, Mapping, Sequence, Tuple

INPUT_BITS: Tuple[Tuple[int, int], ...] = ((0, 0), (0, 1), (1, 0), (1, 1))


# ---------------------------------------------------------------------------
# Basic helpers
# ---------------------------------------------------------------------------

def ceil_log2(n: int) -> int:
    """Exact ceil(log2(n)) for integer n >= 1; returns 0 for n == 1."""
    if n < 1:
        raise ValueError("n must be >= 1")
    return 0 if n == 1 else (n - 1).bit_length()


def eca_bit(rule: int, left: int, center: int, right: int) -> int:
    return (rule >> (4 * left + 2 * center + right)) & 1


def row_bits(q: int, width: int) -> Tuple[int, ...]:
    return tuple((q >> i) & 1 for i in range(width))


def bits_to_row(bits: Sequence[int]) -> int:
    return sum(int(b) << i for i, b in enumerate(bits))


def eca_step(rule: int, width: int, q: int, u_l: int, u_r: int) -> int:
    """One synchronous block update with open boundary inputs u_l, u_r."""
    xs = row_bits(q, width)
    out = []
    for i in range(width):
        left = xs[i - 1] if i > 0 else u_l
        center = xs[i]
        right = xs[i + 1] if i + 1 < width else u_r
        out.append(eca_bit(rule, left, center, right))
    return bits_to_row(out)


# ---------------------------------------------------------------------------
# Generic deterministic Mealy machine
# ---------------------------------------------------------------------------

@dataclass
class MealyMachine:
    states: Tuple[int, ...]
    inputs: Tuple[Any, ...]
    outputs: Tuple[Any, ...]
    delta: Dict[Tuple[int, Any], int]
    lam: Dict[Tuple[int, Any], Any]
    initial: Tuple[int, ...]

    def __post_init__(self) -> None:
        if len(set(self.states)) != len(self.states):
            raise ValueError("states must be distinct")
        if not self.initial:
            raise ValueError("initial set must be nonempty")
        for q in self.initial:
            if q not in self.states:
                raise ValueError("initial state not in states")
        for q in self.states:
            for a in self.inputs:
                if (q, a) not in self.delta or (q, a) not in self.lam:
                    raise ValueError(f"incomplete transition/output at {(q, a)}")
                if self.delta[(q, a)] not in self.states:
                    raise ValueError("delta target not in states")
                if self.lam[(q, a)] not in self.outputs:
                    raise ValueError("lambda output not in declared outputs")

    def run(self, q: int, word: Sequence[Any]) -> Tuple[Any, ...]:
        """Standard Mealy outputs for one input word (length = len(word))."""
        cur = q
        outs = []
        for a in word:
            outs.append(self.lam[(cur, a)])
            cur = self.delta[(cur, a)]
        return tuple(outs)


def reachable_states(M: MealyMachine) -> Tuple[int, ...]:
    starts = tuple(sorted(set(M.initial)))
    seen = set(starts)
    queue = deque(starts)
    while queue:
        q = queue.popleft()
        for a in M.inputs:
            nq = M.delta[(q, a)]
            if nq not in seen:
                seen.add(nq)
                queue.append(nq)
    return tuple(sorted(seen))


def _canonicalize_signatures(signatures: Mapping[int, Any], states: Sequence[int]) -> Dict[int, int]:
    unique = sorted(set(signatures.values()))
    id_map = {sig: i for i, sig in enumerate(unique)}
    return {q: id_map[signatures[q]] for q in states}


def behavioral_colors(
    M: MealyMachine,
    states: Sequence[int] | None = None,
    refine_steps: int | None = None,
) -> Dict[int, int]:
    """Canonical behavioral partition colors.

    `refine_steps is None`: least fixed point (full Mealy equivalence over all
    finite input words).
    `refine_steps = H`: equivalence for all input words of length <= H
    (H=0 gives one class; H=1 splits by immediate output vector).
    """
    if states is None:
        states = reachable_states(M)
    states = tuple(sorted(states))
    colors = {q: 0 for q in states}
    steps = 0
    while True:
        sigs: Dict[int, Any] = {}
        for q in states:
            sigs[q] = (
                colors[q],
                tuple((M.lam[(q, a)], colors[M.delta[(q, a)]]) for a in M.inputs),
            )
        new_colors = _canonicalize_signatures(sigs, states)
        old_blocks = len(set(colors.values()))
        new_blocks = len(set(new_colors.values()))
        colors = new_colors
        steps += 1
        if refine_steps is not None:
            if steps >= refine_steps or new_blocks == old_blocks:
                break
        else:
            if new_blocks == old_blocks:
                break
    return colors


def _quotient_from_colors(
    M: MealyMachine, colors: Mapping[int, int]
) -> Tuple[MealyMachine, Dict[int, int]]:
    states = tuple(sorted(colors))
    reps: Dict[int, int] = {}
    for q in states:
        reps.setdefault(colors[q], q)
    ordered_colors = sorted(reps)
    remap = {c: i for i, c in enumerate(ordered_colors)}
    state_to_new = {q: remap[colors[q]] for q in states}
    new_states = tuple(range(len(ordered_colors)))
    delta: Dict[Tuple[int, Any], int] = {}
    lam: Dict[Tuple[int, Any], Any] = {}
    for c in ordered_colors:
        q = reps[c]
        nc = remap[c]
        for a in M.inputs:
            delta[(nc, a)] = state_to_new[M.delta[(q, a)]]
            lam[(nc, a)] = M.lam[(q, a)]
    initial = tuple(sorted({state_to_new[q] for q in M.initial if q in state_to_new}))
    Mmin = MealyMachine(
        states=new_states,
        inputs=M.inputs,
        outputs=M.outputs,
        delta=delta,
        lam=lam,
        initial=initial,
    )
    return Mmin, state_to_new


def minimize_full_map(M: MealyMachine) -> Tuple[MealyMachine, Dict[int, int]]:
    states = reachable_states(M)
    colors = behavioral_colors(M, states, refine_steps=None)
    return _quotient_from_colors(M, colors)


def minimize_full(M: MealyMachine) -> MealyMachine:
    return minimize_full_map(M)[0]


def bounded_quotient_map(
    M: MealyMachine, input_steps: int
) -> Tuple[MealyMachine, Dict[int, int]]:
    """Quotient for external behavior on input words of length <= input_steps."""
    if input_steps < 0:
        raise ValueError("input_steps must be >= 0")
    states = reachable_states(M)
    colors = behavioral_colors(M, states, refine_steps=input_steps)
    return _quotient_from_colors(M, colors)


def bounded_quotient(M: MealyMachine, input_steps: int) -> MealyMachine:
    return bounded_quotient_map(M, input_steps)[0]


def machine_canonical_code(M: MealyMachine) -> Dict[str, Any]:
    """Structural code relying on canonical state labels 0..k-1."""
    inputs = sorted(M.inputs)
    outputs = sorted(M.outputs)
    out_idx = {o: i for i, o in enumerate(outputs)}
    states = tuple(sorted(M.states))
    if states != tuple(range(len(states))):
        raise ValueError("machine_canonical_code expects canonical states 0..k-1")
    init_flags = tuple(1 if q in M.initial else 0 for q in states)
    trans: List[Tuple[int, int]] = []
    for q in states:
        for a in inputs:
            trans.append((M.delta[(q, a)], out_idx[M.lam[(q, a)]]))
    return {
        "state_count": len(states),
        "input_count": len(inputs),
        "output_count": len(outputs),
        "init_flags": list(init_flags),
        "transitions": trans,
    }


def brute_canonical_code(M: MealyMachine, max_states: int = 5) -> Tuple[Any, ...]:
    """Canonical code as min over all state bijections (for tiny machines only)."""
    states = reachable_states(M)
    k = len(states)
    if k > max_states:
        raise ValueError(f"state count {k} exceeds max_states={max_states}")
    inputs = sorted(M.inputs)
    outputs = sorted(M.outputs)
    out_idx = {o: i for i, o in enumerate(outputs)}
    init_set = set(M.initial)
    best = None
    for perm in permutations(states):
        old_to_new = {old: new for new, old in enumerate(perm)}
        init_labels = tuple(sorted(old_to_new[q] for q in init_set))
        trans = []
        for old in perm:
            for a in inputs:
                trans.append(
                    (old_to_new[M.delta[(old, a)]], out_idx[M.lam[(old, a)]])
                )
        code = (k, len(inputs), len(outputs), init_labels, tuple(trans))
        if best is None or code < best:
            best = code
    assert best is not None
    return best


def distinguish_mealy_pair(
    M1: MealyMachine, q1: int, M2: MealyMachine, q2: int
) -> Tuple[Any, ...] | None:
    """Shortest word on which outputs from q1 (M1) and q2 (M2) differ.

    Returns None iff the two states are behaviorally equivalent (exact finite
    product-BFS; deterministic complete machines).
    """
    if M1.inputs != M2.inputs:
        raise ValueError("machines must share the same input alphabet")
    start = (q1, q2)
    parent: Dict[Tuple[int, int], Tuple[Tuple[int, int] | None, Any]] = {
        start: (None, None)
    }
    queue = deque([start])
    while queue:
        p1, p2 = queue.popleft()
        for a in M1.inputs:
            if M1.lam[(p1, a)] != M2.lam[(p2, a)]:
                path = []
                cur = (p1, p2)
                while parent[cur][0] is not None:
                    prev, inp = parent[cur]
                    path.append(inp)
                    cur = prev
                path.reverse()
                path.append(a)
                return tuple(path)
            nxt = (M1.delta[(p1, a)], M2.delta[(p2, a)])
            if nxt not in parent:
                parent[nxt] = ((p1, p2), a)
                queue.append(nxt)
    return None


def distinguish_states(M: MealyMachine, q1: int, q2: int) -> Tuple[Any, ...] | None:
    return distinguish_mealy_pair(M, q1, M, q2)


def replay_matches(
    M: MealyMachine,
    Mmin: MealyMachine,
    state_to_class: Mapping[int, int],
    max_word_len: int,
) -> Tuple[int, List[Dict[str, Any]]]:
    """Replay original vs minimized behavior on all words up to max_word_len."""
    checks = 0
    failures: List[Dict[str, Any]] = []
    inputs = tuple(M.inputs)
    for length in range(max_word_len + 1):
        for word in product(inputs, repeat=length):
            checks += 1
            for q in M.states:
                if q not in state_to_class:
                    continue
                got = M.run(q, word)
                exp = Mmin.run(state_to_class[q], word)
                if got != exp:
                    failures.append(
                        {"state": q, "word": list(word), "got": list(got), "expected": list(exp)}
                    )
    return checks, failures


# ---------------------------------------------------------------------------
# Two-port block transducers (current-edge readout convention)
# ---------------------------------------------------------------------------

@dataclass
class PortMachine:
    states: Tuple[int, ...]
    delta: Dict[Tuple[int, Tuple[int, int]], int]
    out: Dict[int, Tuple[int, int]]
    initial: Tuple[int, ...]
    boundary: str = "open"
    output_convention: str = "current_edge_before_update"

    def __post_init__(self) -> None:
        for q in self.states:
            if q not in self.out:
                raise ValueError("missing output readout")
            for u in INPUT_BITS:
                if (q, u) not in self.delta:
                    raise ValueError(f"missing transition at {(q, u)}")
                if self.delta[(q, u)] not in self.states:
                    raise ValueError("delta target not in states")
        for q in self.initial:
            if q not in self.states:
                raise ValueError("initial state not in states")

    def to_mealy(self) -> MealyMachine:
        inputs = INPUT_BITS
        outputs = tuple(sorted(set(self.out.values())))
        lam = {(q, u): self.out[q] for q in self.states for u in inputs}
        return MealyMachine(
            states=self.states,
            inputs=inputs,
            outputs=outputs,
            delta=dict(self.delta),
            lam=lam,
            initial=self.initial,
        )


def ca_port_machine(rule: int, width: int) -> PortMachine:
    """Open width-w ECA block in current-edge output convention."""
    if width < 1:
        raise ValueError("width >= 1 required")
    states = tuple(range(1 << width))
    delta: Dict[Tuple[int, Tuple[int, int]], int] = {}
    out: Dict[int, Tuple[int, int]] = {}
    for q in states:
        xs = row_bits(q, width)
        out[q] = (xs[0], xs[width - 1])
        for u in INPUT_BITS:
            delta[(q, u)] = eca_step(rule, width, q, u[0], u[1])
    return PortMachine(states=states, delta=delta, out=out, initial=states)


def ca_mealy_machine(rule: int, width: int, convention: str = "current") -> MealyMachine:
    if convention == "current":
        return ca_port_machine(rule, width).to_mealy()
    if convention == "next":
        base = ca_port_machine(rule, width)
        lam: Dict[Tuple[int, Tuple[int, int]], Tuple[int, int]] = {}
        for q in base.states:
            for u in INPUT_BITS:
                nq = base.delta[(q, u)]
                xs = row_bits(nq, width)
                lam[(q, u)] = (xs[0], xs[width - 1])
        outputs = tuple(sorted(set(lam.values())))
        return MealyMachine(
            states=base.states,
            inputs=INPUT_BITS,
            outputs=outputs,
            delta=dict(base.delta),
            lam=lam,
            initial=base.initial,
        )
    raise ValueError("convention must be 'current' or 'next'")


def _port_from_minimized_mealy(Mmin: MealyMachine) -> PortMachine:
    out: Dict[int, Tuple[int, int]] = {}
    for q in Mmin.states:
        vals = {Mmin.lam[(q, u)] for u in Mmin.inputs}
        if len(vals) != 1:
            raise ValueError("quotient output still depends on input; not a port readout")
        out[q] = next(iter(vals))
    return PortMachine(
        states=Mmin.states,
        delta=dict(Mmin.delta),
        out=out,
        initial=Mmin.initial,
        boundary="open",
        output_convention="current_edge_before_update",
    )


def minimize_full_port(P: PortMachine) -> Tuple[PortMachine, Dict[int, int]]:
    Mmin, state_to_class = minimize_full_map(P.to_mealy())
    return _port_from_minimized_mealy(Mmin), state_to_class


def horizon_quotient_port(P: PortMachine, T: int) -> Tuple[PortMachine, Dict[int, int]]:
    """Quotient for observations y_0,...,y_T under T boundary-input steps.

    For current-edge readout, this equals Mealy equivalence for input words of
    length <= T+1 (H = T+1).
    """
    if T < 0:
        raise ValueError("T >= 0 required")
    Mmin, state_to_class = bounded_quotient_map(P.to_mealy(), T + 1)
    return _port_from_minimized_mealy(Mmin), state_to_class


def port_trace(P: PortMachine, q: int, word: Sequence[Tuple[int, int]]) -> Tuple[Tuple[int, int], ...]:
    """Trace y_0,...,y_L for input word u_0,...,u_{L-1}."""
    cur = q
    trace = [P.out[cur]]
    for u in word:
        cur = P.delta[(cur, tuple(u))]
        trace.append(P.out[cur])
    return tuple(trace)


def port_final(P: PortMachine, q: int, word: Sequence[Tuple[int, int]]) -> int:
    cur = q
    for u in word:
        cur = P.delta[(cur, tuple(u))]
    return cur


def slab_behavior(P: PortMachine, q: int, word: Sequence[Tuple[int, int]]) -> Tuple[Tuple[Tuple[int, int], ...], int]:
    return port_trace(P, q, word), port_final(P, q, word)


# ---------------------------------------------------------------------------
# Spatial composition and feedback
# ---------------------------------------------------------------------------

def compose_spatial(A: PortMachine, B: PortMachine) -> PortMachine:
    """Glue A (left) and B (right) at their shared interface.

    Current-edge readout makes the gluing instantaneous: A's right boundary
    input is B's left edge output and B's left boundary input is A's right
    edge output.  External ports are A.left and B.right.
    """
    a_pos = {q: i for i, q in enumerate(A.states)}
    b_pos = {q: i for i, q in enumerate(B.states)}
    nb = len(B.states)
    states = tuple(range(len(A.states) * nb))

    def idx(i: int, j: int) -> int:
        return i * nb + j

    delta: Dict[Tuple[int, Tuple[int, int]], int] = {}
    out: Dict[int, Tuple[int, int]] = {}
    for i, qa in enumerate(A.states):
        for j, qb in enumerate(B.states):
            s = idx(i, j)
            yla, yra = A.out[qa]
            ylb, yrb = B.out[qb]
            out[s] = (yla, yrb)
            for u in INPUT_BITS:
                ul, ur = u
                na = A.delta[(qa, (ul, ylb))]
                nb_state = B.delta[(qb, (yra, ur))]
                delta[(s, u)] = idx(a_pos[na], b_pos[nb_state])
    initial = tuple(
        sorted(
            {
                idx(a_pos[qa], b_pos[qb])
                for qa in A.initial
                for qb in B.initial
            }
        )
    )
    return PortMachine(states=states, delta=delta, out=out, initial=initial)


@dataclass
class ClosedSeqMachine:
    states: Tuple[int, ...]
    out: Dict[int, Tuple[int, int]]
    nxt: Dict[int, int]
    initial: Tuple[int, ...]

    def trace(self, q: int, steps: int) -> Tuple[Tuple[int, int], ...]:
        cur = q
        seq = [self.out[cur]]
        for _ in range(steps):
            cur = self.nxt[cur]
            seq.append(self.out[cur])
        return tuple(seq)


def close_ring_port(P: PortMachine) -> ClosedSeqMachine:
    """Close both external boundary ports into a ring (u_L=y_R, u_R=y_L)."""
    nxt = {}
    for q in P.states:
        yl, yr = P.out[q]
        nxt[q] = P.delta[(q, (yr, yl))]
    return ClosedSeqMachine(
        states=P.states, out=dict(P.out), nxt=nxt, initial=P.initial
    )


def minimize_closed_map(M: ClosedSeqMachine) -> Tuple[ClosedSeqMachine, Dict[int, int]]:
    """Behavioral quotient of a no-input output sequence machine."""
    states = tuple(sorted(M.states))
    colors = {q: 0 for q in states}
    while True:
        sigs = {q: (colors[q], M.out[q], colors[M.nxt[q]]) for q in states}
        new_colors = _canonicalize_signatures(sigs, states)
        old_blocks = len(set(colors.values()))
        new_blocks = len(set(new_colors.values()))
        colors = new_colors
        if new_blocks == old_blocks:
            break
    reps: Dict[int, int] = {}
    for q in states:
        reps.setdefault(colors[q], q)
    ordered = sorted(reps)
    remap = {c: i for i, c in enumerate(ordered)}
    state_to_new = {q: remap[colors[q]] for q in states}
    out = {}
    nxt = {}
    for c in ordered:
        q = reps[c]
        nc = remap[c]
        out[nc] = M.out[q]
        nxt[nc] = state_to_new[M.nxt[q]]
    initial = tuple(sorted({state_to_new[q] for q in M.initial if q in state_to_new}))
    Mmin = ClosedSeqMachine(
        states=tuple(range(len(ordered))), out=out, nxt=nxt, initial=initial
    )
    return Mmin, state_to_new


def ring_step(rule: int, width: int, q: int) -> int:
    xs = row_bits(q, width)
    out = []
    for i in range(width):
        left = xs[(i - 1) % width]
        center = xs[i]
        right = xs[(i + 1) % width]
        out.append(eca_bit(rule, left, center, right))
    return bits_to_row(out)


def ring_trace(rule: int, width: int, q: int, steps: int) -> Tuple[Tuple[int, int], ...]:
    cur = q
    out = []
    for _ in range(steps + 1):
        xs = row_bits(cur, width)
        out.append((xs[0], xs[width - 1]))
        cur = ring_step(rule, width, cur)
    return tuple(out)


# ---------------------------------------------------------------------------
# Temporal cascade (time-slab composition)
# ---------------------------------------------------------------------------

def cascade_trace(
    P: PortMachine, q: int, word: Sequence[Tuple[int, int]], T1: int
) -> Tuple[Tuple[int, int], ...]:
    """Concatenate slab 1 (T1 steps) and slab 2 (remaining steps), dropping the
    duplicated boundary observation y_{T1}."""
    word = tuple(word)
    if T1 < 0 or T1 > len(word):
        raise ValueError("T1 must be in [0, len(word)]")
    prefix = word[:T1]
    suffix = word[T1:]
    tr1 = port_trace(P, q, prefix)
    q1 = port_final(P, q, prefix)
    tr2 = port_trace(P, q1, suffix)
    return tr1 + tr2[1:]


def slab_handoff_colors(P: PortMachine, T: int) -> Dict[int, int]:
    """Equivalence classes for a T-step slab exposing (trace y_0..y_T, final state).

    C_0(q) = identity of q; C_{t+1}(q) = (out(q), tuple(C_t(delta(q,u)) for u)).
    By induction, equal C_T iff for every input word of length T both the trace
    and the final physical state coincide.
    """
    if T < 0:
        raise ValueError("T >= 0 required")
    states = tuple(sorted(P.states))
    # Identity colors for the final-state boundary condition.
    colors = {q: i for i, q in enumerate(states)}
    for _ in range(T):
        sigs = {}
        for q in states:
            sigs[q] = (
                P.out[q],
                tuple(colors[P.delta[(q, u)]] for u in INPUT_BITS),
            )
        unique = sorted(set(sigs.values()))
        # Preserve initial identity-independent canonical order via signatures.
        id_map = {sig: i for i, sig in enumerate(unique)}
        colors = {q: id_map[sigs[q]] for q in states}
    return colors


# ---------------------------------------------------------------------------
# Cost accounting (explicit declared encoding; keep components separate)
# ---------------------------------------------------------------------------

def declared_cost_vector(
    state_count: int,
    input_alphabet_symbols: int,
    distinct_output_symbols: int,
    input_port_bits_per_step: int,
    output_port_bits_per_step: int,
    physical_state_space: int | None = None,
    rule: int | None = None,
    width: int | None = None,
    clock_bits: int = 0,
    supplied_clock_bits: int = 0,
) -> Dict[str, Any]:
    """Cost tuple under the declared dense-table encoding.

    Encoding declaration: dense explicit transition table indexed by (state,
    input symbol) storing fixed-width next-state indices (ceil_log2(q) bits per
    entry), plus a dense output-readout table storing fixed-width output-symbol
    indices (ceil_log2(|Y_distinct|) bits per state).  If a minimized quotient
    is used to replace a physical state space of size `physical_state_space`,
    an encoder table mapping each physical state to a quotient class costs
    physical_state_space * ceil_log2(q) bits; it is 0 when q equals the
    physical state space (identity encoding).
    """
    state_bits = ceil_log2(state_count)
    output_symbol_bits = ceil_log2(distinct_output_symbols)
    transition_entries = state_count * input_alphabet_symbols
    output_entries = state_count
    transition_table_bits = transition_entries * state_bits
    output_table_bits = output_entries * output_symbol_bits
    encoder_table_bits = 0
    if physical_state_space is not None and state_count < physical_state_space:
        encoder_table_bits = physical_state_space * state_bits
    return {
        "state_count": state_count,
        "state_bits": state_bits,
        "input_alphabet_symbols": input_alphabet_symbols,
        "input_symbol_bits": ceil_log2(input_alphabet_symbols),
        "distinct_output_symbols": distinct_output_symbols,
        "output_symbol_bits": output_symbol_bits,
        "input_port_bits_per_step": input_port_bits_per_step,
        "output_port_bits_per_step": output_port_bits_per_step,
        "external_interface_bits_per_step": input_port_bits_per_step
        + output_port_bits_per_step,
        "transition_entries": transition_entries,
        "output_entries": output_entries,
        "transition_table_bits": transition_table_bits,
        "output_table_bits": output_table_bits,
        "program_bits_declared_dense_table": transition_table_bits
        + output_table_bits,
        "encoder_table_bits": encoder_table_bits,
        "physical_state_space": physical_state_space,
        "clock_bits": clock_bits,
        "supplied_clock_bits": supplied_clock_bits,
        "rule_program_bits_uniform": (
            8 + ceil_log2(width) if rule is not None and width is not None else None
        ),
    }


def block_cost_vector(
    P: PortMachine,
    width: int,
    rule: int | None = None,
    clock_bits: int = 0,
    supplied_clock_bits: int = 0,
) -> Dict[str, Any]:
    outputs = set(P.out.values())
    return declared_cost_vector(
        state_count=len(P.states),
        input_alphabet_symbols=len(INPUT_BITS),
        distinct_output_symbols=len(outputs),
        input_port_bits_per_step=2,
        output_port_bits_per_step=2,
        physical_state_space=1 << width,
        rule=rule,
        width=width,
        clock_bits=clock_bits,
        supplied_clock_bits=supplied_clock_bits,
    )
