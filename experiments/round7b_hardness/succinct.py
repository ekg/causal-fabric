"""Succinctly described Boolean circuits and small exact expansion checks.

A succinct circuit is given by a small *descriptor* Boolean circuit ``D`` on
``m`` address bits.  For each address ``j in {0,...,S-1}`` with ``S = 2^m``,
``D(j)`` returns a bit string encoding the type and input references of gate
``j`` of an implicit circuit of size ``S``.  Expanding ``D`` to the explicit
circuit and evaluating it takes time exponential in ``m`` in the worst case.

The module implements:

* descriptor circuits with multiple output wires;
* a truth-table-to-circuit synthesizer used to build small test descriptors;
* bounded expansion and evaluation for small ``S`` (cap enforced);
* exact comparison against direct evaluation on verified small instances.

General succinct CVP is used only as a cited external EXPTIME-complete problem;
the finite checks here validate the encoding and expansion implementation.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional, Sequence, Tuple

from . import circuits as cc


KIND_CODES = {
    "NOT": 0,
    "COPY": 1,
    "AND": 2,
    "OR": 3,
    "NAND": 4,
    "XOR": 5,
}
CODE_KINDS = {value: key for key, value in KIND_CODES.items()}


def ceil_log2(n: int) -> int:
    if n <= 1:
        return 0
    return (n - 1).bit_length()


@dataclass(frozen=True)
class DescriptorCircuit:
    address_bits: int
    circuit: cc.Circuit
    output_wires: Tuple[int, ...]

    def evaluate(self, address: int) -> Tuple[int, ...]:
        if not 0 <= address < (1 << self.address_bits):
            raise IndexError(address)
        bits = tuple((address >> i) & 1 for i in range(self.address_bits))
        values = cc.eval_circuit_all(self.circuit, bits)
        return tuple(values[w] & 1 for w in self.output_wires)


@dataclass(frozen=True)
class SuccinctCircuit:
    descriptor: DescriptorCircuit
    n_inputs: int

    @property
    def address_bits(self) -> int:
        return self.descriptor.address_bits

    @property
    def n_gates(self) -> int:
        return 1 << self.address_bits

    @property
    def wire_bits(self) -> int:
        return max(1, ceil_log2(self.n_inputs + self.n_gates))

    @property
    def descriptor_bits(self) -> int:
        return 3 + 2 * self.wire_bits


def synthesize_truth_table_circuit(
    table: Sequence[int], m: int, base: cc.Circuit
) -> Tuple[int, List[cc.Gate]]:
    """Append gates to ``base`` computing a truth table over ``m`` address bits.

    Returns ``(output_wire, new_gates)`` where ``output_wire`` refers to the
    base circuit plus ``new_gates``.  Requires ``m >= 1`` so constant 0/1
    wires can be derived from the first address bit using XOR/NOT.
    """
    if m < 1:
        raise ValueError("synthesizer requires at least one address bit")
    if len(table) != 1 << m:
        raise ValueError("truth table length mismatch")
    # Build on top of the base circuit's gates.
    gates: List[cc.Gate] = list(base.gates)
    offset = base.n_inputs

    def add_gate(kind: str, a: int, b: int = -1) -> int:
        gate = cc.Gate(kind, a, b)
        gates.append(gate)
        return offset + len(gates) - 1

    # Base inputs are wires 0..m-1 (LSB-first address bits).
    zero = add_gate("XOR", 0, 0)
    one = add_gate("NOT", zero)

    def build(level: int, subtable: Sequence[int]) -> int:
        # level indexes the remaining address wires level..m-1.
        if all(v == subtable[0] for v in subtable):
            return one if subtable[0] else zero
        if level >= m:
            return one if subtable[0] else zero
        half = len(subtable) // 2
        low = build(level + 1, subtable[:half])
        high = build(level + 1, subtable[half:])
        # Table index is the address with wire 0 as least-significant bit;
        # splitting a table in half fixes the most-significant remaining wire.
        var = m - 1 - level
        not_var = add_gate("NOT", var)
        t0 = add_gate("AND", not_var, low)
        t1 = add_gate("AND", var, high)
        return add_gate("OR", t0, t1)

    output = build(0, table)
    return output, gates[base.n_gates :]


def build_descriptor_from_table(
    gate_table: Sequence[Tuple[str, int, int]],
    n_inputs: int,
    address_bits: int,
) -> SuccinctCircuit:
    """Build a descriptor circuit from an explicit finite gate table.

    ``gate_table[j] = (kind, a, b)`` for ``j in 0..2^address_bits-1``.
    The returned ``SuccinctCircuit`` is a small explicit circuit reducing
    (for small sizes) to the same gate list; it is used only for bounded
    verification of the expansion pipeline.
    """
    if address_bits < 1:
        raise ValueError("address_bits must be at least 1")
    s = 1 << address_bits
    if len(gate_table) != s:
        raise ValueError("gate table must have 2^address_bits entries")
    wire_bits = max(1, ceil_log2(n_inputs + s))
    kind_bits = 3
    n_desc_bits = kind_bits + 2 * wire_bits

    # Encode every descriptor's bits, then synthesize one output bit per bit
    # position as a truth table over the address bits.
    encoded: List[Tuple[int, ...]] = []
    for kind, a, b in gate_table:
        if kind not in KIND_CODES:
            raise ValueError(f"unsupported kind {kind}")
        code = KIND_CODES[kind]
        bits: List[int] = []
        for i in range(kind_bits):
            bits.append((code >> i) & 1)
        for i in range(wire_bits):
            bits.append((a >> i) & 1)
        for i in range(wire_bits):
            bits.append((b >> i) & 1)
        encoded.append(tuple(bits))

    base = cc.Circuit(address_bits, tuple())
    all_gates: List[cc.Gate] = []
    output_wires: List[int] = []
    # Build incrementally on an accumulating circuit.
    current_circuit = base
    for bit_pos in range(n_desc_bits):
        table = [encoded[addr][bit_pos] for addr in range(s)]
        out_wire, new_gates = synthesize_truth_table_circuit(
            table, address_bits, current_circuit
        )
        # synthesize_truth_table_circuit returned gates appended to current;
        # its output wire indices are in current_circuit.n_inputs + len(new).
        current_circuit = cc.Circuit(
            address_bits, tuple(current_circuit.gates) + tuple(new_gates)
        )
        # Re-base output wire is already an index into current_circuit values.
        output_wires.append(out_wire)

    current_circuit.validate()
    descriptor = DescriptorCircuit(
        address_bits=address_bits,
        circuit=current_circuit,
        output_wires=tuple(output_wires),
    )
    return SuccinctCircuit(descriptor=descriptor, n_inputs=n_inputs)


def decode_descriptor_bits(
    bits: Sequence[int], wire_bits: int
) -> Tuple[str, int, int]:
    if len(bits) != 3 + 2 * wire_bits:
        raise ValueError("descriptor bit length mismatch")
    code = sum((bits[i] & 1) << i for i in range(3))
    if code not in CODE_KINDS:
        raise ValueError(f"invalid gate code {code}")
    a = sum((bits[3 + i] & 1) << i for i in range(wire_bits))
    b = sum((bits[3 + wire_bits + i] & 1) << i for i in range(wire_bits))
    return CODE_KINDS[code], a, b


def expand_succinct(
    succinct: SuccinctCircuit, size_cap: int = 64
) -> cc.Circuit:
    """Expand a succinct circuit to an explicit ``Circuit`` (bounded size)."""
    s = succinct.n_gates
    if s > size_cap:
        raise ValueError(f"explicit expansion S={s} exceeds cap {size_cap}")
    wire_bits = succinct.wire_bits
    gates: List[cc.Gate] = []
    for j in range(s):
        bits = succinct.descriptor.evaluate(j)
        kind, a, b = decode_descriptor_bits(bits, wire_bits)
        if kind in ("NOT", "COPY"):
            b = -1
        gate = cc.Gate(kind, a, b)
        gates.append(gate)
    circuit = cc.Circuit(succinct.n_inputs, tuple(gates))
    circuit.validate()
    return circuit


def eval_succinct(
    succinct: SuccinctCircuit,
    inputs: Sequence[int],
    size_cap: int = 64,
) -> int:
    circuit = expand_succinct(succinct, size_cap=size_cap)
    return cc.eval_circuit(circuit, inputs)


def eval_succinct_direct(
    succinct: SuccinctCircuit, inputs: Sequence[int]
) -> int:
    """Direct recursive evaluation without materializing all gates.

    For small ``S`` only (bounded by caller); evaluates the last gate using
    memoization over gate indices.  Used as an independent cross-check on
    ``expand_succinct`` results.
    """
    if len(inputs) != succinct.n_inputs:
        raise ValueError("input length mismatch")
    wire_bits = succinct.wire_bits
    memo: Dict[int, int] = {}

    def wire_value(ref: int) -> int:
        if ref < succinct.n_inputs:
            return int(inputs[ref]) & 1
        gate_idx = ref - succinct.n_inputs
        if gate_idx in memo:
            return memo[gate_idx]
        bits = succinct.descriptor.evaluate(gate_idx)
        kind, a, b = decode_descriptor_bits(bits, wire_bits)
        if kind in ("NOT", "COPY"):
            gate = cc.Gate(kind, a, -1)
        else:
            gate = cc.Gate(kind, a, b)
        # Reference validity is checked by the explicit expansion; direct
        # recursion assumes a valid topological descriptor.
        if a >= succinct.n_inputs + gate_idx or (
            gate.arity() == 2 and b >= succinct.n_inputs + gate_idx
        ):
            raise ValueError("non-topological descriptor reference")
        av = wire_value(a)
        bv = wire_value(b) if gate.arity() == 2 else 0
        value = cc._gate_value(gate, av, bv)
        memo[gate_idx] = value
        return value

    return wire_value(succinct.n_inputs + succinct.n_gates - 1)
