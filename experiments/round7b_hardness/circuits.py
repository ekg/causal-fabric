"""Boolean circuits, direct evaluation, and a circuit-to-TM compiler.

The circuit model is a topological single-output Boolean circuit with
unbounded fan-out, NOT/COPY unary gates and binary AND/OR/NAND/XOR gates.
``circuit_to_tm`` compiles a circuit and its input layout into a
deterministic single-tape Turing machine whose straight-line transition
program reads the input bits and writes each gate value to a fixed tape cell.
Composing with ``ca_core.tm_ca_*`` turns the circuit into a radius-one q-ary
CA prediction instance.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional, Sequence, Tuple

from . import ca_core as ca


GATE_KINDS = ("NOT", "COPY", "AND", "OR", "NAND", "XOR")


@dataclass(frozen=True)
class Gate:
    kind: str
    a: int
    b: int = -1

    def arity(self) -> int:
        return 1 if self.kind in ("NOT", "COPY") else 2


@dataclass(frozen=True)
class Circuit:
    n_inputs: int
    gates: Tuple[Gate, ...]

    def validate(self) -> None:
        if self.n_inputs < 0:
            raise ValueError("n_inputs must be non-negative")
        for j, gate in enumerate(self.gates):
            if gate.kind not in GATE_KINDS:
                raise ValueError(f"unknown gate kind {gate.kind}")
            limit = self.n_inputs + j
            if not 0 <= gate.a < limit:
                raise ValueError(f"gate {j} input a={gate.a} not earlier than {limit}")
            if gate.arity() == 2:
                if not 0 <= gate.b < limit:
                    raise ValueError(
                        f"gate {j} input b={gate.b} not earlier than {limit}"
                    )
            elif gate.b != -1:
                raise ValueError("unary gate must have b=-1")

    @property
    def n_gates(self) -> int:
        return len(self.gates)

    @property
    def n_wires(self) -> int:
        return self.n_inputs + self.n_gates


def circuit_from_spec(
    n_inputs: int,
    specs: Sequence[Tuple[str, int, Optional[int]]],
) -> Circuit:
    gates = []
    for kind, a, b in specs:
        gates.append(Gate(kind, int(a), -1 if b is None else int(b)))
    circuit = Circuit(n_inputs, tuple(gates))
    circuit.validate()
    return circuit


def _gate_value(gate: Gate, a_val: int, b_val: int) -> int:
    a_val &= 1
    b_val &= 1
    if gate.kind == "NOT":
        return 1 - a_val
    if gate.kind == "COPY":
        return a_val
    if gate.kind == "AND":
        return a_val & b_val
    if gate.kind == "OR":
        return a_val | b_val
    if gate.kind == "NAND":
        return 1 - (a_val & b_val)
    if gate.kind == "XOR":
        return a_val ^ b_val
    raise ValueError(gate.kind)


def eval_circuit_all(circuit: Circuit, inputs: Sequence[int]) -> Tuple[int, ...]:
    circuit.validate()
    if len(inputs) != circuit.n_inputs:
        raise ValueError("input length mismatch")
    values = [int(v) & 1 for v in inputs]
    for j, gate in enumerate(circuit.gates):
        base = circuit.n_inputs
        a_val = values[gate.a]
        b_val = values[gate.b] if gate.arity() == 2 else 0
        values.append(_gate_value(gate, a_val, b_val))
    return tuple(values)


def eval_circuit(circuit: Circuit, inputs: Sequence[int]) -> int:
    if circuit.n_gates == 0:
        raise ValueError("circuit has no gates")
    return eval_circuit_all(circuit, inputs)[-1]


# ---------------------------------------------------------------------------
# Straight-line TM compiler for circuit evaluation
# ---------------------------------------------------------------------------


class _TMBuilder:
    def __init__(self, n_symbols: int = 2) -> None:
        self.n_symbols = n_symbols
        self.delta: Dict[Tuple[int, int], Tuple[int, int, int]] = {}
        self.n_states = 0

    def new_state(self) -> int:
        state = self.n_states
        self.n_states += 1
        return state

    def add_trans(
        self, state: int, sym: int, next_state: int, write_sym: int, move: int
    ) -> None:
        self.delta[(state, sym)] = (next_state, write_sym, move)

    def add_move_chain(
        self, start_pos: int, end_pos: int, next_state: int
    ) -> int:
        """Return a state entered at ``start_pos`` that moves to ``end_pos``.

        Each state copies its symbol unchanged and moves one cell in the
        direction of ``end_pos``.  ``next_state`` must be entered with the
        head at ``end_pos``.
        """
        if start_pos == end_pos:
            return next_state
        direction = 1 if end_pos > start_pos else -1
        cur = next_state
        pos = end_pos - direction
        while True:
            state = self.new_state()
            for sym in range(self.n_symbols):
                self.add_trans(state, sym, cur, sym, direction)
            if pos == start_pos:
                return state
            cur = state
            pos -= direction

    def add_read_state(
        self,
        read_pos: int,
        target_pos: int,
        continuation_by_symbol: Dict[int, int],
    ) -> int:
        """Return a read state at ``read_pos`` branching to move chains.

        For each symbol ``s`` the transition preserves ``s``, moves zero, and
        enters a chain from ``read_pos`` to ``target_pos`` ending at
        ``continuation_by_symbol[s]`` (which must expect the head at
        ``target_pos``).
        """
        chains = {
            s: self.add_move_chain(read_pos, target_pos, continuation_by_symbol[s])
            for s in range(self.n_symbols)
        }
        state = self.new_state()
        for s in range(self.n_symbols):
            self.add_trans(state, s, chains[s], s, 0)
        return state

    def add_write_state(self, output_value: int, post_state: int) -> int:
        """Return a state at the write position writing ``output_value``."""
        state = self.new_state()
        for sym in range(self.n_symbols):
            self.add_trans(state, sym, post_state, output_value & 1, 0)
        return state


@dataclass(frozen=True)
class CompiledCircuitTM:
    circuit: Circuit
    tm: ca.TM
    tape_length: int
    output_pos: int
    start_head: int
    start_state: int
    steps_to_halt: int
    n_rules: int
    q_ca: int

    def initial_tape(self, inputs: Sequence[int]) -> Tuple[int, ...]:
        if len(inputs) != self.circuit.n_inputs:
            raise ValueError("input length mismatch")
        return tuple(int(v) & 1 for v in inputs) + (0,) * self.circuit.n_gates

    def initial_ca_row(self, inputs: Sequence[int]) -> Tuple[int, ...]:
        tape = self.initial_tape(inputs)
        return ca.encode_tm_config(
            tape, self.start_head, self.start_state, self.tm
        )


def circuit_to_tm(circuit: Circuit) -> CompiledCircuitTM:
    """Compile a circuit to a straight-line deterministic TM.

    Tape layout: input wires at positions ``0..n_inputs-1`` and gate values
    at positions ``n_inputs..n_inputs+n_gates-1`` (initialised to 0).
    Each gate reads its inputs by moving the head to their fixed tape cells,
    computes the Boolean output in the finite control, and writes the result
    to the gate's cell.  All transitions are defined on both tape symbols so
    the compiled TM is total.
    """
    circuit.validate()
    if circuit.n_gates == 0:
        raise ValueError("circuit has no gates to evaluate")

    builder = _TMBuilder(n_symbols=2)
    halt_state = builder.new_state()
    for sym in range(2):
        builder.add_trans(halt_state, sym, halt_state, sym, 0)

    base = circuit.n_inputs
    # State entered at the first input position of the *next* gate, and the
    # position at which that state expects the head.
    next_entry_state = halt_state
    next_entry_pos = base + circuit.n_gates - 1  # output position of last gate

    entries: Dict[int, int] = {}
    first_input_positions: Dict[int, int] = {}

    for j in range(circuit.n_gates - 1, -1, -1):
        gate = circuit.gates[j]
        out_pos = base + j
        pa = gate.a
        pb = gate.b if gate.arity() == 2 else -1
        first_input_positions[j] = pa

        post_state = builder.add_move_chain(out_pos, next_entry_pos, next_entry_state)

        if gate.arity() == 1:
            write_states = {
                a_val: builder.add_write_state(
                    _gate_value(gate, a_val, 0), post_state
                )
                for a_val in (0, 1)
            }
            entry = builder.add_read_state(pa, out_pos, write_states)
        else:
            write_states = {
                (a_val, b_val): builder.add_write_state(
                    _gate_value(gate, a_val, b_val), post_state
                )
                for a_val in (0, 1)
                for b_val in (0, 1)
            }
            read_b_states = {
                a_val: builder.add_read_state(
                    pb,
                    out_pos,
                    {
                        0: write_states[(a_val, 0)],
                        1: write_states[(a_val, 1)],
                    },
                )
                for a_val in (0, 1)
            }
            entry = builder.add_read_state(
                pa, pb, {0: read_b_states[0], 1: read_b_states[1]}
            )
        entries[j] = entry
        next_entry_state = entry
        next_entry_pos = pa

    tape_length = base + circuit.n_gates
    if tape_length < 2:
        raise ValueError("compiled circuit tape must have length at least 2")
    start_state = entries[0]
    start_head = first_input_positions[0]
    tm = ca.TM(
        n_symbols=2,
        n_states=builder.n_states,
        delta=dict(builder.delta),
        start_state=start_state,
        halt_states=frozenset({halt_state}),
    )
    tm.validate()

    # The straight-line program has branch-independent path lengths; find the
    # halt time on a representative input with a generous dynamic cap.
    tape0 = [0] * tape_length
    head = start_head
    state = start_state
    step_cap = 64 * (circuit.n_gates + 1) * (tape_length + 1) + 256
    steps_to_halt: Optional[int] = None
    if state in tm.halt_states:
        steps_to_halt = 0
    else:
        for step_idx in range(1, step_cap + 1):
            head, state = ca._tm_step(tm, tape0, head, state)
            if state in tm.halt_states:
                steps_to_halt = step_idx
                break
    if steps_to_halt is None:
        raise RuntimeError("compiled circuit TM did not halt within dynamic bound")
    q_ca = ca.tm_ca_alphabet_size(tm)
    return CompiledCircuitTM(
        circuit=circuit,
        tm=tm,
        tape_length=tape_length,
        output_pos=base + circuit.n_gates - 1,
        start_head=start_head,
        start_state=start_state,
        steps_to_halt=steps_to_halt,
        n_rules=len(tm.delta),
        q_ca=q_ca,
    )


def run_compiled_circuit_tm(
    compiled: CompiledCircuitTM, inputs: Sequence[int]
) -> Tuple[int, int]:
    """Run the compiled TM to its halt time; return (output_bit, actual_steps)."""
    tape = list(compiled.initial_tape(inputs))
    head = compiled.start_head
    state = compiled.start_state
    steps = 0
    if state in compiled.tm.halt_states:
        return tape[compiled.output_pos] & 1, 0
    for step_idx in range(1, compiled.steps_to_halt + 2):
        head, state = ca._tm_step(compiled.tm, tape, head, state)
        if state in compiled.tm.halt_states:
            steps = step_idx
            return tape[compiled.output_pos] & 1, steps
    raise RuntimeError("compiled TM failed to reach halt")


def run_compiled_circuit_ca(
    compiled: CompiledCircuitTM,
    inputs: Sequence[int],
    use_table: bool = True,
    table: Optional[Sequence[int]] = None,
) -> int:
    """Run the compiled q-ary CA for the compiled halt time and decode output."""
    row, _q = ca.simulate_tm_ca(
        compiled.tm,
        compiled.initial_tape(inputs),
        compiled.start_head,
        compiled.start_state,
        compiled.steps_to_halt,
        use_table=use_table,
        table=table,
    )
    return ca.tape_symbol_of_ca_symbol(row[compiled.output_pos], compiled.tm)
