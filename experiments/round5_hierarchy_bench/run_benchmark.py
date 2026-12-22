"""Round 5 lane 6 — exact grammar/DAG-compressed CA spacetime benchmark.

Run with:
    PYTHONPATH=. python3 -m experiments.round5_hierarchy_bench.run_benchmark

Writes ``data/results.json`` and ``manifest.json`` next to this file.
All exact counts are deterministic; wall-clock timings are measured medians
and are reported separately from exact operation counts.
"""

from __future__ import annotations

import hashlib
import json
import platform
import random
import time
from pathlib import Path
from typing import Callable, Dict, Iterable, List, Sequence, Tuple

from . import ca, circuit, hierarchical, slp, tensor_dag

LANE_DIR = Path(__file__).resolve().parent
ROOT = LANE_DIR.parents[1]
DATA_DIR = LANE_DIR / "data"
RESULTS_PATH = DATA_DIR / "results.json"

HELDOUT_SEED = 20250506
HELDOUT_RULES = sorted(random.Random(HELDOUT_SEED).sample(range(256), 16))
OPEN_SIZES = [(2, 2), (2, 3), (3, 2), (3, 3)]
RING_SIZES = [(4, 2), (6, 2), (8, 3)]


# ---------------------------------------------------------------------------
# Small utilities
# ---------------------------------------------------------------------------


def ratio(num: int, den: int) -> Dict[str, object]:
    return {
        "numerator": int(num),
        "denominator": int(den),
        "value": None if den == 0 else round(num / den, 6),
    }


def stats(values: Sequence[float]) -> Dict[str, object]:
    if not values:
        return {"count": 0}
    vals = sorted(values)
    n = len(vals)
    mid = vals[n // 2] if n % 2 else (vals[n // 2 - 1] + vals[n // 2]) / 2.0
    return {
        "count": n,
        "min": round(vals[0], 6),
        "median": round(mid, 6),
        "max": round(vals[-1], 6),
        "mean": round(sum(vals) / n, 6),
    }


def int_stats(values: Sequence[int]) -> Dict[str, object]:
    return stats([float(v) for v in values])


def timed_batch_us(func: Callable[[int], object], items: Sequence[int], repeats: int = 4) -> float:
    """Median per-item wall time in microseconds over a deterministic batch."""
    if not items:
        return 0.0
    func(items[0])  # warm up
    samples: List[int] = []
    for _ in range(repeats):
        t0 = time.perf_counter_ns()
        for item in items:
            func(item)
        t1 = time.perf_counter_ns()
        samples.append(t1 - t0)
    samples.sort()
    return round(samples[len(samples) // 2] / 1000.0 / len(items), 4)


def deterministic_assignments(n_inputs: int, limit: int = 16, salt: int = 0) -> List[int]:
    total = 1 << n_inputs
    if total <= limit:
        return list(range(total))
    rng = random.Random(7000 + salt + n_inputs)
    if total <= (1 << 30):
        return sorted(rng.sample(range(total), limit))
    seen = set()
    while len(seen) < limit:
        seen.add(rng.getrandbits(n_inputs))
    return sorted(seen)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()



def open_full_assignment(rule: int, w: int, h: int, input_bits: Sequence[int]) -> Dict[str, int]:
    """Full variable assignment for an open-rectangle factor network."""
    x0 = tuple(input_bits[:w])
    boundaries = [(input_bits[w + 2 * t], input_bits[w + 2 * t + 1]) for t in range(h)]
    rows = [x0]
    x = x0
    for t in range(h):
        x = ca.step_open(x, rule, boundaries[t][0], boundaries[t][1])
        rows.append(x)
    assign: Dict[str, int] = {}
    for i in range(w):
        assign[f"I_{i}"] = rows[0][i]
        assign[f"F_{i}"] = rows[h][i]
    for t in range(h):
        assign[f"L_{t}"] = boundaries[t][0]
        assign[f"R_{t}"] = boundaries[t][1]
        assign[f"LT_{t}"] = rows[t][0]
        assign[f"RT_{t}"] = rows[t][w - 1]
    for t in range(1, h):
        for i in range(w):
            assign[f"X_{t}_{i}"] = rows[t][i]
    return assign


# ---------------------------------------------------------------------------
# A. Exhaustive all-rule exact equivalence at small sizes
# ---------------------------------------------------------------------------


def verify_all_rules() -> Dict[str, object]:
    t0 = time.perf_counter()
    open_per_rule: List[dict] = []
    open_valid_memberships = 0
    open_invalid_memberships = 0
    open_mismatches = 0
    for rule in range(256):
        w, h = 2, 2
        n_in = w + 2 * h
        table = ca.open_table(rule, w, h)
        c_simp = circuit.build_open_block_circuit(rule, w, h, simplify=True, dedupe=True)
        c_exp = circuit.build_open_block_circuit(rule, w, h, simplify=False, dedupe=False)
        pb, root = hierarchical.build_open_program(rule, w, h)
        net = tensor_dag.build_open_rectangle_network(rule, w, h)
        out_names = ca.open_output_names(w, h)
        in_names = ca.open_input_names(w, h)
        for val in range(1 << n_in):
            bits = ca.bits_of_int(val, n_in)
            want = table[val]
            got_s = ca.int_of_bits(c_simp.evaluate_outputs(bits))
            got_e = ca.int_of_bits(c_exp.evaluate_outputs(bits))
            res_h = hierarchical.eval_open_program(
                pb,
                root,
                bits[:w],
                [(bits[w + 2 * t], bits[w + 2 * t + 1]) for t in range(h)],
            )
            got_h = ca.int_of_bits(res_h["top"] + res_h["lt"] + res_h["rt"])
            if not (got_s == got_e == got_h == want):
                open_mismatches += 1
            full_assignment = open_full_assignment(rule, w, h, bits)
            if tensor_dag.membership(net, full_assignment)["value"] != 1:
                open_mismatches += 1
            open_valid_memberships += 1
            # Single output-bit flips must be rejected by the factor network.
            for j in range(len(out_names)):
                bad = dict(full_assignment)
                bad[out_names[j]] = 1 - bad[out_names[j]]
                if tensor_dag.membership(net, bad)["value"] != 0:
                    open_mismatches += 1
                open_invalid_memberships += 1
        ms = c_simp.metrics()
        me = c_exp.metrics()
        mh = hierarchical.program_metrics(root, pb)
        mf = net.program_metrics()
        ft = circuit.build_open_function_table(rule, w, h).metrics()
        open_per_rule.append(
            {
                "rule": rule,
                "simplified_circuit_bits": ms["total_program_bits"],
                "expanded_circuit_bits": me["total_program_bits"],
                "hierarchical_bits_explicit": mh["total_program_bits"],
                "hierarchical_bits_regular": mh["total_program_bits_regular_interface"],
                "factor_network_bits": mf["total_program_bits"],
                "function_table_bits": ft["function_table_bits"],
                "relation_tensor_bits": ft["relation_tensor_bits"],
                "simplified_nodes": ms["node_count"],
                "expanded_nodes": me["node_count"],
            }
        )

    ring_per_rule: List[dict] = []
    ring_valid_memberships = 0
    ring_invalid_memberships = 0
    ring_mismatches = 0
    ring_dense_mismatches = 0
    dense_rules = [0, 30, 90, 110, 150, 170, 204, 255]
    for rule in range(256):
        n, h = 3, 2
        table_top = ca.ring_table(rule, n, h, "top")
        table_sp = ca.ring_table(rule, n, h, "spacetime")
        c_simp = circuit.build_ring_circuit(rule, n, h, "top", simplify=True, dedupe=True)
        c_exp = circuit.build_ring_circuit(rule, n, h, "top", simplify=False, dedupe=False)
        c_sp = circuit.build_ring_circuit(rule, n, h, "spacetime", simplify=True, dedupe=True)
        pb, root = hierarchical.build_ring_program(rule, n, h)
        net = tensor_dag.build_ring_spacetime_network(rule, n, h)
        valid_assignments = set()
        for x0 in range(1 << n):
            bits_tmp = ca.bits_of_int(x0, n)
            rows_tmp = [tuple(bits_tmp)]
            x_tmp = tuple(bits_tmp)
            for _ in range(h):
                x_tmp = ca.step_ring(x_tmp, rule)
                rows_tmp.append(x_tmp)
            valid_assignments.add(
                tuple(rows_tmp[t][i] for t in range(h + 1) for i in range(n))
            )
        for x0 in range(1 << n):
            bits = ca.bits_of_int(x0, n)
            want_top = table_top[x0]
            got_s = ca.int_of_bits(c_simp.evaluate_outputs(bits))
            got_e = ca.int_of_bits(c_exp.evaluate_outputs(bits))
            res_h = hierarchical.eval_feedback_program(pb, root, bits, "top")
            got_h = ca.int_of_bits(res_h["top"])
            if not (got_s == got_e == got_h == want_top):
                ring_mismatches += 1
            # Spacetime output equality on the brute trajectory.
            want_sp = table_sp[x0]
            res_hsp = hierarchical.eval_feedback_program(pb, root, bits, "spacetime")
            if ca.int_of_bits(c_sp.evaluate_outputs(bits)) != want_sp:
                ring_mismatches += 1
            if ca.int_of_bits(res_hsp["spacetime"]) != want_sp:
                ring_mismatches += 1
            # Factor-network membership on the exact full trajectory.
            rows = [tuple(bits)]
            x = tuple(bits)
            for _ in range(h):
                x = ca.step_ring(x, rule)
                rows.append(x)
            assignment = {
                f"X_{t}_{i}": rows[t][i] for t in range(h + 1) for i in range(n)
            }
            if tensor_dag.membership(net, assignment)["value"] != 1:
                ring_mismatches += 1
            ring_valid_memberships += 1
            # Flip one deterministic spacetime cell; compare to the exact
            # brute trajectory support (constant rules can accept initial/final
            # flips as another valid trajectory).
            for (t, i) in ((0, 0), (h, 0)):
                bad = dict(assignment)
                bad[f"X_{t}_{i}"] = 1 - bad[f"X_{t}_{i}"]
                bad_key = tuple(bad[f"X_{tt}_{ii}"] for tt in range(h + 1) for ii in range(n))
                expected = 1 if bad_key in valid_assignments else 0
                if tensor_dag.membership(net, bad)["value"] != expected:
                    ring_mismatches += 1
                ring_invalid_memberships += 1
        ms = c_simp.metrics()
        me = c_exp.metrics()
        mh = hierarchical.program_metrics(root, pb)
        mf = net.program_metrics()
        ft = circuit.build_ring_function_table(rule, n, h, "top").metrics()
        ring_per_rule.append(
            {
                "rule": rule,
                "simplified_circuit_bits": ms["total_program_bits"],
                "expanded_circuit_bits": me["total_program_bits"],
                "hierarchical_bits_explicit": mh["total_program_bits"],
                "hierarchical_bits_regular": mh["total_program_bits_regular_interface"],
                "factor_network_bits": mf["total_program_bits"],
                "function_table_bits": ft["function_table_bits"],
                "relation_tensor_bits": ft["relation_tensor_bits"],
                "simplified_nodes": ms["node_count"],
                "expanded_nodes": me["node_count"],
            }
        )
        if rule in dense_rules:
            # Dense external tensor expansion and dense all-variable support.
            exp = tensor_dag.expand_external_tensor(net)
            ext = exp["external_variables"]
            for val in range(1 << len(ext)):
                bits = ca.bits_of_int(val, len(ext))
                assign = dict(zip(ext, bits))
                x0_bits = [assign[net.input_ports[f"I_{i}"]] for i in range(n)]
                top = ca.ring_eval(rule, n, h, x0_bits, "top")
                want = 1 if tuple(assign[net.output_ports[f"F_{i}"]] for i in range(n)) == top else 0
                if exp["array"][val] != want:
                    ring_dense_mismatches += 1
            n_ports, support = ca.ring_spacetime_support(rule, n, h)
            dense_all = ca.dense_indicator(n_ports, support)
            if sum(dense_all) != (1 << n):
                ring_dense_mismatches += 1

    elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 2)
    return {
        "open_w2_h2": {
            "rules_checked": 256,
            "input_assignments_per_rule": 1 << 6,
            "valid_membership_checks": open_valid_memberships,
            "invalid_output_flip_checks": open_invalid_memberships,
            "mismatches": open_mismatches,
            "simplified_vs_expanded_bits": stats(
                [r["expanded_circuit_bits"] / r["simplified_circuit_bits"] for r in open_per_rule]
            ),
            "hierarchical_regular_vs_expanded_bits": stats(
                [r["expanded_circuit_bits"] / r["hierarchical_bits_regular"] for r in open_per_rule]
            ),
            "hierarchical_explicit_vs_expanded_bits": stats(
                [r["expanded_circuit_bits"] / r["hierarchical_bits_explicit"] for r in open_per_rule]
            ),
            "function_table_vs_simplified_bits": stats(
                [r["function_table_bits"] / r["simplified_circuit_bits"] for r in open_per_rule]
            ),
            "per_rule": open_per_rule,
        },
        "ring_N3_h2": {
            "rules_checked": 256,
            "initial_rows_per_rule": 1 << 3,
            "valid_membership_checks": ring_valid_memberships,
            "invalid_cell_flip_checks": ring_invalid_memberships,
            "mismatches": ring_mismatches,
            "dense_tensor_mismatches": ring_dense_mismatches,
            "dense_rules_checked": dense_rules,
            "hierarchical_regular_vs_expanded_bits": stats(
                [r["expanded_circuit_bits"] / r["hierarchical_bits_regular"] for r in ring_per_rule]
            ),
            "hierarchical_explicit_vs_expanded_bits": stats(
                [r["expanded_circuit_bits"] / r["hierarchical_bits_explicit"] for r in ring_per_rule]
            ),
            "function_table_vs_simplified_bits": stats(
                [r["function_table_bits"] / r["simplified_circuit_bits"] for r in ring_per_rule]
            ),
            "per_rule": ring_per_rule,
        },
        "elapsed_ms": elapsed_ms,
    }


# ---------------------------------------------------------------------------
# B. Held-out rules and sizes: exact totals and query/update comparisons
# ---------------------------------------------------------------------------


def measure_open_record(rule: int, w: int, h: int) -> Dict[str, object]:
    n_in = w + 2 * h
    table = circuit.build_open_function_table(rule, w, h)
    c_simp = circuit.build_open_block_circuit(rule, w, h, simplify=True, dedupe=True)
    c_exp = circuit.build_open_block_circuit(rule, w, h, simplify=False, dedupe=False)
    pb, root = hierarchical.build_open_program(rule, w, h)
    # Exhaustive exact verification against the brute function table.
    mismatches = 0
    for val in range(1 << n_in):
        bits = ca.bits_of_int(val, n_in)
        want = table.table[val]
        if ca.int_of_bits(c_simp.evaluate_outputs(bits)) != want:
            mismatches += 1
        if ca.int_of_bits(c_exp.evaluate_outputs(bits)) != want:
            mismatches += 1
        res = hierarchical.eval_open_program(
            pb,
            root,
            bits[:w],
            [(bits[w + 2 * t], bits[w + 2 * t + 1]) for t in range(h)],
        )
        if ca.int_of_bits(res["top"] + res["lt"] + res["rt"]) != want:
            mismatches += 1
        if ca.int_of_bits(table.lookup(bits)) != want:
            mismatches += 1
    ms = c_simp.metrics()
    me = c_exp.metrics()
    mh = hierarchical.program_metrics(root, pb)
    mt = table.metrics()
    assignments = deterministic_assignments(n_in, 6, salt=rule + 101 * w + 1009 * h)
    # Full-output evaluation exact counts + timings.
    sample_bits = ca.bits_of_int(assignments[0], n_in)
    simp_eval = c_simp.evaluate(sample_bits)
    exp_eval = c_exp.evaluate(sample_bits)
    hier_eval = hierarchical.eval_open_program(
        pb,
        root,
        sample_bits[:w],
        [(sample_bits[w + 2 * t], sample_bits[w + 2 * t + 1]) for t in range(h)],
    )
    time_simp = timed_batch_us(lambda v: c_simp.evaluate(ca.bits_of_int(v, n_in)), assignments)
    time_exp = timed_batch_us(lambda v: c_exp.evaluate(ca.bits_of_int(v, n_in)), assignments)
    time_hier = timed_batch_us(
        lambda v: hierarchical.eval_open_program(
            pb,
            root,
            ca.bits_of_int(v, n_in)[:w],
            [
                (ca.bits_of_int(v, n_in)[w + 2 * t], ca.bits_of_int(v, n_in)[w + 2 * t + 1])
                for t in range(h)
            ],
        ),
        assignments,
    )
    time_table = timed_batch_us(lambda v: table.lookup(ca.bits_of_int(v, n_in)), assignments)
    # Single top-cell query (causal cone).
    cell = w // 2
    simp_cone = c_simp.evaluate(sample_bits, output_indices=[cell])
    exp_cone = c_exp.evaluate(sample_bits, output_indices=[cell])
    hier_cell = hierarchical.query_cell_open(
        pb,
        root,
        sample_bits[:w],
        [(sample_bits[w + 2 * t], sample_bits[w + 2 * t + 1]) for t in range(h)],
        h,
        cell,
    )
    time_hier_cell = timed_batch_us(
        lambda v: hierarchical.query_cell_open(
            pb,
            root,
            ca.bits_of_int(v, n_in)[:w],
            [
                (ca.bits_of_int(v, n_in)[w + 2 * t], ca.bits_of_int(v, n_in)[w + 2 * t + 1])
                for t in range(h)
            ],
            h,
            cell,
        ),
        assignments,
    )
    # Incremental update scan over all single-input flips.
    base_bits = [0] * n_in
    base_eval = c_simp.evaluate(base_bits, return_values=True)
    base_values = base_eval["values"]
    full_nodes = base_eval["evaluated_nodes"]
    recomputed: List[int] = []
    update_mismatches = 0
    for j in range(n_in):
        new_bits = list(base_bits)
        new_bits[j] ^= 1
        upd = c_simp.incremental_update(
            base_values, base_bits, new_bits, output_indices=None
        )
        want_out = c_simp.evaluate_outputs(new_bits)
        if tuple(upd["outputs"]) != tuple(want_out):
            update_mismatches += 1
        recomputed.append(int(upd["recomputed_nodes"]))
    new_bits0 = list(base_bits)
    new_bits0[0] ^= 1
    prev_vals0 = base_values
    time_update_full = timed_batch_us(
        lambda _i: c_simp.evaluate(base_bits), [0], repeats=5
    )
    time_update_inc = timed_batch_us(
        lambda _i: c_simp.incremental_update(
            prev_vals0, base_bits, new_bits0, output_indices=None
        ),
        [0],
        repeats=5,
    )
    full_table_update_lookups = 1
    return {
        "rule": rule,
        "width": w,
        "horizon": h,
        "n_inputs": n_in,
        "n_outputs": w + 2 * h,
        "exhaustive_mismatches": mismatches,
        "simplified_metrics": ms,
        "expanded_metrics": me,
        "hierarchical_metrics": mh,
        "full_table_metrics": mt,
        "expanded_over_simplified_bits": ratio(me["total_program_bits"], ms["total_program_bits"]),
        "expanded_over_hierarchical_explicit_bits": ratio(
            me["total_program_bits"], mh["total_program_bits"]
        ),
        "expanded_over_hierarchical_regular_bits": ratio(
            me["total_program_bits"], mh["total_program_bits_regular_interface"]
        ),
        "function_table_over_simplified_bits": ratio(
            mt["function_table_bits"], ms["total_program_bits"]
        ),
        "function_table_over_hierarchical_regular_bits": ratio(
            mt["function_table_bits"], mh["total_program_bits_regular_interface"]
        ),
        "expanded_area_over_hierarchical_regular_bits": ratio(
            w * h, mh["total_program_bits_regular_interface"]
        ),
        "full_query": {
            "simplified_evaluated_nodes": simp_eval["evaluated_nodes"],
            "simplified_rule_lookups": simp_eval["rule_lookups"],
            "expanded_evaluated_nodes": exp_eval["evaluated_nodes"],
            "hierarchical_rule_evals": hier_eval["rule_evals"],
            "hierarchical_rule_at_calls": hier_eval["rule_at_calls"],
            "table_lookup_ops": 1,
            "simplified_us": time_simp,
            "expanded_us": time_exp,
            "hierarchical_us": time_hier,
            "table_us": time_table,
        },
        "single_cell_query": {
            "cell": cell,
            "time": h,
            "simplified_evaluated_nodes": simp_cone["evaluated_nodes"],
            "expanded_evaluated_nodes": exp_cone["evaluated_nodes"],
            "hierarchical_cells_evaluated": hier_cell["cells_evaluated"],
            "hierarchical_rule_evals": hier_cell["rule_evals"],
            "hierarchical_rule_at_calls": hier_cell["rule_at_calls"],
            "hierarchical_us": time_hier_cell,
            "full_grid_cells": w * h,
        },
        "update": {
            "base_evaluated_nodes": full_nodes,
            "single_bit_flip_recomputed_min": min(recomputed),
            "single_bit_flip_recomputed_max": max(recomputed),
            "single_bit_flip_recomputed_mean": round(sum(recomputed) / len(recomputed), 3),
            "mismatches": update_mismatches,
            "sample_flip_index": 0,
            "full_eval_us": time_update_full,
            "incremental_us": time_update_inc,
            "table_update_lookups": full_table_update_lookups,
        },
    }


def measure_ring_record(rule: int, n: int, h: int, observe: str) -> Dict[str, object]:
    table = circuit.build_ring_function_table(rule, n, h, observe)
    c_simp = circuit.build_ring_circuit(rule, n, h, observe, simplify=True, dedupe=True)
    c_exp = circuit.build_ring_circuit(rule, n, h, observe, simplify=False, dedupe=False)
    pb, root = hierarchical.build_ring_program(rule, n, h)
    mismatches = 0
    for x0 in range(1 << n):
        bits = ca.bits_of_int(x0, n)
        want = table.table[x0]
        if ca.int_of_bits(c_simp.evaluate_outputs(bits)) != want:
            mismatches += 1
        if ca.int_of_bits(c_exp.evaluate_outputs(bits)) != want:
            mismatches += 1
        res = hierarchical.eval_feedback_program(pb, root, bits, observe)
        out = res["top"] if observe == "top" else res["spacetime"]
        if ca.int_of_bits(out) != want:
            mismatches += 1
        if ca.int_of_bits(table.lookup(bits)) != want:
            mismatches += 1
    ms = c_simp.metrics()
    me = c_exp.metrics()
    mh = hierarchical.program_metrics(root, pb, observe=observe)
    mt = table.metrics()
    assignments = deterministic_assignments(n, 8, salt=rule + 211 * n + 1013 * h + (0 if observe == "top" else 7))
    sample_bits = ca.bits_of_int(assignments[0], n)
    simp_eval = c_simp.evaluate(sample_bits)
    exp_eval = c_exp.evaluate(sample_bits)
    hier_eval = hierarchical.eval_feedback_program(pb, root, sample_bits, observe)
    time_simp = timed_batch_us(lambda v: c_simp.evaluate(ca.bits_of_int(v, n)), assignments)
    time_exp = timed_batch_us(lambda v: c_exp.evaluate(ca.bits_of_int(v, n)), assignments)
    time_hier = timed_batch_us(
        lambda v: hierarchical.eval_feedback_program(pb, root, ca.bits_of_int(v, n), observe),
        assignments,
    )
    time_table = timed_batch_us(lambda v: table.lookup(ca.bits_of_int(v, n)), assignments)
    # Single top-row cell query at final time (causal cone).
    cell = n // 2
    out_idx = cell if observe == "top" else (h - 1) * n + cell
    simp_cone = c_simp.evaluate(sample_bits, output_indices=[out_idx])
    exp_cone = c_exp.evaluate(sample_bits, output_indices=[out_idx])
    hier_cell = hierarchical.query_cell_ring(pb, root, sample_bits, h, cell)
    time_hier_cell = timed_batch_us(
        lambda v: hierarchical.query_cell_ring(pb, root, ca.bits_of_int(v, n), h, cell),
        assignments,
    )
    # Incremental update scan over all initial-row bit flips.
    base_bits = [0] * n
    base_eval = c_simp.evaluate(base_bits, return_values=True)
    base_values = base_eval["values"]
    full_nodes = base_eval["evaluated_nodes"]
    recomputed: List[int] = []
    update_mismatches = 0
    for j in range(n):
        new_bits = list(base_bits)
        new_bits[j] ^= 1
        upd = c_simp.incremental_update(base_values, base_bits, new_bits)
        want_out = c_simp.evaluate_outputs(new_bits)
        if tuple(upd["outputs"]) != tuple(want_out):
            update_mismatches += 1
        recomputed.append(int(upd["recomputed_nodes"]))
    new_bits0 = list(base_bits)
    new_bits0[0] ^= 1
    time_update_full = timed_batch_us(lambda _i: c_simp.evaluate(base_bits), [0], repeats=5)
    time_update_inc = timed_batch_us(
        lambda _i: c_simp.incremental_update(base_values, base_bits, new_bits0),
        [0],
        repeats=5,
    )
    return {
        "rule": rule,
        "kind": "ring",
        "width": n,
        "horizon": h,
        "observe": observe,
        "n_inputs": n,
        "n_outputs": n if observe == "top" else n * h,
        "exhaustive_mismatches": mismatches,
        "simplified_metrics": ms,
        "expanded_metrics": me,
        "hierarchical_metrics": mh,
        "full_table_metrics": mt,
        "expanded_over_simplified_bits": ratio(me["total_program_bits"], ms["total_program_bits"]),
        "expanded_over_hierarchical_explicit_bits": ratio(
            me["total_program_bits"], mh["total_program_bits"]
        ),
        "expanded_over_hierarchical_regular_bits": ratio(
            me["total_program_bits"], mh["total_program_bits_regular_interface"]
        ),
        "function_table_over_simplified_bits": ratio(
            mt["function_table_bits"], ms["total_program_bits"]
        ),
        "function_table_over_hierarchical_regular_bits": ratio(
            mt["function_table_bits"], mh["total_program_bits_regular_interface"]
        ),
        "expanded_area_over_hierarchical_regular_bits": ratio(
            n * h, mh["total_program_bits_regular_interface"]
        ),
        "full_query": {
            "simplified_evaluated_nodes": simp_eval["evaluated_nodes"],
            "simplified_rule_lookups": simp_eval["rule_lookups"],
            "expanded_evaluated_nodes": exp_eval["evaluated_nodes"],
            "hierarchical_rule_evals": hier_eval["rule_evals"],
            "hierarchical_rule_at_calls": hier_eval["rule_at_calls"],
            "table_lookup_ops": 1,
            "simplified_us": time_simp,
            "expanded_us": time_exp,
            "hierarchical_us": time_hier,
            "table_us": time_table,
        },
        "single_cell_query": {
            "cell": cell,
            "time": h,
            "simplified_evaluated_nodes": simp_cone["evaluated_nodes"],
            "expanded_evaluated_nodes": exp_cone["evaluated_nodes"],
            "hierarchical_cells_evaluated": hier_cell["cells_evaluated"],
            "hierarchical_rule_evals": hier_cell["rule_evals"],
            "hierarchical_rule_at_calls": hier_cell["rule_at_calls"],
            "hierarchical_us": time_hier_cell,
            "full_grid_cells": n * h,
        },
        "update": {
            "base_evaluated_nodes": full_nodes,
            "single_bit_flip_recomputed_min": min(recomputed),
            "single_bit_flip_recomputed_max": max(recomputed),
            "single_bit_flip_recomputed_mean": round(sum(recomputed) / len(recomputed), 3),
            "mismatches": update_mismatches,
            "sample_flip_index": 0,
            "full_eval_us": time_update_full,
            "incremental_us": time_update_inc,
            "table_update_lookups": 1,
        },
    }


def heldout_benchmark() -> Dict[str, object]:
    t0 = time.perf_counter()
    records: List[dict] = []
    for rule in HELDOUT_RULES:
        for w, h in OPEN_SIZES:
            rec = measure_open_record(rule, w, h)
            rec["kind"] = "open"
            rec["observe"] = "full"
            records.append(rec)
        for n, h in RING_SIZES:
            records.append(measure_ring_record(rule, n, h, "top"))
        # Spacetime output interface on one small ring size.
        records.append(measure_ring_record(rule, 4, 2, "spacetime"))
    mismatches = sum(r["exhaustive_mismatches"] for r in records)
    update_mismatches = sum(r["update"]["mismatches"] for r in records)
    exp_over_simp = [r["expanded_over_simplified_bits"]["value"] for r in records]
    exp_over_hier_exp = [r["expanded_over_hierarchical_explicit_bits"]["value"] for r in records]
    exp_over_hier_reg = [r["expanded_over_hierarchical_regular_bits"]["value"] for r in records]
    ft_over_simp = [r["function_table_over_simplified_bits"]["value"] for r in records]
    ft_over_hier_reg = [r["function_table_over_hierarchical_regular_bits"]["value"] for r in records]
    area_over_hier_reg = [r["expanded_area_over_hierarchical_regular_bits"]["value"] for r in records]
    summary = {
        "record_count": len(records),
        "exhaustive_mismatches": mismatches,
        "update_mismatches": update_mismatches,
        "expanded_over_simplified_bits": stats(exp_over_simp),
        "expanded_over_hierarchical_explicit_bits": stats(exp_over_hier_exp),
        "expanded_over_hierarchical_regular_bits": stats(exp_over_hier_reg),
        "function_table_over_simplified_bits": stats(ft_over_simp),
        "function_table_over_hierarchical_regular_bits": stats(ft_over_hier_reg),
        "expanded_area_over_hierarchical_regular_bits": stats(area_over_hier_reg),
        "wins": {
            "hier_regular_bits_lt_expanded_circuit": sum(
                1
                for r in records
                if r["hierarchical_metrics"]["total_program_bits_regular_interface"]
                < r["expanded_metrics"]["total_program_bits"]
            ),
            "hier_explicit_bits_lt_expanded_circuit": sum(
                1
                for r in records
                if r["hierarchical_metrics"]["total_program_bits"]
                < r["expanded_metrics"]["total_program_bits"]
            ),
            "simplified_bits_lt_expanded_circuit": sum(
                1
                for r in records
                if r["simplified_metrics"]["total_program_bits"]
                < r["expanded_metrics"]["total_program_bits"]
            ),
            "hier_regular_bits_lt_raw_area": sum(
                1
                for r in records
                if r["hierarchical_metrics"]["total_program_bits_regular_interface"]
                < r["hierarchical_metrics"]["expanded_cells"]
            ),
            "table_bits_lt_expanded_circuit": sum(
                1
                for r in records
                if r["full_table_metrics"]["function_table_bits"]
                < r["expanded_metrics"]["total_program_bits"]
            ),
        },
    }
    return {
        "heldout_seed": HELDOUT_SEED,
        "heldout_rules": HELDOUT_RULES,
        "open_sizes": OPEN_SIZES,
        "ring_sizes": RING_SIZES,
        "summary": summary,
        "records": records,
        "elapsed_ms": round((time.perf_counter() - t0) * 1000.0, 2),
    }


# ---------------------------------------------------------------------------
# C. Compressible families and negative cases
# ---------------------------------------------------------------------------


def family_constant_projection() -> List[dict]:
    cases = []
    for rule in [0, 255, 204, 170, 240]:
        for kind, width, horizon in [("open", 4, 8), ("ring", 16, 8)]:
            w, h = width, horizon
            if kind == "open":
                c_simp = circuit.build_open_block_circuit(rule, w, h, simplify=True)
                c_exp = circuit.build_open_block_circuit(rule, w, h, simplify=False, dedupe=False)
                pb, root = hierarchical.build_open_program(rule, w, h)
                mh = hierarchical.program_metrics(root, pb)
                n_in = w + 2 * h
                table = circuit.function_table_metrics_for_shape(n_in, w + 2 * h)
                eq_checks = 0
                for val in deterministic_assignments(n_in, 8, salt=rule + 1):
                    bits = ca.bits_of_int(val, n_in)
                    res = hierarchical.eval_open_program(
                        pb, root, bits[:w],
                        [(bits[w + 2 * t], bits[w + 2 * t + 1]) for t in range(h)],
                    )
                    want = ca.open_block_eval(rule, w, h, bits)
                    assert res["top"] + res["lt"] + res["rt"] == want
                    assert c_simp.evaluate_outputs(bits) == want
                    assert c_exp.evaluate_outputs(bits) == want
                    eq_checks += 1
            else:
                c_simp = circuit.build_ring_circuit(rule, w, h, "top", simplify=True)
                c_exp = circuit.build_ring_circuit(rule, w, h, "top", simplify=False, dedupe=False)
                pb, root = hierarchical.build_ring_program(rule, w, h)
                mh = hierarchical.program_metrics(root, pb)
                n_in = w
                table = circuit.function_table_metrics_for_shape(w, w)
                eq_checks = 0
                for val in deterministic_assignments(w, 16, salt=rule + 2):
                    bits = ca.bits_of_int(val, w)
                    res_h = hierarchical.eval_feedback_program(pb, root, bits, "top")
                    want = ca.ring_eval(rule, w, h, bits, "top")
                    assert tuple(res_h["top"]) == tuple(want)
                    assert tuple(c_simp.evaluate_outputs(bits)) == tuple(want)
                    assert tuple(c_exp.evaluate_outputs(bits)) == tuple(want)
                    eq_checks += 1
                lin_c = None
                if ca.linear_coefficients(rule) is not None:
                    lin_c = circuit.build_linear_ring_circuit(rule, w, h)
                    cert = circuit.verify_linear_ring_circuit(lin_c, rule, w, h)
                else:
                    cert = None
            ms = c_simp.metrics()
            me = c_exp.metrics()
            rec = {
                "rule": rule,
                "kind": kind,
                "width": w,
                "horizon": h,
                "simplified_metrics": ms,
                "expanded_metrics": me,
                "hierarchical_metrics": mh,
                "full_table_metrics": table,
                "equivalence_checks": eq_checks,
                "format": "top" if kind == "ring" else "full",
                "expanded_circuit_over_simplified_bits": ratio(
                    me["total_program_bits"], ms["total_program_bits"]
                ),
                "expanded_circuit_over_hierarchical_regular_bits": ratio(
                    me["total_program_bits"], mh["total_program_bits_regular_interface"]
                ),
                "function_table_over_simplified_bits": ratio(
                    table["function_table_bits"], ms["total_program_bits"]
                ),
                "function_table_over_hierarchical_regular_bits": ratio(
                    table["function_table_bits"], mh["total_program_bits_regular_interface"]
                ),
                "expanded_area_over_simplified_bits": ratio(w * h, ms["total_program_bits"]),
            }
            if kind == "ring" and lin_c is not None:
                lm = lin_c.metrics()
                rec["linear_power_metrics"] = lm
                rec["linear_power_certificate"] = cert
                rec["expanded_circuit_over_linear_power_bits"] = ratio(
                    me["total_program_bits"], lm["total_program_bits"]
                )
            cases.append(rec)
    return cases


def family_linear_self_similar() -> List[dict]:
    cases = []
    specs = [
        (90, 12, 4),
        (90, 24, 8),
        (90, 48, 16),
        (150, 12, 4),
        (150, 24, 8),
        (150, 8, 8),
        (60, 12, 4),
        (102, 24, 8),
    ]
    for rule, n, h in specs:
        c_lin = circuit.build_linear_ring_circuit(rule, n, h)
        cert = circuit.verify_linear_ring_circuit(c_lin, rule, n, h)
        c_simp = circuit.build_ring_circuit(rule, n, h, "top", simplify=True)
        c_exp = circuit.build_ring_circuit(rule, n, h, "top", simplify=False, dedupe=False)
        pb, root = hierarchical.build_ring_program(rule, n, h)
        mh = hierarchical.program_metrics(root, pb)
        table = circuit.function_table_metrics_for_shape(n, n)
        assignments = deterministic_assignments(n, 8, salt=rule + 31 * n + h)
        # Exact equality on deterministic samples for the unoptimized circuits;
        # basis certificate proves the linear circuit for all 2^n inputs.
        for val in assignments:
            bits = ca.bits_of_int(val, n)
            want = ca.ring_eval(rule, n, h, bits, "top")
            assert tuple(c_lin.evaluate_outputs(bits)) == tuple(want)
            assert tuple(c_simp.evaluate_outputs(bits)) == tuple(want)
            assert tuple(c_exp.evaluate_outputs(bits)) == tuple(want)
            res = hierarchical.eval_feedback_program(pb, root, bits, "top")
            assert tuple(res["top"]) == tuple(want)
        table_lookup = None
        if n <= 12:
            table_lookup = circuit.build_ring_function_table(rule, n, h, "top")
            tab = table_lookup.table
            for val in range(1 << n):
                bits = ca.bits_of_int(val, n)
                assert ca.int_of_bits(c_lin.evaluate_outputs(bits)) == tab[val]
                assert ca.int_of_bits(c_simp.evaluate_outputs(bits)) == tab[val]
        sample_bits = ca.bits_of_int(assignments[0], n)
        lin_eval = c_lin.evaluate(sample_bits)
        simp_eval = c_simp.evaluate(sample_bits)
        exp_eval = c_exp.evaluate(sample_bits)
        hier_eval = hierarchical.eval_feedback_program(pb, root, sample_bits, "top")
        time_lin = timed_batch_us(lambda v: c_lin.evaluate(ca.bits_of_int(v, n)), assignments)
        time_simp = timed_batch_us(lambda v: c_simp.evaluate(ca.bits_of_int(v, n)), assignments)
        time_exp = timed_batch_us(lambda v: c_exp.evaluate(ca.bits_of_int(v, n)), assignments)
        time_hier = timed_batch_us(
            lambda v: hierarchical.eval_feedback_program(pb, root, ca.bits_of_int(v, n), "top"),
            assignments,
        )
        if table_lookup is not None:
            time_table = timed_batch_us(lambda v: table_lookup.lookup(ca.bits_of_int(v, n)), assignments)
        else:
            time_table = None
        lm = c_lin.metrics()
        ms = c_simp.metrics()
        me = c_exp.metrics()
        cases.append(
            {
                "rule": rule,
                "kind": "ring",
                "width": n,
                "horizon": h,
                "linear_certificate": cert,
                "linear_power_metrics": lm,
                "simplified_metrics": ms,
                "expanded_metrics": me,
                "hierarchical_metrics": mh,
                "full_table_metrics": table,
                "expanded_over_linear_power_bits": ratio(
                    me["total_program_bits"], lm["total_program_bits"]
                ),
                "simplified_over_linear_power_bits": ratio(
                    ms["total_program_bits"], lm["total_program_bits"]
                ),
                "function_table_over_linear_power_bits": ratio(
                    table["function_table_bits"], lm["total_program_bits"]
                ),
                "expanded_area_over_linear_power_bits": ratio(n * h, lm["total_program_bits"]),
                "evaluation": {
                    "linear_power_evaluated_nodes": lin_eval["evaluated_nodes"],
                    "linear_power_rule_lookups": lin_eval["rule_lookups"],
                    "simplified_evaluated_nodes": simp_eval["evaluated_nodes"],
                    "expanded_evaluated_nodes": exp_eval["evaluated_nodes"],
                    "hierarchical_rule_evals": hier_eval["rule_evals"],
                    "hierarchical_rule_at_calls": hier_eval["rule_at_calls"],
                    "linear_power_us": time_lin,
                    "simplified_us": time_simp,
                    "expanded_us": time_exp,
                    "hierarchical_us": time_hier,
                    "table_us": time_table,
                },
                "expanded_over_linear_power_eval_nodes": ratio(
                    exp_eval["evaluated_nodes"], lin_eval["evaluated_nodes"]
                ),
            }
        )
    return cases


def family_series_power() -> List[dict]:
    cases = []
    specs = [(30, 2, h) for h in (4, 8, 16, 32, 64)] + [
        (110, 4, 16),
        (90, 2, 32),
        (0, 2, 64),
    ]
    for rule, w, h in specs:
        pb, root = hierarchical.build_open_program(rule, w, h)
        mh = hierarchical.program_metrics(root, pb)
        c_simp = circuit.build_open_block_circuit(rule, w, h, simplify=True)
        c_exp = circuit.build_open_block_circuit(rule, w, h, simplify=False, dedupe=False)
        ms = c_simp.metrics()
        me = c_exp.metrics()
        table = circuit.build_open_function_table(rule, w, h).metrics() if w + 2 * h <= 12 else None
        n_in = w + 2 * h
        full_table_bits = (1 << n_in) * (w + 2 * h)
        sample_vals = deterministic_assignments(n_in, 8, salt=rule + 101 * w + 17 * h)
        exact_checks = 0
        for val in sample_vals:
            bits = ca.bits_of_int(val, n_in)
            res = hierarchical.eval_open_program(
                pb, root, bits[:w],
                [(bits[w + 2 * t], bits[w + 2 * t + 1]) for t in range(h)],
            )
            want = ca.run_open(rule, w, h, bits[:w],
                               [(bits[w + 2 * t], bits[w + 2 * t + 1]) for t in range(h)])
            assert (res["top"], res["lt"], res["rt"]) == want
            assert ca.int_of_bits(c_simp.evaluate_outputs(bits)) == ca.int_of_bits(want[0] + want[1] + want[2])
            assert ca.int_of_bits(c_exp.evaluate_outputs(bits)) == ca.int_of_bits(want[0] + want[1] + want[2])
            exact_checks += 1
        # Use all inputs when small enough for exhaustive check.
        if n_in <= 9:
            exact_checks = 0
            for val in range(1 << n_in):
                bits = ca.bits_of_int(val, n_in)
                bounds = [(bits[w + 2 * t], bits[w + 2 * t + 1]) for t in range(h)]
                res = hierarchical.eval_open_program(pb, root, bits[:w], bounds)
                want = ca.run_open(rule, w, h, bits[:w], bounds)
                assert (res["top"], res["lt"], res["rt"]) == want
                assert ca.int_of_bits(c_simp.evaluate_outputs(bits)) == ca.int_of_bits(want[0] + want[1] + want[2])
                exact_checks += 1
        sample_bits = ca.bits_of_int(deterministic_assignments(n_in, 1, salt=77)[0], n_in)
        bounds_sample = [
            (sample_bits[w + 2 * t], sample_bits[w + 2 * t + 1]) for t in range(h)
        ]
        hier_eval = hierarchical.eval_open_program(pb, root, sample_bits[:w], bounds_sample)
        simp_eval = c_simp.evaluate(sample_bits)
        exp_eval = c_exp.evaluate(sample_bits)
        assignments = deterministic_assignments(n_in, 8, salt=rule + 5)
        time_hier = timed_batch_us(
            lambda v: hierarchical.eval_open_program(
                pb,
                root,
                ca.bits_of_int(v, n_in)[:w],
                [
                    (ca.bits_of_int(v, n_in)[w + 2 * t], ca.bits_of_int(v, n_in)[w + 2 * t + 1])
                    for t in range(h)
                ],
            ),
            assignments,
        )
        time_simp = timed_batch_us(
            lambda v: c_simp.evaluate(ca.bits_of_int(v, n_in)), assignments
        )
        time_exp = timed_batch_us(
            lambda v: c_exp.evaluate(ca.bits_of_int(v, n_in)), assignments
        )
        cases.append(
            {
                "rule": rule,
                "kind": "open",
                "width": w,
                "horizon": h,
                "hierarchical_metrics": mh,
                "simplified_metrics": ms,
                "expanded_metrics": me,
                "full_table_bits": full_table_bits,
                "full_table_metrics_materialized": table,
                "exact_equivalence_checks": exact_checks,
                "expanded_over_hierarchical_explicit_bits": ratio(
                    me["total_program_bits"], mh["total_program_bits"]
                ),
                "expanded_over_hierarchical_regular_bits": ratio(
                    me["total_program_bits"], mh["total_program_bits_regular_interface"]
                ),
                "program_nodes_over_expanded_bits": ratio(
                    me["total_program_bits"], mh["program_node_bits"]
                ),
                "full_table_over_hierarchical_regular_bits": ratio(
                    full_table_bits, mh["total_program_bits_regular_interface"]
                ),
                "expanded_area_over_hierarchical_regular_bits": ratio(
                    w * h, mh["total_program_bits_regular_interface"]
                ),
                "evaluation": {
                    "hierarchical_rule_evals": hier_eval["rule_evals"],
                    "hierarchical_rule_at_calls": hier_eval["rule_at_calls"],
                    "simplified_evaluated_nodes": simp_eval["evaluated_nodes"],
                    "expanded_evaluated_nodes": exp_eval["evaluated_nodes"],
                    "hierarchical_us": time_hier,
                    "simplified_us": time_simp,
                    "expanded_us": time_exp,
                },
            }
        )
    # Parallel repeated-block cases verified against heterogeneous local runner.
    parallel_specs = [
        (30, 2, 90, 2, 4, 4),
        (110, 1, 45, 2, 3, 8),
        (30, 2, 110, 1, 8, 8),
    ]
    for rule_a, wa, rule_b, wb, h, rep in parallel_specs:
        pb, root = hierarchical.build_parallel_program(rule_a, wa, rule_b, wb, h, rep)
        mh = hierarchical.program_metrics(root, pb)
        rules = [rule_a] * wa + [rule_b] * (wb * rep)
        w = len(rules)
        c_simp = circuit.build_open_rules_circuit(rules, h, simplify=True)
        c_exp = circuit.build_open_rules_circuit(rules, h, simplify=False, dedupe=False)
        ms = c_simp.metrics()
        me = c_exp.metrics()
        n_in = w + 2 * h
        exact_checks = 0
        for val in deterministic_assignments(n_in, 8, salt=rule_a + 3 * rule_b + h + rep):
            bits = ca.bits_of_int(val, n_in)
            row = bits[:w]
            bounds = [(bits[w + 2 * t], bits[w + 2 * t + 1]) for t in range(h)]
            res = hierarchical.eval_open_program(pb, root, row, bounds)
            want = ca.run_open_rules(rules, w, h, row, bounds)
            assert (res["top"], res["lt"], res["rt"]) == want
            assert c_simp.evaluate_outputs(bits) == want[0] + want[1] + want[2]
            assert c_exp.evaluate_outputs(bits) == want[0] + want[1] + want[2]
            exact_checks += 1
        cases.append(
            {
                "rule": rule_a,
                "rule_b": rule_b,
                "kind": "parallel_open",
                "width": w,
                "width_a": wa,
                "width_b": wb,
                "repeat_b": rep,
                "horizon": h,
                "hierarchical_metrics": mh,
                "simplified_metrics": ms,
                "expanded_metrics": me,
                "exact_equivalence_checks": exact_checks,
                "expanded_over_hierarchical_explicit_bits": ratio(
                    me["total_program_bits"], mh["total_program_bits"]
                ),
                "expanded_over_hierarchical_regular_bits": ratio(
                    me["total_program_bits"], mh["total_program_bits_regular_interface"]
                ),
                "program_nodes_over_expanded_bits": ratio(
                    me["total_program_bits"], mh["program_node_bits"]
                ),
            }
        )
    return cases


def family_feedback_interface() -> List[dict]:
    rows = []
    for rule in [30, 90]:
        for h in [1, 2, 4, 8, 16, 32, 64, 128, 256]:
            w = 2
            pb, root = hierarchical.build_ring_program(rule, w, h)
            mh = hierarchical.program_metrics(root, pb)
            c_exp = circuit.build_ring_circuit(rule, w, h, "top", simplify=False, dedupe=False)
            c_simp = circuit.build_ring_circuit(rule, w, h, "top", simplify=True, dedupe=True)
            me = c_exp.metrics()
            ms = c_simp.metrics()
            rows.append(
                {
                    "rule": rule,
                    "kind": "ring_feedback",
                    "width": w,
                    "horizon": h,
                    "hierarchical_metrics": mh,
                    "expanded_metrics": me,
                    "simplified_metrics": ms,
                    "expanded_area_bits": w * h,
                    "expanded_over_program_node_bits": ratio(
                        me["total_program_bits"], mh["program_node_bits"]
                    ),
                    "expanded_over_hierarchical_explicit_bits": ratio(
                        me["total_program_bits"], mh["total_program_bits"]
                    ),
                    "expanded_over_hierarchical_regular_bits": ratio(
                        me["total_program_bits"],
                        mh["total_program_bits_regular_interface"],
                    ),
                    "expanded_area_over_hierarchical_explicit_bits": ratio(
                        w * h, mh["total_program_bits"]
                    ),
                    "expanded_area_over_hierarchical_regular_bits": ratio(
                        w * h, mh["total_program_bits_regular_interface"]
                    ),
                    "interface_over_program_nodes": ratio(
                        mh["residual_interface_bits"], mh["program_node_bits"]
                    ),
                }
            )
    return rows


def family_slp_grids() -> List[dict]:
    rows = []
    rng_identity_seed = 1
    for n, h in [(32, 16), (64, 32), (128, 64)]:
        rng_id = random.Random(rng_identity_seed)
        rng_90 = random.Random(2)
        rng_110 = random.Random(3)
        row_id = [rng_id.randint(0, 1) for _ in range(n)]
        row_90 = [rng_90.randint(0, 1) for _ in range(n)]
        row_110 = [rng_110.randint(0, 1) for _ in range(n)]
        cases = [
            ("zero_0", 0, [0] * n),
            ("identity_204_random", 204, row_id),
            ("shift_170_single1", 170, [1] + [0] * (n - 1)),
            ("rule90_single1", 90, [1] + [0] * (n - 1)),
            ("rule90_random", 90, row_90),
            ("rule110_random", 110, row_110),
        ]
        for name, rule, init_row in cases:
            t0 = time.perf_counter()
            x = tuple(init_row)
            grid = [x]
            for _ in range(h):
                x = ca.step_ring(x, rule)
                grid.append(x)
            build_t0 = time.perf_counter()
            grammar, which = slp.best_grid_grammar(grid)
            build_ms = round((time.perf_counter() - build_t0) * 1000.0, 3)
            m = grammar.program_bits()
            expand_t0 = time.perf_counter()
            expanded = grammar.expand()
            expand_ms = round((time.perf_counter() - expand_t0) * 1000.0, 3)
            assert expanded == tuple(tuple(r) for r in grid)
            # Query cell stats & timing.
            qrng = random.Random(99)
            cells = [(qrng.randrange(len(grid)), qrng.randrange(n)) for _ in range(64)]
            visits = []
            for r, c in cells:
                bit, v = grammar.query_cell(r, c)
                assert bit == grid[r][c]
                visits.append(v)
            time_grammar_q = timed_batch_us(
                lambda idx: grammar.query_cell(idx // n, idx % n)[0],
                [r * n + c for r, c in cells],
                repeats=10,
            )
            time_flat_q = timed_batch_us(
                lambda idx: grid[idx // n][idx % n],
                [r * n + c for r, c in cells],
                repeats=10,
            )
            rows.append(
                {
                    "case": name,
                    "rule": rule,
                    "n": n,
                    "horizon": h,
                    "grid_height": h + 1,
                    "grid_width": n,
                    "expanded_cells": (h + 1) * n,
                    "expanded_bits": (h + 1) * n,
                    "compressor": which,
                    "grammar_metrics": m,
                    "expanded_bits_over_grammar_bits": ratio(
                        (h + 1) * n, m["program_bits_with_metadata"]
                    ),
                    "grammar_bits_over_expanded_bits": ratio(
                        m["program_bits_with_metadata"], (h + 1) * n
                    ),
                    "query_cell_visits": stats(visits),
                    "grammar_query_us": time_grammar_q,
                    "flat_query_us": time_flat_q,
                    "build_ms": build_ms,
                    "expand_ms": expand_ms,
                    "total_generation_and_build_ms": round(
                        (build_t0 - t0) * 1000.0 + build_ms, 3
                    ),
                }
            )
    return rows


def family_tensor_contraction() -> Dict[str, object]:
    open_rows = []
    for rule, w, h in [(90, 2, 2), (30, 2, 2), (110, 3, 2), (110, 2, 3)]:
        net = tensor_dag.build_open_rectangle_network(rule, w, h)
        m = net.program_metrics()
        ft = circuit.build_open_function_table(rule, w, h).metrics()
        # Membership valid + flip checks.
        valid_check = 0
        # Build full internal+external assignments directly from CA simulation.
        for val in deterministic_assignments(w + 2 * h, 8, salt=rule + w + h):
            bits = ca.bits_of_int(val, w + 2 * h)
            assignment = open_full_assignment(rule, w, h, bits)
            res = tensor_dag.membership(net, assignment)
            assert res["value"] == 1
            valid_check += 1
        # One invalid output flip check.
        val0 = deterministic_assignments(w + 2 * h, 1, salt=rule + w + h)[0]
        bits0 = ca.bits_of_int(val0, w + 2 * h)
        assignment0 = open_full_assignment(rule, w, h, bits0)
        assignment_bad = dict(assignment0)
        assignment_bad["F_0"] = 1 - assignment_bad["F_0"]
        mem_bad = tensor_dag.membership(net, assignment_bad)
        assert mem_bad["value"] == 0
        # Marginal contraction query: observe I_0=1 and F_0=0 (or F_0=1).
        obs = {"I_0": 1, "F_0": 0}
        t0 = time.perf_counter()
        elim = tensor_dag.bucket_eliminate(net, observed=obs)
        elim_ms = round((time.perf_counter() - t0) * 1000.0, 3)
        # Brute count from the exact function table.
        brute = 0
        for val in range(1 << (w + 2 * h)):
            in_bits = ca.bits_of_int(val, w + 2 * h)
            out_bits = ca.open_block_eval(rule, w, h, in_bits)
            # map port names to bits
            d = dict(zip(ca.open_input_names(w, h), in_bits))
            d.update(zip(ca.open_output_names(w, h), out_bits))
            if all(d[k] == v for k, v in obs.items()):
                brute += 1
        assert elim["value"] == brute, (rule, w, h, elim["value"], brute)
        dense_entries = m["dense_all_variable_entries"]
        dense_possible = dense_entries <= (1 << 15)
        dense = None
        if dense_possible:
            t0 = time.perf_counter()
            dense = tensor_dag.dense_enumerate_all(net, observed=obs)
            dense_ms = round((time.perf_counter() - t0) * 1000.0, 3)
            assert dense["value"] == brute
        else:
            dense_ms = None
        open_rows.append(
            {
                "rule": rule,
                "kind": "open_rectangle",
                "width": w,
                "horizon": h,
                "network_metrics": m,
                "full_table_function_bits": ft["function_table_bits"],
                "valid_membership_checks": valid_check,
                "invalid_membership_value": mem_bad["value"],
                "invalid_membership_factor_checks": mem_bad["factor_checks"],
                "observed": obs,
                "marginal_value": elim["value"],
                "brute_marginal_value": brute,
                "elimination": {
                    "tables_created": elim["tables_created"],
                    "entries_created": elim["entries_created"],
                    "max_table_entries": elim["max_table_entries"],
                    "multiplications": elim["multiplications"],
                    "additions": elim["additions"],
                    "elimination_order": elim["elimination_order"],
                    "elapsed_ms": elim_ms,
                },
                "dense": None
                if dense is None
                else {
                    "assignments": dense["assignments"],
                    "factor_checks": dense["factor_checks"],
                    "elapsed_ms": dense_ms,
                    "value": dense["value"],
                },
                "dense_assignments_over_entries_created": ratio(
                    dense_entries,
                    elim["entries_created"],
                ),
                "dense_all_variable_over_program_bits": ratio(
                    m["dense_all_variable_bits"], m["total_program_bits"]
                ),
                "program_bits_over_external_tensor_bits": ratio(
                    m["total_program_bits"], m["dense_external_bits"]
                ),
            }
        )

    ring_rows = []
    ring_specs = [(90, 4, 2), (90, 5, 2), (110, 5, 2), (90, 8, 2)]
    for rule, n, h in ring_specs:
        net = tensor_dag.build_ring_spacetime_network(rule, n, h)
        m = net.program_metrics()
        ft = circuit.build_ring_function_table(rule, n, h, "top").metrics()
        obs = {"X_0_0": 1, f"X_{h}_0": 1}
        t0 = time.perf_counter()
        elim = tensor_dag.bucket_eliminate(net, observed=obs)
        elim_ms = round((time.perf_counter() - t0) * 1000.0, 3)
        brute = 0
        for val in range(1 << n):
            row = ca.bits_of_int(val, n)
            x = tuple(row)
            rows = [x]
            for _ in range(h):
                x = ca.step_ring(x, rule)
                rows.append(x)
            if rows[0][0] == 1 and rows[h][0] == 1:
                brute += 1
        assert elim["value"] == brute, (rule, n, h, elim["value"], brute)
        dense_entries = m["dense_all_variable_entries"]
        dense_possible = dense_entries <= (1 << 15)
        dense = None
        dense_ms = None
        if dense_possible:
            t0 = time.perf_counter()
            dense = tensor_dag.dense_enumerate_all(net, observed=obs)
            dense_ms = round((time.perf_counter() - t0) * 1000.0, 3)
            assert dense["value"] == brute
        # Membership on one full trajectory and one flipped cell.
        row0 = ca.bits_of_int(3 % (1 << n), n)
        x = tuple(row0)
        rows = [x]
        for _ in range(h):
            x = ca.step_ring(x, rule)
            rows.append(x)
        assignment = {f"X_{t}_{i}": rows[t][i] for t in range(h + 1) for i in range(n)}
        mem_ok = tensor_dag.membership(net, assignment)
        bad = dict(assignment)
        bad[f"X_{h}_0"] = 1 - bad[f"X_{h}_0"]
        mem_bad = tensor_dag.membership(net, bad)
        assert mem_ok["value"] == 1 and mem_bad["value"] == 0
        ring_rows.append(
            {
                "rule": rule,
                "kind": "ring_spacetime",
                "width": n,
                "horizon": h,
                "network_metrics": m,
                "full_table_function_bits": ft["function_table_bits"],
                "observed": obs,
                "marginal_value": elim["value"],
                "brute_marginal_value": brute,
                "elimination": {
                    "tables_created": elim["tables_created"],
                    "entries_created": elim["entries_created"],
                    "max_table_entries": elim["max_table_entries"],
                    "multiplications": elim["multiplications"],
                    "additions": elim["additions"],
                    "elimination_order": elim["elimination_order"],
                    "elapsed_ms": elim_ms,
                },
                "dense": None
                if dense is None
                else {
                    "assignments": dense["assignments"],
                    "factor_checks": dense["factor_checks"],
                    "elapsed_ms": dense_ms,
                    "value": dense["value"],
                },
                "dense_assignments_over_entries_created": ratio(
                    dense_entries, elim["entries_created"]
                ),
                "dense_all_variable_over_program_bits": ratio(
                    m["dense_all_variable_bits"], m["total_program_bits"]
                ),
                "membership_factor_checks": mem_bad["factor_checks"],
            }
        )

    # Composition exactness and interface overhead.
    comp_rows = []
    for rule, w, h1, h2 in [(90, 2, 1, 1), (30, 2, 1, 2), (110, 2, 2, 2)]:
        comp = tensor_dag.series_compose_rectangles(rule, w, h1, h2)
        direct = tensor_dag.build_open_rectangle_network(rule, w, h1 + h2)
        assert sorted((f.op, f.scope, f.rule) for f in comp.factors) == sorted(
            (f.op, f.scope, f.rule) for f in direct.factors
        )
        comp_rows.append(
            {
                "operation": "series",
                "rule": rule,
                "width": w,
                "horizons": [h1, h2],
                "network_metrics": comp.program_metrics(),
                "direct_metrics": direct.program_metrics(),
                "exact_factor_multiset_equal": True,
            }
        )
    for rule_a, wa, rule_b, wb, h in [(90, 2, 30, 2, 2), (110, 1, 45, 2, 2)]:
        comp = tensor_dag.parallel_compose_rectangles(rule_a, wa, rule_b, wb, h)
        direct = tensor_dag.build_open_rectangle_network(
            rule_a, wa + wb, h, rules_by_cell=[rule_a] * wa + [rule_b] * wb
        )
        assert sorted((f.op, f.scope, f.rule) for f in comp.factors) == sorted(
            (f.op, f.scope, f.rule) for f in direct.factors
        )
        comp_rows.append(
            {
                "operation": "parallel",
                "rule": rule_a,
                "rule_b": rule_b,
                "widths": [wa, wb],
                "horizon": h,
                "network_metrics": comp.program_metrics(),
                "direct_metrics": direct.program_metrics(),
                "exact_factor_multiset_equal": True,
            }
        )
    for rule, w, h in [(90, 4, 2), (30, 3, 2)]:
        open_net = tensor_dag.build_open_rectangle_network(rule, w, h)
        fb = tensor_dag.feedback_close_ring(open_net)
        direct = tensor_dag.build_ring_spacetime_network(rule, w, h)
        assert sorted((f.op, f.scope, f.rule) for f in fb.factors) == sorted(
            (f.op, f.scope, f.rule) for f in direct.factors
        )
        comp_rows.append(
            {
                "operation": "feedback",
                "rule": rule,
                "width": w,
                "horizon": h,
                "network_metrics": fb.program_metrics(),
                "direct_metrics": direct.program_metrics(),
                "exact_factor_multiset_equal": True,
            }
        )
    return {"open": open_rows, "ring": ring_rows, "compositions": comp_rows}


def compressible_and_negative() -> Dict[str, object]:
    t0 = time.perf_counter()
    return {
        "constant_projection": family_constant_projection(),
        "linear_self_similar": family_linear_self_similar(),
        "series_power_repeated_blocks": family_series_power(),
        "feedback_interface_overhead": family_feedback_interface(),
        "slp_fixed_trajectories": family_slp_grids(),
        "tensor_contraction": family_tensor_contraction(),
        "elapsed_ms": round((time.perf_counter() - t0) * 1000.0, 2),
    }


# ---------------------------------------------------------------------------
# Main / manifest
# ---------------------------------------------------------------------------


def main() -> None:
    start = time.perf_counter()
    results: Dict[str, object] = {
        "parameters": {
            "heldout_seed": HELDOUT_SEED,
            "heldout_rules": HELDOUT_RULES,
            "open_sizes": OPEN_SIZES,
            "ring_sizes": RING_SIZES,
            "dense_rules_N3_h2": [0, 30, 90, 110, 150, 170, 204, 255],
            "timing_repeats": {"default": 4, "update": 5},
        },
        "all_rules_small_exact": verify_all_rules(),
        "heldout": heldout_benchmark(),
        "families": compressible_and_negative(),
    }
    results["elapsed_seconds"] = round(time.perf_counter() - start, 3)
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    text = json.dumps(results, indent=2, sort_keys=True) + "\n"
    RESULTS_PATH.write_text(text)
    manifest = {
        "command": "PYTHONPATH=. python3 -m experiments.round5_hierarchy_bench.run_benchmark",
        "python": platform.python_version(),
        "platform": platform.platform(),
        "seed": HELDOUT_SEED,
        "parameters": results["parameters"],
        "files": {
            "results.json": {
                "bytes": RESULTS_PATH.stat().st_size,
                "sha256": sha256_file(RESULTS_PATH),
            }
        },
        "source_files": {
            name: sha256_file(LANE_DIR / name)
            for name in (
                "ca.py",
                "slp.py",
                "circuit.py",
                "hierarchical.py",
                "tensor_dag.py",
                "run_benchmark.py",
            )
        },
    }
    (LANE_DIR / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n"
    )
    print(f"wrote {RESULTS_PATH} ({RESULTS_PATH.stat().st_size} bytes)")
    print(f"elapsed {results['elapsed_seconds']} s")


if __name__ == "__main__":
    main()
