"""Deterministic generator for Round 5, lane 4 (temporally correlated CA environments).

Writes ``data/results.json`` and ``data/manifest.json``.  Every claimed witness
is checked by an exact product rollout over all automaton paths x initial
states (open-loop processes) or all initial global configurations
(feedback-coupled rings).  Scans are exact finite enumerations over declared
small domains; no asymptotic claim is made.
"""

from __future__ import annotations

import hashlib
import json
from itertools import product
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

from experiments.contextual_ca import core
from experiments.context4_ca_partial import replacement as lane3_rp

from . import accounting, analysis, finite_state, processes as proc, tasks

LANE_DIR = Path(__file__).resolve().parent
DATA_DIR = LANE_DIR / "data"
ALL_RULES = list(range(256))
HELDOUT_RULES = [20, 38, 57, 58, 75, 77, 78, 87, 92, 102, 118, 147, 178, 184, 187, 235]
CA_MODE_PAIRS = [
    ("none", "parity"),
    ("none", "full"),
    ("pair", "parity"),
    ("pair", "full"),
    ("left", "full"),
]
OUTPUT_ALPHABETS = (0, 3)


def ceil_log2(n: int) -> int:
    return core.ceil_log2(max(1, n))


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _sha256_file(path: Path) -> str:
    return _sha256_bytes(path.read_bytes())


def _clean(obj):
    """Recursively strip private keys and convert tuples/sets deterministically."""
    if isinstance(obj, dict):
        return {
            str(k): _clean(v)
            for k, v in sorted(obj.items(), key=lambda kv: str(kv[0]))
            if not str(k).startswith("_")
        }
    if isinstance(obj, (list, tuple)):
        return [_clean(v) for v in obj]
    if isinstance(obj, (set, frozenset)):
        return [_clean(v) for v in sorted(obj, key=lambda x: (str(type(x)), str(x)))]
    if isinstance(obj, Path):
        return str(obj)
    return obj


def _verify_summary(ver: dict, *, keep_rollouts: bool = False) -> dict:
    out = {
        "ok": bool(ver["ok"]),
        "errors": list(ver.get("errors", [])),
        "validity": ver.get("validity"),
    }
    for key in (
        "path_count",
        "initial_state_count",
        "initial_global_count",
        "rollout_count",
    ):
        if key in ver:
            out[key] = int(ver[key])
    if keep_rollouts and ver.get("rollouts") is not None:
        out["rollouts"] = ver["rollouts"]
    return out


def _replacement_json(repl: dict) -> dict:
    out = {
        "class_counts": [int(k) for k in repl["class_counts"]],
        "persistent_bits": ceil_log2(max(int(k) for k in repl["class_counts"])),
        "initial_map": {
            str(int(x)): int(u) for x, u in sorted(repl["initial_map"].items())
        },
        "transition_table": [
            {
                f"{int(u)},{int(a)}": int(nu)
                for (u, a), nu in sorted(tab.items())
            }
            for tab in repl["transition_table"]
        ],
        "trace_class_labels": [
            {str(int(u)): int(lab) for u, lab in sorted(row.items())}
            for row in repl["trace_class_labels"]
        ],
        "final_class_labels": {
            str(int(u)): int(lab) for u, lab in sorted(repl["final_class_labels"].items())
        },
    }
    if "interface_outputs" in repl:
        out["interface_outputs"] = [
            {str(int(u)): int(ep) for u, ep in sorted(row.items())}
            for row in repl["interface_outputs"]
        ]
    if "interface_constant_eps" in repl:
        out["interface_constant_eps"] = [int(x) for x in repl["interface_constant_eps"]]
    if repl.get("reachable_states") is not None:
        out["reachable_states"] = [
            [int(x) for x in layer] for layer in repl["reachable_states"]
        ]
    return out


def _ca_region_fns(rule: int, w: int, h: int, trace_modes: Sequence[str], final_mode: str):
    step = lambda x, b: core.block_step(rule, w, int(x), int(b))
    trace_fn = lambda state, t: core.trace_label(int(state), w, trace_modes[int(t)])
    final_fn = lambda state: core.final_label(int(state), w, final_mode)
    return step, trace_fn, final_fn


def _robust_automaton_for(B: Sequence[Sequence[int]], h: int) -> proc.BoundaryAutomaton:
    return proc.cartesian_alphabet_automaton("robust_td", B, h)


def _rule_trajectories(
    rule: int,
    w: int,
    h: int,
    automaton_builder,
    initial_states: Optional[Sequence[int]] = None,
) -> dict:
    aut = automaton_builder(rule) if callable(automaton_builder) else automaton_builder
    S0 = (
        tuple(sorted(range(1 << w)))
        if initial_states is None
        else tuple(sorted(int(x) for x in initial_states))
    )
    step = lambda x, b: core.block_step(rule, w, int(x), int(b))
    words = aut.allowed_words()
    actual = analysis.trajs_from_words(step, S0, words, h)
    B = aut.per_time_alphabets()
    robust_automaton = _robust_automaton_for(B, h)
    robust_words = robust_automaton.allowed_words()
    robust = analysis.trajs_from_words(step, S0, robust_words, h)
    return {
        "automaton": aut,
        "S0": S0,
        "step": step,
        "words": words,
        "actual": actual,
        "B": B,
        "robust_automaton": robust_automaton,
        "robust_words": robust_words,
        "robust": robust,
    }


# ---------------------------------------------------------------------------
# Witness builders
# ---------------------------------------------------------------------------


def build_open_loop_witness(
    name: str,
    rule: int,
    w: int,
    h: int,
    automaton: proc.BoundaryAutomaton,
    trace_modes: Sequence[str] = ("none", "none"),
    final_mode: str = "parity",
    *,
    compute_exact_h2: bool = True,
    sensor_task: bool = False,
    actuator_task: bool = False,
    store_rollouts: bool = False,
) -> dict:
    step = lambda x, b: core.block_step(rule, w, int(x), int(b))
    trace_fn = lambda state, t: core.trace_label(int(state), w, trace_modes[int(t)])
    final_fn = lambda state: core.final_label(int(state), w, final_mode)
    S0 = tuple(sorted(range(1 << w)))
    an = analysis.open_loop_ca_analysis(
        rule, w, h, automaton, trace_modes, final_mode,
        initial_states=S0, include_classes=True,
    )
    actual_trajs = an["_actual_trajs"]
    robust_trajs = an["_robust_trajs"]
    robust_automaton = an["_robust_automaton"]
    q_actual = an["_q_actual"]
    q_robust = an["_q_robust"]
    q_iface = an["_q_iface"]

    repl_q = analysis.quotient_to_replacement(q_actual, h)
    ver_q = analysis.verify_open_loop_replacement(
        automaton, step, trace_fn, final_fn, h, S0, repl_q,
        collect_rollouts=store_rollouts,
    )
    repl_iface = analysis.interface_faithful_replacement(q_iface, h)
    ver_iface = analysis.verify_open_loop_replacement(
        automaton, step, trace_fn, final_fn, h, S0, repl_iface
    )
    repl_qr = analysis.quotient_to_replacement(q_robust, h)
    ver_qr = analysis.verify_open_loop_replacement(
        robust_automaton, step, trace_fn, final_fn, h, S0, repl_qr
    )

    acct_q_actual = accounting.ca_quotient_accounting(
        q_actual, w, h, trace_modes, final_mode
    )
    acct_q_robust = accounting.ca_quotient_accounting(
        q_robust, w, h, trace_modes, final_mode
    )
    acct_q_iface = accounting.ca_quotient_accounting(
        q_iface, w, h, trace_modes, final_mode
    )
    proc_acct = automaton.accounting()
    robust_proc_acct = robust_automaton.accounting()
    combined_actual_q = accounting.combine_region_process(
        acct_q_actual, proc_acct, full_state_region_bits=w
    )
    combined_robust_q = accounting.combine_region_process(
        acct_q_robust, robust_proc_acct, full_state_region_bits=w
    )

    out = {
        "name": name,
        "rule": rule,
        "w": w,
        "h": h,
        "trace_modes": list(trace_modes),
        "final_mode": final_mode,
        "process": automaton.summary(include_description=True),
        "process_accounting": proc_acct,
        "per_time_alphabets": [list(a) for a in an["per_time_alphabets"]],
        "robust_ti_alphabet": list(an["robust_ti_alphabet"]),
        "actual_word_count": int(an["actual_word_count"]),
        "robust_word_count": int(an["robust_word_count"]),
        "actual_unique_trajectory_count": int(an["actual_unique_trajectory_count"]),
        "robust_unique_trajectory_count": int(an["robust_unique_trajectory_count"]),
        "actual_quotient": analysis.quotient_summary(q_actual, include_classes=True),
        "robust_td_quotient": analysis.quotient_summary(q_robust, include_classes=True),
        "robust_ti_quotient": an["robust_ti_quotient"],
        "interface_faithful_actual_quotient": analysis.quotient_summary(
            q_iface, include_classes=True
        ),
        "profile_differs": bool(an["profile_differs"]),
        "persistent_bit_drop_quotient": int(an["persistent_bit_drop"]),
        "quotient_replacement_verification": _verify_summary(
            ver_q, keep_rollouts=store_rollouts
        ),
        "interface_faithful_replacement_verification": _verify_summary(ver_iface),
        "robust_quotient_replacement_verification": _verify_summary(ver_qr),
        "accounting": {
            "actual_quotient": acct_q_actual,
            "robust_td_quotient": acct_q_robust,
            "interface_faithful_actual_quotient": acct_q_iface,
            "process_actual": proc_acct,
            "process_robust_alphabet": robust_proc_acct,
            "combined_actual_quotient": combined_actual_q,
            "combined_robust_quotient": combined_robust_q,
        },
        "verification_scope": "open_loop_product_all_automaton_paths_x_all_initial_states",
        "memory_substitution": {
            "region_persistent_bits_actual_quotient": int(acct_q_actual["persistent_bits"]),
            "region_persistent_bits_robust_quotient": int(acct_q_robust["persistent_bits"]),
            "region_bits_saved_by_temporal_correlation": (
                int(acct_q_robust["persistent_bits"]) - int(acct_q_actual["persistent_bits"])
            ),
            "process_online_state_bits_actual": int(proc_acct["process_online_state_bits"]),
            "process_hidden_initial_bits_actual": int(proc_acct["process_hidden_initial_bits"]),
            "combined_persistent_bits_actual_quotient_plus_process": int(
                combined_actual_q["combined_persistent_bits_region_plus_process"]
            ),
            "combined_persistent_bits_robust_plus_zero_process": int(
                combined_robust_q["combined_persistent_bits_region_plus_process"]
            ),
            "combined_persistent_bits_robust_plus_same_process_state": int(
                acct_q_robust["persistent_bits"]
            ) + int(proc_acct["process_online_state_bits"]),
            "combined_persistent_bits_robust_plus_exterior_shared_state": int(
                acct_q_robust["persistent_bits"]
            ) + int(proc_acct["process_online_state_bits"]),
            "full_state_region_bits": int(w),
            "full_system_state_bits_actual": int(w) + int(proc_acct["process_online_state_bits"]),
            "full_system_state_bits_robust": int(w),
        },
    }

    if compute_exact_h2 and h == 2:
        repl_a = analysis.exact_h2_arbitrary_replacement(
            actual_trajs, w, trace_modes, final_mode
        )
        repl_r = analysis.exact_h2_arbitrary_replacement(
            robust_trajs, w, trace_modes, final_mode
        )
        repl_a["reachable_states"] = core.traj_states_layers(actual_trajs, h)
        repl_r["reachable_states"] = core.traj_states_layers(robust_trajs, h)
        ver_a = analysis.verify_open_loop_replacement(
            automaton, step, trace_fn, final_fn, h, S0, repl_a,
            collect_rollouts=store_rollouts,
        )
        ver_r = analysis.verify_open_loop_replacement(
            robust_automaton, step, trace_fn, final_fn, h, S0, repl_r
        )
        acct_ra = accounting.ca_replacement_accounting(
            repl_a, w, h, trace_modes, final_mode,
            include_generic_interface=False,
        )
        acct_rr = accounting.ca_replacement_accounting(
            repl_r, w, h, trace_modes, final_mode,
            include_generic_interface=False,
        )
        combined_repl_a = accounting.combine_region_process(
            acct_ra, proc_acct, full_state_region_bits=w
        )
        combined_repl_r = accounting.combine_region_process(
            acct_rr, robust_proc_acct, full_state_region_bits=w
        )
        out["exact_h2_arbitrary_replacement"] = {
            "actual": {
                **_replacement_json(repl_a),
                "verification": _verify_summary(ver_a, keep_rollouts=store_rollouts),
                "accounting": acct_ra,
                "combined_with_process": combined_repl_a,
            },
            "robust_td": {
                **_replacement_json(repl_r),
                "verification": _verify_summary(ver_r),
                "accounting": acct_rr,
                "combined_with_process": combined_repl_r,
            },
            "actual_profile": [int(k) for k in repl_a["class_counts"]],
            "robust_profile": [int(k) for k in repl_r["class_counts"]],
            "persistent_bit_drop": (
                ceil_log2(max(repl_r["class_counts"]))
                - ceil_log2(max(repl_a["class_counts"]))
            ),
            "profile_differs": list(repl_a["class_counts"]) != list(repl_r["class_counts"]),
            "verification_scope": "open_loop_product_all_automaton_paths_x_all_initial_states",
        }
        out["memory_substitution"].update({
            "region_persistent_bits_actual_arbitrary": int(acct_ra["persistent_bits"]),
            "region_persistent_bits_robust_arbitrary": int(acct_rr["persistent_bits"]),
            "region_bits_saved_arbitrary": (
                int(acct_rr["persistent_bits"]) - int(acct_ra["persistent_bits"])
            ),
            "combined_arbitrary_actual_plus_process": int(
                combined_repl_a["combined_persistent_bits_region_plus_process"]
            ),
            "combined_arbitrary_robust_plus_zero_process": int(
                combined_repl_r["combined_persistent_bits_region_plus_process"]
            ),
            "combined_arbitrary_robust_plus_same_process_state": int(
                acct_rr["persistent_bits"]
            ) + int(proc_acct["process_online_state_bits"]),
        })
    else:
        out["exact_h2_arbitrary_replacement"] = None
        out["arbitrary_solver_note"] = (
            "exact arbitrary layered solver in this lane is bounded to h<=2; "
            "h>=3 rows report exact contextual quotients and verified quotient replacements"
        )

    if sensor_task:
        out["sensor_task"] = tasks.sensor_task_summary(actual_trajs, robust_trajs, w, h)
    if actuator_task:
        actual_words = sorted({tuple(int(b) for b in inp) for _, inp in actual_trajs})
        robust_words = list(product(*[tuple(a) for a in an["per_time_alphabets"]]))
        out["actuator_task"] = tasks.actuator_task_summary(
            rule, w, h, actual_words, robust_words
        )
    return _clean(out)


def build_feedback_witness(
    name: str,
    rule: int,
    w: int,
    h: int,
    N: int,
    trace_modes: Sequence[str] = ("none", "none"),
    final_mode: str = "parity",
    *,
    pos: int = 0,
    initial_mode: str = "all",
    search: str = "two_state",
    replacement: Optional[dict] = None,
    store_rollouts: bool = False,
) -> dict:
    p = proc.feedback_ring_process(
        name, rule, w, h, N, pos=pos, initial_mode=initial_mode
    )
    an = analysis.feedback_ring_analysis(
        p, trace_modes, final_mode, include_classes=True
    )
    actual_trajs = an["_actual_trajs"]
    robust_trajs = an["_robust_trajs"]
    q_actual = an["_q_actual"]
    q_robust = an["_q_robust"]
    q_iface = an["_q_iface"]

    acct_q_actual = accounting.ca_quotient_accounting(
        q_actual, w, h, trace_modes, final_mode
    )
    acct_q_robust = accounting.ca_quotient_accounting(
        q_robust, w, h, trace_modes, final_mode
    )
    acct_q_iface = accounting.ca_quotient_accounting(
        q_iface, w, h, trace_modes, final_mode
    )
    proc_acct = proc.feedback_ring_accounting(p)

    repl_iface = analysis.interface_faithful_replacement(q_iface, h)
    repl_iface["reachable_states"] = core.traj_states_layers(actual_trajs, h)
    ver_iface = analysis.verify_coupled_feedback_ring(
        p, repl_iface, trace_modes, final_mode
    )
    acct_iface_repl = accounting.ca_replacement_accounting(
        repl_iface, w, h, trace_modes, final_mode, include_generic_interface=True
    )

    out = {
        "name": name,
        "rule": rule,
        "w": w,
        "h": h,
        "N": N,
        "pos": pos,
        "initial_mode": initial_mode,
        "trace_modes": list(trace_modes),
        "final_mode": final_mode,
        "process": dict(p.description),
        "process_accounting": proc_acct,
        "per_time_alphabets": [list(a) for a in an["per_time_alphabets"]],
        "robust_ti_alphabet": list(an["robust_ti_alphabet"]),
        "joint_initial_global_count": int(an["joint_initial_global_count"]),
        "actual_unique_trajectory_count": int(an["actual_unique_trajectory_count"]),
        "actual_word_count": int(an["actual_word_count"]),
        "robust_word_count": int(an["robust_word_count"]),
        "robust_unique_trajectory_count": int(an["robust_unique_trajectory_count"]),
        "actual_quotient": analysis.quotient_summary(q_actual, include_classes=True),
        "robust_td_quotient": analysis.quotient_summary(q_robust, include_classes=True),
        "robust_ti_quotient": an["robust_ti_quotient"],
        "interface_faithful_actual_quotient": analysis.quotient_summary(
            q_iface, include_classes=True
        ),
        "interface_faithful_replacement_verification": _verify_summary(ver_iface),
        "profile_differs": bool(an["profile_differs"]),
        "persistent_bit_drop_quotient": int(an["persistent_bit_drop"]),
        "accounting": {
            "actual_quotient": acct_q_actual,
            "robust_td_quotient": acct_q_robust,
            "interface_faithful_actual_quotient": acct_q_iface,
            "interface_faithful_replacement": acct_iface_repl,
            "process_actual": proc_acct,
        },
        "verification_scope": "feedback_coupled_product_all_initial_globals",
    }

    if h == 2:
        traj_a = analysis.exact_h2_arbitrary_replacement(
            actual_trajs, w, trace_modes, final_mode
        )
        traj_r = analysis.exact_h2_arbitrary_replacement(
            robust_trajs, w, trace_modes, final_mode
        )
        out["trajectory_arbitrary_h2_open_loop_relaxation"] = {
            "actual_profile": [int(k) for k in traj_a["class_counts"]],
            "actual_persistent_bits": ceil_log2(max(traj_a["class_counts"])),
            "robust_profile": [int(k) for k in traj_r["class_counts"]],
            "robust_persistent_bits": ceil_log2(max(traj_r["class_counts"])),
            "note": (
                "occurs on region trajectories only; coupled product validity can "
                "require more states when interface outputs diverge (verified separately)"
            ),
        }

    if replacement is None:
        if search == "two_state":
            replacement = analysis.find_two_state_coupled_h2_replacement(
                p, trace_modes, final_mode
            )
        elif search == "one_state":
            replacement = analysis.find_one_state_coupled_h2_replacement(
                p, trace_modes, final_mode
            )
        elif search == "none":
            replacement = None
        else:
            raise KeyError(search)
    if replacement is not None:
        repl = dict(replacement)
        repl["reachable_states"] = core.traj_states_layers(actual_trajs, h)
        ver = analysis.verify_coupled_feedback_ring(
            p, repl, trace_modes, final_mode, collect_rollouts=True
        )
        rows_by_global = {row["initial_global"]: row for row in an["_rows"]}
        lifting_sets = [set() for _ in range(h + 1)]
        for ro in ver["rollouts"]:
            bs = rows_by_global[ro["initial_global"]]["block_states"]
            for t in range(h + 1):
                lifting_sets[t].add(
                    (int(bs[t]), int(ro["replacement_states"][t]))
                )
        lifting_pairs = [sorted(s) for s in lifting_sets]
        acct_repl = accounting.ca_replacement_accounting(
            repl, w, h, trace_modes, final_mode,
            include_generic_interface=True,
            lifting_pairs=lifting_pairs,
        )
        acct_repl["standalone_description_bits_constant_interface_compressed"] = (
            acct_repl["standalone_replacement_description_bits_full_alphabet_no_iface"]
        )
        target_finals = {
            core.final_label(bs[-1], w, final_mode)
            for bs in (row["block_states"] for row in an["_rows"])
        }
        term_lb = ceil_log2(len(target_finals)) if len(target_finals) > 1 else 0
        persist = ceil_log2(max(int(k) for k in repl["class_counts"]))
        # Combine with process state under both conventions.
        combined_repl = accounting.combine_region_process(
            acct_repl, proc_acct, full_state_region_bits=w
        )
        combined_robust = accounting.combine_region_process(
            acct_q_robust,
            {"process_online_state_bits": 0, "process_transition_table_bits": 0},
            full_state_region_bits=w,
        )
        combined_robust_with_ext = {
            "region_persistent_bits": int(acct_q_robust["persistent_bits"]),
            "exterior_state_bits": int(p.m),
            "region_plus_exterior_persistent_bits": (
                int(acct_q_robust["persistent_bits"]) + int(p.m)
            ),
            "full_ring_state_bits": int(w + p.m),
        }
        combined_actual_with_ext = {
            "region_persistent_bits": persist,
            "exterior_state_bits": int(p.m),
            "region_plus_exterior_persistent_bits": persist + int(p.m),
            "full_ring_state_bits": int(w + p.m),
        }
        out["coupled_replacement"] = {
            **_replacement_json(repl),
            "verification": _verify_summary(ver, keep_rollouts=store_rollouts),
            "accounting": acct_repl,
            "lifting_relation_pairs": [
                [[int(x), int(y)] for x, y in pairs] for pairs in lifting_pairs
            ],
            "terminal_lower_bound_bits": int(term_lb),
            "exact_coupled_persistent_bits": int(max(term_lb, persist)),
            "persistent_bits": int(persist),
            "combined_with_process_zero_extra_state": combined_repl,
            "combined_robust_quotient_with_zero_process_state": combined_robust,
            "memory_with_exterior_state": {
                "actual_coupled_replacement": combined_actual_with_ext,
                "robust_td_quotient": combined_robust_with_ext,
                "full_ring_state_bits": int(w + p.m),
            },
        }
    else:
        out["coupled_replacement"] = None
        out["search_note"] = (
            "no constant-interface replacement found in the bounded search; "
            "trajectory-level quotient reduction is not claimed as a coupled witness"
        )
    return _clean(out)


# ---------------------------------------------------------------------------
# Scans
# ---------------------------------------------------------------------------


def scan_open_loop(
    name: str,
    w: int,
    h: int,
    rule_list: Sequence[int],
    automaton_builder,
    *,
    mode_pairs: Sequence[Tuple[str, str]] = CA_MODE_PAIRS,
    max_examples: int = 8,
    initial_states: Optional[Sequence[int]] = None,
    note: str = "",
) -> dict:
    rules = list(rule_list)
    by_mode = {
        f"{tm}/{fm}": {
            "checks": 0,
            "profile_diff_count": 0,
            "persistent_bit_drop_count": 0,
            "persistent_bit_increase_count": 0,
            "max_class_count_drop_count": 0,
            "max_class_increase_count": 0,
            "objective_increase_count": 0,
        }
        for tm, fm in mode_pairs
    }
    total_checks = 0
    total_profile_diff = 0
    total_bit_drop = 0
    total_bit_increase = 0
    total_max_drop = 0
    total_objective_increase = 0
    total_max_increase = 0
    bit_drop_examples: List[dict] = []
    profile_diff_examples: List[dict] = []
    violations: List[dict] = []

    for rule in rules:
        data = _rule_trajectories(rule, w, h, automaton_builder, initial_states)
        aut = data["automaton"]
        actual = data["actual"]
        robust = data["robust"]
        B = data["B"]
        robust_word_count = data["robust_automaton"].word_count()
        for tm, fm in mode_pairs:
            qa = core.min_contextual_quotient(
                actual, h, [tm] * h, fm, w
            )
            qr = core.min_contextual_quotient(
                robust, h, [tm] * h, fm, w
            )
            key = f"{tm}/{fm}"
            total_checks += 1
            by_mode[key]["checks"] += 1
            profile_diff = list(qa["class_counts"]) != list(qr["class_counts"])
            bit_drop = int(qr["persistent_bits"]) - int(qa["persistent_bits"])
            bit_inc = -bit_drop
            max_drop = int(qr["max_class_count"]) - int(qa["max_class_count"])
            max_inc = -max_drop
            actual_cost = (
                int(qa["max_class_count"]),
                sum(int(x) for x in qa["class_counts"]),
                tuple(int(x) for x in qa["class_counts"]),
            )
            robust_cost = (
                int(qr["max_class_count"]),
                sum(int(x) for x in qr["class_counts"]),
                tuple(int(x) for x in qr["class_counts"]),
            )
            objective_inc = actual_cost > robust_cost
            if profile_diff:
                total_profile_diff += 1
                by_mode[key]["profile_diff_count"] += 1
            if bit_drop > 0:
                total_bit_drop += 1
                by_mode[key]["persistent_bit_drop_count"] += 1
            if bit_inc > 0:
                total_bit_increase += 1
                by_mode[key]["persistent_bit_increase_count"] += 1
            if max_drop > 0:
                total_max_drop += 1
                by_mode[key]["max_class_count_drop_count"] += 1
            if max_inc > 0:
                total_max_increase += 1
                by_mode[key]["max_class_increase_count"] += 1
            if objective_inc:
                total_objective_increase += 1
                by_mode[key]["objective_increase_count"] += 1
            rec = {
                "rule": int(rule),
                "trace": tm,
                "final": fm,
                "actual_profile": list(qa["class_counts"]),
                "robust_profile": list(qr["class_counts"]),
                "actual_persistent_bits": int(qa["persistent_bits"]),
                "robust_persistent_bits": int(qr["persistent_bits"]),
                "per_time_alphabets": [list(a) for a in B],
                "actual_word_count": int(aut.word_count()),
                "robust_word_count": int(robust_word_count),
                "actual_unique_trajectory_count": len(actual),
            }
            if bit_inc > 0 or max_inc > 0 or objective_inc:
                rec_v = dict(rec)
                rec_v["persistent_bit_increase"] = max(0, bit_inc)
                rec_v["max_class_increase"] = max(0, max_inc)
                rec_v["objective_increase"] = bool(objective_inc)
                violations.append(rec_v)
            if profile_diff and len(profile_diff_examples) < max_examples:
                profile_diff_examples.append(rec)
            if bit_drop > 0 and len(bit_drop_examples) < max_examples:
                bit_drop_examples.append(rec)
    return {
        "name": name,
        "w": w,
        "h": h,
        "rule_count": len(rules),
        "mode_pair_count": len(mode_pairs),
        "checks": total_checks,
        "profile_diff_count": total_profile_diff,
        "persistent_bit_drop_count": total_bit_drop,
        "persistent_bit_increase_count": total_bit_increase,
        "max_class_increase_count": total_max_increase,
        "objective_increase_count": total_objective_increase,
        "monotonicity_violations": len(violations),
        "violation_examples": violations[:max_examples],
        "max_class_count_drop_count": total_max_drop,
        "by_mode": by_mode,
        "bit_drop_examples": bit_drop_examples,
        "profile_diff_examples": profile_diff_examples,
        "note": note,
    }


def scan_sensors(
    name: str,
    w: int,
    h: int,
    rule_list: Sequence[int],
    automaton_builder,
    *,
    max_examples: int = 8,
    initial_states: Optional[Sequence[int]] = None,
    note: str = "",
) -> dict:
    rules = list(rule_list)
    strict_gains = 0
    ties = 0
    losses = 0
    argmin_changed = 0
    examples = []
    loss_examples = []
    for rule in rules:
        data = _rule_trajectories(rule, w, h, automaton_builder, initial_states)
        summary = tasks.sensor_task_summary(data["actual"], data["robust"], w, h)
        gain = summary["sensor_count_gain_actual_minus_robust"]
        if gain > 0:
            strict_gains += 1
        elif gain == 0:
            ties += 1
        else:
            losses += 1
            loss_examples.append({"rule": int(rule), **summary})
        if summary["argmin_changed"]:
            argmin_changed += 1
        if gain > 0 and len(examples) < max_examples:
            examples.append({
                "rule": int(rule),
                **summary,
                "per_time_alphabets": [list(a) for a in data["B"]],
                "actual_word_count": int(data["automaton"].word_count()),
                "robust_word_count": int(data["robust_automaton"].word_count()),
            })
    return {
        "name": name,
        "w": w,
        "h": h,
        "rule_count": len(rules),
        "checks": len(rules),
        "strict_gain_count": strict_gains,
        "tie_count": ties,
        "loss_count": losses,
        "monotonicity_violations": losses,
        "argmin_changed_count": argmin_changed,
        "gain_examples": examples,
        "loss_examples": loss_examples[:max_examples],
        "note": note,
    }


def scan_actuators(
    name: str,
    w: int,
    h: int,
    rule_list: Sequence[int],
    automaton_builder,
    *,
    max_examples: int = 8,
    initial_states: Optional[Sequence[int]] = None,
    note: str = "",
) -> dict:
    rules = list(rule_list)
    strict_gains = 0
    ties = 0
    losses = 0
    argmin_changed = 0
    examples = []
    loss_examples = []
    for rule in rules:
        data = _rule_trajectories(rule, w, h, automaton_builder, initial_states)
        actual_words = data["automaton"].allowed_words()
        robust_words = list(product(*[tuple(a) for a in data["B"]]))
        summary = tasks.actuator_task_summary(
            rule, w, h, actual_words, robust_words
        )
        gain = summary["actuator_count_gain_actual_minus_robust"]
        if gain > 0:
            strict_gains += 1
        elif gain == 0:
            ties += 1
        else:
            losses += 1
            loss_examples.append({"rule": int(rule), **summary})
        if summary["argmin_changed"]:
            argmin_changed += 1
        if gain > 0 and len(examples) < max_examples:
            examples.append({
                "rule": int(rule),
                **summary,
                "per_time_alphabets": [list(a) for a in data["B"]],
                "actual_word_count": int(data["automaton"].word_count()),
                "robust_word_count": int(data["robust_automaton"].word_count()),
            })
    return {
        "name": name,
        "w": w,
        "h": h,
        "rule_count": len(rules),
        "checks": len(rules),
        "strict_gain_count": strict_gains,
        "tie_count": ties,
        "loss_count": losses,
        "monotonicity_violations": losses,
        "argmin_changed_count": argmin_changed,
        "gain_examples": examples,
        "loss_examples": loss_examples[:max_examples],
        "note": note,
    }


def scan_feedback_ring(
    name: str,
    w: int,
    h: int,
    N: int,
    rule_list: Sequence[int],
    *,
    pos: int = 0,
    initial_mode: str = "all",
    mode_pairs: Sequence[Tuple[str, str]] = CA_MODE_PAIRS,
    max_examples: int = 8,
    compute_interface_faithful: bool = True,
    note: str = "",
) -> dict:
    rules = list(rule_list)
    by_mode = {
        f"{tm}/{fm}": {
            "checks": 0,
            "profile_diff_count": 0,
            "persistent_bit_drop_count": 0,
            "persistent_bit_increase_count": 0,
            "max_class_increase_count": 0,
            "objective_increase_count": 0,
            "iface_profile_diff_count": 0,
            "iface_persistent_bit_drop_count": 0,
        }
        for tm, fm in mode_pairs
    }
    total_checks = 0
    total_profile_diff = 0
    total_bit_drop = 0
    total_bit_increase = 0
    total_max_increase = 0
    total_objective_increase = 0
    total_iface_profile_diff = 0
    total_iface_bit_drop = 0
    bit_drop_examples: List[dict] = []
    profile_diff_examples: List[dict] = []
    violations: List[dict] = []
    for rule in rules:
        p = proc.feedback_ring_process(
            f"{name}_r{rule}", rule, w, h, N, pos=pos, initial_mode=initial_mode
        )
        rows = proc.feedback_ring_rows(p)
        actual = tuple(sorted({
            (tuple(r["block_states"]), tuple(r["inputs"])) for r in rows
        }))
        B = analysis.per_time_alphabets_from_trajs(actual, h)
        step = lambda x, b: core.block_step(rule, w, int(x), int(b))
        robust_words = tuple(product(*B))
        robust = analysis.trajs_from_words(
            step, core.traj_states_layers(actual, h)[0], robust_words, h
        )
        for tm, fm in mode_pairs:
            qa = core.min_contextual_quotient(actual, h, [tm] * h, fm, w)
            qr = core.min_contextual_quotient(robust, h, [tm] * h, fm, w)
            qif = (
                analysis.interface_faithful_quotient(actual, w, h, [tm] * h, fm)
                if compute_interface_faithful else None
            )
            key = f"{tm}/{fm}"
            total_checks += 1
            by_mode[key]["checks"] += 1
            profile_diff = list(qa["class_counts"]) != list(qr["class_counts"])
            bit_drop = int(qr["persistent_bits"]) - int(qa["persistent_bits"])
            bit_inc = -bit_drop
            max_inc = int(qa["max_class_count"]) - int(qr["max_class_count"])
            actual_cost = (
                int(qa["max_class_count"]),
                sum(int(x) for x in qa["class_counts"]),
                tuple(int(x) for x in qa["class_counts"]),
            )
            robust_cost = (
                int(qr["max_class_count"]),
                sum(int(x) for x in qr["class_counts"]),
                tuple(int(x) for x in qr["class_counts"]),
            )
            objective_inc = actual_cost > robust_cost
            if profile_diff:
                total_profile_diff += 1
                by_mode[key]["profile_diff_count"] += 1
            if bit_drop > 0:
                total_bit_drop += 1
                by_mode[key]["persistent_bit_drop_count"] += 1
            if bit_inc > 0:
                total_bit_increase += 1
                by_mode[key]["persistent_bit_increase_count"] += 1
            if max_inc > 0:
                total_max_increase += 1
                by_mode[key]["max_class_increase_count"] += 1
            if objective_inc:
                total_objective_increase += 1
                by_mode[key]["objective_increase_count"] += 1
            if qif is not None:
                if list(qif["class_counts"]) != list(qr["class_counts"]):
                    total_iface_profile_diff += 1
                    by_mode[key]["iface_profile_diff_count"] += 1
                if int(qif["persistent_bits"]) < int(qr["persistent_bits"]):
                    total_iface_bit_drop += 1
                    by_mode[key]["iface_persistent_bit_drop_count"] += 1
            rec = {
                "rule": int(rule),
                "trace": tm,
                "final": fm,
                "actual_profile": list(qa["class_counts"]),
                "robust_profile": list(qr["class_counts"]),
                "interface_faithful_profile": list(qif["class_counts"]) if qif else None,
                "actual_persistent_bits": int(qa["persistent_bits"]),
                "robust_persistent_bits": int(qr["persistent_bits"]),
                "interface_faithful_persistent_bits": (
                    int(qif["persistent_bits"]) if qif else None
                ),
                "per_time_alphabets": [list(a) for a in B],
                "joint_initial_global_count": len(p.initial_globals),
                "actual_word_count": len({tuple(inp) for _, inp in actual}),
                "robust_word_count": len(robust_words),
            }
            if bit_inc > 0 or max_inc > 0 or objective_inc:
                rec_v = dict(rec)
                rec_v["persistent_bit_increase"] = max(0, bit_inc)
                rec_v["max_class_increase"] = max(0, max_inc)
                rec_v["objective_increase"] = bool(objective_inc)
                violations.append(rec_v)
            if profile_diff and len(profile_diff_examples) < max_examples:
                profile_diff_examples.append(rec)
            if bit_drop > 0 and len(bit_drop_examples) < max_examples:
                bit_drop_examples.append(rec)
    return {
        "name": name,
        "w": w,
        "h": h,
        "N": N,
        "pos": pos,
        "initial_mode": initial_mode,
        "rule_count": len(rules),
        "mode_pair_count": len(mode_pairs),
        "checks": total_checks,
        "profile_diff_count": total_profile_diff,
        "persistent_bit_drop_count": total_bit_drop,
        "persistent_bit_increase_count": total_bit_increase,
        "max_class_increase_count": total_max_increase,
        "objective_increase_count": total_objective_increase,
        "monotonicity_violations": len(violations),
        "violation_examples": violations[:max_examples],
        "interface_faithful_profile_diff_count": total_iface_profile_diff,
        "interface_faithful_persistent_bit_drop_count": total_iface_bit_drop,
        "by_mode": by_mode,
        "bit_drop_examples": bit_drop_examples,
        "profile_diff_examples": profile_diff_examples,
        "note": note,
    }


# ---------------------------------------------------------------------------
# Main result assembly
# ---------------------------------------------------------------------------


def _build_finite_state_results() -> dict:
    n2_delta = ((0, 0), (0, 1))
    n2_final = (0, 1)
    # Smallest n=2 h=2 periodic-phase witness.
    aut_per, robust_words_per = finite_state.fsm_process_and_words("periodic_phase", 2)
    qa = finite_state.fsm_quotient(n2_delta, n2_final, 2, aut_per.allowed_words())
    qr = finite_state.fsm_quotient(n2_delta, n2_final, 2, robust_words_per)
    arb_a = finite_state.fsm_exact_h2_replacement(
        n2_delta, n2_final, 2, aut_per.allowed_words()
    )
    arb_r = finite_state.fsm_exact_h2_replacement(
        n2_delta, n2_final, 2, robust_words_per
    )
    rob_aut = _robust_automaton_for(aut_per.per_time_alphabets(), 2)
    qrep = analysis.quotient_to_replacement(qa, 2)
    ver_q = finite_state.verify_fsm_replacement(
        aut_per, n2_delta, n2_final, 2, qrep
    )
    ver_arb = finite_state.verify_fsm_replacement(
        aut_per, n2_delta, n2_final, 2, arb_a
    )
    ver_arb_r = finite_state.verify_fsm_replacement(
        rob_aut, n2_delta, n2_final, 2, arb_r
    )
    per_proc_acct = aut_per.accounting()
    rob_proc_acct = rob_aut.accounting()
    per_acct_a = accounting.fsm_replacement_accounting(arb_a, 2, 2)
    per_acct_r = accounting.fsm_replacement_accounting(arb_r, 2, 2)
    per_acct_qa = accounting.fsm_quotient_accounting(qa, 2, 2)
    per_acct_qr = accounting.fsm_quotient_accounting(qr, 2, 2)

    # n=2 h=3 parity-constrained witness (quotient only; exact h=3 arbitrary unsupported).
    aut_par = finite_state.fsm_process_and_words("parity_even", 3)[0]
    robust_words_par = finite_state.fsm_process_and_words("parity_even", 3)[1]
    qa_par = finite_state.fsm_quotient(n2_delta, n2_final, 3, aut_par.allowed_words())
    qr_par = finite_state.fsm_quotient(n2_delta, n2_final, 3, robust_words_par)
    rob_aut_par = _robust_automaton_for(aut_par.per_time_alphabets(), 3)
    qrep_par = analysis.quotient_to_replacement(qa_par, 3)
    ver_q_par = finite_state.verify_fsm_replacement(
        aut_par, n2_delta, n2_final, 3, qrep_par
    )

    # n=3 h=2 constant-stream (all-0/all-1) witness.
    n3_delta = ((0, 0), (0, 0), (1, 2))
    n3_final = (0, 1, 0)
    aut_const = finite_state.fsm_process_and_words("constant", 2)[0]
    robust_words_const = finite_state.fsm_process_and_words("constant", 2)[1]
    qa_c = finite_state.fsm_quotient(n3_delta, n3_final, 2, aut_const.allowed_words())
    qr_c = finite_state.fsm_quotient(n3_delta, n3_final, 2, robust_words_const)
    arb_ac = finite_state.fsm_exact_h2_replacement(
        n3_delta, n3_final, 2, aut_const.allowed_words()
    )
    arb_rc = finite_state.fsm_exact_h2_replacement(
        n3_delta, n3_final, 2, robust_words_const
    )
    rob_aut_const = _robust_automaton_for(aut_const.per_time_alphabets(), 2)
    ver_q_c = finite_state.verify_fsm_replacement(
        aut_const, n3_delta, n3_final, 2,
        analysis.quotient_to_replacement(qa_c, 2),
    )
    ver_arb_ac = finite_state.verify_fsm_replacement(
        aut_const, n3_delta, n3_final, 2, arb_ac
    )
    ver_arb_rc = finite_state.verify_fsm_replacement(
        rob_aut_const, n3_delta, n3_final, 2, arb_rc
    )

    # n=3 h=2 occurrence-splitting witness: quotient tie, arbitrary replacement gap.
    n3b_delta = ((0, 0), (0, 1), (1, 0))
    qa_b = finite_state.fsm_quotient(n3b_delta, n3_final, 2, aut_const.allowed_words())
    qr_b = finite_state.fsm_quotient(n3b_delta, n3_final, 2, robust_words_const)
    arb_ab = finite_state.fsm_exact_h2_replacement(
        n3b_delta, n3_final, 2, aut_const.allowed_words()
    )
    arb_rb = finite_state.fsm_exact_h2_replacement(
        n3b_delta, n3_final, 2, robust_words_const
    )
    ver_arb_ab = finite_state.verify_fsm_replacement(
        aut_const, n3b_delta, n3_final, 2, arb_ab
    )
    ver_arb_rb = finite_state.verify_fsm_replacement(
        rob_aut_const, n3b_delta, n3_final, 2, arb_rb
    )
    ver_q_b = finite_state.verify_fsm_replacement(
        aut_const, n3b_delta, n3_final, 2,
        analysis.quotient_to_replacement(qa_b, 2),
    )

    searches = {
        "n2_h2_all_processes": finite_state.exhaustive_small_search(
            2, 2, ["constant", "periodic_phase", "parity_even"]
        ),
        "n2_h3_all_processes": finite_state.exhaustive_small_search(
            2, 3, ["constant", "periodic_phase", "parity_even"]
        ),
        "n3_h2_constant_only": finite_state.exhaustive_small_search(
            3, 2, ["constant"]
        ),
    }
    return {
        "n2_h2_periodic_phase": {
            "name": "finite_state_n2_periodic_phase_h2",
            "n_states": 2,
            "delta": [list(r) for r in n2_delta],
            "final_labels": list(n2_final),
            "h": 2,
            "process": aut_per.summary(),
            "process_accounting": per_proc_acct,
            "robust_process_accounting": rob_proc_acct,
            "actual_words": [list(w) for w in aut_per.allowed_words()],
            "robust_words": [list(w) for w in robust_words_per],
            "per_time_alphabets": [list(a) for a in aut_per.per_time_alphabets()],
            "actual_quotient": analysis.quotient_summary(qa, include_classes=True),
            "robust_quotient": analysis.quotient_summary(qr, include_classes=True),
            "actual_arbitrary_replacement": {
                **_replacement_json(arb_a),
                "verification": _verify_summary(ver_arb),
                "accounting": per_acct_a,
                "combined_with_process": accounting.combine_region_process(
                    per_acct_a, per_proc_acct, full_state_region_bits=1
                ),
            },
            "robust_arbitrary_replacement": {
                **_replacement_json(arb_r),
                "verification": _verify_summary(ver_arb_r),
                "accounting": per_acct_r,
                "combined_with_process": accounting.combine_region_process(
                    per_acct_r, rob_proc_acct, full_state_region_bits=1
                ),
            },
            "quotient_replacement_verification": _verify_summary(ver_q),
            "actual_quotient_accounting": per_acct_qa,
            "robust_quotient_accounting": per_acct_qr,
            "persistent_bit_drop_quotient": int(qr["persistent_bits"]) - int(qa["persistent_bits"]),
            "persistent_bit_drop_arbitrary": ceil_log2(max(arb_r["class_counts"])) - ceil_log2(max(arb_a["class_counts"])),
            "memory_substitution": {
                "region_persistent_bits_actual": int(qa["persistent_bits"]),
                "region_persistent_bits_robust": int(qr["persistent_bits"]),
                "region_bits_saved": int(qr["persistent_bits"]) - int(qa["persistent_bits"]),
                "process_online_state_bits_actual": int(per_proc_acct["process_online_state_bits"]),
                "combined_actual_region_plus_process": int(qa["persistent_bits"]) + int(per_proc_acct["process_online_state_bits"]),
                "combined_robust_region_plus_zero_process": int(qr["persistent_bits"]),
                "combined_robust_region_plus_same_process": int(qr["persistent_bits"]) + int(per_proc_acct["process_online_state_bits"]),
                "full_state_region_bits": 1,
                "full_system_state_bits_actual": 1 + int(per_proc_acct["process_online_state_bits"]),
                "full_system_state_bits_robust": 1,
            },
            "verification_scope": "open_loop_product_all_automaton_paths_x_all_initial_states",
        },
        "n2_h3_parity_even": {
            "name": "finite_state_n2_parity_even_h3",
            "n_states": 2,
            "delta": [list(r) for r in n2_delta],
            "final_labels": list(n2_final),
            "h": 3,
            "process": aut_par.summary(),
            "actual_words": [list(w) for w in aut_par.allowed_words()],
            "robust_words": [list(w) for w in robust_words_par],
            "per_time_alphabets": [list(a) for a in aut_par.per_time_alphabets()],
            "actual_quotient": analysis.quotient_summary(qa_par, include_classes=True),
            "robust_quotient": analysis.quotient_summary(qr_par, include_classes=True),
            "quotient_replacement_verification": _verify_summary(ver_q_par),
            "persistent_bit_drop_quotient": int(qr_par["persistent_bits"]) - int(qa_par["persistent_bits"]),
            "arbitrary_solver_note": "exact arbitrary h=3 solver not implemented in this lane",
            "memory_substitution": {
                "region_persistent_bits_actual": int(qa_par["persistent_bits"]),
                "region_persistent_bits_robust": int(qr_par["persistent_bits"]),
                "region_bits_saved": int(qr_par["persistent_bits"]) - int(qa_par["persistent_bits"]),
                "process_online_state_bits_actual": int(aut_par.accounting()["process_online_state_bits"]),
                "combined_actual_region_plus_process": int(qa_par["persistent_bits"]) + int(aut_par.accounting()["process_online_state_bits"]),
                "combined_robust_region_plus_zero_process": int(qr_par["persistent_bits"]),
                "combined_robust_region_plus_same_process": int(qr_par["persistent_bits"]) + int(aut_par.accounting()["process_online_state_bits"]),
                "full_state_region_bits": 1,
                "full_system_state_bits_actual": 1 + int(aut_par.accounting()["process_online_state_bits"]),
                "full_system_state_bits_robust": 1,
            },
            "verification_scope": "open_loop_product_all_automaton_paths_x_all_initial_states",
        },
        "n3_h2_constant_streams": {
            "name": "finite_state_n3_constant_streams_h2",
            "n_states": 3,
            "delta": [list(r) for r in n3_delta],
            "final_labels": list(n3_final),
            "h": 2,
            "process": aut_const.summary(),
            "process_accounting": aut_const.accounting(),
            "robust_process_accounting": rob_aut_const.accounting(),
            "actual_words": [list(w) for w in aut_const.allowed_words()],
            "robust_words": [list(w) for w in robust_words_const],
            "per_time_alphabets": [list(a) for a in aut_const.per_time_alphabets()],
            "actual_quotient": analysis.quotient_summary(qa_c, include_classes=True),
            "robust_quotient": analysis.quotient_summary(qr_c, include_classes=True),
            "actual_arbitrary_replacement": {
                **_replacement_json(arb_ac),
                "verification": _verify_summary(ver_arb_ac),
                "accounting": accounting.fsm_replacement_accounting(arb_ac, 3, 2),
                "combined_with_process": accounting.combine_region_process(
                    accounting.fsm_replacement_accounting(arb_ac, 3, 2),
                    aut_const.accounting(),
                    full_state_region_bits=2,
                ),
            },
            "robust_arbitrary_replacement": {
                **_replacement_json(arb_rc),
                "verification": _verify_summary(ver_arb_rc),
                "accounting": accounting.fsm_replacement_accounting(arb_rc, 3, 2),
                "combined_with_process": accounting.combine_region_process(
                    accounting.fsm_replacement_accounting(arb_rc, 3, 2),
                    rob_aut_const.accounting(),
                    full_state_region_bits=2,
                ),
            },
            "quotient_replacement_verification": _verify_summary(ver_q_c),
            "persistent_bit_drop_quotient": int(qr_c["persistent_bits"]) - int(qa_c["persistent_bits"]),
            "persistent_bit_drop_arbitrary": ceil_log2(max(arb_rc["class_counts"])) - ceil_log2(max(arb_ac["class_counts"])),
            "memory_substitution": {
                "region_persistent_bits_actual": int(qa_c["persistent_bits"]),
                "region_persistent_bits_robust": int(qr_c["persistent_bits"]),
                "region_bits_saved": int(qr_c["persistent_bits"]) - int(qa_c["persistent_bits"]),
                "process_online_state_bits_actual": int(aut_const.accounting()["process_online_state_bits"]),
                "combined_actual_region_plus_process": int(qa_c["persistent_bits"]) + int(aut_const.accounting()["process_online_state_bits"]),
                "combined_robust_region_plus_zero_process": int(qr_c["persistent_bits"]),
                "combined_robust_region_plus_same_process": int(qr_c["persistent_bits"]) + int(aut_const.accounting()["process_online_state_bits"]),
                "full_state_region_bits": 2,
                "full_system_state_bits_actual": 2 + int(aut_const.accounting()["process_online_state_bits"]),
                "full_system_state_bits_robust": 2,
            },
            "verification_scope": "open_loop_product_all_automaton_paths_x_all_initial_states",
        },
        "n3_h2_occurrence_splitting": {
            "name": "finite_state_n3_occurrence_splitting_h2",
            "n_states": 3,
            "delta": [list(r) for r in n3b_delta],
            "final_labels": list(n3_final),
            "h": 2,
            "process": aut_const.summary(),
            "actual_words": [list(w) for w in aut_const.allowed_words()],
            "robust_words": [list(w) for w in robust_words_const],
            "actual_quotient": analysis.quotient_summary(qa_b, include_classes=True),
            "robust_quotient": analysis.quotient_summary(qr_b, include_classes=True),
            "quotient_replacement_verification": _verify_summary(ver_q_b),
            "actual_arbitrary_replacement": {
                **_replacement_json(arb_ab),
                "verification": _verify_summary(ver_arb_ab),
            },
            "robust_arbitrary_replacement": {
                **_replacement_json(arb_rb),
                "verification": _verify_summary(ver_arb_rb),
            },
            "quotient_tie": int(qa_b["persistent_bits"]) == int(qr_b["persistent_bits"]),
            "persistent_bit_drop_arbitrary": ceil_log2(max(arb_rb["class_counts"])) - ceil_log2(max(arb_ab["class_counts"])),
            "memory_substitution": {
                "region_persistent_bits_actual_quotient": int(qa_b["persistent_bits"]),
                "region_persistent_bits_robust_quotient": int(qr_b["persistent_bits"]),
                "region_persistent_bits_actual_arbitrary": int(ceil_log2(max(arb_ab["class_counts"]))),
                "region_persistent_bits_robust_arbitrary": int(ceil_log2(max(arb_rb["class_counts"]))),
                "process_online_state_bits_actual": int(aut_const.accounting()["process_online_state_bits"]),
                "combined_actual_arbitrary_plus_process": int(ceil_log2(max(arb_ab["class_counts"]))) + int(aut_const.accounting()["process_online_state_bits"]),
                "combined_robust_arbitrary_plus_zero_process": int(ceil_log2(max(arb_rb["class_counts"]))),
                "combined_robust_arbitrary_plus_same_process": int(ceil_log2(max(arb_rb["class_counts"]))) + int(aut_const.accounting()["process_online_state_bits"]),
                "full_state_region_bits": 2,
            },
            "note": (
                "contextual partition quotient does not drop, but exact arbitrary layered "
                "replacement drops from 2 bits to 1 bit by occurrence splitting"
            ),
        },
        "exhaustive_searches": searches,
    }


def _build_rule6_analysis() -> dict:
    process = proc.feedback_ring_process(
        "rule6_ring4_all", 6, 2, 2, 4, pos=0, initial_mode="all"
    )
    witness = build_feedback_witness(
        "rule6_ring4_all_none_parity",
        rule=6,
        w=2,
        h=2,
        N=4,
        trace_modes=("none", "none"),
        final_mode="parity",
        search="two_state",
        store_rollouts=True,
    )
    # Independent reproduction of Round-4 lane-3 tables and cross-verification.
    lane3 = lane3_rp.rule6_witness()
    l3cr = lane3["coupled_replacement"]
    l3_repl = {
        "class_counts": tuple(l3cr["class_counts"]),
        "initial_map": {int(k): int(v) for k, v in l3cr["initial_map"].items()},
        "transition_table": [
            {
                (int(k.split(",")[0]), int(k.split(",")[1])): int(v)
                for k, v in tab.items()
            }
            for tab in l3cr["transition_table"]
        ],
        "trace_class_labels": [
            {int(k): int(v) for k, v in row.items()}
            for row in l3cr["trace_class_labels"]
        ],
        "final_class_labels": {
            int(k): int(v) for k, v in l3cr["final_class_labels"].items()
        },
        "interface_outputs": [
            {int(k): int(v) for k, v in row.items()}
            for row in l3cr["interface_outputs"]
        ],
    }
    ver_our_on_l3 = analysis.verify_coupled_feedback_ring(
        process, l3_repl, ("none", "none"), "parity"
    )
    # Our generated replacement checked by the lane-3 independent verifier.
    our = witness["coupled_replacement"]
    our_repl = {
        "class_counts": tuple(our["class_counts"]),
        "initial_map": {int(k): int(v) for k, v in our["initial_map"].items()},
        "transition_table": [
            {
                (int(k.split(",")[0]), int(k.split(",")[1])): int(v)
                for k, v in tab.items()
            }
            for tab in our["transition_table"]
        ],
        "trace_class_labels": [
            {int(k): int(v) for k, v in row.items()}
            for row in our["trace_class_labels"]
        ],
        "final_class_labels": {
            int(k): int(v) for k, v in our["final_class_labels"].items()
        },
        "interface_outputs": [
            {int(k): int(v) for k, v in row.items()}
            for row in our["interface_outputs"]
        ],
    }
    ver_lane3_on_ours = lane3_rp.verify_coupled_ring_replacement(
        6, 2, 2, 4, 0, "all", our_repl, ["none", "none"], "parity"
    )
    return {
        "witness": witness,
        "lane3_crosscheck": {
            "lane3_quotient_class_counts": lane3["quotient"]["class_counts"],
            "lane3_coupled_class_counts": l3cr["class_counts"],
            "lane3_reported_exact_coupled_persistent_bits": lane3["coupled_replacement"]["exact_coupled_persistent_bits"],
            "our_verifier_on_lane3_replacement": _verify_summary(ver_our_on_l3),
            "lane3_verifier_on_our_replacement": _verify_summary(ver_lane3_on_ours),
            "same_initial_map": (
                {int(k): int(v) for k, v in l3cr["initial_map"].items()}
                == {int(k): int(v) for k, v in our["initial_map"].items()}
            ),
            "lane3_lifting_relation_pairs_noninitial": int(
                lane3["coupled_replacement"]["accounting"]["lifting_relation_pairs_noninitial"]
            ),
            "lane3_standalone_constant_compressed_bits": int(
                lane3["coupled_replacement"]["accounting"]["standalone_description_bits_constant_interface_compressed"]
            ),
            "lane3_conservative_description_with_lifting_bits": int(
                lane3["coupled_replacement"]["accounting"]["conservative_description_with_lifting_bits"]
            ),
        },
        "temporal_correlation_analysis": {
            "per_time_alphabets": witness["per_time_alphabets"],
            "trajectory_quotient_actual": witness["actual_quotient"],
            "alphabet_abstraction_robust": witness["robust_td_quotient"],
            "interface_faithful_actual": witness["interface_faithful_actual_quotient"],
            "conclusion": (
                "The coupled ring's per-time alphabets are full {0,1,2,3}, so the robust "
                "alphabet quotient is [4,4,2]; exact ring trajectories reduce the open-loop "
                "trajectory quotient to [4,3,2] (same 2 persistent bits). Requiring endpoint-"
                "pair interface faithfulness restores [4,4,2]. The 1-bit coupled replacement "
                "uses unobserved constant interface output 0 and occurrence splitting; its "
                "terminal parity takes both values, giving the exact 1-bit lower bound."
            ),
        },
    }


def _build_autonomous_witness() -> dict:
    process = proc.autonomous_exterior_ca(
        "periodic_ext_m2_rule5", 5, 2, 2, mode="periodic_cycle"
    )
    return build_open_loop_witness(
        "autonomous_periodic_ext_m2_hom_rule5_h2",
        rule=5,
        w=2,
        h=2,
        automaton=process,
        trace_modes=("none", "none"),
        final_mode="parity",
        compute_exact_h2=True,
        sensor_task=True,
        actuator_task=False,
    )


def _build_same_alphabet_comparison() -> dict:
    rule, w, h = 136, 2, 3
    trace_modes = ("none",) * h
    final_mode = "parity"
    rob_aut = proc.cartesian_alphabet_automaton("robust_const_alphabet", [(0, 3)] * h, h)
    const_aut = proc.constant_streams("constant_03", (0, 3), h)
    parity_aut = proc.parity_streams("parity_even_03", (0, 3), h, parity=0)
    periodic_aut = proc.periodic_phase_streams("periodic_03", (0, 3), h)
    specs = [
        ("robust_alphabet_cartesian", rob_aut),
        ("constant_streams", const_aut),
        ("parity_even_streams", parity_aut),
        ("periodic_phase_streams", periodic_aut),
    ]
    rows = {}
    for label, aut in specs:
        an = analysis.open_loop_ca_analysis(
            rule, w, h, aut, trace_modes, final_mode, include_classes=True
        )
        robust_trajs = an["_robust_trajs"]
        actual_trajs = an["_actual_trajs"]
        step = lambda x, b: core.block_step(rule, w, int(x), int(b))
        trace_fn = lambda state, t: core.trace_label(int(state), w, trace_modes[int(t)])
        final_fn = lambda state: core.final_label(int(state), w, final_mode)
        qrep = analysis.quotient_to_replacement(an["_q_actual"], h)
        ver_q = analysis.verify_open_loop_replacement(
            aut, step, trace_fn, final_fn, h, list(range(1 << w)), qrep
        )
        sensor = tasks.sensor_task_summary(actual_trajs, robust_trajs, w, h)
        sensor["all_actual_optimal_masks_feasible"] = all(
            tasks.sensor_mask_feasible(actual_trajs, w, h, m)
            for m in sensor["actual"]["optimal_masks"]
        )
        sensor["all_robust_optimal_masks_feasible"] = all(
            tasks.sensor_mask_feasible(robust_trajs, w, h, m)
            for m in sensor["robust_alphabet"]["optimal_masks"]
        )
        actual_words = sorted({tuple(int(b) for b in inp) for _, inp in actual_trajs})
        robust_words = list(product(*[tuple(a) for a in an["per_time_alphabets"]]))
        actuator = tasks.actuator_task_summary(rule, w, h, actual_words, robust_words)
        actuator["actual_optimal_masks_bruteforce"] = [
            tasks.verify_actuator_mask_bruteforce(rule, w, h, actual_words, m)
            for m in actuator["actual"]["optimal_masks"]
        ]
        actuator["robust_optimal_masks_bruteforce"] = [
            tasks.verify_actuator_mask_bruteforce(rule, w, h, robust_words, m)
            for m in actuator["robust_alphabet"]["optimal_masks"]
        ]
        rows[label] = {
            "process_summary": aut.summary(),
            "actual_words": [list(x) for x in aut.allowed_words()],
            "robust_words_count": int(an["robust_word_count"]),
            "per_time_alphabets": [list(a) for a in an["per_time_alphabets"]],
            "quotient": analysis.quotient_summary(an["_q_actual"], include_classes=True),
            "robust_quotient": analysis.quotient_summary(an["_q_robust"], include_classes=True),
            "quotient_replacement_verification": _verify_summary(ver_q),
            "sensor_task": sensor,
            "actuator_task": actuator,
            "process_accounting": aut.accounting(),
            "quotient_accounting": accounting.ca_quotient_accounting(
                an["_q_actual"], w, h, trace_modes, final_mode
            ),
        }
    return {
        "rule": rule,
        "w": w,
        "h": h,
        "trace_modes": list(trace_modes),
        "final_mode": final_mode,
        "common_per_time_alphabets": [[0, 3]] * h,
        "rows": rows,
        "note": (
            "All four processes have identical per-time alphabets {0,3} at every layer "
            "but different allowed trajectory sets; memory and actuator minima differ."
        ),
    }


def build_results() -> dict:
    results: dict = {
        "lane": "round5-lane4-boundary-ca",
        "model": (
            "exact finite-horizon CA blocks with open-loop layered boundary automata "
            "and feedback-coupled ring exterior processes; robust per-time alphabet "
            "Cartesian abstraction; exact contextual quotients and h<=2 arbitrary "
            "layered replacements; product-verified witnesses; sensor/actuator tasks"
        ),
        "parameters": {
            "all_rules": [0, 255],
            "heldout_rules": HELDOUT_RULES,
            "ca_mode_pairs": [list(x) for x in CA_MODE_PAIRS],
            "output_alphabets": list(OUTPUT_ALPHABETS),
        },
        "finite_state_witnesses": _build_finite_state_results(),
        "ca_witnesses": {},
        "feedback_witnesses": {},
        "scans": {},
        "same_alphabet_process_comparison": _build_same_alphabet_comparison(),
        "coverage_limits": [
            "exact arbitrary layered replacement solver is bounded to h<=2; h>=3 scans and findings are exact contextual quotient statements plus product-verified quotient replacements",
            "finite-state exhaustive searches are exact over n=2 binary machines for h=2,3 and n=3 constant-stream h=2; no larger-n exhaustive claim",
            "CA scans cover declared small widths/horizons (w<=3 for quotient scans, w<=4 for held-out sensor/actuator tasks); no asymptotic claim",
            "feedback-ring scans report exact trajectory-quotient reductions; only explicitly listed feedback witnesses have coupled-product replacement certificates",
            "actuator tasks use open-loop boundary processes (independent boundary streams); actuator-modified endpoint feedback on coupled rings is not modeled",
            "no stochastic boundary process or stationary (infinite-horizon) quotient is analyzed",
        ],
    }

    # Smallest CA witnesses.
    w1_rule4 = proc.periodic_phase_streams("periodic03", (0, 3), 2)
    results["ca_witnesses"]["smallest_w1_h2_rule4_periodic03"] = build_open_loop_witness(
        "smallest_ca_w1_h2_rule4_periodic03",
        rule=4,
        w=1,
        h=2,
        automaton=w1_rule4,
        trace_modes=("none", "none"),
        final_mode="parity",
        compute_exact_h2=True,
    )
    w2_rule10 = proc.constant_streams("constant03", (0, 3), 2)
    results["ca_witnesses"]["w2_h2_rule10_constant03"] = build_open_loop_witness(
        "w2_h2_rule10_constant03",
        rule=10,
        w=2,
        h=2,
        automaton=w2_rule10,
        trace_modes=("none", "none"),
        final_mode="parity",
        compute_exact_h2=True,
        sensor_task=False,
        actuator_task=False,
    )
    w2_periodic = proc.periodic_phase_streams("periodic03", (0, 3), 2)
    results["ca_witnesses"]["w2_h2_rule4_periodic03_actuator"] = build_open_loop_witness(
        "w2_h2_rule4_periodic03_actuator",
        rule=4,
        w=2,
        h=2,
        automaton=w2_periodic,
        trace_modes=("none", "none"),
        final_mode="parity",
        compute_exact_h2=True,
        sensor_task=True,
        actuator_task=True,
    )
    # Held-out h=3 constant-stream witness (quotient; no exact h>=3 arbitrary solver).
    ho_rule75 = proc.constant_streams("constant03", (0, 3), 3)
    results["ca_witnesses"]["heldout_w2_h3_rule75_constant03"] = build_open_loop_witness(
        "heldout_w2_h3_rule75_constant03",
        rule=75,
        w=2,
        h=3,
        automaton=ho_rule75,
        trace_modes=("none",) * 3,
        final_mode="parity",
        compute_exact_h2=False,
        sensor_task=False,
        actuator_task=False,
    )
    # Sensor witness held-out rule 178.
    results["ca_witnesses"]["heldout_sensor_w2_h3_rule178_constant03"] = build_open_loop_witness(
        "heldout_sensor_w2_h3_rule178_constant03",
        rule=178,
        w=2,
        h=3,
        automaton=ho_rule75,
        trace_modes=("none",) * 3,
        final_mode="parity",
        compute_exact_h2=False,
        sensor_task=True,
        actuator_task=True,
    )
    # Actuator witness held-out rule 58.
    results["ca_witnesses"]["heldout_actuator_w2_h3_rule58_constant03"] = build_open_loop_witness(
        "heldout_actuator_w2_h3_rule58_constant03",
        rule=58,
        w=2,
        h=3,
        automaton=ho_rule75,
        trace_modes=("none",) * 3,
        final_mode="parity",
        compute_exact_h2=False,
        sensor_task=True,
        actuator_task=True,
    )
    # Autonomous exterior CA / hidden initial exterior state witness.
    results["ca_witnesses"]["autonomous_periodic_ext_m2_rule5_h2"] = _build_autonomous_witness()

    # Verified sensor/actuator mask brute-force checks for explicit witnesses.
    sensor_witness = results["ca_witnesses"]["heldout_sensor_w2_h3_rule178_constant03"]
    act_witness = results["ca_witnesses"]["heldout_actuator_w2_h3_rule58_constant03"]
    r178_words = sorted({tuple(int(b) for b in inp) for _, inp in analysis.trajs_from_words(
        lambda x, b: core.block_step(178, 2, x, b),
        range(4),
        proc.constant_streams("c", (0, 3), 3).allowed_words(),
        3,
    )})
    r58_words = sorted({tuple(int(b) for b in inp) for _, inp in analysis.trajs_from_words(
        lambda x, b: core.block_step(58, 2, x, b),
        range(4),
        proc.constant_streams("c", (0, 3), 3).allowed_words(),
        3,
    )})
    r178_actual_trajs = analysis.trajs_from_words(
        lambda x, b: core.block_step(178, 2, x, b),
        range(4), proc.constant_streams("c", (0, 3), 3).allowed_words(), 3,
    )
    r178_robust_trajs = analysis.trajs_from_words(
        lambda x, b: core.block_step(178, 2, x, b),
        range(4), list(product((0, 3), repeat=3)), 3,
    )
    results["ca_witnesses"]["heldout_sensor_w2_h3_rule178_constant03"]["sensor_mask_verification"] = {
        "actual_optimal_masks": list(sensor_witness["sensor_task"]["actual"]["optimal_masks"]),
        "actual_optimal_masks_feasible": {
            str(m): tasks.sensor_mask_feasible(r178_actual_trajs, 2, 3, m)
            for m in sensor_witness["sensor_task"]["actual"]["optimal_masks"]
        },
        "robust_optimal_masks": list(sensor_witness["sensor_task"]["robust_alphabet"]["optimal_masks"]),
        "robust_optimal_masks_feasible": {
            str(m): tasks.sensor_mask_feasible(r178_robust_trajs, 2, 3, m)
            for m in sensor_witness["sensor_task"]["robust_alphabet"]["optimal_masks"]
        },
    }
    act_witness["actuator_mask_verification"] = {
        "actual_optimal_masks": list(act_witness["actuator_task"]["actual"]["optimal_masks"]),
        "actual_optimal_masks_bruteforce": [
            tasks.verify_actuator_mask_bruteforce(58, 2, 3, r58_words, m)
            for m in act_witness["actuator_task"]["actual"]["optimal_masks"]
        ],
        "robust_optimal_masks": list(act_witness["actuator_task"]["robust_alphabet"]["optimal_masks"]),
        "robust_optimal_masks_bruteforce": [
            tasks.verify_actuator_mask_bruteforce(
                58, 2, 3, list(product((0, 3), repeat=3)), m
            )
            for m in act_witness["actuator_task"]["robust_alphabet"]["optimal_masks"]
        ],
    }
    r4_witness = results["ca_witnesses"]["w2_h2_rule4_periodic03_actuator"]
    r4_words_actual = sorted({tuple(int(b) for b in wd) for wd in w2_periodic.allowed_words()})
    r4_words_robust = list(product((0, 3), repeat=2))
    r4_witness["actuator_mask_verification"] = {
        "actual_optimal_masks": list(r4_witness["actuator_task"]["actual"]["optimal_masks"]),
        "actual_optimal_masks_bruteforce": [
            tasks.verify_actuator_mask_bruteforce(4, 2, 2, r4_words_actual, m)
            for m in r4_witness["actuator_task"]["actual"]["optimal_masks"]
        ],
        "robust_optimal_masks": list(r4_witness["actuator_task"]["robust_alphabet"]["optimal_masks"]),
        "robust_optimal_masks_bruteforce": [
            tasks.verify_actuator_mask_bruteforce(4, 2, 2, r4_words_robust, m)
            for m in r4_witness["actuator_task"]["robust_alphabet"]["optimal_masks"]
        ],
    }

    # Feedback-coupled ring witnesses.
    results["feedback_witnesses"]["rule6_round4_reproduction"] = _build_rule6_analysis()
    results["feedback_witnesses"]["rule22_nontrivial_one_bit"] = build_feedback_witness(
        "rule22_ring4_all_none_parity",
        rule=22,
        w=2,
        h=2,
        N=4,
        trace_modes=("none", "none"),
        final_mode="parity",
        search="two_state",
        store_rollouts=True,
    )
    results["feedback_witnesses"]["rule8_nilpotent_zero_bit"] = build_feedback_witness(
        "rule8_ring4_all_none_parity",
        rule=8,
        w=2,
        h=2,
        N=4,
        trace_modes=("none", "none"),
        final_mode="parity",
        search="one_state",
        store_rollouts=True,
    )
    results["feedback_witnesses"]["rule2_quotient_reduction_without_coupled_certificate"] = build_feedback_witness(
        "rule2_ring4_all_none_parity",
        rule=2,
        w=2,
        h=2,
        N=4,
        trace_modes=("none", "none"),
        final_mode="parity",
        search="none",
    )

    # Scans.
    scans = results["scans"]
    scans["open_w1_h2_all256_constant03"] = scan_open_loop(
        "open_w1_h2_all256_constant03", 1, 2, ALL_RULES,
        lambda r: proc.constant_streams("constant03", (0, 3), 2),
        note="w=1,h=2 all rules, all-0/all-1 streams; no persistent bit drops",
    )
    scans["open_w1_h2_all256_parity03"] = scan_open_loop(
        "open_w1_h2_all256_parity03", 1, 2, ALL_RULES,
        lambda r: proc.parity_streams("parity03", (0, 3), 2, parity=0),
        note="w=1,h=2 parity even equals constant streams at h=2",
    )
    scans["open_w1_h2_all256_periodic03"] = scan_open_loop(
        "open_w1_h2_all256_periodic03", 1, 2, ALL_RULES,
        lambda r: proc.periodic_phase_streams("periodic03", (0, 3), 2),
        note="w=1,h=2 periodic phases; smallest CA witness family",
    )
    scans["open_w1_h3_all256_parity03"] = scan_open_loop(
        "open_w1_h3_all256_parity03", 1, 3, ALL_RULES,
        lambda r: proc.parity_streams("parity03", (0, 3), 3, parity=0),
        note="w=1,h=3 parity-even streams (4 words)",
    )
    scans["open_w2_h2_all256_constant03"] = scan_open_loop(
        "open_w2_h2_all256_constant03", 2, 2, ALL_RULES,
        lambda r: proc.constant_streams("constant03", (0, 3), 2),
        note="w=2,h=2 all rules, all-0/all-1 streams",
    )
    scans["open_w2_h2_all256_periodic03"] = scan_open_loop(
        "open_w2_h2_all256_periodic03", 2, 2, ALL_RULES,
        lambda r: proc.periodic_phase_streams("periodic03", (0, 3), 2),
        note="w=2,h=2 all rules, periodic phases 03/30",
    )
    scans["open_w2_h3_all256_constant03"] = scan_open_loop(
        "open_w2_h3_all256_constant03", 2, 3, ALL_RULES,
        lambda r: proc.constant_streams("constant03", (0, 3), 3),
        mode_pairs=[("none", "parity"), ("none", "full"), ("pair", "parity")],
        note="w=2,h=3 all rules, constant streams",
    )
    scans["open_w2_h3_all256_parity03"] = scan_open_loop(
        "open_w2_h3_all256_parity03", 2, 3, ALL_RULES,
        lambda r: proc.parity_streams("parity03", (0, 3), 3, parity=0),
        mode_pairs=[("none", "parity"), ("none", "full"), ("pair", "parity")],
        note="w=2,h=3 all rules, parity-even streams",
    )
    scans["open_w2_h3_all256_periodic03"] = scan_open_loop(
        "open_w2_h3_all256_periodic03", 2, 3, ALL_RULES,
        lambda r: proc.periodic_phase_streams("periodic03", (0, 3), 3),
        mode_pairs=[("none", "parity"), ("none", "full"), ("pair", "parity")],
        note="w=2,h=3 all rules, periodic phases 030/303",
    )
    scans["open_heldout_w2_h3_constant03"] = scan_open_loop(
        "open_heldout_w2_h3_constant03", 2, 3, HELDOUT_RULES,
        lambda r: proc.constant_streams("constant03", (0, 3), 3),
        note="held-out 16 rules, w=2,h=3 constant streams",
    )
    scans["open_heldout_w2_h3_parity03"] = scan_open_loop(
        "open_heldout_w2_h3_parity03", 2, 3, HELDOUT_RULES,
        lambda r: proc.parity_streams("parity03", (0, 3), 3, parity=0),
        note="held-out 16 rules, w=2,h=3 parity-even streams",
    )
    scans["open_heldout_w3_h2_constant03"] = scan_open_loop(
        "open_heldout_w3_h2_constant03", 3, 2, HELDOUT_RULES,
        lambda r: proc.constant_streams("constant03", (0, 3), 2),
        mode_pairs=[("none", "parity"), ("none", "full"), ("left", "full")],
        note="held-out 16 rules, w=3,h=2 constant streams",
    )
    scans["open_heldout_w3_h2_periodic03"] = scan_open_loop(
        "open_heldout_w3_h2_periodic03", 3, 2, HELDOUT_RULES,
        lambda r: proc.periodic_phase_streams("periodic03", (0, 3), 2),
        mode_pairs=[("none", "parity"), ("none", "full"), ("left", "full")],
        note="held-out 16 rules, w=3,h=2 periodic phases",
    )
    scans["autonomous_periodic_ext_m2_h2_all256"] = scan_open_loop(
        "autonomous_periodic_ext_m2_h2_all256", 2, 2, ALL_RULES,
        lambda r: proc.autonomous_exterior_ca(
            f"periodic_ext_m2_r{r}", r, 2, 2, mode="periodic_cycle"
        ),
        mode_pairs=[("none", "parity"), ("none", "full"), ("pair", "parity")],
        note="autonomous periodic exterior cycle m=2, homogeneous exterior rule, hidden 4 ext initial states",
    )
    scans["autonomous_frozen_block_ext_m2_h2_all256"] = scan_open_loop(
        "autonomous_frozen_block_ext_m2_h2_all256", 2, 2, ALL_RULES,
        lambda r: proc.autonomous_exterior_ca(
            f"frozen_ext_m2_r{r}", r, 2, 2, mode="frozen_block", freeze=0
        ),
        mode_pairs=[("none", "parity"), ("none", "full"), ("pair", "parity")],
        note="autonomous exterior path with frozen-zero block boundary, m=2, hidden 4 ext initial states",
    )
    scans["feedback_ring_w2_h2_N4_all256"] = scan_feedback_ring(
        "feedback_ring_w2_h2_N4_all256", 2, 2, 4, ALL_RULES,
        note="homogeneous ring N=4 all initial globals; exact trajectory quotient vs robust alphabet",
    )
    scans["feedback_ring_w2_h3_N4_heldout"] = scan_feedback_ring(
        "feedback_ring_w2_h3_N4_heldout", 2, 3, 4, HELDOUT_RULES,
        note="held-out 16 rules homogeneous ring N=4 h=3",
    )
    scans["feedback_ring_w3_h2_N4_heldout"] = scan_feedback_ring(
        "feedback_ring_w3_h2_N4_heldout", 3, 2, 4, HELDOUT_RULES,
        mode_pairs=[("none", "parity"), ("none", "full"), ("left", "full")],
        note="held-out 16 rules homogeneous ring N=4 (m=1) w=3 h=2",
    )
    scans["sensor_w2_h2_all256_constant03"] = scan_sensors(
        "sensor_w2_h2_all256_constant03", 2, 2, ALL_RULES,
        lambda r: proc.constant_streams("constant03", (0, 3), 2),
    )
    scans["sensor_w2_h2_all256_periodic03"] = scan_sensors(
        "sensor_w2_h2_all256_periodic03", 2, 2, ALL_RULES,
        lambda r: proc.periodic_phase_streams("periodic03", (0, 3), 2),
    )
    scans["sensor_heldout_w2_h3_constant03"] = scan_sensors(
        "sensor_heldout_w2_h3_constant03", 2, 3, HELDOUT_RULES,
        lambda r: proc.constant_streams("constant03", (0, 3), 3),
    )
    scans["sensor_heldout_w2_h3_parity03"] = scan_sensors(
        "sensor_heldout_w2_h3_parity03", 2, 3, HELDOUT_RULES,
        lambda r: proc.parity_streams("parity03", (0, 3), 3),
    )
    scans["sensor_w3_h2_all256_constant03"] = scan_sensors(
        "sensor_w3_h2_all256_constant03", 3, 2, ALL_RULES,
        lambda r: proc.constant_streams("constant03", (0, 3), 2),
    )
    scans["sensor_heldout_w4_h2_constant03"] = scan_sensors(
        "sensor_heldout_w4_h2_constant03", 4, 2, HELDOUT_RULES,
        lambda r: proc.constant_streams("constant03", (0, 3), 2),
    )
    scans["sensor_autonomous_periodic_ext_m2_h2_all256"] = scan_sensors(
        "sensor_autonomous_periodic_ext_m2_h2_all256", 2, 2, ALL_RULES,
        lambda r: proc.autonomous_exterior_ca(
            f"periodic_ext_m2_r{r}", r, 2, 2, mode="periodic_cycle"
        ),
    )
    scans["actuator_w2_h2_all256_constant03"] = scan_actuators(
        "actuator_w2_h2_all256_constant03", 2, 2, ALL_RULES,
        lambda r: proc.constant_streams("constant03", (0, 3), 2),
    )
    scans["actuator_w2_h2_all256_periodic03"] = scan_actuators(
        "actuator_w2_h2_all256_periodic03", 2, 2, ALL_RULES,
        lambda r: proc.periodic_phase_streams("periodic03", (0, 3), 2),
    )
    scans["actuator_heldout_w2_h3_constant03"] = scan_actuators(
        "actuator_heldout_w2_h3_constant03", 2, 3, HELDOUT_RULES,
        lambda r: proc.constant_streams("constant03", (0, 3), 3),
    )
    scans["actuator_heldout_w2_h3_parity03"] = scan_actuators(
        "actuator_heldout_w2_h3_parity03", 2, 3, HELDOUT_RULES,
        lambda r: proc.parity_streams("parity03", (0, 3), 3),
    )
    scans["actuator_w3_h2_all256_constant03"] = scan_actuators(
        "actuator_w3_h2_all256_constant03", 3, 2, ALL_RULES,
        lambda r: proc.constant_streams("constant03", (0, 3), 2),
    )
    scans["actuator_heldout_w4_h2_constant03"] = scan_actuators(
        "actuator_heldout_w4_h2_constant03", 4, 2, HELDOUT_RULES,
        lambda r: proc.constant_streams("constant03", (0, 3), 2),
    )
    scans["actuator_autonomous_periodic_ext_m2_h2_all256"] = scan_actuators(
        "actuator_autonomous_periodic_ext_m2_h2_all256", 2, 2, ALL_RULES,
        lambda r: proc.autonomous_exterior_ca(
            f"periodic_ext_m2_r{r}", r, 2, 2, mode="periodic_cycle"
        ),
    )

    results["verification_summary"] = {
        "ca_witnesses_product_verified": [
            k for k, v in results["ca_witnesses"].items()
            if isinstance(v, dict)
            and v.get("quotient_replacement_verification", {}).get("ok")
        ],
        "feedback_witnesses_coupled_verified": [
            k for k, v in results["feedback_witnesses"].items()
            if isinstance(v, dict)
            and (
                (v.get("coupled_replacement") and v["coupled_replacement"].get("verification", {}).get("ok"))
                or (
                    v.get("witness", {}).get("coupled_replacement")
                    and v["witness"]["coupled_replacement"].get("verification", {}).get("ok")
                )
            )
        ],
        "finite_state_product_verified": [
            "n2_h2_periodic_phase",
            "n2_h3_parity_even",
            "n3_h2_constant_streams",
            "n3_h2_occurrence_splitting",
        ],
        "scan_monotonicity_violations": sum(
            int(v.get("monotonicity_violations", 0))
            for v in results["scans"].values()
        ),
        "scan_persistent_bit_increase_count": sum(
            int(v.get("persistent_bit_increase_count", 0))
            for v in results["scans"].values()
        ),
        "scan_max_class_increase_count": sum(
            int(v.get("max_class_increase_count", 0))
            for v in results["scans"].values()
        ),
        "scan_objective_increase_count": sum(
            int(v.get("objective_increase_count", 0))
            for v in results["scans"].values()
        ),
    }
    return results


def write_outputs() -> dict:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    results = _clean(build_results())
    results_bytes = (json.dumps(results, indent=1, sort_keys=True) + "\n").encode()
    (DATA_DIR / "results.json").write_bytes(results_bytes)
    source_files = sorted(LANE_DIR.glob("*.py"))
    manifest = {
        "lane": "round5-lane4-boundary-ca",
        "parameters": results["parameters"],
        "results_file": "results.json",
        "results_bytes": len(results_bytes),
        "results_sha256": _sha256_bytes(results_bytes),
        "source_sha256": {
            p.name: _sha256_file(p) for p in source_files
        },
    }
    (DATA_DIR / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n"
    )
    return manifest


if __name__ == "__main__":
    m = write_outputs()
    print(json.dumps(m, indent=2, sort_keys=True))
