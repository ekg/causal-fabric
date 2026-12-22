"""Round-5 lane-8 independent audit of amortized shared-program accounting.

The threshold arithmetic is re-derived from
``M_A(n) = p_A + n s_A`` vs ``M_B(n) = p_B + n s_B`` and checked by brute
force over a finite grid.  Independent CA examples use the fresh quotient
solver in ``core.py``.  An optional audit reads a lane-2 ``results.json`` and
recomputes storage-only vs runtime-op-weighted and rule-table-charged
thresholds from its raw mode fields; no lane-2 module is imported.
"""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

from . import core


# ---------------------------------------------------------------------------
# Exact affine threshold arithmetic (fresh)
# ---------------------------------------------------------------------------


def first_strict_a_win(pa: int, sa: int, pb: int, sb: int) -> Optional[int]:
    """Smallest n >= 1 with pa + n*sa < pb + n*sb, or None if never.

    Ties are not wins.  This is the fresh reference implementation used to
    audit both lane-1 and lane-2 threshold helpers.
    """
    dp = pa - pb
    ds = sa - sb
    if ds == 0:
        return 1 if dp < 0 else None
    if ds < 0:
        saving = -ds
        if dp <= 0:
            return 1
        return dp // saving + 1
    # ds > 0: A only wins if it starts cheaper
    if dp >= 0:
        return None
    max_n = (-dp - 1) // ds
    return 1 if max_n >= 1 else None


def threshold_bruteforce(
    pa: int, sa: int, pb: int, sb: int, nmax: int = 200
) -> Optional[int]:
    for n in range(1, nmax + 1):
        if pa + n * sa < pb + n * sb:
            return n
    return None


def threshold_grid_audit(limit: int = 6) -> Dict[str, Any]:
    """Cross-check the closed form against brute force on [0,limit]^4."""
    checked = 0
    mismatches = 0
    for pa in range(limit + 1):
        for sa in range(limit + 1):
            for pb in range(limit + 1):
                for sb in range(limit + 1):
                    checked += 1
                    if first_strict_a_win(pa, sa, pb, sb) != threshold_bruteforce(
                        pa, sa, pb, sb
                    ):
                        mismatches += 1
    return {"grid_limit": limit, "checked": checked, "mismatches": mismatches}


# ---------------------------------------------------------------------------
# Independent small CA amortized examples
# ---------------------------------------------------------------------------


def _encoder_bits(raw_states: int, k: int) -> int:
    """Flat encoder table bits: raw_states entries of ceil_log2(k) bits."""
    return raw_states * core.ceil_log2(max(1, k))


def independent_ca_example(
    rule: int,
    alphabets: Sequence[Sequence[int]],
    h: int,
    trace_modes: Sequence[str],
    final_mode: str,
) -> Dict[str, Any]:
    """Compute exact quotient and amortized thresholds for one open CA context.

    Declared cost conventions (all exact bits):
    - ``full_state_otf``: shared program = 8-bit rule id; per-copy state = w.
      Alternative variant charges an explicit 8-bit rule truth table too.
    - ``task_table``: program = transition table + terminal output table +
      all-layer encoder table + interface trace table; per-copy state =
      persistent quotient bits.  Alternative variant charges the encoder
      per copy instead of shared.
    - ``runtime weighted`` adds 1 bit-equivalent per declared operation:
      full OTF does w cell rule evaluations per step; task table does 1
      lookup per step.
    """
    w = 2
    language = sorted(core.alphabet_abstraction_language(alphabets, h))
    region = core.LayeredRegion(w, rule, h, tuple(range(1 << w)), tuple(trace_modes), final_mode)
    trajectories = core.trajectories_from_language(region, language)
    q = core.exact_quotient_profile(region, trajectories)
    profile = q["best_profile"]
    p_ctx = q["persistent_bits"]
    raw_states = 1 << w

    transition_bits = 0
    for t in range(h):
        k_next = profile[t + 1]
        transition_bits += profile[t] * len(alphabets[t]) * core.ceil_log2(k_next)
    # terminal observations: one label per terminal class, coded at the number
    # of distinct labels actually observed
    terminal_labels = set(q["layer_labels"][h].values())
    label_bits = core.ceil_log2(max(1, len(terminal_labels)))
    terminal_bits = profile[h] * label_bits
    encoder_all = sum(_encoder_bits(raw_states, profile[t]) for t in range(h + 1))
    trace_label_bits = 0
    if any(m != "none" for m in trace_modes):
        trace_label_bits = sum(profile[t] * 2 for t in range(h))
    task_program = transition_bits + terminal_bits + encoder_all + trace_label_bits

    full_program = 8
    full_state = w
    task_state = p_ctx

    runs = {}

    def add(name: str, pa: int, sa: int, pb: int, sb: int, extra: dict) -> None:
        n_star = first_strict_a_win(pa, sa, pb, sb)
        runs[name] = {
            "a_program": pa,
            "a_state": sa,
            "b_program": pb,
            "b_state": sb,
            "delta_program": pa - pb,
            "saving_per_copy": sb - sa,
            "n_star_strict_a_win": n_star,
            "bruteforce_n_star": threshold_bruteforce(pa, sa, pb, sb, nmax=500),
            "a_wins_at_n1": pa + sa < pb + sb,
            "a_wins_at_n2": pa + 2 * sa < pb + 2 * sb,
            **extra,
        }

    # Modes: A = task table, B = full state OTF.
    add(
        "baseline_storage",
        task_program,
        task_state,
        full_program,
        full_state,
        {"program_breakdown": {
            "transition_bits": transition_bits,
            "terminal_bits": terminal_bits,
            "encoder_bits": encoder_all,
            "trace_interface_bits": trace_label_bits,
        }},
    )
    add(
        "full_rule_truth_table_charged",
        task_program,
        task_state,
        full_program + 8,
        full_state,
        {"note": "full OTF charges 8-bit rule id + 8-bit explicit rule truth table"},
    )
    add(
        "encoder_per_copy_not_shared",
        task_program - encoder_all,
        task_state + encoder_all,
        full_program,
        full_state,
        {"note": "all-layer encoder charged per copy instead of shared"},
    )
    # runtime-op weight 1: full OTF does h*w cell evals per copy, table h lookups
    full_ops = h * w
    task_ops = h * 1
    add(
        "runtime_ops_weight_1",
        task_program,
        task_state + task_ops,
        full_program,
        full_state + full_ops,
        {"a_ops_per_copy": task_ops, "b_ops_per_copy": full_ops},
    )
    return {
        "rule": rule,
        "w": w,
        "h": h,
        "alphabets": [list(a) for a in alphabets],
        "trace_modes": list(trace_modes),
        "final_mode": final_mode,
        "quotient_profile": list(profile),
        "persistent_bits": p_ctx,
        "layer_states": q["layer_states"],
        "layer_labels": [
            {str(k): v for k, v in d.items()} for d in q["layer_labels"]
        ],
        "thresholds": runs,
    }


def independent_examples() -> List[Dict[str, Any]]:
    """Small exact examples spanning a 0/1/2-bit state-saving range."""
    specs = [
        (90, [[0]], 1, ("none",), "parity"),
        (150, [[0]], 1, ("none",), "parity"),
        (6, [[0]], 1, ("none",), "parity"),
        (30, [[0]], 1, ("none",), "parity"),
        (90, [[0, 1, 2, 3]], 1, ("none",), "full"),
    ]
    return [independent_ca_example(*s) for s in specs]


# ---------------------------------------------------------------------------
# Audit of lane-2 raw results (optional path; raw JSON only)
# ---------------------------------------------------------------------------


def _lane2_ops_per_copy(mode: Dict[str, Any], h: int) -> int:
    """Declared runtime operations per copy over the horizon."""
    return (
        h * int(mode.get("rc") or 0)
        + h * int(mode.get("rl") or 0)
        + int(mode.get("rg") or 0)
        + int(mode.get("rn") or 0)
        + int(mode.get("rb") or 0)
    )


def audit_lane2_results(path: str | Path) -> Dict[str, Any]:
    """Recompute threshold statistics from lane-2 raw ``results.json``.

    Counts:
    - storage-only baseline first-strict-A-win rows;
    - flips when per-horizon runtime operations are weighted at 1;
    - shifts when the full OTF representation is charged an explicit 8-bit
      local rule truth table in addition to its 8-bit rule id.
    """
    data = json.loads(Path(path).read_text())
    import hashlib
    file_sha = hashlib.sha256(Path(path).read_bytes()).hexdigest()
    rows = data["held_out"]["rows"]
    comparisons = [
        ("task_machine_shared_tables", "full_state_on_the_fly"),
        ("task_machine_anf_circuit", "full_state_on_the_fly"),
        ("task_machine_obdd", "full_state_on_the_fly"),
        ("task_machine_per_instance_tables", "full_state_on_the_fly"),
        ("task_machine_shared_tables", "uncontextual_shared_tables"),
    ]
    out_comparisons: Dict[str, Any] = {}
    for a, b in comparisons:
        base_win = base_loss = 0
        win_to_loss = loss_to_win = 0
        nstar_changed = 0
        examples: List[Dict[str, Any]] = []
        for rw in rows:
            if a not in rw.get("modes", {}) or b not in rw.get("modes", {}):
                continue
            ma, mb = rw["modes"][a], rw["modes"][b]
            h = int(rw["h"])
            n0 = first_strict_a_win(ma["pf"], ma["sf"], mb["pf"], mb["sf"])
            n1 = first_strict_a_win(
                ma["pr"],
                ma["sr"] + _lane2_ops_per_copy(ma, h),
                mb["pr"],
                mb["sr"] + _lane2_ops_per_copy(mb, h),
            )
            if n0 is not None:
                base_win += 1
            else:
                base_loss += 1
            if n0 is not None and n1 is None:
                win_to_loss += 1
                if len(examples) < 5:
                    examples.append({
                        "config_id": rw["config_id"],
                        "rule": rw["rule"],
                        "env": rw["env"],
                        "baseline_n_star": n0,
                        "runtime_weighted_n_star": n1,
                        "a_ops": _lane2_ops_per_copy(ma, h),
                        "b_ops": _lane2_ops_per_copy(mb, h),
                    })
            elif n0 is None and n1 is not None:
                loss_to_win += 1
            elif n0 != n1:
                nstar_changed += 1
        out_comparisons[f"{a}_vs_{b}"] = {
            "rows": base_win + base_loss,
            "baseline_a_wins": base_win,
            "baseline_no_a_win": base_loss,
            "runtime_weight1_win_to_loss": win_to_loss,
            "runtime_weight1_loss_to_win": loss_to_win,
            "runtime_weight1_nstar_changed": nstar_changed,
            "examples": examples,
        }

    # charge explicit local rule truth table (+8 bits) to full_state_on_the_fly
    rule_charge: Dict[str, Any] = {}
    for a in (
        "task_machine_shared_tables",
        "task_machine_anf_circuit",
        "task_machine_obdd",
    ):
        base_win = changed = 0
        shifts = Counter()
        for rw in rows:
            ma = rw["modes"].get(a)
            mb = rw["modes"].get("full_state_on_the_fly")
            if not ma or not mb:
                continue
            n0 = first_strict_a_win(ma["pf"], ma["sf"], mb["pf"], mb["sf"])
            n1 = first_strict_a_win(ma["pf"], ma["sf"], mb["pf"] + 8, mb["sf"])
            if n0 is not None:
                base_win += 1
            if n0 != n1:
                changed += 1
                shifts[f"{n0}->{n1}"] += 1
        rule_charge[a] = {
            "baseline_a_wins": base_win,
            "changed_rows": changed,
            "most_common_shifts": shifts.most_common(8),
        }

    # baseline threshold distribution for task shared tables vs full OTF
    nstars = []
    for rw in rows:
        ma = rw["modes"]["task_machine_shared_tables"]
        mb = rw["modes"]["full_state_on_the_fly"]
        n = first_strict_a_win(ma["pf"], ma["sf"], mb["pf"], mb["sf"])
        if n is not None and n > 1:
            nstars.append(n)
    nstars_sorted = sorted(nstars)
    threshold_dist = {
        "count_gt1": len(nstars),
        "min": min(nstars) if nstars else None,
        "median": nstars_sorted[len(nstars_sorted) // 2] if nstars else None,
        "max": max(nstars) if nstars else None,
        "le5": sum(1 for x in nstars if x <= 5),
        "gt20": sum(1 for x in nstars if x > 20),
        "gt100": sum(1 for x in nstars if x > 100),
    }
    return {
        "source_path": str(path),
        "source_sha256": file_sha,
        "held_out_rows": len(rows),
        "comparisons": out_comparisons,
        "full_rule_truth_table_charge": rule_charge,
        "task_shared_vs_full_otf_threshold_distribution": threshold_dist,
    }
