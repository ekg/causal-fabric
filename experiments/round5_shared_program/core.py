"""Exact shared-program CA streaming/transducer benchmark core (Round 5 lane 2).

The benchmark prices ``n`` identical copies of an exact finite-horizon CA block
streaming transducer under a shared-program model

    M_total(n) = M_program + n * M_state

where ``M_program`` is stored once (transition/output tables, compiled Boolean
circuits, reduced ordered BDDs, shared state encoders, environment interface
maps) and ``M_state`` is held by every copy (persistent state bits plus, for
ring embeddings, the exterior physical state bits).

Everything here is exact finite enumeration / exact integer arithmetic.  No
asymptotic claim is made from these finite sizes.  Representations that are
compiled (ANF circuits, reduced ordered BDDs) are exact syntactic objects with
explicit canonical serialization bit counts; they are deterministic compiled
representations, not global minimum circuit / BDD-size searches.  Exact
minimum-order OBDD search is provided for small variable counts and reported
separately.  Unreachable or disallowed truth-table entries are filled with 0
and documented; valid entries are verified exhaustively.
"""

from __future__ import annotations

from itertools import permutations
from typing import Dict, List, Optional, Sequence, Tuple

from experiments.context4_use import core as c4
from experiments.contextual_use import core as base

ALPHABET = base.ALPHABET
ceil_log2 = base.ceil_log2
block_step = base.block_step
endpoints_code = base.endpoints_code
normalize_rules = base.normalize_rules

#: Information needed to specify a general 3-input elementary rule truth table.
RULE_PARAMETER_BITS = 8

#: Declared candidate variable orders for compiled OBDDs (on top of exact
#: minimum-order search for small variable counts).
OBDD_CANDIDATE_NAMES = ("state_first", "boundary_first", "reverse", "interleave")


# ---------------------------------------------------------------------------
# Truth-table helpers (assignment index bit i = variable i, LSB first)
# ---------------------------------------------------------------------------


def _ceil_log2_width(n: int) -> int:
    """Bit width sufficient to index ``n`` items; at least 1."""
    return max(1, ceil_log2(n)) if n > 1 else 1


def anf_terms(truth_table: int, nvars: int) -> Tuple[int, ...]:
    """Exact algebraic normal form monomial masks (over GF(2)) of a function.

    Bit ``idx`` of ``truth_table`` is f(x) at assignment ``x = idx`` where
    bit ``i`` of ``idx`` is variable ``i``.  Returns monomial masks ``S`` such
    that f(x) = XOR_{S} prod_{i in S} x_i.
    """
    n = 1 << nvars
    arr = [(truth_table >> i) & 1 for i in range(n)]
    for i in range(nvars):
        step = 1 << i
        for mask in range(n):
            if mask & step:
                arr[mask] ^= arr[mask ^ step]
    return tuple(mask for mask in range(n) if arr[mask])


def synth_anf_circuit(functions: Sequence[int], nvars: int) -> dict:
    """Compile Boolean functions into a shared ANF AND/XOR DAG.

    Canonical serialization count (fixed header excluded): each gate stores a
    2-bit opcode (0 AND, 1 XOR) and two operand node indices of width
    ``ceil(log2(total_nodes))``; each output stores one root node index.
    Constants are nodes 0/1; variables are nodes 2..nvars+1.  Gates are
    hash-consed (commutative operands sorted) and share monomial sub-DAGs.
    """
    n_out = len(functions)
    terms_list = [anf_terms(tt, nvars) for tt in functions]
    gates: List[Tuple[int, int, int]] = []
    gate_index: Dict[Tuple[int, int, int], int] = {}
    base_gate_nodes = nvars + 2

    def make(op: int, a: int, b: int) -> int:
        if op == 0:  # AND
            if a == 0 or b == 0:
                return 0
            if a == 1:
                return b
            if b == 1:
                return a
            if a == b:
                return a
        else:  # XOR
            if a == 0:
                return b
            if b == 0:
                return a
            if a == b:
                return 0
            if a > b:
                a, b = b, a
        key = (op, a, b)
        nid = gate_index.get(key)
        if nid is not None:
            return nid
        nid = base_gate_nodes + len(gates)
        gates.append((op, a, b))
        gate_index[key] = nid
        return nid

    monomial_node: Dict[int, int] = {}

    def monomial(mask: int) -> int:
        cached = monomial_node.get(mask)
        if cached is not None:
            return cached
        vars_used = [2 + i for i in range(nvars) if (mask >> i) & 1]
        if not vars_used:
            node = 1
        else:
            def build(vs: Sequence[int]) -> int:
                if len(vs) == 1:
                    return vs[0]
                mid = len(vs) // 2
                return make(0, build(vs[:mid]), build(vs[mid:]))

            node = build(vars_used)
        monomial_node[mask] = node
        return node

    roots: List[int] = []
    for terms in terms_list:
        if not terms:
            roots.append(0)
            continue
        term_nodes = [monomial(m) for m in sorted(terms)]
        cur = term_nodes[0]
        for nd in term_nodes[1:]:
            cur = make(1, cur, nd)
        roots.append(cur)

    total_nodes = nvars + 2 + len(gates)
    idx_width = _ceil_log2_width(total_nodes)
    netlist_bits = len(gates) * (2 + 2 * idx_width) + n_out * idx_width
    and_gates = sum(1 for op, _, _ in gates if op == 0)
    return {
        "kind": "anf_dag",
        "nvars": int(nvars),
        "n_out": int(n_out),
        "functions": [int(f) for f in functions],
        "gates": gates,
        "roots": roots,
        "gate_count": len(gates),
        "and_gates": and_gates,
        "xor_gates": len(gates) - and_gates,
        "node_count": total_nodes,
        "index_width": idx_width,
        "netlist_bits": int(netlist_bits),
    }


def eval_anf_circuit(synth: dict, assignment: int) -> Tuple[int, ...]:
    """Evaluate a compiled ANF DAG at an assignment over original bit indices."""
    nvars = synth["nvars"]
    vals = [0, 1] + [(assignment >> i) & 1 for i in range(nvars)]
    for op, a, b in synth["gates"]:
        if op == 0:
            vals.append(vals[a] & vals[b])
        else:
            vals.append(vals[a] ^ vals[b])
    return tuple(vals[root] for root in synth["roots"])


def verify_anf_circuit(synth: dict) -> dict:
    """Check every truth-table entry against the compiled ANF DAG exactly."""
    nvars = synth["nvars"]
    n_out = synth["n_out"]
    functions = synth["functions"]
    checked = 0
    errors = 0
    for assignment in range(1 << nvars):
        evaluated = eval_anf_circuit(synth, assignment)
        for j in range(n_out):
            checked += 1
            if evaluated[j] != ((functions[j] >> assignment) & 1):
                errors += 1
    return {"ok": errors == 0, "checked_output_bits": checked, "errors": errors}


# ---------------------------------------------------------------------------
# Reduced ordered binary decision diagrams (exact, canonical per order)
# ---------------------------------------------------------------------------


def _reorder_truth_table(tt: int, nvars: int, order: Sequence[int]) -> int:
    """Reorder truth table so variable ``order[level]`` becomes bit ``level``."""
    out = 0
    for idx in range(1 << nvars):
        if (tt >> idx) & 1:
            new_idx = 0
            for level, var in enumerate(order):
                if (idx >> var) & 1:
                    new_idx |= 1 << level
            out |= 1 << new_idx
    return out


def synth_obdd_program(functions: Sequence[int], nvars: int, order: Sequence[int]) -> dict:
    """Build a shared reduced ordered BDD for a vector of Boolean functions.

    Variables are tested top-to-bottom in ``order``.  Nodes are shared across
    all output functions in one unique table.  Canonical serialization count
    (fixed header excluded): each nonterminal node stores a variable level
    index (``ceil(log2(nvars))`` bits when nvars>1) and two child indices
    (``ceil(log2(node_count+2))`` bits, terminals 0/1); each output stores a
    root child index.  No node has low == high.
    """
    nvars = int(nvars)
    order = tuple(int(v) for v in order)
    if sorted(order) != list(range(nvars)):
        raise ValueError("order must be a permutation of variables")
    reordered = [_reorder_truth_table(tt, nvars, order) for tt in functions]
    unique: Dict[Tuple[int, int, int], int] = {}
    nodes: List[Tuple[int, int, int]] = []

    def build(level: int, f: int, k: int) -> int:
        if f == 0:
            return 0
        if f == (1 << (1 << k)) - 1:
            return 1
        if k == 0:
            return f & 1
        half = 1 << (k - 1)
        f0 = 0
        f1 = 0
        for j in range(half):
            if (f >> (2 * j)) & 1:
                f0 |= 1 << j
            if (f >> (2 * j + 1)) & 1:
                f1 |= 1 << j
        low = build(level + 1, f0, k - 1)
        high = build(level + 1, f1, k - 1)
        if low == high:
            return low
        key = (level, low, high)
        nid = unique.get(key)
        if nid is None:
            nid = 2 + len(nodes)
            unique[key] = nid
            nodes.append((level, low, high))
        return nid

    roots = [build(0, f, nvars) for f in reordered]
    node_count = len(nodes)
    level_bits = _ceil_log2_width(nvars) if nvars > 0 else 1
    child_bits = _ceil_log2_width(node_count + 2)
    netlist_bits = node_count * (level_bits + 2 * child_bits) + len(functions) * child_bits
    return {
        "kind": "obdd",
        "nvars": nvars,
        "n_out": len(functions),
        "functions": [int(f) for f in functions],
        "order": list(order),
        "nodes": nodes,
        "roots": roots,
        "node_count": node_count,
        "level_bits": level_bits,
        "child_bits": child_bits,
        "netlist_bits": int(netlist_bits),
    }


def eval_obdd(synth: dict, assignment: int) -> Tuple[int, ...]:
    """Evaluate all output roots at an assignment over original variable bits."""
    nodes = synth["nodes"]
    order = synth["order"]
    out: List[int] = []
    for root in synth["roots"]:
        node = root
        while node >= 2:
            level, low, high = nodes[node - 2]
            var = order[level]
            if (assignment >> var) & 1:
                node = high
            else:
                node = low
        out.append(node)
    return tuple(out)


def eval_obdd_visits(synth: dict, assignment: int) -> int:
    """Number of nonterminal nodes visited across all output roots."""
    nodes = synth["nodes"]
    order = synth["order"]
    visits = 0
    for root in synth["roots"]:
        node = root
        while node >= 2:
            level, low, high = nodes[node - 2]
            var = order[level]
            visits += 1
            node = high if ((assignment >> var) & 1) else low
    return visits


def verify_obdd(synth: dict) -> dict:
    """Check every truth-table entry and compute exact max node visits."""
    nvars = synth["nvars"]
    n_out = synth["n_out"]
    functions = synth["functions"]
    nodes = synth["nodes"]
    # Reducedness and uniqueness checks.
    errors = 0
    if any(low == high for _, low, high in nodes):
        errors += 1
    if len(set(nodes)) != len(nodes):
        errors += 1
    checked = 0
    max_visits = 0
    for assignment in range(1 << nvars):
        evaluated = eval_obdd(synth, assignment)
        visits = eval_obdd_visits(synth, assignment)
        if visits > max_visits:
            max_visits = visits
        for j in range(n_out):
            checked += 1
            if evaluated[j] != ((functions[j] >> assignment) & 1):
                errors += 1
    return {
        "ok": errors == 0,
        "checked_output_bits": checked,
        "errors": errors,
        "max_node_visits": max_visits,
    }


def candidate_orders(nvars: int, state_bits: int, boundary_bits: int) -> List[Tuple[str, Tuple[int, ...]]]:
    """Deterministic candidate variable orders (top-to-bottom)."""
    if nvars == 0:
        return [("state_first", ())]
    state = list(range(state_bits))
    boundary = list(range(state_bits, state_bits + boundary_bits))
    orders: List[Tuple[str, Tuple[int, ...]]] = []
    orders.append(("state_first", tuple(state + boundary)))
    orders.append(("boundary_first", tuple(boundary + state)))
    orders.append(("reverse", tuple(reversed(state + boundary))))
    inter: List[int] = []
    i = j = 0
    while i < len(state) or j < len(boundary):
        if i < len(state):
            inter.append(state[i])
            i += 1
        if j < len(boundary):
            inter.append(boundary[j])
            j += 1
    orders.append(("interleave", tuple(inter)))
    seen = set()
    unique_orders: List[Tuple[str, Tuple[int, ...]]] = []
    for name, order in orders:
        if order not in seen:
            seen.add(order)
            unique_orders.append((name, order))
    return unique_orders


def compile_obdd_best(
    functions: Sequence[int],
    nvars: int,
    state_bits: int,
    boundary_bits: int,
    exact_min_order: bool = False,
) -> dict:
    """Compile OBDD under declared candidate orders or exact minimum order.

    With ``exact_min_order=True`` every permutation of the variables is
    searched (intended only for small ``nvars``); otherwise the declared
    candidate orders are tried and the minimum serialized program is chosen.
    The result records which search regime was used so thresholds are never
    mislabeled as global minimum-BDD bounds.
    """
    candidate_synths = [
        synth_obdd_program(functions, nvars, order)
        for _, order in candidate_orders(nvars, state_bits, boundary_bits)
    ]
    candidate_best = min(
        x["netlist_bits"] for x in candidate_synths
    ) if candidate_synths else 0
    if exact_min_order:
        if nvars > 6:
            raise ValueError("exact minimum OBDD order search limited to nvars <= 6")
        best = None
        best_perm = None
        trials = 0
        for perm in permutations(range(nvars)):
            synth = synth_obdd_program(functions, nvars, perm)
            trials += 1
            key = (synth["netlist_bits"], synth["node_count"], perm)
            if best is None or key < best[0]:
                best = (key, synth)
                best_perm = perm
        synth = best[1]
        synth["order_name"] = "exact_min"
        synth["order_search"] = "exhaustive_all_permutations"
        synth["orders_tried"] = trials
        synth["candidate_best_netlist_bits"] = int(candidate_best)
        return synth
    best = None
    best_name = None
    trials = 0
    for name, order in candidate_orders(nvars, state_bits, boundary_bits):
        synth = synth_obdd_program(functions, nvars, order)
        trials += 1
        key = (synth["netlist_bits"], synth["node_count"], order)
        if best is None or key < best[0]:
            best = (key, synth)
            best_name = name
    synth = best[1]
    synth["order_name"] = best_name
    synth["order_search"] = "declared_candidate_orders"
    synth["orders_tried"] = trials
    synth["candidate_best_netlist_bits"] = int(candidate_best)
    return synth


# ---------------------------------------------------------------------------
# Quotient -> exact machine functions
# ---------------------------------------------------------------------------


def quotient_state_bits(quot: dict) -> int:
    return ceil_log2(max(int(c) for c in quot["class_counts"]))


def layer_function_truth_tables(
    quot: dict, layer: int, context_restricted: bool
) -> dict:
    """Exact truth tables for next-class bits and 2 output bits at one layer.

    State variable bits occupy positions 0..p-1 (LSB first, class code c).
    Boundary bits are either raw 2-bit values (positions p,p+1, values 0..3)
    or, when ``context_restricted``, a minimal code of width
    ``ceil(log2(|B_t|))`` over the sorted allowed alphabet.  Unreachable class
    codes and disallowed/unused boundary codes are filled with 0.
    """
    w, h = quot["w"], quot["h"]
    B = [tuple(int(b) for b in bt) for bt in quot["alphabet"]]
    p = quotient_state_bits(quot)
    counts = quot["class_counts"]
    k_t = int(counts[layer])
    k_next = int(counts[layer + 1])
    output_code = quot["output_code"][layer]
    trans = quot["transition_next"][layer]
    allowed = sorted(B[layer])
    if context_restricted:
        boundary_values = allowed
        c_bits = ceil_log2(len(boundary_values)) if len(boundary_values) > 1 else 0
    else:
        boundary_values = list(ALPHABET)
        c_bits = 2
    nvars = p + c_bits
    n_out = p + 2
    functions = [0] * n_out
    valid_cells = []
    for cid in range(k_t):
        for code, b in enumerate(boundary_values):
            assignment = cid | (code << p)
            if not context_restricted and b not in allowed:
                continue
            if context_restricted and code >= (1 << c_bits):
                continue
            nxt = int(trans[cid][b])
            for j in range(p):
                if (nxt >> j) & 1:
                    functions[j] |= 1 << assignment
            o = int(output_code[cid])
            if (o >> 1) & 1:
                functions[p] |= 1 << assignment
            if o & 1:
                functions[p + 1] |= 1 << assignment
            valid_cells.append((cid, b, nxt, o, assignment))
    return {
        "layer": int(layer),
        "state_bits": p,
        "boundary_bits": c_bits,
        "nvars": nvars,
        "n_out": n_out,
        "k_t": k_t,
        "k_next": k_next,
        "boundary_values": boundary_values,
        "allowed_values": allowed,
        "functions": functions,
        "valid_cells": valid_cells,
    }


def flat_machine_data(quot: dict) -> dict:
    """Flat layer-disjoint state encoding of the same finite-horizon machine.

    A flat state id is ``offset_t + class_id`` for layer ``t``; the terminal
    layer classes are included.  Because the layer is part of the state id,
    transitions are time-homogeneous (no clock/layer index input).  The
    boundary alphabet is the sorted union of layer alphabets, minimally coded;
    entries for boundary values not allowed at a state's layer and invalid
    codes are filled with 0.  A flat encoding uses a wider state register than
    the layer-specific encoding whenever more than one layer is present.
    """
    h = quot["h"]
    w = quot["w"]
    counts = [int(c) for c in quot["class_counts"]]
    offsets: List[int] = []
    acc = 0
    for k in counts:
        offsets.append(acc)
        acc += k
    total_states = acc
    p_flat = ceil_log2(total_states)
    union_B = sorted({int(b) for bt in quot["alphabet"] for b in bt})
    c_flat = ceil_log2(len(union_B)) if len(union_B) > 1 else 0
    nvars = p_flat + c_flat
    functions = [0] * (p_flat + 2)
    valid_cells = []
    for t in range(h):
        allowed = set(int(b) for b in quot["alphabet"][t])
        for cid in range(counts[t]):
            s = offsets[t] + cid
            for code, b in enumerate(union_B):
                if b not in allowed:
                    continue
                if code >= (1 << c_flat):
                    continue
                nxt = offsets[t + 1] + int(quot["transition_next"][t][cid][b])
                o = int(quot["output_code"][t][cid])
                assignment = s | (code << p_flat)
                for j in range(p_flat):
                    if (nxt >> j) & 1:
                        functions[j] |= 1 << assignment
                if (o >> 1) & 1:
                    functions[p_flat] |= 1 << assignment
                if o & 1:
                    functions[p_flat + 1] |= 1 << assignment
                valid_cells.append((s, b, nxt, o, assignment))
    # Terminal classes: output 0 (terminal payload handled by decoder).
    return {
        "offsets": offsets,
        "total_states": total_states,
        "state_bits": p_flat,
        "boundary_values": union_B,
        "boundary_bits": c_flat,
        "nvars": nvars,
        "n_out": p_flat + 2,
        "functions": functions,
        "valid_cells": valid_cells,
    }


# ---------------------------------------------------------------------------
# Compilation of generic state/input maps (encoders and terminal decoders)
# ---------------------------------------------------------------------------


def compile_map_table(
    input_bits: int,
    output_bits: int,
    mapping: Dict[int, int],
    exact_min_obdd: bool = False,
) -> dict:
    """Compile a partial input->output map into exact truth tables and programs.

    ``mapping`` keys are valid input codes; every other input code is filled
    with output 0.  ``table_bits = len(mapping) * output_bits`` matches the
    Round-4 encoder/terminal table convention; ``input_bits`` is the full
    register/address width over which the circuit/DD is defined.
    """
    functions = [0] * output_bits
    for inp, out in mapping.items():
        for j in range(output_bits):
            if (out >> j) & 1:
                functions[j] |= 1 << inp
    anf = synth_anf_circuit(functions, input_bits)
    anf_verify = verify_anf_circuit(anf)
    obdd = compile_obdd_best(
        functions, input_bits, input_bits, 0, exact_min_order=exact_min_obdd
    )
    obdd_verify = verify_obdd(obdd)
    return {
        "input_bits": int(input_bits),
        "output_bits": int(output_bits),
        "table_bits": len(mapping) * output_bits,
        "anf": {
            "program_bits": anf["netlist_bits"],
            "gate_count": anf["gate_count"],
            "node_count": anf["node_count"],
            "verify": anf_verify,
        },
        "obdd": {
            "program_bits": obdd["netlist_bits"],
            "node_count": obdd["node_count"],
            "order_name": obdd["order_name"],
            "order_search": obdd["order_search"],
            "verify": obdd_verify,
        },
    }


def compile_encoders_and_decoders(
    quot: dict,
    flat: Optional[dict] = None,
    exact_min_obdd: bool = False,
) -> dict:
    """Compile all-layer/init encoders and terminal decoder for a machine."""
    w, h = quot["w"], quot["h"]
    p = quotient_state_bits(quot)
    counts = [int(c) for c in quot["class_counts"]]
    states = [list(s) for s in quot["states"]]
    layers: List[dict] = []
    for t in range(h + 1):
        out_bits = ceil_log2(counts[t]) if counts[t] > 1 else 0
        mapping = {
            int(x): int(quot["class_of"][t][x]) for x in sorted(states[t])
        }
        res = compile_map_table(w, out_bits, mapping, exact_min_obdd=exact_min_obdd)
        layers.append(res)
    init = layers[0]
    if quot["final_interior"]:
        k_h = counts[h]
        payloads = quot["terminal_payloads"]
        dec_in_bits = ceil_log2(k_h) if k_h > 1 else 0
        mapping = {cid: int(payloads[cid]) for cid in range(k_h)}
        terminal = compile_map_table(dec_in_bits, w, mapping, exact_min_obdd=exact_min_obdd)
    else:
        terminal = {
            "input_bits": 0,
            "output_bits": 0,
            "table_bits": 0,
            "anf": {"program_bits": 0, "gate_count": 0, "node_count": 0,
                    "verify": {"ok": True, "checked_output_bits": 0, "errors": 0}},
            "obdd": {"program_bits": 0, "node_count": 0, "order_name": "none",
                     "order_search": "none",
                     "verify": {"ok": True, "checked_output_bits": 0, "errors": 0,
                               "max_node_visits": 0}},
        }
    flat_info = None
    if flat is not None:
        p_flat = flat["state_bits"]
        total = flat["total_states"]
        flat_layers: List[dict] = []
        for t in range(h + 1):
            mapping = {
                int(x): int(flat["offsets"][t] + quot["class_of"][t][x])
                for x in sorted(states[t])
            }
            flat_layers.append(
                compile_map_table(w, p_flat, mapping, exact_min_obdd=exact_min_obdd)
            )
        k_h = counts[h]
        p_term_flat = ceil_log2(total) if total > 1 else 0
        if quot["final_interior"]:
            mapping = {
                int(flat["offsets"][h] + cid): int(quot["terminal_payloads"][cid])
                for cid in range(k_h)
            }
            flat_terminal = compile_map_table(
                p_term_flat, w, mapping, exact_min_obdd=exact_min_obdd
            )
        else:
            flat_terminal = {
                "input_bits": 0, "output_bits": 0, "table_bits": 0,
                "anf": {"program_bits": 0, "gate_count": 0, "node_count": 0,
                        "verify": {"ok": True, "checked_output_bits": 0, "errors": 0}},
                "obdd": {"program_bits": 0, "node_count": 0, "order_name": "none",
                         "order_search": "none",
                         "verify": {"ok": True, "checked_output_bits": 0, "errors": 0,
                               "max_node_visits": 0}},
            }
        flat_info = {
            "layers": flat_layers,
            "init": flat_layers[0],
            "terminal": flat_terminal,
            "all_layer_table_bits": sum(l["table_bits"] for l in flat_layers),
            "init_table_bits": flat_layers[0]["table_bits"],
            "terminal_table_bits": flat_terminal["table_bits"],
            "all_layer_anf_bits": sum(l["anf"]["program_bits"] for l in flat_layers),
            "init_anf_bits": flat_layers[0]["anf"]["program_bits"],
            "terminal_anf_bits": flat_terminal["anf"]["program_bits"],
            "all_layer_anf_gates": sum(l["anf"]["gate_count"] for l in flat_layers),
            "init_anf_gates": flat_layers[0]["anf"]["gate_count"],
            "terminal_anf_gates": flat_terminal["anf"]["gate_count"],
            "all_layer_obdd_bits": sum(l["obdd"]["program_bits"] for l in flat_layers),
            "init_obdd_bits": flat_layers[0]["obdd"]["program_bits"],
            "terminal_obdd_bits": flat_terminal["obdd"]["program_bits"],
            "all_layer_obdd_nodes": sum(l["obdd"]["node_count"] for l in flat_layers),
            "init_obdd_nodes": flat_layers[0]["obdd"]["node_count"],
            "terminal_obdd_nodes": flat_terminal["obdd"]["node_count"],
            "terminal_obdd_max_visits": flat_terminal["obdd"]["verify"]["max_node_visits"],
        }
    return {
        "layers": layers,
        "init": init,
        "terminal": terminal,
        "all_layer_table_bits": sum(l["table_bits"] for l in layers),
        "init_table_bits": init["table_bits"],
        "terminal_table_bits": terminal["table_bits"],
        "all_layer_anf_bits": sum(l["anf"]["program_bits"] for l in layers),
        "init_anf_bits": init["anf"]["program_bits"],
        "terminal_anf_bits": terminal["anf"]["program_bits"],
        "all_layer_anf_gates": sum(l["anf"]["gate_count"] for l in layers),
        "init_anf_gates": init["anf"]["gate_count"],
        "terminal_anf_gates": terminal["anf"]["gate_count"],
        "all_layer_obdd_bits": sum(l["obdd"]["program_bits"] for l in layers),
        "init_obdd_bits": init["obdd"]["program_bits"],
        "terminal_obdd_bits": terminal["obdd"]["program_bits"],
        "all_layer_obdd_nodes": sum(l["obdd"]["node_count"] for l in layers),
        "init_obdd_nodes": init["obdd"]["node_count"],
        "terminal_obdd_nodes": terminal["obdd"]["node_count"],
        "terminal_obdd_max_visits": terminal["obdd"]["verify"]["max_node_visits"],
        "flat": flat_info,
    }


# ---------------------------------------------------------------------------
# Very small local-rule compiled circuit (for full-state on-the-fly reporting)
# ---------------------------------------------------------------------------


def compile_local_rule(rule: int) -> dict:
    """Compile the 3-input elementary rule truth table into ANF/OBDD forms."""
    rule = int(rule)
    # Assignment index (left, centre, right) uses the repository rule order
    # rule_bit = (rule >> (4*left + 2*centre + right)) & 1; the truth-table
    # int itself is exactly the 8-bit rule value.
    functions = [rule]
    anf = synth_anf_circuit(functions, 3)
    anf_v = verify_anf_circuit(anf)
    obdd = compile_obdd_best(functions, 3, 3, 0, exact_min_order=False)
    obdd_v = verify_obdd(obdd)
    return {
        "rule": rule,
        "anf_netlist_bits": anf["netlist_bits"],
        "anf_gate_count": anf["gate_count"],
        "anf_verify": anf_v,
        "obdd_netlist_bits": obdd["netlist_bits"],
        "obdd_node_count": obdd["node_count"],
        "obdd_verify": obdd_v,
    }


# ---------------------------------------------------------------------------
# Exact shared-program cost accounting and threshold solver
# ---------------------------------------------------------------------------


def threshold_crossing(
    name_a: str, pa: int, sa: int, name_b: str, pb: int, sb: int
) -> dict:
    """Exact integer threshold for M_A(n)=pa+n*sa vs M_B(n)=pb+n*sb, n>=1.

    Returns the strict-win regime for A (ties reported separately).  Integer
    arithmetic only; no floating-point boundaries.
    """
    pa, sa, pb, sb = int(pa), int(sa), int(pb), int(sb)
    dp = pa - pb
    ds = sa - sb
    result = {
        "a": name_a,
        "b": name_b,
        "a_program_bits": pa,
        "b_program_bits": pb,
        "a_state_bits": sa,
        "b_state_bits": sb,
        "program_diff_a_minus_b": dp,
        "state_diff_a_minus_b": ds,
        "kind": None,
        "n_star_strict_a_win": None,
        "max_n_strict_a_win": None,
        "tie_at_n": None,
        "a_always_wins": False,
        "b_always_wins": False,
        "always_tie": False,
    }
    if ds == 0:
        if dp < 0:
            result.update({
                "kind": "a_always_wins",
                "n_star_strict_a_win": 1,
                "a_always_wins": True,
            })
        elif dp == 0:
            result.update({"kind": "always_tie", "always_tie": True})
        else:
            result.update({
                "kind": "b_always_wins",
                "max_n_strict_a_win": 0,
                "b_always_wins": True,
            })
        return result
    if ds < 0:
        # A holds fewer state bits per copy; wins iff n*(-ds) > dp.
        saving = -ds
        if dp <= 0:
            result.update({
                "kind": "a_always_wins",
                "n_star_strict_a_win": 1,
                "a_always_wins": True,
            })
            return result
        n_star = dp // saving + 1
        tie = dp // saving if dp % saving == 0 else None
        if n_star <= 1:
            result.update({
                "kind": "a_always_wins",
                "n_star_strict_a_win": 1,
                "a_always_wins": True,
                "tie_at_n": tie if tie is not None and tie >= 1 else None,
            })
        else:
            result.update({
                "kind": "a_wins_from_n",
                "n_star_strict_a_win": n_star,
                "tie_at_n": tie if tie is not None and tie >= 1 else None,
            })
        return result
    # ds > 0: A holds more state bits per copy; wins iff dp + n*ds < 0.
    if dp >= 0:
        result.update({
            "kind": "b_always_wins",
            "max_n_strict_a_win": 0,
            "b_always_wins": True,
        })
        return result
    budget = -dp
    max_n = (budget - 1) // ds
    tie = budget // ds if budget % ds == 0 else None
    if max_n >= 1:
        result.update({
            "kind": "a_wins_through_n",
            "n_star_strict_a_win": 1,
            "max_n_strict_a_win": int(max_n),
            "tie_at_n": tie if tie is not None and tie >= 1 else None,
        })
    else:
        if tie is not None and tie >= 1:
            result.update({
                "kind": "b_wins_except_tie",
                "max_n_strict_a_win": 0,
                "tie_at_n": int(tie),
            })
        else:
            result.update({
                "kind": "b_always_wins",
                "max_n_strict_a_win": 0,
                "b_always_wins": True,
            })
    return result


def total_bits(mode: dict, n: int, convention: str = "full") -> int:
    if convention == "full":
        pk, sk = (
            ("program_bits_full", "state_bits_full")
            if "program_bits_full" in mode else ("pf", "sf")
        )
        return int(mode[pk]) + int(n) * int(mode[sk])
    if convention == "runtime":
        pk, sk = (
            ("program_bits_runtime", "state_bits_runtime")
            if "program_bits_runtime" in mode else ("pr", "sr")
        )
        return int(mode[pk]) + int(n) * int(mode[sk])
    raise ValueError(f"unknown convention {convention}")


# ---------------------------------------------------------------------------
# Machine program compilation for one quotient
# ---------------------------------------------------------------------------


def compile_quotient_programs(
    quot: dict,
    exact_min_obdd: bool = False,
) -> dict:
    """Compile tables, ANF circuits, OBDDs, context-parameterized circuits.

    Returns exact program-bit counts and runtime storage/work summaries for
    all representations of this quotient's minimal task machine.  All valid
    transition/output cells and all compiled truth-table entries are verified.
    """
    h = quot["h"]
    p = quotient_state_bits(quot)
    raw_layers: List[dict] = []
    ctx_layers: List[dict] = []
    for t in range(h):
        raw_data = layer_function_truth_tables(quot, t, context_restricted=False)
        ctx_data = layer_function_truth_tables(quot, t, context_restricted=True)

        raw_anf = synth_anf_circuit(raw_data["functions"], raw_data["nvars"])
        raw_anf_v = verify_anf_circuit(raw_anf)
        raw_obdd = compile_obdd_best(
            raw_data["functions"], raw_data["nvars"], p, 2,
            exact_min_order=exact_min_obdd,
        )
        raw_obdd_v = verify_obdd(raw_obdd)

        ctx_anf = synth_anf_circuit(ctx_data["functions"], ctx_data["nvars"])
        ctx_anf_v = verify_anf_circuit(ctx_anf)
        ctx_codebook_bits = len(ctx_data["allowed_values"]) * 2
        raw_layers.append({
            "data": raw_data,
            "anf": raw_anf,
            "anf_verify": raw_anf_v,
            "obdd": raw_obdd,
            "obdd_verify": raw_obdd_v,
        })
        ctx_layers.append({
            "data": ctx_data,
            "anf": ctx_anf,
            "anf_verify": ctx_anf_v,
            "codebook_bits": ctx_codebook_bits,
        })

    # Validate every valid machine cell against compiled representations.
    cell_checks = 0
    cell_errors = 0
    for t in range(h):
        raw_obj = raw_layers[t]
        for cid, b, nxt, out, assignment in raw_obj["data"]["valid_cells"]:
            expected = tuple(
                ((nxt >> j) & 1) for j in range(p)
            ) + (((out >> 1) & 1), (out & 1))
            got_anf = eval_anf_circuit(raw_obj["anf"], assignment)
            got_obdd = eval_obdd(raw_obj["obdd"], assignment)
            cell_checks += 2
            if got_anf != expected:
                cell_errors += 1
            if got_obdd != expected:
                cell_errors += 1
        ctx_obj = ctx_layers[t]
        for cid, b, nxt, out, assignment in ctx_obj["data"]["valid_cells"]:
            expected = tuple(
                ((nxt >> j) & 1) for j in range(p)
            ) + (((out >> 1) & 1), (out & 1))
            got_anf = eval_anf_circuit(ctx_obj["anf"], assignment)
            cell_checks += 1
            if got_anf != expected:
                cell_errors += 1

    def runtime_summary(layers: List[dict], kind: str) -> dict:
        if kind == "anf":
            gates = [l["anf"]["gate_count"] for l in layers]
            return {
                "gate_evals_per_layer": gates,
                "gate_evals_per_horizon": sum(gates),
                "node_visits_per_layer": None,
                "node_visits_per_horizon": None,
            }
        visits = [l["obdd_verify"]["max_node_visits"] for l in layers]
        return {
            "gate_evals_per_layer": None,
            "gate_evals_per_horizon": None,
            "node_visits_per_layer": visits,
            "node_visits_per_horizon": sum(visits),
        }

    return {
        "state_bits": p,
        "layers": raw_layers,
        "context_layers": ctx_layers,
        "anf": {
            "program_bits": sum(l["anf"]["netlist_bits"] for l in raw_layers),
            "gate_count": sum(l["anf"]["gate_count"] for l in raw_layers),
            "node_count": sum(l["anf"]["node_count"] for l in raw_layers),
            "per_layer_bits": [l["anf"]["netlist_bits"] for l in raw_layers],
            "per_layer_gates": [l["anf"]["gate_count"] for l in raw_layers],
            "runtime": runtime_summary(raw_layers, "anf"),
            "verify_errors": sum(l["anf_verify"]["errors"] for l in raw_layers),
            "verify_checked": sum(l["anf_verify"]["checked_output_bits"] for l in raw_layers),
        },
        "obdd": {
            "program_bits": sum(l["obdd"]["netlist_bits"] for l in raw_layers),
            "candidate_best_program_bits": sum(
                l["obdd"].get("candidate_best_netlist_bits", l["obdd"]["netlist_bits"])
                for l in raw_layers
            ),
            "node_count": sum(l["obdd"]["node_count"] for l in raw_layers),
            "per_layer_bits": [l["obdd"]["netlist_bits"] for l in raw_layers],
            "per_layer_nodes": [l["obdd"]["node_count"] for l in raw_layers],
            "order_names": [l["obdd"]["order_name"] for l in raw_layers],
            "order_search": sorted({l["obdd"]["order_search"] for l in raw_layers}),
            "runtime": runtime_summary(raw_layers, "obdd"),
            "verify_errors": sum(l["obdd_verify"]["errors"] for l in raw_layers),
            "verify_checked": sum(l["obdd_verify"]["checked_output_bits"] for l in raw_layers),
        },
        "context_anf": {
            "program_bits": sum(l["anf"]["netlist_bits"] for l in ctx_layers),
            "gate_count": sum(l["anf"]["gate_count"] for l in ctx_layers),
            "node_count": sum(l["anf"]["node_count"] for l in ctx_layers),
            "codebook_bits": sum(l["codebook_bits"] for l in ctx_layers),
            "per_layer_bits": [l["anf"]["netlist_bits"] for l in ctx_layers],
            "per_layer_gates": [l["anf"]["gate_count"] for l in ctx_layers],
            "runtime": runtime_summary(ctx_layers, "anf"),
            "verify_errors": sum(l["anf_verify"]["errors"] for l in ctx_layers),
            "verify_checked": sum(l["anf_verify"]["checked_output_bits"] for l in ctx_layers),
        },
        "cell_checks": cell_checks,
        "cell_errors": cell_errors,
    }


def compile_flat_programs(
    quot: dict,
    flat: dict,
    exact_min_obdd: bool = False,
) -> dict:
    """Compile flat-state table, ANF circuit and OBDD representations."""
    p_flat = flat["state_bits"]
    c_flat = flat["boundary_bits"]
    nvars = flat["nvars"]
    functions = flat["functions"]
    counts = [int(c) for c in quot["class_counts"]]
    h = quot["h"]
    nonterminal_states = sum(counts[:h])
    union_size = len(flat["boundary_values"])
    # Flat table: one row per nonterminal flat state x allowed union value.
    entries = nonterminal_states * union_size
    next_bits = entries * p_flat
    output_bits = nonterminal_states * 2
    table_program_bits = next_bits + output_bits
    codebook_bits = union_size * 2
    anf = synth_anf_circuit(functions, nvars)
    anf_v = verify_anf_circuit(anf)
    obdd = compile_obdd_best(
        functions, nvars, p_flat, c_flat,
        exact_min_order=(exact_min_obdd and nvars <= 6),
    )
    obdd_v = verify_obdd(obdd)
    checks = 0
    errors = 0
    for s, b, nxt, out, assignment in flat["valid_cells"]:
        expected = tuple(((nxt >> j) & 1) for j in range(p_flat)) + (
            (out >> 1) & 1, out & 1
        )
        got_anf = eval_anf_circuit(anf, assignment)
        got_obdd = eval_obdd(obdd, assignment)
        checks += 2
        if got_anf != expected:
            errors += 1
        if got_obdd != expected:
            errors += 1
    return {
        "state_bits": p_flat,
        "total_states": flat["total_states"],
        "table_program_bits": int(table_program_bits),
        "table_entries": int(entries),
        "codebook_bits": int(codebook_bits),
        "anf": {
            "program_bits": anf["netlist_bits"],
            "gate_count": anf["gate_count"],
            "node_count": anf["node_count"],
            "verify_errors": anf_v["errors"],
            "verify_checked": anf_v["checked_output_bits"],
        },
        "obdd": {
            "program_bits": obdd["netlist_bits"],
            "node_count": obdd["node_count"],
            "order_name": obdd["order_name"],
            "order_search": obdd["order_search"],
            "verify_errors": obdd_v["errors"],
            "verify_checked": obdd_v["checked_output_bits"],
            "max_node_visits": obdd_v["max_node_visits"],
        },
        "cell_checks": checks,
        "cell_errors": errors,
    }


def full_state_shared_table_bits(quot: dict) -> dict:
    """Program bits for a shared open-block full-state next-state table."""
    h = quot["h"]
    states = quot["states"]
    B = quot["alphabet"]
    entries = 0
    table_bits = 0
    for t in range(h):
        n_next = len(states[t + 1])
        w_next = ceil_log2(n_next) if n_next > 1 else 0
        row_entries = len(states[t]) * len(B[t])
        entries += row_entries
        table_bits += row_entries * w_next
    return {"entries": entries, "program_bits": table_bits}


# ---------------------------------------------------------------------------
# Mode construction for one (rule, config, environment) row
# ---------------------------------------------------------------------------


def _mode(
    block_state_bits: int,
    env_state_bits: int,
    program_bits_full: int,
    program_bits_runtime: int,
    state_bits_full: Optional[int] = None,
    state_bits_runtime: Optional[int] = None,
    program_gate_count: Optional[int] = None,
    program_gate_count_runtime: Optional[int] = None,
    program_node_count: Optional[int] = None,
    program_node_count_runtime: Optional[int] = None,
    program_table_entries: Optional[int] = None,
    runtime_block_cell_evals_per_step: int = 0,
    runtime_table_lookups_per_step: int = 0,
    runtime_gate_evals_per_horizon: Optional[int] = None,
    runtime_bdd_node_visits_per_horizon: Optional[int] = None,
    runtime_boundary_input_bits_per_horizon: int = 0,
    components: Optional[dict] = None,
) -> dict:
    default_state = int(block_state_bits) + int(env_state_bits)
    s_full = default_state if state_bits_full is None else int(state_bits_full)
    s_runtime = default_state if state_bits_runtime is None else int(state_bits_runtime)
    return {
        "block_state_bits": int(block_state_bits),
        "env_state_bits": int(env_state_bits),
        "program_bits_full": int(program_bits_full),
        "program_bits_runtime": int(program_bits_runtime),
        "state_bits_full": s_full,
        "state_bits_runtime": s_runtime,
        "program_gate_count": None if program_gate_count is None else int(program_gate_count),
        "program_gate_count_runtime": (
            None if program_gate_count_runtime is None else int(program_gate_count_runtime)
        ),
        "program_node_count": None if program_node_count is None else int(program_node_count),
        "program_node_count_runtime": (
            None if program_node_count_runtime is None else int(program_node_count_runtime)
        ),
        "program_table_entries": (
            None if program_table_entries is None else int(program_table_entries)
        ),
        "runtime_block_cell_evals_per_step": int(runtime_block_cell_evals_per_step),
        "runtime_table_lookups_per_step": int(runtime_table_lookups_per_step),
        "runtime_gate_evals_per_horizon": (
            None if runtime_gate_evals_per_horizon is None
            else int(runtime_gate_evals_per_horizon)
        ),
        "runtime_bdd_node_visits_per_horizon": (
            None if runtime_bdd_node_visits_per_horizon is None
            else int(runtime_bdd_node_visits_per_horizon)
        ),
        "runtime_boundary_input_bits_per_horizon": int(runtime_boundary_input_bits_per_horizon),
        "components": components or {},
    }


def _encoder_verify_totals(enc: dict) -> dict:
    checks = 0
    errors = 0
    tables = [enc["layers"], [enc["terminal"]]]
    if enc.get("flat") is not None:
        tables.append(enc["flat"]["layers"])
        tables.append([enc["flat"]["terminal"]])
    for group in tables:
        for entry in group:
            checks += int(entry["anf"]["verify"]["checked_output_bits"])
            checks += int(entry["obdd"]["verify"]["checked_output_bits"])
            errors += int(entry["anf"]["verify"]["errors"])
            errors += int(entry["obdd"]["verify"]["errors"])
            if not entry["anf"]["verify"]["ok"] or not entry["obdd"]["verify"]["ok"]:
                errors += 1
    return {"checked_output_bits": checks, "errors": errors}


def build_modes(
    quot_ctx: dict,
    env_ctx: dict,
    quot_free: dict,
    rule: int,
    exact_min_obdd: bool = False,
) -> dict:
    """Build all shared-program mode costs and verification totals for a row."""
    w, h = quot_ctx["w"], quot_ctx["h"]
    free_env = base.free_environment(h)
    ctx_cost = c4.extended_quotient_cost(quot_ctx, env_ctx, charge_interface=True)
    free_cost = c4.extended_quotient_cost(quot_free, free_env, charge_interface=False)
    env_state = int(env_ctx["env_state_bits"])
    interface_ctx = int(env_ctx["interface_table_bits"])
    p_ctx = quotient_state_bits(quot_ctx)
    p_free = quotient_state_bits(quot_free)

    flat_data = flat_machine_data(quot_ctx)
    ctx_enc = compile_encoders_and_decoders(quot_ctx, flat_data, exact_min_obdd)
    free_enc = compile_encoders_and_decoders(quot_free, None, exact_min_obdd)
    ctx_prog = compile_quotient_programs(quot_ctx, exact_min_obdd)
    free_prog = compile_quotient_programs(quot_free, exact_min_obdd)
    flat_prog = compile_flat_programs(quot_ctx, flat_data, exact_min_obdd)
    local_rule = compile_local_rule(rule)
    full_table = full_state_shared_table_bits(quot_ctx)

    ctx_boundary_bits_h = sum(
        (ceil_log2(len(bt)) if len(bt) > 1 else 0)
        for bt in quot_ctx["alphabet"]
    )
    free_boundary_bits_h = 2 * h
    flat_boundary_bits_h = int(flat_data["boundary_bits"]) * h

    # Common component snapshots.
    ctx_table_components = {
        "transition_bits": int(ctx_cost["transition_bits"]),
        "output_class_bits": int(ctx_cost["output_class_bits"]),
        "next_class_bits": int(ctx_cost["next_class_bits"]),
        "terminal_output_table_bits": int(ctx_cost["terminal_output_table_bits"]),
        "init_encoder_table_bits": int(ctx_cost["initialization_encoder_bits"]),
        "all_layer_encoder_table_bits": int(ctx_cost["all_layer_encoder_bits"]),
        "interface_bits": interface_ctx,
        "transition_entries": int(ctx_cost["transition_entries"]),
        "preprocessing_transitions": int(ctx_cost["preprocessing_transitions"]),
        "preprocessing_cell_evals": int(ctx_cost["preprocessing_cell_evals"]),
        "environment_interface_table_bits": int(ctx_cost["interface_table_bits"]),
    }
    free_table_components = {
        "transition_bits": int(free_cost["transition_bits"]),
        "terminal_output_table_bits": int(free_cost["terminal_output_table_bits"]),
        "init_encoder_table_bits": int(free_cost["initialization_encoder_bits"]),
        "all_layer_encoder_table_bits": int(free_cost["all_layer_encoder_bits"]),
        "transition_entries": int(free_cost["transition_entries"]),
    }
    compiled_components = {
        "ctx_anf_transition_bits": int(ctx_prog["anf"]["program_bits"]),
        "ctx_anf_transition_gates": int(ctx_prog["anf"]["gate_count"]),
        "ctx_anf_terminal_bits": int(ctx_enc["terminal_anf_bits"]),
        "ctx_anf_all_layer_encoder_bits": int(ctx_enc["all_layer_anf_bits"]),
        "ctx_anf_init_encoder_bits": int(ctx_enc["init_anf_bits"]),
        "ctx_obdd_transition_bits": int(ctx_prog["obdd"]["program_bits"]),
        "ctx_obdd_candidate_best_transition_bits": int(
            ctx_prog["obdd"]["candidate_best_program_bits"]
        ),
        "ctx_obdd_transition_nodes": int(ctx_prog["obdd"]["node_count"]),
        "ctx_obdd_terminal_bits": int(ctx_enc["terminal_obdd_bits"]),
        "ctx_obdd_all_layer_encoder_bits": int(ctx_enc["all_layer_obdd_bits"]),
        "ctx_obdd_init_encoder_bits": int(ctx_enc["init_obdd_bits"]),
        "ctx_obdd_order_names": list(ctx_prog["obdd"]["order_names"]),
        "ctx_obdd_order_search": list(ctx_prog["obdd"]["order_search"]),
        "ctx_context_anf_transition_bits": int(ctx_prog["context_anf"]["program_bits"]),
        "ctx_context_anf_gates": int(ctx_prog["context_anf"]["gate_count"]),
        "ctx_context_codebook_bits": int(ctx_prog["context_anf"]["codebook_bits"]),
        "free_anf_transition_bits": int(free_prog["anf"]["program_bits"]),
        "free_obdd_transition_bits": int(free_prog["obdd"]["program_bits"]),
        "full_table_entries": int(full_table["entries"]),
        "full_table_bits": int(full_table["program_bits"]),
        "local_rule_anf_bits": int(local_rule["anf_netlist_bits"]),
        "local_rule_anf_gates": int(local_rule["anf_gate_count"]),
        "local_rule_obdd_bits": int(local_rule["obdd_netlist_bits"]),
        "local_rule_obdd_nodes": int(local_rule["obdd_node_count"]),
        "flat_state_bits": int(flat_data["state_bits"]),
        "flat_total_states": int(flat_data["total_states"]),
        "flat_table_bits": int(flat_prog["table_program_bits"]),
        "flat_table_entries": int(flat_prog["table_entries"]),
        "flat_codebook_bits": int(flat_prog["codebook_bits"]),
        "flat_anf_bits": int(flat_prog["anf"]["program_bits"]),
        "flat_anf_gates": int(flat_prog["anf"]["gate_count"]),
        "flat_obdd_bits": int(flat_prog["obdd"]["program_bits"]),
        "flat_obdd_nodes": int(flat_prog["obdd"]["node_count"]),
        "flat_terminal_table_bits": int(ctx_enc["flat"]["terminal_table_bits"]),
        "flat_all_layer_encoder_table_bits": int(ctx_enc["flat"]["all_layer_table_bits"]),
        "flat_init_encoder_table_bits": int(ctx_enc["flat"]["init_table_bits"]),
        "flat_terminal_anf_bits": int(ctx_enc["flat"]["terminal_anf_bits"]),
        "flat_all_layer_anf_bits": int(ctx_enc["flat"]["all_layer_anf_bits"]),
        "flat_init_anf_bits": int(ctx_enc["flat"]["init_anf_bits"]),
        "flat_terminal_obdd_bits": int(ctx_enc["flat"]["terminal_obdd_bits"]),
        "flat_all_layer_obdd_bits": int(ctx_enc["flat"]["all_layer_obdd_bits"]),
        "flat_init_obdd_bits": int(ctx_enc["flat"]["init_obdd_bits"]),
    }

    modes: Dict[str, dict] = {}

    # 1. Full-state on-the-fly (shared rule parameter, per-copy w-bit state).
    modes["full_state_on_the_fly"] = _mode(
        w, env_state, RULE_PARAMETER_BITS, RULE_PARAMETER_BITS,
        runtime_block_cell_evals_per_step=w,
        runtime_boundary_input_bits_per_horizon=2 * h,
        components={
            "rule_parameter_bits": RULE_PARAMETER_BITS,
            "local_rule_anf_bits": int(local_rule["anf_netlist_bits"]),
            "local_rule_anf_gates": int(local_rule["anf_gate_count"]),
            "local_rule_obdd_bits": int(local_rule["obdd_netlist_bits"]),
            "local_rule_obdd_nodes": int(local_rule["obdd_node_count"]),
        },
    )

    # 2. Full-state shared next-state table (same per-copy state as on-the-fly).
    modes["full_state_shared_table"] = _mode(
        w, env_state, full_table["program_bits"], full_table["program_bits"],
        program_table_entries=full_table["entries"],
        runtime_table_lookups_per_step=1,
        runtime_boundary_input_bits_per_horizon=2 * h,
        components={"table_entries": int(full_table["entries"])},
    )

    # 3. Task-machine (contextual quotient) per-instance tables, Round-4 total.
    per_inst_full_state = (
        env_state + int(ctx_cost["persistent_bits"]) + int(ctx_cost["transition_bits"])
        + int(ctx_cost["terminal_output_table_bits"])
        + int(ctx_cost["all_layer_encoder_bits"])
        + int(ctx_cost["interface_table_bits"])
    )
    per_inst_runtime_state = (
        env_state + int(ctx_cost["persistent_bits"]) + int(ctx_cost["transition_bits"])
        + int(ctx_cost["terminal_output_table_bits"])
        + int(ctx_cost["initialization_encoder_bits"])
        + int(ctx_cost["interface_table_bits"])
    )
    modes["task_machine_per_instance_tables"] = _mode(
        p_ctx, env_state, 0, 0,
        state_bits_full=per_inst_full_state,
        state_bits_runtime=per_inst_runtime_state,
        program_table_entries=ctx_cost["transition_entries"],
        runtime_table_lookups_per_step=1,
        runtime_boundary_input_bits_per_horizon=ctx_boundary_bits_h,
        components={
            "persistent_bits": int(ctx_cost["persistent_bits"]),
            "transition_bits": int(ctx_cost["transition_bits"]),
            "terminal_output_table_bits": int(ctx_cost["terminal_output_table_bits"]),
            "init_encoder_table_bits": int(ctx_cost["initialization_encoder_bits"]),
            "all_layer_encoder_table_bits": int(ctx_cost["all_layer_encoder_bits"]),
            "interface_bits": int(ctx_cost["interface_table_bits"]),
        },
    )

    # 4. Uncontextual quotient per-instance tables.
    unctx_per_inst_full_state = (
        env_state + int(free_cost["persistent_bits"]) + int(free_cost["transition_bits"])
        + int(free_cost["terminal_output_table_bits"])
        + int(free_cost["all_layer_encoder_bits"])
    )
    unctx_per_inst_runtime_state = (
        env_state + int(free_cost["persistent_bits"]) + int(free_cost["transition_bits"])
        + int(free_cost["terminal_output_table_bits"])
        + int(free_cost["initialization_encoder_bits"])
    )
    modes["uncontextual_per_instance_tables"] = _mode(
        p_free, env_state, 0, 0,
        state_bits_full=unctx_per_inst_full_state,
        state_bits_runtime=unctx_per_inst_runtime_state,
        program_table_entries=free_cost["transition_entries"],
        runtime_table_lookups_per_step=1,
        runtime_boundary_input_bits_per_horizon=free_boundary_bits_h,
        components={
            "persistent_bits": int(free_cost["persistent_bits"]),
            "transition_bits": int(free_cost["transition_bits"]),
            "terminal_output_table_bits": int(free_cost["terminal_output_table_bits"]),
            "init_encoder_table_bits": int(free_cost["initialization_encoder_bits"]),
            "all_layer_encoder_table_bits": int(free_cost["all_layer_encoder_bits"]),
        },
    )

    # 5. Task-machine shared flattened tables.
    ctx_shared_program_full = (
        int(ctx_cost["transition_bits"]) + int(ctx_cost["terminal_output_table_bits"])
        + int(ctx_cost["all_layer_encoder_bits"]) + interface_ctx
    )
    ctx_shared_program_runtime = (
        int(ctx_cost["transition_bits"]) + int(ctx_cost["terminal_output_table_bits"])
        + int(ctx_cost["initialization_encoder_bits"]) + interface_ctx
    )
    modes["task_machine_shared_tables"] = _mode(
        p_ctx, env_state, ctx_shared_program_full, ctx_shared_program_runtime,
        program_table_entries=ctx_cost["transition_entries"],
        runtime_table_lookups_per_step=1,
        runtime_boundary_input_bits_per_horizon=ctx_boundary_bits_h,
        components=ctx_table_components,
    )

    # 6. Uncontextual shared flattened tables (free alphabet, no interface).
    free_shared_program_full = (
        int(free_cost["transition_bits"]) + int(free_cost["terminal_output_table_bits"])
        + int(free_cost["all_layer_encoder_bits"])
    )
    free_shared_program_runtime = (
        int(free_cost["transition_bits"]) + int(free_cost["terminal_output_table_bits"])
        + int(free_cost["initialization_encoder_bits"])
    )
    modes["uncontextual_shared_tables"] = _mode(
        p_free, env_state, free_shared_program_full, free_shared_program_runtime,
        program_table_entries=free_cost["transition_entries"],
        runtime_table_lookups_per_step=1,
        runtime_boundary_input_bits_per_horizon=free_boundary_bits_h,
        components=free_table_components,
    )

    # 7. Task-machine compiled ANF circuits.
    ctx_anf_full = (
        int(ctx_prog["anf"]["program_bits"]) + int(ctx_cost["terminal_output_table_bits"])
        + int(ctx_cost["all_layer_encoder_bits"]) + interface_ctx
    )
    ctx_anf_runtime = (
        int(ctx_prog["anf"]["program_bits"]) + int(ctx_cost["terminal_output_table_bits"])
        + int(ctx_cost["initialization_encoder_bits"]) + interface_ctx
    )
    ctx_anf_gates_full = int(ctx_prog["anf"]["gate_count"])
    ctx_anf_gates_runtime = int(ctx_prog["anf"]["gate_count"])
    modes["task_machine_anf_circuit"] = _mode(
        p_ctx, env_state, ctx_anf_full, ctx_anf_runtime,
        program_gate_count=ctx_anf_gates_full,
        program_gate_count_runtime=ctx_anf_gates_runtime,
        runtime_gate_evals_per_horizon=int(ctx_prog["anf"]["runtime"]["gate_evals_per_horizon"]),
        runtime_boundary_input_bits_per_horizon=2 * h,
        components={
            "transition_bits": int(ctx_prog["anf"]["program_bits"]),
            "terminal_table_bits": int(ctx_cost["terminal_output_table_bits"]),
            "all_layer_encoder_table_bits": int(ctx_cost["all_layer_encoder_bits"]),
            "init_encoder_table_bits": int(ctx_cost["initialization_encoder_bits"]),
            "interface_bits": interface_ctx,
            "transition_gates": int(ctx_prog["anf"]["gate_count"]),
        },
    )

    # 8. Uncontextual compiled ANF circuits.
    free_anf_full = (
        int(free_prog["anf"]["program_bits"]) + int(free_cost["terminal_output_table_bits"])
        + int(free_cost["all_layer_encoder_bits"])
    )
    free_anf_runtime = (
        int(free_prog["anf"]["program_bits"]) + int(free_cost["terminal_output_table_bits"])
        + int(free_cost["initialization_encoder_bits"])
    )
    free_anf_gates_full = int(free_prog["anf"]["gate_count"])
    free_anf_gates_runtime = int(free_prog["anf"]["gate_count"])
    modes["uncontextual_anf_circuit"] = _mode(
        p_free, env_state, free_anf_full, free_anf_runtime,
        program_gate_count=free_anf_gates_full,
        program_gate_count_runtime=free_anf_gates_runtime,
        runtime_gate_evals_per_horizon=int(free_prog["anf"]["runtime"]["gate_evals_per_horizon"]),
        runtime_boundary_input_bits_per_horizon=2 * h,
        components={
            "anf_transition_bits": int(free_prog["anf"]["program_bits"]),
            "anf_terminal_bits": int(free_enc["terminal_anf_bits"]),
            "anf_all_layer_encoder_bits": int(free_enc["all_layer_anf_bits"]),
            "anf_gates": int(free_prog["anf"]["gate_count"]),
        },
    )

    # 9. Task-machine compiled OBDDs.
    ctx_obdd_full = (
        int(ctx_prog["obdd"]["program_bits"]) + int(ctx_cost["terminal_output_table_bits"])
        + int(ctx_cost["all_layer_encoder_bits"]) + interface_ctx
    )
    ctx_obdd_runtime = (
        int(ctx_prog["obdd"]["program_bits"]) + int(ctx_cost["terminal_output_table_bits"])
        + int(ctx_cost["initialization_encoder_bits"]) + interface_ctx
    )
    ctx_obdd_nodes_full = int(ctx_prog["obdd"]["node_count"])
    ctx_obdd_nodes_runtime = int(ctx_prog["obdd"]["node_count"])
    modes["task_machine_obdd"] = _mode(
        p_ctx, env_state, ctx_obdd_full, ctx_obdd_runtime,
        program_node_count=ctx_obdd_nodes_full,
        program_node_count_runtime=ctx_obdd_nodes_runtime,
        runtime_bdd_node_visits_per_horizon=int(ctx_prog["obdd"]["runtime"]["node_visits_per_horizon"]),
        runtime_boundary_input_bits_per_horizon=2 * h,
        components={
            "transition_bits": int(ctx_prog["obdd"]["program_bits"]),
            "terminal_table_bits": int(ctx_cost["terminal_output_table_bits"]),
            "all_layer_encoder_table_bits": int(ctx_cost["all_layer_encoder_bits"]),
            "init_encoder_table_bits": int(ctx_cost["initialization_encoder_bits"]),
            "interface_bits": interface_ctx,
            "transition_nodes": int(ctx_prog["obdd"]["node_count"]),
            "order_names": list(ctx_prog["obdd"]["order_names"]),
            "order_search": list(ctx_prog["obdd"]["order_search"]),
        },
    )

    # 10. Uncontextual compiled OBDDs.
    free_obdd_full = (
        int(free_prog["obdd"]["program_bits"]) + int(free_cost["terminal_output_table_bits"])
        + int(free_cost["all_layer_encoder_bits"])
    )
    free_obdd_runtime = (
        int(free_prog["obdd"]["program_bits"]) + int(free_cost["terminal_output_table_bits"])
        + int(free_cost["initialization_encoder_bits"])
    )
    free_obdd_nodes_full = int(free_prog["obdd"]["node_count"])
    free_obdd_nodes_runtime = int(free_prog["obdd"]["node_count"])
    modes["uncontextual_obdd"] = _mode(
        p_free, env_state, free_obdd_full, free_obdd_runtime,
        program_node_count=free_obdd_nodes_full,
        program_node_count_runtime=free_obdd_nodes_runtime,
        runtime_bdd_node_visits_per_horizon=int(free_prog["obdd"]["runtime"]["node_visits_per_horizon"]),
        runtime_boundary_input_bits_per_horizon=2 * h,
        components={
            "obdd_transition_bits": int(free_prog["obdd"]["program_bits"]),
            "obdd_transition_nodes": int(free_prog["obdd"]["node_count"]),
            "obdd_terminal_bits": int(free_enc["terminal_obdd_bits"]),
            "obdd_all_layer_encoder_bits": int(free_enc["all_layer_obdd_bits"]),
        },
    )

    # 11. Context-restricted parameterized ANF circuit.
    ctx_param_full = (
        int(ctx_prog["context_anf"]["program_bits"])
        + int(ctx_prog["context_anf"]["codebook_bits"])
        + int(ctx_cost["terminal_output_table_bits"])
        + int(ctx_cost["all_layer_encoder_bits"]) + interface_ctx
    )
    ctx_param_runtime = (
        int(ctx_prog["context_anf"]["program_bits"])
        + int(ctx_prog["context_anf"]["codebook_bits"])
        + int(ctx_cost["terminal_output_table_bits"])
        + int(ctx_cost["initialization_encoder_bits"]) + interface_ctx
    )
    ctx_param_gates_full = int(ctx_prog["context_anf"]["gate_count"])
    ctx_param_gates_runtime = int(ctx_prog["context_anf"]["gate_count"])
    modes["context_parameterized_anf_circuit"] = _mode(
        p_ctx, env_state, ctx_param_full, ctx_param_runtime,
        program_gate_count=ctx_param_gates_full,
        program_gate_count_runtime=ctx_param_gates_runtime,
        runtime_gate_evals_per_horizon=int(ctx_prog["context_anf"]["runtime"]["gate_evals_per_horizon"]),
        runtime_boundary_input_bits_per_horizon=ctx_boundary_bits_h,
        components={
            "context_anf_transition_bits": int(ctx_prog["context_anf"]["program_bits"]),
            "context_anf_gates": int(ctx_prog["context_anf"]["gate_count"]),
            "context_codebook_bits": int(ctx_prog["context_anf"]["codebook_bits"]),
            "context_anf_per_layer_bits": list(ctx_prog["context_anf"]["per_layer_bits"]),
            "context_anf_per_layer_gates": list(ctx_prog["context_anf"]["per_layer_gates"]),
        },
    )

    # 12. Flat state-encoding shared tables.
    flat_table_full = (
        int(flat_prog["table_program_bits"]) + int(flat_prog["codebook_bits"])
        + int(ctx_enc["flat"]["terminal_table_bits"])
        + int(ctx_enc["flat"]["all_layer_table_bits"]) + interface_ctx
    )
    flat_table_runtime = (
        int(flat_prog["table_program_bits"]) + int(flat_prog["codebook_bits"])
        + int(ctx_enc["flat"]["terminal_table_bits"])
        + int(ctx_enc["flat"]["init_table_bits"]) + interface_ctx
    )
    modes["flat_state_shared_tables"] = _mode(
        flat_data["state_bits"], env_state, flat_table_full, flat_table_runtime,
        program_table_entries=flat_prog["table_entries"],
        runtime_table_lookups_per_step=1,
        runtime_boundary_input_bits_per_horizon=flat_boundary_bits_h,
        components={
            "flat_state_bits": int(flat_data["state_bits"]),
            "flat_table_bits": int(flat_prog["table_program_bits"]),
            "flat_codebook_bits": int(flat_prog["codebook_bits"]),
            "flat_terminal_table_bits": int(ctx_enc["flat"]["terminal_table_bits"]),
            "flat_all_layer_encoder_table_bits": int(ctx_enc["flat"]["all_layer_table_bits"]),
            "flat_init_encoder_table_bits": int(ctx_enc["flat"]["init_table_bits"]),
            "interface_bits": interface_ctx,
        },
    )

    # 13. Flat state-encoding compiled ANF circuit.
    flat_anf_full = (
        int(flat_prog["anf"]["program_bits"]) + int(flat_prog["codebook_bits"])
        + int(ctx_enc["flat"]["terminal_table_bits"])
        + int(ctx_enc["flat"]["all_layer_table_bits"]) + interface_ctx
    )
    flat_anf_runtime = (
        int(flat_prog["anf"]["program_bits"]) + int(flat_prog["codebook_bits"])
        + int(ctx_enc["flat"]["terminal_table_bits"])
        + int(ctx_enc["flat"]["init_table_bits"]) + interface_ctx
    )
    flat_anf_gates_full = int(flat_prog["anf"]["gate_count"])
    flat_anf_gates_runtime = int(flat_prog["anf"]["gate_count"])
    modes["flat_state_anf_circuit"] = _mode(
        flat_data["state_bits"], env_state, flat_anf_full, flat_anf_runtime,
        program_gate_count=flat_anf_gates_full,
        program_gate_count_runtime=flat_anf_gates_runtime,
        runtime_gate_evals_per_horizon=int(flat_prog["anf"]["gate_count"]) * h,
        runtime_boundary_input_bits_per_horizon=flat_boundary_bits_h,
        components={
            "flat_state_bits": int(flat_data["state_bits"]),
            "flat_anf_transition_bits": int(flat_prog["anf"]["program_bits"]),
            "flat_anf_gates": int(flat_prog["anf"]["gate_count"]),
            "flat_codebook_bits": int(flat_prog["codebook_bits"]),
            "flat_terminal_anf_bits": int(ctx_enc["flat"]["terminal_anf_bits"]),
            "flat_all_layer_encoder_anf_bits": int(ctx_enc["flat"]["all_layer_anf_bits"]),
            "flat_init_encoder_anf_bits": int(ctx_enc["flat"]["init_anf_bits"]),
        },
    )

    # 14. Flat state-encoding compiled OBDD.
    flat_obdd_full = (
        int(flat_prog["obdd"]["program_bits"]) + int(flat_prog["codebook_bits"])
        + int(ctx_enc["flat"]["terminal_table_bits"])
        + int(ctx_enc["flat"]["all_layer_table_bits"]) + interface_ctx
    )
    flat_obdd_runtime = (
        int(flat_prog["obdd"]["program_bits"]) + int(flat_prog["codebook_bits"])
        + int(ctx_enc["flat"]["terminal_table_bits"])
        + int(ctx_enc["flat"]["init_table_bits"]) + interface_ctx
    )
    flat_obdd_nodes_full = int(flat_prog["obdd"]["node_count"])
    flat_obdd_nodes_runtime = int(flat_prog["obdd"]["node_count"])
    modes["flat_state_obdd"] = _mode(
        flat_data["state_bits"], env_state, flat_obdd_full, flat_obdd_runtime,
        program_node_count=flat_obdd_nodes_full,
        program_node_count_runtime=flat_obdd_nodes_runtime,
        runtime_bdd_node_visits_per_horizon=int(flat_prog["obdd"]["max_node_visits"]) * h,
        runtime_boundary_input_bits_per_horizon=flat_boundary_bits_h,
        components={
            "flat_state_bits": int(flat_data["state_bits"]),
            "flat_obdd_transition_bits": int(flat_prog["obdd"]["program_bits"]),
            "flat_obdd_nodes": int(flat_prog["obdd"]["node_count"]),
            "flat_codebook_bits": int(flat_prog["codebook_bits"]),
            "flat_terminal_obdd_bits": int(ctx_enc["flat"]["terminal_obdd_bits"]),
            "flat_all_layer_encoder_obdd_bits": int(ctx_enc["flat"]["all_layer_obdd_bits"]),
            "flat_init_encoder_obdd_bits": int(ctx_enc["flat"]["init_obdd_bits"]),
        },
    )

    # Verification totals for this row.
    enc_ctx_v = _encoder_verify_totals(ctx_enc)
    enc_free_v = _encoder_verify_totals(free_enc)
    enc_flat_v = _encoder_verify_totals({"layers": ctx_enc["flat"]["layers"],
                                         "terminal": ctx_enc["flat"]["terminal"]})
    verification = {
        "ctx_anf_checked": int(ctx_prog["anf"]["verify_checked"]),
        "ctx_anf_errors": int(ctx_prog["anf"]["verify_errors"]),
        "ctx_obdd_checked": int(ctx_prog["obdd"]["verify_checked"]),
        "ctx_obdd_errors": int(ctx_prog["obdd"]["verify_errors"]),
        "ctx_context_anf_checked": int(ctx_prog["context_anf"]["verify_checked"]),
        "ctx_context_anf_errors": int(ctx_prog["context_anf"]["verify_errors"]),
        "ctx_cell_checks": int(ctx_prog["cell_checks"]),
        "ctx_cell_errors": int(ctx_prog["cell_errors"]),
        "free_anf_checked": int(free_prog["anf"]["verify_checked"]),
        "free_anf_errors": int(free_prog["anf"]["verify_errors"]),
        "free_obdd_checked": int(free_prog["obdd"]["verify_checked"]),
        "free_obdd_errors": int(free_prog["obdd"]["verify_errors"]),
        "free_cell_checks": int(free_prog["cell_checks"]),
        "free_cell_errors": int(free_prog["cell_errors"]),
        "flat_anf_checked": int(flat_prog["anf"]["verify_checked"]),
        "flat_anf_errors": int(flat_prog["anf"]["verify_errors"]),
        "flat_obdd_checked": int(flat_prog["obdd"]["verify_checked"]),
        "flat_obdd_errors": int(flat_prog["obdd"]["verify_errors"]),
        "flat_cell_checks": int(flat_prog["cell_checks"]),
        "flat_cell_errors": int(flat_prog["cell_errors"]),
        "encoder_checks": int(enc_ctx_v["checked_output_bits"] + enc_free_v["checked_output_bits"]
                              + enc_flat_v["checked_output_bits"]),
        "encoder_errors": int(enc_ctx_v["errors"] + enc_free_v["errors"] + enc_flat_v["errors"]),
        "local_rule_checks": int(
            local_rule["anf_verify"]["checked_output_bits"]
            + local_rule["obdd_verify"]["checked_output_bits"]
        ),
        "local_rule_errors": int(
            local_rule["anf_verify"]["errors"] + local_rule["obdd_verify"]["errors"]
        ),
    }
    verification["total_checks"] = (
        verification["ctx_anf_checked"] + verification["ctx_obdd_checked"]
        + verification["ctx_context_anf_checked"]
        + verification["free_anf_checked"] + verification["free_obdd_checked"]
        + verification["flat_anf_checked"] + verification["flat_obdd_checked"]
        + verification["encoder_checks"] + verification["local_rule_checks"]
        + verification["ctx_cell_checks"] + verification["free_cell_checks"]
        + verification["flat_cell_checks"]
    )
    verification["total_errors"] = (
        verification["ctx_anf_errors"] + verification["ctx_obdd_errors"]
        + verification["ctx_context_anf_errors"]
        + verification["free_anf_errors"] + verification["free_obdd_errors"]
        + verification["flat_anf_errors"] + verification["flat_obdd_errors"]
        + verification["encoder_errors"] + verification["local_rule_errors"]
        + verification["ctx_cell_errors"] + verification["free_cell_errors"]
        + verification["flat_cell_errors"]
    )
    if verification["total_errors"] != 0:
        raise AssertionError(f"compiled representation verification failed: {verification}")

    return {
        "modes": modes,
        "verification": verification,
        "components": {
            "ctx_table": ctx_table_components,
            "free_table": free_table_components,
            "compiled": compiled_components,
            "env": {
                "kind": env_ctx["kind"],
                "B": [list(bt) for bt in env_ctx["B"]],
                "interface_table_bits": interface_ctx,
                "env_state_bits": env_state,
                "env_reachable_states": int(env_ctx.get("env_reachable_states", 0)),
                "env_preprocessing_cell_evals": int(env_ctx.get("env_preprocessing_cell_evals", 0)),
            },
        },
        "ctx_cost": ctx_cost,
        "free_cost": free_cost,
    }


# ---------------------------------------------------------------------------
# Threshold pair table and compact serialization
# ---------------------------------------------------------------------------


THRESHOLD_PAIRS: Dict[str, Tuple[str, str]] = {
    "task_shared_tables_vs_full_otf": (
        "task_machine_shared_tables", "full_state_on_the_fly"
    ),
    "task_per_instance_tables_vs_full_otf": (
        "task_machine_per_instance_tables", "full_state_on_the_fly"
    ),
    "task_shared_tables_vs_task_per_instance_tables": (
        "task_machine_shared_tables", "task_machine_per_instance_tables"
    ),
    "task_shared_tables_vs_uncontextual_shared_tables": (
        "task_machine_shared_tables", "uncontextual_shared_tables"
    ),
    "task_anf_vs_full_otf": (
        "task_machine_anf_circuit", "full_state_on_the_fly"
    ),
    "task_obdd_vs_full_otf": (
        "task_machine_obdd", "full_state_on_the_fly"
    ),
    "task_anf_vs_task_shared_tables": (
        "task_machine_anf_circuit", "task_machine_shared_tables"
    ),
    "task_obdd_vs_task_anf": (
        "task_machine_obdd", "task_machine_anf_circuit"
    ),
    "task_obdd_vs_task_shared_tables": (
        "task_machine_obdd", "task_machine_shared_tables"
    ),
    "context_parameterized_anf_vs_task_anf": (
        "context_parameterized_anf_circuit", "task_machine_anf_circuit"
    ),
    "context_parameterized_anf_vs_task_shared_tables": (
        "context_parameterized_anf_circuit", "task_machine_shared_tables"
    ),
    "flat_tables_vs_task_shared_tables": (
        "flat_state_shared_tables", "task_machine_shared_tables"
    ),
    "flat_anf_vs_flat_tables": (
        "flat_state_anf_circuit", "flat_state_shared_tables"
    ),
    "flat_anf_vs_task_anf": (
        "flat_state_anf_circuit", "task_machine_anf_circuit"
    ),
    "flat_obdd_vs_task_obdd": (
        "flat_state_obdd", "task_machine_obdd"
    ),
    "flat_tables_vs_full_otf": (
        "flat_state_shared_tables", "full_state_on_the_fly"
    ),
    "full_shared_table_vs_full_otf": (
        "full_state_shared_table", "full_state_on_the_fly"
    ),
    "uncontextual_shared_tables_vs_full_otf": (
        "uncontextual_shared_tables", "full_state_on_the_fly"
    ),
    "uncontextual_anf_vs_full_otf": (
        "uncontextual_anf_circuit", "full_state_on_the_fly"
    ),
    "task_shared_tables_vs_uncontextual_per_instance_tables": (
        "task_machine_shared_tables", "uncontextual_per_instance_tables"
    ),
}


def compute_thresholds(
    modes: Dict[str, dict], convention: str = "full"
) -> Dict[str, dict]:
    """Compute exact thresholds for every declared mode pair under a convention."""
    if convention == "full":
        pf, sf = "program_bits_full", "state_bits_full"
    elif convention == "runtime":
        pf, sf = "program_bits_runtime", "state_bits_runtime"
    else:
        raise ValueError(f"unknown convention {convention}")
    out: Dict[str, dict] = {}
    for cname, (a, b) in THRESHOLD_PAIRS.items():
        ma, mb = modes[a], modes[b]
        res = threshold_crossing(
            a, int(ma[pf]), int(ma[sf]), b, int(mb[pf]), int(mb[sf])
        )
        out[cname] = compact_threshold(res)
    return out


def compact_threshold(res: dict) -> dict:
    return {
        "kind": res["kind"],
        "n_star": res["n_star_strict_a_win"],
        "max_n": res["max_n_strict_a_win"],
        "tie_n": res["tie_at_n"],
        "dp": res["program_diff_a_minus_b"],
        "ds": res["state_diff_a_minus_b"],
    }


THRESHOLD_LIST_FIELDS = ["kind", "n_star", "max_n", "tie_n", "dp", "ds"]


def threshold_to_list(t: dict) -> list:
    return [
        t["kind"], t["n_star"], t["max_n"], t["tie_n"], t["dp"], t["ds"]
    ]


MODE_COMPACT_FIELDS = {
    "pf": "program_bits_full",
    "pr": "program_bits_runtime",
    "sf": "state_bits_full",
    "sr": "state_bits_runtime",
    "bb": "block_state_bits",
    "es": "env_state_bits",
    "g": "program_gate_count",
    "nd": "program_node_count",
    "tb": "program_table_entries",
    "rc": "runtime_block_cell_evals_per_step",
    "rl": "runtime_table_lookups_per_step",
    "rg": "runtime_gate_evals_per_horizon",
    "rn": "runtime_bdd_node_visits_per_horizon",
    "rb": "runtime_boundary_input_bits_per_horizon",
}
