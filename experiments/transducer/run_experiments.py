"""Deterministic Experiment B driver for the open spacetime transducer lane.

Run from the repository root:
    python3 experiments/transducer/run_experiments.py

Writes experiments/transducer/results.json and prints a compact summary.
All numbers are exact integer/rational computations; no randomness, SVD or
floating-point rank is used for certificates.
"""

from __future__ import annotations

import json
import platform
import sys
from collections import defaultdict
from pathlib import Path
from typing import Dict, List

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from experiments.transducer.apex import BRIDGE_STATEMENT, apex_report
from experiments.transducer.benchmark import (
    DEFAULT_ALPHABET,
    baseline_retain_all,
    boundary_query_cache_metrics,
    build_quotient,
    linear_observability_profile,
    quotient_machine_dump,
    quotient_storage_metrics,
    time_cut_rank_profile,
    verify_quotient,
)
from experiments.transducer.crop import crop_summary, standard_crop_targets
from experiments.transducer.embedding import (
    environment_observed_diagnostics,
    environment_report,
)
from experiments.transducer.rectangle import (
    FOUR_PARTY_CUTS,
    build_block,
    rank_profile,
    verify_gluing,
)


def clean_env_report(rep: dict) -> dict:
    out = {k: v for k, v in rep.items() if not k.startswith("_")}
    sim = rep["_sim"]
    out["observed_diagnostics"] = environment_observed_diagnostics(
        sim, rep["_sim"]["rule"], rep["_sim"]["w"], rep["_sim"]["h"]
    )
    return out


def gluing_section() -> list:
    rules = [0, 30, 90, 102, 110, 150, 170, 204]
    splits = [
        (1, 1, 1),
        (1, 2, 1),
        (2, 1, 1),
        (1, 1, 2),
        (1, 2, 2),
        (2, 1, 2),
        (1, 1, 3),
        (2, 2, 1),
    ]
    rows = []
    for rule in rules:
        for wl, wr, h in splits:
            ok, det = verify_gluing(rule, wl, wr, h)
            rows.append(
                {
                    "rule": rule,
                    "w_left": wl,
                    "w_right": wr,
                    "h": h,
                    "ok": ok,
                    "details": det,
                }
            )
    return rows


def cut_aspect_section() -> list:
    rules = [90, 102, 150, 170, 30, 110]
    shapes = [
        (1, 1),
        (1, 2),
        (2, 1),
        (2, 2),
        (3, 1),
        (1, 3),
        (3, 2),
        (2, 3),
        (3, 3),
    ]
    rows = []
    for rule in rules:
        for w, h in shapes:
            b = build_block(rule, w, h)
            prof = rank_profile(b, check_fraction=False)
            rows.append(
                {
                    "rule": rule,
                    "w": w,
                    "h": h,
                    "chosen": {
                        k: prof[k]["rational_rank"]
                        for k in ("left_wall", "right_wall", "time_faces_together")
                    },
                    "extra_four_party": {
                        k: prof[k]["rational_rank"]
                        for k in (
                            "bottom",
                            "top",
                            "left_wall+bottom",
                            "left_wall+top",
                        )
                    },
                    "gf2": {k: prof[k]["gf2_rank"] for k in prof},
                    "rational": {k: prof[k]["rational_rank"] for k in prof},
                }
            )
    return rows


def matched_chosen_search(geometry=(2, 1), rule_limit=256) -> dict:
    """Search for two rules with equal chosen cuts but different extra cuts."""
    w, h = geometry
    by_chosen: Dict[tuple, Dict[tuple, List[int]]] = defaultdict(lambda: defaultdict(list))
    for rule in range(rule_limit):
        b = build_block(rule, w, h)
        prof = rank_profile(b, check_fraction=False)
        chosen = tuple(
            prof[k]["rational_rank"]
            for k in ("left_wall", "right_wall", "time_faces_together")
        )
        extra = tuple(
            prof[k]["rational_rank"]
            for k in ("bottom", "top", "left_wall+bottom", "left_wall+top")
        )
        by_chosen[chosen][extra].append(rule)
    witnesses = []
    for chosen, extras in sorted(by_chosen.items()):
        if len(extras) > 1:
            ex_list = sorted(extras.items())
            # Pair the first extra class with each other extra class.
            first_ex, first_rules = ex_list[0]
            for ex, rules in ex_list[1:]:
                witnesses.append(
                    {
                        "geometry": [w, h],
                        "chosen_ranks": list(chosen),
                        "extra_a": list(first_ex),
                        "rules_a": first_rules,
                        "extra_b": list(ex),
                        "rules_b": rules,
                    }
                )
    return {
        "geometry": [w, h],
        "rule_limit": rule_limit,
        "chosen_groups_with_multiple_extras": sum(
            1 for ex in by_chosen.values() if len(ex) > 1
        ),
        "witnesses": witnesses,
    }


def crop_section() -> list:
    rows = []
    for rule in (90, 102, 170, 30):
        for w, h in ((3, 2), (2, 3)):
            b = build_block(rule, w, h)
            targets = standard_crop_targets(w, h)
            for name, ports in targets.items():
                if name == "apex_centre" and w == 2:
                    # w//2 chooses the right-of-centre cell; still valid.
                    pass
                s = crop_summary(b, ports, check_fraction=False)
                rows.append(
                    {
                        "rule": rule,
                        "w": w,
                        "h": h,
                        "target": name,
                        **{
                            k: v
                            for k, v in s.items()
                            if k
                            not in ("geometric_input_ports", "semantic_essential_input_ports")
                        },
                        "geometric_input_ports": [list(p) for p in s["geometric_input_ports"]],
                        "semantic_essential_input_ports": [
                            list(p) for p in s["semantic_essential_input_ports"]
                        ],
                    }
                )
    return rows


def environment_section() -> dict:
    configs = [
        # Ring reachability/alphabet examples.
        dict(name="rule90_w2h2_N3_all", rule=90, w=2, h=2, N=3, pos=0, initial_mode="all"),
        dict(name="rule90_w2h2_N4_all", rule=90, w=2, h=2, N=4, pos=0, initial_mode="all"),
        dict(
            name="rule90_w2h2_N4_ext0_all",
            rule=90,
            w=2,
            h=2,
            N=4,
            pos=0,
            exterior_rule=0,
            initial_mode="all",
        ),
        dict(
            name="rule90_w2h2_N3_blockzero_extall",
            rule=90,
            w=2,
            h=2,
            N=3,
            pos=0,
            initial_mode="block_zero_ext_all",
        ),
        dict(
            name="rule90_w3h2_N4_blockzero_extall",
            rule=90,
            w=3,
            h=2,
            N=4,
            pos=0,
            initial_mode="block_zero_ext_all",
        ),
        dict(
            name="rule150_w2h2_N3_blockzero_extall",
            rule=150,
            w=2,
            h=2,
            N=3,
            pos=0,
            initial_mode="block_zero_ext_all",
        ),
        dict(
            name="rule30_w2h2_N5_all",
            rule=30,
            w=2,
            h=2,
            N=5,
            pos=0,
            initial_mode="all",
        ),
        dict(
            name="rule90_w2h2_N4_frozen_ext_all",
            rule=90,
            w=2,
            h=2,
            N=4,
            pos=0,
            initial_mode="all",
            freeze_exterior=True,
        ),
    ]
    rows = []
    for cfg in configs:
        name = cfg.pop("name")
        rep = clean_env_report(environment_report(**cfg))
        rep["name"] = name
        rows.append(rep)
    # Boundary-position tests in a heterogeneous exterior pattern.
    pattern = [90, 90, 170, 0, 170]
    pos_rows = []
    for pos in range(5):
        rep = clean_env_report(
            environment_report(
                90, 2, 2, 5, pos=pos, cell_rules=pattern, initial_mode="all"
            )
        )
        rep["pos"] = pos
        pos_rows.append(rep)
    # Matched-chosen pair inside two different environments.
    pair_envs = []
    for rule in (1, 50):
        for cfg in [
            dict(N=3, initial_mode="all"),
            dict(N=4, initial_mode="all"),
            dict(N=5, pos=1, initial_mode="all"),
        ]:
            rep = clean_env_report(environment_report(rule, 2, 1, **cfg))
            rep["rule"] = rule
            rep["environment"] = cfg
            pair_envs.append(rep)
    return {
        "configs": rows,
        "heterogeneous_boundary_position": pos_rows,
        "matched_chosen_pair_in_environments": pair_envs,
    }


def memory_section() -> dict:
    rules = [90, 102, 150, 170, 204, 0, 30, 110]
    shapes = [(2, 2), (3, 2), (2, 3)]
    cases = []
    block_cache = {}
    cut_cache = {}
    for rule in rules:
        for w, h in shapes:
            key = (rule, w, h)
            if key not in block_cache:
                block_cache[key] = build_block(rule, w, h)
            if key not in cut_cache:
                cut_cache[key] = time_cut_rank_profile(
                    block_cache[key], check_fraction=False
                )
            for init_mode in ("zero", "all"):
                for fi in (False, True):
                    quot = build_quotient(rule, w, h, init_mode, fi)
                    ver = verify_quotient(quot, exhaustive=True)
                    lin = linear_observability_profile(rule, w, h, init_mode, fi)
                    full = baseline_retain_all(rule, w, h, init_mode, fi)
                    cache_once = boundary_query_cache_metrics(
                        rule, w, h, init_mode, fi, workload="exhaustive_once"
                    )
                    cache_twice = boundary_query_cache_metrics(
                        rule, w, h, init_mode, fi, workload="exhaustive_twice"
                    )
                    cache_repeat = boundary_query_cache_metrics(
                        rule, w, h, init_mode, fi, workload="single_repeated"
                    )
                    cutprof = cut_cache[key]
                    cases.append(
                        {
                            "rule": rule,
                            "w": w,
                            "h": h,
                            "init_mode": init_mode,
                            "final_interior": fi,
                            "reachable_counts": quot["reachable_counts"],
                            "class_counts": quot["class_counts"],
                            "layer_bits": quot["layer_bits"],
                            "max_class_count": quot["max_class_count"],
                            "persistent_bits": quot["persistent_bits"],
                            "quotient_verify_ok": ver["ok"],
                            "quotient_verify_errors": ver["errors"],
                            "linear_observability": (
                                None
                                if lin is None
                                else {
                                    "reachable_difference_dims": [
                                        x["reachable_difference_dim"]
                                        for x in lin["layers"]
                                    ],
                                    "reachable_linear_ranks": [
                                        x["reachable_linear_rank"]
                                        for x in lin["layers"]
                                    ],
                                    "full_linear_ranks": [
                                        x["full_linear_rank"]
                                        for x in lin["layers"]
                                    ],
                                    "persistent_bits_linear": lin[
                                        "persistent_bits_linear"
                                    ],
                                    "expected_class_counts": [
                                        x["expected_class_count_at_layer"]
                                        for x in lin["layers"]
                                    ],
                                    "matches_exact_class_counts": [
                                        x["expected_class_count_at_layer"]
                                        for x in lin["layers"]
                                    ]
                                    == quot["class_counts"],
                                }
                            ),
                            "time_cut_flattening_ranks": [
                                {
                                    "t": p["t"],
                                    "rational_rank": p["rational_rank"],
                                    "gf2_rank": p["gf2_rank"],
                                    "bit_proxy": p["bit_proxy_ceil_log2_rank"],
                                }
                                for p in cutprof
                            ],
                            "quotient_storage": quotient_storage_metrics(quot),
                            "retain_all_bits": full,
                            "boundary_query_cache": {
                                "exhaustive_once": cache_once,
                                "exhaustive_twice": cache_twice,
                                "single_repeated": cache_repeat,
                            },
                        }
                    )
    examples = []
    for rule, w, h, init_mode, fi in [
        (110, 2, 2, "zero", False),
        (110, 2, 2, "zero", True),
        (90, 3, 2, "zero", False),
        (90, 3, 2, "zero", True),
        (30, 3, 2, "all", False),
        (102, 3, 2, "zero", False),
    ]:
        quot = build_quotient(rule, w, h, init_mode, fi)
        ver = verify_quotient(quot, exhaustive=True)
        dump = quotient_machine_dump(quot, compute_distinguishing=True)
        dump["verify_ok"] = ver["ok"]
        examples.append(dump)
    return {"cases": cases, "examples": examples}


def apex_section() -> dict:
    rows = []
    for rule in (90, 102, 150, 170, 204, 30, 110):
        for h in (1, 2, 3):
            for split in ("left_rest", "rest_right"):
                rows.append(apex_report(rule, h, split))
    return {"reports": rows, "bridge": BRIDGE_STATEMENT}




def affine_observability_section() -> dict:
    """Exhaustive cross-check of exact classes vs linear observability."""
    from experiments.transducer.rules import linear_affine_form

    affine_rules = [r for r in range(256) if linear_affine_form(r) is not None]
    failures = []
    checked = 0
    for rule in affine_rules:
        for w, h in ((2, 2), (3, 2), (2, 3)):
            for init_mode in ("zero", "all"):
                for fi in (False, True):
                    q = build_quotient(rule, w, h, init_mode, fi)
                    lin = linear_observability_profile(
                        rule, w, h, init_mode, fi
                    )
                    expected = [
                        x["expected_class_count_at_layer"] for x in lin["layers"]
                    ]
                    checked += 1
                    if expected != q["class_counts"] or (
                        lin["persistent_bits_linear"] != q["persistent_bits"]
                    ):
                        failures.append(
                            {
                                "rule": rule,
                                "w": w,
                                "h": h,
                                "init_mode": init_mode,
                                "final_interior": fi,
                                "exact_class_counts": q["class_counts"],
                                "expected_class_counts": expected,
                            }
                        )
    return {
        "affine_rules": affine_rules,
        "checked_cases": checked,
        "failures": failures,
        "all_matched": not failures,
    }


def main() -> None:
    results = {
        "meta": {
            "python": platform.python_version(),
            "platform": platform.platform(),
            "note": (
                "All ranks are exact integer/rational Gaussian elimination; "
                "GF(2) and prime-mod ranks are reported as cross-checks. "
                "No numerical SVD or floating-point rank is used."
            ),
        },
        "gluing": gluing_section(),
        "cut_rank_aspect_ratios": cut_aspect_section(),
        "matched_chosen_search_w2_h1": matched_chosen_search((2, 1), 256),
        "light_cone_crops": crop_section(),
        "environments": environment_section(),
        "memory_benchmark": memory_section(),
        "affine_linear_observability": affine_observability_section(),
        "apex": apex_section(),
    }
    out_path = Path(__file__).resolve().parent / "results.json"
    out_path.write_text(json.dumps(results, indent=1, sort_keys=True) + "\n")
    # Compact summary.
    print(f"wrote {out_path.relative_to(ROOT)}")
    print(
        "gluing checks:",
        sum(1 for r in results["gluing"] if r["ok"]),
        "/",
        len(results["gluing"]),
        "passed",
    )
    print(
        "matched chosen-cut witness count:",
        len(results["matched_chosen_search_w2_h1"]["witnesses"]),
    )
    print("memory cases:", len(results["memory_benchmark"]["cases"]))
    print(
        "affine observability checks:",
        results["affine_linear_observability"]["checked_cases"],
        "failures",
        len(results["affine_linear_observability"]["failures"]),
    )
    print("all quotient verifications ok:", all(
        c["quotient_verify_ok"] for c in results["memory_benchmark"]["cases"]
    ))
    print("apex reports:", len(results["apex"]["reports"]))


if __name__ == "__main__":
    main()
