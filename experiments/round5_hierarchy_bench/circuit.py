"""Exact hash-consed Boolean circuit DAGs for CA block/ring transducers.

Gate types: INPUT, CONST, NOT, XOR, AND, RULE3.  RULE3 is an exact 3-input
lookup gate whose 16-bit truth table is stored in a shared per-program rule
library.  The compiler can optionally simplify exact constants, single-input
literals, and GF(2)/affine local rules into NOT/XOR of inputs; the unrolled
baseline disables both simplification and hash-consing.

All size numbers are declared serialization counts:
  * 3-bit opcode per node;
  * child references use a fixed width ``ceil(log2(max(1, node_count)))``;
  * INPUT nodes store a wire index of width ``ceil(log2(max(1, n_inputs)))``;
  * CONST nodes store 1 value bit;
  * RULE3 nodes store a rule-library index of width
    ``ceil(log2(max(1, distinct_rules)))`` and the rule library stores 16 bits
    per distinct rule (once per program);
  * external port tables store a direction bit and an index into the public
    port list for each external input/output port.
Runtime is reported separately in exact node/gate evaluations and in measured
wall-clock microseconds.
"""

from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Dict, List, Optional, Sequence, Set, Tuple

from . import ca


def ceil_log2(n: int) -> int:
    if n <= 0:
        return 0
    return (n - 1).bit_length()


@dataclass(frozen=True)
class Gate:
    id: int
    op: str
    children: Tuple[int, ...] = ()
    rule: int = 0
    input_index: int = -1
    const: int = 0


class CircuitBuilder:
    def __init__(self, dedupe: bool = True, simplify: bool = True) -> None:
        self.nodes: List[Gate] = []
        self._index: Dict[Tuple, int] = {}
        self.dedupe = dedupe
        self.simplify = simplify
        self.input_names: List[str] = []
        self.input_nodes: List[int] = []
        self._const_nodes: Dict[int, int] = {}

    def _new(self, op: str, children=(), rule=0, input_index=-1, const=0) -> int:
        key = None
        if self.dedupe:
            key = (op, tuple(children), rule, input_index, const)
            if key in self._index:
                return self._index[key]
        nid = len(self.nodes)
        self.nodes.append(Gate(nid, op, tuple(children), rule, input_index, const))
        if key is not None:
            self._index[key] = nid
        return nid

    def add_input(self, name: str) -> int:
        idx = len(self.input_names)
        self.input_names.append(name)
        nid = self._new("input", input_index=idx)
        self.input_nodes.append(nid)
        return nid

    def const(self, bit: int) -> int:
        b = int(bit) & 1
        if self.simplify and self.dedupe and b in self._const_nodes:
            return self._const_nodes[b]
        nid = self._new("const", const=b)
        if self.dedupe:
            self._const_nodes[b] = nid
        return nid

    def mk_not(self, a: int) -> int:
        if not self.simplify:
            return self._new("not", (a,))
        node = self.nodes[a]
        if node.op == "const":
            return self.const(1 - node.const)
        if node.op == "not":
            return node.children[0]
        return self._new("not", (a,))

    def mk_xor(self, a: int, b: int) -> int:
        if not self.simplify:
            return self._new("xor", (a, b))
        na, nb = self.nodes[a], self.nodes[b]
        if na.op == "const":
            return self.mk_not(b) if na.const == 1 else b
        if nb.op == "const":
            return self.mk_not(a) if nb.const == 1 else a
        if a == b:
            return self.const(0)
        if a > b:
            a, b = b, a
        return self._new("xor", (a, b))

    def mk_and(self, a: int, b: int) -> int:
        if not self.simplify:
            return self._new("and", (a, b))
        na, nb = self.nodes[a], self.nodes[b]
        if na.op == "const":
            return self.const(0) if na.const == 0 else b
        if nb.op == "const":
            return self.const(0) if nb.const == 0 else a
        if a == b:
            return a
        if a > b:
            a, b = b, a
        return self._new("and", (a, b))

    def xor_many(self, nodes: Sequence[int]) -> int:
        if not nodes:
            return self.const(0)
        if len(nodes) == 1:
            return nodes[0]
        # Balanced XOR tree; deterministic ordering by node id.
        items = list(nodes)
        while len(items) > 1:
            nxt: List[int] = []
            for i in range(0, len(items), 2):
                if i + 1 < len(items):
                    nxt.append(self.mk_xor(items[i], items[i + 1]))
                else:
                    nxt.append(items[i])
            items = nxt
        return items[0]

    def mk_rule3(self, rule: int, l: int, c: int, r: int) -> int:
        if self.simplify:
            cv = ca.constant_value(rule)
            if cv is not None:
                return self.const(cv)
            lit = ca.single_input_literal(rule)
            if lit is not None:
                idx, neg = lit
                src = (l, c, r)[idx]
                return self.mk_not(src) if neg else src
            lin = ca.linear_coefficients(rule)
            if lin is not None:
                a, b, d = lin
                terms: List[int] = []
                if a:
                    terms.append(l)
                if b:
                    terms.append(c)
                if d:
                    terms.append(r)
                return self.xor_many(terms)
        return self._new("rule3", (l, c, r), rule=rule)


class Circuit:
    def __init__(
        self,
        builder: CircuitBuilder,
        outputs: Sequence[int],
        output_names: Sequence[str],
    ) -> None:
        self.nodes = builder.nodes
        self.input_names = tuple(builder.input_names)
        self.input_nodes = tuple(builder.input_nodes)
        self.outputs = tuple(outputs)
        self.output_names = tuple(output_names)
        self._parents: Optional[List[List[int]]] = None

    # -- basic metadata -------------------------------------------------
    @property
    def n_inputs(self) -> int:
        return len(self.input_names)

    @property
    def n_outputs(self) -> int:
        return len(self.outputs)

    def distinct_rules(self) -> Tuple[int, ...]:
        return tuple(sorted({g.rule for g in self.nodes if g.op == "rule3"}))

    def metrics(self) -> Dict[str, int]:
        n = len(self.nodes)
        ref = max(1, ceil_log2(n))
        in_ref = max(1, ceil_log2(max(1, self.n_inputs)))
        rules = self.distinct_rules()
        rule_idx_bits = max(1, ceil_log2(max(1, len(rules))))
        program_bits = 0
        for g in self.nodes:
            program_bits += 3  # opcode
            if g.op == "input":
                program_bits += in_ref
            elif g.op == "const":
                program_bits += 1
            elif g.op == "not":
                program_bits += ref
            elif g.op in ("xor", "and"):
                program_bits += 2 * ref
            elif g.op == "rule3":
                program_bits += 3 * ref + rule_idx_bits
            else:
                raise ValueError(g.op)
        rule_library_bits = 16 * len(rules)
        n_ports = self.n_inputs + self.n_outputs
        port_ref = max(1, ceil_log2(max(1, n_ports)))
        port_table_bits = n_ports * (1 + port_ref)
        op_counts: Dict[str, int] = {}
        for g in self.nodes:
            op_counts[g.op] = op_counts.get(g.op, 0) + 1
        return {
            "node_count": n,
            "input_count": self.n_inputs,
            "output_count": self.n_outputs,
            "gate_count": n - len(self.input_nodes),
            "op_counts": op_counts,
            "distinct_rules": len(rules),
            "program_bits": program_bits,
            "rule_library_bits": rule_library_bits,
            "external_port_table_bits": port_table_bits,
            "total_program_bits": program_bits + rule_library_bits + port_table_bits,
        }

    # -- dependency helpers ---------------------------------------------
    def parents(self) -> List[List[int]]:
        if self._parents is None:
            parents: List[List[int]] = [[] for _ in self.nodes]
            for g in self.nodes:
                for ch in g.children:
                    parents[ch].append(g.id)
            self._parents = parents
        return self._parents

    def needed_nodes(self, output_indices: Optional[Sequence[int]] = None) -> Set[int]:
        if output_indices is None:
            output_indices = range(len(self.outputs))
        stack = [self.outputs[i] for i in output_indices]
        seen: Set[int] = set()
        while stack:
            i = stack.pop()
            if i in seen:
                continue
            seen.add(i)
            for ch in self.nodes[i].children:
                if ch not in seen:
                    stack.append(ch)
        return seen

    # -- exact evaluation ------------------------------------------------
    def _eval_node(self, g: Gate, vals: List[int]) -> int:
        if g.op == "input":
            return vals[g.id]
        if g.op == "const":
            return g.const
        if g.op == "not":
            return 1 - vals[g.children[0]]
        if g.op == "xor":
            return vals[g.children[0]] ^ vals[g.children[1]]
        if g.op == "and":
            return vals[g.children[0]] & vals[g.children[1]]
        if g.op == "rule3":
            return ca.rule_bit(
                g.rule,
                vals[g.children[0]],
                vals[g.children[1]],
                vals[g.children[2]],
            )
        raise ValueError(g.op)

    def evaluate(
        self,
        input_assignment: Sequence[int],
        output_indices: Optional[Sequence[int]] = None,
        return_values: bool = False,
    ) -> dict:
        if len(input_assignment) != self.n_inputs:
            raise ValueError("input assignment width mismatch")
        out_idx = list(range(len(self.outputs))) if output_indices is None else list(output_indices)
        needed = self.needed_nodes(out_idx)
        vals = [0] * len(self.nodes)
        for idx, node_id in enumerate(self.input_nodes):
            vals[node_id] = int(input_assignment[idx]) & 1
        evals = 0
        lookups = 0
        for g in self.nodes:
            if g.id not in needed:
                continue
            if g.op == "input":
                continue
            vals[g.id] = self._eval_node(g, vals)
            evals += 1
            if g.op == "rule3":
                lookups += 1
        out_bits = tuple(vals[self.outputs[i]] for i in out_idx)
        res = {
            "outputs": out_bits,
            "evaluated_nodes": evals,
            "rule_lookups": lookups,
            "needed_nodes": len(needed),
        }
        if return_values:
            res["values"] = vals
            res["needed"] = needed
        return res

    def evaluate_outputs(self, input_assignment: Sequence[int]) -> Tuple[int, ...]:
        return tuple(self.evaluate(input_assignment)["outputs"])

    def incremental_update(
        self,
        prev_values: Sequence[int],
        prev_assignment: Sequence[int],
        new_assignment: Sequence[int],
        output_indices: Optional[Sequence[int]] = None,
    ) -> dict:
        """Recompute only nodes in the forward dirty cone of changed inputs."""
        if len(prev_assignment) != self.n_inputs or len(new_assignment) != self.n_inputs:
            raise ValueError("assignment width mismatch")
        out_idx = list(range(len(self.outputs))) if output_indices is None else list(output_indices)
        needed = self.needed_nodes(out_idx)
        vals = list(prev_values)
        changed = [i for i in range(self.n_inputs) if prev_assignment[i] != new_assignment[i]]
        for i in range(self.n_inputs):
            vals[self.input_nodes[i]] = int(new_assignment[i]) & 1
        dirty: Set[int] = set()
        stack: List[int] = []
        for i in changed:
            nid = self.input_nodes[i]
            if nid in needed:
                stack.append(nid)
        parents = self.parents()
        while stack:
            nid = stack.pop()
            if nid in dirty:
                continue
            dirty.add(nid)
            for p in parents[nid]:
                if p in needed and p not in dirty:
                    stack.append(p)
        recomputed = 0
        lookups = 0
        for g in self.nodes:
            if g.id in dirty and g.op != "input":
                vals[g.id] = self._eval_node(g, vals)
                recomputed += 1
                if g.op == "rule3":
                    lookups += 1
        out_bits = tuple(vals[self.outputs[i]] for i in out_idx)
        return {
            "outputs": out_bits,
            "recomputed_nodes": recomputed,
            "dirty_nodes": len(dirty),
            "rule_lookups": lookups,
            "needed_nodes": len(needed),
            "values": vals,
        }

    # -- query helpers ---------------------------------------------------
    def cone_for_output(self, output_index: int) -> Set[int]:
        return self.needed_nodes([output_index])


# ---------------------------------------------------------------------------
# Builders for CA rectangles / rings
# ---------------------------------------------------------------------------


def build_open_rules_circuit(
    rules: Sequence[int], h: int, simplify: bool = True, dedupe: bool = True
) -> Circuit:
    """Open-block circuit with per-cell local rules (heterogeneous width)."""
    w = len(rules)
    in_names = ca.open_input_names(w, h)
    out_names = ca.open_output_names(w, h)
    b = CircuitBuilder(dedupe=dedupe, simplify=simplify)
    in_nodes = [b.add_input(n) for n in in_names]
    row = list(in_nodes[:w])
    boundaries: List[Tuple[int, int]] = []
    p = w
    for _ in range(h):
        boundaries.append((in_nodes[p], in_nodes[p + 1]))
        p += 2
    lt: List[int] = []
    rt: List[int] = []
    rule_list = [int(r) for r in rules]
    for t in range(h):
        lt.append(row[0])
        rt.append(row[w - 1])
        left, right = boundaries[t]
        new_row = []
        for i in range(w):
            l = left if i == 0 else row[i - 1]
            c = row[i]
            r = right if i == w - 1 else row[i + 1]
            new_row.append(b.mk_rule3(rule_list[i], l, c, r))
        row = new_row
    outputs = row + lt + rt
    return Circuit(b, outputs, out_names)


def build_open_block_circuit(
    rule: int, w: int, h: int, simplify: bool = True, dedupe: bool = True
) -> Circuit:
    return build_open_rules_circuit([rule] * w, h, simplify=simplify, dedupe=dedupe)


def build_ring_circuit(
    rule: int,
    n: int,
    h: int,
    observe: str = "top",
    simplify: bool = True,
    dedupe: bool = True,
) -> Circuit:
    in_names = ca.ring_input_names(n)
    out_names = ca.ring_output_names(n, h, observe)
    b = CircuitBuilder(dedupe=dedupe, simplify=simplify)
    in_nodes = [b.add_input(name) for name in in_names]
    row = list(in_nodes)
    trajectory: List[int] = []
    for _ in range(h):
        new_row = []
        for i in range(n):
            new_row.append(
                b.mk_rule3(rule, row[(i - 1) % n], row[i], row[(i + 1) % n])
            )
        row = new_row
        if observe == "spacetime":
            trajectory.extend(row)
    if observe == "top":
        outputs = row
    elif observe == "spacetime":
        outputs = trajectory
    else:
        raise ValueError(observe)
    return Circuit(b, outputs, out_names)


def build_linear_ring_circuit(rule: int, n: int, h: int) -> Circuit:
    """Direct exact GF(2) linear-map circuit for a ring (top row)."""
    base = ca.ring_poly_from_rule(rule, n)
    if base is None:
        raise ValueError(f"rule {rule} is not GF(2)-linear")
    poly = ca.poly_pow_mod(base, h, n)
    in_names = ca.ring_input_names(n)
    out_names = ca.ring_output_names(n, h, "top")
    b = CircuitBuilder(dedupe=True, simplify=True)
    in_nodes = [b.add_input(name) for name in in_names]
    outputs: List[int] = []
    for i in range(n):
        terms = [in_nodes[(i + k) % n] for k, ck in enumerate(poly) if ck]
        outputs.append(b.xor_many(terms))
    return Circuit(b, outputs, out_names)


def verify_linear_ring_circuit(circuit: Circuit, rule: int, n: int, h: int) -> dict:
    """Exact certificate on the zero and all n unit basis vectors.

    Both the direct CA map (for a GF(2)-linear local rule) and this circuit
    are GF(2)-linear maps on ``{0,1}^n``, so equality on a basis is exact
    equality on all ``2^n`` inputs.
    """
    if ca.linear_coefficients(rule) is None:
        raise ValueError("not linear")
    checks = 0
    for idx in range(n + 1):
        bits = [0] * n
        if idx < n:
            bits[idx] = 1
        want = ca.ring_eval(rule, n, h, bits, "top")
        got = circuit.evaluate_outputs(bits)
        if tuple(got) != tuple(want):
            raise AssertionError((rule, n, h, idx, got, want))
        checks += 1
    return {
        "basis_checks": checks,
        "exact_for_all_inputs": True,
        "input_space_size": 1 << n,
        "gates": circuit.metrics()["gate_count"],
    }


# ---------------------------------------------------------------------------
# Full explicit function table (strong storage-heavy baseline)
# ---------------------------------------------------------------------------


@dataclass
class FunctionTable:
    rule: int
    kind: str  # "open" or "ring"
    width: int
    horizon: int
    observe: str
    inputs_names: Tuple[str, ...]
    outputs_names: Tuple[str, ...]
    table: List[int]  # table[input_int] = output_int (bit j = output j)
    n_inputs: int
    n_outputs: int

    def lookup(self, input_assignment: Sequence[int]) -> Tuple[int, ...]:
        key = ca.int_of_bits(input_assignment)
        val = self.table[key]
        return ca.bits_of_int(val, self.n_outputs)

    def metrics(self) -> Dict[str, int]:
        entries = 1 << self.n_inputs
        n_ports = self.n_inputs + self.n_outputs
        port_ref = max(1, ceil_log2(max(1, n_ports)))
        return {
            "entries": entries,
            "n_inputs": self.n_inputs,
            "n_outputs": self.n_outputs,
            "function_table_bits": entries * self.n_outputs,
            "relation_tensor_bits": 1 << (self.n_inputs + self.n_outputs),
            "external_port_table_bits": n_ports * (1 + port_ref),
            "encoder_bits": 0,  # direct bit concatenation is the table key
        }



def function_table_metrics_for_shape(n_inputs: int, n_outputs: int) -> Dict[str, int]:
    """Theoretical full-table size without materializing 2^n_inputs entries."""
    entries = 1 << n_inputs
    n_ports = n_inputs + n_outputs
    port_ref = max(1, ceil_log2(max(1, n_ports)))
    return {
        "entries": entries,
        "n_inputs": n_inputs,
        "n_outputs": n_outputs,
        "function_table_bits": entries * n_outputs,
        "relation_tensor_bits": 1 << (n_inputs + n_outputs),
        "external_port_table_bits": n_ports * (1 + port_ref),
        "encoder_bits": 0,
    }


def build_open_function_table(rule: int, w: int, h: int) -> FunctionTable:
    return FunctionTable(
        rule=rule,
        kind="open",
        width=w,
        horizon=h,
        observe="full",
        inputs_names=ca.open_input_names(w, h),
        outputs_names=ca.open_output_names(w, h),
        table=ca.open_table(rule, w, h),
        n_inputs=w + 2 * h,
        n_outputs=w + 2 * h,
    )


def build_ring_function_table(rule: int, n: int, h: int, observe: str = "top") -> FunctionTable:
    out_names = ca.ring_output_names(n, h, observe)
    return FunctionTable(
        rule=rule,
        kind="ring",
        width=n,
        horizon=h,
        observe=observe,
        inputs_names=ca.ring_input_names(n),
        outputs_names=out_names,
        table=ca.ring_table(rule, n, h, observe),
        n_inputs=n,
        n_outputs=len(out_names),
    )


# ---------------------------------------------------------------------------
# Timing helper
# ---------------------------------------------------------------------------


def median_runtime_us(fn, repeats: int = 200) -> float:
    samples: List[int] = []
    for _ in range(repeats):
        t0 = time.perf_counter_ns()
        fn()
        t1 = time.perf_counter_ns()
        samples.append(t1 - t0)
    samples.sort()
    mid = samples[len(samples) // 2]
    return mid / 1000.0
