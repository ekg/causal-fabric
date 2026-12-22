"""Deterministic operational benchmark run for lane 10 (contextual use).

Run from the repository root:
    python3 -m experiments.contextual_use.run_benchmark

Writes ``experiments/contextual_use/results.json`` and a SHA-256 manifest
``experiments/contextual_use/manifest.json``.  All computations are exact
finite enumeration / exact rational rank; no numerical SVD or random
optimization is used.  Seeds select fixed held-out panels only; all tasks
also report exhaustive all-256-rule scans.
"""

from __future__ import annotations

import hashlib
import json
import random
import time
from pathlib import Path
from typing import Dict, List, Optional, Sequence

from . import core

SEED = 20250310
HELD_OUT_RULE_SAMPLE = sorted(random.Random(SEED).sample(range(256), 12))
MPO_SAMPLE_RULES = sorted(random.Random(SEED + 1).sample(range(256), 64))
HOMOGENEOUS_PARTITION_SAMPLE = sorted(random.Random(SEED + 2).sample(range(256), 64))
RING_PANEL_RINGS = 20

ROOT = Path(__file__).resolve().parent
RESULTS_PATH = ROOT / "results.json"
MANIFEST_PATH = ROOT / "manifest.json"


def _json_safe(obj):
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


def _init_states(init_mode: str, w: int) -> List[int]:
    if init_mode == "all":
        return list(range(1 << w))
    if init_mode in ("block_zero_ext_all", "zero"):
        return [0]
    raise ValueError(f"unknown init mode {init_mode}")


def _make_env(rule: int, w: int, h: int, N: int, env_kind: str) -> dict:
    if env_kind == "free":
        return core.free_environment(h)
    if env_kind == "fixed0":
        return core.fixed_boundary_environment(0, h)
    if env_kind == "fixed3":
        return core.fixed_boundary_environment(3, h)
    block_positions = list(range(w))
    if env_kind == "ring":
        return core.ring_environment([rule] * N, block_positions, h, init_q_states=None)
    if env_kind == "ring_ext0":
        return core.ring_environment([rule] * w + [0] * (N - w), block_positions, h, init_q_states=None)
    raise ValueError(f"unknown env kind {env_kind}")


class QuotientCache:
    def __init__(self):
        self.cache: Dict[tuple, dict] = {}
        self.checks = {
            "quotients_built": 0,
            "structure_checks": 0,
            "minimality_pairs_checked": 0,
            "minimality_pairs_distinguished": 0,
            "allowed_rollout_checks": 0,
            "coupled_checks": 0,
            "robust_checks": 0,
            "errors": 0,
        }

    def get(self, rules, w: int, h: int, alphabet, init_states, final: bool) -> dict:
        rules_t = core.normalize_rules(rules, w)
        B_t = tuple(tuple(int(b) for b in bt) for bt in alphabet)
        init_t = tuple(sorted(int(x) for x in init_states))
        key = (rules_t, w, h, B_t, init_t, bool(final))
        if key in self.cache:
            return self.cache[key]
        quot = core.build_quotient(rules_t, w, h, B_t, init_t, final)
        vs = core.verify_quotient_structure(quot)
        vm = core.verify_quotient_minimality(quot)
        vr = core.verify_allowed_rollouts(quot)
        self.checks["quotients_built"] += 1
        self.checks["structure_checks"] += 1
        self.checks["minimality_pairs_checked"] += vm["pairs_checked"]
        self.checks["minimality_pairs_distinguished"] += vm["pairs_distinguished"]
        self.checks["allowed_rollout_checks"] += vr["allowed_rollout_checks"]
        if not (vs["ok"] and vm["ok"] and vr["ok"]):
            self.checks["errors"] += 1
            raise AssertionError(
                f"quotient verification failed for {key}: "
                f"{vs['errors']} {vm['errors']} {vr['errors']}"
            )
        self.cache[key] = quot
        return quot


def _distribution(values: Sequence[int]) -> Dict[str, int]:
    out: Dict[str, int] = {}
    for v in values:
        out[str(v)] = out.get(str(v), 0) + 1
    return dict(sorted(out.items(), key=lambda kv: int(kv[0])))


def _distribution_tuples(values: Sequence[tuple]) -> Dict[str, int]:
    out: Dict[str, int] = {}
    for v in values:
        key = json.dumps(list(v))
        out[key] = out.get(key, 0) + 1
    return dict(sorted(out.items()))


def _region_bits(cost: dict) -> int:
    return cost["persistent_bits"] + cost["transition_bits"] + cost["initialization_table_bits"]


def _baseline_key(rule: int, w: int, h: int, static_catalog: dict,
                  mpo_catalog: dict, include_mpo: bool = True) -> str:
    s = static_catalog[rule]
    parts = [
        s["cut_flattening_ranks"],
        s["cut_log2_ranks"],
        s["cut_flat_flags"],
        s["g"],
    ]
    if include_mpo:
        m = mpo_catalog[(rule, w, h)]
        parts.extend([
            m["max_rank_with_final"],
            m["bit_proxy_with_final"],
            m["max_rank_task_only"],
            m["bit_proxy_task_only"],
        ])
    return json.dumps(parts, sort_keys=True)


def run_task1(static_catalog: dict, mpo_catalog: dict) -> tuple[dict, QuotientCache]:
    cache = QuotientCache()
    configs = [
        (2, 2, 3, "block_zero_ext_all", False, ("fixed0", "ring", "ring_ext0", "free")),
        (2, 2, 3, "block_zero_ext_all", True, ("fixed0", "ring", "ring_ext0", "free")),
        (2, 2, 3, "all", False, ("ring", "free")),
        (2, 2, 3, "all", True, ("ring", "free")),
        (3, 2, 4, "block_zero_ext_all", False, ("fixed0", "ring", "ring_ext0", "free")),
        (3, 2, 4, "block_zero_ext_all", True, ("fixed0", "ring", "ring_ext0", "free")),
        (3, 2, 4, "all", False, ("ring", "free")),
        (3, 2, 4, "all", True, ("ring", "free")),
        (3, 3, 5, "block_zero_ext_all", False, ("fixed0", "ring", "ring_ext0", "free")),
        (3, 3, 5, "block_zero_ext_all", True, ("fixed0", "ring", "ring_ext0", "free")),
        (3, 3, 5, "all", False, ("ring", "free")),
        (3, 3, 5, "all", True, ("ring", "free")),
    ]
    linear_cache: Dict[tuple, Optional[dict]] = {}

    def linear_profile(rule, w, h, B, init_states, final):
        key = (rule, w, h, tuple(tuple(bt) for bt in B), tuple(init_states), bool(final))
        if key not in linear_cache:
            linear_cache[key] = core.linear_observability_profile(
                rule, w, h, B, init_states, final
            )
        return linear_cache[key]

    sweep_records = []
    monotonicity_records = []
    ring_bits_lookup: Dict[tuple, int] = {}
    ring_class_lookup: Dict[tuple, List[int]] = {}
    family_examples = []

    for w, h, N, init_mode, final, requested in configs:
        init_st = _init_states(init_mode, w)
        records_by_env: Dict[str, List[dict]] = {}
        for env_kind in requested:
            env_fixed = _make_env(0, w, h, N, env_kind) if env_kind not in ("ring", "ring_ext0") else None
            records = []
            for rule in range(256):
                env_rule = _make_env(rule, w, h, N, env_kind) if env_fixed is None else env_fixed
                quot_ctx = cache.get(rule, w, h, env_rule["B"], init_st, final)
                cost_ctx = core.cost_quotient(quot_ctx, env_rule)
                if env_rule["kind"] == "ring":
                    vc = core.verify_coupled_ring(quot_ctx, env_rule)
                    vrob = core.verify_robust_consistency(quot_ctx, env_rule)
                    cache.checks["coupled_checks"] += vc["coupled_checks"]
                    cache.checks["robust_checks"] += vrob["checks"]
                    if not (vc["ok"] and vrob["ok"]):
                        cache.checks["errors"] += 1
                        raise AssertionError(
                            f"coupled verification failed r={rule} w={w} h={h} N={N} "
                            f"env={env_kind}: {vc['errors']} {vrob['errors']}"
                        )
                free_env = core.free_environment(h)
                quot_free = cache.get(rule, w, h, free_env["B"], init_st, final)
                cost_free = core.cost_quotient(quot_free, free_env)
                full_cost = core.cost_full_state(w, h, env_rule["B"])
                lin_free = linear_profile(rule, w, h, free_env["B"], init_st, final)
                lin_ctx = linear_profile(rule, w, h, env_rule["B"], init_st, final)
                lin_free_match = None
                lin_ctx_match = None
                if lin_free is not None and lin_ctx is not None:
                    lin_free_match = lin_free["expected_class_counts"] == quot_free["class_counts"]
                    lin_ctx_match = lin_ctx["expected_class_counts"] == quot_ctx["class_counts"]
                    if not (lin_free_match and lin_ctx_match):
                        cache.checks["errors"] += 1
                        raise AssertionError(
                            f"linear/contextual class collapse failed r={rule} w={w} h={h} "
                            f"init={init_mode} final={final} env={env_kind}: "
                            f"free={quot_free['class_counts']} vs {lin_free['expected_class_counts']} "
                            f"ctx={quot_ctx['class_counts']} vs {lin_ctx['expected_class_counts']}"
                        )
                ctx_region = _region_bits(cost_ctx)
                free_region = _region_bits(cost_free)
                rec = {
                    "rule": rule,
                    "ctx_bits": cost_ctx["persistent_bits"],
                    "ctx_class_counts": list(cost_ctx["class_counts"]),
                    "ctx_transition_bits": cost_ctx["transition_bits"],
                    "ctx_init_bits": cost_ctx["initialization_table_bits"],
                    "ctx_region_bits": ctx_region,
                    "ctx_interface_bits": env_rule["interface_table_bits"],
                    "ctx_region_plus_interface_bits": ctx_region + env_rule["interface_table_bits"],
                    "ctx_preproc_cell_evals": cost_ctx["preprocessing_cell_evals"],
                    "ctx_env_preproc_cell_evals": env_rule["env_preprocessing_cell_evals"],
                    "ctx_env_state_bits": env_rule["env_state_bits"],
                    "ctx_B": [list(bt) for bt in env_rule["B"]],
                    "free_bits": cost_free["persistent_bits"],
                    "free_class_counts": list(cost_free["class_counts"]),
                    "free_transition_bits": cost_free["transition_bits"],
                    "free_init_bits": cost_free["initialization_table_bits"],
                    "free_region_bits": free_region,
                    "free_preproc_cell_evals": cost_free["preprocessing_cell_evals"],
                    "full_bits": full_cost["persistent_bits"],
                    "full_on_the_fly_cell_evals_per_step": full_cost["runtime_on_the_fly_cell_evals_per_step"],
                    "linear_free_bits": lin_free["persistent_bits"] if lin_free else None,
                    "linear_ctx_bits": lin_ctx["persistent_bits"] if lin_ctx else None,
                    "linear_free_match": lin_free_match,
                    "linear_ctx_match": lin_ctx_match,
                    "affine": core.affine_form(rule) is not None,
                }
                records.append(rec)
                if env_kind == "ring":
                    key = (rule, w, h, init_mode, final)
                    ring_bits_lookup[key] = cost_ctx["persistent_bits"]
                    ring_class_lookup[key] = list(cost_ctx["class_counts"])
            records_by_env[env_kind] = records

        for env_kind, records in records_by_env.items():
            ctx_bits = [r["ctx_bits"] for r in records]
            free_bits = [r["free_bits"] for r in records]
            ctx_tbits = [r["ctx_transition_bits"] for r in records]
            free_tbits = [r["free_transition_bits"] for r in records]
            ctx_region = [r["ctx_region_bits"] for r in records]
            free_region = [r["free_region_bits"] for r in records]
            ctx_reg_if = [r["ctx_region_plus_interface_bits"] for r in records]
            affine_records = [r for r in records if r["affine"]]
            agg = {
                "n_rules": len(records),
                "persistent_bits_ctx_vs_free": {
                    "ctx_lt_free": sum(1 for a, b in zip(ctx_bits, free_bits) if a < b),
                    "equal": sum(1 for a, b in zip(ctx_bits, free_bits) if a == b),
                    "ctx_gt_free": sum(1 for a, b in zip(ctx_bits, free_bits) if a > b),
                },
                "transition_bits_ctx_vs_free": {
                    "ctx_lt_free": sum(1 for a, b in zip(ctx_tbits, free_tbits) if a < b),
                    "equal": sum(1 for a, b in zip(ctx_tbits, free_tbits) if a == b),
                    "ctx_gt_free": sum(1 for a, b in zip(ctx_tbits, free_tbits) if a > b),
                },
                "region_bits_ctx_vs_free": {
                    "ctx_lt_free": sum(1 for a, b in zip(ctx_region, free_region) if a < b),
                    "equal": sum(1 for a, b in zip(ctx_region, free_region) if a == b),
                    "ctx_gt_free": sum(1 for a, b in zip(ctx_region, free_region) if a > b),
                },
                "region_plus_interface_table_ctx_vs_free_region": {
                    "ctx_lt_free": sum(1 for a, b in zip(ctx_reg_if, free_region) if a < b),
                    "equal": sum(1 for a, b in zip(ctx_reg_if, free_region) if a == b),
                    "ctx_gt_free": sum(1 for a, b in zip(ctx_reg_if, free_region) if a > b),
                },
                "ctx_bits_vs_full_state_bits": {
                    "ctx_lt_full": sum(1 for a in ctx_bits if a < w),
                    "equal": sum(1 for a in ctx_bits if a == w),
                    "ctx_gt_full": sum(1 for a in ctx_bits if a > w),
                },
                "free_bits_vs_full_state_bits": {
                    "free_lt_full": sum(1 for a in free_bits if a < w),
                    "equal": sum(1 for a in free_bits if a == w),
                    "free_gt_full": sum(1 for a in free_bits if a > w),
                },
                "ctx_bits_distribution": _distribution(ctx_bits),
                "free_bits_distribution": _distribution(free_bits),
                "free_class_counts_distribution": _distribution_tuples(
                    [tuple(r["free_class_counts"]) for r in records]
                ),
                "affine": {
                    "n": len(affine_records),
                    "linear_free_matches_free_classes": sum(1 for r in affine_records if r["linear_free_match"]),
                    "linear_ctx_matches_ctx_classes": sum(1 for r in affine_records if r["linear_ctx_match"]),
                    "ctx_bits_equals_linear_ctx": sum(1 for r in affine_records if r["ctx_bits"] == r["linear_ctx_bits"]),
                    "ctx_bits_vs_linear_free": {
                        "lt": sum(1 for r in affine_records if r["linear_ctx_bits"] < r["linear_free_bits"]),
                        "eq": sum(1 for r in affine_records if r["linear_ctx_bits"] == r["linear_free_bits"]),
                        "gt": sum(1 for r in affine_records if r["linear_ctx_bits"] > r["linear_free_bits"]),
                    },
                },
                "preprocessing": {
                    "ctx_block_cell_evals_total": sum(r["ctx_preproc_cell_evals"] for r in records),
                    "free_block_cell_evals_total": sum(r["free_preproc_cell_evals"] for r in records),
                    "ctx_env_cell_evals_total": sum(r["ctx_env_preproc_cell_evals"] for r in records),
                    "ctx_interface_table_bits_total": sum(r["ctx_interface_bits"] for r in records),
                    "ctx_env_state_bits_total": sum(r["ctx_env_state_bits"] for r in records),
                    "ctx_preproc_lt_free": sum(1 for r in records if r["ctx_preproc_cell_evals"] < r["free_preproc_cell_evals"]),
                    "ctx_preproc_eq_free": sum(1 for r in records if r["ctx_preproc_cell_evals"] == r["free_preproc_cell_evals"]),
                    "ctx_preproc_gt_free": sum(1 for r in records if r["ctx_preproc_cell_evals"] > r["free_preproc_cell_evals"]),
                },
                "runtime": {
                    "ctx_table_lookups_per_step": 1,
                    "free_table_lookups_per_step": 1,
                    "full_state_on_the_fly_cell_evals_per_step": w,
                    "ctx_cell_evals_per_step": 0,
                },
            }
            groups: Dict[str, List[dict]] = {}
            for r in records:
                groups.setdefault(_baseline_key(r["rule"], w, h, static_catalog, mpo_catalog, True), []).append(r)
            agg["static_mpo_baseline_groups"] = {
                "distinct_signatures": len(groups),
                "groups_with_multiple_ctx_bits": sum(
                    1 for grp in groups.values() if len({r["ctx_bits"] for r in grp}) > 1
                ),
                "groups_with_multiple_gain_vs_free": sum(
                    1 for grp in groups.values() if len({r["ctx_bits"] - r["free_bits"] for r in grp}) > 1
                ),
                "rules_in_multiple_ctx_bits_groups": sum(
                    len(grp) for grp in groups.values() if len({r["ctx_bits"] for r in grp}) > 1
                ),
                "signature_fields": "cut_flattening_ranks,cut_log2_ranks,cut_flat_flags,g,mpo max ranks/bit proxies",
            }
            cols = [
                "rule", "ctx_bits", "ctx_transition_bits", "ctx_region_bits",
                "ctx_interface_bits", "ctx_preproc_cell_evals", "ctx_env_preproc_cell_evals",
                "free_bits", "free_transition_bits", "free_region_bits",
                "free_preproc_cell_evals", "linear_free_bits", "linear_ctx_bits",
            ]
            rows = [[r[c] for c in cols] for r in records]
            sweep_records.append({
                "w": w, "h": h, "N": N, "init_mode": init_mode,
                "final_interior": final, "env_kind": env_kind,
                "summary": agg,
                "per_rule_columns": cols,
                "per_rule_rows": rows,
            })

        # Monotonicity for every layer-wise nested alphabet pair present.
        env_order = [e for e in ("fixed0", "ring_ext0", "ring", "free") if e in records_by_env]
        comparisons = {}
        for e1 in env_order:
            for e2 in env_order:
                if e1 == e2:
                    continue
                subset_cases = 0
                bit_viol = 0
                class_viol = 0
                for a, b in zip(records_by_env[e1], records_by_env[e2]):
                    B1 = [set(x) for x in a["ctx_B"]]
                    B2 = [set(x) for x in b["ctx_B"]]
                    if all(x <= y for x, y in zip(B1, B2)):
                        subset_cases += 1
                        if a["ctx_bits"] > b["ctx_bits"]:
                            bit_viol += 1
                        ca = a["ctx_class_counts"]
                        cb = b["ctx_class_counts"]
                        if any(x > y for x, y in zip(ca, cb)):
                            class_viol += 1
                if subset_cases:
                    comparisons[f"{e1} subset {e2}"] = {
                        "subset_cases": subset_cases,
                        "persistent_bit_violations": bit_viol,
                        "class_count_violations": class_viol,
                    }
        monotonicity_records.append({
            "w": w, "h": h, "N": N, "init_mode": init_mode,
            "final_interior": final, "comparisons": comparisons,
        })

    # Environment-family detailed comparison on the deterministic held-out sample.
    w, h, N, init_mode, final = 3, 2, 4, "block_zero_ext_all", True
    init_st = _init_states(init_mode, w)
    for rule in HELD_OUT_RULE_SAMPLE:
        item = {
            "rule": rule, "w": w, "h": h, "N": N,
            "init_mode": init_mode, "final_interior": final, "environments": {},
        }
        for env_kind in ("fixed0", "fixed3", "ring", "ring_ext0", "free"):
            env = _make_env(rule, w, h, N, env_kind)
            q = cache.get(rule, w, h, env["B"], init_st, final)
            c = core.cost_quotient(q, env)
            item["environments"][env_kind] = {
                "B": [list(bt) for bt in env["B"]],
                "class_counts": c["class_counts"],
                "persistent_bits": c["persistent_bits"],
                "transition_bits": c["transition_bits"],
                "interface_table_bits": env["interface_table_bits"],
                "preprocessing_cell_evals": c["preprocessing_cell_evals"] + env["env_preprocessing_cell_evals"],
            }
        family_examples.append(item)

    # Correlation-aware exact paired quotient diagnostic on w=2,h=2,N=3.
    pair_diag = {"config": {"w": 2, "h": 2, "N": 3, "init_mode": "block_zero_ext_all"}, "by_final": {}}
    for final in (False, True):
        exact_less = 0
        equal = 0
        exact_greater = 0
        examples = []
        for rule in range(256):
            res = core.exact_pair_quotient_bits([rule] * 3, [0, 1], 2, "block_zero_ext_all", final)
            if not res["ok"]:
                raise AssertionError(f"exact pair quotient failed: {rule} {final} {res}")
            robust_bits = ring_bits_lookup[(rule, 2, 2, "block_zero_ext_all", final)]
            if res["persistent_bits"] < robust_bits:
                exact_less += 1
                if len(examples) < 10:
                    examples.append({
                        "rule": rule,
                        "robust_bits": robust_bits,
                        "exact_pair_bits": res["persistent_bits"],
                        "robust_class_counts": ring_class_lookup[(rule, 2, 2, "block_zero_ext_all", final)],
                        "exact_pair_reachable_state_counts": res["reachable_state_counts"],
                    })
            elif res["persistent_bits"] == robust_bits:
                equal += 1
            else:
                exact_greater += 1
        pair_diag["by_final"][str(final)] = {
            "rules": 256,
            "exact_pair_lt_robust": exact_less,
            "equal": equal,
            "exact_pair_gt_robust": exact_greater,
            "examples": examples,
        }

    return {
        "definition": {
            "model": "exact layer-wise environment-alphabet quotient of R for a deterministic Moore environment E",
            "allowed_replacement": "state quotient of R with layer-specific transitions and free clock; environment state is not hidden inside R'",
            "equivalence": "exact pointwise equality of endpoint output sequence e_0..e_{h-1} and final state x^h when final_interior=True, for all allowed layer input words",
            "output_timing": "e_t = endpoints(x^t) is emitted at step t before transition; terminal layer h has no e output, only x^h if final_interior",
            "cost_units": {
                "persistent_bits": "ceil(log2(max layer class count))",
                "transition_bits": "sum_t(2*classes_t + classes_t*|B_t|*ceil(log2(classes_{t+1})))",
                "interface_table_bits": "environment transition/output tables plus B schedule",
                "regional_storage_bits": "persistent_bits + transition_bits + initialization_table_bits",
                "preprocessing": "state-input transitions and cell rule evaluations counted separately from runtime",
            },
            "free_baseline": "same construction with B_t={0,1,2,3} at every layer",
        },
        "seeded_held_out_rules": HELD_OUT_RULE_SAMPLE,
        "sweeps": sweep_records,
        "environment_monotonicity": monotonicity_records,
        "environment_family_examples_w3_h2_N4_zero_final1": family_examples,
        "exact_pair_quotient_diagnostic": pair_diag,
        "verification": dict(cache.checks),
    }, cache


def run_task2(static_catalog: dict, mpo_catalog: dict) -> dict:
    configs = [(2, 2, 3), (2, 3, 4), (3, 2, 5)]
    sweeps = []
    for w, h, N in configs:
        records = []
        ver_checks = 0
        ver_errors = 0
        for rule in range(256):
            ring_data = core.ring_trajectories([rule] * N, list(range(w)), h)
            free_data = core.free_trajectories(rule, w, h)
            ctx_search = core.sensor_search(ring_data, w, h)
            free_search = core.sensor_search(free_data, w, h)
            for mask in ctx_search["optimal_masks"]:
                v = core.verify_sensor_mask(ring_data, mask, w, h)
                ver_checks += v["trajectories_checked"]
                if not v["ok"]:
                    ver_errors += 1
                    raise AssertionError(f"sensor mask verification failed ctx r={rule} mask={mask}: {v}")
            for mask in free_search["optimal_masks"]:
                v = core.verify_sensor_mask(free_data, mask, w, h)
                ver_checks += v["trajectories_checked"]
                if not v["ok"]:
                    ver_errors += 1
                    raise AssertionError(f"sensor mask verification failed free r={rule} mask={mask}: {v}")
            records.append({
                "rule": rule,
                "ctx_min_sensors": ctx_search["exact_min_sensor_count"],
                "ctx_optimal_masks": ctx_search["optimal_masks"],
                "ctx_greedy_overlap_cost": ctx_search["greedy_overlap_pairs"]["cost"],
                "ctx_greedy_overlap_mask": ctx_search["greedy_overlap_pairs"]["mask"],
                "ctx_greedy_overlap_suboptimal": ctx_search["greedy_overlap_pairs"]["suboptimal"],
                "ctx_greedy_signatures_cost": ctx_search["greedy_signatures"]["cost"],
                "ctx_greedy_signatures_suboptimal": ctx_search["greedy_signatures"]["suboptimal"],
                "free_min_sensors": free_search["exact_min_sensor_count"],
                "free_optimal_masks": free_search["optimal_masks"],
                "free_greedy_overlap_cost": free_search["greedy_overlap_pairs"]["cost"],
                "free_greedy_overlap_mask": free_search["greedy_overlap_pairs"]["mask"],
                "free_greedy_overlap_suboptimal": free_search["greedy_overlap_pairs"]["suboptimal"],
                "free_greedy_signatures_cost": free_search["greedy_signatures"]["cost"],
                "free_greedy_signatures_suboptimal": free_search["greedy_signatures"]["suboptimal"],
                "individual_observation_min_bits": w,
                "full_sensor_count": w,
                "ctx_ring_initial_states": ring_data["initial_ring_states"],
                "ctx_ring_trajectory_entries": ring_data["trajectory_entries"],
                "ctx_ring_cell_rule_evals": ring_data["cell_rule_evals"],
                "free_initial_states": free_data["num_trajectories"],
                "free_trajectory_entries": free_data["trajectory_entries"],
                "free_cell_rule_evals": free_data["cell_rule_evals"],
            })
        ctx_min = [r["ctx_min_sensors"] for r in records]
        free_min = [r["free_min_sensors"] for r in records]
        agg = {
            "n_rules": 256,
            "ctx_min_vs_free_min": {
                "ctx_lt_free": sum(1 for a, b in zip(ctx_min, free_min) if a < b),
                "equal": sum(1 for a, b in zip(ctx_min, free_min) if a == b),
                "ctx_gt_free": sum(1 for a, b in zip(ctx_min, free_min) if a > b),
            },
            "ctx_min_distribution": _distribution(ctx_min),
            "free_min_distribution": _distribution(free_min),
            "greedy": {
                "ctx_overlap_suboptimal": sum(1 for r in records if r["ctx_greedy_overlap_suboptimal"]),
                "ctx_signatures_suboptimal": sum(1 for r in records if r["ctx_greedy_signatures_suboptimal"]),
                "free_overlap_suboptimal": sum(1 for r in records if r["free_greedy_overlap_suboptimal"]),
                "free_signatures_suboptimal": sum(1 for r in records if r["free_greedy_signatures_suboptimal"]),
            },
            "individual_observation_min_bits": w,
            "full_sensor_count": w,
            "preprocessing": {
                "ctx_ring_cell_evals_total": sum(r["ctx_ring_cell_rule_evals"] for r in records),
                "free_cell_evals_total": sum(r["free_cell_rule_evals"] for r in records),
                "ctx_ring_trajectory_entries_total": sum(r["ctx_ring_trajectory_entries"] for r in records),
                "free_trajectory_entries_total": sum(r["free_trajectory_entries"] for r in records),
                "cases_ctx_preproc_lt_free": sum(1 for r in records if r["ctx_ring_cell_rule_evals"] < r["free_cell_rule_evals"]),
                "cases_ctx_preproc_gt_free": sum(1 for r in records if r["ctx_ring_cell_rule_evals"] > r["free_cell_rule_evals"]),
            },
        }
        mpo_available = (w, h) in {(2, 2), (3, 2), (3, 3)}
        groups: Dict[str, List[dict]] = {}
        for r in records:
            groups.setdefault(_baseline_key(r["rule"], w, h, static_catalog, mpo_catalog, mpo_available), []).append(r)
        agg["static_mpo_baseline_groups"] = {
            "mpo_included": mpo_available,
            "distinct_signatures": len(groups),
            "groups_with_multiple_ctx_min": sum(1 for grp in groups.values() if len({r["ctx_min_sensors"] for r in grp}) > 1),
            "groups_with_multiple_gain": sum(1 for grp in groups.values() if len({r["ctx_min_sensors"] - r["free_min_sensors"] for r in grp}) > 1),
            "rules_in_multiple_ctx_min_groups": sum(len(grp) for grp in groups.values() if len({r["ctx_min_sensors"] for r in grp}) > 1),
        }
        cols = [
            "rule", "ctx_min_sensors", "ctx_optimal_masks", "free_min_sensors",
            "free_optimal_masks", "ctx_greedy_overlap_cost", "ctx_greedy_overlap_mask",
            "free_greedy_overlap_cost", "free_greedy_overlap_mask",
            "ctx_ring_cell_rule_evals", "free_cell_rule_evals",
        ]
        rows = [[r[c] for c in cols] for r in records]
        sample = [{c: r[c] for c in cols} for r in (records[i] for i in HELD_OUT_RULE_SAMPLE)]
        gain_examples = [
            {c: r[c] for c in cols}
            for r in records if r["ctx_min_sensors"] < r["free_min_sensors"]
        ][:5]
        greedy_examples = [
            {c: r[c] for c in cols}
            for r in records
            if r["ctx_greedy_overlap_suboptimal"] or r["ctx_greedy_signatures_suboptimal"]
            or r["free_greedy_overlap_suboptimal"] or r["free_greedy_signatures_suboptimal"]
        ][:5]
        sweeps.append({
            "w": w, "h": h, "N": N, "summary": agg,
            "held_out_sample": sample,
            "first_gain_examples": gain_examples,
            "greedy_suboptimal_examples": greedy_examples,
            "per_rule_columns": cols,
            "per_rule_rows": rows,
            "verification": {
                "masks_verified": ver_checks,
                "errors": ver_errors,
                "ring_trajectories_enumerated": sum(r["ctx_ring_initial_states"] for r in records),
            },
        })
    return {
        "definition": {
            "task": "identify the block initial state x^0 from passive traces of selected block-cell sensor locations observed at times 0..h inclusive",
            "sensor_cost_unit": "one location trace charged once over the whole observation window; individual observations are a separate baseline costing w cell-time bits",
            "contextual_correctness": "signature sets for distinct x^0 are disjoint over all 2^N ring trajectories from all initial ring states",
            "uncontextual_correctness": "signature sets for distinct x^0 are disjoint over all open-block trajectories with all 4^h boundary words",
            "preprocessing_unit": "enumerated trajectories and local cell rule evaluations counted separately",
        },
        "seeded_held_out_rules": HELD_OUT_RULE_SAMPLE,
        "sweeps": sweeps,
    }


def _mode_costs(rule: int, w: int, h: int, N: int, init_mode: str, final: bool,
                env_kind: str, cache: QuotientCache) -> dict:
    init_st = _init_states(init_mode, w)
    env = _make_env(rule, w, h, N, env_kind)
    free_env = core.free_environment(h)
    q_ctx = cache.get(rule, w, h, env["B"], init_st, final)
    q_free = cache.get(rule, w, h, free_env["B"], init_st, final)
    c_ctx = core.cost_quotient(q_ctx, env)
    c_free = core.cost_quotient(q_free, free_env)
    env_state = env["env_state_bits"]
    interface = env["interface_table_bits"]
    full_table_bits = sum(
        len(q_ctx["states"][t]) * len(env["B"][t]) * w for t in range(h)
    )
    full_prep_evals = sum(
        len(q_ctx["states"][t]) * len(env["B"][t]) * w for t in range(h)
    )
    ctx_region = _region_bits(c_ctx)
    free_region = _region_bits(c_free)
    modes = {
        "full_on_the_fly": {
            "persistent_bits": w,
            "transition_bits": 0,
            "initialization_table_bits": 0,
            "region_table_bits": 0,
            "interface_table_bits": 0,
            "environment_state_bits": env_state,
            "persistent_memory_bits": env_state + w,
            "region_memory_bits": env_state + w,
            "total_stored_bits_with_interface": env_state + w,
            "preprocessing_cell_evals": 0,
            "runtime_cell_evals_per_step": w,
            "runtime_table_lookups_per_step": 0,
        },
        "full_with_env_table": {
            "persistent_bits": w,
            "transition_bits": full_table_bits,
            "initialization_table_bits": 0,
            "region_table_bits": full_table_bits,
            "interface_table_bits": 0,
            "environment_state_bits": env_state,
            "persistent_memory_bits": env_state + w,
            "region_memory_bits": env_state + w + full_table_bits,
            "total_stored_bits_with_interface": env_state + w + full_table_bits,
            "preprocessing_cell_evals": full_prep_evals,
            "runtime_cell_evals_per_step": 0,
            "runtime_table_lookups_per_step": 1,
        },
        "uncontextual_quotient": {
            "persistent_bits": c_free["persistent_bits"],
            "transition_bits": c_free["transition_bits"],
            "initialization_table_bits": c_free["initialization_table_bits"],
            "region_table_bits": c_free["transition_bits"] + c_free["initialization_table_bits"],
            "interface_table_bits": 0,
            "environment_state_bits": env_state,
            "persistent_memory_bits": env_state + c_free["persistent_bits"],
            "region_memory_bits": env_state + free_region,
            "total_stored_bits_with_interface": env_state + free_region,
            "preprocessing_cell_evals": c_free["preprocessing_cell_evals"],
            "runtime_cell_evals_per_step": 0,
            "runtime_table_lookups_per_step": 1,
        },
        "contextual_quotient": {
            "persistent_bits": c_ctx["persistent_bits"],
            "transition_bits": c_ctx["transition_bits"],
            "initialization_table_bits": c_ctx["initialization_table_bits"],
            "region_table_bits": c_ctx["transition_bits"] + c_ctx["initialization_table_bits"],
            "interface_table_bits": interface,
            "environment_state_bits": env_state,
            "persistent_memory_bits": env_state + c_ctx["persistent_bits"],
            "region_memory_bits": env_state + ctx_region,
            "total_stored_bits_with_interface": env_state + ctx_region + interface,
            "preprocessing_cell_evals": c_ctx["preprocessing_cell_evals"] + env["env_preprocessing_cell_evals"],
            "runtime_cell_evals_per_step": 0,
            "runtime_table_lookups_per_step": 1,
        },
    }
    return {
        "rule": rule,
        "w": w, "h": h, "N": N, "init_mode": init_mode, "final_interior": final,
        "env_kind": env_kind,
        "environment_B": [list(bt) for bt in env["B"]],
        "class_counts_ctx": c_ctx["class_counts"],
        "class_counts_free": c_free["class_counts"],
        "modes": modes,
    }


def _criterion_summary(records: List[dict], criterion: str) -> dict:
    winners_counts: Dict[str, int] = {}
    comparisons = {
        "contextual_vs_uncontextual": {"lt": 0, "eq": 0, "gt": 0},
        "contextual_vs_full_on_the_fly": {"lt": 0, "eq": 0, "gt": 0},
        "contextual_vs_full_with_env_table": {"lt": 0, "eq": 0, "gt": 0},
        "contextual_vs_best_noncontextual": {"lt": 0, "eq": 0, "gt": 0},
    }
    for rec in records:
        vals = {k: m[criterion] for k, m in rec["modes"].items()}
        min_mem = min(vals.values())
        winners = sorted(k for k, v in vals.items() if v == min_mem)
        key = "+".join(winners)
        winners_counts[key] = winners_counts.get(key, 0) + 1
        c = vals["contextual_quotient"]
        nonctx = [
            vals["uncontextual_quotient"],
            vals["full_on_the_fly"],
            vals["full_with_env_table"],
        ]
        pairs = [
            ("contextual_vs_uncontextual", vals["uncontextual_quotient"]),
            ("contextual_vs_full_on_the_fly", vals["full_on_the_fly"]),
            ("contextual_vs_full_with_env_table", vals["full_with_env_table"]),
            ("contextual_vs_best_noncontextual", min(nonctx)),
        ]
        for name, other in pairs:
            if c < other:
                comparisons[name]["lt"] += 1
            elif c == other:
                comparisons[name]["eq"] += 1
            else:
                comparisons[name]["gt"] += 1
    return {
        "winner_counts": dict(sorted(winners_counts.items())),
        "comparisons": comparisons,
    }


def run_task3(cache: QuotientCache) -> dict:
    # --- 3a: retained-state mode choice panel ---
    mode_configs = [
        (3, 2, 4, "block_zero_ext_all", True, "ring"),
        (3, 2, 4, "block_zero_ext_all", False, "ring"),
        (3, 3, 5, "block_zero_ext_all", True, "ring"),
        (2, 2, 3, "all", False, "ring"),
    ]
    mode_sweeps = []
    for w, h, N, init_mode, final, env_kind in mode_configs:
        records = []
        for rule in range(256):
            records.append(_mode_costs(rule, w, h, N, init_mode, final, env_kind, cache))
        criteria = ["persistent_memory_bits", "region_memory_bits", "total_stored_bits_with_interface"]
        criterion_summaries = {c: _criterion_summary(records, c) for c in criteria}
        # Per-mode winner counts across all criteria for clarity.
        agg = {
            "n_rules": 256,
            "criteria": criterion_summaries,
            "preprocessing_cell_evals_totals": {
                mode: sum(r["modes"][mode]["preprocessing_cell_evals"] for r in records)
                for mode in ("full_on_the_fly", "full_with_env_table", "uncontextual_quotient", "contextual_quotient")
            },
            "runtime_per_step": {
                "full_on_the_fly_cell_evals": w,
                "full_with_env_table_cell_evals": 0,
                "uncontextual_quotient_table_lookups": 1,
                "contextual_quotient_table_lookups": 1,
                "quotient_cell_evals": 0,
            },
            "break_even_note": "preprocessing cell evaluations and runtime table lookups/cell evaluations are distinct units; both are reported separately and never added",
        }
        cols = [
            "rule", "ctx_persistent_bits", "free_persistent_bits", "full_persistent_bits",
            "ctx_region_memory_bits", "free_region_memory_bits", "full_region_memory_bits",
            "ctx_total_stored_bits", "free_total_stored_bits", "full_total_stored_bits",
            "ctx_interface_bits", "ctx_preproc_cell_evals", "free_preproc_cell_evals",
        ]
        rows = []
        for r in records:
            m = r["modes"]
            rows.append([
                r["rule"],
                m["contextual_quotient"]["persistent_bits"],
                m["uncontextual_quotient"]["persistent_bits"],
                m["full_on_the_fly"]["persistent_bits"],
                m["contextual_quotient"]["region_memory_bits"],
                m["uncontextual_quotient"]["region_memory_bits"],
                m["full_on_the_fly"]["region_memory_bits"],
                m["contextual_quotient"]["total_stored_bits_with_interface"],
                m["uncontextual_quotient"]["total_stored_bits_with_interface"],
                m["full_on_the_fly"]["total_stored_bits_with_interface"],
                m["contextual_quotient"]["interface_table_bits"],
                m["contextual_quotient"]["preprocessing_cell_evals"],
                m["uncontextual_quotient"]["preprocessing_cell_evals"],
            ])
        sample = []
        for rule in HELD_OUT_RULE_SAMPLE:
            rec = records[rule]
            sample.append({
                "rule": rule,
                "modes": {
                    mode: {
                        "persistent_memory_bits": m["persistent_memory_bits"],
                        "region_memory_bits": m["region_memory_bits"],
                        "total_stored_bits_with_interface": m["total_stored_bits_with_interface"],
                        "interface_table_bits": m["interface_table_bits"],
                        "preprocessing_cell_evals": m["preprocessing_cell_evals"],
                        "runtime_cell_evals_per_step": m["runtime_cell_evals_per_step"],
                        "runtime_table_lookups_per_step": m["runtime_table_lookups_per_step"],
                    }
                    for mode, m in rec["modes"].items()
                },
                "ctx_class_counts": rec["class_counts_ctx"],
                "free_class_counts": rec["class_counts_free"],
            })
        mode_sweeps.append({
            "w": w, "h": h, "N": N, "init_mode": init_mode,
            "final_interior": final, "env_kind": env_kind,
            "summary": agg,
            "per_rule_columns": cols,
            "per_rule_rows": rows,
            "held_out_sample": sample,
        })

    # --- 3b: heterogeneous ring placement / partition-boundary choice ---
    def make_rings(seed: int, constant_prob: float, n_rings: int):
        rng = random.Random(seed)
        rings = []
        for _ in range(n_rings):
            cr = []
            for _ in range(5):
                if rng.random() < constant_prob:
                    cr.append(rng.choice([0, 255]))
                else:
                    cr.append(rng.randrange(256))
            rings.append(cr)
        return rings

    placement_panels = {
        "uniform_seed": make_rings(SEED + 10, 0.0, RING_PANEL_RINGS),
        "constant_mixed_seed": make_rings(SEED + 11, 0.4, RING_PANEL_RINGS),
    }
    placement_out = {}
    for panel_name, rings in placement_panels.items():
        cases = []
        verify_checks = 0
        verify_errors = 0
        for ring_index, cr in enumerate(rings):
            N = len(cr)
            w, h = 2, 2
            for init_mode in ("block_zero_ext_all", "all"):
                for final in (False, True):
                    init_st = _init_states(init_mode, w)
                    candidates = []
                    for pos in range(N):
                        block_positions = [(pos + i) % N for i in range(w)]
                        block_rules = [cr[p] for p in block_positions]
                        env = core.ring_environment(cr, block_positions, h, init_q_states=None)
                        q_ctx = cache.get(block_rules, w, h, env["B"], init_st, final)
                        free_env = core.free_environment(h)
                        q_free = cache.get(block_rules, w, h, free_env["B"], init_st, final)
                        c_ctx = core.cost_quotient(q_ctx, env)
                        c_free = core.cost_quotient(q_free, free_env)
                        vc = core.verify_coupled_ring(q_ctx, env)
                        verify_checks += vc["coupled_checks"]
                        if not vc["ok"]:
                            verify_errors += 1
                            raise AssertionError(f"placement coupled verification failed {panel_name} {ring_index} {pos}: {vc}")
                        mpo = core.mpo_bond_profile(block_rules, w, h)
                        m = env["env_state_bits"]
                        ctx_region_block = _region_bits(c_ctx)
                        free_region_block = _region_bits(c_free)
                        candidates.append({
                            "pos": pos,
                            "block_positions": block_positions,
                            "block_rules": block_rules,
                            "env_B": [list(bt) for bt in env["B"]],
                            "env_state_bits": m,
                            "env_interface_table_bits": env["interface_table_bits"],
                            "ctx_block_persistent_bits": c_ctx["persistent_bits"],
                            "ctx_block_region_bits": ctx_region_block,
                            "ctx_persistent_memory_bits": m + c_ctx["persistent_bits"],
                            "ctx_region_memory_bits": m + ctx_region_block,
                            "ctx_total_stored_bits_with_interface": m + ctx_region_block + env["interface_table_bits"],
                            "free_block_persistent_bits": c_free["persistent_bits"],
                            "free_block_region_bits": free_region_block,
                            "free_persistent_memory_bits": m + c_free["persistent_bits"],
                            "free_region_memory_bits": m + free_region_block,
                            "free_total_stored_bits_with_interface": m + free_region_block,
                            "full_on_the_fly_persistent_memory_bits": N,
                            "full_on_the_fly_region_memory_bits": N,
                            "full_on_the_fly_total_stored_bits_with_interface": N,
                            "mpo_bit_proxy_with_final": mpo["bit_proxy_with_final"],
                            "mpo_bit_proxy_task_only": mpo["bit_proxy_task_only"],
                            "ctx_preproc_cell_evals": c_ctx["preprocessing_cell_evals"] + env["env_preprocessing_cell_evals"],
                            "free_preproc_cell_evals": c_free["preprocessing_cell_evals"],
                        })
                    criteria = {
                        "persistent_memory": ("ctx_persistent_memory_bits", "free_persistent_memory_bits"),
                        "region_memory": ("ctx_region_memory_bits", "free_region_memory_bits"),
                        "total_stored_with_interface": ("ctx_total_stored_bits_with_interface", "free_total_stored_bits_with_interface"),
                    }
                    case = {
                        "ring_index": ring_index,
                        "cell_rules": list(cr),
                        "init_mode": init_mode,
                        "final_interior": final,
                        "candidates": candidates,
                    }
                    for cname, (ctx_field, free_field) in criteria.items():
                        ctx_vals = [c[ctx_field] for c in candidates]
                        free_vals = [c[free_field] for c in candidates]
                        min_ctx = min(ctx_vals)
                        min_free = min(free_vals)
                        ctx_arg = [c["pos"] for c in candidates if c[ctx_field] == min_ctx]
                        free_arg = [c["pos"] for c in candidates if c[free_field] == min_free]
                        free_c_costs = [candidates[p][ctx_field] for p in free_arg]
                        case[cname] = {
                            "ctx_argmins": ctx_arg,
                            "free_argmins": free_arg,
                            "ctx_min": min_ctx,
                            "free_min": min_free,
                            "ctx_span_gt0": max(ctx_vals) > min_ctx,
                            "free_span_gt0": max(free_vals) > min_free,
                            "ctx_breaks_free_tie": max(ctx_vals) > min_ctx and max(free_vals) == min_free,
                            "argmin_disjoint": not (set(ctx_arg) & set(free_arg)),
                            "ctx_min_lt_free_min": min_ctx < min_free,
                            # regret if the free criterion picks a tied free argmin:
                            "free_choice_regret_best": min(free_c_costs) - min_ctx,
                            "free_choice_regret_worst": max(free_c_costs) - min_ctx,
                        }
                    cases.append(case)
        panel_summary = {"n_cases": len(cases), "n_rings": len(rings)}
        for cname in ("persistent_memory", "region_memory", "total_stored_with_interface"):
            cs = [c[cname] for c in cases]
            panel_summary[cname] = {
                "argmin_disjoint": sum(1 for x in cs if x["argmin_disjoint"]),
                "ctx_min_lt_free_min": sum(1 for x in cs if x["ctx_min_lt_free_min"]),
                "ctx_breaks_free_tie": sum(1 for x in cs if x["ctx_breaks_free_tie"]),
                "ctx_span_gt0": sum(1 for x in cs if x["ctx_span_gt0"]),
                "free_span_gt0": sum(1 for x in cs if x["free_span_gt0"]),
                "free_choice_regret_best": {
                    "positive": sum(1 for x in cs if x["free_choice_regret_best"] > 0),
                    "zero": sum(1 for x in cs if x["free_choice_regret_best"] == 0),
                    "total_positive_bits": sum(x["free_choice_regret_best"] for x in cs if x["free_choice_regret_best"] > 0),
                },
                "free_choice_regret_worst": {
                    "positive": sum(1 for x in cs if x["free_choice_regret_worst"] > 0),
                    "zero": sum(1 for x in cs if x["free_choice_regret_worst"] == 0),
                    "total_positive_bits": sum(x["free_choice_regret_worst"] for x in cs if x["free_choice_regret_worst"] > 0),
                },
            }
        panel_summary["verification_coupled_checks"] = verify_checks
        panel_summary["verification_errors"] = verify_errors
        detail_examples = []
        for case in cases:
            r = case["region_memory"]
            if r["argmin_disjoint"] or r["ctx_min_lt_free_min"] or r["ctx_breaks_free_tie"]:
                detail_examples.append(case)
            if len(detail_examples) >= 5:
                break
        placement_out[panel_name] = {
            "seed": SEED + (10 if panel_name == "uniform_seed" else 11),
            "constant_probability": 0.0 if panel_name == "uniform_seed" else 0.4,
            "summary": panel_summary,
            "examples": detail_examples,
        }

    # --- 3c: homogeneous ring partition choice (negative-control / bounded panel) ---
    partitions = [(5, 1), (4, 2), (3, 3), (4, 1, 1), (3, 2, 1), (2, 2, 2)]
    N = 6
    h = 2
    part_records = []
    for rule in HOMOGENEOUS_PARTITION_SAMPLE:
        for final in (False, True):
            per_partition = []
            for part in partitions:
                tot_ctx_block = 0
                tot_free_block = 0
                tot_ctx_interface = 0
                tot_ctx_persist = 0
                tot_free_persist = 0
                for width in part:
                    env = core.ring_environment([rule] * N, list(range(width)), h, init_q_states=None)
                    init_st = [0]
                    q_ctx = cache.get(rule, width, h, env["B"], init_st, final)
                    free_env = core.free_environment(h)
                    q_free = cache.get(rule, width, h, free_env["B"], init_st, final)
                    c_ctx = core.cost_quotient(q_ctx, env)
                    c_free = core.cost_quotient(q_free, free_env)
                    tot_ctx_block += _region_bits(c_ctx)
                    tot_free_block += _region_bits(c_free)
                    tot_ctx_interface += env["interface_table_bits"]
                    tot_ctx_persist += c_ctx["persistent_bits"]
                    tot_free_persist += c_free["persistent_bits"]
                per_partition.append({
                    "partition": list(part),
                    "ctx_block_region_bits": tot_ctx_block,
                    "free_block_region_bits": tot_free_block,
                    "ctx_interface_table_bits": tot_ctx_interface,
                    "ctx_total_stored_with_interface": tot_ctx_block + tot_ctx_interface,
                    "free_total_stored_bits": tot_free_block,
                    "ctx_persistent_bits_sum": tot_ctx_persist,
                    "free_persistent_bits_sum": tot_free_persist,
                    "full_state_bits_sum": N,
                })
            rec = {"rule": rule, "final_interior": final, "per_partition": per_partition}
            for cname, ctx_key, free_key in (
                ("persistent_sum", "ctx_persistent_bits_sum", "free_persistent_bits_sum"),
                ("block_region_bits", "ctx_block_region_bits", "free_block_region_bits"),
                ("total_stored_with_interface", "ctx_total_stored_with_interface", "free_total_stored_bits"),
            ):
                ctx_vals = [p[ctx_key] for p in per_partition]
                free_vals = [p[free_key] for p in per_partition]
                min_ctx = min(ctx_vals)
                min_free = min(free_vals)
                ctx_arg = [tuple(p["partition"]) for p, v in zip(per_partition, ctx_vals) if v == min_ctx]
                free_arg = [tuple(p["partition"]) for p, v in zip(per_partition, free_vals) if v == min_free]
                free_c_costs = [v for p, v in zip(per_partition, ctx_vals) if tuple(p["partition"]) in free_arg]
                rec[cname] = {
                    "ctx_argmins": [list(x) for x in ctx_arg],
                    "free_argmins": [list(x) for x in free_arg],
                    "ctx_min": min_ctx,
                    "free_min": min_free,
                    "argmin_disjoint": not (set(ctx_arg) & set(free_arg)),
                    "ctx_min_lt_free_min": min_ctx < min_free,
                    "free_choice_regret_best": min(free_c_costs) - min_ctx,
                    "free_choice_regret_worst": max(free_c_costs) - min_ctx,
                    "ctx_interface_table_bits_at_ctx_choice": next(
                        p["ctx_interface_table_bits"] for p, v in zip(per_partition, ctx_vals) if v == min_ctx
                    ),
                }
            part_records.append(rec)
    part_agg = {"n_rules": len(HOMOGENEOUS_PARTITION_SAMPLE), "n_cases": len(part_records),
                "partitions": [list(p) for p in partitions]}
    for cname in ("persistent_sum", "block_region_bits", "total_stored_with_interface"):
        cs = [r[cname] for r in part_records]
        part_agg[cname] = {
            "argmin_disjoint": sum(1 for x in cs if x["argmin_disjoint"]),
            "ctx_min_lt_free_min": sum(1 for x in cs if x["ctx_min_lt_free_min"]),
            "free_choice_regret_best": {
                "positive": sum(1 for x in cs if x["free_choice_regret_best"] > 0),
                "zero": sum(1 for x in cs if x["free_choice_regret_best"] == 0),
                "total_positive_bits": sum(x["free_choice_regret_best"] for x in cs if x["free_choice_regret_best"] > 0),
            },
            "free_choice_regret_worst": {
                "positive": sum(1 for x in cs if x["free_choice_regret_worst"] > 0),
                "zero": sum(1 for x in cs if x["free_choice_regret_worst"] == 0),
                "total_positive_bits": sum(x["free_choice_regret_worst"] for x in cs if x["free_choice_regret_worst"] > 0),
            },
        }

    return {
        "definition": {
            "retained_state_mode_choice": "choose among full-state on-the-fly, full-state env-alphabet table, uncontextual quotient, contextual quotient at fixed exact correctness; persistent bits, region transition storage, interface/preprocessing tables, preprocessing work and runtime are reported separately",
            "placement_choice": "fixed heterogeneous ring; choose which contiguous w-cell focus block is compressed while the rest is retained exactly; persistent memory, region memory and total stored bits including interface design tables are compared separately",
            "homogeneous_partition_choice": "fixed homogeneous N=6 ring; choose a composition of block widths; each block priced by its own quotient against the remaining 6-width ring; shared exterior state is not double counted, interface design tables reported separately",
        },
        "retained_state_mode_choice": {
            "configs": [
                {"w": w, "h": h, "N": N, "init_mode": im, "final_interior": fi, "env_kind": ek}
                for (w, h, N, im, fi, ek) in mode_configs
            ],
            "sweeps": mode_sweeps,
        },
        "heterogeneous_placement_choice": placement_out,
        "homogeneous_partition_choice": {
            "sample_rules": HOMOGENEOUS_PARTITION_SAMPLE,
            "summary": part_agg,
            "records": part_records,
        },
    }


def main() -> None:
    t0 = time.time()
    print("computing static cut/g baselines for all 256 rules...")
    static_catalog = {rule: core.static_invariant_signature(rule) for rule in range(256)}
    print("computing exact MPO bond-dimension catalogs...")
    mpo_catalog = {}
    for (w, h) in [(2, 2), (3, 2), (3, 3)]:
        for rule in range(256):
            mpo_catalog[(rule, w, h)] = core.mpo_bond_profile(rule, w, h)
        print(f"  mpo w={w} h={h} done")
    for rule in MPO_SAMPLE_RULES:
        mpo_catalog[(rule, 2, 3)] = core.mpo_bond_profile(rule, 2, 3)

    print("running task 1 (streaming memory)...")
    task1, cache = run_task1(static_catalog, mpo_catalog)
    print(f"  task1 done ({time.time() - t0:.1f}s); checks={task1['verification']}")
    print("running task 2 (sensor placement)...")
    task2 = run_task2(static_catalog, mpo_catalog)
    print(f"  task2 done ({time.time() - t0:.1f}s)")
    print("running task 3 (partition/retained-state choice)...")
    task3 = run_task3(cache)
    print(f"  task3 done ({time.time() - t0:.1f}s)")

    results = {
        "meta": {
            "lane": "lane-10-contextual-use",
            "round": 3,
            "seed": SEED,
            "held_out_rule_sample": HELD_OUT_RULE_SAMPLE,
            "mpo_sample_rules": MPO_SAMPLE_RULES,
            "homogeneous_partition_sample": HOMOGENEOUS_PARTITION_SAMPLE,
            "ring_panel_rings": RING_PANEL_RINGS,
            "rules": 256,
            "commands": [
                "python3 -m experiments.contextual_use.run_benchmark",
                "python3 -m pytest -q tests/test_contextual_use.py",
            ],
        },
        "task1_streaming_memory": task1,
        "task2_sensor_placement": task2,
        "task3_partition_retained_state": task3,
        "static_cut_g_catalog": static_catalog,
        "mpo_catalog": {
            f"{rule}_{w}_{h}": mpo_catalog[(rule, w, h)]
            for (rule, w, h) in sorted(mpo_catalog, key=lambda x: (x[1], x[2], x[0]))
        },
        "verification_global": dict(cache.checks),
    }
    results = _json_safe(results)
    RESULTS_PATH.write_text(
        json.dumps(results, sort_keys=True, separators=(",", ":")) + "\n"
    )
    digest = _sha256_file(RESULTS_PATH)
    manifest = {
        "files": {
            "results.json": {
                "sha256": digest,
                "bytes": RESULTS_PATH.stat().st_size,
            }
        },
        "command": "python3 -m experiments.contextual_use.run_benchmark",
        "seed": SEED,
    }
    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    print(f"wrote {RESULTS_PATH} ({RESULTS_PATH.stat().st_size} bytes), sha256={digest}")
    print(f"wrote {MANIFEST_PATH}")


if __name__ == "__main__":
    main()
