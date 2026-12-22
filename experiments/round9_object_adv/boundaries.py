"""Independent exact natural subsystem boundary scan for small open ECA lines.

Fresh implementation for adversarial replication.  The declared model is the
target lane's: open-line zero-padded ``N`` cells, all ``2**N`` initial rows,
horizon ``h``; contiguous partition given by a cut set
``cuts subset {0..N-2}``; each block's layered boundary transducer has state =
block bits, state-only readout = block edge pair, input ports = unpinned
adjacent neighbor cells, partial domain transitions from actual microscopic
trajectories; backward residual minimization in the phase-indexed layered
class; declared combined objective
``sum_blocks state_bits + 2 * n_internal_cuts`` (global phase clock reported
separately).
"""
from __future__ import annotations

from typing import Any, Dict, List, Sequence, Tuple

from . import frames as fr
from . import mealy as ml


def open_line_rows_by_time(rule: int, N: int, horizon: int) -> List[List[int]]:
    steps = [fr.open_line_step(rule, N, r) for r in range(1 << N)]
    by_t = [list(range(1 << N))]
    for _ in range(1, horizon):
        by_t.append([steps[r] for r in by_t[-1]])
    return by_t


def block_input_ports(N: int, block: Tuple[int, int]) -> Tuple[str, ...]:
    a, b = block
    ports: List[str] = []
    if a > 0:
        ports.append("left")
    if b < N - 1:
        ports.append("right")
    return tuple(ports)


def block_layers(
    rule: int,
    N: int,
    block: Tuple[int, int],
    rows_by_t: Sequence[Sequence[int]],
    horizon: int,
) -> List[Dict[str, Any]]:
    a, b = block
    width = b - a + 1
    left_free = a > 0
    right_free = b < N - 1
    input_bits = int(left_free) + int(right_free)
    out_bits = 1 if width == 1 else 2
    mask = (1 << width) - 1
    layers: List[Dict[str, Any]] = []
    for t in range(horizon):
        states = set()
        out: Dict[int, int] = {}
        for row in rows_by_t[t]:
            st = (row >> a) & mask
            if width == 1:
                o = st & 1
            else:
                o = (st & 1) | (((st >> (width - 1)) & 1) << 1)
            if st in out and out[st] != o:
                raise ValueError("block output not a function of block state")
            out[st] = o
            states.add(st)
        layers.append(
            {
                "states": sorted(states),
                "out": out,
                "trans": {},
                "input_bits": input_bits,
                "output_bits": out_bits,
            }
        )
    for t in range(horizon - 1):
        trans: Dict[int, Dict[int, int]] = {}
        for row, row2 in zip(rows_by_t[t], rows_by_t[t + 1]):
            st = (row >> a) & mask
            st2 = (row2 >> a) & mask
            u = 0
            idx = 0
            if left_free:
                u |= ((row >> (a - 1)) & 1) << idx
                idx += 1
            if right_free:
                u |= ((row >> (b + 1)) & 1) << idx
                idx += 1
            d = trans.setdefault(st, {})
            if u in d and d[u] != st2:
                raise ValueError("non-deterministic induced block transition")
            d[u] = st2
        layers[t]["trans"] = trans
    return layers


def block_cost(
    rule: int,
    N: int,
    block: Tuple[int, int],
    rows_by_t: Sequence[Sequence[int]],
    horizon: int,
) -> Dict[str, Any]:
    layers = block_layers(rule, N, block, rows_by_t, horizon)
    cost = ml.layered_cost(layers, clock_bits=0)
    width = block[1] - block[0] + 1
    return {
        "block": list(block),
        "width": width,
        "input_ports": list(block_input_ports(N, block)),
        "output_ports": list(fr.output_ports_for_width(width)),
        "q_by_layer": cost["q_by_layer"],
        "q_max": cost["q_max"],
        "state_bits": cost["state_bits"],
        "input_bits": len(block_input_ports(N, block)),
        "output_bits": 1 if width == 1 else 2,
        "transition_entries": cost["transition_entries"],
        "program_bits": cost["program_bits"],
    }


def all_contiguous_partitions(N: int) -> List[Tuple[int, ...]]:
    parts = []
    for mask in range(1 << (N - 1)):
        parts.append(tuple(c for c in range(N - 1) if (mask >> c) & 1))
    return parts


def blocks_from_cuts(N: int, cuts: Sequence[int]) -> List[Tuple[int, int]]:
    blocks: List[Tuple[int, int]] = []
    start = 0
    for c in sorted(cuts):
        blocks.append((start, c))
        start = c + 1
    blocks.append((start, N - 1))
    return blocks


class BoundaryScan:
    def __init__(self, rule: int, N: int, horizon: int) -> None:
        self.rule = rule
        self.N = N
        self.horizon = horizon
        self.rows_by_t = open_line_rows_by_time(rule, N, horizon)
        self.interval_cache: Dict[Tuple[int, int], Dict[str, Any]] = {}
        for a in range(N):
            for b in range(a, N):
                self.interval_cache[(a, b)] = block_cost(
                    rule, N, (a, b), self.rows_by_t, horizon
                )
        self.global_clock_bits = ml.ceil_log2(horizon) if horizon > 1 else 0

    def partition_profile(self, cuts: Sequence[int]) -> Dict[str, Any]:
        cuts = tuple(sorted(cuts))
        blocks = blocks_from_cuts(self.N, cuts)
        block_costs = [self.interval_cache[b] for b in blocks]
        sum_state_bits = sum(b["state_bits"] for b in block_costs)
        n_cuts = len(cuts)
        interface_bits = 2 * n_cuts
        return {
            "cuts": list(cuts),
            "blocks": [list(b) for b in blocks],
            "n_blocks": len(blocks),
            "n_cuts": n_cuts,
            "sum_block_state_bits": sum_state_bits,
            "interface_bits": interface_bits,
            "combined_state_interface_bits": sum_state_bits + interface_bits,
            "sum_transition_entries": sum(b["transition_entries"] for b in block_costs),
            "sum_program_bits": sum(b["program_bits"] for b in block_costs),
            "global_clock_bits": self.global_clock_bits,
            "block_costs": block_costs,
        }

    def all_partition_profiles(self) -> List[Dict[str, Any]]:
        return [self.partition_profile(c) for c in all_contiguous_partitions(self.N)]

    def minimize_partition(self) -> Dict[str, Any]:
        profiles = self.all_partition_profiles()
        best = min(p["combined_state_interface_bits"] for p in profiles)
        minimizers = [p for p in profiles if p["combined_state_interface_bits"] == best]
        single = next(p for p in profiles if p["n_cuts"] == 0)
        finest = next(p for p in profiles if p["n_cuts"] == self.N - 1)
        return {
            "global_min_combined": best,
            "minimizers": minimizers,
            "single_block_combined": single["combined_state_interface_bits"],
            "finest_combined": finest["combined_state_interface_bits"],
            "nontrivial_strict_improvement": bool(
                best < single["combined_state_interface_bits"]
            ),
            "single_block_is_optimal": bool(
                single["combined_state_interface_bits"] == best
            ),
        }

    def minimize_boundary(self) -> Dict[str, Any]:
        profiles = self.all_partition_profiles()
        nonempty = [p for p in profiles if p["n_cuts"] >= 1]
        single_cut = [p for p in nonempty if p["n_cuts"] == 1]
        single_block = next(p for p in profiles if p["n_cuts"] == 0)
        baseline = single_block["combined_state_interface_bits"]
        best_nonempty = min(p["combined_state_interface_bits"] for p in nonempty)
        best_single = min(p["combined_state_interface_bits"] for p in single_cut)
        min_nontrivial_sum_sb = min(p["sum_block_state_bits"] for p in nonempty)
        return {
            "no_boundary_baseline_combined": baseline,
            "no_boundary_state_bits": single_block["sum_block_state_bits"],
            "min_nontrivial_sum_block_state_bits": min_nontrivial_sum_sb,
            "nontrivial_sum_state_bits_ge_no_boundary": bool(
                min_nontrivial_sum_sb >= single_block["sum_block_state_bits"]
            ),
            "best_single_cut_combined": best_single,
            "best_single_cut_cuts": [
                p["cuts"]
                for p in single_cut
                if p["combined_state_interface_bits"] == best_single
            ],
            "best_nonempty_boundary_combined": best_nonempty,
            "best_nonempty_boundary_cuts": [
                p["cuts"]
                for p in nonempty
                if p["combined_state_interface_bits"] == best_nonempty
            ],
            "nontrivial_beats_no_boundary": bool(best_nonempty < baseline),
            "multi_cut_beats_best_single_cut": bool(best_nonempty < best_single),
        }

    def _stabilize(self, init_cuts: Sequence[int], allow_empty: bool) -> Dict[str, Any]:
        cur = tuple(sorted(init_cuts))
        path = [
            {
                "cuts": list(cur),
                "combined": self.partition_profile(cur)["combined_state_interface_bits"],
            }
        ]
        while True:
            cur_cost = self.partition_profile(cur)["combined_state_interface_bits"]
            best_nb = None
            best_cost = cur_cost
            for c in range(self.N - 1):
                nb = tuple(sorted(set(cur) ^ {c}))
                if not allow_empty and not nb:
                    continue
                cost = self.partition_profile(nb)["combined_state_interface_bits"]
                if cost < best_cost:
                    best_cost = cost
                    best_nb = nb
                elif (
                    cost == best_cost
                    and cost < cur_cost
                    and best_nb is not None
                    and nb < best_nb
                ):
                    best_nb = nb
            if best_nb is None:
                break
            cur = best_nb
            path.append(
                {
                    "cuts": list(cur),
                    "combined": self.partition_profile(cur)["combined_state_interface_bits"],
                }
            )
        return {"init_cuts": list(init_cuts), "fixed_point": list(cur), "path": path}

    def stabilize(self, init_cuts: Sequence[int]) -> Dict[str, Any]:
        return self._stabilize(init_cuts, allow_empty=True)

    def stabilize_boundary(self, init_cuts: Sequence[int]) -> Dict[str, Any]:
        return self._stabilize(init_cuts, allow_empty=False)


def rule_boundary_report(rule: int, N: int, horizon: int) -> Dict[str, Any]:
    scan = BoundaryScan(rule, N, horizon)
    mini = scan.minimize_partition()
    bnd = scan.minimize_boundary()
    coarsest = scan.stabilize(())
    finest = scan.stabilize(tuple(range(N - 1)))
    best_single = bnd["best_single_cut_cuts"][0]
    bfix_single = scan.stabilize_boundary(best_single)
    bfix_finest = scan.stabilize_boundary(tuple(range(N - 1)))
    return {
        "rule": rule,
        "N": N,
        "horizon": horizon,
        "global_min_combined": mini["global_min_combined"],
        "n_minimizers": len(mini["minimizers"]),
        "minimizer_cuts": [m["cuts"] for m in mini["minimizers"]],
        "single_block_combined": mini["single_block_combined"],
        "finest_combined": mini["finest_combined"],
        "nontrivial_strict_improvement": mini["nontrivial_strict_improvement"],
        "single_block_is_optimal": mini["single_block_is_optimal"],
        "boundary_search": bnd,
        "stabilize_from_coarsest": coarsest,
        "stabilize_from_finest": finest,
        "coarsest_and_finest_fixed_points_differ": (
            coarsest["fixed_point"] != finest["fixed_point"]
        ),
        "coarsest_fixed_point_optimal": (
            scan.partition_profile(coarsest["fixed_point"])["combined_state_interface_bits"]
            == mini["global_min_combined"]
        ),
        "finest_fixed_point_optimal": (
            scan.partition_profile(finest["fixed_point"])["combined_state_interface_bits"]
            == mini["global_min_combined"]
        ),
        "boundary_stabilize_from_best_single_cut": bfix_single,
        "boundary_stabilize_from_finest": bfix_finest,
        "boundary_fixed_points_differ": (
            bfix_single["fixed_point"] != bfix_finest["fixed_point"]
        ),
        "boundary_best_single_fixed_point_optimal": (
            scan.partition_profile(bfix_single["fixed_point"])[
                "combined_state_interface_bits"
            ]
            == bnd["best_nonempty_boundary_combined"]
        ),
        "boundary_finest_fixed_point_optimal": (
            scan.partition_profile(bfix_finest["fixed_point"])[
                "combined_state_interface_bits"
            ]
            == bnd["best_nonempty_boundary_combined"]
        ),
    }


def all_rules_boundary_scan(
    N: int = 5,
    horizon: int = 3,
    sample_rules: Sequence[int] = (0, 90, 110, 184, 204, 255),
) -> Dict[str, Any]:
    rows = []
    full_reports = []
    sensitivity = {
        "profiles_checked": 0,
        "nontrivial_profiles_checked": 0,
        "nontrivial_beats_single_on_sum_transition_entries": 0,
        "nontrivial_beats_single_on_sum_program_bits": 0,
        "nontrivial_beats_single_on_sum_state_bits": 0,
        "min_sum_state_bits_minus_single": None,
        "p5_hypothesis_violations": 0,
        "rules_with_program_bits_split_preference": [],
        "first_program_bits_split_witness": None,
        "first_program_bits_split_witness_rule184": None,
    }
    for rule in range(256):
        rep = rule_boundary_report(rule, N, horizon)
        full_reports.append(rep)
        scan = BoundaryScan(rule, N, horizon)
        profiles = scan.all_partition_profiles()
        single = next(p for p in profiles if p["n_cuts"] == 0)
        sensitivity["profiles_checked"] += len(profiles)
        for p in profiles:
            if p["n_cuts"] == 0:
                continue
            sensitivity["nontrivial_profiles_checked"] += 1
            if p["sum_transition_entries"] < single["sum_transition_entries"]:
                sensitivity["nontrivial_beats_single_on_sum_transition_entries"] += 1
            if p["sum_program_bits"] < single["sum_program_bits"]:
                sensitivity["nontrivial_beats_single_on_sum_program_bits"] += 1
                if rule not in sensitivity["rules_with_program_bits_split_preference"]:
                    sensitivity["rules_with_program_bits_split_preference"].append(rule)
                witness = {
                    "rule": rule,
                    "cuts": p["cuts"],
                    "blocks": p["blocks"],
                    "comparison": "sum_program_bits",
                    "single_block_program_bits": single["sum_program_bits"],
                    "nontrivial_sum_program_bits": p["sum_program_bits"],
                    "single_block_state_bits": single["sum_block_state_bits"],
                    "nontrivial_sum_state_bits": p["sum_block_state_bits"],
                    "single_block_combined": single["combined_state_interface_bits"],
                    "nontrivial_combined": p["combined_state_interface_bits"],
                    "single_block_transition_entries": single["sum_transition_entries"],
                    "nontrivial_sum_transition_entries": p["sum_transition_entries"],
                }
                if sensitivity["first_program_bits_split_witness"] is None:
                    sensitivity["first_program_bits_split_witness"] = witness
                if rule == 184 and sensitivity["first_program_bits_split_witness_rule184"] is None:
                    sensitivity["first_program_bits_split_witness_rule184"] = witness
            diff = p["sum_block_state_bits"] - single["sum_block_state_bits"]
            if diff < 0:
                sensitivity["nontrivial_beats_single_on_sum_state_bits"] += 1
                sensitivity["p5_hypothesis_violations"] += 1
            if sensitivity["min_sum_state_bits_minus_single"] is None or diff < sensitivity[
                "min_sum_state_bits_minus_single"
            ]:
                sensitivity["min_sum_state_bits_minus_single"] = diff
        rows.append(
            {
                "rule": rule,
                "global_min_combined": rep["global_min_combined"],
                "n_minimizers": rep["n_minimizers"],
                "minimizer_cuts": rep["minimizer_cuts"],
                "nontrivial_strict_improvement": rep["nontrivial_strict_improvement"],
                "single_block_is_optimal": rep["single_block_is_optimal"],
                "coarsest_fixed_point": rep["stabilize_from_coarsest"]["fixed_point"],
                "finest_fixed_point": rep["stabilize_from_finest"]["fixed_point"],
                "coarsest_and_finest_fixed_points_differ": rep[
                    "coarsest_and_finest_fixed_points_differ"
                ],
                "coarsest_fixed_point_optimal": rep["coarsest_fixed_point_optimal"],
                "finest_fixed_point_optimal": rep["finest_fixed_point_optimal"],
                "best_single_cut_cuts": rep["boundary_search"]["best_single_cut_cuts"],
                "best_single_cut_combined": rep["boundary_search"][
                    "best_single_cut_combined"
                ],
                "best_nonempty_boundary_cuts": rep["boundary_search"][
                    "best_nonempty_boundary_cuts"
                ],
                "best_nonempty_boundary_combined": rep["boundary_search"][
                    "best_nonempty_boundary_combined"
                ],
                "nontrivial_beats_no_boundary": rep["boundary_search"][
                    "nontrivial_beats_no_boundary"
                ],
                "nontrivial_sum_state_bits_ge_no_boundary": rep["boundary_search"][
                    "nontrivial_sum_state_bits_ge_no_boundary"
                ],
                "multi_cut_beats_best_single_cut": rep["boundary_search"][
                    "multi_cut_beats_best_single_cut"
                ],
                "boundary_fixed_point_from_best_single": rep[
                    "boundary_stabilize_from_best_single_cut"
                ]["fixed_point"],
                "boundary_fixed_point_from_finest": rep[
                    "boundary_stabilize_from_finest"
                ]["fixed_point"],
                "boundary_fixed_points_differ": rep["boundary_fixed_points_differ"],
                "boundary_best_single_fixed_point_optimal": rep[
                    "boundary_best_single_fixed_point_optimal"
                ],
                "boundary_finest_fixed_point_optimal": rep[
                    "boundary_finest_fixed_point_optimal"
                ],
            }
        )
    best_single_dist: Dict[str, int] = {}
    for r in rows:
        key = ",".join(str(c) for c in r["best_single_cut_cuts"][0])
        best_single_dist[key] = best_single_dist.get(key, 0) + 1
    return {
        "N": N,
        "horizon": horizon,
        "clock_bits_global": ml.ceil_log2(horizon) if horizon > 1 else 0,
        "rules_scanned": len(rows),
        "rules_nontrivial_strict_improvement": sum(
            1 for r in rows if r["nontrivial_strict_improvement"]
        ),
        "rules_single_block_optimal": sum(1 for r in rows if r["single_block_is_optimal"]),
        "rules_nontrivial_beats_no_boundary": sum(
            1 for r in rows if r["nontrivial_beats_no_boundary"]
        ),
        "rules_nontrivial_sum_state_bits_below_no_boundary": sum(
            1 for r in rows if not r["nontrivial_sum_state_bits_ge_no_boundary"]
        ),
        "rules_multi_cut_beats_best_single_cut": sum(
            1 for r in rows if r["multi_cut_beats_best_single_cut"]
        ),
        "best_single_cut_position_distribution": dict(sorted(best_single_dist.items())),
        "rules_coarsest_finest_fixed_points_differ": sum(
            1 for r in rows if r["coarsest_and_finest_fixed_points_differ"]
        ),
        "rules_coarsest_fixed_point_not_global": sum(
            1 for r in rows if not r["coarsest_fixed_point_optimal"]
        ),
        "rules_finest_fixed_point_not_global": sum(
            1 for r in rows if not r["finest_fixed_point_optimal"]
        ),
        "rules_boundary_fixed_points_differ": sum(
            1 for r in rows if r["boundary_fixed_points_differ"]
        ),
        "rules_boundary_best_single_fixed_point_not_global": sum(
            1 for r in rows if not r["boundary_best_single_fixed_point_optimal"]
        ),
        "rules_boundary_finest_fixed_point_not_global": sum(
            1 for r in rows if not r["boundary_finest_fixed_point_optimal"]
        ),
        "rules_cut3_only": [
            r["rule"] for r in rows if r["best_single_cut_cuts"] == [[3]]
        ],
        "rules_boundary_finest_not_global": [
            r["rule"] for r in rows if not r["boundary_finest_fixed_point_optimal"]
        ],
        "rules_boundary_fixed_points_differ_list": [
            r["rule"] for r in rows if r["boundary_fixed_points_differ"]
        ],
        "sensitivity_checks": sensitivity,
        "per_rule_summary": rows,
        "sample_rules": {
            str(r): {
                "rule": full_reports[r]["rule"],
                "global_min_combined": full_reports[r]["global_min_combined"],
                "single_block_combined": full_reports[r]["single_block_combined"],
                "minimizer_cuts": full_reports[r]["minimizer_cuts"],
                "best_single_cut_combined": full_reports[r]["boundary_search"][
                    "best_single_cut_combined"
                ],
                "best_single_cut_cuts": full_reports[r]["boundary_search"][
                    "best_single_cut_cuts"
                ],
                "best_nonempty_boundary_combined": full_reports[r]["boundary_search"][
                    "best_nonempty_boundary_combined"
                ],
                "best_nonempty_boundary_cuts": full_reports[r]["boundary_search"][
                    "best_nonempty_boundary_cuts"
                ],
                "no_boundary_state_bits": full_reports[r]["boundary_search"][
                    "no_boundary_state_bits"
                ],
                "min_nontrivial_sum_block_state_bits": full_reports[r][
                    "boundary_search"
                ]["min_nontrivial_sum_block_state_bits"],
                "stabilize_from_coarsest_path": full_reports[r]["stabilize_from_coarsest"][
                    "path"
                ],
                "stabilize_from_finest_path": full_reports[r]["stabilize_from_finest"][
                    "path"
                ],
                "boundary_stabilize_from_best_single_cut": full_reports[r][
                    "boundary_stabilize_from_best_single_cut"
                ],
                "boundary_stabilize_from_finest": full_reports[r][
                    "boundary_stabilize_from_finest"
                ],
            }
            for r in sample_rules
        },
    }
