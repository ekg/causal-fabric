"""Deterministic Round 4 operational benchmark for lane 10 (h>=2 tasks).

Run from the repository root:
    python3 -m experiments.context4_use.run_benchmark

Writes ``experiments/context4_use/results.json`` and a SHA-256 manifest
``experiments/context4_use/manifest.json``.  Every computation is exact
finite enumeration, exact integer arithmetic, or exact GF(2) rank.  Seeds
only select deterministic finite held-out rule/size panels; all stated
256-rule sweeps are exhaustive over the 256 elementary CA rules.  No
asymptotic inference is made.
"""

from __future__ import annotations

import hashlib
import json
import platform
import random
import sys
import time
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence

from experiments.context4_use import core
from experiments.contextual_use import core as base

SEED = 20250410
HELD_OUT_RULE_SAMPLE = sorted(random.Random(SEED).sample(range(256), 16))
RING_PANEL_RINGS = 20
SEED_UNIFORM_PANEL = SEED + 10
SEED_CONSTANT_PANEL = SEED + 11

ROOT = Path(__file__).resolve().parent
RESULTS_PATH = ROOT / "results.json"
MANIFEST_PATH = ROOT / "manifest.json"


# ---------------------------------------------------------------------------
# JSON / hash / deterministic helpers
# ---------------------------------------------------------------------------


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


def _distribution(values: Sequence[int]) -> Dict[str, int]:
    out: Dict[str, int] = {}
    for v in values:
        out[str(v)] = out.get(str(v), 0) + 1
    return dict(sorted(out.items(), key=lambda kv: int(kv[0])))


def _distribution_json(values: Sequence) -> Dict[str, int]:
    out: Dict[str, int] = {}
    for v in values:
        key = json.dumps(list(v)) if isinstance(v, (list, tuple)) else json.dumps(v)
        out[key] = out.get(key, 0) + 1
    return dict(sorted(out.items()))


def _cmp(a_vals: Sequence[int], b_vals: Sequence[int]) -> Dict[str, int]:
    return {
        "lt": sum(1 for a, b in zip(a_vals, b_vals) if a < b),
        "eq": sum(1 for a, b in zip(a_vals, b_vals) if a == b),
        "gt": sum(1 for a, b in zip(a_vals, b_vals) if a > b),
    }


def _init_states(init_mode: str, w: int) -> List[int]:
    if init_mode == "all":
        return list(range(1 << w))
    if init_mode in ("block_zero_ext_all", "zero"):
        return [0]
    raise ValueError(f"unknown init mode {init_mode}")


def _make_env(rule: int, w: int, h: int, N: int, env_kind: str) -> dict:
    if env_kind == "free":
        return base.free_environment(h)
    if env_kind == "fixed0":
        return base.fixed_boundary_environment(0, h)
    if env_kind == "fixed3":
        return base.fixed_boundary_environment(3, h)
    block_positions = list(range(w))
    if env_kind == "ring":
        return base.ring_environment([rule] * N, block_positions, h, init_q_states=None)
    if env_kind == "ring_ext0":
        return base.ring_environment(
            [rule] * w + [0] * (N - w), block_positions, h, init_q_states=None
        )
    raise ValueError(f"unknown env kind {env_kind}")


# ---------------------------------------------------------------------------
# Caches and verification
# ---------------------------------------------------------------------------


class AnalysisCache:
    """Build and verify contextual quotients and independent response baselines."""

    def __init__(self):
        self.cache: Dict[tuple, dict] = {}
        self.checks = {
            "quotients_built": 0,
            "structure_checks": 0,
            "minimality_pairs_checked": 0,
            "minimality_pairs_distinguished": 0,
            "allowed_rollout_checks": 0,
            "response_baselines_built": 0,
            "response_behaviors_checked": 0,
            "response_mismatches": 0,
            "coupled_checks": 0,
            "robust_checks": 0,
            "errors": 0,
        }

    def get(self, rules, w: int, h: int, alphabet, init_states, final: bool) -> dict:
        rules_t = base.normalize_rules(rules, w)
        B_t = tuple(tuple(int(b) for b in bt) for bt in alphabet)
        init_t = tuple(sorted(int(x) for x in init_states))
        key = (rules_t, w, h, B_t, init_t, bool(final))
        if key in self.cache:
            return self.cache[key]
        quot = base.build_quotient(rules_t, w, h, B_t, init_t, final)
        vs = base.verify_quotient_structure(quot)
        vm = base.verify_quotient_minimality(quot)
        vr = base.verify_allowed_rollouts(quot)
        self.checks["quotients_built"] += 1
        self.checks["structure_checks"] += 1
        self.checks["minimality_pairs_checked"] += vm["pairs_checked"]
        self.checks["minimality_pairs_distinguished"] += vm["pairs_distinguished"]
        self.checks["allowed_rollout_checks"] += vr["allowed_rollout_checks"]
        response = core.response_function_analysis(
            rules_t, w, h, B_t, init_t, final
        )
        self.checks["response_baselines_built"] += 1
        self.checks["response_behaviors_checked"] += sum(
            response["state_counts"][t] * response["suffix_word_counts"][t]
            for t in range(h + 1)
        )
        cmp = core.compare_response_to_quotient(response, quot)
        if not cmp["matches"]:
            self.checks["response_mismatches"] += 1
        if not (vs["ok"] and vm["ok"] and vr["ok"]):
            self.checks["errors"] += 1
            raise AssertionError(
                f"quotient verification failed for {key}: "
                f"{vs['errors']} {vm['errors']} {vr['errors']}"
            )
        entry = {"quot": quot, "response": response, "compare": cmp}
        self.cache[key] = entry
        return entry


class ActuatorCache:
    def __init__(self):
        self.cache: Dict[tuple, dict] = {}

    def get(self, rules, w: int, h: int, alphabet, init_states, target: int = 0) -> dict:
        rules_t = base.normalize_rules(rules, w)
        B_t = tuple(tuple(int(b) for b in bt) for bt in alphabet)
        init_t = tuple(sorted({int(x) for x in init_states}))
        key = (rules_t, w, h, B_t, init_t, int(target))
        if key not in self.cache:
            self.cache[key] = core.actuator_search(
                rules_t, w, h, B_t, init_t, target=target
            )
        return self.cache[key]


# ---------------------------------------------------------------------------
# Static / MPO baseline grouping helpers
# ---------------------------------------------------------------------------


def _baseline_key(rule: int, w: int, h: int, static_catalog: dict,
                  mpo_catalog: dict) -> str:
    s = static_catalog[rule]
    parts = [
        s["cut_flattening_ranks"],
        s["cut_log2_ranks"],
        s["cut_flat_flags"],
        s["g"],
    ]
    m = mpo_catalog.get((rule, w, h))
    if m is not None:
        parts.extend([
            m["max_rank_with_final"],
            m["bit_proxy_with_final"],
            m["max_rank_task_only"],
            m["bit_proxy_task_only"],
        ])
    else:
        parts.append("no_mpo")
    return json.dumps(parts, sort_keys=True)


def _group_ambiguity(
    records: List[dict], w: int, h: int, static_catalog: dict,
    mpo_catalog: dict, value_field: str, gain_field: str
) -> dict:
    groups: Dict[str, List[dict]] = {}
    for r in records:
        groups.setdefault(
            _baseline_key(r["rule"], w, h, static_catalog, mpo_catalog), []
        ).append(r)
    ambiguous_value = [
        grp for grp in groups.values() if len({r[value_field] for r in grp}) > 1
    ]
    ambiguous_gain = [
        grp for grp in groups.values() if len({r[gain_field] for r in grp}) > 1
    ]
    return {
        "distinct_signatures": len(groups),
        "groups_with_multiple_value": len(ambiguous_value),
        "groups_with_multiple_gain": len(ambiguous_gain),
        "rules_in_multiple_value_groups": sum(len(g) for g in ambiguous_value),
        "signature_fields": "cut_flattening_ranks,cut_log2_ranks,cut_flat_flags,g,mpo max ranks and bit proxies",
        "rule_count": len(records),
    }


# ---------------------------------------------------------------------------
# Task 1 -- streaming memory h=2/3
# ---------------------------------------------------------------------------


TASK1_SPECS = [
    # (w, h, N, init_mode, final, env_kinds, rule_sample_or_None)
    (2, 3, 4, "block_zero_ext_all", False, ("fixed0", "ring", "ring_ext0", "free"), None),
    (2, 3, 4, "block_zero_ext_all", True, ("fixed0", "ring", "ring_ext0", "free"), None),
    (2, 3, 4, "all", False, ("ring", "free"), None),
    (2, 3, 4, "all", True, ("ring", "free"), None),
    (3, 3, 5, "block_zero_ext_all", False, ("fixed0", "ring", "ring_ext0", "free"), None),
    (3, 3, 5, "block_zero_ext_all", True, ("fixed0", "ring", "ring_ext0", "free"), None),
    (3, 3, 5, "all", False, ("ring", "free"), None),
    (3, 3, 5, "all", True, ("ring", "free"), None),
    (3, 2, 5, "block_zero_ext_all", True, ("fixed0", "ring", "ring_ext0", "free"), None),
    (4, 2, 5, "block_zero_ext_all", True, ("fixed0", "ring", "ring_ext0", "free"), None),
    (4, 3, 6, "block_zero_ext_all", False, ("fixed0", "ring", "free"), HELD_OUT_RULE_SAMPLE),
    (4, 3, 6, "block_zero_ext_all", True, ("fixed0", "ring", "free"), HELD_OUT_RULE_SAMPLE),
]


def _task1_row(cache: AnalysisCache, rule: int, w: int, h: int, N: int,
               init_mode: str, final: bool, env_kind: str) -> dict:
    init_st = _init_states(init_mode, w)
    env = _make_env(rule, w, h, N, env_kind)
    free_env = base.free_environment(h)
    entry = cache.get(rule, w, h, env["B"], init_st, final)
    free_entry = cache.get(rule, w, h, free_env["B"], init_st, final)
    quot = entry["quot"]
    response = entry["response"]
    if env["kind"] == "ring":
        vc = base.verify_coupled_ring(quot, env)
        vrob = base.verify_robust_consistency(quot, env)
        cache.checks["coupled_checks"] += vc["coupled_checks"]
        cache.checks["robust_checks"] += vrob["checks"]
        if not (vc["ok"] and vrob["ok"]):
            cache.checks["errors"] += 1
            raise AssertionError(
                f"coupled verification failed r={rule} w={w} h={h} N={N} "
                f"env={env_kind}: {vc['errors']} {vrob['errors']}"
            )
    ctx_cost = core.extended_quotient_cost(quot, env, charge_interface=True)
    env_state = env["env_state_bits"]
    free_cost = core.add_environment_state_to_mode(
        core.extended_quotient_cost(
            free_entry["quot"], free_env, charge_interface=False
        ),
        env_state,
    )
    response_machine = core.response_machine_cost(
        response, env, charge_interface=True
    )
    raw_ctx = core.response_table_cost(response, env, charge_interface=True)
    raw_free = core.add_environment_state_to_mode(
        core.response_table_cost(
            free_entry["response"], free_env, charge_interface=False
        ),
        env_state,
    )
    full_modes = core.full_state_mode_costs(
        w, h, env["B"], quot["states"], env
    )
    lin_ctx = core.affine_observability_baseline(
        rule, w, h, env["B"], init_st, final
    )
    lin_free = core.affine_observability_baseline(
        rule, w, h, free_env["B"], init_st, final
    )
    affine = core.affine_form(rule) is not None
    lin_ctx_match = None
    lin_free_match = None
    if affine and lin_ctx is not None and lin_free is not None:
        lin_ctx_match = lin_ctx["expected_class_counts"] == quot["class_counts"]
        lin_free_match = lin_free["expected_class_counts"] == free_entry["quot"]["class_counts"]
        if not (lin_ctx_match and lin_free_match):
            cache.checks["errors"] += 1
            raise AssertionError(
                f"affine linear observability mismatch r={rule} w={w} h={h} "
                f"env={env_kind} final={final}: ctx={quot['class_counts']} vs "
                f"{lin_ctx['expected_class_counts']} free="
                f"{free_entry['quot']['class_counts']} vs {lin_free['expected_class_counts']}"
            )
    machine_match = all(
        response_machine[k] == ctx_cost[k]
        for k in (
            "persistent_bits", "persistent_memory_bits", "transition_bits",
            "terminal_output_table_bits", "transition_output_bits",
            "initialization_encoder_bits", "encoder_table_bits",
            "interface_table_bits", "runtime_stored_bits",
            "full_description_bits",
        )
    )
    return {
        "rule": rule,
        "ctx_persistent_bits": ctx_cost["persistent_bits"],
        "ctx_persistent_memory_bits": ctx_cost["persistent_memory_bits"],
        "ctx_class_counts": list(quot["class_counts"]),
        "ctx_state_counts": list(ctx_cost["state_counts"]),
        "ctx_transition_bits": ctx_cost["transition_bits"],
        "ctx_terminal_output_table_bits": ctx_cost["terminal_output_table_bits"],
        "ctx_transition_output_bits": ctx_cost["transition_output_bits"],
        "ctx_initialization_encoder_bits": ctx_cost["initialization_encoder_bits"],
        "ctx_encoder_table_bits": ctx_cost["encoder_table_bits"],
        "ctx_interface_table_bits": ctx_cost["interface_table_bits"],
        "ctx_environment_state_bits": ctx_cost["environment_state_bits"],
        "ctx_runtime_stored_bits": ctx_cost["runtime_stored_bits"],
        "ctx_full_description_bits": ctx_cost["full_description_bits"],
        "ctx_preprocessing_cell_evals": ctx_cost["preprocessing_cell_evals"],
        "ctx_env_preprocessing_cell_evals": ctx_cost["environment_preprocessing_cell_evals"],
        "free_persistent_bits": free_cost["persistent_bits"],
        "free_persistent_memory_bits": free_cost["persistent_memory_bits"],
        "persistent_gain_vs_free": ctx_cost["persistent_bits"] - free_cost["persistent_bits"],
        "free_class_counts": list(free_entry["quot"]["class_counts"]),
        "free_transition_bits": free_cost["transition_bits"],
        "free_terminal_output_table_bits": free_cost["terminal_output_table_bits"],
        "free_transition_output_bits": free_cost["transition_output_bits"],
        "free_encoder_table_bits": free_cost["encoder_table_bits"],
        "free_runtime_stored_bits": free_cost["runtime_stored_bits"],
        "free_full_description_bits": free_cost["full_description_bits"],
        "free_preprocessing_cell_evals": free_cost["preprocessing_cell_evals"],
        "full_on_the_fly_total_bits": full_modes["full_on_the_fly"]["full_description_bits"],
        "full_with_env_table_total_bits": full_modes["full_with_env_table"]["full_description_bits"],
        "response_ctx_persistent_bits": response["persistent_bits"],
        "response_ctx_gf2_rank_bits": response["gf2_response_observability_bits"],
        "response_ctx_gf2_layer_ranks": list(response["layer_gf2_response_ranks"]),
        "response_ctx_gf2_matches_log_classes": int(response["gf2_rank_matches_log_class_counts"]),
        "response_ctx_all_match": int(entry["compare"]["matches"]),
        "response_ctx_partition_match": int(entry["compare"]["partition_match"]),
        "response_ctx_transition_match": int(entry["compare"]["transition_bits_match"]),
        "response_machine_cost_equals_ctx": int(machine_match),
        "response_free_all_match": int(free_entry["compare"]["matches"]),
        "raw_ctx_response_table_bits": raw_ctx["transition_output_bits"],
        "raw_ctx_total_bits": raw_ctx["full_description_bits"],
        "raw_ctx_preprocessing_cell_evals": raw_ctx["preprocessing_cell_evals"],
        "raw_free_response_table_bits": raw_free["transition_output_bits"],
        "raw_free_total_bits": raw_free["full_description_bits"],
        "affine": int(affine),
        "linear_ctx_bits": lin_ctx["persistent_bits"] if lin_ctx else None,
        "linear_free_bits": lin_free["persistent_bits"] if lin_free else None,
        "linear_ctx_match": None if lin_ctx_match is None else int(lin_ctx_match),
        "linear_free_match": None if lin_free_match is None else int(lin_free_match),
    }


def _task1_summary(records: List[dict], w: int, h: int, static_catalog: dict,
                   mpo_catalog: dict) -> dict:
    affine_records = [r for r in records if r["affine"]]
    nonlinear_records = [r for r in records if not r["affine"]]
    lin_ctx_vals = [r["linear_ctx_bits"] for r in affine_records]
    lin_free_vals = [r["linear_free_bits"] for r in affine_records]
    return {
        "n_rules": len(records),
        "persistent_bits_ctx_vs_free": _cmp(
            [r["ctx_persistent_bits"] for r in records],
            [r["free_persistent_bits"] for r in records],
        ),
        "persistent_memory_ctx_vs_free": _cmp(
            [r["ctx_persistent_memory_bits"] for r in records],
            [r["free_persistent_memory_bits"] for r in records],
        ),
        "transition_bits_ctx_vs_free": _cmp(
            [r["ctx_transition_bits"] for r in records],
            [r["free_transition_bits"] for r in records],
        ),
        "transition_output_bits_ctx_vs_free": _cmp(
            [r["ctx_transition_output_bits"] for r in records],
            [r["free_transition_output_bits"] for r in records],
        ),
        "encoder_table_bits_ctx_vs_free": _cmp(
            [r["ctx_encoder_table_bits"] for r in records],
            [r["free_encoder_table_bits"] for r in records],
        ),
        "runtime_stored_ctx_vs_free": _cmp(
            [r["ctx_runtime_stored_bits"] for r in records],
            [r["free_runtime_stored_bits"] for r in records],
        ),
        "full_description_ctx_vs_free": _cmp(
            [r["ctx_full_description_bits"] for r in records],
            [r["free_full_description_bits"] for r in records],
        ),
        "ctx_block_bits_vs_full_state_bits": {
            "lt": sum(1 for r in records if r["ctx_persistent_bits"] < w),
            "eq": sum(1 for r in records if r["ctx_persistent_bits"] == w),
            "gt": sum(1 for r in records if r["ctx_persistent_bits"] > w),
        },
        "ctx_full_description_vs_full_on_the_fly_total": _cmp(
            [r["ctx_full_description_bits"] for r in records],
            [r["full_on_the_fly_total_bits"] for r in records],
        ),
        "ctx_runtime_stored_vs_full_on_the_fly_total": _cmp(
            [r["ctx_runtime_stored_bits"] for r in records],
            [r["full_on_the_fly_total_bits"] for r in records],
        ),
        "ctx_full_description_vs_full_with_env_table_total": _cmp(
            [r["ctx_full_description_bits"] for r in records],
            [r["full_with_env_table_total_bits"] for r in records],
        ),
        "ctx_full_description_vs_raw_ctx_response_table_total": _cmp(
            [r["ctx_full_description_bits"] for r in records],
            [r["raw_ctx_total_bits"] for r in records],
        ),
        "ctx_full_description_vs_raw_free_response_table_total": _cmp(
            [r["ctx_full_description_bits"] for r in records],
            [r["raw_free_total_bits"] for r in records],
        ),
        "raw_ctx_total_vs_full_on_the_fly_total": _cmp(
            [r["raw_ctx_total_bits"] for r in records],
            [r["full_on_the_fly_total_bits"] for r in records],
        ),
        "ctx_bits_distribution": _distribution([r["ctx_persistent_bits"] for r in records]),
        "free_bits_distribution": _distribution([r["free_persistent_bits"] for r in records]),
        "response_baseline": {
            "all_match": sum(r["response_ctx_all_match"] for r in records),
            "partition_match": sum(r["response_ctx_partition_match"] for r in records),
            "transition_match": sum(r["response_ctx_transition_match"] for r in records),
            "machine_cost_equals_ctx": sum(r["response_machine_cost_equals_ctx"] for r in records),
            "free_all_match": sum(r["response_free_all_match"] for r in records),
            "mismatches": len(records) - sum(r["response_ctx_all_match"] for r in records),
        },
        "observability_rank": {
            "affine_n": len(affine_records),
            "linear_ctx_matches_ctx_classes": sum(r["linear_ctx_match"] for r in affine_records),
            "linear_free_matches_free_classes": sum(r["linear_free_match"] for r in affine_records),
            "ctx_bits_equals_linear_ctx": sum(
                1 for r in affine_records if r["ctx_persistent_bits"] == r["linear_ctx_bits"]
            ),
            "nonlinear_n": len(nonlinear_records),
            "gf2_response_rank_equals_ctx_bits": sum(
                1 for r in records
                if r["response_ctx_gf2_rank_bits"] == r["ctx_persistent_bits"]
            ),
            "gf2_response_rank_gt_ctx_bits": sum(
                1 for r in records
                if r["response_ctx_gf2_rank_bits"] > r["ctx_persistent_bits"]
            ),
            "gf2_response_rank_lt_ctx_bits": sum(
                1 for r in records
                if r["response_ctx_gf2_rank_bits"] < r["ctx_persistent_bits"]
            ),
            "nonlinear_strict_gap": sum(
                1 for r in nonlinear_records
                if r["response_ctx_gf2_rank_bits"] > r["ctx_persistent_bits"]
            ),
            "linear_ctx_vs_linear_free": _cmp(lin_ctx_vals, lin_free_vals),
        },
        "preprocessing": {
            "ctx_block_cell_evals_total": sum(r["ctx_preprocessing_cell_evals"] for r in records),
            "free_block_cell_evals_total": sum(r["free_preprocessing_cell_evals"] for r in records),
            "ctx_env_cell_evals_total": sum(r["ctx_env_preprocessing_cell_evals"] for r in records),
            "ctx_interface_table_bits_total": sum(r["ctx_interface_table_bits"] for r in records),
            "raw_ctx_preprocessing_cell_evals_total": sum(
                r["raw_ctx_preprocessing_cell_evals"] for r in records
            ),
            "cases_ctx_preproc_lt_free": sum(
                1 for r in records
                if r["ctx_preprocessing_cell_evals"] < r["free_preprocessing_cell_evals"]
            ),
            "cases_ctx_preproc_gt_free": sum(
                1 for r in records
                if r["ctx_preprocessing_cell_evals"] > r["free_preprocessing_cell_evals"]
            ),
        },
        "runtime": {
            "ctx_table_lookups_per_step": 1,
            "free_table_lookups_per_step": 1,
            "full_state_on_the_fly_block_cell_evals_per_step": w,
            "ctx_block_cell_evals_per_step": 0,
        },
        "static_mpo_baseline_groups": _group_ambiguity(
            records, w, h, static_catalog, mpo_catalog,
            "ctx_persistent_bits", "persistent_gain_vs_free",
        ),
    }


def run_task1(cache: AnalysisCache, static_catalog: dict, mpo_catalog: dict) -> dict:
    sweep_records = []
    columns = [
        "rule", "ctx_persistent_bits", "ctx_transition_bits",
        "ctx_transition_output_bits", "ctx_initialization_encoder_bits",
        "ctx_encoder_table_bits", "ctx_interface_table_bits",
        "ctx_runtime_stored_bits", "ctx_full_description_bits",
        "ctx_preprocessing_cell_evals", "ctx_env_preprocessing_cell_evals",
        "free_persistent_bits", "free_transition_bits", "free_transition_output_bits",
        "free_encoder_table_bits", "free_runtime_stored_bits",
        "free_full_description_bits", "free_preprocessing_cell_evals",
        "full_on_the_fly_total_bits", "full_with_env_table_total_bits",
        "response_ctx_gf2_rank_bits", "response_ctx_all_match",
        "response_machine_cost_equals_ctx", "raw_ctx_response_table_bits",
        "raw_ctx_total_bits", "affine", "linear_ctx_bits", "linear_free_bits",
    ]
    for w, h, N, init_mode, final, env_kinds, rule_sample in TASK1_SPECS:
        rules = list(range(256)) if rule_sample is None else list(rule_sample)
        for env_kind in env_kinds:
            records = [
                _task1_row(cache, rule, w, h, N, init_mode, final, env_kind)
                for rule in rules
            ]
            summary = _task1_summary(records, w, h, static_catalog, mpo_catalog)
            rows = [[r[c] for c in columns] for r in records]
            sample_rules = HELD_OUT_RULE_SAMPLE if rule_sample is None else rules
            sample_set = set(sample_rules)
            held_out_rows = []
            for r in records:
                if r["rule"] in sample_set:
                    item = {c: r[c] for c in columns}
                    item["ctx_class_counts"] = r["ctx_class_counts"]
                    item["free_class_counts"] = r["free_class_counts"]
                    item["ctx_state_counts"] = r["ctx_state_counts"]
                    item["response_ctx_gf2_layer_ranks"] = r["response_ctx_gf2_layer_ranks"]
                    held_out_rows.append(item)
            sweep_records.append({
                "w": w, "h": h, "N": N,
                "init_mode": init_mode, "final_interior": final,
                "env_kind": env_kind,
                "rule_sample": "all256" if rule_sample is None else "held_out_sample",
                "n_rules": len(rules),
                "summary": summary,
                "per_rule_columns": columns,
                "per_rule_rows": rows,
                "held_out_rows": held_out_rows[:16],
            })

    # Environment-family detail on the deterministic held-out sample at (w=3,h=3,N=5).
    family_examples = []
    w, h, N = 3, 3, 5
    for rule in HELD_OUT_RULE_SAMPLE:
        item = {
            "rule": rule, "w": w, "h": h, "N": N,
            "init_mode": "block_zero_ext_all", "final_interior": True,
            "environments": {},
        }
        for env_kind in ("fixed0", "fixed3", "ring", "ring_ext0", "free"):
            env = _make_env(rule, w, h, N, env_kind)
            entry = cache.get(rule, w, h, env["B"], [0], True)
            c = core.extended_quotient_cost(entry["quot"], env, charge_interface=(env_kind != "free"))
            raw = core.response_table_cost(entry["response"], env, charge_interface=(env_kind != "free"))
            item["environments"][env_kind] = {
                "B": [list(bt) for bt in env["B"]],
                "class_counts": c["class_counts"],
                "persistent_bits": c["persistent_bits"],
                "persistent_memory_bits": c["persistent_memory_bits"],
                "transition_output_bits": c["transition_output_bits"],
                "encoder_table_bits": c["encoder_table_bits"],
                "interface_table_bits": c["interface_table_bits"],
                "runtime_stored_bits": c["runtime_stored_bits"],
                "full_description_bits": c["full_description_bits"],
                "response_table_total_bits": raw["full_description_bits"],
                "response_baseline_matches": entry["compare"]["matches"],
                "preprocessing_cell_evals": c["preprocessing_cell_evals"] + c["environment_preprocessing_cell_evals"],
            }
        family_examples.append(item)

    return {
        "definition": {
            "model": "exact layer-wise environment-alphabet quotient of R for a deterministic Moore environment E",
            "output_timing": "e_t = endpoints(x^t) at t<h before transition; terminal layer h has no endpoint output, only x^h if final_interior",
            "allowed_replacement": "state quotient of R with layer-specific transitions and free clock; environment state not hidden inside R'",
            "baselines": [
                "response function/minimal task machine from full environment-restricted output behavior",
                "uncontextual free-boundary minimization",
                "GF(2) linear observability rank (exact affine) and response-function GF(2) span rank (upper bound; exact affine)",
                "static cut profiles, g (linear only), exact contiguous MPO bond ranks",
                "full state on-the-fly and reachable-state table",
            ],
            "cost_units": {
                "persistent_bits": "ceil(log2(max layer class count))",
                "runtime_stored_bits": "env_state_bits + persistent_bits + transition_bits + terminal_output_table_bits + initialization_encoder_bits + interface_table_bits",
                "full_description_bits": "env_state_bits + persistent_bits + transition_bits + terminal_output_table_bits + all_layer_encoder_bits + interface_table_bits",
                "interface_table_bits": "environment transition/output tables plus 4h-bit B schedule; only charged to contextual quotient/response baselines",
                "preprocessing": "state-input transitions, block/env cell rule evals, and response enumeration counted separately",
            },
        },
        "sweeps": sweep_records,
        "environment_family_examples_w3_h3_N5_zero_final1": family_examples,
    }


# ---------------------------------------------------------------------------
# Task 2 -- sensor and actuator placement h=2/3
# ---------------------------------------------------------------------------


SENSOR_SPECS = [
    # (w, h, N, rule_sample_or_None)
    (2, 3, 4, None),
    (3, 3, 5, None),
    (2, 2, 5, None),
    (4, 2, 5, None),
    (4, 3, 6, HELD_OUT_RULE_SAMPLE),
]


def _best_sensor_accounting(search: dict, w: int, h: int) -> dict:
    accts = [core.sensor_accounting(search, w, h, m) for m in search["optimal_masks"]]
    return min(accts, key=lambda a: (a["total_interface_bits"], a["total_stored_plus_stream_bits"], a["mask"]))


def _sensor_row(rule: int, w: int, h: int, N: int) -> dict:
    ring_data = base.ring_trajectories([rule] * N, list(range(w)), h)
    free_data = base.free_trajectories(rule, w, h)
    ctx_search = base.sensor_search(ring_data, w, h)
    free_search = base.sensor_search(free_data, w, h)
    full_mask = (1 << w) - 1
    ctx_best = _best_sensor_accounting(ctx_search, w, h)
    free_best = _best_sensor_accounting(free_search, w, h)
    ctx_full = core.sensor_accounting(ctx_search, w, h, full_mask)
    free_full = core.sensor_accounting(free_search, w, h, full_mask)
    lin_ctx = core.linear_sensor_min_count(rule, w, h, N, "contextual")
    lin_free = core.linear_sensor_min_count(rule, w, h, N, "free")
    ctx_match = None
    free_match = None
    if lin_ctx is not None and lin_free is not None:
        ctx_match = lin_ctx["min_sensors"] == ctx_search["exact_min_sensor_count"]
        free_match = lin_free["min_sensors"] == free_search["exact_min_sensor_count"]
    return {
        "rule": rule,
        "ctx_min_sensors": ctx_search["exact_min_sensor_count"],
        "sensor_gain_vs_free": ctx_search["exact_min_sensor_count"] - free_search["exact_min_sensor_count"],
        "ctx_optimal_masks": ctx_search["optimal_masks"],
        "ctx_greedy_overlap_cost": ctx_search["greedy_overlap_pairs"]["cost"],
        "ctx_greedy_signatures_cost": ctx_search["greedy_signatures"]["cost"],
        "ctx_greedy_overlap_suboptimal": int(ctx_search["greedy_overlap_pairs"]["suboptimal"]),
        "ctx_greedy_signatures_suboptimal": int(ctx_search["greedy_signatures"]["suboptimal"]),
        "free_min_sensors": free_search["exact_min_sensor_count"],
        "free_optimal_masks": free_search["optimal_masks"],
        "free_greedy_overlap_cost": free_search["greedy_overlap_pairs"]["cost"],
        "free_greedy_signatures_cost": free_search["greedy_signatures"]["cost"],
        "free_greedy_overlap_suboptimal": int(free_search["greedy_overlap_pairs"]["suboptimal"]),
        "free_greedy_signatures_suboptimal": int(free_search["greedy_signatures"]["suboptimal"]),
        "linear_ctx_min_sensors": lin_ctx["min_sensors"] if lin_ctx else None,
        "linear_free_min_sensors": lin_free["min_sensors"] if lin_free else None,
        "linear_ctx_match": None if ctx_match is None else int(ctx_match),
        "linear_free_match": None if free_match is None else int(free_match),
        "ctx_best_decoder_bits": ctx_best["decoder_table_bits"],
        "ctx_best_total_interface_bits": ctx_best["total_interface_bits"],
        "ctx_best_observation_stream_bits": ctx_best["observation_stream_bits_per_window"],
        "ctx_best_stored_plus_stream_bits": ctx_best["total_stored_plus_stream_bits"],
        "free_best_decoder_bits": free_best["decoder_table_bits"],
        "free_best_total_interface_bits": free_best["total_interface_bits"],
        "free_best_observation_stream_bits": free_best["observation_stream_bits_per_window"],
        "free_best_stored_plus_stream_bits": free_best["total_stored_plus_stream_bits"],
        "ctx_full_decoder_bits": ctx_full["decoder_table_bits"],
        "ctx_full_total_interface_bits": ctx_full["total_interface_bits"],
        "ctx_full_observation_stream_bits": ctx_full["observation_stream_bits_per_window"],
        "free_full_decoder_bits": free_full["decoder_table_bits"],
        "free_full_total_interface_bits": free_full["total_interface_bits"],
        "full_behavior_state_bits": w,
        "full_sensor_count": w,
        "ctx_min_lt_full_sensors": int(ctx_search["exact_min_sensor_count"] < w),
        "ctx_ring_initial_states": ring_data["initial_ring_states"],
        "ctx_ring_trajectory_entries": ring_data["trajectory_entries"],
        "ctx_ring_cell_rule_evals": ring_data["cell_rule_evals"],
        "free_initial_states": free_data["num_trajectories"],
        "free_trajectory_entries": free_data["trajectory_entries"],
        "free_cell_rule_evals": free_data["cell_rule_evals"],
        "linear_defined": int(lin_ctx is not None),
    }


def _sensor_sweep(w: int, h: int, N: int, rules: Sequence[int],
                  static_catalog: dict, mpo_catalog: dict) -> dict:
    records = []
    ver_checks = 0
    ver_errors = 0
    for rule in rules:
        row = _sensor_row(rule, w, h, N)
        records.append(row)
        ring_data = base.ring_trajectories([rule] * N, list(range(w)), h)
        free_data = base.free_trajectories(rule, w, h)
        for mask in row["ctx_optimal_masks"]:
            v = base.verify_sensor_mask(ring_data, mask, w, h)
            ver_checks += v["trajectories_checked"]
            if not v["ok"]:
                ver_errors += 1
                raise AssertionError(f"sensor verification failed ctx r={rule} mask={mask}: {v}")
        for mask in row["free_optimal_masks"]:
            v = base.verify_sensor_mask(free_data, mask, w, h)
            ver_checks += v["trajectories_checked"]
            if not v["ok"]:
                ver_errors += 1
                raise AssertionError(f"sensor verification failed free r={rule} mask={mask}: {v}")
    ctx_min = [r["ctx_min_sensors"] for r in records]
    free_min = [r["free_min_sensors"] for r in records]
    affine_records = [r for r in records if r["linear_defined"]]
    agg = {
        "n_rules": len(records),
        "ctx_min_vs_free_min": _cmp(ctx_min, free_min),
        "ctx_min_distribution": _distribution(ctx_min),
        "free_min_distribution": _distribution(free_min),
        "ctx_min_vs_full_sensor_baseline": {
            "lt": sum(1 for k in ctx_min if k < w),
            "eq": sum(1 for k in ctx_min if k == w),
            "gt": sum(1 for k in ctx_min if k > w),
        },
        "greedy": {
            "ctx_overlap_suboptimal": sum(r["ctx_greedy_overlap_suboptimal"] for r in records),
            "ctx_signatures_suboptimal": sum(r["ctx_greedy_signatures_suboptimal"] for r in records),
            "free_overlap_suboptimal": sum(r["free_greedy_overlap_suboptimal"] for r in records),
            "free_signatures_suboptimal": sum(r["free_greedy_signatures_suboptimal"] for r in records),
        },
        "linear_observability_rank": {
            "affine_n": len(affine_records),
            "ctx_linear_matches_exact_min": sum(r["linear_ctx_match"] for r in affine_records),
            "free_linear_matches_exact_min": sum(r["linear_free_match"] for r in affine_records),
            "nonlinear_n": len(records) - len(affine_records),
        },
        "interface_table_accounting": {
            "ctx_best_decoder_bits_vs_free": _cmp(
                [r["ctx_best_decoder_bits"] for r in records],
                [r["free_best_decoder_bits"] for r in records],
            ),
            "ctx_best_total_interface_bits_vs_free": _cmp(
                [r["ctx_best_total_interface_bits"] for r in records],
                [r["free_best_total_interface_bits"] for r in records],
            ),
            "ctx_best_stored_plus_stream_vs_free": _cmp(
                [r["ctx_best_stored_plus_stream_bits"] for r in records],
                [r["free_best_stored_plus_stream_bits"] for r in records],
            ),
            "ctx_best_total_interface_bits_vs_full_observation": _cmp(
                [r["ctx_best_total_interface_bits"] for r in records],
                [r["ctx_full_total_interface_bits"] for r in records],
            ),
            "ctx_best_stored_plus_stream_vs_full_observation": _cmp(
                [r["ctx_best_stored_plus_stream_bits"] for r in records],
                [r["ctx_full_observation_stream_bits"] + r["ctx_full_total_interface_bits"] for r in records],
            ),
        },
        "preprocessing": {
            "ctx_ring_cell_evals_total": sum(r["ctx_ring_cell_rule_evals"] for r in records),
            "free_cell_evals_total": sum(r["free_cell_rule_evals"] for r in records),
            "ctx_ring_trajectory_entries_total": sum(r["ctx_ring_trajectory_entries"] for r in records),
            "free_trajectory_entries_total": sum(r["free_trajectory_entries"] for r in records),
            "cases_ctx_preproc_lt_free": sum(
                1 for r in records if r["ctx_ring_cell_rule_evals"] < r["free_cell_rule_evals"]
            ),
            "cases_ctx_preproc_gt_free": sum(
                1 for r in records if r["ctx_ring_cell_rule_evals"] > r["free_cell_rule_evals"]
            ),
        },
        "full_behavior_baseline": {
            "full_sensor_count": w,
            "full_behavior_state_bits": w,
            "full_observation_stream_bits_per_window": w * (h + 1),
            "note": "observing all w block cells over 0..h identifies x^0; minimal behavior state for x^0 is w bits",
        },
        "static_mpo_baseline_groups": _group_ambiguity(
            records, w, h, static_catalog, mpo_catalog,
            "ctx_min_sensors", "sensor_gain_vs_free",
        ),
    }
    cols = [
        "rule", "ctx_min_sensors", "ctx_optimal_masks", "free_min_sensors",
        "free_optimal_masks", "ctx_greedy_overlap_cost", "ctx_greedy_signatures_cost",
        "free_greedy_overlap_cost", "free_greedy_signatures_cost",
        "linear_ctx_min_sensors", "linear_free_min_sensors", "linear_defined",
        "ctx_best_decoder_bits", "free_best_decoder_bits",
        "ctx_best_total_interface_bits", "free_best_total_interface_bits",
        "ctx_full_total_interface_bits", "ctx_full_observation_stream_bits",
        "ctx_ring_cell_rule_evals", "free_cell_rule_evals",
    ]
    rows = [[r[c] for c in cols] for r in records]
    gain_examples = [
        {c: r[c] for c in cols + ["ctx_best_observation_stream_bits", "free_best_observation_stream_bits"]}
        for r in records
        if r["ctx_min_sensors"] < r["free_min_sensors"]
    ][:6]
    greedy_examples = [
        {c: r[c] for c in cols}
        for r in records
        if r["ctx_greedy_overlap_suboptimal"] or r["ctx_greedy_signatures_suboptimal"]
        or r["free_greedy_overlap_suboptimal"] or r["free_greedy_signatures_suboptimal"]
    ][:6]
    return {
        "w": w, "h": h, "N": N,
        "rule_sample": "all256" if len(rules) == 256 else "held_out_sample",
        "summary": agg,
        "per_rule_columns": cols,
        "per_rule_rows": rows,
        "first_gain_examples": gain_examples,
        "greedy_suboptimal_examples": greedy_examples,
        "verification": {
            "masks_verified_trajectories": ver_checks,
            "errors": ver_errors,
            "ring_trajectories_enumerated": sum(r["ctx_ring_initial_states"] for r in records),
        },
    }


ACTUATOR_SPECS = [
    # (w, h, N, contextual_env_kinds, rule_sample_or_None)
    (2, 3, 4, ("ring", "ring_ext0"), None),
    (3, 2, 4, ("ring", "ring_ext0"), None),
    (3, 3, 5, ("ring",), None),
    (4, 2, 5, ("ring",), None),
    (4, 3, 6, ("ring",), HELD_OUT_RULE_SAMPLE),
]


def _actuator_row(
    rule: int, w: int, h: int, N: int, env_kind: str, cache: ActuatorCache,
    brute_limit: int = 64
) -> dict:
    init_st = [0]
    env = _make_env(rule, w, h, N, env_kind)
    free_env = base.free_environment(h)
    ctx_search = cache.get(rule, w, h, env["B"], init_st, target=0)
    free_search = cache.get(rule, w, h, free_env["B"], init_st, target=0)
    ctx_opt = ctx_search["optimal_masks"]
    free_opt = free_search["optimal_masks"]
    ctx_plan_accts = [
        core.actuator_plan_accounting(ctx_search, w, h, m, env["B"], init_st, env, True)
        for m in ctx_opt
    ]
    free_plan_accts = [
        core.actuator_plan_accounting(free_search, w, h, m, free_env["B"], init_st, free_env, False)
        for m in free_opt
    ]
    ctx_best_plan = min(ctx_plan_accts, key=lambda a: (a["total_description_bits"], a["actuator_count"], a["mask"]))
    free_best_plan = min(free_plan_accts, key=lambda a: (a["total_description_bits"], a["actuator_count"], a["mask"]))
    full_mask = (1 << w) - 1
    full_plan = core.actuator_plan_accounting(
        ctx_search, w, h, full_mask, env["B"], init_st, env, True
    )
    lin_ctx = core.linear_actuator_criterion_min(rule, w, h, env["B"], init_st, target=0)
    lin_free = core.linear_actuator_criterion_min(rule, w, h, free_env["B"], init_st, target=0)
    lin_ctx_match = None
    lin_free_match = None
    if lin_ctx is not None and lin_ctx["exact_for_affine_alphabet_subspaces"]:
        lin_ctx_match = lin_ctx["min_actuators"] == ctx_search["exact_min_actuator_count"]
        if not lin_ctx_match:
            raise AssertionError(
                f"linear actuator mismatch ctx r={rule} w={w} h={h} env={env_kind}: "
                f"{ctx_search['exact_min_actuator_count']} vs {lin_ctx['min_actuators']}"
            )
    if lin_free is not None and lin_free["exact_for_affine_alphabet_subspaces"]:
        lin_free_match = lin_free["min_actuators"] == free_search["exact_min_actuator_count"]
        if not lin_free_match:
            raise AssertionError(
                f"linear actuator mismatch free r={rule} w={w} h={h}: "
                f"{free_search['exact_min_actuator_count']} vs {lin_free['min_actuators']}"
            )
    # Independent brute-force verification when enumeration is small.
    brute_checked = 0
    brute_ok = True
    if ctx_search["exact_min_actuator_count"] is not None and ctx_opt:
        mask0 = ctx_opt[0]
        k = mask0.bit_count()
        if (1 << (h * k)) <= brute_limit:
            v = core.verify_actuator_mask_bruteforce(
                rule, w, h, env["B"], init_st, mask0, target=0
            )
            brute_checked += 1
            if not v["ok"]:
                brute_ok = False
                raise AssertionError(f"actuator brute-force failed ctx r={rule} {v}")
    if free_search["exact_min_actuator_count"] is not None and free_opt:
        mask0 = free_opt[0]
        k = mask0.bit_count()
        if (1 << (h * k)) <= brute_limit:
            v = core.verify_actuator_mask_bruteforce(
                rule, w, h, free_env["B"], init_st, mask0, target=0
            )
            brute_checked += 1
            if not v["ok"]:
                brute_ok = False
                raise AssertionError(f"actuator brute-force failed free r={rule} {v}")
    ctx_min = ctx_search["exact_min_actuator_count"]
    free_min = free_search["exact_min_actuator_count"]
    ctx_B_profile = tuple(len(bt) for bt in env["B"])
    return {
        "rule": rule,
        "ctx_env_kind": env_kind,
        "ctx_B_sizes": list(ctx_B_profile),
        "ctx_min_actuators": ctx_min,
        "actuator_gain_vs_free": (
            ctx_min - free_min
            if ctx_min is not None and free_min is not None
            else 0
        ),
        "ctx_optimal_masks": ctx_opt,
        "ctx_greedy_coverage_cost": ctx_search["greedy_coverage"]["cost"],
        "ctx_greedy_coverage_suboptimal": int(ctx_search["greedy_coverage"]["suboptimal"]),
        "ctx_greedy_failing_cost": ctx_search["greedy_failing_words"]["cost"],
        "ctx_greedy_failing_suboptimal": int(ctx_search["greedy_failing_words"]["suboptimal"]),
        "free_min_actuators": free_min,
        "free_optimal_masks": free_opt,
        "free_greedy_coverage_cost": free_search["greedy_coverage"]["cost"],
        "free_greedy_coverage_suboptimal": int(free_search["greedy_coverage"]["suboptimal"]),
        "free_greedy_failing_cost": free_search["greedy_failing_words"]["cost"],
        "free_greedy_failing_suboptimal": int(free_search["greedy_failing_words"]["suboptimal"]),
        "ctx_zero_mask_feasible": int(ctx_search["zero_mask_evaluation"]["feasible"]),
        "free_zero_mask_feasible": int(free_search["zero_mask_evaluation"]["feasible"]),
        "linear_ctx_min_actuators": lin_ctx["min_actuators"] if lin_ctx else None,
        "linear_free_min_actuators": lin_free["min_actuators"] if lin_free else None,
        "linear_ctx_exact_alphabet": None if lin_ctx is None else int(lin_ctx["exact_for_affine_alphabet_subspaces"]),
        "linear_ctx_match": None if lin_ctx_match is None else int(lin_ctx_match),
        "linear_free_match": None if lin_free_match is None else int(lin_free_match),
        "linear_defined": int(lin_ctx is not None),
        "ctx_best_plan_mask": ctx_best_plan["mask"],
        "ctx_mask_configuration_bits": ctx_best_plan["mask_configuration_bits"],
        "ctx_plan_table_bits": ctx_best_plan["plan_table_bits"],
        "ctx_interface_table_bits": ctx_best_plan["interface_table_bits"],
        "ctx_plan_total_description_bits": ctx_best_plan["total_description_bits"],
        "ctx_plan_preprocessing_dp_checks": ctx_best_plan["preprocessing_dp_state_word_checks"],
        "free_best_plan_mask": free_best_plan["mask"],
        "free_plan_table_bits": free_best_plan["plan_table_bits"],
        "free_plan_total_description_bits": free_best_plan["total_description_bits"],
        "full_actuation_count": w,
        "full_actuation_plan_total_description_bits": full_plan["total_description_bits"],
        "ctx_min_lt_full_actuation": int(ctx_min is not None and ctx_min < w),
        "ctx_plan_total_lt_full_actuation_plan_total": int(
            ctx_best_plan["total_description_bits"] < full_plan["total_description_bits"]
        ),
        "ctx_plan_total_lt_free_plan_total": int(
            ctx_best_plan["total_description_bits"] < free_best_plan["total_description_bits"]
        ),
        "ctx_search_dp_checks": ctx_search["preprocessing"]["dp_state_word_checks_total_search"],
        "ctx_block_step_table_cell_evals": ctx_search["preprocessing"]["block_step_table_cell_evals"],
        "brute_verified_masks": brute_checked,
        "brute_ok": int(brute_ok),
    }


def _actuator_sweep(w: int, h: int, N: int, env_kind: str, rules: Sequence[int],
                    actuator_cache: ActuatorCache, static_catalog: dict,
                    mpo_catalog: dict) -> dict:
    records = [
        _actuator_row(rule, w, h, N, env_kind, actuator_cache)
        for rule in rules
    ]
    ctx_min = [r["ctx_min_actuators"] for r in records]
    free_min = [r["free_min_actuators"] for r in records]
    affine_records = [r for r in records if r["linear_defined"]]
    agg = {
        "n_rules": len(records),
        "ctx_min_vs_free_min": _cmp(ctx_min, free_min),
        "ctx_min_distribution": _distribution(ctx_min),
        "free_min_distribution": _distribution(free_min),
        "ctx_min_vs_full_actuation_baseline": {
            "lt": sum(1 for k in ctx_min if k < w),
            "eq": sum(1 for k in ctx_min if k == w),
            "gt": sum(1 for k in ctx_min if k > w),
        },
        "zero_mask_feasible": {
            "ctx": sum(r["ctx_zero_mask_feasible"] for r in records),
            "free": sum(r["free_zero_mask_feasible"] for r in records),
        },
        "greedy": {
            "ctx_coverage_suboptimal": sum(r["ctx_greedy_coverage_suboptimal"] for r in records),
            "ctx_failing_suboptimal": sum(r["ctx_greedy_failing_suboptimal"] for r in records),
            "free_coverage_suboptimal": sum(r["free_greedy_coverage_suboptimal"] for r in records),
            "free_failing_suboptimal": sum(r["free_greedy_failing_suboptimal"] for r in records),
        },
        "linear_controllability_rank": {
            "affine_n": len(affine_records),
            "ctx_linear_matches_exact": sum(
                1 for r in affine_records if r["linear_ctx_match"] == 1
            ),
            "free_linear_matches_exact": sum(
                1 for r in affine_records if r["linear_free_match"] == 1
            ),
            "ctx_non_affine_alphabet_cases": sum(
                1 for r in affine_records if r["linear_ctx_exact_alphabet"] == 0
            ),
            "nonlinear_n": len(records) - len(affine_records),
        },
        "plan_table_accounting": {
            "ctx_plan_total_lt_free_plan_total": sum(
                r["ctx_plan_total_lt_free_plan_total"] for r in records
            ),
            "ctx_plan_total_eq_free_plan_total": sum(
                1 for r in records
                if r["ctx_plan_total_description_bits"] == r["free_plan_total_description_bits"]
            ),
            "ctx_plan_total_gt_free_plan_total": sum(
                1 for r in records
                if r["ctx_plan_total_description_bits"] > r["free_plan_total_description_bits"]
            ),
            "ctx_plan_total_lt_full_actuation_plan_total": sum(
                r["ctx_plan_total_lt_full_actuation_plan_total"] for r in records
            ),
            "ctx_plan_table_bits_vs_free": _cmp(
                [r["ctx_plan_table_bits"] for r in records],
                [r["free_plan_table_bits"] for r in records],
            ),
            "ctx_plan_total_description_bits_vs_free": _cmp(
                [r["ctx_plan_total_description_bits"] for r in records],
                [r["free_plan_total_description_bits"] for r in records],
            ),
            "note": "clairvoyant open-loop plan table stores one h-step control word per (x0, boundary word); separate from actuator count and from causal feedback policy storage",
        },
        "preprocessing": {
            "ctx_dp_checks_total": sum(r["ctx_search_dp_checks"] for r in records),
            "ctx_block_step_table_cell_evals_total": sum(
                r["ctx_block_step_table_cell_evals"] for r in records
            ),
        },
        "ctx_B_profile_distribution": _distribution_json(
            [r["ctx_B_sizes"] for r in records]
        ),
        "static_mpo_baseline_groups": _group_ambiguity(
            records, w, h, static_catalog, mpo_catalog,
            "ctx_min_actuators", "actuator_gain_vs_free",
        ),
        "verification": {
            "brute_force_masks_verified": sum(r["brute_verified_masks"] for r in records),
            "brute_force_errors": sum(1 for r in records if not r["brute_ok"]),
            "brute_force_threshold_control_words": 64,
        },
    }
    cols = [
        "rule", "ctx_min_actuators", "ctx_optimal_masks", "free_min_actuators",
        "free_optimal_masks", "ctx_greedy_coverage_cost", "ctx_greedy_failing_cost",
        "free_greedy_coverage_cost", "free_greedy_failing_cost",
        "linear_ctx_min_actuators", "linear_free_min_actuators", "linear_defined",
        "ctx_mask_configuration_bits", "ctx_plan_table_bits", "ctx_interface_table_bits",
        "ctx_plan_total_description_bits", "free_plan_table_bits",
        "free_plan_total_description_bits", "full_actuation_plan_total_description_bits",
        "ctx_search_dp_checks", "brute_verified_masks",
    ]
    rows = [[r[c] for c in cols] for r in records]
    gain_examples = [
        {c: r[c] for c in cols + ["ctx_B_sizes", "ctx_best_plan_mask", "free_best_plan_mask"]}
        for r in records
        if r["ctx_min_actuators"] is not None and r["free_min_actuators"] is not None
        and r["ctx_min_actuators"] < r["free_min_actuators"]
    ][:6]
    greedy_examples = [
        {c: r[c] for c in cols + ["ctx_B_sizes"]}
        for r in records
        if r["ctx_greedy_coverage_suboptimal"] or r["ctx_greedy_failing_suboptimal"]
        or r["free_greedy_coverage_suboptimal"] or r["free_greedy_failing_suboptimal"]
    ][:6]
    return {
        "w": w, "h": h, "N": N, "env_kind": env_kind,
        "rule_sample": "all256" if len(rules) == 256 else "held_out_sample",
        "summary": agg,
        "per_rule_columns": cols,
        "per_rule_rows": rows,
        "first_gain_examples": gain_examples,
        "greedy_suboptimal_examples": greedy_examples,
    }


def run_task2(static_catalog: dict, mpo_catalog: dict,
              actuator_cache: ActuatorCache) -> dict:
    sensor_sweeps = []
    for w, h, N, rule_sample in SENSOR_SPECS:
        rules = list(range(256)) if rule_sample is None else list(rule_sample)
        sensor_sweeps.append(_sensor_sweep(w, h, N, rules, static_catalog, mpo_catalog))
    actuator_sweeps = []
    for w, h, N, env_kinds, rule_sample in ACTUATOR_SPECS:
        rules = list(range(256)) if rule_sample is None else list(rule_sample)
        for env_kind in env_kinds:
            actuator_sweeps.append(
                _actuator_sweep(w, h, N, env_kind, rules, actuator_cache,
                                static_catalog, mpo_catalog)
            )
    return {
        "sensor": {
            "definition": {
                "task": "identify block initial state x^0 from passive traces of selected block-cell sensor locations observed at times 0..h inclusive",
                "contextual_correctness": "signature sets for distinct x^0 disjoint over all 2^N ring trajectories from all initial ring states",
                "uncontextual_correctness": "signature sets for distinct x^0 disjoint over open-block trajectories with all 4^h boundary words",
                "cost_units": {
                    "sensor_count": "one location trace charged once over the window",
                    "mask_configuration_bits": "w-bit sensor location mask",
                    "decoder_table_bits": "distinct_signatures * w to map observed signature to x^0",
                    "observation_stream_bits_per_window": "k*(h+1) observed cell-time bits",
                    "preprocessing": "enumerated trajectories and local cell rule evaluations counted separately",
                },
                "baselines": [
                    "full observation of all w block cells (w sensors, w-bit behavior state)",
                    "uncontextual free-boundary exact sensor minimization",
                    "exact GF(2) linear observability rank for affine rules (contextual ring and free block)",
                    "greedy grouped-cover baselines",
                    "static cut/g/MPO signatures",
                ],
            },
            "sweeps": sensor_sweeps,
            "sensor_linear_rank_affine_note": "for affine homogeneous rules the rank difference condition is exact for the declared observation window; nonlinear rules have no linear rank baseline",
        },
        "actuator": {
            "definition": {
                "task": "choose minimum pin-actuator locations on block cells so that from every declared initial block state and every boundary word in the declared layer alphabet, some control word drives the block to target state 0 by horizon h",
                "contextual_environment": "declared layer alphabet schedule B_t obtained from the named ring/ring_ext0 environment reachability closure (robust boundary alphabet; actuator feedback on endpoints is not re-coupled into the exterior)",
                "uncontextual_baseline": "free boundary alphabet B_t = {0,1,2,3} at every layer",
                "cost_units": {
                    "actuator_count": "one pinned block-cell location charged once",
                    "mask_configuration_bits": "w-bit actuator location mask",
                    "plan_table_bits": "n_initial * n_boundary_words * h * k for an open-loop clairvoyant plan table mapping (x^0, boundary word) to control words",
                    "interface_table_bits": "declared environment interface design table charged to contextual mode only",
                    "preprocessing": "backward DP state-word checks and block-step table cell evals counted separately",
                    "runtime": "one plan-table lookup per step and k control bits per step; zero block cell evals per step",
                },
                "baselines": [
                    "uncontextual free-boundary exact actuator minimization",
                    "full actuation of all w block cells",
                    "greedy coverage and greedy failing-word baselines",
                    "affine linear controllability span criterion",
                    "static cut/g/MPO signatures",
                ],
            },
            "sweeps": actuator_sweeps,
        },
    }


# ---------------------------------------------------------------------------
# Task 3 -- retained-state and placement/partition choice h=2/3
# ---------------------------------------------------------------------------


MODE_CONFIGS = [
    # (w, h, N, init_mode, final, env_kind)
    (2, 3, 4, "block_zero_ext_all", False, "ring"),
    (2, 3, 4, "block_zero_ext_all", True, "ring"),
    (3, 3, 5, "block_zero_ext_all", True, "ring"),
    (3, 3, 4, "block_zero_ext_all", True, "ring"),
    (3, 2, 5, "all", False, "ring"),
    (3, 3, 5, "block_zero_ext_all", True, "fixed0"),
]

MODE_NAMES = [
    "full_on_the_fly",
    "full_with_env_table",
    "uncontextual_quotient",
    "contextual_quotient",
    "minimal_task_machine",
    "uncontextual_response_function_table",
    "response_function_table",
]


def _mode_record(cache: AnalysisCache, rule: int, w: int, h: int, N: int,
                 init_mode: str, final: bool, env_kind: str) -> dict:
    init_st = _init_states(init_mode, w)
    env = _make_env(rule, w, h, N, env_kind)
    free_env = base.free_environment(h)
    entry = cache.get(rule, w, h, env["B"], init_st, final)
    free_entry = cache.get(rule, w, h, free_env["B"], init_st, final)
    if env["kind"] == "ring":
        vc = base.verify_coupled_ring(entry["quot"], env)
        cache.checks["coupled_checks"] += vc["coupled_checks"]
        if not vc["ok"]:
            cache.checks["errors"] += 1
            raise AssertionError(f"mode coupled verification failed r={rule}: {vc}")
    modes = core.retained_state_mode_costs(
        entry["quot"], env, free_entry["quot"], free_env,
        entry["response"], free_entry["response"],
    )
    machine_tie = all(
        modes["minimal_task_machine"][k] == modes["contextual_quotient"][k]
        for k in (
            "persistent_bits", "persistent_memory_bits", "transition_bits",
            "terminal_output_table_bits", "transition_output_bits",
            "initialization_encoder_bits", "encoder_table_bits",
            "interface_table_bits", "runtime_stored_bits",
            "full_description_bits", "preprocessing_cell_evals",
        )
    )
    return {
        "rule": rule,
        "class_counts_ctx": list(entry["quot"]["class_counts"]),
        "class_counts_free": list(free_entry["quot"]["class_counts"]),
        "response_baseline_matches": int(entry["compare"]["matches"]),
        "minimal_task_machine_ties_ctx": int(machine_tie),
        "modes": modes,
    }


def _mode_criterion_summary(records: List[dict], criterion: str) -> dict:
    winner_counts: Dict[str, int] = {}
    comparisons = {
        "contextual_vs_uncontextual": {"lt": 0, "eq": 0, "gt": 0},
        "contextual_vs_full_on_the_fly": {"lt": 0, "eq": 0, "gt": 0},
        "contextual_vs_full_with_env_table": {"lt": 0, "eq": 0, "gt": 0},
        "contextual_vs_minimal_task_machine": {"lt": 0, "eq": 0, "gt": 0},
        "contextual_vs_response_function_table": {"lt": 0, "eq": 0, "gt": 0},
        "contextual_vs_uncontextual_response_function_table": {"lt": 0, "eq": 0, "gt": 0},
        "contextual_vs_best_noncontextual": {"lt": 0, "eq": 0, "gt": 0},
    }
    for rec in records:
        vals = {m: rec["modes"][m][criterion] for m in MODE_NAMES}
        min_val = min(vals.values())
        winners = sorted(m for m, v in vals.items() if v == min_val)
        key = "+".join(winners)
        winner_counts[key] = winner_counts.get(key, 0) + 1
        c = vals["contextual_quotient"]
        pairs = [
            ("contextual_vs_uncontextual", vals["uncontextual_quotient"]),
            ("contextual_vs_full_on_the_fly", vals["full_on_the_fly"]),
            ("contextual_vs_full_with_env_table", vals["full_with_env_table"]),
            ("contextual_vs_minimal_task_machine", vals["minimal_task_machine"]),
            ("contextual_vs_response_function_table", vals["response_function_table"]),
            ("contextual_vs_uncontextual_response_function_table", vals["uncontextual_response_function_table"]),
            (
                "contextual_vs_best_noncontextual",
                min(
                    vals["uncontextual_quotient"],
                    vals["full_on_the_fly"],
                    vals["full_with_env_table"],
                    vals["response_function_table"],
                    vals["uncontextual_response_function_table"],
                ),
            ),
        ]
        for name, other in pairs:
            if c < other:
                comparisons[name]["lt"] += 1
            elif c == other:
                comparisons[name]["eq"] += 1
            else:
                comparisons[name]["gt"] += 1
    return {
        "winner_counts": dict(sorted(winner_counts.items())),
        "comparisons": comparisons,
    }


def run_task3(cache: AnalysisCache, actuator_cache: ActuatorCache,
              static_catalog: dict, mpo_catalog: dict) -> dict:
    # --- 3a: retained-state mode choice panels ---
    mode_sweeps = []
    criteria = [
        "persistent_memory_bits",
        "transition_output_bits",
        "encoder_table_bits",
        "interface_table_bits",
        "runtime_stored_bits",
        "full_description_bits",
    ]
    for w, h, N, init_mode, final, env_kind in MODE_CONFIGS:
        records = [
            _mode_record(cache, rule, w, h, N, init_mode, final, env_kind)
            for rule in range(256)
        ]
        criterion_summaries = {
            crit: _mode_criterion_summary(records, crit) for crit in criteria
        }
        preprocessing_totals = {
            m: sum(r["modes"][m]["preprocessing_cell_evals"] for r in records)
            for m in MODE_NAMES
        }
        agg = {
            "n_rules": len(records),
            "criteria": criterion_summaries,
            "minimal_task_machine_ties_ctx": sum(
                r["minimal_task_machine_ties_ctx"] for r in records
            ),
            "response_baseline_matches": sum(r["response_baseline_matches"] for r in records),
            "preprocessing_cell_evals_totals": preprocessing_totals,
            "runtime_per_step": {
                "full_on_the_fly_block_cell_evals": w,
                "full_with_env_table_lookups": 1,
                "uncontextual_quotient_lookups": 1,
                "contextual_quotient_lookups": 1,
                "minimal_task_machine_lookups": 1,
                "response_function_table_full_transcript_lookup_per_trajectory": 1,
                "quotient_cell_evals": 0,
            },
            "note": "units are separate: persistent bits, table bits, encoder/interface bits, preprocessing cell evals, runtime lookups/cell evals are reported independently and never converted into each other",
        }
        cols = [
            "rule", "ctx_persistent_memory_bits", "free_persistent_memory_bits",
            "full_persistent_memory_bits", "ctx_transition_output_bits",
            "free_transition_output_bits", "ctx_encoder_table_bits",
            "free_encoder_table_bits", "ctx_interface_table_bits",
            "ctx_runtime_stored_bits", "free_runtime_stored_bits",
            "full_on_the_fly_runtime_stored_bits", "ctx_full_description_bits",
            "free_full_description_bits", "full_on_the_fly_full_description_bits",
            "minimal_task_machine_full_description_bits",
            "response_function_table_full_description_bits",
            "ctx_preprocessing_cell_evals", "free_preprocessing_cell_evals",
        ]
        rows = []
        for rec in records:
            m = rec["modes"]
            rows.append([
                rec["rule"],
                m["contextual_quotient"]["persistent_memory_bits"],
                m["uncontextual_quotient"]["persistent_memory_bits"],
                m["full_on_the_fly"]["persistent_memory_bits"],
                m["contextual_quotient"]["transition_output_bits"],
                m["uncontextual_quotient"]["transition_output_bits"],
                m["contextual_quotient"]["encoder_table_bits"],
                m["uncontextual_quotient"]["encoder_table_bits"],
                m["contextual_quotient"]["interface_table_bits"],
                m["contextual_quotient"]["runtime_stored_bits"],
                m["uncontextual_quotient"]["runtime_stored_bits"],
                m["full_on_the_fly"]["runtime_stored_bits"],
                m["contextual_quotient"]["full_description_bits"],
                m["uncontextual_quotient"]["full_description_bits"],
                m["full_on_the_fly"]["full_description_bits"],
                m["minimal_task_machine"]["full_description_bits"],
                m["response_function_table"]["full_description_bits"],
                m["contextual_quotient"]["preprocessing_cell_evals"],
                m["uncontextual_quotient"]["preprocessing_cell_evals"],
            ])
        held_out_sample = []
        for rec in records:
            if rec["rule"] in set(HELD_OUT_RULE_SAMPLE):
                held_out_sample.append({
                    "rule": rec["rule"],
                    "ctx_class_counts": rec["class_counts_ctx"],
                    "free_class_counts": rec["class_counts_free"],
                    "minimal_task_machine_ties_ctx": rec["minimal_task_machine_ties_ctx"],
                    "modes": {
                        m: {
                            "persistent_memory_bits": rec["modes"][m]["persistent_memory_bits"],
                            "transition_output_bits": rec["modes"][m]["transition_output_bits"],
                            "encoder_table_bits": rec["modes"][m]["encoder_table_bits"],
                            "interface_table_bits": rec["modes"][m]["interface_table_bits"],
                            "runtime_stored_bits": rec["modes"][m]["runtime_stored_bits"],
                            "full_description_bits": rec["modes"][m]["full_description_bits"],
                            "preprocessing_cell_evals": rec["modes"][m]["preprocessing_cell_evals"],
                        }
                        for m in MODE_NAMES
                    },
                })
        mode_sweeps.append({
            "w": w, "h": h, "N": N, "init_mode": init_mode,
            "final_interior": final, "env_kind": env_kind,
            "summary": agg,
            "per_rule_columns": cols,
            "per_rule_rows": rows,
            "held_out_sample": held_out_sample,
        })

    # --- 3b: heterogeneous placement choice at h=3 ---
    def make_rings(seed: int, constant_prob: float, n_rings: int, N: int):
        rng = random.Random(seed)
        rings = []
        for _ in range(n_rings):
            cr = []
            for _ in range(N):
                if rng.random() < constant_prob:
                    cr.append(rng.choice([0, 255]))
                else:
                    cr.append(rng.randrange(256))
            rings.append(cr)
        return rings

    placement_panels = {
        "uniform_seed": make_rings(SEED_UNIFORM_PANEL, 0.0, RING_PANEL_RINGS, 5),
        "constant_mixed_seed": make_rings(SEED_CONSTANT_PANEL, 0.4, RING_PANEL_RINGS, 5),
    }
    placement_out = {}
    for panel_name, rings in placement_panels.items():
        cases = []
        verify_checks = 0
        verify_errors = 0
        for ring_index, cr in enumerate(rings):
            N = len(cr)
            w, h = 2, 3
            for init_mode in ("block_zero_ext_all", "all"):
                for final in (False, True):
                    init_st = _init_states(init_mode, w)
                    candidates = []
                    for pos in range(N):
                        block_positions = [(pos + i) % N for i in range(w)]
                        block_rules = [cr[p] for p in block_positions]
                        env = base.ring_environment(cr, block_positions, h, init_q_states=None)
                        free_env = base.free_environment(h)
                        entry = cache.get(block_rules, w, h, env["B"], init_st, final)
                        free_entry = cache.get(block_rules, w, h, free_env["B"], init_st, final)
                        vc = base.verify_coupled_ring(entry["quot"], env)
                        verify_checks += vc["coupled_checks"]
                        if not vc["ok"]:
                            verify_errors += 1
                            raise AssertionError(
                                f"placement coupled verification failed {panel_name} "
                                f"{ring_index} {pos}: {vc}"
                            )
                        modes = core.retained_state_mode_costs(
                            entry["quot"], env, free_entry["quot"], free_env,
                            entry["response"], free_entry["response"],
                        )
                        ctx_m = modes["contextual_quotient"]
                        free_m = modes["uncontextual_quotient"]
                        candidates.append({
                            "pos": pos,
                            "block_positions": block_positions,
                            "block_rules": block_rules,
                            "env_B": [list(bt) for bt in env["B"]],
                            "env_state_bits": env["env_state_bits"],
                            "env_interface_table_bits": env["interface_table_bits"],
                            "ctx_persistent_memory_bits": ctx_m["persistent_memory_bits"],
                            "ctx_transition_output_bits": ctx_m["transition_output_bits"],
                            "ctx_encoder_table_bits": ctx_m["encoder_table_bits"],
                            "ctx_interface_table_bits": ctx_m["interface_table_bits"],
                            "ctx_runtime_stored_bits": ctx_m["runtime_stored_bits"],
                            "ctx_full_description_bits": ctx_m["full_description_bits"],
                            "free_persistent_memory_bits": free_m["persistent_memory_bits"],
                            "free_transition_output_bits": free_m["transition_output_bits"],
                            "free_encoder_table_bits": free_m["encoder_table_bits"],
                            "free_runtime_stored_bits": free_m["runtime_stored_bits"],
                            "free_full_description_bits": free_m["full_description_bits"],
                            "minimal_task_machine_full_description_bits": modes["minimal_task_machine"]["full_description_bits"],
                            "response_function_table_full_description_bits": modes["response_function_table"]["full_description_bits"],
                            "full_on_the_fly_total_bits": modes["full_on_the_fly"]["full_description_bits"],
                            "ctx_preprocessing_cell_evals": ctx_m["preprocessing_cell_evals"] + ctx_m["environment_preprocessing_cell_evals"],
                            "free_preprocessing_cell_evals": free_m["preprocessing_cell_evals"],
                        })
                    criteria_map = {
                        "persistent_memory": (
                            "ctx_persistent_memory_bits", "free_persistent_memory_bits"
                        ),
                        "transition_output_bits": (
                            "ctx_transition_output_bits", "free_transition_output_bits"
                        ),
                        "runtime_stored_bits": (
                            "ctx_runtime_stored_bits", "free_runtime_stored_bits"
                        ),
                        "full_description_with_interface": (
                            "ctx_full_description_bits", "free_full_description_bits"
                        ),
                    }
                    case = {
                        "ring_index": ring_index,
                        "cell_rules": list(cr),
                        "init_mode": init_mode,
                        "final_interior": final,
                        "candidates": candidates,
                    }
                    for cname, (ctx_field, free_field) in criteria_map.items():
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
                            "free_choice_regret_best": min(free_c_costs) - min_ctx,
                            "free_choice_regret_worst": max(free_c_costs) - min_ctx,
                        }
                    full_total = candidates[0]["full_on_the_fly_total_bits"]
                    case["full_on_the_fly_total_bits"] = full_total
                    case["ctx_full_description_min_lt_full_on_the_fly"] = (
                        min(c["ctx_full_description_bits"] for c in candidates) < full_total
                    )
                    cases.append(case)
        panel_summary = {"n_cases": len(cases), "n_rings": len(rings)}
        for cname in (
            "persistent_memory", "transition_output_bits",
            "runtime_stored_bits", "full_description_with_interface",
        ):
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
                    "total_positive_bits": sum(
                        x["free_choice_regret_best"] for x in cs if x["free_choice_regret_best"] > 0
                    ),
                },
                "free_choice_regret_worst": {
                    "positive": sum(1 for x in cs if x["free_choice_regret_worst"] > 0),
                    "zero": sum(1 for x in cs if x["free_choice_regret_worst"] == 0),
                    "total_positive_bits": sum(
                        x["free_choice_regret_worst"] for x in cs if x["free_choice_regret_worst"] > 0
                    ),
                },
            }
        panel_summary["cases_ctx_full_description_min_lt_full_on_the_fly"] = sum(
            1 for c in cases if c["ctx_full_description_min_lt_full_on_the_fly"]
        )
        panel_summary["verification_coupled_checks"] = verify_checks
        panel_summary["verification_errors"] = verify_errors
        detail_examples = []
        for case in cases:
            r = case["runtime_stored_bits"]
            if (
                r["argmin_disjoint"] or r["ctx_min_lt_free_min"]
                or r["ctx_breaks_free_tie"]
                or case["full_description_with_interface"]["argmin_disjoint"]
            ):
                detail_examples.append(case)
            if len(detail_examples) >= 4:
                break
        placement_out[panel_name] = {
            "seed": SEED_UNIFORM_PANEL if panel_name == "uniform_seed" else SEED_CONSTANT_PANEL,
            "constant_probability": 0.0 if panel_name == "uniform_seed" else 0.4,
            "summary": panel_summary,
            "examples": detail_examples,
        }

    # --- 3c: homogeneous partition choice at h=3 on held-out rules ---
    partitions = [(4, 1), (3, 2), (3, 1, 1), (2, 2, 1)]
    N = 5
    h = 3
    part_records = []
    for rule in HELD_OUT_RULE_SAMPLE:
        for final in (False, True):
            per_partition = []
            for part in partitions:
                sums = {
                    "ctx_persistent_bits_sum": 0,
                    "free_persistent_bits_sum": 0,
                    "ctx_block_full_region_bits_sum": 0,
                    "free_block_full_region_bits_sum": 0,
                    "ctx_block_runtime_region_bits_sum": 0,
                    "free_block_runtime_region_bits_sum": 0,
                    "ctx_interface_table_bits_sum": 0,
                    "ctx_response_table_bits_sum": 0,
                }
                for width in part:
                    env = base.ring_environment(
                        [rule] * N, list(range(width)), h, init_q_states=None
                    )
                    free_env = base.free_environment(h)
                    entry = cache.get(rule, width, h, env["B"], [0], final)
                    free_entry = cache.get(rule, width, h, free_env["B"], [0], final)
                    modes = core.retained_state_mode_costs(
                        entry["quot"], env, free_entry["quot"], free_env,
                        entry["response"], free_entry["response"],
                    )
                    cm = modes["contextual_quotient"]
                    fm = modes["uncontextual_quotient"]
                    sums["ctx_persistent_bits_sum"] += cm["persistent_bits"]
                    sums["free_persistent_bits_sum"] += fm["persistent_bits"]
                    sums["ctx_block_full_region_bits_sum"] += (
                        cm["persistent_bits"] + cm["transition_output_bits"] + cm["encoder_table_bits"]
                    )
                    sums["free_block_full_region_bits_sum"] += (
                        fm["persistent_bits"] + fm["transition_output_bits"] + fm["encoder_table_bits"]
                    )
                    sums["ctx_block_runtime_region_bits_sum"] += (
                        cm["persistent_bits"] + cm["transition_output_bits"] + cm["initialization_encoder_bits"]
                    )
                    sums["free_block_runtime_region_bits_sum"] += (
                        fm["persistent_bits"] + fm["transition_output_bits"] + fm["initialization_encoder_bits"]
                    )
                    sums["ctx_interface_table_bits_sum"] += cm["interface_table_bits"]
                    sums["ctx_response_table_bits_sum"] += (
                        modes["response_function_table"]["full_description_bits"]
                    )
                per_partition.append({
                    "partition": list(part),
                    **sums,
                    "ctx_block_full_region_bits_with_interface": (
                        sums["ctx_block_full_region_bits_sum"]
                        + sums["ctx_interface_table_bits_sum"]
                    ),
                    "free_block_full_region_bits_without_interface": sums["free_block_full_region_bits_sum"],
                    "full_ring_state_bits": N,
                })
            rec = {"rule": rule, "final_interior": final, "per_partition": per_partition}
            for cname, ctx_key, free_key in (
                ("persistent_bits_sum", "ctx_persistent_bits_sum", "free_persistent_bits_sum"),
                ("block_full_region_bits_sum", "ctx_block_full_region_bits_sum", "free_block_full_region_bits_sum"),
                (
                    "total_stored_with_interface",
                    "ctx_block_full_region_bits_with_interface",
                    "free_block_full_region_bits_without_interface",
                ),
            ):
                ctx_vals = [p[ctx_key] for p in per_partition]
                free_vals = [p[free_key] for p in per_partition]
                min_ctx = min(ctx_vals)
                min_free = min(free_vals)
                ctx_arg = [tuple(p["partition"]) for p, v in zip(per_partition, ctx_vals) if v == min_ctx]
                free_arg = [tuple(p["partition"]) for p, v in zip(per_partition, free_vals) if v == min_free]
                free_c_costs = [
                    v for p, v in zip(per_partition, ctx_vals)
                    if tuple(p["partition"]) in free_arg
                ]
                rec[cname] = {
                    "ctx_argmins": [list(x) for x in ctx_arg],
                    "free_argmins": [list(x) for x in free_arg],
                    "ctx_min": min_ctx,
                    "free_min": min_free,
                    "argmin_disjoint": not (set(ctx_arg) & set(free_arg)),
                    "ctx_min_lt_free_min": min_ctx < min_free,
                    "free_choice_regret_best": min(free_c_costs) - min_ctx,
                    "free_choice_regret_worst": max(free_c_costs) - min_ctx,
                }
            rec["ctx_min_total_vs_full_ring_state_bits"] = min(
                p["ctx_block_full_region_bits_with_interface"] for p in per_partition
            ) < N
            part_records.append(rec)
    part_agg = {
        "n_rules": len(HELD_OUT_RULE_SAMPLE),
        "n_cases": len(part_records),
        "partitions": [list(p) for p in partitions],
        "full_ring_state_bits": N,
        "cases_ctx_min_total_lt_full_ring_state_bits": sum(
            1 for r in part_records if r["ctx_min_total_vs_full_ring_state_bits"]
        ),
    }
    for cname in ("persistent_bits_sum", "block_full_region_bits_sum", "total_stored_with_interface"):
        cs = [r[cname] for r in part_records]
        part_agg[cname] = {
            "argmin_disjoint": sum(1 for x in cs if x["argmin_disjoint"]),
            "ctx_min_lt_free_min": sum(1 for x in cs if x["ctx_min_lt_free_min"]),
            "free_choice_regret_best": {
                "positive": sum(1 for x in cs if x["free_choice_regret_best"] > 0),
                "zero": sum(1 for x in cs if x["free_choice_regret_best"] == 0),
                "total_positive_bits": sum(
                    x["free_choice_regret_best"] for x in cs if x["free_choice_regret_best"] > 0
                ),
            },
            "free_choice_regret_worst": {
                "positive": sum(1 for x in cs if x["free_choice_regret_worst"] > 0),
                "zero": sum(1 for x in cs if x["free_choice_regret_worst"] == 0),
                "total_positive_bits": sum(
                    x["free_choice_regret_worst"] for x in cs if x["free_choice_regret_worst"] > 0
                ),
            },
        }

    return {
        "definition": {
            "retained_state_mode_choice": "choose among full-state on-the-fly, full-state reachable table, uncontextual quotient, contextual quotient, minimal task machine, and response-function tables at fixed exact correctness; persistent bits, transition/output bits, encoder bits, interface tables, preprocessing and runtime are reported separately",
            "placement_choice": "fixed heterogeneous ring N=5,h=3,w=2; choose which contiguous 2-cell focus block is compressed while the exterior is retained; compare persistent, transition/output, encoder, runtime-stored and full-description totals separately",
            "homogeneous_partition_choice": "fixed homogeneous N=5,h=3 ring; choose a composition of block widths; each block priced by its own quotient against the remaining ring; shared exterior state not double counted in block region sums; per-block interface design tables reported separately",
        },
        "retained_state_mode_choice": {
            "configs": [
                {"w": w, "h": h, "N": N, "init_mode": im, "final_interior": fi, "env_kind": ek}
                for (w, h, N, im, fi, ek) in MODE_CONFIGS
            ],
            "mode_names": MODE_NAMES,
            "sweeps": mode_sweeps,
        },
        "heterogeneous_placement_choice": placement_out,
        "homogeneous_partition_choice": {
            "sample_rules": HELD_OUT_RULE_SAMPLE,
            "summary": part_agg,
            "records": part_records,
        },
    }


# ---------------------------------------------------------------------------
# Global baseline comparison summary
# ---------------------------------------------------------------------------


def _global_summary(task1: dict, task2: dict, task3: dict) -> dict:
    t1_sweeps = task1["sweeps"]
    response_built = 0
    response_all_match = 0
    response_machine_ties = 0
    ctx_lt_free_bits = 0
    ctx_eq_free_bits = 0
    ctx_gt_free_bits = 0
    ctx_lt_full_on_the_fly = 0
    ctx_eq_full_on_the_fly = 0
    ctx_gt_full_on_the_fly = 0
    raw_lt_ctx = 0
    raw_eq_ctx = 0
    raw_gt_ctx = 0
    for sweep in t1_sweeps:
        rows = sweep["per_rule_rows"]
        cols = sweep["per_rule_columns"]
        idx = {c: i for i, c in enumerate(cols)}
        for row in rows:
            response_built += 1
            response_all_match += row[idx["response_ctx_all_match"]]
            response_machine_ties += row[idx["response_machine_cost_equals_ctx"]]
            c = row[idx["ctx_persistent_bits"]]
            f = row[idx["free_persistent_bits"]]
            if c < f:
                ctx_lt_free_bits += 1
            elif c == f:
                ctx_eq_free_bits += 1
            else:
                ctx_gt_free_bits += 1
            ct = row[idx["ctx_full_description_bits"]]
            ft = row[idx["full_on_the_fly_total_bits"]]
            if ct < ft:
                ctx_lt_full_on_the_fly += 1
            elif ct == ft:
                ctx_eq_full_on_the_fly += 1
            else:
                ctx_gt_full_on_the_fly += 1
            rt = row[idx["raw_ctx_total_bits"]]
            if rt < ct:
                raw_lt_ctx += 1
            elif rt == ct:
                raw_eq_ctx += 1
            else:
                raw_gt_ctx += 1

    # Retained-state mode panels: winner counts across all 5 panels x 256 rules.
    total_panel_records = 0
    total_stored_winners: Dict[str, int] = {}
    full_desc_winners: Dict[str, int] = {}
    mode_minimal_tie_total = 0
    for sweep in task3["retained_state_mode_choice"]["sweeps"]:
        total_panel_records += sweep["summary"]["n_rules"]
        mode_minimal_tie_total += sweep["summary"]["minimal_task_machine_ties_ctx"]
        for wkey, count in sweep["summary"]["criteria"]["full_description_bits"]["winner_counts"].items():
            total_stored_winners[wkey] = total_stored_winners.get(wkey, 0) + count
        for wkey, count in sweep["summary"]["criteria"]["persistent_memory_bits"]["winner_counts"].items():
            full_desc_winners[wkey] = full_desc_winners.get(wkey, 0) + count

    # Sensor/actuator summary aggregation.
    sensor_lt = sensor_eq = sensor_gt = 0
    sensor_affine_checked = sensor_affine_ctx_match = sensor_affine_free_match = 0
    sensor_interface_lt = sensor_interface_eq = sensor_interface_gt = 0
    sensor_min_lt_full = 0
    sensor_total_rules = 0
    for sweep in task2["sensor"]["sweeps"]:
        s = sweep["summary"]
        sensor_lt += s["ctx_min_vs_free_min"]["lt"]
        sensor_eq += s["ctx_min_vs_free_min"]["eq"]
        sensor_gt += s["ctx_min_vs_free_min"]["gt"]
        sensor_affine_checked += s["linear_observability_rank"]["affine_n"]
        sensor_affine_ctx_match += s["linear_observability_rank"]["ctx_linear_matches_exact_min"]
        sensor_affine_free_match += s["linear_observability_rank"]["free_linear_matches_exact_min"]
        sensor_interface_lt += s["interface_table_accounting"]["ctx_best_total_interface_bits_vs_free"]["lt"]
        sensor_interface_eq += s["interface_table_accounting"]["ctx_best_total_interface_bits_vs_free"]["eq"]
        sensor_interface_gt += s["interface_table_accounting"]["ctx_best_total_interface_bits_vs_free"]["gt"]
        sensor_min_lt_full += s["ctx_min_vs_full_sensor_baseline"]["lt"]
        sensor_total_rules += s["n_rules"]

    act_lt = act_eq = act_gt = 0
    act_affine_checked = act_affine_ctx_match = act_affine_free_match = 0
    act_plan_lt = act_plan_eq = act_plan_gt = 0
    act_min_lt_full = 0
    act_total_rules = 0
    for sweep in task2["actuator"]["sweeps"]:
        s = sweep["summary"]
        act_lt += s["ctx_min_vs_free_min"]["lt"]
        act_eq += s["ctx_min_vs_free_min"]["eq"]
        act_gt += s["ctx_min_vs_free_min"]["gt"]
        act_affine_checked += s["linear_controllability_rank"]["affine_n"]
        act_affine_ctx_match += s["linear_controllability_rank"]["ctx_linear_matches_exact"]
        act_affine_free_match += s["linear_controllability_rank"]["free_linear_matches_exact"]
        act_plan_lt += s["plan_table_accounting"]["ctx_plan_total_lt_free_plan_total"]
        act_plan_eq += s["plan_table_accounting"]["ctx_plan_total_eq_free_plan_total"]
        act_plan_gt += s["plan_table_accounting"]["ctx_plan_total_gt_free_plan_total"]
        act_min_lt_full += s["ctx_min_vs_full_actuation_baseline"]["lt"]
        act_total_rules += s["n_rules"]

    return {
        "streaming_memory_all_sweeps": {
            "records": response_built,
            "response_baseline_all_match": response_all_match,
            "response_baseline_mismatches": response_built - response_all_match,
            "minimal_task_machine_cost_equals_ctx": response_machine_ties,
            "ctx_persistent_bits_vs_free": {
                "lt": ctx_lt_free_bits, "eq": ctx_eq_free_bits, "gt": ctx_gt_free_bits,
            },
            "ctx_full_description_vs_full_on_the_fly_total": {
                "lt": ctx_lt_full_on_the_fly,
                "eq": ctx_eq_full_on_the_fly,
                "gt": ctx_gt_full_on_the_fly,
            },
            "raw_response_table_total_vs_ctx_full_description": {
                "lt": raw_lt_ctx, "eq": raw_eq_ctx, "gt": raw_gt_ctx,
            },
        },
        "retained_state_panels": {
            "panel_records": total_panel_records,
            "minimal_task_machine_ties_ctx": mode_minimal_tie_total,
            "full_description_bits_winners_all_panels": dict(sorted(total_stored_winners.items())),
            "persistent_memory_bits_winners_all_panels": dict(sorted(full_desc_winners.items())),
        },
        "sensor_all_sweeps": {
            "records": sensor_total_rules,
            "ctx_min_sensors_vs_free_min": {"lt": sensor_lt, "eq": sensor_eq, "gt": sensor_gt},
            "ctx_min_lt_full_sensor_baseline": sensor_min_lt_full,
            "affine_linear_obs_checked": sensor_affine_checked,
            "affine_ctx_linear_matches_exact_min": sensor_affine_ctx_match,
            "affine_free_linear_matches_exact_min": sensor_affine_free_match,
            "ctx_best_total_interface_bits_vs_free": {
                "lt": sensor_interface_lt, "eq": sensor_interface_eq, "gt": sensor_interface_gt,
            },
        },
        "actuator_all_sweeps": {
            "records": act_total_rules,
            "ctx_min_actuators_vs_free_min": {"lt": act_lt, "eq": act_eq, "gt": act_gt},
            "ctx_min_lt_full_actuation_baseline": act_min_lt_full,
            "affine_linear_controllability_checked": act_affine_checked,
            "affine_ctx_linear_matches_exact": act_affine_ctx_match,
            "affine_free_linear_matches_exact": act_affine_free_match,
            "ctx_plan_total_vs_free_plan_total": {"lt": act_plan_lt, "eq": act_plan_eq, "gt": act_plan_gt},
        },
    }


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def main() -> None:
    t0 = time.time()
    print("computing static cut/g catalog for all 256 rules...")
    static_catalog = {rule: base.static_invariant_signature(rule) for rule in range(256)}
    print("computing exact MPO bond-dimension catalogs...")
    mpo_catalog = {}
    for (w, h) in [(2, 2), (2, 3), (3, 2), (3, 3), (4, 2)]:
        for rule in range(256):
            mpo_catalog[(rule, w, h)] = base.mpo_bond_profile(rule, w, h)
        print(f"  mpo w={w} h={h} done")
    for rule in HELD_OUT_RULE_SAMPLE:
        mpo_catalog[(rule, 4, 3)] = base.mpo_bond_profile(rule, 4, 3)
    print("  mpo w=4 h=3 held-out sample done")

    cache = AnalysisCache()
    actuator_cache = ActuatorCache()
    print("running task 1 (streaming memory h=2/3)...")
    task1 = run_task1(cache, static_catalog, mpo_catalog)
    print(f"  task1 done ({time.time() - t0:.1f}s); checks={task1['verification'] if 'verification' in task1 else dict(cache.checks)}")
    print("running task 2 (sensor/actuator placement h=2/3)...")
    task2 = run_task2(static_catalog, mpo_catalog, actuator_cache)
    print(f"  task2 done ({time.time() - t0:.1f}s)")
    print("running task 3 (retained-state/placement h=2/3)...")
    task3 = run_task3(cache, actuator_cache, static_catalog, mpo_catalog)
    print(f"  task3 done ({time.time() - t0:.1f}s)")
    global_summary = _global_summary(task1, task2, task3)

    results = {
        "meta": {
            "lane": "lane-10-context4-use",
            "round": 4,
            "seed": SEED,
            "held_out_rule_sample": HELD_OUT_RULE_SAMPLE,
            "ring_panel_rings": RING_PANEL_RINGS,
            "uniform_panel_seed": SEED_UNIFORM_PANEL,
            "constant_panel_seed": SEED_CONSTANT_PANEL,
            "rules": 256,
            "no_asymptotic_claims": True,
            "commands": [
                "python3 -m experiments.context4_use.run_benchmark",
                "python3 -m pytest -q tests/test_context4_use.py",
            ],
        },
        "task1_streaming_memory": task1,
        "task2_sensor_actuator_placement": task2,
        "task3_retained_state": task3,
        "baseline_comparison_summary": global_summary,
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
        "source_files": {
            "core.py": _sha256_file(ROOT / "core.py"),
            "run_benchmark.py": _sha256_file(ROOT / "run_benchmark.py"),
        },
        "command": "python3 -m experiments.context4_use.run_benchmark",
        "seed": SEED,
        "python": platform.python_version(),
        "parameters": {
            "held_out_rule_sample": HELD_OUT_RULE_SAMPLE,
            "ring_panel_rings": RING_PANEL_RINGS,
            "uniform_panel_seed": SEED_UNIFORM_PANEL,
            "constant_panel_seed": SEED_CONSTANT_PANEL,
        },
    }
    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    print(f"wrote {RESULTS_PATH} ({RESULTS_PATH.stat().st_size} bytes), sha256={digest}")
    print(f"wrote {MANIFEST_PATH}")
    print(f"total wall time {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
