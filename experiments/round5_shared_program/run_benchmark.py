"""Deterministic Round 5 lane-2 shared-program CA benchmark.

Run from the repository root:
    python3 -m experiments.round5_shared_program.run_benchmark

Writes ``experiments/round5_shared_program/results.json`` and a SHA-256
manifest ``manifest.json``.  Every computation is exact finite enumeration /
exact integer arithmetic.  Seeds only select deterministic held-out rule
samples; the exhaustive panel scans all 256 elementary rules at one small
size.  No asymptotic scaling claim is made from these finite sizes.
"""

from __future__ import annotations

import hashlib
import json
import platform
import random
import time
from pathlib import Path
from typing import Dict, List, Optional, Sequence

from experiments.context4_use import core as c4
from experiments.contextual_use import core as base
from experiments.round5_shared_program import core as sp

SEED = 20250410
HELD_OUT_RULE_SAMPLE = sorted(random.Random(SEED).sample(range(256), 16))

ROOT = Path(__file__).resolve().parent
RESULTS_PATH = ROOT / "results.json"
MANIFEST_PATH = ROOT / "manifest.json"

# Exhaustive small panel (all 256 rules) and held-out panels (16 rules).
EXHAUSTIVE_SPECS = [
    {
        "panel": "exhaustive",
        "w": 2, "h": 3, "N": 4, "init": "zero", "final": True,
        "envs": ("fixed0", "ring_ext0", "ring", "free"),
        "rules": list(range(256)),
    },
]

HELD_OUT_SPECS = [
    {
        "panel": "held_out",
        "w": 2, "h": 3, "N": 4, "init": "zero", "final": True,
        "envs": ("fixed0", "ring_ext0", "ring", "free"),
        "rules": HELD_OUT_RULE_SAMPLE,
    },
    {
        "panel": "held_out",
        "w": 3, "h": 3, "N": 5, "init": "zero", "final": True,
        "envs": ("fixed0", "ring_ext0", "ring", "free"),
        "rules": HELD_OUT_RULE_SAMPLE,
    },
    {
        "panel": "held_out",
        "w": 4, "h": 3, "N": 6, "init": "zero", "final": True,
        "envs": ("fixed0", "ring_ext0", "ring", "free"),
        "rules": HELD_OUT_RULE_SAMPLE,
    },
    {
        "panel": "held_out",
        "w": 4, "h": 4, "N": 6, "init": "zero", "final": False,
        "envs": ("fixed0", "ring_ext0", "free"),
        "rules": HELD_OUT_RULE_SAMPLE,
    },
    {
        "panel": "held_out",
        "w": 4, "h": 2, "N": 6, "init": "all", "final": False,
        "envs": ("ring", "free"),
        "rules": HELD_OUT_RULE_SAMPLE,
    },
]

# Comparisons retained in aggregate summaries and compact output.
KEY_COMPARISONS = [
    "task_shared_tables_vs_full_otf",
    "task_per_instance_tables_vs_full_otf",
    "task_shared_tables_vs_task_per_instance_tables",
    "task_shared_tables_vs_uncontextual_shared_tables",
    "task_anf_vs_full_otf",
    "task_obdd_vs_full_otf",
    "task_anf_vs_task_shared_tables",
    "task_obdd_vs_task_anf",
    "task_obdd_vs_task_shared_tables",
    "context_parameterized_anf_vs_task_anf",
    "context_parameterized_anf_vs_task_shared_tables",
    "flat_tables_vs_task_shared_tables",
    "flat_anf_vs_flat_tables",
    "flat_anf_vs_task_anf",
    "flat_obdd_vs_task_obdd",
    "flat_tables_vs_full_otf",
    "full_shared_table_vs_full_otf",
    "uncontextual_shared_tables_vs_full_otf",
    "uncontextual_anf_vs_full_otf",
    "task_shared_tables_vs_uncontextual_per_instance_tables",
]
RUNTIME_KEY_COMPARISONS = [
    "task_shared_tables_vs_full_otf",
    "task_per_instance_tables_vs_full_otf",
    "task_anf_vs_full_otf",
    "task_obdd_vs_full_otf",
    "task_shared_tables_vs_uncontextual_shared_tables",
    "task_shared_tables_vs_task_per_instance_tables",
    "task_anf_vs_task_shared_tables",
    "task_obdd_vs_task_shared_tables",
    "context_parameterized_anf_vs_task_anf",
    "flat_tables_vs_task_shared_tables",
    "flat_tables_vs_full_otf",
    "uncontextual_shared_tables_vs_full_otf",
    "full_shared_table_vs_full_otf",
]
EXHAUSTIVE_ROW_COMPARISONS = [
    "task_shared_tables_vs_full_otf",
    "task_per_instance_tables_vs_full_otf",
    "task_shared_tables_vs_uncontextual_shared_tables",
    "task_anf_vs_task_shared_tables",
    "task_obdd_vs_task_shared_tables",
    "context_parameterized_anf_vs_task_anf",
    "flat_tables_vs_task_shared_tables",
    "flat_anf_vs_flat_tables",
    "full_shared_table_vs_full_otf",
]
MODE_ORDER = [
    "full_state_on_the_fly",
    "full_state_shared_table",
    "task_machine_per_instance_tables",
    "uncontextual_per_instance_tables",
    "task_machine_shared_tables",
    "uncontextual_shared_tables",
    "task_machine_anf_circuit",
    "uncontextual_anf_circuit",
    "task_machine_obdd",
    "uncontextual_obdd",
    "context_parameterized_anf_circuit",
    "flat_state_shared_tables",
    "flat_state_anf_circuit",
    "flat_state_obdd",
]

# ---------------------------------------------------------------------------
# Deterministic helpers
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


def _init_states(init_mode: str, w: int) -> List[int]:
    if init_mode == "all":
        return list(range(1 << w))
    if init_mode in ("zero", "block_zero_ext_all"):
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
# Exact quotient / response verification cache
# ---------------------------------------------------------------------------


class AnalysisCache:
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

    def get(self, rule: int, w: int, h: int, alphabet, init_states, final: bool) -> dict:
        key = (
            int(rule), int(w), int(h),
            tuple(tuple(int(b) for b in bt) for bt in alphabet),
            tuple(sorted(int(x) for x in init_states)),
            bool(final),
        )
        if key in self.cache:
            return self.cache[key]
        quot = base.build_quotient(rule, w, h, alphabet, init_states, final)
        vs = base.verify_quotient_structure(quot)
        vm = base.verify_quotient_minimality(quot)
        vr = base.verify_allowed_rollouts(quot)
        self.checks["quotients_built"] += 1
        self.checks["structure_checks"] += 1
        self.checks["minimality_pairs_checked"] += int(vm["pairs_checked"])
        self.checks["minimality_pairs_distinguished"] += int(vm["pairs_distinguished"])
        self.checks["allowed_rollout_checks"] += int(vr["allowed_rollout_checks"])
        response = c4.response_function_analysis(rule, w, h, alphabet, init_states, final)
        self.checks["response_baselines_built"] += 1
        self.checks["response_behaviors_checked"] += sum(
            int(response["state_counts"][t]) * int(response["suffix_word_counts"][t])
            for t in range(h + 1)
        )
        cmp = c4.compare_response_to_quotient(response, quot)
        if not cmp["matches"]:
            self.checks["response_mismatches"] += 1
        if not (vs["ok"] and vm["ok"] and vr["ok"]):
            self.checks["errors"] += 1
            raise AssertionError(
                f"quotient verification failed for {key}: "
                f"{vs['errors']} {vm['errors']} {vr['errors']}"
            )
        entry = {
            "quot": quot,
            "response": response,
            "compare": cmp,
        }
        self.cache[key] = entry
        return entry


# ---------------------------------------------------------------------------
# Row construction
# ---------------------------------------------------------------------------


def analyze_row(
    cache: AnalysisCache,
    rule: int,
    w: int,
    h: int,
    N: int,
    init_mode: str,
    final: bool,
    env_kind: str,
    exact_min_obdd: bool,
    config_id: str,
) -> dict:
    init_states = _init_states(init_mode, w)
    env = _make_env(rule, w, h, N, env_kind)
    free_env = base.free_environment(h)
    ctx_entry = cache.get(rule, w, h, env["B"], init_states, final)
    free_entry = cache.get(rule, w, h, free_env["B"], init_states, final)
    if env["kind"] == "ring":
        vc = base.verify_coupled_ring(ctx_entry["quot"], env)
        vrob = base.verify_robust_consistency(ctx_entry["quot"], env)
        cache.checks["coupled_checks"] += int(vc["coupled_checks"])
        cache.checks["robust_checks"] += int(vrob["checks"])
        if not (vc["ok"] and vrob["ok"]):
            cache.checks["errors"] += 1
            raise AssertionError(
                f"coupled verification failed rule={rule} config={config_id} "
                f"env={env_kind}: {vc['errors']} {vrob['errors']}"
            )
    quot_ctx = ctx_entry["quot"]
    quot_free = free_entry["quot"]
    # Exact minimum-order OBDD search is only enabled when layer variables are
    # small enough for exhaustive permutation search; flat state encodings may
    # exceed the nvars limit and fall back to candidate orders internally.
    p_ctx = sp.quotient_state_bits(quot_ctx)
    p_free = sp.quotient_state_bits(quot_free)
    exact_min_used = bool(exact_min_obdd and (p_ctx + 2 <= 5) and (p_free + 2 <= 5))
    built = sp.build_modes(quot_ctx, env, quot_free, rule, exact_min_obdd=exact_min_used)
    modes = built["modes"]
    thresholds_full = sp.compute_thresholds(modes, "full")
    thresholds_runtime = sp.compute_thresholds(modes, "runtime")
    return {
        "panel": "row",
        "config_id": config_id,
        "rule": int(rule),
        "w": int(w),
        "h": int(h),
        "N": int(N),
        "init": init_mode,
        "final": bool(final),
        "env": env_kind,
        "env_B": [list(bt) for bt in env["B"]],
        "ctx_class_counts": [int(c) for c in quot_ctx["class_counts"]],
        "free_class_counts": [int(c) for c in quot_free["class_counts"]],
        "ctx_state_counts": [int(c) for c in quot_ctx["state_counts"]],
        "free_state_counts": [int(c) for c in quot_free["state_counts"]],
        "ctx_persistent_bits": int(p_ctx),
        "free_persistent_bits": int(p_free),
        "exact_min_obdd_used": exact_min_used,
        "response_baseline_match": bool(ctx_entry["compare"]["matches"]),
        "free_response_baseline_match": bool(free_entry["compare"]["matches"]),
        "modes": modes,
        "thresholds_full": thresholds_full,
        "thresholds_runtime": thresholds_runtime,
        "verification": built["verification"],
        "components": built["components"],
    }


COMPONENT_FIELDS = [
    "full_otf_rule_parameter_bits",
    "ctx_transition_table_bits",
    "ctx_output_class_bits",
    "ctx_terminal_output_table_bits",
    "ctx_init_encoder_table_bits",
    "ctx_all_layer_encoder_table_bits",
    "ctx_interface_bits",
    "ctx_transition_entries",
    "ctx_preprocessing_transitions",
    "ctx_preprocessing_cell_evals",
    "env_preprocessing_cell_evals",
    "env_reachable_states",
    "ctx_anf_transition_bits",
    "ctx_anf_transition_gates",
    "ctx_context_anf_transition_bits",
    "ctx_context_anf_gates",
    "ctx_context_codebook_bits",
    "ctx_obdd_transition_bits",
    "ctx_obdd_candidate_best_transition_bits",
    "ctx_obdd_transition_nodes",
    "ctx_anf_terminal_bits",
    "ctx_obdd_terminal_bits",
    "ctx_compiled_encoder_anf_all_bits",
    "ctx_compiled_encoder_anf_init_bits",
    "ctx_compiled_encoder_obdd_all_bits",
    "ctx_compiled_encoder_obdd_init_bits",
    "free_transition_table_bits",
    "free_terminal_output_table_bits",
    "free_init_encoder_table_bits",
    "free_all_layer_encoder_table_bits",
    "free_anf_transition_bits",
    "free_obdd_transition_bits",
    "full_state_table_bits",
    "flat_table_bits",
    "flat_codebook_bits",
    "flat_terminal_table_bits",
    "flat_all_layer_encoder_table_bits",
    "flat_init_encoder_table_bits",
    "flat_anf_bits",
    "flat_obdd_bits",
    "flat_terminal_anf_bits",
    "flat_terminal_obdd_bits",
    "flat_all_layer_anf_bits",
    "flat_init_anf_bits",
    "flat_all_layer_obdd_bits",
    "flat_init_obdd_bits",
    "local_rule_anf_bits",
    "local_rule_anf_gates",
]


def compact_components(row: dict) -> dict:
    c = row["components"]
    ct = c["ctx_table"]
    ft = c["free_table"]
    cp = c["compiled"]
    env = c["env"]
    return {
        "full_otf_rule_parameter_bits": int(sp.RULE_PARAMETER_BITS),
        "ctx_transition_table_bits": int(ct["transition_bits"]),
        "ctx_output_class_bits": int(ct["output_class_bits"]),
        "ctx_terminal_output_table_bits": int(ct["terminal_output_table_bits"]),
        "ctx_init_encoder_table_bits": int(ct["init_encoder_table_bits"]),
        "ctx_all_layer_encoder_table_bits": int(ct["all_layer_encoder_table_bits"]),
        "ctx_interface_bits": int(ct["interface_bits"]),
        "ctx_transition_entries": int(ct["transition_entries"]),
        "ctx_preprocessing_transitions": int(ct["preprocessing_transitions"]),
        "ctx_preprocessing_cell_evals": int(ct["preprocessing_cell_evals"]),
        "env_preprocessing_cell_evals": int(env["env_preprocessing_cell_evals"]),
        "env_reachable_states": int(env["env_reachable_states"]),
        "ctx_anf_transition_bits": int(cp["ctx_anf_transition_bits"]),
        "ctx_anf_transition_gates": int(cp["ctx_anf_transition_gates"]),
        "ctx_context_anf_transition_bits": int(cp["ctx_context_anf_transition_bits"]),
        "ctx_context_anf_gates": int(cp["ctx_context_anf_gates"]),
        "ctx_context_codebook_bits": int(cp["ctx_context_codebook_bits"]),
        "ctx_obdd_transition_bits": int(cp["ctx_obdd_transition_bits"]),
        "ctx_obdd_candidate_best_transition_bits": int(
            cp["ctx_obdd_candidate_best_transition_bits"]
        ),
        "ctx_obdd_transition_nodes": int(cp["ctx_obdd_transition_nodes"]),
        "ctx_anf_terminal_bits": int(cp["ctx_anf_terminal_bits"]),
        "ctx_obdd_terminal_bits": int(cp["ctx_obdd_terminal_bits"]),
        "ctx_compiled_encoder_anf_all_bits": int(cp["ctx_anf_all_layer_encoder_bits"]),
        "ctx_compiled_encoder_anf_init_bits": int(cp["ctx_anf_init_encoder_bits"]),
        "ctx_compiled_encoder_obdd_all_bits": int(cp["ctx_obdd_all_layer_encoder_bits"]),
        "ctx_compiled_encoder_obdd_init_bits": int(cp["ctx_obdd_init_encoder_bits"]),
        "free_transition_table_bits": int(ft["transition_bits"]),
        "free_terminal_output_table_bits": int(ft["terminal_output_table_bits"]),
        "free_init_encoder_table_bits": int(ft["init_encoder_table_bits"]),
        "free_all_layer_encoder_table_bits": int(ft["all_layer_encoder_table_bits"]),
        "free_anf_transition_bits": int(cp["free_anf_transition_bits"]),
        "free_obdd_transition_bits": int(cp["free_obdd_transition_bits"]),
        "full_state_table_bits": int(cp["full_table_bits"]),
        "flat_table_bits": int(cp["flat_table_bits"]),
        "flat_codebook_bits": int(cp["flat_codebook_bits"]),
        "flat_terminal_table_bits": int(cp["flat_terminal_table_bits"]),
        "flat_all_layer_encoder_table_bits": int(cp["flat_all_layer_encoder_table_bits"]),
        "flat_init_encoder_table_bits": int(cp["flat_init_encoder_table_bits"]),
        "flat_anf_bits": int(cp["flat_anf_bits"]),
        "flat_obdd_bits": int(cp["flat_obdd_bits"]),
        "flat_terminal_anf_bits": int(cp["flat_terminal_anf_bits"]),
        "flat_terminal_obdd_bits": int(cp["flat_terminal_obdd_bits"]),
        "flat_all_layer_anf_bits": int(cp["flat_all_layer_anf_bits"]),
        "flat_init_anf_bits": int(cp["flat_init_anf_bits"]),
        "flat_all_layer_obdd_bits": int(cp["flat_all_layer_obdd_bits"]),
        "flat_init_obdd_bits": int(cp["flat_init_obdd_bits"]),
        "local_rule_anf_bits": int(cp["local_rule_anf_bits"]),
        "local_rule_anf_gates": int(cp["local_rule_anf_gates"]),
    }


def compact_row(row: dict) -> dict:
    """Compact named row: short mode field keys and list-form thresholds."""
    keep = {
        k: row[k] for k in (
            "panel", "config_id", "rule", "w", "h", "N", "init", "final", "env",
            "env_B", "ctx_class_counts", "free_class_counts", "ctx_state_counts",
            "free_state_counts", "ctx_persistent_bits", "free_persistent_bits",
            "exact_min_obdd_used", "response_baseline_match",
            "free_response_baseline_match",
        )
    }
    keep["modes"] = {
        name: {
            short: row["modes"][name][full]
            for short, full in sp.MODE_COMPACT_FIELDS.items()
        }
        for name in MODE_ORDER
    }
    keep["obdd_order_search"] = list(
        row["components"]["compiled"]["ctx_obdd_order_search"]
    )
    keep["context_codebook_bits"] = int(
        row["components"]["compiled"]["ctx_context_codebook_bits"]
    )
    keep["obdd_transition_bits"] = int(
        row["components"]["compiled"]["ctx_obdd_transition_bits"]
    )
    keep["obdd_candidate_best_transition_bits"] = int(
        row["components"]["compiled"]["ctx_obdd_candidate_best_transition_bits"]
    )
    keep["thresholds_full"] = {
        cname: sp.threshold_to_list(row["thresholds_full"][cname])
        for cname in KEY_COMPARISONS
    }
    keep["thresholds_runtime"] = {
        cname: sp.threshold_to_list(row["thresholds_runtime"][cname])
        for cname in RUNTIME_KEY_COMPARISONS
    }
    keep["components"] = compact_components(row)
    keep["verification"] = {
        "total_checks": row["verification"]["total_checks"],
        "total_errors": row["verification"]["total_errors"],
    }
    return keep


def small_row(row: dict) -> dict:
    """Very compact exhaustive-panel row for aggregate reproducibility."""
    return {
        "config_id": row["config_id"],
        "rule": row["rule"],
        "env": row["env"],
        "ctx_class_counts": row["ctx_class_counts"],
        "free_class_counts": row["free_class_counts"],
        "p_ctx": row["ctx_persistent_bits"],
        "p_free": row["free_persistent_bits"],
        "cb": int(row["components"]["compiled"]["ctx_context_codebook_bits"]),
        "pf": [row["modes"][name]["program_bits_full"] for name in MODE_ORDER],
        "pr": [row["modes"][name]["program_bits_runtime"] for name in MODE_ORDER],
        "sf": [row["modes"][name]["state_bits_full"] for name in MODE_ORDER],
        "sr": [row["modes"][name]["state_bits_runtime"] for name in MODE_ORDER],
        "thresholds_full": {
            cname: sp.threshold_to_list(row["thresholds_full"][cname])
            for cname in EXHAUSTIVE_ROW_COMPARISONS
        },
    }


# ---------------------------------------------------------------------------
# Aggregation
# ---------------------------------------------------------------------------


def _distribution(values: Sequence) -> Dict[str, int]:
    out: Dict[str, int] = {}
    for v in values:
        key = str(v)
        out[key] = out.get(key, 0) + 1
    return dict(sorted(out.items(), key=lambda kv: kv[0]))


def _threshold_stats(rows: List[dict], convention: str) -> Dict[str, dict]:
    field = "thresholds_full" if convention == "full" else "thresholds_runtime"
    source = KEY_COMPARISONS if convention == "full" else RUNTIME_KEY_COMPARISONS
    out: Dict[str, dict] = {}
    for cname in source:
        kinds: Dict[str, int] = {}
        n_stars: List[int] = []
        max_ns: List[int] = []
        tie_ns: List[int] = []
        dPs: List[int] = []
        dSs: List[int] = []
        for row in rows:
            t = row[field][cname]
            kinds[t["kind"]] = kinds.get(t["kind"], 0) + 1
            if t["n_star"] is not None:
                n_stars.append(int(t["n_star"]))
            if t["max_n"] is not None and int(t["max_n"]) > 0:
                max_ns.append(int(t["max_n"]))
            if t["tie_n"] is not None:
                tie_ns.append(int(t["tie_n"]))
            dPs.append(int(t["dp"]))
            dSs.append(int(t["ds"]))
        out[cname] = {
            "kind_counts": dict(sorted(kinds.items())),
            "n_star_distribution": _distribution(n_stars) if n_stars else {},
            "max_n_distribution": _distribution(max_ns) if max_ns else {},
            "tie_n_distribution": _distribution(tie_ns) if tie_ns else {},
            "program_diff_min": min(dPs) if dPs else None,
            "program_diff_max": max(dPs) if dPs else None,
            "state_diff_min": min(dSs) if dSs else None,
            "state_diff_max": max(dSs) if dSs else None,
        }
    return out


def _condition_stats(rows: List[dict]) -> dict:
    """Exact condition breakdowns for key amortized questions."""
    def rows_with(pred):
        return [r for r in rows if pred(r)]

    def summarize_subset(sub: List[dict], comparisons: Sequence[str], convention="full") -> dict:
        field = "thresholds_full" if convention == "full" else "thresholds_runtime"
        out = {}
        for cname in comparisons:
            kinds: Dict[str, int] = {}
            n_stars: List[int] = []
            max_ns: List[int] = []
            for row in sub:
                t = row[field][cname]
                kinds[t["kind"]] = kinds.get(t["kind"], 0) + 1
                if t["n_star"] is not None:
                    n_stars.append(int(t["n_star"]))
                if t["max_n"] is not None and int(t["max_n"]) > 0:
                    max_ns.append(int(t["max_n"]))
            out[cname] = {
                "row_count": len(sub),
                "kind_counts": dict(sorted(kinds.items())),
                "n_star_distribution": _distribution(n_stars) if n_stars else {},
                "max_n_distribution": _distribution(max_ns) if max_ns else {},
            }
        return out

    w = lambda r: int(r["w"])
    pctx = lambda r: int(r["ctx_persistent_bits"])
    pfree = lambda r: int(r["free_persistent_bits"])
    flat_bits = lambda r: int(r["modes"]["flat_state_shared_tables"]["block_state_bits"])
    env_b = lambda r: r["env_B"]
    env_restricted = lambda r: any(len(bt) < 4 for bt in env_b(r))
    conditions = {
        "ctx_persistent_bits_lt_w": rows_with(lambda r: pctx(r) < w(r)),
        "ctx_persistent_bits_eq_w": rows_with(lambda r: pctx(r) == w(r)),
        "ctx_persistent_bits_gt_w": rows_with(lambda r: pctx(r) > w(r)),
        "ctx_persistent_bits_lt_free": rows_with(lambda r: pctx(r) < pfree(r)),
        "ctx_persistent_bits_eq_free": rows_with(lambda r: pctx(r) == pfree(r)),
        "ctx_persistent_bits_gt_free": rows_with(lambda r: pctx(r) > pfree(r)),
        "flat_state_bits_gt_w": rows_with(lambda r: flat_bits(r) > w(r)),
        "flat_state_bits_eq_w": rows_with(lambda r: flat_bits(r) == w(r)),
        "flat_state_bits_lt_w": rows_with(lambda r: flat_bits(r) < w(r)),
        "flat_state_bits_gt_ctx": rows_with(lambda r: flat_bits(r) > pctx(r)),
        "flat_state_bits_eq_ctx": rows_with(lambda r: flat_bits(r) == pctx(r)),
        "env_restricted": rows_with(env_restricted),
        "env_full_alphabet": rows_with(lambda r: not env_restricted(r)),
    }
    out = {
        "counts": {k: len(v) for k, v in conditions.items()},
        "task_shared_tables_vs_full_otf": {
            k: summarize_subset(v, ["task_shared_tables_vs_full_otf"])
            for k, v in conditions.items()
            if k in ("ctx_persistent_bits_lt_w", "ctx_persistent_bits_eq_w")
        },
        "task_shared_tables_vs_uncontextual_shared_tables": {
            k: summarize_subset(
                v, ["task_shared_tables_vs_uncontextual_shared_tables"]
            )
            for k, v in conditions.items()
            if k in ("ctx_persistent_bits_lt_free", "ctx_persistent_bits_eq_free")
        },
        "task_anf_vs_full_otf": {
            k: summarize_subset(v, ["task_anf_vs_full_otf"])
            for k, v in conditions.items()
            if k in ("ctx_persistent_bits_lt_w", "ctx_persistent_bits_eq_w")
        },
        "task_obdd_vs_task_shared_tables": {
            k: summarize_subset(v, ["task_obdd_vs_task_shared_tables"])
            for k, v in conditions.items()
            if k in ("ctx_persistent_bits_lt_w", "ctx_persistent_bits_eq_w")
        },
        "context_parameterized_anf_vs_task_anf": {
            k: summarize_subset(v, ["context_parameterized_anf_vs_task_anf"])
            for k, v in conditions.items()
            if k in ("env_restricted", "env_full_alphabet")
        },
        "flat_anf_vs_task_anf": {
            k: summarize_subset(v, ["flat_anf_vs_task_anf"])
            for k, v in conditions.items()
            if k in ("flat_state_bits_lt_w", "flat_state_bits_eq_w", "flat_state_bits_gt_w")
        },
    }
    return out


def _mode_stats(rows: List[dict]) -> dict:
    mode_names = list(rows[0]["modes"].keys()) if rows else []
    out: Dict[str, dict] = {}
    for name in mode_names:
        pf = [int(r["modes"][name]["program_bits_full"]) for r in rows]
        pr = [int(r["modes"][name]["program_bits_runtime"]) for r in rows]
        sf = [int(r["modes"][name]["state_bits_full"]) for r in rows]
        sr = [int(r["modes"][name]["state_bits_runtime"]) for r in rows]
        out[name] = {
            "program_bits_full_min": min(pf) if pf else None,
            "program_bits_full_max": max(pf) if pf else None,
            "program_bits_runtime_min": min(pr) if pr else None,
            "program_bits_runtime_max": max(pr) if pr else None,
            "state_bits_full_min": min(sf) if sf else None,
            "state_bits_full_max": max(sf) if sf else None,
            "state_bits_runtime_min": min(sr) if sr else None,
            "state_bits_runtime_max": max(sr) if sr else None,
            "program_bits_full_distribution": _distribution(pf),
            "state_bits_full_distribution": _distribution(sf),
        }
    return out


def _context_codebook_effect(rows: List[dict]) -> dict:
    """Compare context-parameterized ANF vs generic ANF with/without codebook.

    The recorded threshold pair includes the shared context codebook bits in
    the context-parameterized program.  Subtracting those bits isolates the
    exact transition/output circuit difference, so reviewers can see how much
    of any loss is codebook accounting versus circuit size.
    """
    def classify(dp: int) -> str:
        if dp < 0:
            return "a_always_wins"
        if dp == 0:
            return "always_tie"
        return "b_always_wins"

    out = {
        "with_codebook_kind_counts": {},
        "transition_only_no_codebook_kind_counts": {},
        "restricted_with_codebook": {},
        "restricted_no_codebook": {},
        "full_alphabet_with_codebook": {},
        "full_alphabet_no_codebook": {},
    }

    def bump(d, k):
        d[k] = d.get(k, 0) + 1

    for r in rows:
        pf_ctx = int(r["modes"]["context_parameterized_anf_circuit"]["program_bits_full"])
        pf_raw = int(r["modes"]["task_machine_anf_circuit"]["program_bits_full"])
        cb = int(r["components"]["compiled"]["ctx_context_codebook_bits"])
        k_with = classify(pf_ctx - pf_raw)
        k_no = classify((pf_ctx - cb) - pf_raw)
        bump(out["with_codebook_kind_counts"], k_with)
        bump(out["transition_only_no_codebook_kind_counts"], k_no)
        restricted = any(len(bt) < 4 for bt in r["env_B"])
        key = "restricted" if restricted else "full_alphabet"
        bump(out[f"{key}_with_codebook"], k_with)
        bump(out[f"{key}_no_codebook"], k_no)
    return out


def _exact_min_obdd_effect(rows: List[dict]) -> dict:
    """Summarize exact minimum-order OBDD vs best declared candidate order."""
    gains: List[int] = []
    smaller = equal = larger = 0
    used = 0
    for r in rows:
        if not r.get("exact_min_obdd_used"):
            continue
        used += 1
        exact = int(r["components"]["compiled"]["ctx_obdd_transition_bits"])
        cand = int(r["components"]["compiled"]["ctx_obdd_candidate_best_transition_bits"])
        if exact < cand:
            smaller += 1
            gains.append(cand - exact)
        elif exact == cand:
            equal += 1
        else:
            larger += 1
    return {
        "rows_with_exact_min_search": used,
        "exact_strictly_smaller_rows": smaller,
        "exact_equal_rows": equal,
        "exact_strictly_larger_rows": larger,
        "gain_bits_min": min(gains) if gains else 0,
        "gain_bits_max": max(gains) if gains else 0,
        "gain_bits_sum": sum(gains),
        "gain_bits_distribution": _distribution(gains) if gains else {},
    }


def _component_totals(rows: List[dict]) -> dict:
    out = {}
    compacted = [compact_components(r) for r in rows]
    for field in COMPONENT_FIELDS:
        vals = [int(c[field]) for c in compacted]
        out[field] = {
            "sum": sum(vals),
            "min": min(vals) if vals else None,
            "max": max(vals) if vals else None,
        }
    return out


def summarize_rows(rows: List[dict], include_mode_stats: bool = False) -> dict:
    verification_fields = [
        "ctx_anf_checked", "ctx_anf_errors", "ctx_obdd_checked", "ctx_obdd_errors",
        "ctx_context_anf_checked", "ctx_context_anf_errors", "ctx_cell_checks",
        "ctx_cell_errors", "free_anf_checked", "free_anf_errors", "free_obdd_checked",
        "free_obdd_errors", "free_cell_checks", "free_cell_errors", "flat_anf_checked",
        "flat_anf_errors", "flat_obdd_checked", "flat_obdd_errors", "flat_cell_checks",
        "flat_cell_errors", "encoder_checks", "encoder_errors", "local_rule_checks",
        "local_rule_errors", "total_checks", "total_errors",
    ]
    verification = {
        f: sum(int(r["verification"].get(f, 0)) for r in rows)
        for f in verification_fields
    }
    summary = {
        "row_count": len(rows),
        "response_baseline_matches": sum(1 for r in rows if r.get("response_baseline_match")),
        "free_response_baseline_matches": sum(
            1 for r in rows if r.get("free_response_baseline_match")
        ),
        "exact_min_obdd_rows": sum(1 for r in rows if r.get("exact_min_obdd_used")),
        "verification_totals": verification,
        "thresholds_full": _threshold_stats(rows, "full"),
        "thresholds_runtime": _threshold_stats(rows, "runtime"),
        "condition_breakdowns": _condition_stats(rows),
        "context_codebook_effect": _context_codebook_effect(rows),
        "exact_min_obdd_effect": _exact_min_obdd_effect(rows),
        "component_totals": _component_totals(rows),
    }
    if include_mode_stats:
        summary["mode_stats"] = _mode_stats(rows)
    return summary


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def main():
    t0 = time.time()
    cache = AnalysisCache()
    held_out_rows: List[dict] = []
    exhaustive_rows: List[dict] = []
    spec_records: List[dict] = []
    config_counter = 0

    def run_specs(specs: Sequence[dict], target: List[dict]):
        nonlocal config_counter
        for spec in specs:
            config_counter += 1
            config_id = f"c{config_counter:02d}_w{spec['w']}h{spec['h']}N{spec['N']}_{spec['init']}_f{int(spec['final'])}"
            envs = list(spec["envs"])
            # Held-out rows with small layer variable counts use exact minimum
            # OBDD order search; larger rows use the declared candidate orders.
            use_exact_min = spec["panel"] == "held_out" and spec["w"] <= 3
            spec_record = {
                "config_id": config_id,
                "panel": spec["panel"],
                "w": spec["w"], "h": spec["h"], "N": spec["N"],
                "init": spec["init"], "final": bool(spec["final"]),
                "envs": envs,
                "rules": list(spec["rules"]),
                "exact_min_obdd_search": use_exact_min,
            }
            spec_records.append(spec_record)
            for rule in spec["rules"]:
                for env_kind in envs:
                    row = analyze_row(
                        cache, rule, spec["w"], spec["h"], spec["N"],
                        spec["init"], spec["final"], env_kind,
                        exact_min_obdd=use_exact_min,
                        config_id=config_id,
                    )
                    row["panel"] = spec["panel"]
                    target.append(row)

    run_specs(EXHAUSTIVE_SPECS, exhaustive_rows)
    run_specs(HELD_OUT_SPECS, held_out_rows)

    # Full rows for held-out panel; compact rows for the exhaustive panel.
    held_out_compact = [compact_row(r) for r in held_out_rows]
    exhaustive_small = [small_row(r) for r in exhaustive_rows]

    held_out_summary = summarize_rows(held_out_rows, include_mode_stats=True)
    exhaustive_summary = summarize_rows(exhaustive_rows, include_mode_stats=True)

    # Selected witnesses from held-out rows for the key questions.
    def find_row(pred):
        for r in held_out_rows:
            if pred(r):
                return compact_row(r)
        return None

    witnesses = {
        "shared_tables_wins_from_n_example": find_row(
            lambda r: r["thresholds_full"]["task_shared_tables_vs_full_otf"]["kind"]
            == "a_wins_from_n"
            and r["env"] in ("fixed0", "ring_ext0")
        ),
        "shared_tables_never_beats_full_otf_p_eq_w": find_row(
            lambda r: r["ctx_persistent_bits"] == r["w"]
            and r["thresholds_full"]["task_shared_tables_vs_full_otf"]["kind"]
            in ("b_always_wins", "b_wins_except_tie")
        ),
        "task_shared_tables_vs_uncontextual_always_wins": find_row(
            lambda r: r["thresholds_full"][
                "task_shared_tables_vs_uncontextual_shared_tables"
            ]["kind"] == "a_always_wins"
        ),
        "task_shared_tables_vs_uncontextual_loses": find_row(
            lambda r: r["thresholds_full"][
                "task_shared_tables_vs_uncontextual_shared_tables"
            ]["kind"] in ("b_always_wins", "b_wins_except_tie")
        ),
        "anf_smaller_than_shared_tables": find_row(
            lambda r: r["thresholds_full"]["task_anf_vs_task_shared_tables"]["kind"]
            == "a_always_wins"
        ),
        "obdd_smaller_than_anf": find_row(
            lambda r: r["thresholds_full"]["task_obdd_vs_task_anf"]["kind"]
            == "a_always_wins"
        ),
        "context_parameterized_smaller_than_generic_anf": find_row(
            lambda r: r["thresholds_full"][
                "context_parameterized_anf_vs_task_anf"
            ]["kind"] == "a_always_wins"
        ),
        "flat_anf_wins_through_n": find_row(
            lambda r: r["thresholds_full"]["flat_anf_vs_task_anf"]["kind"]
            == "a_wins_through_n"
        ),
        "flat_state_loses_to_layer_encoding": find_row(
            lambda r: r["thresholds_full"]["flat_tables_vs_task_shared_tables"]["kind"]
            in ("b_always_wins", "b_wins_except_tie")
        ),
        "obdd_smaller_than_shared_tables": find_row(
            lambda r: r["thresholds_full"]["task_obdd_vs_task_shared_tables"]["kind"]
            == "a_always_wins"
        ),
        "context_parameterized_loses_full_alphabet": find_row(
            lambda r: r["thresholds_full"][
                "context_parameterized_anf_vs_task_anf"
            ]["kind"] == "b_always_wins"
        ),
        "per_instance_tables_tie_at_one_then_lose": find_row(
            lambda r: r["thresholds_full"]["task_shared_tables_vs_task_per_instance_tables"]
            ["kind"] == "a_wins_from_n"
            and r["thresholds_full"]["task_shared_tables_vs_task_per_instance_tables"]
            ["n_star"] == 2
        ),
    }

    results = {
        "benchmark": "round5_shared_program",
        "seed": SEED,
        "held_out_rule_sample": HELD_OUT_RULE_SAMPLE,
        "specs": spec_records,
        "model": {
            "total_formula": "M_total(n) = M_program + n * M_state (n >= 1 identical copies)",
            "conventions": {
                "full_description": (
                    "M_program_full includes shared transition/output program, "
                    "terminal output table, all-layer encoder table, interface map "
                    "(and context codebook when used); per-instance tables use "
                    "Round-4 full_description_bits per copy."
                ),
                "runtime_stored": (
                    "M_program_runtime includes shared transition/output program, "
                    "terminal output table, initialization encoder table and "
                    "interface map; all-layer encoder description is omitted "
                    "because it is not consulted online; per-instance tables use "
                    "Round-4 runtime_stored_bits per copy."
                ),
            },
            "state_units": "bits per copy (persistent class bits plus exterior physical state bits if ring embedded); free clock convention as in Round 4",
            "program_units": "bits (exact declared table entries or canonical circuit/OBDD serializations; fixed headers excluded)",
            "runtime_units_kept_separate": [
                "block cell rule evaluations per step (full on-the-fly)",
                "table lookups per step",
                "AND/XOR gate evaluations per horizon (ANF circuits)",
                "BDD node visits per horizon (OBDDs, exact max over truth-table assignments)",
                "boundary input bits per horizon",
            ],
            "fill_rule": "Unreachable state codes, disallowed boundary values and unused boundary codes are filled with 0 for compiled representations; valid entries are verified exhaustively.",
            "obdd_search_policy": "Held-out rows with <=5 layer variables use exhaustive minimum-order search; larger rows and flat encodings use best of four declared candidate orders; flat encodings >6 variables fall back to candidate orders.",
            "circuit_search_policy": "Deterministic hash-consed ANF AND/XOR DAG synthesis; not a global minimum gate circuit. Thresholds derived analytically from exact compiled program bits, so compiled-mode thresholds are for the declared representations, not arbitrary optimal circuits.",
        },
        "verification_global": {
            "analysis_cache": cache.checks,
            "held_out": held_out_summary["verification_totals"],
            "exhaustive": exhaustive_summary["verification_totals"],
            "all_rows": {
                k: int(held_out_summary["verification_totals"][k])
                + int(exhaustive_summary["verification_totals"][k])
                for k in held_out_summary["verification_totals"]
            },
        },
        "held_out": {
            "row_count": len(held_out_compact),
            "summary": held_out_summary,
            "rows": held_out_compact,
            "witnesses": witnesses,
        },
        "exhaustive": {
            "row_count": len(exhaustive_small),
            "summary": exhaustive_summary,
            "rows": exhaustive_small,
        },
    }

    RESULTS_PATH.write_text(
        json.dumps(
            _json_safe(results), sort_keys=True, separators=(",", ":")
        ) + "\n"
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
        "lane_artifacts": {
            name: _sha256_file(ROOT / name)
            for name in ("notes.md", "claims.tsv")
            if (ROOT / name).exists()
        },
        "command": "python3 -m experiments.round5_shared_program.run_benchmark",
        "seed": SEED,
        "python": platform.python_version(),
        "parameters": {
            "held_out_rule_sample": HELD_OUT_RULE_SAMPLE,
            "held_out_specs": [
                {k: v for k, v in s.items() if k != "rules"}
                for s in HELD_OUT_SPECS
            ],
            "exhaustive_specs": [
                {k: v for k, v in s.items() if k != "rules"}
                for s in EXHAUSTIVE_SPECS
            ],
        },
    }
    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    print(f"wrote {RESULTS_PATH} ({RESULTS_PATH.stat().st_size} bytes), sha256={digest}")
    print(f"wrote {MANIFEST_PATH}")
    print(
        f"rows: held_out={len(held_out_rows)} exhaustive={len(exhaustive_rows)} "
        f"wall={time.time() - t0:.1f}s"
    )


if __name__ == "__main__":
    main()
