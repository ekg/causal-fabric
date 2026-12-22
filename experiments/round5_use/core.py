"""Exact operational-economics core for Round 5 lane 10.

This module builds on the exact block/ring conventions of
``experiments.contextual_use.core`` and the Round 4 response-function and
extended-accounting helpers of ``experiments.context4_use.core``.  It adds
three exact finite components:

1. **Amortized shared-program accounting.**  Every realization of a finite
   task is represented by an affine storage cost
   ``M_total(n) = program_bits + n * per_instance_bits``.  Program bits
   (compiled tables/circuits, shared encoders, interface maps, rule truth
   tables), per-instance state bits (block class state plus any external
   environment state), gate counts, compile operations and online runtime
   operations are kept in separate fields.  Exact integer crossover copy
   counts are computed for every requested pair of representations.

2. **Correlated boundary processes.**  A Moore generator
   ``E = (Q, b_E, ->, Q_0)`` emits a boundary pair ``b_E(q_t)`` at layer t
   and moves to an allowed next state ``q_{t+1} in ->(q_t)``.  This permits
   explicit temporal correlations (constant streams, alternating streams,
   CA embeddings) with the same per-time boundary alphabets.  The
   process-aware response analysis groups block states by residual output
   behavior over every suffix word allowed from a visible environment state
   ``q``.  The environment state is external and charged in persistent
   memory, so the exact task machine may use it to select the layer/class
   protocol.  Alphabet abstraction over the same per-time projections is
   computed by the Round 4 product-of-alphabets construction and charged
   the same environment state/interface bits for the isolation comparison.

3. **Exact Boolean circuit synthesis.**  Truth tables are converted to
   algebraic normal form (ANF) over GF(2) by the exact Mobius transform;
   monomials of degree >= 2 are built with 2-input AND gates (shared once
   within each compiled function) and output terms are XORed with 2-input
   XOR gates.  Constants 0 and 1 and input wires are free.  Gate counts,
   netlist description bits (fixed declared encoding), compile operations
   and worst-case online gate evaluations are reported exactly.  This is a
   declared canonical synthesis convention, not a claim of minimal circuit
   size.

All costs are exact integers over finite instances.  No asymptotic claim is
made from these small sizes.
"""

from __future__ import annotations

from itertools import product
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

from experiments.contextual_use import core as base
from experiments.context4_use import core as c4
from experiments.transducer.linalg import gf2_rank_rows

ALPHABET = base.ALPHABET
ceil_log2 = base.ceil_log2
block_step = base.block_step
endpoints_code = base.endpoints_code
normalize_rules = base.normalize_rules


# ---------------------------------------------------------------------------
# Generic Moore-generator boundary processes
# ---------------------------------------------------------------------------


def _process_interface_bits(process: dict) -> int:
    """Declared compact description bits of a Moore generator.

    Encoding: 2 output bits per state, one out-degree field of
    ``ceil(log2(maxdeg+1))`` bits per state, each allowed edge stored as a
    next-state index of ``ceil(log2(Q))`` bits, and a ``Q``-bit initial
    state mask.  A state's emitted boundary pair is its output field.
    """
    Q = int(process["Q"])
    nexts = process["nexts"]
    qbits = ceil_log2(Q) if Q > 1 else 0
    maxdeg = max((len(ns) for ns in nexts), default=0)
    degbits = ceil_log2(maxdeg + 1) if maxdeg > 0 else 0
    edges = sum(len(ns) for ns in nexts)
    return 2 * Q + Q * degbits + edges * qbits + Q


def make_process(
    name: str,
    Q: int,
    Q0: Sequence[int],
    outputs: Sequence[int],
    nexts: Sequence[Sequence[int]],
    env_state_bits: Optional[int] = None,
    kind: str = "dfa",
    extra: Optional[dict] = None,
) -> dict:
    """Construct a deterministic/branching Moore boundary generator."""
    Q = int(Q)
    if len(outputs) != Q or len(nexts) != Q:
        raise ValueError("outputs and nexts must have length Q")
    out_t = tuple(int(b) for b in outputs)
    if any(b not in ALPHABET for b in out_t):
        raise ValueError("boundary outputs must be in {0,1,2,3}")
    nexts_t = tuple(tuple(sorted({int(q) for q in ns})) for ns in nexts)
    q0_t = tuple(sorted({int(q) for q in Q0}))
    if not q0_t:
        raise ValueError("initial state set must be nonempty")
    process = {
        "name": name,
        "kind": kind,
        "Q": Q,
        "Q0": q0_t,
        "outputs": out_t,
        "nexts": nexts_t,
        "env_state_bits": env_state_bits,
        "extra": dict(extra or {}),
    }
    process["interface_bits"] = _process_interface_bits(process)
    Q_layers = process_q_layers(process, 1)
    if env_state_bits is None:
        process["env_state_bits"] = (
            ceil_log2(max(len(s) for s in Q_layers)) if Q_layers[0] else 0
        )
    return process


def process_q_layers(process: dict, h: int) -> List[List[int]]:
    """Reachable environment-state sets at layers 0..h."""
    layers: List[List[int]] = [list(process["Q0"])]
    for _ in range(h):
        nxt = set()
        for q in layers[-1]:
            for q2 in process["nexts"][q]:
                nxt.add(q2)
        if not nxt:
            # No continuation; keep empty layer for t>h paths rather than
            # raising so the caller can reject incomplete processes.
            layers.append([])
        else:
            layers.append(sorted(nxt))
    return layers


def words_from_state(process: dict, q: int, length: int) -> List[Tuple[int, ...]]:
    """All boundary words of given length generated from environment state q."""
    if length == 0:
        return [()]
    out = []
    b = process["outputs"][q]
    for q2 in process["nexts"][q]:
        for rest in words_from_state(process, q2, length - 1):
            out.append((b,) + rest)
    # A boundary word determines the block input sequence; duplicate words
    # from different environment paths are equivalent for block behavior.
    return sorted(set(out))


def all_paths(process: dict, q0: int, length: int) -> List[Tuple[int, ...]]:
    """All environment state paths of given length starting at q0."""
    if length == 0:
        return [(q0,)]
    out = []
    for q2 in process["nexts"][q0]:
        for rest in all_paths(process, q2, length - 1):
            out.append((q0,) + rest)
    return out


def process_alphabet_projection(process: dict, h: int) -> List[Tuple[int, ...]]:
    """Per-time boundary alphabet projection of the process reachable set."""
    Q_layers = process_q_layers(process, h)
    return [
        tuple(sorted({process["outputs"][q] for q in Q_layers[t]}))
        for t in range(h)
    ]


# ---------------------------------------------------------------------------
# Standard named boundary processes used by the benchmark
# ---------------------------------------------------------------------------


def process_fixed(pair: int, h: int = 0) -> dict:
    """Constant boundary pair, one environment state (zero env state bits)."""
    return make_process(
        f"fixed{pair}", 1, [0], [int(pair)], [[0]],
        env_state_bits=0, kind="fixed_boundary",
        extra={"schedule_bits": 2},
    )


def process_const03(h: int = 0) -> dict:
    """Only all-zero or all-three boundary streams: {0^h, 3^h}."""
    return make_process(
        "const03", 2, [0, 1], [0, 3], [[0], [1]],
        env_state_bits=1, kind="correlated_dfa",
        extra={"per_time_alphabet": [0, 3]},
    )


def process_alt03(h: int = 0) -> dict:
    """Alternating 0/3 streams; Q0 gives {030..., 303...}."""
    return make_process(
        "alt03", 2, [0, 1], [0, 3], [[1], [0]],
        env_state_bits=1, kind="correlated_dfa",
        extra={"per_time_alphabet": [0, 3]},
    )


def process_alphabet03() -> dict:
    """Free branch over {0,3} each layer: all 2^h streams.

    Both states emit 0/3 and may branch to either state, so from Q0={0,1}
    every word in {0,3}^h is generated.  Same Q, Q0 and env-state bits as
    const03/alt03; it has extra allowed edges and hence extra interface bits.
    """
    return make_process(
        "alphabet03", 2, [0, 1], [0, 3], [[0, 1], [0, 1]],
        env_state_bits=1, kind="alphabet_branching",
        extra={"per_time_alphabet": [0, 3]},
    )


def process_free4() -> dict:
    """Free branch over all four boundary pairs every layer (all 4^h words)."""
    return make_process(
        "free4", 4, [0, 1, 2, 3], [0, 1, 2, 3],
        [[0, 1, 2, 3]] * 4,
        env_state_bits=2, kind="alphabet_branching",
        extra={"per_time_alphabet": [0, 1, 2, 3]},
    )


def _ca_exogenous_process(rule_ext: int, name: str) -> dict:
    """Autonomous two-cell external CA embedding mapped to boundary pairs.

    The exterior state q is two bits (cell 1, cell 2).  At each layer the
    boundary pair presented to the block is ``2*x_1 + x_2``, and the
    exterior applies ``rule_ext`` to both cells with periodic boundary
    conditions (each cell's left/right neighbour is the other cell).  The
    process is exogenous: it is independent of the block endpoint output.
    Initial exterior set Q0={00,11} holds for both rules.
    """
    outputs = []
    nexts = []
    for q in range(4):
        x0 = q & 1
        x1 = (q >> 1) & 1
        outputs.append((x0 << 1) | x1)
        y0 = base.rule_bit(rule_ext, x1, x0, x1)
        y1 = base.rule_bit(rule_ext, x0, x1, x0)
        nexts.append([y0 | (y1 << 1)])
    return make_process(
        name, 4, [0, 3], outputs, nexts,
        env_state_bits=2, kind="ca_exogenous",
        extra={"ext_rule": rule_ext, "ext_cells": 2, "ext_Q0": [0, 3]},
    )


def process_ca_identity() -> dict:
    """External rule-204 (identity) cells: streams 000... and 333..."""
    return _ca_exogenous_process(204, "ca_identity")


def process_ca_complement() -> dict:
    """External rule-51 (NOT) cells: streams 030... and 303..."""
    return _ca_exogenous_process(51, "ca_complement")


# ---------------------------------------------------------------------------
# Exact circuit synthesis (ANF over GF(2), 2-input AND/XOR gates)
# ---------------------------------------------------------------------------


def _anf_terms(truth_mask: int, n_inputs: int) -> List[int]:
    """Algebraic normal form monomial masks of a Boolean truth table."""
    n_rows = 1 << n_inputs
    arr = [(truth_mask >> i) & 1 for i in range(n_rows)]
    for j in range(n_inputs):
        bit = 1 << j
        for i in range(n_rows):
            if i & bit:
                arr[i] ^= arr[i ^ bit]
    return [i for i, v in enumerate(arr) if v]


def compile_function_circuit(n_inputs: int, output_masks: Sequence[int]) -> dict:
    """Compile Boolean output truth tables into a canonical ANF circuit.

    Gate basis: free input wires and free constants 0/1; 2-input AND gates
    for monomials of degree >= 2 (each nonzero monomial computed once per
    compiled function, no submonomial sharing); 2-input XOR gates to sum
    the terms of each output (t terms need max(0, t-1) XOR gates).

    Netlist description bits use a declared fixed-width encoding:
      width = ceil(log2(max(2, n_inputs + 2 + gates)))
      bits = gates * (2 + 2*width) + n_outputs*width + 2*width
    where each gate has a 2-bit opcode plus two `width`-bit input wire
    indices, outputs list `n_outputs` wire indices, and a header stores
    n_inputs and n_outputs in `width` bits each.
    """
    n_outputs = len(output_masks)
    if n_outputs == 0:
        return {
            "n_inputs": int(n_inputs), "n_outputs": 0, "gates": 0,
            "and_gates": 0, "xor_gates": 0, "monomials": 0,
            "netlist_bits": 0, "width": 0, "compile_ops": 0,
            "mobius_xor_ops": 0, "scan_ops": 0, "term_count": 0,
        }
    terms_by_output: List[List[int]] = []
    monomials = set()
    term_count = 0
    for mask in output_masks:
        tlist = _anf_terms(int(mask), n_inputs)
        terms_by_output.append(tlist)
        term_count += len(tlist)
        for mon in tlist:
            if mon.bit_count() >= 2:
                monomials.add(mon)
    and_gates = sum(mon.bit_count() - 1 for mon in monomials)
    xor_gates = sum(max(0, len(tlist) - 1) for tlist in terms_by_output)
    gates = and_gates + xor_gates
    wires = int(n_inputs) + 2 + gates
    width = ceil_log2(max(2, wires))
    netlist_bits = gates * (2 + 2 * width) + n_outputs * width + 2 * width
    n_rows = 1 << n_inputs
    mobius_xor_ops = n_outputs * n_inputs * (n_rows // 2) if n_inputs > 0 else 0
    scan_ops = n_outputs * n_rows
    compile_ops = mobius_xor_ops + scan_ops + gates
    return {
        "n_inputs": int(n_inputs),
        "n_outputs": int(n_outputs),
        "gates": int(gates),
        "and_gates": int(and_gates),
        "xor_gates": int(xor_gates),
        "monomials": len(monomials),
        "netlist_bits": int(netlist_bits),
        "width": int(width),
        "compile_ops": int(compile_ops),
        "mobius_xor_ops": int(mobius_xor_ops),
        "scan_ops": int(scan_ops),
        "term_count": int(term_count),
    }


def rule_truth_mask(rule: int) -> int:
    """Truth-table bitmask (index 4*l+2*c+r) for an elementary rule."""
    mask = 0
    for idx in range(8):
        if (int(rule) >> idx) & 1:
            mask |= 1 << idx
    return mask


def rule_program_costs(cell_rules: Sequence[int]) -> dict:
    """Declared table-program bits for a heterogeneous local-rule list."""
    rules = tuple(int(r) for r in cell_rules)
    distinct = sorted(set(rules))
    d = len(distinct)
    mapping_bits = (
        len(rules) * ceil_log2(d) if d > 1 else 0
    )
    table_bits = 8 * d
    circuit_bits = 0
    circuit_gates = 0
    compile_ops = 0
    for r in distinct:
        c = compile_function_circuit(3, [rule_truth_mask(r)])
        circuit_bits += c["netlist_bits"]
        circuit_gates += c["gates"]
        compile_ops += c["compile_ops"]
    return {
        "distinct_rules": d,
        "rule_table_program_bits": table_bits + mapping_bits,
        "rule_circuit_program_bits": circuit_bits + mapping_bits,
        "rule_circuit_gates": circuit_gates,
        "rule_compile_ops": compile_ops,
        "mapping_bits": mapping_bits,
    }


# ---------------------------------------------------------------------------
# Exact process-aware task machine for Moore boundary generators
# ---------------------------------------------------------------------------


def _process_behavior_vector(
    rules: Tuple[int, ...], w: int, x: int,
    words: Sequence[Tuple[int, ...]], final_interior: bool
) -> Tuple[int, ...]:
    out: List[int] = []
    for word in words:
        cur = x
        for b in word:
            e = endpoints_code(cur, w)
            out.append((e >> 1) & 1)
            out.append(e & 1)
            cur = block_step(rules, w, cur, int(b))
        if final_interior:
            for i in range(w):
                out.append((cur >> i) & 1)
    return tuple(out)


def _int_from_bits(bits: Sequence[int]) -> int:
    v = 0
    for i, bit in enumerate(bits):
        if bit & 1:
            v |= 1 << i
    return v


def _bits_for_count(c: int) -> int:
    return ceil_log2(c) if c > 1 else 0


def process_response_analysis(
    rules, w: int, h: int, process: dict,
    init_states: Iterable[int], final_interior: bool = False,
    verify: bool = True,
) -> dict:
    """Exact process-aware task machine with per-visible-env-state classes.

    For every reachable layer/env state ``(t, q)``, block states are grouped
    by equality of their residual endpoint-output transcript (and terminal
    interior if requested) over every boundary suffix word allowed from
    ``q``.  The environment state is visible externally (charged in
    persistent memory), so classes and tables may depend on ``q``.
    """
    rules_t = normalize_rules(rules, w)
    init_t = tuple(sorted({int(x) for x in init_states}))
    if len(init_t) == 0:
        raise ValueError("initial states must be nonempty")
    Q_layers = process_q_layers(process, h)
    if any(len(s) == 0 for s in Q_layers):
        raise ValueError("boundary process has a dead path before horizon")
    for t in range(h):
        for q in Q_layers[t]:
            if not process["nexts"][q]:
                raise ValueError(f"environment state {q} has no continuation")

    # Allowed suffix words per (t,q), deduplicated per layer.
    words: Dict[Tuple[int, int], List[Tuple[int, ...]]] = {}
    for t in range(h + 1):
        L = h - t
        for q in Q_layers[t]:
            words[(t, q)] = words_from_state(process, q, L)

    # Reachable block states per (t,q) under all allowed process paths.
    X: Dict[Tuple[int, int], set] = {}
    for q in Q_layers[0]:
        X[(0, q)] = set(init_t)
    for t in range(h):
        for q2 in Q_layers[t + 1]:
            X[(t + 1, q2)] = set()
        for q in Q_layers[t]:
            b = process["outputs"][q]
            for x in sorted(X[(t, q)]):
                nx = block_step(rules_t, w, x, b)
                for q2 in process["nexts"][q]:
                    X[(t + 1, q2)].add(nx)
    for key, s in X.items():
        if not s:
            raise ValueError(f"no reachable block states at {key}")

    classes: Dict[Tuple[int, int], List[List[int]]] = {}
    class_of: Dict[Tuple[int, int], Dict[int, int]] = {}
    behavior: Dict[Tuple[int, int], Dict[int, Tuple[int, ...]]] = {}
    class_counts: Dict[Tuple[int, int], int] = {}
    output_code: Dict[Tuple[int, int], List[int]] = {}
    terminal_payload: Dict[Tuple[int, int], List[Optional[int]]] = {}
    max_response_steps = 0

    for t in range(h + 1):
        for q in Q_layers[t]:
            wlist = words[(t, q)]
            vecs: Dict[int, Tuple[int, ...]] = {}
            groups: Dict[Tuple[int, ...], List[int]] = {}
            for x in sorted(X[(t, q)]):
                vec = _process_behavior_vector(rules_t, w, x, wlist, final_interior)
                vecs[x] = vec
                groups.setdefault(vec, []).append(x)
            keys = sorted(groups.keys())
            cls = [sorted(groups[k]) for k in keys]
            cof = {x: cid for cid, members in enumerate(cls) for x in members}
            classes[(t, q)] = cls
            class_of[(t, q)] = cof
            behavior[(t, q)] = vecs
            class_counts[(t, q)] = len(cls)
            if t < h:
                output_code[(t, q)] = [
                    endpoints_code(members[0], w) for members in cls
                ]
            else:
                if final_interior:
                    terminal_payload[(t, q)] = [members[0] for members in cls]
                else:
                    terminal_payload[(t, q)] = [None] * len(cls)

    # Transitions per allowed environment edge (q -> q2), keyed by class at
    # (t,q): the block input is output[q], and the next class is looked up
    # in the partition at (t+1,q2).
    transitions_next: Dict[Tuple[int, int], Dict[int, List[int]]] = {}
    transition_well_defined = True
    for t in range(h):
        for q in Q_layers[t]:
            b = process["outputs"][q]
            rows: Dict[int, List[int]] = {}
            for q2 in process["nexts"][q]:
                row: List[int] = []
                for cid, members in enumerate(classes[(t, q)]):
                    rep = members[0]
                    nx = block_step(rules_t, w, rep, b)
                    cid2 = class_of[(t + 1, q2)][nx]
                    for x in members[1:]:
                        nx2 = block_step(rules_t, w, x, b)
                        if class_of[(t + 1, q2)][nx2] != cid2:
                            transition_well_defined = False
                    row.append(cid2)
                rows[q2] = row
            transitions_next[(t, q)] = rows

    # GF(2) span rank of residual behavior vectors (baseline rank, upper
    # bound on ceil(log2 class count) in the affine regime and generally).
    layer_gf2_ranks: Dict[Tuple[int, int], int] = {}
    gf2_rank_matches = True
    for t in range(h + 1):
        for q in Q_layers[t]:
            vals = [
                _int_from_bits(behavior[(t, q)][x])
                for x in sorted(X[(t, q)])
            ]
            if vals:
                v0 = vals[0]
                rank = gf2_rank_rows([v ^ v0 for v in vals])
            else:
                rank = 0
            layer_gf2_ranks[(t, q)] = rank
            if class_counts[(t, q)] != (1 << rank):
                gf2_rank_matches = False
    rank_bits = max(layer_gf2_ranks.values()) if layer_gf2_ranks else 0

    # Cost accounting for per-(t,q) visible-environment task machine.
    out_bits = 0
    next_bits = 0
    transition_entries = 0
    for t in range(h):
        for q in Q_layers[t]:
            C = class_counts[(t, q)]
            out_bits += 2 * C
            for q2 in process["nexts"][q]:
                C2 = class_counts[(t + 1, q2)]
                nb = _bits_for_count(C2)
                next_bits += C * nb
                transition_entries += C
    transition_bits = out_bits + next_bits
    terminal_output_bits = 0
    if final_interior:
        for q in Q_layers[h]:
            terminal_output_bits += class_counts[(h, q)] * w
    encoder_all = 0
    encoder_init = 0
    state_counts: Dict[Tuple[int, int], int] = {}
    for t in range(h + 1):
        for q in Q_layers[t]:
            sx = len(X[(t, q)])
            state_counts[(t, q)] = sx
            encoder_all += sx * _bits_for_count(class_counts[(t, q)])
            if t == 0:
                encoder_init += sx * _bits_for_count(class_counts[(t, q)])
    max_classes = max(class_counts.values())
    persistent_block_bits = ceil_log2(max_classes)
    env_state_bits = int(process["env_state_bits"])
    interface_bits = int(process["interface_bits"])
    persistent_memory_bits = env_state_bits + persistent_block_bits
    program_full_bits = (
        transition_bits + terminal_output_bits + encoder_all + interface_bits
    )
    program_runtime_bits = (
        transition_bits + terminal_output_bits + encoder_init + interface_bits
    )
    full_description_bits = persistent_memory_bits + program_full_bits
    runtime_stored_bits = persistent_memory_bits + program_runtime_bits
    preprocessing_transitions = sum(
        state_counts[(t, q)] * len(process["nexts"][q])
        for t in range(h) for q in Q_layers[t]
    )
    response_sim_calls = sum(
        state_counts[(t, q)] * len(words[(t, q)]) * (h - t)
        for t in range(h + 1) for q in Q_layers[t]
    )

    # Verification: rollouts for all coupled environment paths, initial
    # block states, and transitions; minimality by direct residual.
    verification = {"rollout_errors": [], "minimality_errors": []}
    if verify:
        rollout_checks = 0
        for q0 in process["Q0"]:
            paths = all_paths(process, q0, h)
            for x0 in init_t:
                for path in paths:
                    x = x0
                    q = path[0]
                    cid = class_of[(0, q)][x0]
                    for t in range(h):
                        b = process["outputs"][q]
                        e_phys = endpoints_code(x, w)
                        e_mach = output_code[(t, q)][cid]
                        if e_phys != e_mach:
                            verification["rollout_errors"].append(
                                f"t={t} q={q} x={x} cid={cid} e_phys={e_phys} e_mach={e_mach}"
                            )
                        nx = block_step(rules_t, w, x, b)
                        q_next = path[t + 1]
                        cid = transitions_next[(t, q)][q_next][cid]
                        x = nx
                        q = q_next
                        rollout_checks += 1
                    if final_interior:
                        payload = terminal_payload[(h, q)][cid]
                        if payload != x:
                            verification["rollout_errors"].append(
                                f"terminal q={q} payload={payload} x={x}"
                            )
                    rollout_checks += 1
        verification["rollout_checks"] = rollout_checks
        pairs_checked = 0
        pairs_distinguished = 0
        for t in range(h + 1):
            for q in Q_layers[t]:
                cls = classes[(t, q)]
                wlist = words[(t, q)]
                for c1 in range(len(cls)):
                    for c2 in range(c1 + 1, len(cls)):
                        pairs_checked += 1
                        x1, x2 = cls[c1][0], cls[c2][0]
                        # Direct residual simulation over all allowed words.
                        v1 = _process_behavior_vector(
                            rules_t, w, x1, wlist, final_interior
                        )
                        v2 = _process_behavior_vector(
                            rules_t, w, x2, wlist, final_interior
                        )
                        if v1 != v2:
                            pairs_distinguished += 1
                        else:
                            verification["minimality_errors"].append(
                                f"t={t} q={q} classes {c1},{c2} not distinguished"
                            )
        verification["pairs_checked"] = pairs_checked
        verification["pairs_distinguished"] = pairs_distinguished

    return {
        "rules": list(rules_t),
        "w": w,
        "h": h,
        "process": process,
        "init_states": list(init_t),
        "final_interior": bool(final_interior),
        "Q_layers": Q_layers,
        "words": words,
        "word_counts": {f"{t}:{q}": len(words[(t, q)]) for (t, q) in words},
        "X": {f"{t}:{q}": sorted(X[(t, q)]) for (t, q) in X},
        "state_counts": {f"{t}:{q}": state_counts[(t, q)] for (t, q) in state_counts},
        "classes": classes,
        "class_of": class_of,
        "class_counts": class_counts,
        "class_counts_by_layer": [
            {
                str(q): class_counts[(t, q)]
                for q in Q_layers[t]
            }
            for t in range(h + 1)
        ],
        "output_code": output_code,
        "terminal_payload": terminal_payload,
        "transitions_next": transitions_next,
        "transition_well_defined": transition_well_defined,
        "behavior": behavior,
        "layer_gf2_ranks": {f"{t}:{q}": r for (t, q), r in layer_gf2_ranks.items()},
        "gf2_response_rank_bits": rank_bits,
        "gf2_rank_matches_class_counts": gf2_rank_matches,
        "persistent_block_bits": persistent_block_bits,
        "max_classes": max_classes,
        "class_counts_flat_max": max_classes,
        "env_state_bits": env_state_bits,
        "persistent_memory_bits": persistent_memory_bits,
        "interface_bits": interface_bits,
        "output_bits": out_bits,
        "next_class_bits": next_bits,
        "transition_entries": transition_entries,
        "transition_bits": transition_bits,
        "terminal_output_table_bits": terminal_output_bits,
        "transition_output_bits": transition_bits + terminal_output_bits,
        "all_layer_encoder_bits": encoder_all,
        "initialization_encoder_bits": encoder_init,
        "encoder_table_bits": encoder_all,
        "program_full_bits": program_full_bits,
        "program_runtime_bits": program_runtime_bits,
        "full_description_bits": full_description_bits,
        "runtime_stored_bits": runtime_stored_bits,
        "preprocessing_transitions": preprocessing_transitions,
        "preprocessing_cell_evals": preprocessing_transitions * w,
        "response_simulation_step_calls": response_sim_calls,
        "verification": verification,
    }


# ---------------------------------------------------------------------------
# Alphabet-abstraction product cost for comparison with process-aware cost
# ---------------------------------------------------------------------------


def alphabet_product_task(
    rules, w: int, h: int, alphabet: Sequence[Sequence[int]],
    init_states: Iterable[int], final_interior: bool = False,
    env_state_bits: int = 0, interface_bits: int = 0,
    env_kind: str = "alphabet_product",
) -> dict:
    """Round-4 robust product-of-alphabets task machine and cost.

    This is the alphabet abstraction baseline: successive boundary pairs
    are treated as independent, i.e. every word in the Cartesian product
    B_0 x ... x B_{h-1} is allowed.  Environment state/interface bits are
    supplied by the caller so a matched comparison against a correlated
    process can be isolated.
    """
    B = [tuple(int(b) for b in bt) for bt in alphabet]
    rules_t = normalize_rules(rules, w)
    init_t = tuple(sorted({int(x) for x in init_states}))
    quot = base.build_quotient(rules_t, w, h, B, init_t, final_interior)
    resp = c4.response_function_analysis(
        rules_t, w, h, B, init_t, final_interior
    )
    counts = list(quot["class_counts"])
    states = list(quot["state_counts"])
    out_bits = sum(2 * counts[t] for t in range(h))
    next_bits = sum(
        counts[t] * len(B[t]) * _bits_for_count(counts[t + 1])
        for t in range(h)
    )
    transition_bits = out_bits + next_bits
    transition_entries = sum(counts[t] * len(B[t]) for t in range(h))
    terminal_bits = counts[h] * w if final_interior else 0
    encoder_all = sum(states[t] * _bits_for_count(counts[t]) for t in range(h + 1))
    encoder_init = states[0] * _bits_for_count(counts[0])
    persistent_bits = ceil_log2(max(counts))
    persistent_memory = env_state_bits + persistent_bits
    program_full = (
        transition_bits + terminal_bits + encoder_all + interface_bits
    )
    program_runtime = (
        transition_bits + terminal_bits + encoder_init + interface_bits
    )
    prep_transitions = sum(states[t] * len(B[t]) for t in range(h))
    return {
        "rules": list(rules_t),
        "w": w,
        "h": h,
        "alphabet": [list(bt) for bt in B],
        "init_states": list(init_t),
        "final_interior": bool(final_interior),
        "quotient": quot,
        "response": resp,
        "class_counts": counts,
        "state_counts": states,
        "max_classes": max(counts),
        "persistent_block_bits": persistent_bits,
        "env_state_bits": env_state_bits,
        "persistent_memory_bits": persistent_memory,
        "interface_bits": interface_bits,
        "output_bits": out_bits,
        "next_class_bits": next_bits,
        "transition_entries": transition_entries,
        "transition_bits": transition_bits,
        "terminal_output_table_bits": terminal_bits,
        "transition_output_bits": transition_bits + terminal_bits,
        "all_layer_encoder_bits": encoder_all,
        "initialization_encoder_bits": encoder_init,
        "encoder_table_bits": encoder_all,
        "program_full_bits": program_full,
        "program_runtime_bits": program_runtime,
        "full_description_bits": persistent_memory + program_full,
        "runtime_stored_bits": persistent_memory + program_runtime,
        "preprocessing_transitions": prep_transitions,
        "preprocessing_cell_evals": prep_transitions * w,
        "gf2_response_observability_bits": resp["gf2_response_observability_bits"],
        "response_matches_quotient": c4.compare_response_to_quotient(
            resp, quot
        )["matches"],
        "env_kind": env_kind,
    }


# ---------------------------------------------------------------------------
# Amortized representation construction and exact crossover thresholds
# ---------------------------------------------------------------------------


def _compile_task_circuits(quot: dict) -> dict:
    """Compile all-layer encoders, layer transitions/outputs and terminal."""
    w, h = quot["w"], quot["h"]
    counts = quot["class_counts"]
    layers: List[dict] = []
    encode_layers: List[dict] = []
    for t in range(h + 1):
        p = _bits_for_count(counts[t])
        if p == 0:
            encode_layers.append({
                "layer": t, "bits": 0, "gates": 0, "netlist_bits": 0,
                "compile_ops": 0, "n_inputs": w, "n_outputs": 0,
            })
            continue
        masks = []
        for j in range(p):
            mask = 0
            for x in range(1 << w):
                cid = quot["class_of"][t].get(x, 0)
                if (cid >> j) & 1:
                    mask |= 1 << x
            masks.append(mask)
        c = compile_function_circuit(w, masks)
        c["layer"] = t
        encode_layers.append(c)
    transition_layers: List[dict] = []
    for t in range(h):
        p = _bits_for_count(counts[t])
        pn = _bits_for_count(counts[t + 1])
        B = set(quot["alphabet"][t])
        n_in = p + 2
        n_out = 2 + pn
        masks = [0] * n_out
        for ass in range(1 << n_in):
            cid = ass & ((1 << p) - 1) if p > 0 else 0
            b = (ass >> p) & 3
            if cid >= counts[t] or b not in B:
                continue
            code = quot["output_code"][t][cid]
            nxt = quot["transition_next"][t][cid].get(b, 0)
            out_bits = [(code >> 0) & 1, (code >> 1) & 1]
            for j in range(pn):
                out_bits.append((nxt >> j) & 1)
            for j, bit in enumerate(out_bits):
                if bit:
                    masks[j] |= 1 << ass
        c = compile_function_circuit(n_in, masks)
        c["layer"] = t
        transition_layers.append(c)
    terminal_circuit = {
        "gates": 0, "netlist_bits": 0, "compile_ops": 0, "n_inputs": 0,
        "n_outputs": 0, "layer": h,
    }
    if quot["final_interior"]:
        ph = _bits_for_count(counts[h])
        masks = []
        for j in range(w):
            mask = 0
            for cid in range(1 << ph):
                payload = (
                    quot["terminal_payloads"][cid]
                    if cid < len(quot["terminal_payloads"]) else 0
                )
                if (payload >> j) & 1:
                    mask |= 1 << cid
            masks.append(mask)
        terminal_circuit = compile_function_circuit(ph, masks)
        terminal_circuit["layer"] = h

    def _sum(items, key):
        return sum(item.get(key, 0) for item in items)

    all_layers = encode_layers + transition_layers + [terminal_circuit]
    runtime_layers = [encode_layers[0]] + transition_layers + [terminal_circuit]
    return {
        "encoder_layers": encode_layers,
        "transition_layers": transition_layers,
        "terminal_circuit": terminal_circuit,
        "all_layer_gates": _sum(encode_layers, "gates") + _sum(transition_layers, "gates") + terminal_circuit.get("gates", 0),
        "all_layer_netlist_bits": _sum(encode_layers, "netlist_bits") + _sum(transition_layers, "netlist_bits") + terminal_circuit.get("netlist_bits", 0),
        "all_layer_compile_ops": _sum(encode_layers, "compile_ops") + _sum(transition_layers, "compile_ops") + terminal_circuit.get("compile_ops", 0),
        "runtime_gates": encode_layers[0].get("gates", 0) + _sum(transition_layers, "gates") + terminal_circuit.get("gates", 0),
        "runtime_netlist_bits": encode_layers[0].get("netlist_bits", 0) + _sum(transition_layers, "netlist_bits") + terminal_circuit.get("netlist_bits", 0),
        "runtime_compile_ops": encode_layers[0].get("compile_ops", 0) + _sum(transition_layers, "compile_ops") + terminal_circuit.get("compile_ops", 0),
        "runtime_gate_evals_per_step_worst": max(
            [encode_layers[0].get("gates", 0)]
            + [c["gates"] for c in transition_layers]
            + ([terminal_circuit.get("gates", 0)] if quot["final_interior"] else [0])
        ),
        "transition_gate_evals_total": _sum(transition_layers, "gates"),
    }


def _env_full_state_rule_source(env: dict, rules: Sequence[int], w: int) -> dict:
    """Rule-program source for full-state baselines in a named environment."""
    kind = env.get("kind")
    if kind == "ring":
        cell_rules = env.get("cell_rules", [])
        prog = rule_program_costs(cell_rules)
        prog["source_cell_rules"] = list(cell_rules)
        return prog
    prog = rule_program_costs(tuple(rules))
    prog["source_cell_rules"] = list(rules)
    if kind == "fixed_boundary":
        prog["fixed_pair_bits"] = 2
    else:
        prog["fixed_pair_bits"] = 0
    return prog


def build_task_representations(
    quot: dict, response: dict, env: dict, rules: Sequence[int],
    charge_interface: bool = True,
    include_expanded_horizon: bool = False,
) -> dict:
    """Build all amortized representations for one resolved exact task.

    ``quot`` may be either a Round 4 quotient (for product-alphabet tasks)
    or a process-aware object with compatible fields.  For the amortized
    multi-copy runs we call this with Round 4 product-alphabet tasks.
    """
    w, h = quot["w"], quot["h"]
    B = [list(bt) for bt in quot["alphabet"]]
    counts = quot["class_counts"]
    states = quot["state_counts"]
    env_state = env["env_state_bits"]
    interface_bits = env["interface_table_bits"] if charge_interface else 0
    persistent_block = quot["persistent_bits"]
    persistent_memory = env_state + persistent_block
    out_bits = sum(2 * counts[t] for t in range(h))
    next_bits = sum(
        counts[t] * len(B[t]) * _bits_for_count(counts[t + 1])
        for t in range(h)
    )
    transition_bits = out_bits + next_bits
    terminal_bits = counts[h] * w if quot["final_interior"] else 0
    encoder_all = sum(
        states[t] * _bits_for_count(counts[t]) for t in range(h + 1)
    )
    encoder_init = states[0] * _bits_for_count(counts[0])
    transition_output_bits = transition_bits + terminal_bits

    # Table costs as also reported by Round 4 extended accounting.
    program_full_tables = (
        transition_output_bits + encoder_all + interface_bits
    )
    program_runtime_tables = (
        transition_output_bits + encoder_init + interface_bits
    )
    full_description = persistent_memory + program_full_tables

    # Compiled circuit of the minimized machine.
    circuit = _compile_task_circuits(quot)
    program_full_circuit = (
        circuit["all_layer_netlist_bits"] + interface_bits
    )
    program_runtime_circuit = (
        circuit["runtime_netlist_bits"] + interface_bits
    )
    circuit_compile_ops = circuit["all_layer_compile_ops"]
    circuit_runtime_ops = circuit["runtime_gate_evals_per_step_worst"]

    # Full-state baselines.
    full_rule_prog = _env_full_state_rule_source(env, rules, w)
    full_state_rule_program_bits = (
        full_rule_prog["rule_table_program_bits"]
        + full_rule_prog.get("fixed_pair_bits", 0)
    )
    full_state_rule_circuit_bits = (
        full_rule_prog["rule_circuit_program_bits"]
        + full_rule_prog.get("fixed_pair_bits", 0)
    )
    full_state_rule_circuit_gates = full_rule_prog["rule_circuit_gates"]
    full_state_rule_compile_ops = full_rule_prog["rule_compile_ops"]
    # Reachable full-state table over reachable states and allowed alphabet.
    reach_entries = sum(
        len(quot["states"][t]) * len(B[t]) for t in range(h)
    )
    reach_table_bits = sum(
        len(quot["states"][t]) * len(B[t]) * _bits_for_count(len(quot["states"][t + 1]))
        for t in range(h)
    )
    # Raw non-causal response table (an offline task map).
    raw_bits = response["raw_response_table_bits"]
    raw_entries = response["raw_response_table_entries"]

    reps: Dict[str, dict] = {}

    def add(name: str, program_bits: int, per_instance_bits: int, **kw):
        rec = {
            "name": name,
            "program_bits": int(program_bits),
            "per_instance_bits": int(per_instance_bits),
            "program_gates": int(kw.pop("program_gates", 0)),
            "per_instance_gates": int(kw.pop("per_instance_gates", 0)),
            "program_compile_ops": int(kw.pop("program_compile_ops", 0)),
            "per_instance_compile_ops": int(kw.pop("per_instance_compile_ops", 0)),
            "runtime_ops_per_step": int(kw.pop("runtime_ops_per_step", 0)),
            "runtime_unit": kw.pop("runtime_unit", "unspecified"),
            "runtime_gate_evals_per_step": int(kw.pop("runtime_gate_evals_per_step", 0)),
            "runtime_table_lookups_per_step": int(kw.pop("runtime_table_lookups_per_step", 0)),
            "runtime_cell_evals_per_step": int(kw.pop("runtime_cell_evals_per_step", 0)),
            "runtime_env_cell_evals_per_step": int(env.get("m", 0)),
            "runtime_env_table_lookups_per_step": int(kw.pop("runtime_env_table_lookups_per_step", 0)),
            "components": kw.pop("components", {}),
            "causal_online": bool(kw.pop("causal_online", True)),
        }
        rec.update(kw)
        reps[name] = rec

    # 1. Per-instance minimized tables (duplicated full description per copy).
    add(
        "per_instance_minimized_tables",
        program_bits=0,
        per_instance_bits=full_description,
        runtime_ops_per_step=1,
        runtime_unit="table_lookup",
        runtime_table_lookups_per_step=1,
        components={
            "persistent_memory_bits": persistent_memory,
            "transition_output_bits": transition_output_bits,
            "all_layer_encoder_bits": encoder_all,
            "interface_table_bits": interface_bits,
        },
        program_compile_ops=0,
        per_instance_compile_ops=quot.get("preprocessing_transitions", 0),
    )
    # 2. Shared minimized tables, full all-layer encoder convention.
    add(
        "shared_minimized_tables",
        program_bits=program_full_tables,
        per_instance_bits=persistent_memory,
        runtime_ops_per_step=1,
        runtime_unit="table_lookup",
        runtime_table_lookups_per_step=1,
        components={
            "persistent_memory_bits": persistent_memory,
            "transition_output_bits": transition_output_bits,
            "all_layer_encoder_bits": encoder_all,
            "interface_table_bits": interface_bits,
        },
        program_compile_ops=quot.get("preprocessing_transitions", 0),
        per_instance_compile_ops=0,
    )
    # 3. Shared minimized tables, initialization encoder only (online program).
    add(
        "shared_minimized_tables_runtime",
        program_bits=program_runtime_tables,
        per_instance_bits=persistent_memory,
        runtime_ops_per_step=1,
        runtime_unit="table_lookup",
        runtime_table_lookups_per_step=1,
        components={
            "persistent_memory_bits": persistent_memory,
            "transition_output_bits": transition_output_bits,
            "initialization_encoder_bits": encoder_init,
            "interface_table_bits": interface_bits,
        },
        program_compile_ops=quot.get("preprocessing_transitions", 0),
    )
    # 4. Shared minimized compiled circuit, full all-layer encoding.
    add(
        "shared_minimized_circuit",
        program_bits=program_full_circuit,
        per_instance_bits=persistent_memory,
        program_gates=circuit["all_layer_gates"],
        program_compile_ops=circuit_compile_ops,
        runtime_ops_per_step=circuit_runtime_ops,
        runtime_unit="gate_eval_worst_case",
        runtime_gate_evals_per_step=circuit_runtime_ops,
        runtime_table_lookups_per_step=0,
        components={
            "persistent_memory_bits": persistent_memory,
            "block_circuit_netlist_bits": circuit["all_layer_netlist_bits"],
            "block_circuit_gates": circuit["all_layer_gates"],
            "interface_table_bits": interface_bits,
        },
        program_gates_all_layers=circuit["all_layer_gates"],
        program_gates_runtime=circuit["runtime_gates"],
        runtime_circuit_gates=circuit["runtime_gates"],
        runtime_circuit_netlist_bits=circuit["runtime_netlist_bits"],
    )
    # 5. Shared minimized compiled circuit, runtime encoder only.
    add(
        "shared_minimized_circuit_runtime",
        program_bits=program_runtime_circuit,
        per_instance_bits=persistent_memory,
        program_gates=circuit["runtime_gates"],
        program_compile_ops=circuit["runtime_compile_ops"],
        runtime_ops_per_step=circuit_runtime_ops,
        runtime_unit="gate_eval_worst_case",
        runtime_gate_evals_per_step=circuit_runtime_ops,
        components={
            "persistent_memory_bits": persistent_memory,
            "block_circuit_netlist_bits": circuit["runtime_netlist_bits"],
            "block_circuit_gates": circuit["runtime_gates"],
            "interface_table_bits": interface_bits,
        },
    )
    # 5b. Per-instance minimized compiled circuit (expanded per copy).
    add(
        "per_instance_minimized_circuit",
        program_bits=0,
        per_instance_bits=persistent_memory + circuit["all_layer_netlist_bits"] + interface_bits,
        program_gates=0,
        per_instance_gates=circuit["all_layer_gates"],
        program_compile_ops=0,
        per_instance_compile_ops=circuit["all_layer_compile_ops"],
        runtime_ops_per_step=circuit_runtime_ops,
        runtime_unit="gate_eval_worst_case",
        runtime_gate_evals_per_step=circuit_runtime_ops,
        components={
            "persistent_memory_bits": persistent_memory,
            "block_circuit_netlist_bits": circuit["all_layer_netlist_bits"],
            "block_circuit_gates": circuit["all_layer_gates"],
            "interface_table_bits": interface_bits,
        },
    )
    # 6. Full-state on-the-fly, local rule table program shared.
    add(
        "full_state_on_the_fly",
        program_bits=full_state_rule_program_bits,
        per_instance_bits=env_state + w,
        runtime_ops_per_step=w + int(env.get("m", 0)),
        runtime_unit="cell_rule_lookup_block_plus_env",
        runtime_cell_evals_per_step=w + int(env.get("m", 0)),
        components={
            "persistent_memory_bits": env_state + w,
            "rule_program_bits": full_state_rule_program_bits,
        },
        program_compile_ops=0,
    )
    # 7. Full-state reachable next-state table shared.
    add(
        "full_state_reachable_table",
        program_bits=full_state_rule_program_bits + reach_table_bits,
        per_instance_bits=env_state + w,
        runtime_ops_per_step=1,
        runtime_unit="table_lookup",
        runtime_table_lookups_per_step=1,
        components={
            "persistent_memory_bits": env_state + w,
            "rule_program_bits": full_state_rule_program_bits,
            "reachable_transition_table_bits": reach_table_bits,
        },
        program_compile_ops=reach_entries * w,
    )
    # 8. Full-state physical transition compiled circuit shared.
    add(
        "full_state_circuit",
        program_bits=full_state_rule_circuit_bits,
        per_instance_bits=env_state + w,
        program_gates=full_state_rule_circuit_gates,
        program_compile_ops=full_state_rule_compile_ops,
        runtime_ops_per_step=(w + int(env.get("m", 0))) * full_state_rule_circuit_gates,
        runtime_unit="gate_eval_worst_case_block_plus_env",
        runtime_gate_evals_per_step=(w + int(env.get("m", 0))) * full_state_rule_circuit_gates,
        components={
            "persistent_memory_bits": env_state + w,
            "rule_circuit_netlist_bits": full_state_rule_circuit_bits,
            "rule_circuit_gates": full_state_rule_circuit_gates,
        },
    )
    # 9. Non-causal raw response table (offline task map).
    add(
        "raw_response_table",
        program_bits=raw_bits + interface_bits,
        per_instance_bits=env_state + w,
        runtime_ops_per_step=raw_entries,
        runtime_unit="full_transcript_lookup",
        runtime_table_lookups_per_step=0,
        components={
            "persistent_memory_bits": env_state + w,
            "raw_response_table_bits": raw_bits,
            "interface_table_bits": interface_bits,
        },
        causal_online=False,
        program_compile_ops=response.get("raw_response_preprocessing_cell_evals", 0),
    )
    # 9b. Expanded whole-horizon circuit (non-causal offline task map).
    if include_expanded_horizon:
        ehc = compile_expanded_horizon_circuit(
            quot["rules"], w, h, quot["alphabet"], quot["init_states"],
            quot["final_interior"], env_state_bits=env_state,
            interface_bits=interface_bits,
        )
        add(
            "expanded_horizon_circuit",
            program_bits=ehc["program_bits"],
            per_instance_bits=ehc["per_instance_bits"],
            program_gates=ehc["gates"],
            program_compile_ops=ehc["compile_ops"],
            runtime_ops_per_step=ehc["gates"],
            runtime_unit="gate_eval_worst_case",
            runtime_gate_evals_per_step=ehc["gates"],
            components={
                "persistent_memory_bits": env_state + w,
                "expanded_circuit_netlist_bits": ehc["netlist_bits"],
                "expanded_circuit_gates": ehc["gates"],
                "interface_table_bits": interface_bits,
                "declared_rows": ehc["declared_rows"],
                "domain_rows": ehc["domain_rows"],
            },
            causal_online=False,
            program_gates_expanded=ehc["gates"],
        )
    # 10. Observability-rank state-bit proxy using the minimized program
    # (not a realization by itself; diagnostic for the rank comparison).
    rank_bits = response.get(
        "gf2_response_observability_bits",
        response.get("gf2_response_rank_bits", persistent_block),
    )
    add(
        "rank_proxy_minimized_program",
        program_bits=program_full_tables,
        per_instance_bits=env_state + int(rank_bits),
        runtime_ops_per_step=1,
        runtime_unit="table_lookup_proxy",
        runtime_table_lookups_per_step=1,
        components={
            "persistent_memory_bits": env_state + int(rank_bits),
            "rank_bits": int(rank_bits),
            "rank_is_realization": False,
        },
        causal_online=False,
    )
    return {
        "representations": reps,
        "components": {
            "persistent_block_bits": persistent_block,
            "persistent_memory_bits": persistent_memory,
            "env_state_bits": env_state,
            "interface_table_bits": interface_bits,
            "transition_bits": transition_bits,
            "terminal_output_table_bits": terminal_bits,
            "transition_output_bits": transition_output_bits,
            "all_layer_encoder_bits": encoder_all,
            "initialization_encoder_bits": encoder_init,
            "full_description_bits": full_description,
            "reachable_transition_table_bits": reach_table_bits,
            "rule_program_bits": full_state_rule_program_bits,
            "rule_circuit_program_bits": full_state_rule_circuit_bits,
            "raw_response_table_bits": raw_bits,
            "rank_bits": int(rank_bits),
            "circuit": circuit,
        },
    }


def build_free_reference_representations(
    rule: int, w: int, h: int, init_states: Iterable[int],
    final_interior: bool, actual_env_state_bits: int,
) -> dict:
    """Uncontextual (free-boundary) minimized references for amortization.

    The uncontextual replacement handles every boundary pair and therefore
    needs no environment interface table; it still runs in the actual
    environment, so ``actual_env_state_bits`` is charged per instance (the
    Round 4 convention).
    """
    init_t = tuple(sorted({int(x) for x in init_states}))
    env_free = base.free_environment(h)
    quot = base.build_quotient(
        rule, w, h, env_free["B"], init_t, final_interior
    )
    resp = c4.response_function_analysis(
        rule, w, h, env_free["B"], init_t, final_interior
    )
    counts = list(quot["class_counts"])
    states = list(quot["state_counts"])
    B = [tuple(bt) for bt in env_free["B"]]
    out_bits = sum(2 * counts[t] for t in range(h))
    next_bits = sum(
        counts[t] * len(B[t]) * _bits_for_count(counts[t + 1])
        for t in range(h)
    )
    transition_bits = out_bits + next_bits
    terminal_bits = counts[h] * w if final_interior else 0
    encoder_all = sum(
        states[t] * _bits_for_count(counts[t]) for t in range(h + 1)
    )
    encoder_init = states[0] * _bits_for_count(counts[0])
    persistent_bits = ceil_log2(max(counts))
    persistent_memory = actual_env_state_bits + persistent_bits
    transition_output = transition_bits + terminal_bits
    program_full = transition_output + encoder_all
    program_runtime = transition_output + encoder_init
    circuit = _compile_task_circuits(quot)
    reps = {
        "per_instance_uncontextual_tables": {
            "name": "per_instance_uncontextual_tables",
            "program_bits": 0,
            "per_instance_bits": (
                persistent_memory + transition_output + encoder_all
            ),
            "program_gates": 0,
            "runtime_ops_per_step": 1,
            "runtime_unit": "table_lookup",
            "components": {
                "persistent_memory_bits": persistent_memory,
                "transition_output_bits": transition_output,
                "all_layer_encoder_bits": encoder_all,
                "interface_table_bits": 0,
            },
            "causal_online": True,
        },
        "shared_uncontextual_tables": {
            "name": "shared_uncontextual_tables",
            "program_bits": program_full,
            "per_instance_bits": persistent_memory,
            "program_gates": 0,
            "runtime_ops_per_step": 1,
            "runtime_unit": "table_lookup",
            "components": {
                "persistent_memory_bits": persistent_memory,
                "transition_output_bits": transition_output,
                "all_layer_encoder_bits": encoder_all,
                "interface_table_bits": 0,
            },
            "causal_online": True,
        },
        "shared_uncontextual_tables_runtime": {
            "name": "shared_uncontextual_tables_runtime",
            "program_bits": program_runtime,
            "per_instance_bits": persistent_memory,
            "program_gates": 0,
            "runtime_ops_per_step": 1,
            "runtime_unit": "table_lookup",
            "components": {
                "persistent_memory_bits": persistent_memory,
                "transition_output_bits": transition_output,
                "initialization_encoder_bits": encoder_init,
                "interface_table_bits": 0,
            },
            "causal_online": True,
        },
        "shared_uncontextual_circuit": {
            "name": "shared_uncontextual_circuit",
            "program_bits": circuit["all_layer_netlist_bits"],
            "per_instance_bits": persistent_memory,
            "program_gates": circuit["all_layer_gates"],
            "runtime_ops_per_step": circuit["runtime_gate_evals_per_step_worst"],
            "runtime_unit": "gate_eval_worst_case",
            "components": {
                "persistent_memory_bits": persistent_memory,
                "block_circuit_netlist_bits": circuit["all_layer_netlist_bits"],
                "block_circuit_gates": circuit["all_layer_gates"],
                "interface_table_bits": 0,
            },
            "causal_online": True,
        },
    }
    return {
        "representations": reps,
        "class_counts": counts,
        "persistent_bits": persistent_bits,
        "persistent_memory_bits": persistent_memory,
        "transition_output_bits": transition_output,
        "all_layer_encoder_bits": encoder_all,
        "program_full_bits": program_full,
        "full_description_bits": persistent_memory + program_full,
        "gf2_response_observability_bits": resp["gf2_response_observability_bits"],
        "circuit": circuit,
        "environment_free": env_free,
    }


def compile_expanded_horizon_circuit(
    rules, w: int, h: int, alphabet: Sequence[Sequence[int]],
    init_states: Iterable[int], final_interior: bool,
    env_state_bits: int = 0, interface_bits: int = 0,
) -> dict:
    """Compile the whole finite-horizon task map into one Boolean circuit.

    Inputs are the physical initial block state (w bits) and the boundary
    word (2 bits per layer); outputs are the endpoint-output transcript
    (2 bits per layer) and, if requested, the terminal interior (w bits).
    Inputs outside the declared initial set or layer alphabets map to zero
    (don't-care completion).  This is a non-causal expanded offline task
    map, retained as a circuit baseline.
    """
    rules_t = normalize_rules(rules, w)
    init_t = {int(x) for x in init_states}
    B = [set(int(b) for b in bt) for bt in alphabet]
    n_in = w + 2 * h
    n_out = 2 * h + (w if final_interior else 0)
    masks = [0] * n_out
    declared_rows = 0
    for ass in range(1 << n_in):
        x0 = ass & ((1 << w) - 1)
        b_list = []
        shift = w
        for t in range(h):
            b_list.append((ass >> shift) & 3)
            shift += 2
        if x0 not in init_t or any(b_list[t] not in B[t] for t in range(h)):
            continue
        declared_rows += 1
        x = x0
        out_bits: List[int] = []
        for t in range(h):
            e = endpoints_code(x, w)
            out_bits.extend([(e >> 1) & 1, e & 1])
            x = block_step(rules_t, w, x, b_list[t])
        if final_interior:
            out_bits.extend([(x >> i) & 1 for i in range(w)])
        for j, bit in enumerate(out_bits):
            if bit:
                masks[j] |= 1 << ass
    circuit = compile_function_circuit(n_in, masks)
    circuit["program_bits"] = circuit["netlist_bits"] + interface_bits
    circuit["per_instance_bits"] = env_state_bits + w
    circuit["declared_rows"] = declared_rows
    circuit["domain_rows"] = 1 << n_in
    return circuit


def affine_crossover(p_a: int, s_a: int, p_b: int, s_b: int) -> dict:
    """Exact integer copy-count crossover between two affine cost models.

    Representation X has cost ``p_X + n * s_X`` for n >= 1 copies.  The
    returned fields report the first n where A <= B, A < B, B <= A, B < A,
    or None when no positive n satisfies the condition.
    """
    def _first_le(p1, s1, p2, s2) -> Optional[int]:
        # p1 + n*s1 <= p2 + n*s2  <=>  n*(s1-s2) <= p2-p1
        ds = s1 - s2
        dp = p2 - p1
        if ds == 0:
            return 1 if dp >= 0 else None
        if ds < 0:
            # -n*(-ds) <= dp => n >= ceil((-dp)/-ds)? Solve n*(-ds) >= -dp
            rhs = -dp
            if rhs <= 0:
                return 1
            denom = -ds
            return max(1, (rhs + denom - 1) // denom)
        # ds > 0: n <= dp/ds; smallest positive n=1 if <=
        if dp < ds:
            return None
        return 1

    def _first_lt(p1, s1, p2, s2) -> Optional[int]:
        # p1 + n*s1 < p2 + n*s2 <=> n*(s1-s2) < p2-p1
        ds = s1 - s2
        dp = p2 - p1
        if ds == 0:
            return 1 if dp > 0 else None
        if ds < 0:
            # n*(-ds) > -dp
            rhs = -dp
            if rhs < 0:
                return 1
            denom = -ds
            return max(1, rhs // denom + 1)
        # ds > 0: n*ds < dp
        if dp <= ds:
            return None
        return 1

    def _rel(n: int) -> str:
        a = p_a + n * s_a
        b = p_b + n * s_b
        return "lt" if a < b else ("gt" if a > b else "eq")

    return {
        "p_a": p_a, "s_a": s_a, "p_b": p_b, "s_b": s_b,
        "a_le_b_first_n": _first_le(p_a, s_a, p_b, s_b),
        "a_lt_b_first_n": _first_lt(p_a, s_a, p_b, s_b),
        "b_le_a_first_n": _first_le(p_b, s_b, p_a, s_a),
        "b_lt_a_first_n": _first_lt(p_b, s_b, p_a, s_a),
        "relation_at_1": _rel(1),
        "relation_at_100": _rel(100),
        "relation_at_1000": _rel(1000),
    }


# ---------------------------------------------------------------------------
# General sensor and actuator placement over arbitrary allowed word sets
# ---------------------------------------------------------------------------


def allowed_trajectories(
    rules, w: int, h: int, words: Sequence[Tuple[int, ...]],
    init_states: Iterable[int],
) -> dict:
    """All (initial state, state sequence) trajectories for allowed words."""
    rules_t = normalize_rules(rules, w)
    init_t = tuple(sorted({int(x) for x in init_states}))
    word_list = sorted({tuple(int(b) for b in word) for word in words})
    trajectories: List[Tuple[int, Tuple[int, ...]]] = []
    step_calls = 0
    for x0 in init_t:
        for word in word_list:
            if len(word) != h:
                raise ValueError("word length must equal h")
            x = x0
            xs = [x]
            for b in word:
                x = block_step(rules_t, w, x, b)
                xs.append(x)
                step_calls += 1
            trajectories.append((x0, tuple(xs)))
    return {
        "w": w, "h": h, "init_states": list(init_t),
        "words": [list(wd) for wd in word_list],
        "word_count": len(word_list),
        "trajectories": trajectories,
        "trajectory_count": len(trajectories),
        "cell_rule_evals": step_calls * w,
    }


def sensor_metrics(traces_data: dict, mask: int, w: int, h: int) -> dict:
    """Exact signature collision diagnostic for one block-sensor mask."""
    cells = [i for i in range(w) if (mask >> i) & 1]
    by_sig: Dict[tuple, set] = {}
    entries = 0
    for x0, xs in traces_data["trajectories"]:
        sig = []
        for t in range(h + 1):
            x = xs[t]
            for cell in cells:
                sig.append((x >> cell) & 1)
        entries += len(sig)
        by_sig.setdefault(tuple(sig), set()).add(x0)
    colliding = sum(1 for v in by_sig.values() if len(v) > 1)
    overlap_pairs = sum(len(v) * (len(v) - 1) // 2 for v in by_sig.values())
    return {
        "mask": mask,
        "cells": cells,
        "sensor_count": len(cells),
        "identifies": colliding == 0,
        "distinct_signatures": len(by_sig),
        "colliding_signatures": colliding,
        "overlap_pairs": overlap_pairs,
        "observation_bits_total": entries,
    }


def sensor_search_exact(traces_data: dict, w: int, h: int) -> dict:
    """Exact minimum grouped block-sensor count plus deterministic greedy."""
    evals: Dict[int, dict] = {}
    for mask in range(1, 1 << w):
        evals[mask] = sensor_metrics(traces_data, mask, w, h)
    min_cost = None
    optimal_masks: List[int] = []
    for cost in range(1, w + 1):
        masks = [
            m for m in range(1, 1 << w)
            if m.bit_count() == cost and evals[m]["identifies"]
        ]
        if masks:
            min_cost = cost
            optimal_masks = masks
            break

    def greedy(key: str) -> dict:
        chosen = 0
        while True:
            if chosen and evals[chosen]["identifies"]:
                break
            best_cell = None
            best_score = None
            for cell in range(w):
                if (chosen >> cell) & 1:
                    continue
                cand = chosen | (1 << cell)
                if key == "overlap_pairs":
                    score = (-evals[cand]["overlap_pairs"], evals[cand]["distinct_signatures"], -cell)
                else:
                    score = (evals[cand]["distinct_signatures"], -evals[cand]["overlap_pairs"], -cell)
                if best_score is None or score > best_score:
                    best_score = score
                    best_cell = cell
            if best_cell is None:
                break
            chosen |= 1 << best_cell
        return {
            "mask": chosen,
            "cells": [i for i in range(w) if (chosen >> i) & 1],
            "cost": chosen.bit_count(),
            "suboptimal": min_cost is not None and chosen.bit_count() > min_cost,
        }

    return {
        "exact_min_sensor_count": min_cost,
        "optimal_masks": optimal_masks,
        "full_sensor_count": w,
        "mask_evaluations": {str(m): evals[m] for m in sorted(evals)},
        "greedy_overlap_pairs": greedy("overlap_pairs"),
        "greedy_signatures": greedy("signatures"),
        "trajectory_count": traces_data["trajectory_count"],
        "word_count": traces_data["word_count"],
    }


def sensor_plan_accounting(
    search: dict, traces_data: dict, w: int, h: int, mask: int,
    interface_bits: int = 0,
) -> dict:
    """Sensor plan/decoder/stream accounting (units kept separate)."""
    ev = search["mask_evaluations"][str(mask)]
    k = mask.bit_count()
    distinct = ev["distinct_signatures"]
    decoder_bits = distinct * w
    mask_bits = w
    observation_stream_bits = k * (h + 1)
    return {
        "mask": mask,
        "cells": ev["cells"],
        "sensor_count": k,
        "distinct_signatures": distinct,
        "mask_configuration_bits": mask_bits,
        "decoder_table_bits": decoder_bits,
        "interface_table_bits": interface_bits,
        "program_bits": mask_bits + decoder_bits + interface_bits,
        "observation_stream_bits_per_window": observation_stream_bits,
        "runtime_observation_bits_per_step": k,
        "trajectory_count": traces_data["trajectory_count"],
        "word_count": traces_data["word_count"],
        "total_stored_plus_stream_bits": (
            mask_bits + decoder_bits + interface_bits + observation_stream_bits
        ),
        "units_note": "sensor count and observation stream bits are separate from stored program bits",
    }


def _pin_next_masks(step_table: Sequence[Sequence[int]], w: int, mask: int) -> List[List[int]]:
    return c4._pin_next_set_masks(step_table, w, mask)


def general_actuator_mask_evaluation(
    rules, w: int, h: int, words: Sequence[Tuple[int, ...]],
    init_states: Iterable[int], mask: int, target: int = 0,
) -> dict:
    """Exact backward good-set DP for an arbitrary allowed word set."""
    rules_t = normalize_rules(rules, w)
    init_t = tuple(sorted({int(x) for x in init_states}))
    word_list = sorted({tuple(int(b) for b in word) for word in words})
    step_table = c4._block_step_table(rules_t, w)
    next_sets = _pin_next_masks(step_table, w, mask)
    good_by_word: Dict[Tuple[int, ...], int] = {}
    dp_checks = 0
    for word in word_list:
        if len(word) != h:
            raise ValueError("word length must equal h")
        good = 1 << target
        for b in reversed(word):
            nb = next_sets[b]
            new_good = 0
            for x in range(1 << w):
                if nb[x] & good:
                    new_good |= 1 << x
                dp_checks += 1
            good = new_good
        good_by_word[word] = good
    init_mask = 0
    for x in init_t:
        init_mask |= 1 << x
    total_pairs = len(init_t) * len(good_by_word)
    covered = sum((init_mask & good).bit_count() for good in good_by_word.values())
    failing_words = sum(
        1 for good in good_by_word.values() if (init_mask & ~good) != 0
    )
    return {
        "mask": mask,
        "cells": [i for i in range(w) if (mask >> i) & 1],
        "actuator_count": mask.bit_count(),
        "feasible": covered == total_pairs,
        "covered_pairs": covered,
        "total_pairs": total_pairs,
        "uncovered_pairs": total_pairs - covered,
        "failing_words": failing_words,
        "boundary_words": len(good_by_word),
        "dp_state_word_checks": dp_checks,
    }


def general_actuator_search(
    rules, w: int, h: int, words: Sequence[Tuple[int, ...]],
    init_states: Iterable[int], target: int = 0,
) -> dict:
    """Exact minimum pin-actuator placement over an allowed word set."""
    rules_t = normalize_rules(rules, w)
    init_t = tuple(sorted({int(x) for x in init_states}))
    evals: Dict[int, dict] = {}
    for mask in range(1 << w):
        evals[mask] = general_actuator_mask_evaluation(
            rules_t, w, h, words, init_t, mask, target=target
        )
    min_cost = None
    optimal_masks: List[int] = []
    for cost in range(0, w + 1):
        masks = [
            m for m in range(1 << w)
            if m.bit_count() == cost and evals[m]["feasible"]
        ]
        if masks:
            min_cost = cost
            optimal_masks = masks
            break
    return {
        "exact_min_actuator_count": min_cost,
        "optimal_masks": optimal_masks,
        "full_mask_evaluation": evals[(1 << w) - 1],
        "zero_mask_evaluation": evals[0],
        "mask_evaluations": {str(m): evals[m] for m in sorted(evals)},
        "word_count": len(sorted({tuple(int(b) for b in word) for word in words})),
        "preprocessing_dp_checks": sum(e["dp_state_word_checks"] for e in evals.values()),
    }


def verify_general_actuator_bruteforce(
    rules, w: int, h: int, words: Sequence[Tuple[int, ...]],
    init_states: Iterable[int], mask: int, target: int = 0,
) -> dict:
    """Independent brute-force check enumerating all control words."""
    rules_t = normalize_rules(rules, w)
    init_t = tuple(sorted({int(x) for x in init_states}))
    word_list = sorted({tuple(int(b) for b in word) for word in words})
    cells = [i for i in range(w) if (mask >> i) & 1]
    k = len(cells)
    control_symbols = list(product(range(1 << k), repeat=h))
    step_table = c4._block_step_table(rules_t, w)
    errors: List[str] = []
    checks = 0
    for x0 in init_t:
        for word in word_list:
            found = False
            for cword in control_symbols:
                x = x0
                for t, b in enumerate(word):
                    sub = cword[t]
                    override = 0
                    for j, cell in enumerate(cells):
                        if (sub >> j) & 1:
                            override |= 1 << cell
                    x = c4.pin_step_value(step_table, w, x, b, mask, override)
                if x == target:
                    found = True
                    break
            checks += 1
            if not found:
                errors.append(f"x0={x0} word={word} unreachable")
    return {
        "ok": not errors,
        "errors": errors[:10],
        "pairs_checked": checks,
        "control_words_enumerated": len(control_symbols),
    }


def actuator_plan_accounting_general(
    search: dict, w: int, h: int, mask: int,
    words: Sequence[Tuple[int, ...]], init_states: Iterable[int],
    env_state_bits: int = 0, interface_bits: int = 0,
) -> dict:
    """Open-loop clairvoyant plan-table accounting over allowed words."""
    init_t = tuple(sorted({int(x) for x in init_states}))
    word_list = sorted({tuple(int(b) for b in word) for word in words})
    k = mask.bit_count()
    n0 = len(init_t)
    plan_entries = n0 * len(word_list)
    plan_table_bits = plan_entries * h * k
    mask_bits = w
    ev = search["mask_evaluations"][str(mask)]
    return {
        "mask": mask,
        "actuator_count": k,
        "mask_configuration_bits": mask_bits,
        "plan_table_entries": plan_entries,
        "plan_table_bits": plan_table_bits,
        "interface_table_bits": interface_bits,
        "environment_state_bits": env_state_bits,
        "program_bits": mask_bits + plan_table_bits + interface_bits,
        "total_description_bits": mask_bits + plan_table_bits + interface_bits,
        "boundary_words": len(word_list),
        "preprocessing_dp_checks": ev["dp_state_word_checks"],
        "runtime_control_lookups_per_step": 1,
        "runtime_control_bits_per_step": k,
        "runtime_block_cell_evals_per_step": 0,
    }


# ---------------------------------------------------------------------------
# Hierarchical ring partition: local quotients, composition and DAG sharing
# ---------------------------------------------------------------------------


def block_quotient_program_key(quot: dict) -> tuple:
    """Canonical key for sharing one block's compiled quotient program."""
    trans = tuple(
        tuple(
            tuple(sorted(row.items()))
            for row in layer_rows
        )
        for layer_rows in quot["transition_next"]
    )
    enc = tuple(
        tuple(sorted(co.items())) for co in quot["class_of"]
    )
    return (
        tuple(quot["rules"]),
        tuple(tuple(bt) for bt in quot["alphabet"]),
        tuple(quot["class_counts"]),
        tuple(tuple(c) for c in quot["output_code"]),
        trans,
        enc,
        quot["final_interior"],
    )


def ring_partition_analysis(
    rule: int, w: int, h: int, N: int,
    init_mode: str = "all", final_interior: bool = False,
) -> dict:
    """Build local block quotients for a contiguous partition of a ring.

    N must equal k * w so blocks cover the whole ring.  Each block is priced
    against the remaining ring via the exact Round 4 ring environment
    (robust over all exterior states); the composed partition is verified
    against every declared full-ring trajectory.
    """
    if N % w != 0:
        raise ValueError("N must be divisible by w for a full block partition")
    k = N // w
    cell_rules = [int(rule)] * N
    block_positions_list = [
        tuple(((b * w + i) % N) for i in range(w)) for b in range(k)
    ]
    if init_mode == "zero":
        init_block = [0]
        init_global = [0]
    elif init_mode == "all":
        init_block = list(range(1 << w))
        init_global = list(range(1 << N))
    else:
        raise ValueError("init_mode must be 'zero' or 'all'")
    blocks = []
    verify_structure_checks = 0
    verify_minimality_pairs = 0
    verify_rollout_checks = 0
    verify_errors: List[str] = []
    for b, positions in enumerate(block_positions_list):
        env = base.ring_environment(
            cell_rules, list(positions), h, init_q_states=None
        )
        quot = base.build_quotient(
            rule, w, h, env["B"], init_block, final_interior
        )
        cost_no_if = c4.extended_quotient_cost(
            quot, env, charge_interface=False
        )
        cost_with_if = c4.extended_quotient_cost(
            quot, env, charge_interface=True
        )
        vs = base.verify_quotient_structure(quot)
        vm = base.verify_quotient_minimality(quot)
        vr = base.verify_allowed_rollouts(quot)
        verify_structure_checks += vs["classes_checked"]
        verify_minimality_pairs += vm["pairs_checked"]
        verify_rollout_checks += vr.get("allowed_rollout_checks", 0)
        if not vs["ok"]:
            verify_errors.extend(vs["errors"][:3])
        if not vm["ok"]:
            verify_errors.extend(vm["errors"][:3])
        if not vr.get("ok", True):
            verify_errors.extend(vr.get("errors", [])[:3])
        blocks.append({
            "block_index": b,
            "positions": list(positions),
            "env": env,
            "quot": quot,
            "cost_no_interface": cost_no_if,
            "cost_with_interface": cost_with_if,
            "program_key": block_quotient_program_key(quot),
            "interface_table_bits": env["interface_table_bits"],
        })

    # Exact composed simulation: run all local quotients coupled through
    # neighbour endpoint outputs and compare against full-ring physics.
    composition_errors: List[str] = []
    composition_checks = 0
    for g0 in init_global:
        x_blocks = [
            (g0 >> (b * w)) & ((1 << w) - 1) for b in range(k)
        ]
        cids = [
            blocks[b]["quot"]["class_of"][0][x_blocks[b]] for b in range(k)
        ]
        for t in range(h):
            e_codes = []
            for b in range(k):
                e_phys = endpoints_code(x_blocks[b], w)
                e_mach = blocks[b]["quot"]["output_code"][t][cids[b]]
                if e_phys != e_mach:
                    composition_errors.append(
                        f"g0={g0} t={t} block={b} output {e_phys} vs {e_mach}"
                    )
                e_codes.append(e_phys)
            new_x = []
            new_cids = []
            for b in range(k):
                left_e = e_codes[(b - 1) % k]
                right_e = e_codes[(b + 1) % k]
                left_bit = left_e & 1            # rightmost cell of previous block
                right_bit = (right_e >> 1) & 1  # leftmost cell of next block
                b_in = (left_bit << 1) | right_bit
                nx = block_step((rule,) * w, w, x_blocks[b], b_in)
                new_x.append(nx)
                row = blocks[b]["quot"]["transition_next"][t][cids[b]]
                if b_in not in row:
                    composition_errors.append(
                        f"g0={g0} t={t} block={b} b_in={b_in} not in alphabet"
                    )
                    new_cids.append(0)
                else:
                    new_cids.append(row[b_in])
                composition_checks += 1
            x_blocks = new_x
            cids = new_cids
        if final_interior:
            for b in range(k):
                payload = blocks[b]["quot"]["terminal_payloads"][cids[b]]
                if payload != x_blocks[b]:
                    composition_errors.append(
                        f"g0={g0} terminal block={b} payload={payload} x={x_blocks[b]}"
                    )
        composition_checks += 1

    # Deduplicate block programs (hierarchical DAG sharing).
    unique_keys = {}
    for block in blocks:
        key = block["program_key"]
        unique_keys.setdefault(key, block)
    unique_blocks = list(unique_keys.values())
    full_rule_prog = rule_program_costs(cell_rules)
    rule_program_bits = full_rule_prog["rule_table_program_bits"]
    rule_circuit_bits = full_rule_prog["rule_circuit_program_bits"]
    rule_circuit_gates = full_rule_prog["rule_circuit_gates"]

    # Per-block table/encoder bits (without/with interface).
    block_tables_no_if = [
        block["cost_no_interface"]["transition_output_bits"]
        + block["cost_no_interface"]["all_layer_encoder_bits"]
        for block in blocks
    ]
    block_tables_with_if = [
        block["cost_with_interface"]["transition_output_bits"]
        + block["cost_with_interface"]["all_layer_encoder_bits"]
        + block["interface_table_bits"]
        for block in blocks
    ]
    block_states = [
        block["cost_no_interface"]["persistent_bits"] for block in blocks
    ]
    unique_block_program_no_if = sum(
        block["cost_no_interface"]["transition_output_bits"]
        + block["cost_no_interface"]["all_layer_encoder_bits"]
        for block in unique_blocks
    )
    unique_block_program_with_if = sum(
        block["cost_with_interface"]["transition_output_bits"]
        + block["cost_with_interface"]["all_layer_encoder_bits"]
        + block["interface_table_bits"]
        for block in unique_blocks
    )
    sum_block_tables_no_if = sum(block_tables_no_if)
    sum_block_tables_with_if = sum(block_tables_with_if)
    sum_block_states = sum(block_states)

    # Full-ring baseline reachable next-state table from declared init set.
    reachable = {int(g) for g in init_global}
    ring_table_entries = 0
    ring_table_bits = 0
    for t in range(h):
        nxt = set()
        for g in sorted(reachable):
            y = 0
            for pos in range(N):
                left = (g >> ((pos - 1) % N)) & 1
                centre = (g >> pos) & 1
                right = (g >> ((pos + 1) % N)) & 1
                y |= base.rule_bit(rule, left, centre, right) << pos
            nxt.add(y)
        ring_table_entries += len(reachable)
        ring_table_bits += len(reachable) * _bits_for_count(len(nxt))
        reachable = nxt

    reps: Dict[str, dict] = {}
    # Full ring state on the fly.
    reps["full_ring_on_the_fly"] = {
        "name": "full_ring_on_the_fly",
        "program_bits": rule_program_bits,
        "per_instance_bits": N,
        "program_gates": 0,
        "runtime_ops_per_step": N,
        "runtime_unit": "cell_rule_lookup",
        "components": {
            "persistent_memory_bits": N,
            "rule_program_bits": rule_program_bits,
        },
    }
    reps["full_ring_table"] = {
        "name": "full_ring_table",
        "program_bits": rule_program_bits + ring_table_bits,
        "per_instance_bits": N,
        "program_gates": 0,
        "runtime_ops_per_step": 1,
        "runtime_unit": "table_lookup",
        "components": {
            "persistent_memory_bits": N,
            "rule_program_bits": rule_program_bits,
            "ring_reachable_table_bits": ring_table_bits,
        },
    }
    reps["full_ring_circuit"] = {
        "name": "full_ring_circuit",
        "program_bits": rule_circuit_bits,
        "per_instance_bits": N,
        "program_gates": rule_circuit_gates,
        "runtime_ops_per_step": N * rule_circuit_gates,
        "runtime_unit": "gate_eval_worst_case",
        "components": {
            "persistent_memory_bits": N,
            "rule_circuit_netlist_bits": rule_circuit_bits,
            "rule_circuit_gates": rule_circuit_gates,
        },
    }
    reps["partition_expanded_per_block_tables"] = {
        "name": "partition_expanded_per_block_tables",
        "program_bits": 0,
        "per_instance_bits": sum_block_states + sum_block_tables_no_if,
        "program_gates": 0,
        "runtime_ops_per_step": k,
        "runtime_unit": "table_lookup",
        "components": {
            "persistent_memory_bits": sum_block_states,
            "block_tables_bits": sum_block_tables_no_if,
            "interface_table_bits": 0,
        },
    }
    reps["partition_shared_block_tables"] = {
        "name": "partition_shared_block_tables",
        "program_bits": rule_program_bits + unique_block_program_no_if,
        "per_instance_bits": sum_block_states,
        "program_gates": 0,
        "runtime_ops_per_step": k,
        "runtime_unit": "table_lookup",
        "components": {
            "persistent_memory_bits": sum_block_states,
            "rule_program_bits": rule_program_bits,
            "unique_block_tables_bits": unique_block_program_no_if,
            "unique_block_count": len(unique_blocks),
            "interface_table_bits": 0,
        },
    }
    reps["partition_expanded_with_interface"] = {
        "name": "partition_expanded_with_interface",
        "program_bits": 0,
        "per_instance_bits": sum_block_states + sum_block_tables_with_if,
        "program_gates": 0,
        "runtime_ops_per_step": k,
        "runtime_unit": "table_lookup",
        "components": {
            "persistent_memory_bits": sum_block_states,
            "block_tables_bits": sum_block_tables_with_if,
            "interface_table_bits": sum(b["interface_table_bits"] for b in blocks),
        },
    }
    reps["partition_shared_with_interface"] = {
        "name": "partition_shared_with_interface",
        "program_bits": rule_program_bits + unique_block_program_with_if,
        "per_instance_bits": sum_block_states,
        "program_gates": 0,
        "runtime_ops_per_step": k,
        "runtime_unit": "table_lookup",
        "components": {
            "persistent_memory_bits": sum_block_states,
            "rule_program_bits": rule_program_bits,
            "unique_block_tables_with_interface_bits": unique_block_program_with_if,
            "unique_block_count": len(unique_blocks),
            "interface_table_bits": sum(
                b["interface_table_bits"] for b in unique_blocks
            ),
        },
    }
    # Hierarchical DAG vs expanded tree program-bit comparison (pure
    # program sharing; per-instance state identical).
    dag_program_bits = rule_program_bits + unique_block_program_no_if
    expanded_tree_program_bits = k * (rule_program_bits + unique_block_program_no_if)
    return {
        "rule": rule, "w": w, "h": h, "N": N, "k": k,
        "init_mode": init_mode,
        "final_interior": bool(final_interior),
        "blocks": blocks,
        "unique_block_count": len(unique_blocks),
        "block_states": block_states,
        "sum_block_states": sum_block_states,
        "class_counts_per_block": [b["quot"]["class_counts"] for b in blocks],
        "interface_table_bits_per_block": [b["interface_table_bits"] for b in blocks],
        "composition_errors": composition_errors[:20],
        "composition_ok": not composition_errors,
        "composition_checks": composition_checks,
        "verify_structure_checks": verify_structure_checks,
        "verify_minimality_pairs": verify_minimality_pairs,
        "verify_rollout_checks": verify_rollout_checks,
        "verify_errors": verify_errors[:10],
        "ring_table_bits": ring_table_bits,
        "dag_program_bits": dag_program_bits,
        "expanded_tree_program_bits": expanded_tree_program_bits,
        "dag_program_savings_bits": expanded_tree_program_bits - dag_program_bits,
        "representations": reps,
        "full_rule_program": full_rule_prog,
    }


# ---------------------------------------------------------------------------
# Convenience: summarize a set of crossover comparisons
# ---------------------------------------------------------------------------


def compare_representations(
    reps: Dict[str, dict], name_a: str, name_b: str
) -> dict:
    a = reps[name_a]
    b = reps[name_b]
    out = affine_crossover(
        a["program_bits"], a["per_instance_bits"],
        b["program_bits"], b["per_instance_bits"],
    )
    out["a"] = name_a
    out["b"] = name_b
    return out
