"""Hierarchical / grammar-compressed transducers (Round-5 lane 5).

This module defines a finite straight-line transducer program (a DAG) built
from finite deterministic Mealy atoms using four structural operations:
``series`` (cascade), ``parallel`` (shared-input product), ``rewire``
(coordinate/constant port wiring), ``feedback`` (one-step delayed feedback)
and ``repeat`` (symmetric power of an endomorphic block).  Shared node
references in the DAG are program-level sharing only: runtime states of
distinct occurrences are always distinct.

All counts are exact integers.  The declared encoding conventions are:

* ``ceil_log2(n)`` is 0 for n <= 1;
* a bit-vector alphabet ``B_w`` is described by ``1 + ceil_log2(w + 1)``
  bits; a finite symbol alphabet of size n by ``1 + ceil_log2(n + 1)`` bits;
* an atom table stores, for each state and input symbol, a next-state index
  and an output symbol, plus the initial state index; the atom payload also
  includes descriptors of its own input/output alphabets;
* a DAG node costs a 3-bit tag; every child reference costs
  ``ceil_log2(m)`` bits where m is the number of reachable DAG nodes;
* payloads: ``rewire`` costs ``ceil_log2(n_in + 1)`` width bits plus one
  "coordinate or constant" slot per arity bit; each slot has ``n_in + 2``
  options (indices 0..n_in-1, constant 0, constant 1).  ``rewire_table``
  costs an explicit map of size ``|X_new|`` symbols, each entry
  ``ceil_log2(|X_child|)`` bits.  ``feedback`` costs the three width fields
  plus ``delay`` initial-register bits.  ``repeat`` costs
  ``ceil_log2(k + 1)`` bits for k.
* the root interface description is charged once in ``program_bits`` and
  once in ``flat_table_bits``, so interface descriptors cancel in direct
  comparisons.

No floating point is used anywhere.
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from itertools import product
from math import ceil
from typing import Any, Dict, FrozenSet, Iterable, List, Mapping, Optional, Sequence, Set, Tuple


# ---------------------------------------------------------------------------
# Alphabets
# ---------------------------------------------------------------------------

def ceil_log2_int(n: int) -> int:
    if n < 1:
        raise ValueError("n must be >= 1")
    return 0 if n == 1 else int(ceil(__import__("math").log2(n)))


@dataclass(frozen=True)
class FiniteAlphabet:
    """A finite alphabet, optionally tagged as a bit-vector alphabet B_w."""

    symbols: Tuple[Any, ...]
    width: Optional[int] = None

    def __post_init__(self) -> None:
        if self.width is not None:
            if self.width < 0:
                raise ValueError("bit-vector width must be nonnegative")
            expected = 1 << self.width
            if len(self.symbols) != expected:
                raise ValueError("bit-vector alphabet has wrong symbol count")


def bitvec_alphabet(width: int) -> FiniteAlphabet:
    """Bit-vector alphabet B_width = {0,1}^width with tuple symbols."""
    if width < 0:
        raise ValueError("width must be nonnegative")
    return FiniteAlphabet(tuple(product((0, 1), repeat=width)), width=width)


def symbol_alphabet(symbols: Sequence[Any]) -> FiniteAlphabet:
    syms = tuple(symbols)
    if len(set(syms)) != len(syms):
        raise ValueError("duplicate alphabet symbols")
    return FiniteAlphabet(syms, width=None)


def trivial_alphabet() -> FiniteAlphabet:
    return bitvec_alphabet(0)


def alphabet_product(a: FiniteAlphabet, b: FiniteAlphabet) -> FiniteAlphabet:
    """Product alphabet; bit-vectors concatenate, arbitrary alphabets pair."""
    if a.width is not None and b.width is not None:
        return bitvec_alphabet(a.width + b.width)
    return symbol_alphabet(tuple((x, y) for x in a.symbols for y in b.symbols))


def combine_product_symbol(a: FiniteAlphabet, b: FiniteAlphabet, x: Any, y: Any) -> Any:
    if a.width is not None and b.width is not None:
        return tuple(x) + tuple(y)
    return (x, y)


def alphabet_descriptor_bits(a: FiniteAlphabet) -> int:
    if a.width is not None:
        return 1 + ceil_log2_int(a.width + 1)
    return 1 + ceil_log2_int(len(a.symbols) + 1)


def interface_descriptor_bits(inp: FiniteAlphabet, out: FiniteAlphabet) -> int:
    return alphabet_descriptor_bits(inp) + alphabet_descriptor_bits(out)


# ---------------------------------------------------------------------------
# Finite deterministic Mealy machine (atom value)
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Machine:
    states: Tuple[Any, ...]
    inputs: FiniteAlphabet
    outputs: FiniteAlphabet
    delta: Mapping[Tuple[Any, Any], Any]
    lam: Mapping[Tuple[Any, Any], Any]
    initial: Any
    name: str = ""

    def __post_init__(self) -> None:
        if self.initial not in self.states:
            raise ValueError("initial state not in states")
        for s in self.states:
            for x in self.inputs.symbols:
                if (s, x) not in self.delta or (s, x) not in self.lam:
                    raise ValueError("table is not total")
                if self.delta[(s, x)] not in self.states:
                    raise ValueError("next state outside state set")
                if self.lam[(s, x)] not in self.outputs.symbols:
                    raise ValueError("output outside output alphabet")


def machine_state_bits(m: Machine) -> int:
    """Broadcast encoding bits for states of a concrete machine (tuple sum)."""
    return ceil_log2_int(len(m.states))


def machine_table_bits(m: Machine, n_states: Optional[int] = None) -> int:
    """Declared bit encoding of an explicit flat Mealy table.

    If ``n_states`` is provided the table is counted at that many states
    (used for minimal quotients); transitions/outputs are re-encoded using
    ``n_states`` state labels and the same alphabets.
    """
    n = len(m.states) if n_states is None else n_states
    if n > len(m.states):
        raise ValueError("n_states cannot exceed stored states")
    sbits = ceil_log2_int(n)
    obits = ceil_log2_int(len(m.outputs.symbols))
    entries = n * len(m.inputs.symbols)
    return (
        interface_descriptor_bits(m.inputs, m.outputs)
        + ceil_log2_int(n + 1)
        + sbits
        + entries * (sbits + obits)
    )


# ---------------------------------------------------------------------------
# DAG node types
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class AtomNode:
    machine: Machine


@dataclass(frozen=True)
class SeriesNode:
    left: int
    right: int


@dataclass(frozen=True)
class ParallelNode:
    left: int
    right: int


@dataclass(frozen=True)
class RewireNode:
    child: int
    n_in: int
    # slot value: 0..n_in-1 -> coordinate; -1 -> const 0; -2 -> const 1
    src: Tuple[int, ...]


@dataclass(frozen=True)
class RewireTableNode:
    child: int
    table: Mapping[Any, Any]  # new input symbol -> child input symbol


@dataclass(frozen=True)
class FeedbackNode:
    child: int
    ext_in: int
    ext_out: int
    delay: int
    d0: Tuple[int, ...]


@dataclass(frozen=True)
class RepeatNode:
    child: int
    k: int


Node = Any


@dataclass(frozen=True)
class Program:
    nodes: Tuple[Node, ...]
    root: int


# ---------------------------------------------------------------------------
# Interface / raw-size analysis of a DAG program
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class InterfaceInfo:
    inp: FiniteAlphabet
    out: FiniteAlphabet
    raw_states: int
    state_bits: int  # sum of component broadcast bits
    stateless: bool
    atom_leaves: int  # unfolded occurrences
    tree_nodes: int  # unfolded constructor nodes
    repeat_factor: int  # product of repeat counts along? kept as product of all expanded repeat factors


def reachable_node_ids(prog: Program) -> Tuple[int, ...]:
    seen: Set[int] = set()
    stack = [prog.root]
    while stack:
        i = stack.pop()
        if i in seen:
            continue
        seen.add(i)
        node = prog.nodes[i]
        for child in _node_children(node):
            stack.append(child)
    return tuple(sorted(seen))


def _node_children(node: Node) -> Tuple[int, ...]:
    if isinstance(node, AtomNode):
        return ()
    if isinstance(node, (SeriesNode, ParallelNode)):
        return (node.left, node.right)
    if isinstance(node, (RewireNode, RewireTableNode, RepeatNode)):
        return (node.child,)
    if isinstance(node, FeedbackNode):
        return (node.child,)
    raise TypeError(f"unknown node type {type(node)}")


def _interface_info(prog: Program, idx: int, memo: Dict[int, InterfaceInfo]) -> InterfaceInfo:
    if idx in memo:
        return memo[idx]
    node = prog.nodes[idx]
    if isinstance(node, AtomNode):
        m = node.machine
        ns = len(m.states)
        info = InterfaceInfo(
            inp=m.inputs,
            out=m.outputs,
            raw_states=ns,
            state_bits=ceil_log2_int(ns),
            stateless=(ns == 1),
            atom_leaves=1,
            tree_nodes=1,
            repeat_factor=1,
        )
    elif isinstance(node, SeriesNode):
        a = _interface_info(prog, node.left, memo)
        b = _interface_info(prog, node.right, memo)
        if not alphabets_equal(a.out, b.inp):
            raise ValueError("series type mismatch")
        info = InterfaceInfo(
            inp=a.inp,
            out=b.out,
            raw_states=a.raw_states * b.raw_states,
            state_bits=a.state_bits + b.state_bits,
            stateless=a.stateless and b.stateless,
            atom_leaves=a.atom_leaves + b.atom_leaves,
            tree_nodes=1 + a.tree_nodes + b.tree_nodes,
            repeat_factor=a.repeat_factor * b.repeat_factor,
        )
    elif isinstance(node, ParallelNode):
        a = _interface_info(prog, node.left, memo)
        b = _interface_info(prog, node.right, memo)
        if not alphabets_equal(a.inp, b.inp):
            raise ValueError("parallel shared-input type mismatch")
        info = InterfaceInfo(
            inp=a.inp,
            out=alphabet_product(a.out, b.out),
            raw_states=a.raw_states * b.raw_states,
            state_bits=a.state_bits + b.state_bits,
            stateless=a.stateless and b.stateless,
            atom_leaves=a.atom_leaves + b.atom_leaves,
            tree_nodes=1 + a.tree_nodes + b.tree_nodes,
            repeat_factor=a.repeat_factor * b.repeat_factor,
        )
    elif isinstance(node, RewireNode):
        c = _interface_info(prog, node.child, memo)
        if c.inp.width is None:
            raise ValueError("rewire requires bit-vector child input")
        if len(node.src) != c.inp.width:
            raise ValueError("rewire arity mismatch")
        for slot in node.src:
            if slot < -2 or slot >= node.n_in:
                raise ValueError("rewire slot out of range")
        info = InterfaceInfo(
            inp=bitvec_alphabet(node.n_in),
            out=c.out,
            raw_states=c.raw_states,
            state_bits=c.state_bits,
            stateless=c.stateless,
            atom_leaves=c.atom_leaves,
            tree_nodes=1 + c.tree_nodes,
            repeat_factor=c.repeat_factor,
        )
    elif isinstance(node, RewireTableNode):
        c = _interface_info(prog, node.child, memo)
        table = node.table
        if not table:
            raise ValueError("rewire_table requires nonempty map")
        for new_sym, child_sym in table.items():
            if child_sym not in c.inp.symbols:
                raise ValueError("rewire_table value outside child alphabet")
        info = InterfaceInfo(
            inp=symbol_alphabet(tuple(table.keys())),
            out=c.out,
            raw_states=c.raw_states,
            state_bits=c.state_bits,
            stateless=c.stateless,
            atom_leaves=c.atom_leaves,
            tree_nodes=1 + c.tree_nodes,
            repeat_factor=c.repeat_factor,
        )
    elif isinstance(node, FeedbackNode):
        c = _interface_info(prog, node.child, memo)
        if c.inp.width is None or c.out.width is None:
            raise ValueError("feedback requires bit-vector child alphabets")
        if node.delay < 1:
            raise ValueError("feedback delay must be >= 1 (strict causality)")
        if node.ext_in < 0 or node.ext_out < 0:
            raise ValueError("negative external width")
        if c.inp.width != node.ext_in + node.delay:
            raise ValueError("feedback child input width mismatch")
        if c.out.width != node.ext_out + node.delay:
            raise ValueError("feedback child output width mismatch")
        if len(node.d0) != node.delay or any(b not in (0, 1) for b in node.d0):
            raise ValueError("feedback initial delay register malformed")
        info = InterfaceInfo(
            inp=bitvec_alphabet(node.ext_in),
            out=bitvec_alphabet(node.ext_out),
            raw_states=c.raw_states * (1 << node.delay),
            state_bits=c.state_bits + node.delay,
            stateless=False,
            atom_leaves=c.atom_leaves,
            tree_nodes=1 + c.tree_nodes,
            repeat_factor=c.repeat_factor,
        )
    elif isinstance(node, RepeatNode):
        c = _interface_info(prog, node.child, memo)
        if not alphabets_equal(c.inp, c.out):
            raise ValueError("repeat requires endomorphic interface")
        if node.k < 1:
            raise ValueError("repeat count must be >= 1")
        info = InterfaceInfo(
            inp=c.inp,
            out=c.out,
            raw_states=c.raw_states ** node.k,
            state_bits=c.state_bits * node.k,
            stateless=c.stateless,
            atom_leaves=c.atom_leaves * node.k,
            # One repeat node with k child occurrences in the expression tree.
            tree_nodes=1 + (c.tree_nodes * node.k),
            repeat_factor=c.repeat_factor * node.k,
        )
    else:
        raise TypeError(f"unknown node type {type(node)}")
    memo[idx] = info
    return info


def alphabets_equal(a: FiniteAlphabet, b: FiniteAlphabet) -> bool:
    if a.width is not None or b.width is not None:
        return a.width == b.width
    return a.symbols == b.symbols


def interface_info(prog: Program, idx: Optional[int] = None) -> InterfaceInfo:
    memo: Dict[int, InterfaceInfo] = {}
    return _interface_info(prog, prog.root if idx is None else idx, memo)


# ---------------------------------------------------------------------------
# Program size (DAG nodes and declared bit encoding)
# ---------------------------------------------------------------------------

def program_nodes(prog: Program) -> int:
    return len(reachable_node_ids(prog))


def _node_bits(prog: Program, idx: int, m: int) -> int:
    node = prog.nodes[idx]
    ref_bits = ceil_log2_int(m)
    tag_bits = 3
    if isinstance(node, AtomNode):
        mach = node.machine
        return tag_bits + machine_table_bits(mach)
    if isinstance(node, (SeriesNode, ParallelNode)):
        return tag_bits + 2 * ref_bits
    if isinstance(node, RewireNode):
        slot_bits = ceil_log2_int(node.n_in + 2)
        return tag_bits + ref_bits + ceil_log2_int(node.n_in + 1) + len(node.src) * slot_bits
    if isinstance(node, RewireTableNode):
        child_info = _interface_info(prog, node.child, {})
        n_new = len(node.table)
        child_syms = len(child_info.inp.symbols)
        return (
            tag_bits
            + ref_bits
            + ceil_log2_int(n_new + 1)
            + n_new * ceil_log2_int(child_syms)
        )
    if isinstance(node, FeedbackNode):
        return (
            tag_bits
            + ref_bits
            + ceil_log2_int(node.ext_in + 1)
            + ceil_log2_int(node.ext_out + 1)
            + ceil_log2_int(node.delay + 1)
            + node.delay
        )
    if isinstance(node, RepeatNode):
        return tag_bits + ref_bits + ceil_log2_int(node.k + 1)
    raise TypeError(f"unknown node type {type(node)}")


def program_bits(prog: Program) -> int:
    ids = reachable_node_ids(prog)
    m = len(ids)
    info = interface_info(prog)
    total = interface_descriptor_bits(info.inp, info.out)
    for idx in ids:
        total += _node_bits(prog, idx, m)
    return total


def program_bits_breakdown(prog: Program) -> Dict[str, int]:
    ids = reachable_node_ids(prog)
    m = len(ids)
    counts: Dict[str, int] = {
        "nodes": m,
        "atom_nodes": 0,
        "series_nodes": 0,
        "parallel_nodes": 0,
        "rewire_nodes": 0,
        "rewire_table_nodes": 0,
        "feedback_nodes": 0,
        "repeat_nodes": 0,
        "interface_bits": interface_descriptor_bits(
            interface_info(prog).inp, interface_info(prog).out
        ),
        "node_payload_bits": 0,
    }
    for idx in ids:
        node = prog.nodes[idx]
        counts["node_payload_bits"] += _node_bits(prog, idx, m)
        if isinstance(node, AtomNode):
            counts["atom_nodes"] += 1
        elif isinstance(node, SeriesNode):
            counts["series_nodes"] += 1
        elif isinstance(node, ParallelNode):
            counts["parallel_nodes"] += 1
        elif isinstance(node, RewireNode):
            counts["rewire_nodes"] += 1
        elif isinstance(node, RewireTableNode):
            counts["rewire_table_nodes"] += 1
        elif isinstance(node, FeedbackNode):
            counts["feedback_nodes"] += 1
        elif isinstance(node, RepeatNode):
            counts["repeat_nodes"] += 1
    counts["total_bits"] = counts["interface_bits"] + counts["node_payload_bits"]
    return counts


# ---------------------------------------------------------------------------
# Explicit expansion to a flat Mealy machine
# ---------------------------------------------------------------------------

State = Any


def _initial_state(prog: Program, idx: int, memo: Dict[int, State]) -> State:
    if idx in memo:
        return memo[idx]
    node = prog.nodes[idx]
    if isinstance(node, AtomNode):
        st: State = ("a", idx, node.machine.initial)
    elif isinstance(node, SeriesNode):
        st = ("s", _initial_state(prog, node.left, memo), _initial_state(prog, node.right, memo))
    elif isinstance(node, ParallelNode):
        st = ("p", _initial_state(prog, node.left, memo), _initial_state(prog, node.right, memo))
    elif isinstance(node, RewireNode):
        st = ("w", _initial_state(prog, node.child, memo))
    elif isinstance(node, RewireTableNode):
        st = ("w", _initial_state(prog, node.child, memo))
    elif isinstance(node, FeedbackNode):
        st = ("f", _initial_state(prog, node.child, memo), tuple(node.d0))
    elif isinstance(node, RepeatNode):
        child0 = _initial_state(prog, node.child, memo)
        st = ("r", tuple(child0 for _ in range(node.k)))
    else:
        raise TypeError(f"unknown node type {type(node)}")
    memo[idx] = st
    return st


def _apply_rewire(node: RewireNode, symbol: Any) -> Any:
    if not isinstance(symbol, tuple) or len(symbol) != node.n_in:
        raise ValueError("rewire input symbol width mismatch")
    out: List[int] = []
    for slot in node.src:
        if slot >= 0:
            out.append(symbol[slot])
        elif slot == -1:
            out.append(0)
        else:
            out.append(1)
    return tuple(out)


def _materialize_node(
    prog: Program,
    idx: int,
    cache: Dict[int, Machine],
    state_memo: Dict[int, State],
) -> Machine:
    if idx in cache:
        return cache[idx]
    node = prog.nodes[idx]
    if isinstance(node, AtomNode):
        mach = node.machine
        # Wrap atom states so different atom nodes never collide.
        delta = {((("a", idx, s)), x): ("a", idx, mach.delta[(s, x)])
                 for s in mach.states for x in mach.inputs.symbols}
        lam = {((("a", idx, s)), x): mach.lam[(s, x)]
               for s in mach.states for x in mach.inputs.symbols}
        out_m = Machine(
            states=tuple(("a", idx, s) for s in mach.states),
            inputs=mach.inputs,
            outputs=mach.outputs,
            delta=delta,
            lam=lam,
            initial=("a", idx, mach.initial),
            name=f"atom:{idx}",
        )
    elif isinstance(node, SeriesNode):
        a = _materialize_node(prog, node.left, cache, state_memo)
        b = _materialize_node(prog, node.right, cache, state_memo)
        states = tuple(("s", sa, sb) for sa in a.states for sb in b.states)
        delta: Dict[Tuple[Any, Any], Any] = {}
        lam: Dict[Tuple[Any, Any], Any] = {}
        for sa in a.states:
            for sb in b.states:
                for x in a.inputs.symbols:
                    ya = a.lam[(sa, x)]
                    sa2 = a.delta[(sa, x)]
                    yb = b.lam[(sb, ya)]
                    sb2 = b.delta[(sb, ya)]
                    delta[(("s", sa, sb), x)] = ("s", sa2, sb2)
                    lam[(("s", sa, sb), x)] = yb
        out_m = Machine(
            states=states, inputs=a.inputs, outputs=b.outputs,
            delta=delta, lam=lam,
            initial=("s", a.initial, b.initial), name=f"series:{idx}",
        )
    elif isinstance(node, ParallelNode):
        a = _materialize_node(prog, node.left, cache, state_memo)
        b = _materialize_node(prog, node.right, cache, state_memo)
        states = tuple(("p", sa, sb) for sa in a.states for sb in b.states)
        out_alpha = alphabet_product(a.outputs, b.outputs)
        delta = {}
        lam = {}
        for sa in a.states:
            for sb in b.states:
                for x in a.inputs.symbols:
                    ya = a.lam[(sa, x)]
                    yb = b.lam[(sb, x)]
                    delta[(("p", sa, sb), x)] = ("p", a.delta[(sa, x)], b.delta[(sb, x)])
                    lam[(("p", sa, sb), x)] = combine_product_symbol(a.outputs, b.outputs, ya, yb)
        out_m = Machine(
            states=states, inputs=a.inputs, outputs=out_alpha,
            delta=delta, lam=lam,
            initial=("p", a.initial, b.initial), name=f"parallel:{idx}",
        )
    elif isinstance(node, RewireNode):
        c = _materialize_node(prog, node.child, cache, state_memo)
        if c.inputs.width is None:
            raise ValueError("rewire requires bit-vector child input")
        states = tuple(("w", s) for s in c.states)
        new_in = bitvec_alphabet(node.n_in)
        delta = {}
        lam = {}
        for s in c.states:
            for x in new_in.symbols:
                y = _apply_rewire(node, x)
                delta[(("w", s), x)] = ("w", c.delta[(s, y)])
                lam[(("w", s), x)] = c.lam[(s, y)]
        out_m = Machine(
            states=states, inputs=new_in, outputs=c.outputs,
            delta=delta, lam=lam,
            initial=("w", c.initial), name=f"rewire:{idx}",
        )
    elif isinstance(node, RewireTableNode):
        c = _materialize_node(prog, node.child, cache, state_memo)
        states = tuple(("w", s) for s in c.states)
        new_in = symbol_alphabet(tuple(node.table.keys()))
        delta = {}
        lam = {}
        for s in c.states:
            for x in new_in.symbols:
                y = node.table[x]
                delta[(("w", s), x)] = ("w", c.delta[(s, y)])
                lam[(("w", s), x)] = c.lam[(s, y)]
        out_m = Machine(
            states=states, inputs=new_in, outputs=c.outputs,
            delta=delta, lam=lam,
            initial=("w", c.initial), name=f"rewire_table:{idx}",
        )
    elif isinstance(node, FeedbackNode):
        c = _materialize_node(prog, node.child, cache, state_memo)
        if c.inputs.width is None or c.outputs.width is None:
            raise ValueError("feedback requires bit-vector child")
        states = tuple(("f", sc, d) for sc in c.states for d in bitvec_alphabet(node.delay).symbols)
        ext_in = bitvec_alphabet(node.ext_in)
        ext_out = bitvec_alphabet(node.ext_out)
        delta = {}
        lam = {}
        for sc in c.states:
            for d in bitvec_alphabet(node.delay).symbols:
                for x in ext_in.symbols:
                    cin = tuple(x) + tuple(d)
                    cout = c.lam[(sc, cin)]
                    sc2 = c.delta[(sc, cin)]
                    z = tuple(cout)[:node.ext_out]
                    d_next = tuple(cout)[node.ext_out:]
                    delta[(("f", sc, d), x)] = ("f", sc2, d_next)
                    lam[(("f", sc, d), x)] = z
        out_m = Machine(
            states=states, inputs=ext_in, outputs=ext_out,
            delta=delta, lam=lam,
            initial=("f", c.initial, tuple(node.d0)), name=f"feedback:{idx}",
        )
    elif isinstance(node, RepeatNode):
        c = _materialize_node(prog, node.child, cache, state_memo)
        if not alphabets_equal(c.inputs, c.outputs):
            raise ValueError("repeat requires endomorphic child")
        k = node.k
        if k == 1:
            out_m = c
        else:
            states = tuple(("r", tup) for tup in product(c.states, repeat=k))
            delta = {}
            lam = {}
            for st in states:
                tup = st[1]
                for x in c.inputs.symbols:
                    sym = x
                    new_states = []
                    for j in range(k):
                        y = c.lam[(tup[j], sym)]
                        new_states.append(c.delta[(tup[j], sym)])
                        sym = y
                    delta[(st, x)] = ("r", tuple(new_states))
                    lam[(st, x)] = sym
            out_m = Machine(
                states=states, inputs=c.inputs, outputs=c.outputs,
                delta=delta, lam=lam,
                initial=("r", tuple(c.initial for _ in range(k))),
                name=f"repeat:{idx}",
            )
    else:
        raise TypeError(f"unknown node type {type(node)}")
    cache[idx] = out_m
    return out_m


def expand_program(prog: Program, max_states: Optional[int] = None) -> Machine:
    """Materialize the explicit flat Mealy machine of the unfolded program.

    Shared DAG nodes are values; every occurrence in a parent composition
    gets its own state component, so a shared node used twice contributes
    the product of two state copies.
    """
    info = interface_info(prog)
    if max_states is not None and info.raw_states > max_states:
        raise ValueError(f"raw state count {info.raw_states} exceeds cap {max_states}")
    cache: Dict[int, Machine] = {}
    state_memo: Dict[int, State] = {}
    return _materialize_node(prog, prog.root, cache, state_memo)


# ---------------------------------------------------------------------------
# Exact minimization and residual counts
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class MinimalMachine:
    states: Tuple[int, ...]
    inputs: FiniteAlphabet
    outputs: FiniteAlphabet
    delta: Mapping[Tuple[int, Any], int]
    lam: Mapping[Tuple[int, Any], Any]
    initial: int
    reachable_count: int
    table_bits: int


def reachable_machine_states(m: Machine) -> Tuple[Any, ...]:
    seen = {m.initial}
    stack = [m.initial]
    while stack:
        s = stack.pop()
        for x in m.inputs.symbols:
            sn = m.delta[(s, x)]
            if sn not in seen:
                seen.add(sn)
                stack.append(sn)
    return tuple(sorted(seen, key=repr))


def minimize_machine(m: Machine) -> MinimalMachine:
    """Exact Myhill-Nerode minimization of a finite deterministic Mealy machine."""
    reach = reachable_machine_states(m)
    inputs = m.inputs.symbols
    # Initial partition: identical one-step output maps.
    sig: Dict[Any, Tuple[Any, ...]] = {
        s: tuple(m.lam[(s, x)] for x in inputs) for s in reach
    }
    order: Dict[Tuple[Any, ...], int] = {}
    block: Dict[Any, int] = {}
    for s in reach:
        key = sig[s]
        if key not in order:
            order[key] = len(order)
        block[s] = order[key]
    while True:
        new_sig: Dict[Any, Tuple[Any, ...]] = {}
        for s in reach:
            new_sig[s] = (block[s],) + tuple(block[m.delta[(s, x)]] for x in inputs)
        order2: Dict[Tuple[Any, ...], int] = {}
        new_block: Dict[Any, int] = {}
        for s in reach:
            key = new_sig[s]
            if key not in order2:
                order2[key] = len(order2)
            new_block[s] = order2[key]
        if len(order2) == len(set(block.values())):
            block = new_block
            break
        block = new_block
    nblocks = len(set(block.values()))
    # Canonical renumber by reachable BFS order of blocks.
    canon: Dict[int, int] = {}
    reps: Dict[int, Any] = {}
    queue: deque = deque([m.initial])
    seen_blocks: Set[int] = set()
    while queue:
        s = queue.popleft()
        b = block[s]
        if b in seen_blocks:
            continue
        seen_blocks.add(b)
        canon[b] = len(canon)
        reps[canon[b]] = s
        for x in inputs:
            queue.append(m.delta[(s, x)])
    delta = {}
    lam = {}
    for b, nb in canon.items():
        rep = reps[nb]
        for x in inputs:
            lam[(nb, x)] = m.lam[(rep, x)]
            delta[(nb, x)] = canon[block[m.delta[(rep, x)]]]
    states = tuple(range(len(canon)))
    table_bits = machine_table_bits(m, n_states=len(states))
    return MinimalMachine(
        states=states,
        inputs=m.inputs,
        outputs=m.outputs,
        delta=delta,
        lam=lam,
        initial=canon[block[m.initial]],
        reachable_count=len(reach),
        table_bits=table_bits,
    )


def minimal_state_count(m: Machine) -> int:
    return len(minimize_machine(m).states)


# ---------------------------------------------------------------------------
# Hierarchical evaluation (no expansion) with exact work counters
# ---------------------------------------------------------------------------

def initial_state(prog: Program) -> State:
    memo: Dict[int, State] = {}
    return _initial_state(prog, prog.root, memo)


@dataclass
class WorkCounter:
    node_visits: int = 0
    atom_evals: int = 0


def _step_hier(
    prog: Program,
    idx: int,
    state: State,
    symbol: Any,
    work: WorkCounter,
) -> Tuple[Any, State]:
    work.node_visits += 1
    node = prog.nodes[idx]
    if isinstance(node, AtomNode):
        work.atom_evals += 1
        mach = node.machine
        _, _, s = state
        out = mach.lam[(s, symbol)]
        nxt = ("a", idx, mach.delta[(s, symbol)])
        return out, nxt
    if isinstance(node, SeriesNode):
        _, sL, sR = state
        yL, sL2 = _step_hier(prog, node.left, sL, symbol, work)
        yR, sR2 = _step_hier(prog, node.right, sR, yL, work)
        return yR, ("s", sL2, sR2)
    if isinstance(node, ParallelNode):
        _, sL, sR = state
        yL, sL2 = _step_hier(prog, node.left, sL, symbol, work)
        yR, sR2 = _step_hier(prog, node.right, sR, symbol, work)
        outL = _interface_info(prog, node.left, {}).out
        outR = _interface_info(prog, node.right, {}).out
        y = combine_product_symbol(outL, outR, yL, yR)
        return y, ("p", sL2, sR2)
    if isinstance(node, RewireNode):
        _, sc = state
        mapped = _apply_rewire(node, symbol)
        y, sc2 = _step_hier(prog, node.child, sc, mapped, work)
        return y, ("w", sc2)
    if isinstance(node, RewireTableNode):
        _, sc = state
        mapped = node.table[symbol]
        y, sc2 = _step_hier(prog, node.child, sc, mapped, work)
        return y, ("w", sc2)
    if isinstance(node, FeedbackNode):
        _, sc, d = state
        cin = tuple(symbol) + tuple(d)
        cout, sc2 = _step_hier(prog, node.child, sc, cin, work)
        z = tuple(cout)[: node.ext_out]
        d_next = tuple(cout)[node.ext_out :]
        return z, ("f", sc2, d_next)
    if isinstance(node, RepeatNode):
        _, tup = state
        sym = symbol
        new_states = []
        for j in range(node.k):
            sym, sj2 = _step_hier(prog, node.child, tup[j], sym, work)
            new_states.append(sj2)
        return sym, ("r", tuple(new_states))
    raise TypeError(f"unknown node type {type(node)}")


def hier_step(prog: Program, state: State, symbol: Any) -> Tuple[Any, State, WorkCounter]:
    work = WorkCounter()
    y, s2 = _step_hier(prog, prog.root, state, symbol, work)
    return y, s2, work


def eval_word_hier(prog: Program, word: Sequence[Any]) -> Tuple[Tuple[Any, ...], State, WorkCounter]:
    """Evaluate a word without expansion; work equals unfolded node visits."""
    state = initial_state(prog)
    work = WorkCounter()
    outputs = []
    for symbol in word:
        y, state = _step_hier(prog, prog.root, state, symbol, work)
        outputs.append(y)
    return tuple(outputs), state, work


def eval_word_expanded(m: Machine, word: Sequence[Any]) -> Tuple[Tuple[Any, ...], Any]:
    state = m.initial
    outputs = []
    for x in word:
        outputs.append(m.lam[(state, x)])
        state = m.delta[(state, x)]
    return tuple(outputs), state


def eval_stateless_dag_query(prog: Program, symbol: Any) -> Tuple[Any, int]:
    """Evaluate a stateless program on one input with (node,input) CSE.

    Valid only when every atom is stateless and no feedback node is present
    (pure combinational DAG).  Returns (output, number of unique node/input
    evaluations).
    """
    info = interface_info(prog)
    if not info.stateless:
        raise ValueError("DAG CSE evaluation requires a stateless program")
    memo: Dict[Tuple[int, Any], Any] = {}

    def ev(idx: int, x: Any) -> Any:
        key = (idx, x)
        if key in memo:
            return memo[key]
        node: Node = prog.nodes[idx]
        if isinstance(node, AtomNode):
            mach = node.machine
            # stateless atom: one state; initial state is the only state
            y = mach.lam[(mach.initial, x)]
        elif isinstance(node, SeriesNode):
            y = ev(node.right, ev(node.left, x))
        elif isinstance(node, ParallelNode):
            outL = _interface_info(prog, node.left, {}).out
            outR = _interface_info(prog, node.right, {}).out
            y = combine_product_symbol(outL, outR, ev(node.left, x), ev(node.right, x))
        elif isinstance(node, RewireNode):
            y = ev(node.child, _apply_rewire(node, x))
        elif isinstance(node, RewireTableNode):
            y = ev(node.child, node.table[x])
        elif isinstance(node, RepeatNode):
            sym = x
            for _ in range(node.k):
                sym = ev(node.child, sym)
            y = sym
        else:
            raise ValueError("feedback nodes are not stateless")
        memo[key] = y
        return y

    out = ev(prog.root, symbol)
    return out, len(memo)


def eval_word_dag_cse(prog: Program, word: Sequence[Any]) -> Tuple[Tuple[Any, ...], int]:
    if not interface_info(prog).stateless:
        raise ValueError("DAG CSE evaluation requires a stateless program")
    outs = []
    total = 0
    for x in word:
        y, n_eval = eval_stateless_dag_query(prog, x)
        outs.append(y)
        total += n_eval
    return tuple(outs), total


def eval_word_unfolded(prog: Program, word: Sequence[Any]) -> Tuple[Tuple[Any, ...], WorkCounter]:
    """Alias for generic hierarchical evaluation (unfolded occurrence work)."""
    outs, _, work = eval_word_hier(prog, word)
    return outs, work


# ---------------------------------------------------------------------------
# Residual and update operations
# ---------------------------------------------------------------------------

def hier_residual(prog: Program, word: Sequence[Any]) -> State:
    """State after ``word`` without building the transition table."""
    state = initial_state(prog)
    for x in word:
        _, state, _ = hier_step(prog, state, x)
    return state


def residual_table_rows(prog: Program) -> int:
    """Number of Myhill-Nerode residual classes (requires expansion)."""
    return minimal_state_count(expand_program(prog))


def patch_atom(prog: Program, idx: int, new_machine: Machine) -> Program:
    """Replace one atom node; all DAG uses observe the patch."""
    if not isinstance(prog.nodes[idx], AtomNode):
        raise ValueError("patched node is not an atom")
    nodes = list(prog.nodes)
    nodes[idx] = AtomNode(new_machine)
    return Program(tuple(nodes), prog.root)


def _postorder(prog: Program, idx: int, order: List[int], seen: Set[int]) -> None:
    if idx in seen:
        return
    seen.add(idx)
    for child in _node_children(prog.nodes[idx]):
        _postorder(prog, child, order, seen)
    order.append(idx)


def program_use_counts(prog: Program) -> Dict[int, int]:
    """Unfolded occurrence count of each node in the root expression tree.

    Sharing in the program DAG does not merge runtime occurrences: if node A
    is referenced twice, its definition is unfolded twice.  This function
    computes those unfolded multiplicities top-down.
    """
    order: List[int] = []
    _postorder(prog, prog.root, order, set())
    mult: Dict[int, int] = {idx: 0 for idx in order}
    mult[prog.root] = 1
    for idx in reversed(order):
        node = prog.nodes[idx]
        m = mult[idx]
        if isinstance(node, (SeriesNode, ParallelNode)):
            mult[node.left] += m
            mult[node.right] += m
        elif isinstance(node, (RewireNode, RewireTableNode, FeedbackNode)):
            mult[node.child] += m
        elif isinstance(node, RepeatNode):
            mult[node.child] += node.k * m
    return mult


# ---------------------------------------------------------------------------
# Convenience constructors
# ---------------------------------------------------------------------------

def make_program_add(prog: Program, node: Node) -> int:
    nodes = list(prog.nodes)
    nodes.append(node)
    return len(nodes) - 1


def append_node(nodes: List[Node], node: Node) -> int:
    nodes.append(node)
    return len(nodes) - 1


# ---------------------------------------------------------------------------
# Behavior equality helpers (used by composition-closure checks)
# ---------------------------------------------------------------------------

def machine_behavior_equal(m1: Machine, m2: Machine) -> bool:
    """Exact full-interface behavior equality of two deterministic machines."""
    if not alphabets_equal(m1.inputs, m2.inputs) or not alphabets_equal(m1.outputs, m2.outputs):
        raise ValueError("behavior equality requires matching alphabets")
    start = (m1.initial, m2.initial)
    seen = {start}
    stack = [start]
    while stack:
        s1, s2 = stack.pop()
        for x in m1.inputs.symbols:
            if m1.lam[(s1, x)] != m2.lam[(s2, x)]:
                return False
            nxt = (m1.delta[(s1, x)], m2.delta[(s2, x)])
            if nxt not in seen:
                seen.add(nxt)
                stack.append(nxt)
    return True


def minimal_machine_to_machine(mi: MinimalMachine, name: str = "minimal") -> Machine:
    """Convert a MinimalMachine back to a Machine over block indices."""
    return Machine(
        states=mi.states,
        inputs=mi.inputs,
        outputs=mi.outputs,
        delta=dict(mi.delta),
        lam=dict(mi.lam),
        initial=mi.initial,
        name=name,
    )
