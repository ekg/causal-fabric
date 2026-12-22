"""Reproduce Experiment C (observing and controlling a region).

Run from repository root:
    python3 experiments/observability/run_experiments.py
Optional:
    python3 experiments/observability/run_experiments.py --json PATH

All results are exact GF(2) / finite-state enumerations except where a field
name explicitly says entropy (Shannon entropy of an exact finite distribution,
reported in bits).  No numerical SVD or tolerance is used.
"""

from __future__ import annotations

import argparse
import json
import random
from collections import defaultdict
from pathlib import Path

from .cut_profiles import tripartite_cut_profile_general
from .gf2 import mat_pow, rank
from .invariants import g_tripartite, scaled_cut_certificate, tripartite_cut_profiles
from .linear import (
    LINEAR_RULES,
    ca_matrix,
    exchange_failure_witness,
    exact_grouped_cover,
    force_output_open_loop,
    greedy_grouped_cover,
    greedy_witness_dim4,
    greedy_witness_dim6_strict,
    grouped_sensor_analysis,
    reachability_traces,
    trace_subspaces,
)
from .nonlinear import (
    adaptive_force_output,
    controlled_trace,
    min_individual_observations_nonlinear,
    min_interventions_identify_adaptive,
    min_interventions_identify_open_loop,
    open_loop_force_output,
    passive_classes,
    passive_sensor_search,
    passive_trace,
    simulate_adaptive_policy,
    transition_table,
)
from .subspace_minimality import (
    exhaustive_three_location_analysis,
    strict_first_pick_analysis,
)


def jsonable(obj):
    if isinstance(obj, dict):
        return {str(k): jsonable(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [jsonable(v) for v in obj]
    if isinstance(obj, set):
        return sorted(jsonable(v) for v in obj)
    if isinstance(obj, float):
        return round(obj, 12)
    return obj


def linear_ca_table() -> list[dict]:
    rows = []
    for n in (3, 4, 5, 6):
        for rule in LINEAR_RULES:
            a = ca_matrix(rule, n)
            c = [1 << i for i in range(n)]
            an = grouped_sensor_analysis(a, c, n - 1)
            row = {
                "rule": rule,
                "n": n,
                "t_horizon": n - 1,
                "trace_dims": an["trace_dims"],
                "observable_dim": an["observable_dim"],
                "fully_observable": an["fully_observable"],
                "individual_min_observations": an["individual"][
                    "min_individual_observations"
                ],
                "exact_grouped_cost": an["exact_grouped"]["cost"],
                "exact_optimal_subsets": an["exact_grouped"]["optimal_subsets"],
                "greedy_grouped_cost": an["greedy_grouped"]["cost"],
                "greedy_grouped_chosen": an["greedy_grouped"]["chosen"],
                "greedy_suboptimal": an["greedy_suboptimal"],
                "output_map_rank": rank(a),
            }
            if n == 3:
                blocks = [[0], [1], [2]]
                g = g_tripartite(a, n, blocks)
                profs = tripartite_cut_profiles(a, n, blocks)
                row["g"] = g["g"]
                row["e"] = g["e"]
                row["cut_log2_ranks"] = [p["log2_rank"] for p in profs]
                row["cut_flat"] = [p["flat_certified"] for p in profs]
                row["cut_normalized_squared"] = [
                    p["normalized_squared_singular_value"] for p in profs
                ]
            rows.append(row)
    return rows


def linear_reachability_table() -> list[dict]:
    """Actuator grouping with B = I: reachability columns A^j e_i, j=0..T."""
    rows = []
    for n in (3, 4, 5, 6):
        for rule in LINEAR_RULES:
            a = ca_matrix(rule, n)
            b_cols = [1 << i for i in range(n)]
            traces = reachability_traces(a, b_cols, n - 1)
            bases = trace_subspaces(traces)
            union = [v for basis in bases for v in basis]
            reach_dim = rank(union)
            exact = exact_grouped_cover(traces, target_dim=reach_dim, collect_all=True)
            greedy = greedy_grouped_cover(bases, target_dim=reach_dim)
            # Individual control columns: matroid basis size = reach_dim.
            rows.append(
                {
                    "rule": rule,
                    "n": n,
                    "t_horizon": n - 1,
                    "trace_dims": [len(b) for b in bases],
                    "reachable_dim": reach_dim,
                    "fully_controllable": reach_dim == n,
                    "individual_min_control_columns": reach_dim,
                    "exact_grouped_actuators": exact["cost"],
                    "exact_optimal_actuator_subsets": exact["optimal_subsets"],
                    "greedy_grouped_actuators": greedy["cost"],
                    "greedy_actuator_chosen": greedy["chosen"],
                    "greedy_suboptimal": (
                        greedy["cost"] > exact["cost"]
                        if greedy["cost"] is not None and exact["cost"] is not None
                        else False
                    ),
                }
            )
    return rows


def linear_force_table() -> list[dict]:
    """Open-loop hidden-state forcing of y_T = x_T[0] to 1 at T=2, B=I, n=3."""
    rows = []
    for rule in LINEAR_RULES:
        a = ca_matrix(rule, 3)
        b_cols = [1 << i for i in range(3)]
        row = {"rule": rule, "n": 3, "t_deadline": 2, "target_cell": 0, "desired": 1}
        for desired in (0, 1):
            res = force_output_open_loop(
                a, b_cols, 1 << 0, 2, desired, uncertainty_basis=None
            )
            row[f"desired_{desired}"] = {
                "possible": res["possible"],
                "min_interventions": res["min_interventions"],
                "reason": res["reason"],
            }
        rows.append(row)
    return rows


def nonlinear_passive_scan_n4() -> dict:
    min_sensor_dist: dict[int, int] = defaultdict(int)
    greedy_failures = {"entropy": 0, "classes": 0, "pairs": 0}
    for rule in range(256):
        ps = passive_sensor_search(rule, 4, 2)
        min_sensor_dist[ps["exact_min_sensors"]] += 1
        for g in ("entropy", "classes", "pairs"):
            if ps[f"greedy_{g}"]["suboptimal"]:
                greedy_failures[g] += 1
    return {
        "n": 4,
        "t_horizon": 2,
        "passive_min_sensor_distribution": {
            str(k): v for k, v in sorted(min_sensor_dist.items())
        },
        "greedy_suboptimal_counts": greedy_failures,
    }


def calibration_scaled_checks() -> list[dict]:
    rows = []
    for t in (1, 2):
        for rule in (90, 102, 150, 170):
            cert = scaled_cut_certificate(rule, t)
            n = cert["n"]
            a = ca_matrix(rule, n)
            f_rows = mat_pow(a, t)
            g = g_tripartite(f_rows, n, cert["blocks"])
            rows.append(
                {
                    "rule": rule,
                    "t": t,
                    "n": n,
                    "cut_log2_ranks": [
                        p["log2_rank"] for p in cert["party_profiles"]
                    ],
                    "flat_certified": [
                        p["flat_certified"] for p in cert["party_profiles"]
                    ],
                    "normalized_squared_singular_value": [
                        p["normalized_squared_singular_value"]
                        for p in cert["party_profiles"]
                    ],
                    "multiplicity": [
                        p["multiplicity"] for p in cert["party_profiles"]
                    ],
                    "g": g["g"],
                    "s_schmidt": g["s_schmidt"],
                    "e": g["e"],
                }
            )
    return rows


def sensor_library_dependence_demo() -> dict:
    """Same dynamics A and same #locations, same entropy/individual cost,
    different exact grouped sensor cost because traces depend on C."""
    a_rows = [2, 14, 12, 12]
    t_horizon = 2
    libraries = {
        "C1": [11, 14, 13],
        "C2": [15, 8, 2],
    }
    out = {"a_rows": a_rows, "n": 4, "t_horizon": t_horizon, "libraries": {}}
    for name, c_rows in libraries.items():
        an = grouped_sensor_analysis(a_rows, c_rows, t_horizon)
        out["libraries"][name] = {
            "c_rows": c_rows,
            "trace_dims": an["trace_dims"],
            "observable_dim": an["observable_dim"],
            "fully_observable": an["fully_observable"],
            "individual_min_observations": an["individual"][
                "min_individual_observations"
            ],
            "exact_grouped_cost": an["exact_grouped"]["cost"],
            "exact_optimal_subsets": an["exact_grouped"]["optimal_subsets"],
            "greedy_grouped_cost": an["greedy_grouped"]["cost"],
        }
    return out


def linear_witnesses() -> dict:
    dim4 = greedy_witness_dim4()
    dim6 = greedy_witness_dim6_strict()
    exchange = exchange_failure_witness()
    return {
        "greedy_witness_dim4": {
            "a_rows": dim4["a_rows"],
            "c_rows": dim4["c_rows"],
            "t_horizon": dim4["t_horizon"],
            "trace_dims": dim4["analysis"]["trace_dims"],
            "exact_cost": dim4["analysis"]["exact_grouped"]["cost"],
            "exact_optimal_subsets": dim4["analysis"]["exact_grouped"][
                "optimal_subsets"
            ],
            "greedy_cost": dim4["analysis"]["greedy_grouped"]["cost"],
            "greedy_chosen": dim4["analysis"]["greedy_grouped"]["chosen"],
            "individual_min_observations": dim4["analysis"]["individual"][
                "min_individual_observations"
            ],
        },
        "greedy_witness_dim6_strict": {
            "a_rows": dim6["a_rows"],
            "c_rows": dim6["c_rows"],
            "t_horizon": dim6["t_horizon"],
            "trace_dims": dim6["analysis"]["trace_dims"],
            "exact_cost": dim6["analysis"]["exact_grouped"]["cost"],
            "exact_optimal_subsets": dim6["analysis"]["exact_grouped"][
                "optimal_subsets"
            ],
            "greedy_cost": dim6["analysis"]["greedy_grouped"]["cost"],
            "greedy_chosen": dim6["analysis"]["greedy_grouped"]["chosen"],
            "individual_min_observations": dim6["analysis"]["individual"][
                "min_individual_observations"
            ],
        },
        "exchange_failure_witness": {
            "a_rows": exchange["a_rows"],
            "c_rows": exchange["c_rows"],
            "t_horizon": exchange["t_horizon"],
            "traces": exchange["traces"],
            "all_sets_augmentation_holds": exchange[
                "all_sets_augmentation_holds"
            ],
            "singleton_ranks": exchange["singleton_ranks"],
            "submodular": exchange["submodular"],
        },
    }


def random_linear_greedy_scan() -> dict:
    rng = random.Random(20241218)
    per_shape = {}
    total_fail = 0
    total_trials = 0
    grouped_beats_individual = 0
    for n in (4, 5, 6, 7):
        for m in (3, 4, 5, 6):
            fails = 0
            savings = 0
            total = 0
            for _ in range(100):
                a = [rng.randrange(1, 1 << n) for _ in range(n)]
                c = [rng.randrange(1, 1 << n) for _ in range(m)]
                t_horizon = rng.choice([1, 2, 3])
                an = grouped_sensor_analysis(a, c, t_horizon)
                if (
                    an["exact_grouped"]["success"]
                    and an["greedy_grouped"]["success"]
                ):
                    total += 1
                    total_trials += 1
                    if (
                        an["greedy_grouped"]["cost"]
                        > an["exact_grouped"]["cost"]
                    ):
                        fails += 1
                        total_fail += 1
                    if (
                        an["exact_grouped"]["cost"]
                        < an["individual"]["min_individual_observations"]
                    ):
                        savings += 1
                        grouped_beats_individual += 1
            per_shape[f"n={n},m={m}"] = {
                "trials": total,
                "greedy_suboptimal": fails,
                "grouped_beats_individual_count": savings,
            }
    return {
        "seed": 20241218,
        "per_shape": per_shape,
        "total_trials": total_trials,
        "greedy_suboptimal": total_fail,
        "grouped_cost_below_individual_cost": grouped_beats_individual,
    }


def nonlinear_cut_profile_scan() -> dict:
    profiles: dict[tuple, list[tuple[int, int]]] = defaultdict(list)
    pair_examples = {}
    for rule in range(256):
        cp = tripartite_cut_profile_general(rule, 3, [[0], [1], [2]], 1)
        ps = passive_sensor_search(rule, 3, 2)
        sig = (
            tuple(cp["log2_ranks"]),
            tuple(cp["flat_flags"]),
        )
        profiles[sig].append((rule, ps["exact_min_sensors"]))
    summary = []
    for sig, items in sorted(profiles.items(), key=lambda kv: str(kv[0])):
        summary.append(
            {
                "cut_log2_ranks": list(sig[0]),
                "flat_flags": list(sig[1]),
                "num_rules": len(items),
                "min_sensor_costs": sorted(set(c for _, c in items)),
                "sample_rules": [r for r, _ in items[:8]],
            }
        )
    # Explicit identical-cut-profile pair with different optimal sensor count.
    for rule in (15, 30):
        cp = tripartite_cut_profile_general(rule, 3, [[0], [1], [2]], 1)
        ps = passive_sensor_search(rule, 3, 2)
        pair_examples[str(rule)] = {
            "cut_log2_ranks": cp["log2_ranks"],
            "flat_flags": cp["flat_flags"],
            "normalized_squared": [
                p["normalized_squared_singular_value"]
                for p in cp["profiles"]
            ],
            "exact_min_sensors": ps["exact_min_sensors"],
            "optimal_sensor_sets": ps["optimal_sensor_sets"],
            "full_sensor_entropy_bits": ps["full_sensor_entropy_bits"],
            "individual_min_observations": min_individual_observations_nonlinear(
                rule, 3, 2
            )["min_individual_observations"],
        }
    return {"profile_classes": summary, "witness_15_vs_30": pair_examples}


def nonlinear_rule_scan_n3() -> dict:
    min_sensor_dist: dict[int, int] = defaultdict(int)
    greedy_failures = {"entropy": 0, "classes": 0, "pairs": 0}
    active_identify_improves_total = []
    open_loop_identify_gains = []
    adaptive_identify_better = []
    for rule in range(256):
        ps = passive_sensor_search(rule, 3, 2)
        pmin = ps["exact_min_sensors"]
        min_sensor_dist[pmin] += 1
        for g in ("entropy", "classes", "pairs"):
            if ps[f"greedy_{g}"]["suboptimal"]:
                greedy_failures[g] += 1
        best_total = pmin
        best_detail = None
        for sm in range(1, 8):
            pc = passive_classes(rule, 3, 2, sm)
            if pc["identifies_initial_state"]:
                total = sm.bit_count()
                if total < best_total:
                    best_total = total
                    best_detail = {
                        "rule": rule,
                        "sensor_mask": sm,
                        "sensor_count": sm.bit_count(),
                        "interventions": 0,
                    }
                continue
            ol = min_interventions_identify_open_loop(rule, 3, 2, sm)
            if ol["possible"]:
                total = sm.bit_count() + ol["min_interventions"]
                if total < pmin:
                    open_loop_identify_gains.append(
                        {
                            "rule": rule,
                            "passive_min_sensors": pmin,
                            "sensor_mask": sm,
                            "sensors": sm.bit_count(),
                            "interventions": ol["min_interventions"],
                            "control": ol["example_control"],
                            "passive_classes": pc["num_classes"],
                        }
                    )
                if total < best_total:
                    best_total = total
                    best_detail = {
                        "rule": rule,
                        "sensor_mask": sm,
                        "sensor_count": sm.bit_count(),
                        "interventions": ol["min_interventions"],
                        "control": ol["example_control"],
                    }
                ad = min_interventions_identify_adaptive(rule, 3, 2, sm)
                if (
                    ad["possible"]
                    and ad["min_interventions"] < ol["min_interventions"]
                ):
                    adaptive_identify_better.append(
                        {
                            "rule": rule,
                            "sensor_mask": sm,
                            "open_loop": ol["min_interventions"],
                            "adaptive": ad["min_interventions"],
                        }
                    )
        if best_total < pmin:
            active_identify_improves_total.append(
                {
                    "rule": rule,
                    "passive_min_sensors": pmin,
                    "best_total_sensors_plus_interventions": best_total,
                    "detail": best_detail,
                }
            )
    return {
        "passive_min_sensor_distribution": dict(sorted(min_sensor_dist.items())),
        "greedy_suboptimal_counts": greedy_failures,
        "active_identify_improves_total": active_identify_improves_total,
        "adaptive_better_than_open_loop_identify_count": len(
            adaptive_identify_better
        ),
        "adaptive_better_examples": adaptive_identify_better[:5],
        "open_loop_identify_gain_count": len(open_loop_identify_gains),
        "open_loop_identify_gain_examples": open_loop_identify_gains[:10],
    }


def nonlinear_forcing_scan_n3() -> dict:
    open_possible_costs: dict[int, int] = defaultdict(int)
    adaptive_full_costs: dict[int, int] = defaultdict(int)
    open_impossible_adaptive_possible = 0
    adaptive_better_when_both = []
    open_impossible_examples = []
    for rule in range(256):
        ol = open_loop_force_output(rule, 3, 2, 0, 1)
        af = adaptive_force_output(rule, 3, 2, 0, 1, sensor_mask=7)
        if ol["possible"]:
            open_possible_costs[ol["min_interventions"]] += 1
            if af["possible"] and af["min_interventions"] < ol["min_interventions"]:
                adaptive_better_when_both.append(
                    {
                        "rule": rule,
                        "open_loop_cost": ol["min_interventions"],
                        "adaptive_full_sensor_cost": af["min_interventions"],
                        "open_loop_control": ol["example_control"],
                    }
                )
        else:
            if af["possible"]:
                open_impossible_adaptive_possible += 1
                if len(open_impossible_examples) < 10:
                    open_impossible_examples.append(
                        {"rule": rule, "adaptive_full_cost": af["min_interventions"]}
                    )
        adaptive_full_costs[af["min_interventions"]] += 1
    return {
        "target_cell": 0,
        "desired": 1,
        "t_deadline": 2,
        "open_loop_possible_cost_distribution": {
            str(k): v for k, v in sorted(open_possible_costs.items())
        },
        "open_loop_impossible_count": 256 - sum(open_possible_costs.values()),
        "adaptive_full_sensor_cost_distribution": {
            str(k): v
            for k, v in sorted(
                adaptive_full_costs.items(), key=lambda kv: (kv[0] is None, kv[0])
            )
            if v
        },
        "open_impossible_but_adaptive_full_possible": (
            open_impossible_adaptive_possible
        ),
        "adaptive_better_when_both_possible": adaptive_better_when_both,
        "open_impossible_examples": open_impossible_examples,
    }


def nonlinear_selected_witnesses() -> dict:
    out = {}

    # Rule 29: active probing with 1 sensor + 1 intervention vs 3 passive sensors.
    rule = 29
    n = 3
    t = 2
    ps = passive_sensor_search(rule, n, t)
    ol = min_interventions_identify_open_loop(rule, n, t, 1)
    ft = transition_table(rule, n)
    seq = tuple(ol["example_control"])
    signatures = {}
    for x in range(1 << n):
        signatures[str(x)] = {
            "passive_cell0": list(passive_trace(rule, n, t, 1, x, ft)),
            "active_cell0_control_1_0": list(
                controlled_trace(rule, n, t, seq, 1, x, ft)
            ),
        }
    out["rule29_active_identification"] = {
        "rule": rule,
        "n": n,
        "t_horizon": t,
        "passive_min_sensors": ps["exact_min_sensors"],
        "passive_optimal_sensor_sets": ps["optimal_sensor_sets"],
        "single_sensor_passive_classes": len(
            passive_classes(rule, n, t, 1)["classes"]
        ),
        "active_sensor_mask": 1,
        "active_min_interventions": ol["min_interventions"],
        "active_control_sequence": ol["example_control"],
        "signatures": signatures,
    }

    # Rule 9: open-loop forcing cost 3 vs feedback cost 1 with full sensors.
    rule = 9
    ol = open_loop_force_output(rule, 3, 2, 0, 1)
    af = adaptive_force_output(rule, 3, 2, 0, 1, sensor_mask=7, build_policy=True)
    sim = simulate_adaptive_policy(rule, 3, 2, 0, 1, 7, af["policy"])
    out["rule9_forcing"] = {
        "rule": rule,
        "n": 3,
        "t_deadline": 2,
        "target_cell": 0,
        "desired": 1,
        "open_loop": ol,
        "adaptive_full_sensor": {
            "possible": af["possible"],
            "min_interventions": af["min_interventions"],
            "policy": af["policy"],
            "simulation": sim,
        },
        "adaptive_by_sensor_mask": {
            str(sm): adaptive_force_output(rule, 3, 2, 0, 1, sensor_mask=sm)[
                "min_interventions"
            ]
            for sm in range(8)
        },
    }

    # Rule 30: open-loop impossible, feedback with 2 sensors costs 1.
    rule = 30
    ol = open_loop_force_output(rule, 3, 2, 0, 1)
    af = adaptive_force_output(rule, 3, 2, 0, 1, sensor_mask=3, build_policy=True)
    sim = simulate_adaptive_policy(rule, 3, 2, 0, 1, 3, af["policy"])
    out["rule30_forcing"] = {
        "rule": rule,
        "n": 3,
        "t_deadline": 2,
        "target_cell": 0,
        "desired": 1,
        "open_loop_possible": ol["possible"],
        "adaptive_sensor_mask": 3,
        "adaptive_possible": af["possible"],
        "adaptive_min_interventions": af["min_interventions"],
        "policy": af["policy"],
        "simulation": sim,
        "adaptive_by_sensor_mask": {
            str(sm): (
                adaptive_force_output(rule, 3, 2, 0, 1, sensor_mask=sm)[
                    "min_interventions"
                ]
            )
            for sm in range(8)
        },
    }
    return out


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--json", type=str, default=None)
    parser.add_argument(
        "--strict-n5",
        action="store_true",
        help="also run exhaustive n=5 strict-first-pick triple scan (~16s)",
    )
    args = parser.parse_args()

    summary = {
        "conventions": {
            "field": "GF(2) for all linear algebra; exact integer/finite enumeration",
            "linear_model": "x_{t+1} = A x_t + B u_t; rows of A are e_i^T A",
            "observability_rows": "C A^j for j = 0..T inclusive",
            "reachability_columns": "A^j B for j = 0..T inclusive",
            "grouped_cost": "one location trace charged once (cost 1)",
            "individual_cost": "one (location, time) observation charged once (cost 1)",
            "nonlinear_model": "x_{t+1} = F(x_t) XOR u_t; cost = total popcount(u_t)",
            "nonlinear_observation": "sensor cells observed at times 0..T inclusive",
        },
    }
    summary["calibration_scaled"] = calibration_scaled_checks()
    summary["linear_ca"] = linear_ca_table()
    summary["linear_reachability"] = linear_reachability_table()
    summary["linear_force"] = linear_force_table()
    summary["linear_witnesses"] = linear_witnesses()
    summary["sensor_library_dependence"] = sensor_library_dependence_demo()
    summary["subspace_minimality"] = [
        exhaustive_three_location_analysis(3),
        exhaustive_three_location_analysis(4),
    ]
    if args.strict_n5:
        summary["subspace_minimality_strict_n5"] = strict_first_pick_analysis(5)
    summary["random_linear_scan"] = random_linear_greedy_scan()
    summary["nonlinear_cut_profile_scan"] = nonlinear_cut_profile_scan()
    summary["nonlinear_passive_scan_n4"] = nonlinear_passive_scan_n4()
    summary["nonlinear_rule_scan_n3"] = nonlinear_rule_scan_n3()
    summary["nonlinear_forcing_scan_n3"] = nonlinear_forcing_scan_n3()
    summary["nonlinear_selected_witnesses"] = nonlinear_selected_witnesses()

    # Concise stdout summary; full JSON via --json.
    print("=== Calibration scaled ===")
    for row in summary["calibration_scaled"]:
        print(
            f"rule {row['rule']:3d} t={row['t']} N={row['n']} "
            f"log2rank={row['cut_log2_ranks']} flat={row['flat_certified']} "
            f"g={row['g']} e={row['e']}"
        )
    print("=== Linear CA N=3..6 ===")
    for row in summary["linear_ca"]:
        if row["n"] == 3:
            print(
                f"rule {row['rule']:3d} n={row['n']} obsdim={row['observable_dim']} "
                f"indiv={row['individual_min_observations']} "
                f"exact={row['exact_grouped_cost']} greedy={row['greedy_grouped_cost']} "
                f"trace_dims={row['trace_dims']} g={row['g']} "
                f"cut={row['cut_log2_ranks']}"
            )
    print("=== Linear reachability/actuator N=3..6 ===")
    for row in summary["linear_reachability"]:
        if row["n"] == 3:
            print(
                f"rule {row['rule']:3d} n={row['n']} reachdim={row['reachable_dim']} "
                f"indiv={row['individual_min_control_columns']} "
                f"exact={row['exact_grouped_actuators']} "
                f"greedy={row['greedy_grouped_actuators']} "
                f"trace_dims={row['trace_dims']}"
            )
    print("=== Linear open-loop forcing T=2 target cell0=1 ===")
    for row in summary["linear_force"]:
        print(
            f"rule {row['rule']:3d} desired0={row['desired_0']} "
            f"desired1={row['desired_1']}"
        )
    print("=== Linear witnesses ===")
    print(json.dumps(jsonable(summary["linear_witnesses"]), indent=2))
    print("=== Sensor-library dependence (same A, 3 sensors, full obs dim 4) ===")
    print(json.dumps(jsonable(summary["sensor_library_dependence"]), indent=2))
    print("=== Subspace minimality ===")
    for row in summary["subspace_minimality"]:
        print(
            f"n={row['n']} subspaces={row['num_subspaces']} "
            f"triples={row['ordered_triples']} failures={row['greedy_failures']} "
            f"strict_first={row['strict_first_pick_failures']}"
        )
    if "subspace_minimality_strict_n5" in summary:
        print("=== Strict first-pick n=5 scan ===")
        print(json.dumps(jsonable(summary["subspace_minimality_strict_n5"]), indent=2))
    print("=== Random linear greedy scan ===")
    print(json.dumps(jsonable(summary["random_linear_scan"]), indent=2))
    print("=== Nonlinear cut profile scan ===")
    print(
        json.dumps(
            jsonable(summary["nonlinear_cut_profile_scan"]), indent=2
        )
    )
    print("=== Nonlinear passive scan N=4 T=2 ===")
    print(json.dumps(jsonable(summary["nonlinear_passive_scan_n4"]), indent=2))
    print("=== Nonlinear Rule scan N=3 T=2 ===")
    print(json.dumps(jsonable(summary["nonlinear_rule_scan_n3"]), indent=2))
    print("=== Nonlinear forcing scan N=3 T=2 ===")
    print(json.dumps(jsonable(summary["nonlinear_forcing_scan_n3"]), indent=2))
    print("=== Nonlinear selected witnesses ===")
    print(json.dumps(jsonable(summary["nonlinear_selected_witnesses"]), indent=2))

    if args.json:
        path = Path(args.json)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(jsonable(summary), indent=2) + "\n")


if __name__ == "__main__":
    main()
