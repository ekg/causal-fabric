"""Deterministic Round 5 lane 10 operational-economics benchmark.

Reproduce from repository root with:

    python3 -m experiments.round5_use.run_benchmark

Writes ``experiments/round5_use/results.json`` and ``manifest.json``.  No
wall-clock fields are stored, so reruns over the same exact-integer Python
environment produce the same result hash.
"""

from __future__ import annotations

import hashlib
import json
from collections import Counter
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

from experiments.contextual_use import core as base
from experiments.context4_use import core as c4
from experiments.round5_use import core as r5

SEED = 20250510

# Same deterministic held-out rule sample used by Round 4 (disjoint from the
# exhaustive calibration scans; fixed before Round 5 runs).
HELD_OUT_RULES = [20, 38, 57, 58, 75, 77, 78, 87, 92, 102, 118, 147, 178, 184, 187, 235]

STREAMING_CONFIGS = [
    {"name": "w3h3N4_zero_f0_ring", "w": 3, "h": 3, "N": 4, "init": "zero", "final": False, "env": "ring", "include_expanded": True},
    {"name": "w3h3N4_zero_f1_ring", "w": 3, "h": 3, "N": 4, "init": "zero", "final": True, "env": "ring", "include_expanded": True},
    {"name": "w3h3N5_zero_f1_ring_ext0", "w": 3, "h": 3, "N": 5, "init": "zero", "final": True, "env": "ring_ext0", "include_expanded": True},
    {"name": "w4h2N5_zero_f1_ring", "w": 4, "h": 2, "N": 5, "init": "zero", "final": True, "env": "ring", "include_expanded": True},
    {"name": "w4h3N6_zero_f1_fixed0", "w": 4, "h": 3, "N": 6, "init": "zero", "final": True, "env": "fixed0", "include_expanded": False},
    {"name": "w3h3N5_all_f1_ring", "w": 3, "h": 3, "N": 5, "init": "all", "final": True, "env": "ring", "include_expanded": False},
    {"name": "w3h3N5_all_f1_free", "w": 3, "h": 3, "N": 5, "init": "all", "final": True, "env": "free", "include_expanded": False},
    {"name": "w3h3N5_zero_f1_free", "w": 3, "h": 3, "N": 5, "init": "zero", "final": True, "env": "free", "include_expanded": False},
]

PARTITION_CONFIGS = [
    {"name": "w2h2N4_zero_f0", "w": 2, "h": 2, "N": 4, "init": "zero", "final": False},
    {"name": "w2h2N4_zero_f1", "w": 2, "h": 2, "N": 4, "init": "zero", "final": True},
    {"name": "w2h3N4_zero_f0", "w": 2, "h": 3, "N": 4, "init": "zero", "final": False},
    {"name": "w2h2N6_zero_f0", "w": 2, "h": 2, "N": 6, "init": "zero", "final": False},
    {"name": "w3h2N6_zero_f0", "w": 3, "h": 2, "N": 6, "init": "zero", "final": False},
    {"name": "w3h2N6_zero_f1", "w": 3, "h": 2, "N": 6, "init": "zero", "final": True},
    {"name": "w3h3N6_zero_f0", "w": 3, "h": 3, "N": 6, "init": "zero", "final": False},
    {"name": "w3h3N6_zero_f1", "w": 3, "h": 3, "N": 6, "init": "zero", "final": True},
]

PROCESS_NAMES = [
    "const03",
    "alt03",
    "alphabet03",
    "ca_identity",
    "ca_complement",
    "nondec03",
    "pairsame03",
]

PLACEMENT_PROCESS_NAMES = [
    "const03",
    "alt03",
    "alphabet03",
    "ca_identity",
    "ca_complement",
    "nondec03",
]

PROCESS_CONFIGS = [
    {"name": "w3h3_init0_f0", "w": 3, "h": 3, "init": "zero", "final": False},
    {"name": "w3h3_init0_f1", "w": 3, "h": 3, "init": "zero", "final": True},
    {"name": "w4h2_initall_f0", "w": 4, "h": 2, "init": "all", "final": False},
    {"name": "w4h2_initall_f1", "w": 4, "h": 2, "init": "all", "final": True},
    {"name": "w4h3_initall_f0", "w": 4, "h": 3, "init": "all", "final": False},
    {"name": "w4h3_initall_f1", "w": 4, "h": 3, "init": "all", "final": True},
]

PLACEMENT_CONFIGS = [
    {"name": "w3h2_initall", "w": 3, "h": 2},
    {"name": "w3h3_initall", "w": 3, "h": 3},
    {"name": "w4h2_initall", "w": 4, "h": 2},
    {"name": "w4h3_initall", "w": 4, "h": 3},
]


def make_processes() -> Dict[str, dict]:
    return {
        "const03": r5.process_const03(),
        "alt03": r5.process_alt03(),
        "alphabet03": r5.process_alphabet03(),
        "ca_identity": r5.process_ca_identity(),
        "ca_complement": r5.process_ca_complement(),
        "nondec03": r5.make_process(
            "nondec03", 2, [0, 1], [0, 3], [[0, 1], [1]],
            env_state_bits=1, kind="correlated_branching",
        ),
        "pairsame03": r5.make_process(
            "pairsame03", 4, [0, 1], [0, 3, 0, 3],
            [[2], [3], [0, 1], [0, 1]],
            env_state_bits=2, kind="correlated_branching",
        ),
    }


def _env_for(rule: int, w: int, h: int, N: int, kind: str) -> dict:
    if kind == "free":
        return base.free_environment(h)
    if kind == "fixed0":
        return base.fixed_boundary_environment(0, h)
    if kind == "ring":
        return base.ring_environment([rule] * N, list(range(w)), h, init_q_states=None)
    if kind == "ring_ext0":
        return base.ring_environment(
            [rule] * w + [0] * (N - w), list(range(w)), h, init_q_states=None
        )
    raise ValueError(kind)


def _init_states(mode: str, w: int) -> List[int]:
    return list(range(1 << w)) if mode == "all" else [0]


def _json_safe(obj):
    if isinstance(obj, dict):
        return {str(k): _json_safe(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_json_safe(v) for v in obj]
    if isinstance(obj, set):
        return sorted(_json_safe(v) for v in obj)
    if isinstance(obj, (bool, int, float, str)) or obj is None:
        return obj
    return str(obj)


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    h.update(path.read_bytes())
    return h.hexdigest()


def _dist(values: Sequence) -> Dict[str, int]:
    return {str(k): int(v) for k, v in sorted(Counter(values).items(), key=lambda kv: str(kv[0]))}


def _rel_counts(values: Sequence[str]) -> Dict[str, int]:
    return {k: int(values.count(k)) for k in ("lt", "eq", "gt")}


def _compact_rep(rep: dict) -> dict:
    keys = [
        "program_bits", "per_instance_bits", "program_gates",
        "per_instance_gates", "program_compile_ops",
        "per_instance_compile_ops", "runtime_ops_per_step",
        "runtime_unit", "runtime_gate_evals_per_step",
        "runtime_table_lookups_per_step", "runtime_cell_evals_per_step",
        "runtime_env_cell_evals_per_step", "causal_online",
    ]
    return {k: rep.get(k, 0) for k in keys if k in rep}


def _compact_crossover(cr: dict, a: Optional[str] = None, b: Optional[str] = None) -> dict:
    return {
        "a": a if a is not None else cr.get("a", ""),
        "b": b if b is not None else cr.get("b", ""),
        "a_le_b_first_n": cr["a_le_b_first_n"],
        "a_lt_b_first_n": cr["a_lt_b_first_n"],
        "b_le_a_first_n": cr["b_le_a_first_n"],
        "b_lt_a_first_n": cr["b_lt_a_first_n"],
        "relation_at_1": cr["relation_at_1"],
        "relation_at_1000": cr["relation_at_1000"],
        "costs": {
            "a": [cr["p_a"], cr["s_a"]],
            "b": [cr["p_b"], cr["s_b"]],
        },
    }


def _summarize_comparisons(
    rows: List[dict], pairs: Sequence[Tuple[str, str, str]],
) -> dict:
    out = {}
    for key, a, b in pairs:
        vals = [row["comparisons"][key] for row in rows if key in row["comparisons"]]
        nstars = [v["a_lt_b_first_n"] for v in vals]
        finite = [n for n in nstars if n is not None]
        out[key] = {
            "a": a,
            "b": b,
            "rows": len(vals),
            "finite_crossover_rows": len(finite),
            "no_finite_crossover_rows": len(nstars) - len(finite),
            "min_finite_n_star": min(finite) if finite else None,
            "max_finite_n_star": max(finite) if finite else None,
            "n_star_histogram": _dist(nstars),
            "relation_at_1": _rel_counts([v["relation_at_1"] for v in vals]),
            "relation_at_1000": _rel_counts([v["relation_at_1000"] for v in vals]),
            "examples": [
                {
                    "rule": row["rule"],
                    "config": row["config"],
                    "n_star": v["a_lt_b_first_n"],
                    "relation_at_1": v["relation_at_1"],
                    "relation_at_1000": v["relation_at_1000"],
                    "costs": v["costs"],
                }
                for row, v in list(zip(rows, vals))[:3]
            ],
        }
    return out


# ---------------------------------------------------------------------------
# Task 1: amortized multi-copy streaming memory
# ---------------------------------------------------------------------------


TASK1_PAIRS = [
    ("shared_vs_per_instance_tables", "shared_minimized_tables", "per_instance_minimized_tables"),
    ("shared_ctx_vs_uncontextual_tables", "shared_minimized_tables", "shared_uncontextual_tables"),
    ("shared_ctx_runtime_vs_uncontextual_runtime", "shared_minimized_tables_runtime", "shared_uncontextual_tables_runtime"),
    ("shared_ctx_vs_full_on_the_fly", "shared_minimized_tables", "full_state_on_the_fly"),
    ("shared_ctx_runtime_vs_full_on_the_fly", "shared_minimized_tables_runtime", "full_state_on_the_fly"),
    ("shared_ctx_vs_full_reachable_table", "shared_minimized_tables", "full_state_reachable_table"),
    ("shared_ctx_vs_full_circuit", "shared_minimized_tables", "full_state_circuit"),
    ("shared_circuit_runtime_vs_full_circuit", "shared_minimized_circuit_runtime", "full_state_circuit"),
    ("shared_circuit_vs_per_instance_circuit", "shared_minimized_circuit", "per_instance_minimized_circuit"),
    ("shared_ctx_vs_shared_circuit_storage", "shared_minimized_tables", "shared_minimized_circuit"),
    ("shared_ctx_vs_raw_response_table", "shared_minimized_tables", "raw_response_table"),
]

TASK1_EXPANDED_PAIR = (
    "shared_ctx_vs_expanded_horizon_circuit",
    "shared_minimized_tables",
    "expanded_horizon_circuit",
)


def run_task1() -> dict:
    rows: List[dict] = []
    verification = {
        "rows": 0,
        "response_baseline_mismatches": 0,
        "quotient_structure_errors": 0,
        "quotient_minimality_errors": 0,
        "quotient_structure_checks": 0,
        "quotient_minimality_pairs": 0,
        "quotient_allowed_rollout_checks": 0,
        "rank_gap_rows": 0,
        "affine_rank_exact_rows": 0,
    }
    for cfg in STREAMING_CONFIGS:
        for rule in HELD_OUT_RULES:
            w, h, N = cfg["w"], cfg["h"], cfg["N"]
            init = _init_states(cfg["init"], w)
            env = _env_for(rule, w, h, N, cfg["env"])
            quot = base.build_quotient(rule, w, h, env["B"], init, cfg["final"])
            resp = c4.response_function_analysis(
                rule, w, h, env["B"], init, cfg["final"]
            )
            cmp_resp = c4.compare_response_to_quotient(resp, quot)
            vs = base.verify_quotient_structure(quot)
            vm = base.verify_quotient_minimality(quot)
            vr = base.verify_allowed_rollouts(quot)
            verification["rows"] += 1
            if not cmp_resp["matches"]:
                verification["response_baseline_mismatches"] += 1
            if not vs["ok"]:
                verification["quotient_structure_errors"] += 1
            if not vm["ok"]:
                verification["quotient_minimality_errors"] += 1
            verification["quotient_structure_checks"] += vs["classes_checked"]
            verification["quotient_minimality_pairs"] += vm["pairs_checked"]
            verification["quotient_allowed_rollout_checks"] += vr["allowed_rollout_checks"]

            bundle = r5.build_task_representations(
                quot, resp, env, [rule], charge_interface=True,
                include_expanded_horizon=cfg["include_expanded"],
            )
            free_bundle = r5.build_free_reference_representations(
                rule, w, h, init, cfg["final"], env["env_state_bits"]
            )
            reps = dict(bundle["representations"])
            reps.update(free_bundle["representations"])

            comparisons = {}
            for key, a, b in TASK1_PAIRS:
                cr = r5.compare_representations(reps, a, b)
                comparisons[key] = _compact_crossover(cr)
            if cfg["include_expanded"]:
                key, a, b = TASK1_EXPANDED_PAIR
                cr = r5.compare_representations(reps, a, b)
                comparisons[key] = _compact_crossover(cr)

            comp = bundle["components"]
            rank_bits = comp["rank_bits"]
            if rank_bits > comp["persistent_block_bits"]:
                verification["rank_gap_rows"] += 1
            affine = base.affine_form(rule) is not None
            if affine:
                if resp["gf2_response_observability_bits"] == resp["persistent_bits"]:
                    verification["affine_rank_exact_rows"] += 1

            row = {
                "config": cfg["name"],
                "rule": rule,
                "w": w, "h": h, "N": N,
                "init": cfg["init"], "final_interior": cfg["final"],
                "env_kind": cfg["env"],
                "env_B": env["B"],
                "env_state_bits": env["env_state_bits"],
                "interface_table_bits": env["interface_table_bits"],
                "class_counts": quot["class_counts"],
                "persistent_block_bits": comp["persistent_block_bits"],
                "persistent_memory_bits": comp["persistent_memory_bits"],
                "transition_output_bits": comp["transition_output_bits"],
                "all_layer_encoder_bits": comp["all_layer_encoder_bits"],
                "initialization_encoder_bits": comp["initialization_encoder_bits"],
                "full_description_bits": comp["full_description_bits"],
                "rule_program_bits": comp["rule_program_bits"],
                "rank_bits": rank_bits,
                "rank_bits_minus_persistent": rank_bits - comp["persistent_block_bits"],
                "affine_rule": affine,
                "response_baseline_match": cmp_resp["matches"],
                "representations": {
                    name: _compact_rep(rep) for name, rep in reps.items()
                },
                "expanded_horizon_circuit": (
                    {
                        "gates": comp["circuit"]["all_layer_gates"],
                        "netlist_bits": comp["circuit"]["all_layer_netlist_bits"],
                    }
                    if cfg["include_expanded"] else None
                ),
                "comparisons": comparisons,
            }
            # Store actual expanded circuit gate count if compiled.
            if cfg["include_expanded"] and "expanded_horizon_circuit" in reps:
                ehc = reps["expanded_horizon_circuit"]
                row["expanded_horizon_circuit"] = {
                    "gates": ehc.get("program_gates", 0),
                    "program_bits": ehc["program_bits"],
                    "per_instance_bits": ehc["per_instance_bits"],
                }
            rows.append(row)

    task1 = {
        "configs": [dict(c) for c in STREAMING_CONFIGS],
        "rows": rows,
        "verification": verification,
        "aggregate": {},
        "config_summaries": {},
    }
    pairs_with_expanded = list(TASK1_PAIRS) + [TASK1_EXPANDED_PAIR]
    for cfg in STREAMING_CONFIGS:
        crows = [r for r in rows if r["config"] == cfg["name"]]
        task1["config_summaries"][cfg["name"]] = {
            "rows": len(crows),
            "persistent_block_bits_distribution": _dist([r["persistent_block_bits"] for r in crows]),
            "full_description_bits_distribution": _dist([r["full_description_bits"] for r in crows]),
            "comparisons": _summarize_comparisons(crows, pairs_with_expanded),
        }
    task1["aggregate"]["comparisons"] = _summarize_comparisons(rows, pairs_with_expanded)
    task1["aggregate"]["persistent_block_bits_distribution"] = _dist(
        [r["persistent_block_bits"] for r in rows]
    )
    return task1


# ---------------------------------------------------------------------------
# Task 2: hierarchical ring partition and simulator retained state
# ---------------------------------------------------------------------------


PARTITION_PAIRS = [
    ("shared_partition_vs_full_ring_on_the_fly", "partition_shared_block_tables", "full_ring_on_the_fly"),
    ("shared_partition_vs_full_ring_table", "partition_shared_block_tables", "full_ring_table"),
    ("shared_partition_vs_full_ring_circuit", "partition_shared_block_tables", "full_ring_circuit"),
    ("shared_partition_with_interface_vs_full_ring_on_the_fly", "partition_shared_with_interface", "full_ring_on_the_fly"),
    ("shared_partition_with_interface_vs_full_ring_table", "partition_shared_with_interface", "full_ring_table"),
    ("shared_partition_vs_expanded_per_block_tables", "partition_shared_block_tables", "partition_expanded_per_block_tables"),
    ("shared_partition_with_interface_vs_expanded_with_interface", "partition_shared_with_interface", "partition_expanded_with_interface"),
    ("full_ring_circuit_vs_full_ring_table", "full_ring_circuit", "full_ring_table"),
]


def run_task2() -> dict:
    rows: List[dict] = []
    verification = {
        "rows": 0,
        "composition_errors": 0,
        "composition_checks": 0,
        "quotient_structure_checks": 0,
        "quotient_minimality_pairs": 0,
        "quotient_allowed_rollout_checks": 0,
        "quotient_errors": 0,
    }
    for cfg in PARTITION_CONFIGS:
        for rule in HELD_OUT_RULES:
            res = r5.ring_partition_analysis(
                rule, cfg["w"], cfg["h"], cfg["N"],
                init_mode=cfg["init"], final_interior=cfg["final"],
            )
            verification["rows"] += 1
            if not res["composition_ok"]:
                verification["composition_errors"] += 1
            verification["composition_checks"] += res["composition_checks"]
            verification["quotient_structure_checks"] += res["verify_structure_checks"]
            verification["quotient_minimality_pairs"] += res["verify_minimality_pairs"]
            verification["quotient_allowed_rollout_checks"] += res["verify_rollout_checks"]
            if res["verify_errors"]:
                verification["quotient_errors"] += 1
            reps = res["representations"]
            comparisons = {}
            for key, a, b in PARTITION_PAIRS:
                cr = r5.compare_representations(reps, a, b)
                comparisons[key] = _compact_crossover(cr)
            row = {
                "config": cfg["name"],
                "rule": rule,
                "w": cfg["w"], "h": cfg["h"], "N": cfg["N"],
                "k": res["k"],
                "init": cfg["init"], "final_interior": cfg["final"],
                "composition_ok": res["composition_ok"],
                "composition_checks": res["composition_checks"],
                "unique_block_count": res["unique_block_count"],
                "block_states": res["block_states"],
                "sum_block_states": res["sum_block_states"],
                "class_counts_per_block": res["class_counts_per_block"],
                "interface_table_bits_per_block": res["interface_table_bits_per_block"],
                "ring_table_bits": res["ring_table_bits"],
                "dag_program_bits": res["dag_program_bits"],
                "expanded_tree_program_bits": res["expanded_tree_program_bits"],
                "dag_program_savings_bits": res["dag_program_savings_bits"],
                "representations": {
                    name: _compact_rep(rep) for name, rep in reps.items()
                },
                "comparisons": comparisons,
            }
            rows.append(row)
    task2 = {
        "configs": [dict(c) for c in PARTITION_CONFIGS],
        "rows": rows,
        "verification": verification,
        "aggregate": {},
        "config_summaries": {},
    }
    for cfg in PARTITION_CONFIGS:
        crows = [r for r in rows if r["config"] == cfg["name"]]
        task2["config_summaries"][cfg["name"]] = {
            "rows": len(crows),
            "composition_ok_rows": sum(1 for r in crows if r["composition_ok"]),
            "sum_block_states_vs_N": _dist(
                ["lt" if r["sum_block_states"] < r["N"] else ("eq" if r["sum_block_states"] == r["N"] else "gt") for r in crows]
            ),
            "unique_block_count_distribution": _dist([r["unique_block_count"] for r in crows]),
            "dag_program_savings_bits_distribution": _dist([r["dag_program_savings_bits"] for r in crows]),
            "comparisons": _summarize_comparisons(crows, PARTITION_PAIRS),
        }
    task2["aggregate"]["comparisons"] = _summarize_comparisons(rows, PARTITION_PAIRS)
    task2["aggregate"]["dag_program_savings_total_bits"] = sum(
        r["dag_program_savings_bits"] for r in rows
    )
    task2["aggregate"]["dag_program_savings_positive_rows"] = sum(
        1 for r in rows if r["dag_program_savings_bits"] > 0
    )
    return task2


# ---------------------------------------------------------------------------
# Task 3: temporally correlated boundary processes vs alphabet abstraction
# ---------------------------------------------------------------------------


def _process_words(process: dict, h: int) -> List[Tuple[int, ...]]:
    ws = set()
    for q0 in process["Q0"]:
        ws.update(r5.words_from_state(process, q0, h))
    return sorted(ws)


def run_task3() -> dict:
    processes = make_processes()
    rows: List[dict] = []
    verification = {
        "rows": 0,
        "rollout_checks": 0,
        "minimality_pairs": 0,
        "rollout_errors": 0,
        "minimality_errors": 0,
        "transition_well_defined_errors": 0,
        "alphabet_monotonicity_violations": 0,
        "alphabet_response_matches_quotient_mismatches": 0,
    }
    for cfg in PROCESS_CONFIGS:
        w, h = cfg["w"], cfg["h"]
        init = _init_states(cfg["init"], w)
        for rule in HELD_OUT_RULES:
            for pname in PROCESS_NAMES:
                proc = processes[pname]
                res = r5.process_response_analysis(
                    rule, w, h, proc, init, cfg["final"], verify=True
                )
                B_proj = r5.process_alphabet_projection(proc, h)
                alpha = r5.alphabet_product_task(
                    rule, w, h, B_proj, init, cfg["final"],
                    env_state_bits=proc["env_state_bits"],
                    interface_bits=proc["interface_bits"],
                    env_kind="matched_projection",
                )
                v = res["verification"]
                verification["rows"] += 1
                verification["rollout_checks"] += v["rollout_checks"]
                verification["minimality_pairs"] += v["pairs_checked"]
                if v["rollout_errors"]:
                    verification["rollout_errors"] += len(v["rollout_errors"])
                if v["minimality_errors"]:
                    verification["minimality_errors"] += len(v["minimality_errors"])
                if not res["transition_well_defined"]:
                    verification["transition_well_defined_errors"] += 1
                if not alpha["response_matches_quotient"]:
                    verification["alphabet_response_matches_quotient_mismatches"] += 1
                mono_viol = 0
                for t in range(h + 1):
                    for q in res["Q_layers"][t]:
                        if res["class_counts"][(t, q)] > alpha["class_counts"][t]:
                            mono_viol += 1
                verification["alphabet_monotonicity_violations"] += mono_viol

                # Process-aware shared program vs per-instance tables.
                proc_cost = (res["program_full_bits"], res["persistent_memory_bits"])
                proc_per_instance = (0, res["full_description_bits"])
                proc_shared_vs_per_instance = r5.affine_crossover(
                    proc_cost[0], proc_cost[1],
                    proc_per_instance[0], proc_per_instance[1],
                )
                # Process-aware shared program vs matched alphabet abstraction.
                proc_vs_alpha = r5.affine_crossover(
                    res["program_full_bits"], res["persistent_memory_bits"],
                    alpha["program_full_bits"], alpha["persistent_memory_bits"],
                )
                # Process-aware shared program vs alphabet per-instance tables.
                proc_vs_alpha_per_instance = r5.affine_crossover(
                    res["program_full_bits"], res["persistent_memory_bits"],
                    0, alpha["full_description_bits"],
                )
                row = {
                    "config": cfg["name"],
                    "rule": rule,
                    "process": pname,
                    "w": w, "h": h,
                    "init": cfg["init"],
                    "final_interior": cfg["final"],
                    "env_state_bits": res["env_state_bits"],
                    "interface_bits": res["interface_bits"],
                    "alphabet_projection": [list(bt) for bt in B_proj],
                    "class_counts_by_layer": res["class_counts_by_layer"],
                    "layer_max_classes": [
                        max(res["class_counts"][(t, q)] for q in res["Q_layers"][t])
                        for t in range(h + 1)
                    ],
                    "persistent_block_bits": res["persistent_block_bits"],
                    "persistent_memory_bits": res["persistent_memory_bits"],
                    "transition_output_bits": res["transition_output_bits"],
                    "all_layer_encoder_bits": res["all_layer_encoder_bits"],
                    "full_description_bits": res["full_description_bits"],
                    "program_full_bits": res["program_full_bits"],
                    "preprocessing_transitions": res["preprocessing_transitions"],
                    "preprocessing_cell_evals": res["preprocessing_cell_evals"],
                    "response_simulation_step_calls": res["response_simulation_step_calls"],
                    "runtime_ops_per_step": 1,
                    "runtime_unit": "table_lookup",
                    "gf2_response_rank_bits": res["gf2_response_rank_bits"],
                    "gf2_rank_matches_class_counts": res["gf2_rank_matches_class_counts"],
                    "alphabet_product": {
                        "class_counts": alpha["class_counts"],
                        "persistent_block_bits": alpha["persistent_block_bits"],
                        "persistent_memory_bits": alpha["persistent_memory_bits"],
                        "full_description_bits": alpha["full_description_bits"],
                        "program_full_bits": alpha["program_full_bits"],
                        "preprocessing_transitions": alpha["preprocessing_transitions"],
                        "preprocessing_cell_evals": alpha["preprocessing_cell_evals"],
                        "monotonicity_violations": mono_viol,
                    },
                    "deltas_vs_matched_alphabet": {
                        "block_bits": alpha["persistent_block_bits"] - res["persistent_block_bits"],
                        "persistent_memory_bits": alpha["persistent_memory_bits"] - res["persistent_memory_bits"],
                        "full_description_bits": alpha["full_description_bits"] - res["full_description_bits"],
                        "program_bits": alpha["program_full_bits"] - res["program_full_bits"],
                    },
                    "zero_env_alphabet_block_bits": alpha["persistent_block_bits"],
                    "process_total_minus_zero_env_alphabet_blocks": (
                        res["persistent_memory_bits"] - alpha["persistent_block_bits"]
                    ),
                    "process_vs_per_instance": _compact_crossover(proc_shared_vs_per_instance, "process_shared", "process_per_instance"),
                    "process_vs_matched_alphabet": _compact_crossover(proc_vs_alpha, "process_shared", "alphabet_shared"),
                    "process_vs_alphabet_per_instance": _compact_crossover(proc_vs_alpha_per_instance, "process_shared", "alphabet_per_instance"),
                }
                rows.append(row)

    task3 = {
        "processes": {
            name: {
                "Q": p["Q"], "Q0": list(p["Q0"]), "outputs": list(p["outputs"]),
                "nexts": [list(ns) for ns in p["nexts"]],
                "env_state_bits": p["env_state_bits"],
                "interface_bits": p["interface_bits"],
                "kind": p["kind"],
                "extra": p.get("extra", {}),
            }
            for name, p in processes.items()
        },
        "configs": [dict(c) for c in PROCESS_CONFIGS],
        "rows": rows,
        "verification": verification,
        "config_summaries": {},
        "process_summaries": {},
        "pair_witnesses": {},
        "exhaustive_witness_search": {},
        "aggregate": {},
    }
    for cfg in PROCESS_CONFIGS:
        crows = [r for r in rows if r["config"] == cfg["name"]]
        task3["config_summaries"][cfg["name"]] = {
            "rows": len(crows),
            "process_block_bits": {
                p: _dist([r["persistent_block_bits"] for r in crows if r["process"] == p])
                for p in PROCESS_NAMES
            },
            "process_block_lt_matched_alphabet_rows": {
                p: sum(
                    1 for r in crows
                    if r["process"] == p and r["deltas_vs_matched_alphabet"]["block_bits"] > 0
                )
                for p in PROCESS_NAMES
            },
            "process_total_lt_matched_alphabet_rows": {
                p: sum(
                    1 for r in crows
                    if r["process"] == p and r["deltas_vs_matched_alphabet"]["persistent_memory_bits"] > 0
                )
                for p in PROCESS_NAMES
            },
            "process_total_lt_zero_env_alphabet_rows": {
                p: sum(
                    1 for r in crows
                    if r["process"] == p and r["process_total_minus_zero_env_alphabet_blocks"] < 0
                )
                for p in PROCESS_NAMES
            },
            "varying_process_block_bits_rows": sum(
                1 for rule in HELD_OUT_RULES
                if len({
                    r["persistent_block_bits"] for r in crows if r["rule"] == rule
                }) > 1
            ),
        }
    for pname in PROCESS_NAMES:
        prows = [r for r in rows if r["process"] == pname]
        task3["process_summaries"][pname] = {
            "rows": len(prows),
            "block_bits_distribution": _dist([r["persistent_block_bits"] for r in prows]),
            "matched_alphabet_block_savings_distribution": _dist(
                [r["deltas_vs_matched_alphabet"]["block_bits"] for r in prows]
            ),
            "matched_alphabet_total_savings_distribution": _dist(
                [r["deltas_vs_matched_alphabet"]["persistent_memory_bits"] for r in prows]
            ),
            "full_description_savings_distribution": _dist(
                [r["deltas_vs_matched_alphabet"]["full_description_bits"] for r in prows]
            ),
            "process_vs_matched_alphabet_crossover": {
                "finite_rows": sum(1 for r in prows if r["process_vs_matched_alphabet"]["a_lt_b_first_n"] is not None),
                "none_rows": sum(1 for r in prows if r["process_vs_matched_alphabet"]["a_lt_b_first_n"] is None),
                "n_star_histogram": _dist([r["process_vs_matched_alphabet"]["a_lt_b_first_n"] for r in prows]),
                "relation_at_1": _rel_counts([r["process_vs_matched_alphabet"]["relation_at_1"] for r in prows]),
                "relation_at_1000": _rel_counts([r["process_vs_matched_alphabet"]["relation_at_1000"] for r in prows]),
            },
            "process_vs_per_instance_first_strict_n": _dist(
                [r["process_vs_per_instance"]["a_lt_b_first_n"] for r in prows]
            ),
        }

    # Paired process witnesses (same per-time alphabet, same Q/Q0/env bits).
    pair_defs = [
        ("const03", "alt03"),
        ("ca_identity", "ca_complement"),
    ]
    for a, b in pair_defs:
        key = f"{a}_vs_{b}"
        witness_rows = []
        differ_block = 0
        differ_full = 0
        for cfg in PROCESS_CONFIGS:
            for rule in HELD_OUT_RULES:
                ra = next(r for r in rows if r["config"] == cfg["name"] and r["rule"] == rule and r["process"] == a)
                rb = next(r for r in rows if r["config"] == cfg["name"] and r["rule"] == rule and r["process"] == b)
                if ra["persistent_block_bits"] != rb["persistent_block_bits"]:
                    differ_block += 1
                if ra["full_description_bits"] != rb["full_description_bits"]:
                    differ_full += 1
                if ra["persistent_block_bits"] != rb["persistent_block_bits"] or ra["full_description_bits"] != rb["full_description_bits"]:
                    witness_rows.append({
                        "config": cfg["name"], "rule": rule,
                        "a_block_bits": ra["persistent_block_bits"],
                        "b_block_bits": rb["persistent_block_bits"],
                        "a_full_description_bits": ra["full_description_bits"],
                        "b_full_description_bits": rb["full_description_bits"],
                        "a_persistent_memory_bits": ra["persistent_memory_bits"],
                        "b_persistent_memory_bits": rb["persistent_memory_bits"],
                    })
        task3["pair_witnesses"][key] = {
            "rows": len(PROCESS_CONFIGS) * len(HELD_OUT_RULES),
            "block_bits_differ_rows": differ_block,
            "full_description_differ_rows": differ_full,
            "witnesses": witness_rows[:20],
        }

    # Exhaustive held-out-free witness search over all 256 rules at two sizes.
    proc_names_search = ["const03", "alt03", "alphabet03", "ca_identity", "ca_complement"]
    searches = []
    for spec in [
        {"w": 3, "h": 3, "init": "zero", "final": False},
        {"w": 4, "h": 2, "init": "all", "final": False},
        {"w": 4, "h": 3, "init": "all", "final": False},
    ]:
        w, h = spec["w"], spec["h"]
        init = _init_states(spec["init"], w)
        block_lt_alpha = {p: 0 for p in proc_names_search}
        const_alt_diff = 0
        ca_diff = 0
        examples = []
        min_bit = {}
        for rule in range(256):
            vals = {}
            alpha = r5.alphabet_product_task(
                rule, w, h, [(0, 3)] * h, init, spec["final"]
            )
            for pname in proc_names_search:
                res = r5.process_response_analysis(
                    rule, w, h, processes[pname], init, spec["final"], verify=False
                )
                vals[pname] = {
                    "block_bits": res["persistent_block_bits"],
                    "full_description_bits": res["full_description_bits"],
                }
                if res["persistent_block_bits"] < alpha["persistent_block_bits"]:
                    block_lt_alpha[pname] += 1
            if vals["const03"]["block_bits"] != vals["alt03"]["block_bits"]:
                const_alt_diff += 1
            if vals["ca_identity"]["block_bits"] != vals["ca_complement"]["block_bits"]:
                ca_diff += 1
            for pname in proc_names_search:
                min_bit[pname] = min(min_bit.get(pname, vals[pname]["block_bits"]), vals[pname]["block_bits"])
            if len(examples) < 12 and (
                vals["const03"]["block_bits"] != vals["alt03"]["block_bits"]
                or vals["alphabet03"]["block_bits"] != vals["const03"]["block_bits"]
                or vals["const03"]["block_bits"] < alpha["persistent_block_bits"]
            ):
                examples.append({
                    "rule": rule,
                    "alphabet_product_block_bits": alpha["persistent_block_bits"],
                    **vals,
                })
        searches.append({
            **spec,
            "rules_scanned": 256,
            "block_lt_matched_alphabet_rows": block_lt_alpha,
            "const_vs_alt_differ_rows": const_alt_diff,
            "ca_identity_vs_complement_differ_rows": ca_diff,
            "min_block_bits_seen": min_bit,
            "witness_examples": examples,
        })
    task3["exhaustive_witness_search"] = {"searches": searches}

    # Aggregate environmental predictability substitution.
    def _count_saving(proc_name: str, key: str, positive=True):
        prows = [r for r in rows if r["process"] == proc_name]
        if positive:
            return sum(1 for r in prows if r["deltas_vs_matched_alphabet"][key] > 0)
        return sum(1 for r in prows if r["deltas_vs_matched_alphabet"][key] < 0)

    task3["aggregate"] = {
        "rows": len(rows),
        "gf2_rank_matches_class_counts_rows": sum(
            1 for r in rows if r["gf2_rank_matches_class_counts"]
        ),
        "gf2_rank_strict_gap_rows": sum(
            1 for r in rows
            if r["gf2_response_rank_bits"] > r["persistent_block_bits"]
        ),
        "gf2_rank_less_than_persistent_rows": sum(
            1 for r in rows
            if r["gf2_response_rank_bits"] < r["persistent_block_bits"]
        ),
        "process_block_lt_matched_alphabet_rows": {
            p: _count_saving(p, "block_bits", True) for p in PROCESS_NAMES
        },
        "process_total_lt_matched_alphabet_rows": {
            p: _count_saving(p, "persistent_memory_bits", True) for p in PROCESS_NAMES
        },
        "process_total_vs_zero_env_alphabet_blocks": {
            p: {
                "lt": sum(
                    1 for r in rows
                    if r["process"] == p and r["process_total_minus_zero_env_alphabet_blocks"] < 0
                ),
                "eq": sum(
                    1 for r in rows
                    if r["process"] == p and r["process_total_minus_zero_env_alphabet_blocks"] == 0
                ),
                "gt": sum(
                    1 for r in rows
                    if r["process"] == p and r["process_total_minus_zero_env_alphabet_blocks"] > 0
                ),
            }
            for p in PROCESS_NAMES
        },
        "matched_alphabet_persistent_memory_savings": {
            p: {
                "min": min(r["deltas_vs_matched_alphabet"]["persistent_memory_bits"] for r in rows if r["process"] == p),
                "max": max(r["deltas_vs_matched_alphabet"]["persistent_memory_bits"] for r in rows if r["process"] == p),
                "positive_rows": _count_saving(p, "persistent_memory_bits", True),
                "zero_rows": sum(
                    1 for r in rows
                    if r["process"] == p and r["deltas_vs_matched_alphabet"]["persistent_memory_bits"] == 0
                ),
                "negative_rows": _count_saving(p, "persistent_memory_bits", False),
            }
            for p in PROCESS_NAMES
        },
        "process_vs_matched_alphabet_crossover": {
            p: {
                "finite_rows": sum(
                    1 for r in rows
                    if r["process"] == p and r["process_vs_matched_alphabet"]["a_lt_b_first_n"] is not None
                ),
                "relation_at_1": _rel_counts([
                    r["process_vs_matched_alphabet"]["relation_at_1"]
                    for r in rows if r["process"] == p
                ]),
                "relation_at_1000": _rel_counts([
                    r["process_vs_matched_alphabet"]["relation_at_1000"]
                    for r in rows if r["process"] == p
                ]),
            }
            for p in PROCESS_NAMES
        },
    }
    return task3


# ---------------------------------------------------------------------------
# Task 4: sensor and actuator placement under correlated processes
# ---------------------------------------------------------------------------


def run_task4() -> dict:
    processes = make_processes()
    rows: List[dict] = []
    verification = {
        "rows": 0,
        "sensor_trajectories_checked": 0,
        "sensor_masks_evaluated": 0,
        "sensor_optimal_mask_errors": 0,
        "actuator_dp_checks": 0,
        "actuator_bruteforce_mask_checks": 0,
        "actuator_bruteforce_errors": 0,
        "actuator_bruteforce_pairs_checked": 0,
    }
    for cfg in PLACEMENT_CONFIGS:
        w, h = cfg["w"], cfg["h"]
        init = list(range(1 << w))
        for rule in HELD_OUT_RULES:
            for pname in PLACEMENT_PROCESS_NAMES:
                proc = processes[pname]
                words = _process_words(proc, h)
                traces = r5.allowed_trajectories(rule, w, h, words, init)
                ssearch = r5.sensor_search_exact(traces, w, h)
                aseg = r5.general_actuator_search(rule, w, h, words, init)
                s_mask = ssearch["optimal_masks"][0] if ssearch["optimal_masks"] else None
                a_mask = aseg["optimal_masks"][0] if aseg["optimal_masks"] else None
                s_acc = r5.sensor_plan_accounting(
                    ssearch, traces, w, h, s_mask,
                    interface_bits=proc["interface_bits"],
                ) if s_mask is not None else None
                a_acc = r5.actuator_plan_accounting_general(
                    aseg, w, h, a_mask, words, init,
                    env_state_bits=proc["env_state_bits"],
                    interface_bits=proc["interface_bits"],
                ) if a_mask is not None else None
                verification["rows"] += 1
                verification["sensor_trajectories_checked"] += traces["trajectory_count"]
                verification["sensor_masks_evaluated"] += len(ssearch["mask_evaluations"])
                verification["actuator_dp_checks"] += aseg["preprocessing_dp_checks"]
                if s_mask is not None:
                    recheck = r5.sensor_metrics(traces, s_mask, w, h)
                    if not recheck["identifies"]:
                        verification["sensor_optimal_mask_errors"] += 1
                    # Independent signature verification for the chosen mask.
                    by_sig = {}
                    for x0, xs in traces["trajectories"]:
                        sig = []
                        for t in range(h + 1):
                            for cell in range(w):
                                if (s_mask >> cell) & 1:
                                    sig.append((xs[t] >> cell) & 1)
                        by_sig.setdefault(tuple(sig), set()).add(x0)
                    if any(len(v) > 1 for v in by_sig.values()):
                        verification["sensor_optimal_mask_errors"] += 1
                row = {
                    "config": cfg["name"],
                    "rule": rule,
                    "process": pname,
                    "w": w, "h": h,
                    "word_count": traces["word_count"],
                    "words": [list(wd) for wd in traces["words"]],
                    "env_state_bits": proc["env_state_bits"],
                    "interface_bits": proc["interface_bits"],
                    "sensor_min_count": ssearch["exact_min_sensor_count"],
                    "sensor_optimal_masks": ssearch["optimal_masks"],
                    "sensor_chosen_mask": s_mask,
                    "sensor_accounting": s_acc,
                    "sensor_greedy_suboptimal": {
                        "overlap_pairs": ssearch["greedy_overlap_pairs"]["suboptimal"],
                        "signatures": ssearch["greedy_signatures"]["suboptimal"],
                    },
                    "actuator_min_count": aseg["exact_min_actuator_count"],
                    "actuator_optimal_masks": aseg["optimal_masks"],
                    "actuator_chosen_mask": a_mask,
                    "actuator_accounting": a_acc,
                    "sensor_full_observation_count": w,
                    "sensor_min_lt_full_observation": (
                        ssearch["exact_min_sensor_count"] is not None
                        and ssearch["exact_min_sensor_count"] < w
                    ),
                    "actuator_full_mask_count": w,
                    "actuator_min_lt_full_actuation": (
                        aseg["exact_min_actuator_count"] is not None
                        and aseg["exact_min_actuator_count"] < w
                    ),
                }
                rows.append(row)
    # Brute-force verification of optimal actuator masks on witness rows where
    # actuator counts differ across processes (bounded to selected configs).
    witness_keys = set()
    for cfg in PLACEMENT_CONFIGS:
        for rule in HELD_OUT_RULES:
            vals = {
                r["actuator_min_count"] for r in rows
                if r["config"] == cfg["name"] and r["rule"] == rule
            }
            if len(vals) > 1:
                witness_keys.add((cfg["name"], rule))
    bf_details = []
    for cfg in PLACEMENT_CONFIGS:
        for rule in HELD_OUT_RULES:
            if (cfg["name"], rule) not in witness_keys:
                continue
            w, h = cfg["w"], cfg["h"]
            init = list(range(1 << w))
            for pname in PLACEMENT_PROCESS_NAMES:
                row = next(
                    r for r in rows
                    if r["config"] == cfg["name"] and r["rule"] == rule and r["process"] == pname
                )
                if row["actuator_min_count"] is None:
                    continue
                # Verify one optimal mask per process row (all if small).
                masks = row["actuator_optimal_masks"][:1]
                if w <= 3:
                    masks = row["actuator_optimal_masks"]
                for mask in masks:
                    words = [tuple(wd) for wd in row["words"]]
                    vr = r5.verify_general_actuator_bruteforce(
                        rule, w, h, words, init, mask
                    )
                    verification["actuator_bruteforce_mask_checks"] += 1
                    verification["actuator_bruteforce_pairs_checked"] += vr["pairs_checked"]
                    if not vr["ok"]:
                        verification["actuator_bruteforce_errors"] += 1
                        bf_details.append({
                            "config": cfg["name"], "rule": rule,
                            "process": pname, "mask": mask, "errors": vr["errors"],
                        })

    task4 = {
        "configs": [dict(c) for c in PLACEMENT_CONFIGS],
        "processes": PLACEMENT_PROCESS_NAMES,
        "rows": rows,
        "verification": verification,
        "witnesses": {},
        "config_summaries": {},
        "aggregate": {},
    }
    # Sensor and actuator variation across processes for same rule/config.
    sensor_wit = []
    act_wit = []
    for cfg in PLACEMENT_CONFIGS:
        for rule in HELD_OUT_RULES:
            crows = [
                r for r in rows
                if r["config"] == cfg["name"] and r["rule"] == rule
            ]
            s_counts = {r["process"]: r["sensor_min_count"] for r in crows}
            a_counts = {r["process"]: r["actuator_min_count"] for r in crows}
            if len(set(s_counts.values())) > 1:
                sensor_wit.append({
                    "config": cfg["name"], "rule": rule,
                    "counts": s_counts,
                    "chosen_masks": {r["process"]: r["sensor_chosen_mask"] for r in crows},
                    "word_counts": {r["process"]: r["word_count"] for r in crows},
                    "decoder_bits": {
                        r["process"]: (r["sensor_accounting"]["decoder_table_bits"] if r["sensor_accounting"] else None)
                        for r in crows
                    },
                })
            if len(set(a_counts.values())) > 1:
                act_wit.append({
                    "config": cfg["name"], "rule": rule,
                    "counts": a_counts,
                    "chosen_masks": {r["process"]: r["actuator_chosen_mask"] for r in crows},
                    "word_counts": {r["process"]: r["word_count"] for r in crows},
                    "plan_bits": {
                        r["process"]: (r["actuator_accounting"]["plan_table_bits"] if r["actuator_accounting"] else None)
                        for r in crows
                    },
                })
    task4["witnesses"] = {
        "sensor_count_varies": sensor_wit,
        "actuator_count_varies": act_wit,
        "actuator_bruteforce_details": bf_details,
    }
    # Per config summaries.
    for cfg in PLACEMENT_CONFIGS:
        crows = [r for r in rows if r["config"] == cfg["name"]]
        task4["config_summaries"][cfg["name"]] = {
            "rows": len(crows),
            "sensor_min_count_by_process": {
                p: _dist([r["sensor_min_count"] for r in crows if r["process"] == p])
                for p in PLACEMENT_PROCESS_NAMES
            },
            "actuator_min_count_by_process": {
                p: _dist([r["actuator_min_count"] for r in crows if r["process"] == p])
                for p in PLACEMENT_PROCESS_NAMES
            },
            "sensor_varying_rows": sum(
                1 for rule in HELD_OUT_RULES
                if len({
                    r["sensor_min_count"] for r in crows if r["rule"] == rule
                }) > 1
            ),
            "actuator_varying_rows": sum(
                1 for rule in HELD_OUT_RULES
                if len({
                    r["actuator_min_count"] for r in crows if r["rule"] == rule
                }) > 1
            ),
        }
    # True correlated process vs alphabet03 branching process counts.
    gains = {"sensor": {}, "actuator": {}}
    for pname in PLACEMENT_PROCESS_NAMES:
        if pname == "alphabet03":
            continue
        s_lt = s_eq = s_gt = 0
        a_lt = a_eq = a_gt = 0
        plan_shared_vs_alpha_per_instance = []
        for cfg in PLACEMENT_CONFIGS:
            for rule in HELD_OUT_RULES:
                rp = next(
                    r for r in rows
                    if r["config"] == cfg["name"] and r["rule"] == rule and r["process"] == pname
                )
                ra = next(
                    r for r in rows
                    if r["config"] == cfg["name"] and r["rule"] == rule and r["process"] == "alphabet03"
                )
                sp, sa = rp["sensor_min_count"], ra["sensor_min_count"]
                ap, aa = rp["actuator_min_count"], ra["actuator_min_count"]
                s_lt += int(sp < sa); s_eq += int(sp == sa); s_gt += int(sp > sa)
                a_lt += int(ap < aa); a_eq += int(ap == aa); a_gt += int(ap > aa)
                if rp["actuator_accounting"] and ra["actuator_accounting"]:
                    Pp = rp["actuator_accounting"]["program_bits"]
                    Pa = ra["actuator_accounting"]["program_bits"]
                    cr = r5.affine_crossover(Pp, 0, 0, Pa)
                    plan_shared_vs_alpha_per_instance.append({
                        "config": cfg["name"], "rule": rule,
                        "proc_program_bits": Pp,
                        "alpha_program_bits": Pa,
                        "a_le_b_first_n": cr["a_le_b_first_n"],
                        "a_lt_b_first_n": cr["a_lt_b_first_n"],
                        "relation_at_1": cr["relation_at_1"],
                    })
        gains["sensor"][pname] = {"lt": s_lt, "eq": s_eq, "gt": s_gt}
        gains["actuator"][pname] = {"lt": a_lt, "eq": a_eq, "gt": a_gt}
        if plan_shared_vs_alpha_per_instance:
            gains.setdefault("plan_shared_vs_alpha_per_instance", {})[pname] = {
                "finite_rows": sum(1 for x in plan_shared_vs_alpha_per_instance if x["a_lt_b_first_n"] is not None),
                "relation_at_1": _rel_counts([x["relation_at_1"] for x in plan_shared_vs_alpha_per_instance]),
                "n_star_histogram": _dist([x["a_lt_b_first_n"] for x in plan_shared_vs_alpha_per_instance]),
            }
    # Plan sharing amortization: shared plan program vs per-instance same plan.
    for pname in PLACEMENT_PROCESS_NAMES:
        sensor_n = []
        actuator_n = []
        for r in rows:
            if r["process"] != pname:
                continue
            if r["sensor_accounting"]:
                pbits = r["sensor_accounting"]["program_bits"]
                cr = r5.affine_crossover(pbits, 0, 0, pbits)
                sensor_n.append(cr["a_lt_b_first_n"])
            if r["actuator_accounting"]:
                pbits = r["actuator_accounting"]["program_bits"]
                cr = r5.affine_crossover(pbits, 0, 0, pbits)
                actuator_n.append(cr["a_lt_b_first_n"])
        gains.setdefault("shared_vs_per_instance_plan_first_strict_n", {})[pname] = {
            "sensor": _dist(sensor_n),
            "actuator": _dist(actuator_n),
        }
    task4["aggregate"] = {
        "rows": len(rows),
        "sensor_vs_alphabet03": gains["sensor"],
        "actuator_vs_alphabet03": gains["actuator"],
        "plan_shared_vs_alpha_per_instance": gains.get("plan_shared_vs_alpha_per_instance", {}),
        "shared_vs_per_instance_plan_first_strict_n": gains.get("shared_vs_per_instance_plan_first_strict_n", {}),
        "sensor_witness_count": len(sensor_wit),
        "actuator_witness_count": len(act_wit),
        "sensor_min_lt_full_observation_rows": sum(
            1 for r in rows if r["sensor_min_lt_full_observation"]
        ),
        "actuator_min_lt_full_actuation_rows": sum(
            1 for r in rows if r["actuator_min_lt_full_actuation"]
        ),
        "sensor_min_lt_full_observation_by_process": {
            p: sum(
                1 for r in rows
                if r["process"] == p and r["sensor_min_lt_full_observation"]
            )
            for p in PLACEMENT_PROCESS_NAMES
        },
        "actuator_min_lt_full_actuation_by_process": {
            p: sum(
                1 for r in rows
                if r["process"] == p and r["actuator_min_lt_full_actuation"]
            )
            for p in PLACEMENT_PROCESS_NAMES
        },
    }
    return task4


# ---------------------------------------------------------------------------
# Task 5: compiled program and circuit summaries
# ---------------------------------------------------------------------------


def run_task5(task1: dict, task2: dict) -> dict:
    rows = task1["rows"]
    circuit_vs_table = Counter()
    circuit_vs_full_circuit_first = Counter()
    expanded_vs_min_table = Counter()
    gate_counts = []
    circuit_compile_ops = []
    runtime_gate_evals = []
    per_instance_circuit_cross = Counter()
    for row in rows:
        reps = row["representations"]
        ctx_tab = reps["shared_minimized_tables"]
        ctx_circ = reps["shared_minimized_circuit"]
        ctx_circ_rt = reps["shared_minimized_circuit_runtime"]
        full_circ = reps["full_state_circuit"]
        per_circ = reps["per_instance_minimized_circuit"]
        circuit_vs_table[
            "lt" if ctx_circ["program_bits"] < ctx_tab["program_bits"]
            else ("eq" if ctx_circ["program_bits"] == ctx_tab["program_bits"] else "gt")
        ] += 1
        gate_counts.append(ctx_circ["program_gates"])
        circuit_compile_ops.append(ctx_circ["program_compile_ops"])
        runtime_gate_evals.append(ctx_circ["runtime_ops_per_step"])
        # shared circuit vs per-instance circuit strict first n
        cr = r5.affine_crossover(
            ctx_circ["program_bits"], ctx_circ["per_instance_bits"],
            per_circ["program_bits"], per_circ["per_instance_bits"],
        )
        per_instance_circuit_cross[cr["a_lt_b_first_n"]] += 1
        if "expanded_horizon_circuit" in reps:
            exp = reps["expanded_horizon_circuit"]
            expanded_vs_min_table[
                "lt" if exp["program_bits"] < ctx_tab["program_bits"]
                else ("eq" if exp["program_bits"] == ctx_tab["program_bits"] else "gt")
            ] += 1
    # Runtime gate evals vs table lookups and full-state cell evals (values
    # reported separately; no mixed-unit conversion).
    runtime_vs_cell = Counter()
    for row in rows:
        reps = row["representations"]
        g = reps["shared_minimized_circuit_runtime"]["runtime_ops_per_step"]
        c = reps["full_state_on_the_fly"]["runtime_ops_per_step"]
        runtime_vs_cell["lt" if g < c else ("eq" if g == c else "gt")] += 1
    # Hierarchical program sharing from partition rows.
    dag_ratios = []
    for row in task2["rows"]:
        dag = row["dag_program_bits"]
        exp_tree = row["expanded_tree_program_bits"]
        if dag > 0:
            dag_ratios.append((exp_tree, dag, row["k"], row["unique_block_count"]))
    min_ratio = min((e / d for e, d, _, _ in dag_ratios), default=None)
    max_ratio = max((e / d for e, d, _, _ in dag_ratios), default=None)
    return {
        "streaming_rows": len(rows),
        "minimized_circuit_netlist_bits_vs_minimized_table_program_bits": dict(circuit_vs_table),
        "minimized_circuit_gate_counts": {
            "min": min(gate_counts) if gate_counts else None,
            "max": max(gate_counts) if gate_counts else None,
            "sum": sum(gate_counts),
            "distribution_sample": _dist(gate_counts[:32]),
        },
        "circuit_compile_ops_total": sum(circuit_compile_ops),
        "runtime_gate_eval_worst_case_min_max": [
            min(runtime_gate_evals) if runtime_gate_evals else None,
            max(runtime_gate_evals) if runtime_gate_evals else None,
        ],
        "runtime_gate_evals_vs_full_state_cell_evals": dict(runtime_vs_cell),
        "expanded_horizon_circuit_vs_minimized_table_program_bits": dict(expanded_vs_min_table),
        "shared_circuit_vs_per_instance_circuit_first_strict_n": {
            str(k): int(v) for k, v in sorted(per_instance_circuit_cross.items(), key=lambda kv: str(kv[0]))
        },
        "hierarchical_partition_rows": len(task2["rows"]),
        "dag_program_savings_bits_total": sum(
            r["dag_program_savings_bits"] for r in task2["rows"]
        ),
        "dag_program_savings_positive_rows": sum(
            1 for r in task2["rows"] if r["dag_program_savings_bits"] > 0
        ),
        "hierarchical_dag_vs_expanded_tree_program_ratio": {
            "min_expanded_over_dag": min_ratio,
            "max_expanded_over_dag": max_ratio,
            "note": "program bits only; per-instance state unchanged; finite k<=3 blocks",
        },
    }


def main() -> None:
    task1 = run_task1()
    task2 = run_task2()
    task3 = run_task3()
    task4 = run_task4()
    task5 = run_task5(task1, task2)
    results = _json_safe({
        "metadata": {
            "lane": "round5_use",
            "seed": SEED,
            "held_out_rules": HELD_OUT_RULES,
            "accounting": {
                "amortized_model": "M_total(n) = program_bits + n * per_instance_bits",
                "program_bits": "shared once: transition/output tables or circuit netlist, terminal table, shared encoder tables, interface maps, rule truth tables",
                "per_instance_bits": "persistent block class state + external environment state (plus per-instance tables in expanded baselines)",
                "units_kept_separate": [
                    "storage bits", "gate counts", "compile operations",
                    "table lookups per step", "cell rule lookups per step",
                    "gate evaluations per step",
                ],
                "circuit_synthesis": "exact ANF over GF(2): free inputs/constants, 2-input AND for monomials, 2-input XOR for term sums, no submonomial sharing",
                "netlist_encoding": "gates*(2+2*ceil(log2(max(2,n_in+2+gates)))) + n_out*width + 2*width",
                "process_model": "Moore generator; env state visible externally and charged in persistent memory; process-aware task machine may use layer/env state; alphabet abstraction charged matched env state/interface bits for isolation",
                "partition_model": "homogeneous ring partition into contiguous blocks; local quotient robust against remaining ring; composition verified on all declared global initial states; interface table reported separately",
            },
            "counts": {
                "task1_rows": len(task1["rows"]),
                "task2_rows": len(task2["rows"]),
                "task3_rows": len(task3["rows"]),
                "task4_rows": len(task4["rows"]),
            },
        },
        "verification": {
            "task1": task1["verification"],
            "task2": task2["verification"],
            "task3": task3["verification"],
            "task4": task4["verification"],
        },
        "task1_amortized_streaming": task1,
        "task2_partition_hierarchy": task2,
        "task3_correlated_processes": task3,
        "task4_placement": task4,
        "task5_compiled_programs": task5,
    })
    out_dir = Path(__file__).resolve().parent
    results_path = out_dir / "results.json"
    results_path.write_text(json.dumps(results, indent=2, sort_keys=True))
    results_sha = _sha256_file(results_path)
    sources = ["core.py", "run_benchmark.py"]
    manifest = {
        "lane": "round5_use",
        "seed": SEED,
        "results_file": "results.json",
        "results_sha256": results_sha,
        "results_bytes": results_path.stat().st_size,
        "source_sha256": {
            name: _sha256_file(out_dir / name) for name in sources
        },
        "test_file": "tests/test_round5_use.py",
        "test_sha256": _sha256_file(
            Path(__file__).resolve().parents[2] / "tests/test_round5_use.py"
        ) if (Path(__file__).resolve().parents[2] / "tests/test_round5_use.py").exists() else None,
        "notes_file": "notes.md",
        "claims_file": "claims.tsv",
        "commands": [
            "python3 -m experiments.round5_use.run_benchmark",
            "python3 -m pytest -q tests/test_round5_use.py",
        ],
    }
    manifest_path = out_dir / "manifest.json"
    manifest_path.write_text(json.dumps(_json_safe(manifest), indent=2, sort_keys=True))
    print(json.dumps({
        "results_sha256": results_sha,
        "results_bytes": results_path.stat().st_size,
        "counts": results["metadata"]["counts"],
    }, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
