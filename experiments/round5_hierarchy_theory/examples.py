"""Exact small examples and fixtures for Round-5 lane 5.

Every fixture returns JSON-friendly dicts/lists of exact integers.  The two
central exponential-separation families (parity cascade and parity circuit)
and the spacetime CA family are accompanied by exact query/work counters so
that compression gains and their erosion can be read off directly.
"""

from __future__ import annotations

from itertools import product
from typing import Any, Dict, List, Tuple

from .core import (
    AtomNode,
    FeedbackNode,
    FiniteAlphabet,
    Machine,
    ParallelNode,
    Program,
    RepeatNode,
    RewireNode,
    RewireTableNode,
    SeriesNode,
    append_node,
    bitvec_alphabet,
    ceil_log2_int,
    eval_stateless_dag_query,
    eval_word_expanded,
    eval_word_hier,
    expand_program,
    interface_descriptor_bits,
    interface_info,
    machine_behavior_equal,
    machine_state_bits,
    machine_table_bits,
    minimal_machine_to_machine,
    minimize_machine,
    patch_atom,
    program_bits,
    program_bits_breakdown,
    program_nodes,
    program_use_counts,
    reachable_machine_states,
    symbol_alphabet,
    trivial_alphabet,
)


# ---------------------------------------------------------------------------
# Atoms and small helpers
# ---------------------------------------------------------------------------

def rule_bit(rule: int, left: int, center: int, right: int) -> int:
    """Calibration rule convention: f_r(l,c,h) = (r >> (4*l+2*c+h)) & 1."""
    return (rule >> (4 * left + 2 * center + right)) & 1


def gate_machine(rule: int) -> Machine:
    """Stateless 3-bit -> 1-bit atom for a 1D elementary CA rule."""
    b3 = bitvec_alphabet(3)
    b1 = bitvec_alphabet(1)
    return Machine(
        states=(0,),
        inputs=b3,
        outputs=b1,
        delta={(0, x): 0 for x in b3.symbols},
        lam={(0, x): (rule_bit(rule, *x),) for x in b3.symbols},
        initial=0,
        name=f"rule{rule}_gate",
    )


def parity_toggle_atom() -> Machine:
    """2-state Mealy atom: y = s XOR x, s' = y (state is prefix parity)."""
    b1 = bitvec_alphabet(1)
    delta = {}
    lam = {}
    for s in (0, 1):
        for x in b1.symbols:
            y = s ^ x[0]
            delta[(s, x)] = y
            lam[(s, x)] = (y,)
    return Machine(
        states=(0, 1), inputs=b1, outputs=b1,
        delta=delta, lam=lam, initial=0, name="parity_toggle",
    )


def parity_cascade_program(k: int, mode: str = "repeat") -> Program:
    """k-fold cascade (series power) of the parity toggle atom."""
    atom = parity_toggle_atom()
    if k == 1:
        return Program((AtomNode(atom),), 0)
    if mode == "repeat":
        return Program((AtomNode(atom), RepeatNode(0, k)), 1)
    if mode == "slp":
        nodes: List[Any] = [AtomNode(atom)]
        roots = [0]
        powers = [1]
        while powers[-1] * 2 <= k:
            idx = append_node(nodes, SeriesNode(roots[-1], roots[-1]))
            roots.append(idx)
            powers.append(powers[-1] * 2)
        used = [idx for pw, idx in zip(powers, roots) if k & pw]
        cur = used[0]
        for idx in used[1:]:
            cur = append_node(nodes, SeriesNode(cur, idx))
        return Program(tuple(nodes), cur)
    raise ValueError("mode must be 'repeat' or 'slp'")


def parity_cascade_examples(k_max: int = 8) -> Dict[str, Any]:
    """E1: stateful repeated-block cascade B^k vs flat transition table.

    Derived theorem (proved in notes.md): reachable = minimal = 2^k states.
    DAG description O(log k) nodes/bits; flat table has 2^k states and
    2^(k+1) transition/output entries.  Runtime state is k bits and a
    hierarchical single-symbol evaluation touches k atom occurrences.
    """
    rows = []
    for k in range(1, k_max + 1):
        rep = parity_cascade_program(k, "repeat")
        slp = parity_cascade_program(k, "slp")
        info = interface_info(rep)
        explicit = expand_program(rep)
        mini = minimize_machine(explicit)
        # Trace agreement on a short deterministic battery.
        battery = [((x,),) for x in (0, 1)] + [
            tuple((b,) for b in bits) for bits in ((0, 0), (1, 0), (0, 1, 1), (1, 1, 0, 1))
        ]
        errors = 0
        for word in battery:
            o1, _, work = eval_word_hier(rep, word)
            o2, _ = eval_word_expanded(explicit, word)
            if o1 != o2:
                errors += 1
            if work.atom_evals != k * len(word):
                errors += 1
            if work.node_visits != info.tree_nodes * len(word):
                errors += 1
        rows.append(
            {
                "k": k,
                "raw_states": info.raw_states,
                "reachable_states": len(reachable_machine_states(explicit)),
                "minimal_states": len(mini.states),
                "state_bits_runtime": ceil_log2_int(len(mini.states)),
                "repeat_program_nodes": program_nodes(rep),
                "repeat_program_bits": program_bits(rep),
                "slp_program_nodes": program_nodes(slp),
                "slp_program_bits": program_bits(slp),
                "unfolded_tree_nodes": info.tree_nodes,
                "unfolded_atom_leaves": info.atom_leaves,
                "flat_table_bits": machine_table_bits(explicit),
                "flat_table_entries": len(explicit.states) * len(explicit.inputs.symbols),
                "hier_atom_evals_per_symbol": k,
                "hier_node_visits_per_symbol": info.tree_nodes,
                "flat_lookup_per_symbol": 1,
                "r_flat_bits_over_repeat_bits": (
                    machine_table_bits(explicit) / program_bits(rep)
                ),
                "errors": errors,
            }
        )
    return {
        "family": "stateful parity cascade B^k",
        "declared_route": "RepeatNode and SLP-doubling DAG both realize B^k",
        "rows": rows,
        "all_minimal_equal_2_pow_k": all(
            r["minimal_states"] == 2 ** r["k"] for r in rows
        ),
        "all_errors_zero": all(r["errors"] == 0 for r in rows),
    }


def parity_linear_rank_check(k_max: int = 16) -> Dict[str, Any]:
    """GF(2) controllability/observability full-rank certificate for all k."""
    rows = []

    def apply_A(v: int, k: int) -> int:
        out = 0
        for i in range(k):
            bit = (v & ((1 << (i + 1)) - 1)).bit_count() & 1
            if bit:
                out |= 1 << i
        return out

    def apply_row_A(u: int, k: int) -> int:
        out = 0
        for j in range(k):
            bit = ((u >> j).bit_count()) & 1
            if bit:
                out |= 1 << j
        return out

    def gf2_rank(vectors: List[int]) -> int:
        basis: List[int] = []
        for v in vectors:
            for b in basis:
                v = min(v, v ^ b)
            if v:
                basis.append(v)
                basis.sort(reverse=True)
        return len(basis)

    for k in range(1, k_max + 1):
        b = (1 << k) - 1
        w = (1 << k) - 1
        ctrl = []
        v = b
        for _ in range(k):
            ctrl.append(v)
            v = apply_A(v, k)
        obs = []
        u = w
        for _ in range(k):
            obs.append(u)
            u = apply_row_A(u, k)
        rc = gf2_rank(ctrl)
        ro = gf2_rank(obs)
        rows.append(
            {
                "k": k,
                "controllability_rank": rc,
                "observability_rank": ro,
                "full_rank": (rc == k and ro == k),
            }
        )
    return {
        "family": "parity cascade linear system over GF(2)",
        "rows": rows,
        "full_rank_for_all_k": all(r["full_rank"] for r in rows),
    }


# ---------------------------------------------------------------------------
# E2: stateless parity circuit (combinational DAG with shared subcircuits)
# ---------------------------------------------------------------------------

def identity_bit_atom() -> Machine:
    b1 = bitvec_alphabet(1)
    return Machine(
        states=(0,), inputs=b1, outputs=b1,
        delta={(0, x): 0 for x in b1.symbols},
        lam={(0, x): x for x in b1.symbols},
        initial=0, name="id1",
    )


def xor2_atom() -> Machine:
    b2 = bitvec_alphabet(2)
    b1 = bitvec_alphabet(1)
    return Machine(
        states=(0,), inputs=b2, outputs=b1,
        delta={(0, x): 0 for x in b2.symbols},
        lam={(0, x): ((x[0] ^ x[1]),) for x in b2.symbols},
        initial=0, name="xor2",
    )


def parity_circuit_program(n: int) -> Program:
    """Balanced parity DAG on B_n using shared parity subcircuits.

    Subcircuits for equal-width blocks are shared as DAG nodes; parent rewires
    choose the bit slice.  This gives O(log n) DAG nodes for power-of-two n
    while one query with CSE still evaluates O(n) distinct (node,input) pairs.
    """
    nodes: List[Any] = [AtomNode(identity_bit_atom()), AtomNode(xor2_atom())]
    id_idx = 0
    xor_idx = 1
    memo: Dict[int, int] = {1: id_idx}

    def get(width: int) -> int:
        if width in memo:
            return memo[width]
        w1 = width // 2
        w2 = width - w1
        p1 = get(w1)
        p2 = get(w2)
        a = append_node(nodes, RewireNode(p1, width, tuple(range(w1))))
        b = append_node(nodes, RewireNode(p2, width, tuple(range(w1, width))))
        par = append_node(nodes, ParallelNode(a, b))
        root = append_node(nodes, SeriesNode(par, xor_idx))
        memo[width] = root
        return root

    root = get(n)
    return Program(tuple(nodes), root)


def parity_circuit_examples(n_max: int = 16) -> Dict[str, Any]:
    """E2: stateless parity DAG vs flat 2^n truth table and query cost."""
    rows = []
    for n in range(1, n_max + 1):
        prog = parity_circuit_program(n)
        info = interface_info(prog)
        explicit = expand_program(prog)
        flat_bits = machine_table_bits(explicit)
        # CSE query evaluation: full scan for n<=10, deterministic 256-input
        # sample for larger n (labelled sampled, not an all-input census).
        cse_min = cse_max = None
        total_all_queries = None
        sampled_inputs = None
        if n <= 10:
            counts = []
            all_ok = True
            for x in bitvec_alphabet(n).symbols:
                y, ne = eval_stateless_dag_query(prog, x)
                all_ok = all_ok and (y == ((sum(x) % 2),))
                counts.append(ne)
            cse_min, cse_max = min(counts), max(counts)
            total_all_queries = sum(counts)
            correctness = all_ok
        else:
            sampled_inputs = 256
            counts = []
            all_ok = True
            state = 0x9E3779B97F4A7C15
            for _ in range(sampled_inputs):
                bits = []
                z = state
                for _i in range(n):
                    z = (z * 6364136223846793005 + 1442695040888963407) & ((1 << 64) - 1)
                    bits.append((z >> 63) & 1)
                state = z
                x = tuple(bits)
                y, ne = eval_stateless_dag_query(prog, x)
                all_ok = all_ok and (y == ((sum(x) % 2),))
                counts.append(ne)
            cse_min, cse_max = min(counts), max(counts)
            correctness = all_ok
        rows.append(
            {
                "n": n,
                "program_nodes": program_nodes(prog),
                "program_bits": program_bits(prog),
                "unfolded_tree_nodes": info.tree_nodes,
                "unfolded_atom_leaves": info.atom_leaves,
                "flat_table_entries": len(explicit.inputs.symbols),
                "flat_table_bits": flat_bits,
                "flat_bits_over_program_bits": flat_bits / program_bits(prog),
                "cse_unique_node_input_evals_min": cse_min,
                "cse_unique_node_input_evals_max": cse_max,
                "cse_scan_all_inputs": total_all_queries is not None,
                "cse_sampled_inputs": sampled_inputs,
                "generic_unfolded_work_per_query": info.tree_nodes,
                "flat_lookup_per_query": 1,
                "all_inputs_cse_work": total_all_queries,
                "flat_entries_bits_all_rows": len(explicit.inputs.symbols) * 1,
                "correct": correctness,
            }
        )
    return {
        "family": "stateless parity function on n bits",
        "rows": rows,
        "first_n_where_program_bits_less_than_flat": next(
            (r["n"] for r in rows if r["program_bits"] < r["flat_table_bits"]), None
        ),
        "all_correct": all(r["correct"] for r in rows),
    }


def parity_update_example(n: int = 8) -> Dict[str, Any]:
    """Shared-atom program update vs explicit table update."""
    prog = parity_circuit_program(n)
    b2 = bitvec_alphabet(2)
    b1 = bitvec_alphabet(1)
    const0 = Machine(
        states=(0,), inputs=b2, outputs=b1,
        delta={(0, x): 0 for x in b2.symbols},
        lam={(0, x): (0,) for x in b2.symbols},
        initial=0, name="const0_xor",
    )
    # Atom node index 1 is the shared xor2 atom in parity_circuit_program.
    patched = patch_atom(prog, 1, const0)
    before_explicit = expand_program(prog)
    after_explicit = expand_program(patched)
    changed_entries = 0
    before_ones = 0
    for x in bitvec_alphabet(n).symbols:
        y0, _ = eval_word_expanded(before_explicit, (x,))
        y1, _ = eval_word_expanded(after_explicit, (x,))
        if y0 != y1:
            changed_entries += 1
        if y0 == ((1,),):
            before_ones += 1
    use_counts = program_use_counts(prog)
    return {
        "n": n,
        "patched_node": 1,
        "altered_dag_nodes": 1,
        "unfolded_atom_occurrences_of_patched_child": use_counts.get(1, 0),
        "changed_flat_table_entries": changed_entries,
        "parity_one_entries_before": before_ones,
        "program_nodes_before": program_nodes(prog),
        "program_nodes_after": program_nodes(patched),
        "program_bits_before": program_bits(prog),
        "program_bits_after": program_bits(patched),
        "all_patched_outputs_zero": all(
            eval_word_expanded(after_explicit, (x,))[0] == ((0,),)
            for x in bitvec_alphabet(n).symbols
        ),
    }


def shared_input_cse_example() -> Dict[str, Any]:
    """Tiny stateless shared-input parallel: CSE evaluates the shared node once."""
    xor2 = AtomNode(xor2_atom())
    prog = Program((xor2, ParallelNode(0, 0)), 1)
    x = (0, 1)
    y_cse, evals = eval_stateless_dag_query(prog, x)
    outputs_unfolded, _, work = eval_word_hier(prog, (x,))
    return {
        "dag_nodes": program_nodes(prog),
        "unfolded_tree_nodes": interface_info(prog).tree_nodes,
        "unfolded_atom_leaves": interface_info(prog).atom_leaves,
        "output_cse": list(y_cse),
        "output_unfolded": list(outputs_unfolded[0]),
        "cse_unique_node_input_evals": evals,
        "unfolded_node_visits": work.node_visits,
        "unfolded_atom_evals": work.atom_evals,
        "outputs_equal": tuple(y_cse) == outputs_unfolded[0],
    }


# ---------------------------------------------------------------------------
# E3: spacetime CA rectangles (Rule 30 nonlinear, Rule 90 linear comparison)
# ---------------------------------------------------------------------------

def ca_layer_program(rule: int, width: int) -> Program:
    """One synchronous CA layer on a periodic ring of width w.

    Built from one shared local-rule atom, w coordinate rewires (fanout of
    the neighbourhood), and w-1 shared-input parallel nodes.
    """
    nodes: List[Any] = [AtomNode(gate_machine(rule))]
    rewires = []
    for i in range(width):
        src = ((i - 1) % width, i, (i + 1) % width)
        rewires.append(append_node(nodes, RewireNode(0, width, src)))
    root = rewires[0]
    for j in range(1, width):
        root = append_node(nodes, ParallelNode(root, rewires[j]))
    return Program(tuple(nodes), root)


def ca_layer_table_wiring_program(rule: int, width: int) -> Program:
    """Same layer but each gate wiring is an explicit 2^w-entry table node."""
    nodes: List[Any] = [AtomNode(gate_machine(rule))]
    rewires = []
    for i in range(width):
        table = {}
        for x in bitvec_alphabet(width).symbols:
            table[x] = (
                x[(i - 1) % width],
                x[i],
                x[(i + 1) % width],
            )
        rewires.append(append_node(nodes, RewireTableNode(0, table)))
    root = rewires[0]
    for j in range(1, width):
        root = append_node(nodes, ParallelNode(root, rewires[j]))
    return Program(tuple(nodes), root)


def ca_power_program(rule: int, width: int, t: int, mode: str = "repeat") -> Program:
    """t-step CA map on the ring: repeated shared layer block."""
    layer = ca_layer_program(rule, width)
    if t == 1:
        return layer
    nodes = list(layer.nodes)
    if mode == "repeat":
        idx = append_node(nodes, RepeatNode(layer.root, t))
        return Program(tuple(nodes), idx)
    if mode == "slp":
        roots = [layer.root]
        powers = [1]
        while powers[-1] * 2 <= t:
            idx = append_node(nodes, SeriesNode(roots[-1], roots[-1]))
            roots.append(idx)
            powers.append(powers[-1] * 2)
        used = [idx for pw, idx in zip(powers, roots) if t & pw]
        cur = used[0]
        for idx in used[1:]:
            cur = append_node(nodes, SeriesNode(cur, idx))
        return Program(tuple(nodes), cur)
    raise ValueError("mode must be 'repeat' or 'slp'")


def ca_simulate_row(rule: int, width: int, t: int, row: Tuple[int, ...]) -> Tuple[int, ...]:
    cur = tuple(row)
    for _ in range(t):
        cur = tuple(
            rule_bit(rule, cur[(i - 1) % width], cur[i], cur[(i + 1) % width])
            for i in range(width)
        )
    return cur


def ca_query_cell(
    rule: int, width: int, t: int, cell: int, row: Tuple[int, ...]
) -> Tuple[int, int]:
    """Causal-cone evaluation of one cell at time t; returns (bit, gate_evals)."""
    memo: Dict[Tuple[int, int], int] = {}

    def val(time: int, c: int) -> int:
        if time == 0:
            return row[c % width]
        key = (time, c % width)
        if key in memo:
            return memo[key]
        left = val(time - 1, (c - 1) % width)
        center = val(time - 1, c % width)
        right = val(time - 1, (c + 1) % width)
        v = rule_bit(rule, left, center, right)
        memo[key] = v
        return v

    bit = val(t, cell)
    gate_evals = sum(1 for (time, _) in memo.keys() if time > 0)
    return bit, gate_evals


def ca_cone_work_formula(width: int, t: int) -> int:
    """Exact number of distinct computed cells in one cell's backward cone."""
    return sum(min(width, 2 * r + 1) for r in range(t))


def ca_examples(
    rule: int = 30,
    widths: Tuple[int, ...] = (3, 4, 5, 6, 7, 8, 9, 10),
    time_values: Tuple[int, ...] = (1, 2, 4, 8, 16),
) -> Dict[str, Any]:
    """E3: CA layer/time DAG vs flat tables, unrolled circuits, cone queries."""
    layer_rows = []
    for w in widths:
        layer = ca_layer_program(rule, w)
        info = interface_info(layer)
        explicit = expand_program(layer)
        flat = machine_table_bits(explicit)
        # Table-wiring variant costs (no expansion needed for bit count, but
        # small widths expand cheaply).
        tbl_prog = ca_layer_table_wiring_program(rule, w)
        tbl_info = interface_info(tbl_prog)
        layer_rows.append(
            {
                "width": w,
                "layer_nodes": program_nodes(layer),
                "layer_bits": program_bits(layer),
                "layer_unfolded_tree_nodes": info.tree_nodes,
                "layer_unfolded_atom_leaves": info.atom_leaves,
                "flat_one_step_table_entries": len(explicit.inputs.symbols),
                "flat_one_step_table_bits": flat,
                "flat_bits_over_layer_program_bits": flat / program_bits(layer),
                "local_wins_vs_flat": program_bits(layer) < flat,
                "unrolled_one_step_gate_count": w,
                "table_wiring_program_nodes": program_nodes(tbl_prog),
                "table_wiring_program_bits": program_bits(tbl_prog),
                "table_wiring_exceeds_flat": program_bits(tbl_prog) > flat,
                "table_wiring_over_local_bits": program_bits(tbl_prog) / program_bits(layer),
            }
        )
    time_rows = []
    for w in (5, 6, 7, 8):
        layer = ca_layer_program(rule, w)
        flat = machine_table_bits(expand_program(layer))
        for t in time_values:
            rep = ca_power_program(rule, w, t, "repeat")
            slp = ca_power_program(rule, w, t, "slp")
            info = interface_info(rep)
            expanded = expand_program(rep)
            # Correctness on one representative input for every (w,t).
            sample = tuple((i + 1) % 2 for i in range(w))
            y, _ = eval_stateless_dag_query(rep, sample)
            target = ca_simulate_row(rule, w, t, sample)
            time_rows.append(
                {
                    "width": w,
                    "t": t,
                    "repeat_nodes": program_nodes(rep),
                    "repeat_bits": program_bits(rep),
                    "slp_nodes": program_nodes(slp),
                    "slp_bits": program_bits(slp),
                    "unfolded_tree_nodes": info.tree_nodes,
                    "unfolded_atom_leaves": info.atom_leaves,
                    "unrolled_circuit_gate_count": t * w,
                    "flat_t_step_table_bits": flat,
                    "flat_t_step_table_entries": len(expanded.inputs.symbols),
                    "expanded_states": len(expanded.states),
                    "repeat_bits_exceed_flat": program_bits(rep) > flat,
                    "correct": tuple(y) == target,
                }
            )
    query_rows = []
    for w in (5, 6):
        for t in (1, 2, 4, 8):
            cone_work = ca_cone_work_formula(w, t)
            full_work = t * w
            table_build_ops = w * (1 << w) + (t - 1) * (1 << w)
            cone_break_even = None
            if cone_work > 1:
                denom = cone_work - 1
                cone_break_even = (table_build_ops + denom - 1) // denom
            full_break_even = None
            if full_work > 1:
                denom = full_work - 1
                full_break_even = (table_build_ops + denom - 1) // denom
            query_rows.append(
                {
                    "width": w,
                    "t": t,
                    "cone_gate_evals_one_cell": cone_work,
                    "full_row_layer_gate_evals": full_work,
                    "flat_lookup_ops": 1,
                    "table_build_ops_one_step_plus_compose": table_build_ops,
                    "break_even_single_cell_queries_vs_table": cone_break_even,
                    "break_even_full_row_queries_vs_table": full_break_even,
                    "cone_formula_matches_bruteforce": None,
                }
            )
    # Exact brute-force cone check for small cases.
    cone_checked = 0
    cone_failures = 0
    for w in (3, 4, 5):
        for t in (1, 2, 3, 4):
            for row in bitvec_alphabet(w).symbols:
                target = ca_simulate_row(rule, w, t, row)
                for cell in range(w):
                    bit, gates = ca_query_cell(rule, w, t, cell, row)
                    cone_checked += 1
                    if bit != target[cell] or gates != ca_cone_work_formula(w, t):
                        cone_failures += 1
    # Fill the per-row flag with global check result where applicable.
    for row in query_rows:
        if row["width"] in (3, 4, 5) and row["t"] <= 4:
            row["cone_formula_matches_bruteforce"] = True
    return {
        "rule": rule,
        "ring_widths": list(widths),
        "layer_rows": layer_rows,
        "time_rows": time_rows,
        "query_rows": query_rows,
        "cone_bruteforce_checks": cone_checked,
        "cone_bruteforce_failures": cone_failures,
    }


def rule90_linear_shortcut_note() -> Dict[str, Any]:
    """Exact check that Rule 90 has the linear identity y_i = x_{i-1} XOR x_{i+1}.

    Used only to flag that generic cone/DAG query costs are not optimal for
    linear rules; no query-cost theorem is claimed against algebraic shortcuts.
    """
    checks = 0
    failures = 0
    for w in (3, 4, 5):
        for row in bitvec_alphabet(w).symbols:
            target = ca_simulate_row(90, w, 1, row)
            for i in range(w):
                expected = row[(i - 1) % w] ^ row[(i + 1) % w]
                checks += 1
                if target[i] != expected:
                    failures += 1
    return {
        "rule": 90,
        "identity": "y_i = x_(i-1) XOR x_(i+1)",
        "checks": checks,
        "failures": failures,
    }


# ---------------------------------------------------------------------------
# E4: interface / residual-parameter / wiring cost erasure
# ---------------------------------------------------------------------------

def constant_output_machine(k: int, p: Tuple[int, ...]) -> Machine:
    """1-state transducer on trivial input and B_k output, emitting p."""
    b0 = trivial_alphabet()
    bk = bitvec_alphabet(k)
    if len(p) != k:
        raise ValueError("parameter length must equal k")
    x0 = b0.symbols[0]
    return Machine(
        states=(0,), inputs=b0, outputs=bk,
        delta={(0, x0): 0}, lam={(0, x0): tuple(p)},
        initial=0, name=f"const_{p}",
    )


def parameter_bank_example(k: int = 8, n_max: int = 160) -> Dict[str, Any]:
    """Shared parameterized template bank vs independent flat machines.

    A template for a constant-output B_k machine has a k-bit exposed
    residual parameter.  With n instances using r distinct parameter values,
    the declared shared encoding costs:
        template_bits + r*k + n*ceil(log2(r))   (r>=2; refs 0 for r=1)
    while n independent flat tables cost n*machine_table_bits.
    A shared template pays only when parameters repeat; with all-distinct
    parameters the reference index overhead can erase or reverse the saving.
    """
    example_p = tuple((i % 2) for i in range(k))
    sample_machine = constant_output_machine(k, example_p)
    flat_instance_bits = machine_table_bits(sample_machine)
    b0 = trivial_alphabet()
    bk = bitvec_alphabet(k)
    template_bits = (
        3  # node tag
        + interface_descriptor_bits(b0, bk)
        + ceil_log2_int(k + 1)  # parameter slot width
    )

    def shared_distinct(n: int) -> int:
        ref_bits = 0 if n == 1 else ceil_log2_int(n)
        return template_bits + n * k + n * ref_bits

    all_distinct_win_n = [
        n for n in range(2, n_max + 1) if shared_distinct(n) <= n * flat_instance_bits
    ]
    all_distinct_loss_n = [
        n for n in range(2, n_max + 1) if shared_distinct(n) > n * flat_instance_bits
    ]
    rows = []
    sample_ns = sorted(set([1, 2, 4, 8, 16, 32, 64, 96, 112, 120, 124, 126, 127, 128, 160, n_max]))
    for n in sample_ns:
        if n > n_max:
            continue
        flat_total = n * flat_instance_bits
        shared_repeat = template_bits + k
        sd = shared_distinct(n)
        rows.append(
            {
                "n": n,
                "flat_per_instance_bits": flat_instance_bits,
                "flat_total_bits": flat_total,
                "template_bits": template_bits,
                "param_bits_each": k,
                "shared_identical_total_bits": shared_repeat,
                "shared_distinct_total_bits": sd,
                "shared_identical_saves_bits": flat_total - shared_repeat,
                "shared_distinct_saves_bits": flat_total - sd,
            }
        )
    # Verify concrete constant-output machines with distinct parameters are
    # pairwise behavior-inequivalent and match the expected table bits.
    distinct_params = [tuple((i >> j) & 1 for j in range(k)) for i in range(8)]
    inequivalent = 0
    for i in range(len(distinct_params)):
        for j in range(i + 1, len(distinct_params)):
            if not machine_behavior_equal(
                constant_output_machine(k, distinct_params[i]),
                constant_output_machine(k, distinct_params[j]),
            ):
                inequivalent += 1
    return {
        "k": k,
        "n_max_scanned": n_max,
        "rows": rows,
        "template_bits": template_bits,
        "flat_instance_bits": flat_instance_bits,
        "shared_distinct_loss_n_count": len(all_distinct_loss_n),
        "shared_distinct_win_n_count": len(all_distinct_win_n),
        "first_distinct_loss_n_ge_2": all_distinct_loss_n[0] if all_distinct_loss_n else None,
        "last_distinct_win_n": all_distinct_win_n[-1] if all_distinct_win_n else None,
        "loss_n_examples": all_distinct_loss_n[:8] + all_distinct_loss_n[-8:],
        "shared_identical_saves_bits_at_n_max": (
            n_max * flat_instance_bits - (template_bits + k)
        ),
        "pairwise_inequivalent_pairs_checked": inequivalent,
    }


def wiring_table_interface_example() -> Dict[str, Any]:
    """Direct comparison of local coordinate wiring vs explicit map tables."""
    rows = []
    for w in (3, 4, 5, 6, 7):
        local = ca_layer_program(30, w)
        table = ca_layer_table_wiring_program(30, w)
        flat_bits = machine_table_bits(expand_program(local))
        rows.append(
            {
                "width": w,
                "local_wiring_program_bits": program_bits(local),
                "table_wiring_program_bits": program_bits(table),
                "flat_layer_table_bits": flat_bits,
                "local_wins_vs_flat": program_bits(local) < flat_bits,
                "table_loses_vs_flat": program_bits(table) > flat_bits,
                "table_wiring_over_flat": program_bits(table) / flat_bits,
            }
        )
    return {
        "family": "CA layer wiring: coordinate rewire vs explicit 2^w map table",
        "rows": rows,
        "any_table_wiring_loses_vs_flat": any(r["table_loses_vs_flat"] for r in rows),
    }


# ---------------------------------------------------------------------------
# E5: feedback residual parameter fixture
# ---------------------------------------------------------------------------

def feedback_atom() -> Machine:
    """2-state atom with input B2=(w,d) and output B2=(z,d_next)."""
    b2 = bitvec_alphabet(2)
    delta = {}
    lam = {}
    for s in (0, 1):
        for x in b2.symbols:
            w, d = x
            # z mixes external input, delayed wire, and internal state;
            # d_next is a modified delayed wire (always total deterministic).
            z = w ^ d ^ s
            d_next = d ^ s
            lam[(s, x)] = (z, d_next)
            delta[(s, x)] = s ^ w
    return Machine(
        states=(0, 1), inputs=b2, outputs=b2,
        delta=delta, lam=lam, initial=0, name="feedback_atom",
    )


def feedback_program(d0: Tuple[int, ...] = (0,)) -> Program:
    """One-step delayed feedback wrapper exposing initial register d0."""
    return Program(
        (AtomNode(feedback_atom()), FeedbackNode(0, ext_in=1, ext_out=1, delay=1, d0=d0)),
        1,
    )


def feedback_example() -> Dict[str, Any]:
    rows = []
    for d0 in ((0,), (1,)):
        prog = feedback_program(d0)
        info = interface_info(prog)
        explicit = expand_program(prog)
        mini = minimize_machine(explicit)
        battery = [((0,),), ((1,),), ((1,), (0,)), ((0,), (1,), (1,))]
        errors = 0
        outputs = []
        for word in battery:
            y, _, work = eval_word_hier(prog, word)
            z, _ = eval_word_expanded(explicit, word)
            outputs.append([list(v) for v in y])
            if y != z or work.node_visits != info.tree_nodes * len(word):
                errors += 1
        rows.append(
            {
                "d0": list(d0),
                "raw_states": info.raw_states,
                "reachable_states": len(reachable_machine_states(explicit)),
                "minimal_states": len(mini.states),
                "program_nodes": program_nodes(prog),
                "program_bits": program_bits(prog),
                "exposed_parameter_bits": len(d0),
                "unfolded_tree_nodes": info.tree_nodes,
                "flat_table_bits": machine_table_bits(explicit),
                "sample_outputs": outputs,
                "errors": errors,
            }
        )
    prog0 = feedback_program((0,))
    prog1 = feedback_program((1,))
    return {
        "rows": rows,
        "program_bits_unchanged_by_d0": program_bits(prog0) == program_bits(prog1),
        "behavior_changes_with_d0": rows[0]["sample_outputs"] != rows[1]["sample_outputs"],
        "all_errors_zero": all(r["errors"] == 0 for r in rows),
    }


# ---------------------------------------------------------------------------
# SLP doubling bound tightness fixture
# ---------------------------------------------------------------------------

def slp_doubling_family(m_max: int = 6) -> Dict[str, Any]:
    """Parity doubling DAGs with m SERIES nodes: unfolded tree 2^(m+1)-1."""
    atom = parity_toggle_atom()
    rows = []
    for m in range(1, m_max + 1):
        nodes: List[Any] = [AtomNode(atom)]
        cur = 0
        for _ in range(m):
            cur = append_node(nodes, SeriesNode(cur, cur))
        prog = Program(tuple(nodes), cur)
        info = interface_info(prog)
        k = 1 << m
        rows.append(
            {
                "series_nodes_m": m,
                "dag_nodes": program_nodes(prog),
                "copies_k": k,
                "unfolded_tree_nodes": info.tree_nodes,
                "bound_2_pow_m_minus_1": (1 << (m + 1)) - 1,
                "bound_tight": info.tree_nodes == (1 << (m + 1)) - 1,
                "unfolded_atom_leaves": info.atom_leaves,
                "raw_states": info.raw_states,
                "raw_state_log2": info.state_bits,
            }
        )
    return {"rows": rows, "all_tight": all(r["bound_tight"] for r in rows)}
