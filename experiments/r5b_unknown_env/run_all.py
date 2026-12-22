"""Deterministic driver for Round 5B lane 4 unknown/adaptive environments.

Run from the repository root:
    python3 -m experiments.r5b_unknown_env.run_all

Writes ``experiments/r5b_unknown_env/results.json`` and a SHA-256 manifest
``experiments/r5b_unknown_env/manifest.json``.  All computations are exact
finite enumerations with exact integer/rational arithmetic.
"""

from __future__ import annotations

import hashlib
import json
import platform
import sys
import time
from fractions import Fraction
from pathlib import Path
from typing import Dict, List

from experiments.context4_use import core as r4_core
from experiments.contextual_use import core as r3_core
from experiments.r5b_unknown_env import analysis, games, instances, model

SEED = 20250428
ROOT = Path(__file__).resolve().parent
RESULTS_PATH = ROOT / "results.json"
MANIFEST_PATH = ROOT / "manifest.json"


def _json_safe(obj):
    if isinstance(obj, Fraction):
        return {"exact": model.rational_str(obj), "float": float(obj)}
    if isinstance(obj, dict):
        return {str(k): _json_safe(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_json_safe(v) for v in obj]
    if isinstance(obj, set):
        return sorted(_json_safe(v) for v in obj)
    return obj


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def ca_calibration() -> dict:
    """Cross-check the generalized quotient/cost against Round 4 core on CA."""
    cases = [
        ("rule1_w3_h3_free", [1, 1, 1], 3, 3, [0], True, [[0, 1, 2, 3]] * 3),
        ("rule6_w3_h3_free", [6, 6, 6], 3, 3, [0], True, [[0, 1, 2, 3]] * 3),
        ("rule30_w2_h3_initall", [30, 30], 2, 3, [0, 1, 2, 3], False, [[0, 1, 2, 3]] * 3),
        ("rule2_w2_h2_initall", [2, 2], 2, 2, [0, 1, 2, 3], True, [[0, 1, 2, 3]] * 2),
        ("rule77_w3_h3_free", [77, 77, 77], 3, 3, [0], True, [[0, 1, 2, 3]] * 3),
        ("rule20_w4_h3_fixed0", [20, 20, 20, 20], 4, 3, [0], True, [[0]] * 3),
        ("mixed_123_w3_h2_free", [1, 2, 3], 3, 2, [0], True, [[0, 1, 2, 3]] * 2),
    ]
    ring_env = r3_core.ring_environment([1] * 5, list(range(2)), 2, init_q_states={0})
    cases.append(
        (
            "ring_rule1_N5_w2_h2_q0",
            [1, 1],
            2,
            2,
            [0],
            True,
            [list(bt) for bt in ring_env["B"]],
        )
    )
    checks = []
    mismatches = []
    for name, rules, w, h, init, final, B in cases:
        reg = model.ca_region(rules, w, h, init, final, name=name)
        q = model.build_quotient(reg, B)
        c = model.cost_quotient(
            reg, B, q, model.schedule_interface_bits(B, 4)
        )
        rq = r4_core.build_quotient(rules, w, h, B, init, final)
        rc = r4_core.cost_quotient(rq)
        check = {
            "case": name,
            "class_counts_match": q["class_counts"] == rq["class_counts"],
            "persistent_bits_match": q["persistent_bits"] == rq["persistent_bits"],
            "transition_bits_match": c["transition_bits"] == rc["transition_bits"],
            "initialization_table_bits_match": (
                c["initialization_table_bits"] == rc["initialization_table_bits"]
            ),
            "round4_region_table_bits_match": (
                c["transition_bits"] + c["initialization_table_bits"]
                == rc["region_table_bits"]
            ),
            "verification_ok": model.verify_quotient(reg, B, q)["ok"],
        }
        check["ok"] = all(
            v for k, v in check.items() if k != "case" and k != "verification_ok"
        ) and check["verification_ok"]
        checks.append(check)
        if not check["ok"]:
            mismatches.append(check)
    return {
        "cases": checks,
        "count": len(checks),
        "mismatches": mismatches,
        "ok": not mismatches,
    }


def aggregate_verification(instance_results: Dict[str, dict]) -> dict:
    leaf_built = 0
    leaf_ok = True
    pairs_checked = 0
    pairs_dist = 0
    rollouts = 0
    rollout_errors = 0
    query_trees = 0
    query_truncated = False
    sensor_masks = 0
    belief_checks = 0
    belief_rollouts = 0
    belief_ok = True
    for name, res in instance_results.items():
        v = res["verification"]
        leaf_built += v["leaf_realizations_built"]
        leaf_ok = leaf_ok and v["leaf_structure_and_minimality_ok"]
        pairs_checked += v["leaf_minimality_pairs_checked"]
        pairs_dist += v["leaf_minimality_pairs_distinguished"]
        rollouts += v["leaf_rollout_checks"]
        rollout_errors += v["leaf_rollout_errors"]
        qe = res.get("query_game", {}).get("enumeration", {})
        query_trees += qe.get("enumerated", 0)
        query_truncated = query_truncated or qe.get("truncated", False)
        sensor_masks += res.get("sensor_game", {}).get("mask_count", 0)
        b = res.get("belief_adaptive")
        if b is not None:
            belief_checks += b.get("verification_belief_checks", 0)
            belief_rollouts += b.get("verification_rollout_checks", 0)
            belief_ok = belief_ok and b.get("verification_ok", False)
    return {
        "instances": len(instance_results),
        "leaf_realizations_built": leaf_built,
        "leaf_structure_and_minimality_ok": leaf_ok,
        "leaf_minimality_pairs_checked": pairs_checked,
        "leaf_minimality_pairs_distinguished": pairs_dist,
        "leaf_rollout_checks": rollouts,
        "leaf_rollout_errors": rollout_errors,
        "query_trees_enumerated": query_trees,
        "query_enumeration_truncated": query_truncated,
        "sensor_masks_enumerated": sensor_masks,
        "belief_adaptive_rollout_checks": belief_rollouts,
        "belief_adaptive_belief_checks": belief_checks,
        "belief_adaptive_all_ok": belief_ok,
    }


def build_witnesses(instances_results: Dict[str, dict]) -> dict:
    """Extract concise, exact witness facts from computed instance results."""
    w = {}

    def qbest(inst, key):
        return instances_results[inst]["query_game"]["best_by_objective"][key]

    def sbest(inst, key):
        return instances_results[inst]["sensor_game"]["best_by_objective"][key]

    # W1: abstract 4-bit adaptive query beats robust on storage, robust on ops.
    a4 = instances_results["abs_four_bit_uniform"]
    rob = a4["robust"]
    qfull = qbest("abs_four_bit_uniform", "min_library_informative_query")
    w["abs4_adaptive_vs_robust"] = {
        "robust": {
            "persistent": rob["task_persistent_bits_worst"],
            "active_table": rob["task_active_table_bits_worst"],
            "library": rob["library_total_bits"],
            "queries": rob["queries_worst"],
            "runtime_ops": rob["runtime_total_ops_worst"],
        },
        "query_min_library": {
            "policy": qfull["query_tree"],
            "persistent": qfull["task_persistent_bits_worst"],
            "active_table": qfull["task_active_table_bits_worst"],
            "library": qfull["library_total_bits"],
            "queries": qfull["queries_worst"],
            "runtime_ops": qfull["runtime_total_ops_worst"],
        },
        "adaptive_storage_better": (
            qfull["task_persistent_bits_worst"] < rob["task_persistent_bits_worst"]
            and qfull["task_active_table_bits_worst"] < rob["task_active_table_bits_worst"]
            and qfull["library_total_bits"] < rob["library_total_bits"]
        ),
        "robust_runtime_better": (
            rob["queries_worst"] < qfull["queries_worst"]
            and rob["runtime_total_ops_worst"] < qfull["runtime_total_ops_worst"]
        ),
    }
    qpart = qbest("abs_four_bit_uniform", "partial_identification_min_library")
    qfull_all = qbest("abs_four_bit_uniform", "full_identification_min_library")
    w["abs4_partial_vs_full_query"] = {
        "partial_library": qpart["library_total_bits"],
        "partial_leaves": qpart["leaves"],
        "partial_active_worst": qpart["task_active_table_bits_worst"],
        "partial_persistent_worst": qpart["task_persistent_bits_worst"],
        "full_library": qfull_all["library_total_bits"],
        "full_leaves": qfull_all["leaves"],
        "full_active_worst": qfull_all["task_active_table_bits_worst"],
        "full_persistent_worst": qfull_all["task_persistent_bits_worst"],
        "partial_library_better": qpart["library_total_bits"] < qfull_all["library_total_bits"],
        "full_active_better": qfull_all["task_active_table_bits_worst"] < qpart["task_active_table_bits_worst"],
    }
    sfull = sbest("abs_four_bit_uniform", "min_library_informative_sensor")
    w["abs4_sensor_vs_query"] = {
        "sensor_best_library": sfull["library_total_bits"],
        "sensor_best_mask": sfull["sensor_mask"],
        "sensor_count": sfull["sensor_count"],
        "sensor_runtime_ops": sfull["runtime_total_ops_worst"],
        "query_best_library": qfull["library_total_bits"],
        "query_count": qfull["queries_worst"],
        "query_runtime_ops": qfull["runtime_total_ops_worst"],
    }

    # W2: minimax vs expected query-tree divergence.
    mm = instances_results["abs_four_bit_skewed_minimax_expected"]
    qmin = qbest("abs_four_bit_skewed_minimax_expected", "minimax_active_table")
    qexp = qbest("abs_four_bit_skewed_minimax_expected", "expected_active_table")
    w["minimax_vs_expected_tree"] = {
        "minimax_policy_tree": qmin["query_tree"],
        "minimax_queries_worst": qmin["queries_worst"],
        "minimax_queries_expected": qmin["queries_expected"],
        "minimax_active_worst": qmin["task_active_table_bits_worst"],
        "expected_policy_tree": qexp["query_tree"],
        "expected_queries_worst": qexp["queries_worst"],
        "expected_queries_expected": qexp["queries_expected"],
        "expected_active_expected": qexp["task_active_table_bits_expected"],
        "identical_active_worst": (
            qmin["task_active_table_bits_worst"]
            == qexp["task_active_table_bits_worst"]
        ),
        "divergent_policies": qmin["query_tree"] != qexp["query_tree"],
        "minimax_prefers_lower_worst_queries": (
            qmin["queries_worst"] < qexp["queries_worst"]
        ),
        "expected_prefers_lower_expected_queries": (
            qexp["queries_expected"] < qmin["queries_expected"]
        ),
    }

    # W3: two-bit crossing: robust loses active tables but wins library/runtime.
    a2 = instances_results["abs_two_bit_cross"]
    rob2 = a2["robust"]
    q2 = qbest("abs_two_bit_cross", "full_identification_min_library")
    s2 = sbest("abs_two_bit_cross", "min_library_full_identification")
    w["abs2_robust_vs_adaptive"] = {
        "robust_library": rob2["library_total_bits"],
        "robust_active": rob2["task_active_table_bits_worst"],
        "robust_persistent": rob2["task_persistent_bits_worst"],
        "query_full_library": q2["library_total_bits"],
        "query_full_active": q2["task_active_table_bits_worst"],
        "query_full_persistent": q2["task_persistent_bits_worst"],
        "sensor_full_library": s2["library_total_bits"],
        "sensor_full_active": s2["task_active_table_bits_worst"],
        "robust_library_smaller_than_query": (
            rob2["library_total_bits"] < q2["library_total_bits"]
        ),
        "robust_library_smaller_than_sensor": (
            rob2["library_total_bits"] < s2["library_total_bits"]
        ),
        "adaptive_active_smaller": (
            q2["task_active_table_bits_worst"]
            < rob2["task_active_table_bits_worst"]
        ),
    }

    # W4: greedy sensor count failure.
    g5 = instances_results["abs_five_bit_sensor_greedy"]
    gaps = g5["sensor_gaps"]
    w["sensor_greedy_failure"] = {
        "greedy_full_id": gaps.get("greedy_full_id", {}),
        "greedy_library": gaps.get("greedy_library", {}),
        "greedy_active_table": gaps.get("greedy_active_table", {}),
        "exact_min_full_id_policy": {
            "mask": sbest("abs_five_bit_sensor_greedy", "min_sensor_count_full_id")["sensor_mask"],
            "sensor_count": sbest("abs_five_bit_sensor_greedy", "min_sensor_count_full_id")["sensor_count"],
            "library": sbest("abs_five_bit_sensor_greedy", "min_sensor_count_full_id")["library_total_bits"],
            "active_table": sbest("abs_five_bit_sensor_greedy", "min_sensor_count_full_id")["task_active_table_bits_worst"],
        },
    }

    # W5/W6: CA constant families: two-way storage/query tradeoffs.
    for inst_name in ["ca_rule1_constant_unknown", "ca_rule6_constant_unknown"]:
        res = instances_results[inst_name]
        robc = res["robust"]
        qlib = qbest(inst_name, "min_library_informative_query")
        qfullc = qbest(inst_name, "full_identification_min_library")
        qpartc = qbest(inst_name, "partial_identification_min_library")
        sfullc = sbest(inst_name, "min_library_informative_sensor")
        w[inst_name] = {
            "robust": {
                "persistent": robc["task_persistent_bits_worst"],
                "active_table": robc["task_active_table_bits_worst"],
                "library": robc["library_total_bits"],
                "queries": robc["queries_worst"],
                "runtime_ops": robc["runtime_total_ops_worst"],
            },
            "query_min_library": {
                "leaves": qlib["leaves"],
                "persistent": qlib["task_persistent_bits_worst"],
                "active_table": qlib["task_active_table_bits_worst"],
                "library": qlib["library_total_bits"],
                "queries": qlib["queries_worst"],
                "runtime_ops": qlib["runtime_total_ops_worst"],
            },
            "query_full_min_library": {
                "library": qfullc["library_total_bits"],
                "active_table": qfullc["task_active_table_bits_worst"],
                "persistent": qfullc["task_persistent_bits_worst"],
            },
            "query_partial_min_library": {
                "leaves": qpartc["leaves"],
                "library": qpartc["library_total_bits"],
                "active_table": qpartc["task_active_table_bits_worst"],
                "persistent": qpartc["task_persistent_bits_worst"],
                "expected_persistent": qpartc["task_persistent_bits_expected"],
            },
            "sensor_min_library": {
                "mask": sfullc["sensor_mask"],
                "sensor_count": sfullc["sensor_count"],
                "leaves": sfullc["leaves"],
                "library": sfullc["library_total_bits"],
                "active_table": sfullc["task_active_table_bits_worst"],
                "persistent": sfullc["task_persistent_bits_worst"],
            },
            "full_state_baseline": res["full_state_baseline"],
            "adaptive_beats_robust_library": (
                qlib["library_total_bits"] < robc["library_total_bits"]
            ),
            "robust_beats_adaptive_library": (
                robc["library_total_bits"] < qfullc["library_total_bits"]
            ),
            "partial_beats_full_library": (
                qpartc["library_total_bits"] < qfullc["library_total_bits"]
            ),
        }
        b = res.get("belief_adaptive")
        if b is not None:
            w[inst_name]["belief_adaptive_online"] = {
                "persistent": b["persistent_bits"],
                "active_table": b["active_table_bits"],
                "library": b["library_total_bits"],
                "state_counts": b["state_counts_by_layer"],
                "queries": b["queries_worst"],
                "runtime_ops": b["runtime_total_ops_worst"],
                "verification_ok": b["verification_ok"],
                "dominates_robust_library": b["library_total_bits"]
                < robc["library_total_bits"],
            }

    # W7: task-equivalent environments: zero value of information.
    te = instances_results["ca_rule6_task_equivalent_tags"]
    robte = te["robust"]
    qte = qbest("ca_rule6_task_equivalent_tags", "min_library_informative_query")
    ste = sbest("ca_rule6_task_equivalent_tags", "min_library_informative_sensor")
    bte = te.get("belief_adaptive")
    w["task_equivalent_zero_voi"] = {
        "robust_library": robte["library_total_bits"],
        "robust_persistent": robte["task_persistent_bits_worst"],
        "robust_active": robte["task_active_table_bits_worst"],
        "query_split_library": qte["library_total_bits"],
        "query_split_persistent": qte["task_persistent_bits_worst"],
        "query_split_active": qte["task_active_table_bits_worst"],
        "query_split_queries": qte["queries_worst"],
        "sensor_split_library": ste["library_total_bits"],
        "sensor_split_persistent": ste["task_persistent_bits_worst"],
        "belief_adaptive_T2": (
            {
                "persistent": bte["persistent_bits"],
                "active_table": bte["active_table_bits"],
                "library": bte["library_total_bits"],
                "queries": bte["queries_worst"],
                "verification_ok": bte["verification_ok"],
            }
            if bte is not None
            else None
        ),
        "robust_dominates_nonempty_sensor": (
            robte["library_total_bits"] < ste["library_total_bits"]
            and robte["task_persistent_bits_worst"] < ste["task_persistent_bits_worst"]
        ),
        "belief_T2_ties_robust": (
            bte is not None
            and robte["library_total_bits"] == bte["library_total_bits"]
            and robte["task_persistent_bits_worst"] == bte["persistent_bits"]
            and robte["task_active_table_bits_worst"] == bte["active_table_bits"]
        ),
    }

    # W8: observational indistinguishability is timing/channel dependent.
    ind = instances_results["ca_rule6_uninformative_observations"]
    robind = ind["robust"]
    clind = ind["clairvoyant"]
    qind = qbest("ca_rule6_uninformative_observations", "min_library_total_bits")
    sins = ind["sensor_game"]["all_masks_brief"]
    bind = ind.get("belief_adaptive")
    w["observational_indistinguishability"] = {
        "clairvoyant_T0_persistent_worst": clind["task_persistent_bits_worst"],
        "clairvoyant_T0_active_worst": clind["task_active_table_bits_worst"],
        "clairvoyant_T0_active_expected": clind["task_active_table_bits_expected"],
        "robust_persistent": robind["task_persistent_bits_worst"],
        "robust_active": robind["task_active_table_bits_worst"],
        "robust_library": robind["library_total_bits"],
        "T1_only_query_policy_library": qind["library_total_bits"],
        "T1_only_query_policy_leaves": qind["leaves"],
        "T1_sensor_mask_libraries": [
            {
                "mask": p["sensor_mask"],
                "count": p["sensor_count"],
                "leaf_count": p["leaf_count"],
                "library": p["library_total_bits"],
                "persistent": p["task_persistent_bits_worst"],
                "active": p["task_active_table_bits_worst"],
            }
            for p in sins
        ],
        "T1_robust_dominates_all_nonempty_sensors": all(
            p["library_total_bits"] > robind["library_total_bits"]
            for p in sins
            if p["sensor_count"] > 0
        ),
        "T1_clairvoyant_gap_unattainable": (
            clind["task_persistent_bits_worst"] < robind["task_persistent_bits_worst"]
        ),
        "T2_online_belief_policy": (
            {
                "persistent": bind["persistent_bits"],
                "active_table": bind["active_table_bits"],
                "library": bind["library_total_bits"],
                "queries": bind["queries_worst"],
                "runtime_ops": bind["runtime_total_ops_worst"],
                "state_counts": bind["state_counts_by_layer"],
                "verification_ok": bind["verification_ok"],
            }
            if bind is not None
            else None
        ),
        "T2_online_beats_robust": (
            bind is not None
            and bind["persistent_bits"] < robind["task_persistent_bits_worst"]
            and bind["active_table_bits"] < robind["task_active_table_bits_worst"]
            and bind["library_total_bits"] < robind["library_total_bits"]
        ),
    }

    # W9: ring sensor partial identification.
    ring = instances_results["ca_ring_rule1_N5_w2_h2_sensor"]
    robring = ring["robust"]
    clring = ring["clairvoyant"]
    sring = sbest("ca_ring_rule1_N5_w2_h2_sensor", "min_library_informative_sensor")
    sring_full = sbest("ca_ring_rule1_N5_w2_h2_sensor", "min_sensor_count_full_id")
    w["ring_sensor_partial_identification"] = {
        "robust": {
            "persistent": robring["task_persistent_bits_worst"],
            "active_table": robring["task_active_table_bits_worst"],
            "library": robring["library_total_bits"],
        },
        "clairvoyant": {
            "persistent": clring["task_persistent_bits_worst"],
            "active_table_worst": clring["task_active_table_bits_worst"],
            "active_table_expected": clring["task_active_table_bits_expected"],
        },
        "best_sensor": {
            "mask": sring["sensor_mask"],
            "sensor_count": sring["sensor_count"],
            "leaves": sring["leaves"],
            "persistent": sring["task_persistent_bits_worst"],
            "active_table": sring["task_active_table_bits_worst"],
            "library": sring["library_total_bits"],
        },
        "full_id_sensor": {
            "mask": sring_full["sensor_mask"],
            "sensor_count": sring_full["sensor_count"],
            "leaves": sring_full["leaves"],
            "persistent": sring_full["task_persistent_bits_worst"],
            "active_table": sring_full["task_active_table_bits_worst"],
            "library": sring_full["library_total_bits"],
        },
        "partial_beats_robust_library": (
            sring["library_total_bits"] < robring["library_total_bits"]
        ),
        "partial_beats_full_library": (
            sring["library_total_bits"] < sring_full["library_total_bits"]
        ),
        "robust_beats_best_sensor_persistent": (
            robring["task_persistent_bits_worst"]
            < sring["task_persistent_bits_worst"]
        ),
    }
    return w


def main() -> None:
    t0 = time.time()
    calibration = ca_calibration()
    instance_results: Dict[str, dict] = {}
    for name, builder in instances.BUILDERS:
        fam, meta = builder()
        instance_results[name] = analysis.evaluate_family(
            fam, include_belief=True, metadata=meta
        )
    witnesses = build_witnesses(instance_results)
    verification = aggregate_verification(instance_results)
    elapsed = time.time() - t0
    results = {
        "meta": {
            "lane": "round5b-lane4-unknown-adaptive-environments",
            "seed": SEED,
            "command": "python3 -m experiments.r5b_unknown_env.run_all",
            "python": platform.python_version(),
            "parameters": {
                "instances": [name for name, _ in instances.BUILDERS],
                "priors": "explicit rationals per instance; uniform unless stated",
            },
            "timing_convention": (
                "Task Moore output emitted before current boundary symbol; "
                "pre-run queries/sensors execute before layer 0 and select a "
                "realization leaf; belief-adaptive T2 observes boundary inputs "
                "at transition time only."
            ),
            "cost_convention": (
                "Interface schedule bits: full alphabet 0, constant singleton "
                "ceil(log2 K), other K*h; selector bits charged in adaptive "
                "persistent state; query protocol bits count branching table "
                "plus tree structure; sensor protocol bits count mask width, "
                "decoder, and separately observation bits; no unit exchange "
                "rate is defined."
            ),
        },
        "calibration_against_round4": calibration,
        "instances": instance_results,
        "witnesses": witnesses,
        "verification_global": verification,
    }
    results_safe = _json_safe(results)
    RESULTS_PATH.write_text(
        json.dumps(results_safe, indent=2, sort_keys=True) + "\n"
    )
    source_files = [
        "model.py",
        "games.py",
        "analysis.py",
        "instances.py",
        "run_all.py",
    ]
    manifest = {
        "command": "python3 -m experiments.r5b_unknown_env.run_all",
        "seed": SEED,
        "python": platform.python_version(),
        "results.json": {
            "bytes": RESULTS_PATH.stat().st_size,
            "sha256": _sha256_file(RESULTS_PATH),
        },
        "source_files": {
            name: _sha256_file(ROOT / name) for name in source_files
        },
    }
    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    print(
        json.dumps(
            {
                "results_bytes": RESULTS_PATH.stat().st_size,
                "results_sha256": manifest["results.json"]["sha256"],
                "calibration_ok": calibration["ok"],
                "verification": verification,
                "elapsed_seconds": round(elapsed, 3),
            },
            indent=2,
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main()
