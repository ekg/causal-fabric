#!/usr/bin/env python3
"""Unified stdlib-only verification entry point for the Wave-3 laboratory.

Runs the test suites for R1, R2, R3, R4, R6, R7, R8 and the visual story
from each lane's own directory with ``PYTHONDONTWRITEBYTECODE=1``, checks
that every lane's committed JSON/SVG/HTML artifact is present, parses, and
satisfies key exact invariants, and writes ``verification_summary.json``
next to this file.  Exits 0 iff every command and check passes.

No network access, no third-party packages, no edits to lane artifacts.
R5 is intentionally absent (no R5 lane exists in Wave 3); this is recorded
explicitly in the summary rather than silently skipped.
"""

from __future__ import annotations

import hashlib
import json
import os
import shlex
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SUMMARY_PATH = ROOT / "verification_summary.json"

LANES = [
    "R1_falsification",
    "R2_blinded",
    "R3_geometry",
    "R4_repair",
    "R6_infinite_obstructions",
    "R7_visuals",
    "R8_independent",
    "visual_story",
]

# Minimal stdlib runner for pytest-style plain test functions (R1, R2).
PLAIN_RUNNER = r"""
import importlib.util, sys, traceback
path = sys.argv[1]
spec = importlib.util.spec_from_file_location("wave3_plain_test", path)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
fns = [(n, getattr(mod, n)) for n in sorted(dir(mod))
       if n.startswith("test_") and callable(getattr(mod, n))]
bad = 0
for n, f in fns:
    try:
        f()
        print("PASS", n)
    except Exception:
        bad += 1
        print("FAIL", n)
        traceback.print_exc()
print(f"plain tests {len(fns) - bad}/{len(fns)} passed")
sys.exit(1 if bad else 0)
"""

COMMANDS: list[dict] = []
CHECKS: list[dict] = []
LANE_RESULTS: dict[str, dict] = {}


# ---------------------------------------------------------------------------
# Utilities


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def get_path(obj, path: str, default=None):
    cur = obj
    for key in path.split("."):
        if isinstance(cur, dict) and key in cur:
            cur = cur[key]
        elif isinstance(cur, list) and key.isdigit() and int(key) < len(cur):
            cur = cur[int(key)]
        else:
            return default
    return cur


def _tail(text: str, limit: int = 800) -> str:
    text = (text or "").strip()
    return text if len(text) <= limit else text[-limit:]


def run_command(lane: str, name: str, argv: list[str], *, cwd: Path,
                timeout: int = 300) -> bool:
    env = os.environ.copy()
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env["PYTHONHASHSEED"] = "0"
    for key in ("http_proxy", "https_proxy", "HTTP_PROXY", "HTTPS_PROXY",
                "ALL_PROXY", "all_proxy"):
        env[key] = ""
    start = time.monotonic()
    try:
        proc = subprocess.run(
            argv, cwd=str(cwd), env=env, capture_output=True, text=True,
            timeout=timeout,
        )
        rc, out, err = proc.returncode, proc.stdout, proc.stderr
    except Exception as exc:  # noqa: BLE001
        rc, out, err = -1, "", f"{type(exc).__name__}: {exc}"
    duration = round(time.monotonic() - start, 3)
    shown = [("python3" if i == 0 and a == sys.executable else a)
             for i, a in enumerate(argv)]
    try:
        cwd_rel = str(cwd.resolve().relative_to(ROOT))
    except ValueError:
        cwd_rel = str(cwd)
    record = {
        "lane": lane,
        "name": name,
        "command": shlex.join(shown),
        "cwd": cwd_rel,
        "returncode": rc,
        "duration_s": duration,
        "stdout_tail": _tail(out),
        "stderr_tail": _tail(err),
        "ok": rc == 0,
    }
    COMMANDS.append(record)
    LANE_RESULTS.setdefault(lane, {}).setdefault("commands", []).append(record)
    tag = "PASS" if rc == 0 else "FAIL"
    print(f"[{tag}] {lane}: {name} ({duration}s)")
    if rc != 0:
        print(_tail(out + "\n" + err))
    return rc == 0


def add_check(lane: str, name: str, ok, detail: str = "") -> bool:
    ok = bool(ok)
    CHECKS.append({"lane": lane, "name": name, "ok": ok, "detail": detail})
    LANE_RESULTS.setdefault(lane, {}).setdefault("checks", []).append(
        {"name": name, "ok": ok, "detail": detail}
    )
    tag = "PASS" if ok else "FAIL"
    suffix = f" ({detail})" if detail and not ok else ""
    print(f"[{tag}] {lane}: check {name}{suffix}")
    return ok


def check_eq(lane: str, name: str, actual, expected) -> bool:
    return add_check(lane, name, actual == expected,
                     f"got {actual!r}, expected {expected!r}")


def load_json(lane: str, rel: str) -> dict | None:
    path = ROOT / lane / rel
    if not path.is_file():
        add_check(lane, f"artifact_present:{rel}", False, "missing file")
        return None
    try:
        obj = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:  # noqa: BLE001
        add_check(lane, f"artifact_json:{rel}", False,
                  f"{type(exc).__name__}: {exc}")
        return None
    add_check(lane, f"artifact_present:{rel}", True)
    return obj


# ---------------------------------------------------------------------------
# Per-lane test commands


def run_tests() -> None:
    # R1: pytest-style plain functions, run from lane dir.
    run_command("R1_falsification", "tests",
                [sys.executable, "-c", PLAIN_RUNNER,
                 "tests/test_r1_falsification.py"],
                cwd=ROOT / "R1_falsification")
    # R2: pytest-style plain functions, run from lane dir.
    run_command("R2_blinded", "tests",
                [sys.executable, "-c", PLAIN_RUNNER,
                 "tests/test_r2_blinded.py"],
                cwd=ROOT / "R2_blinded")
    # R3/R4/R6/R8: stdlib unittest suites in tests/.
    for lane in ("R3_geometry", "R4_repair", "R6_infinite_obstructions",
                 "R8_independent"):
        run_command(lane, "tests",
                    [sys.executable, "-m", "unittest", "discover", "-s",
                     "tests", "-p", "test_*.py"],
                    cwd=ROOT / lane)
    # R7: unittest suite lives at lane root.
    run_command("R7_visuals", "tests",
                [sys.executable, "-m", "unittest", "discover", "-s", ".",
                 "-p", "test_*.py"],
                cwd=ROOT / "R7_visuals")
    # visual_story: unittest module plus Node core test inside test_story.py.
    run_command("visual_story", "tests",
                [sys.executable, "-m", "unittest", "test_story.py"],
                cwd=ROOT / "visual_story")


# ---------------------------------------------------------------------------
# Artifact invariants


def check_r1() -> None:
    lane = "R1_falsification"
    r = load_json(lane, "results.json")
    if r is None:
        return
    prereg = ROOT / lane / "PREREGISTRATION.md"
    add_check(lane, "prereg_present", prereg.is_file())
    rp = get_path(r, "preregistration.sha256")
    check_eq(lane, "prereg_sha256_matches_file", rp,
             sha256_file(prereg) if prereg.is_file() else None)
    check_eq(lane, "n_examples", get_path(r, "metrics.n_examples"), 480)
    check_eq(lane, "families_count",
             len(get_path(r, "metrics.per_family", {})), 12)
    check_eq(lane, "forbidden_metadata_violations",
             get_path(r, "blinding_checks.forbidden_metadata_violations"), [])
    check_eq(lane, "balanced_accuracy",
             get_path(r, "metrics.composite_certificate.balanced_accuracy"), 1.0)
    check_eq(lane, "boundary_tower_accepts",
             get_path(r, "metrics.composite_certificate.boundary_tower_accepts"), 40)
    check_eq(lane, "verdict_H_GEN_F",
             get_path(r, "metrics.verdicts.H-GEN-F"), "supported")
    check_eq(lane, "verdict_H_GEN_D",
             get_path(r, "metrics.verdicts.H-GEN-D"), "refuted")
    add_check(lane, "honest_misses_reported",
              bool(get_path(r, "metrics.honest_misses")))
    check_eq(lane, "metadata_classifier_ba",
             get_path(r, "metrics.blinding_diagnostic.balanced_accuracy"), 0.9938)
    check_eq(lane, "metadata_classifier_accepted",
             get_path(r, "metrics.blinding_diagnostic.accepted"), False)
    gadget = get_path(r, "metrics.gadget_inflation.per_gadget", {})
    add_check(lane, "gadget_disjoint_union_invariance",
              bool(gadget) and all(
                  v.get("disjoint_union_violations") == []
                  for v in gadget.values()))


def check_r2() -> None:
    lane = "R2_blinded"
    r = load_json(lane, "results.json")
    if r is None:
        return
    prereg = ROOT / lane / "PREREGISTRATION.md"
    add_check(lane, "prereg_present", prereg.is_file())
    check_eq(lane, "prereg_sha256_matches_file",
             get_path(r, "preregistration.sha256"),
             sha256_file(prereg) if prereg.is_file() else None)
    check_eq(lane, "n_examples_total",
             get_path(r, "dataset_spec.n_examples_total"), 384)
    check_eq(lane, "n_examples_main",
             get_path(r, "dataset_spec.n_examples_main"), 356)
    check_eq(lane, "n_examples_reversed",
             get_path(r, "dataset_spec.n_examples_reversed"), 28)
    check_eq(lane, "forbidden_metadata_violations",
             get_path(r, "blinding_checks.forbidden_metadata_violations"), [])
    check_eq(lane, "forbidden_text_leaks",
             get_path(r, "blinding_checks.forbidden_text_leaks"), [])
    check_eq(lane, "id_permutation_invariance",
             get_path(r, "blinding_checks.id_permutation_invariance.invariance_rate"), 1.0)
    check_eq(lane, "event_order_invariance",
             get_path(r, "blinding_checks.event_order_invariance.invariance_rate"), 1.0)
    for target, acc in (("effective_arity", 0.6376), ("object_present", 0.9185),
                        ("dimension", 1.0), ("arrow", 0.9607)):
        check_eq(lane, f"main_{target}_accuracy",
                 get_path(r, f"metrics.targets.{target}.accuracy"), acc)
        conf = get_path(r, f"metrics.targets.{target}.confusion_truth_rows_pred_cols", {})
        total = sum(sum(row.values()) for row in conf.values())
        check_eq(lane, f"main_{target}_total", total, 356)
    check_eq(lane, "localized_n",
             get_path(r, "metrics.localized_orbit_analysis.n"), 228)
    check_eq(lane, "orbit_identifiable_n",
             get_path(r, "metrics.localized_orbit_analysis.identifiability_split.orbit_identifiable.n"), 112)
    check_eq(lane, "underdetermined_n",
             get_path(r, "metrics.localized_orbit_analysis.identifiability_split.underdetermined.n"), 116)
    check_eq(lane, "reversed_n",
             get_path(r, "metrics.reversed_presentation.n"), 28)
    check_eq(lane, "reversed_arrow_accuracy",
             get_path(r, "metrics.reversed_presentation.arrow.accuracy"), 0.5714)
    check_eq(lane, "legacy_l5_preregistered_arity",
             get_path(r, "legacy_l5_audit.preregistered_effective_arity_accuracy_overall"), 0.4674)
    add_check(lane, "legacy_l5_post_hoc_marked_exploratory",
              "exploratory" in str(get_path(r, "legacy_l5_audit.post_hoc_status", "")))


def check_r3() -> None:
    lane = "R3_geometry"
    r = load_json(lane, "results.json")
    if r is None:
        return
    main_names = [x["name"] for x in get_path(r, "main_families", [])]
    small_names = [x["name"] for x in get_path(r, "exact_small_controls", [])]
    check_eq(lane, "main_families_exact", main_names, [
        "path_36", "cycle_36", "grid_6x6_torus", "tree_36",
        "random_4reg_36_r0", "random_4reg_36_r1", "rewired_grid_36_r0",
        "rewired_grid_36_r1", "random_layered_36_r0", "random_layered_36_r1",
    ])
    check_eq(lane, "exact_small_controls_exact", small_names, [
        "path_16", "cycle_16", "grid_4x4_torus", "tree_16",
        "random_4reg_16_r0", "rewired_grid_16_r0", "star_16", "complete_16",
    ])
    checks = get_path(r, "checks", {})
    check_eq(lane, "c4_torus_is_q4",
             (get_path(checks, "c4_torus_equals_q4.bijection"),
              get_path(checks, "c4_torus_equals_q4.edges_preserved")),
             (True, True))
    check_eq(lane, "depth_volume_inequalities",
             get_path(checks, "depth_volume_doubling_inequalities.all_hold"), True)
    check_eq(lane, "direct_equals_time1_perturbation",
             get_path(checks, "direct_local_equals_time1_perturbation_all.all"), True)
    check_eq(lane, "within_matched_budget",
             get_path(checks, "main_families_within_matched_degree_fanin_budget.all"), True)
    check_eq(lane, "parity_direct_effective_fraction_one",
             get_path(checks, "parity_direct_effective_fraction_is_one.all"), True)
    check_eq(lane, "rank_reconstruction",
             get_path(checks, "rank_reconstruction_all.all"), True)
    check_eq(lane, "zero_background_defects_zero",
             get_path(checks, "zero_background_control_defects_zero_all.all"), True)
    check_eq(lane, "topology_class_accuracy",
             get_path(checks, "reconstruction_main.topology_class_accuracy"), 1.0)
    check_eq(lane, "grid_edge_f1",
             get_path(checks, "reconstruction_main.edge_f1_families.grid_6x6_torus"),
             0.666667)
    check_eq(lane, "small_out_of_budget",
             get_path(checks, "small_controls_in_budget.out_of_budget"),
             ["star_16", "complete_16"])
    check_eq(lane, "small_grid_control_missed",
             get_path(checks, "reconstruction_small_controls.grid_4x4_torus.correct"),
             False)


def check_r4() -> None:
    lane = "R4_repair"
    r = load_json(lane, "results.json")
    if r is None:
        return
    check_eq(lane, "experiment", r.get("experiment"), "R4_repair_lineages")
    check_eq(lane, "wave", r.get("wave"), 3)
    s = get_path(r, "summary", {})
    check_eq(lane, "relay_chain_realizations",
             get_path(s, "relay_chain.n_realizations"), 15)
    check_eq(lane, "relay_chain_thread_sizes",
             get_path(s, "relay_chain.thread_sizes"), [5, 4, 3, 2, 1])
    check_eq(lane, "branch_merge_thread_sizes",
             get_path(s, "branch_merge.thread_sizes"), [5, 2, 2, 1, 1])
    check_eq(lane, "branch_merge_in_degree_max",
             get_path(s, "branch_merge.in_degree_max"), 4)
    check_eq(lane, "fork_overlap_different_thread",
             get_path(s, "fork_no_successor.overlap_but_different_thread_pairs"), 1)
    check_eq(lane, "two_copies_same_pattern_diff_thread",
             get_path(s, "two_copies.same_pattern_but_different_thread_pairs"), 1)
    check_eq(lane, "redundant_repair_threads",
             get_path(s, "redundant_repair.threads"), [[0, 1], [2, 3]])
    check_eq(lane, "t8_printed_witness_no_collapse",
             get_path(r, "state_space_repair.t8_printed_witness_{00,11}_delete_bit0.exact_repair_possible_all_masks"),
             True)
    verdict = get_path(r, "state_space_repair.t8_witness_audit.verdict", "")
    add_check(lane, "t8_audit_computed",
              "does not collapse" in verdict and "corrected witness" in verdict)
    rows = get_path(s, "repair_reachability_vs_threads", {})
    check_eq(lane, "reachability_vs_threads_equal_flags",
             {k: v["equal"] for k, v in sorted(rows.items())}, {
                 "fork_no_successor::chain2_rooted::all_nonempty": False,
                 "redundant_repair::V_rooted_same_label::all_nonempty": False,
                 "redundant_repair::V_rooted_same_label::one_event": True,
                 "relay_chain::chain2_rooted::all_nonempty": True,
                 "terminal_chain::chain2_rooted::all_nonempty": True,
             })


def check_r6() -> None:
    lane = "R6_infinite_obstructions"
    r = load_json(lane, "results.json")
    if r is None:
        return
    check_eq(lane, "experiment", r.get("experiment"), "R6_infinite_obstructions")
    check_eq(lane, "wave", r.get("wave"), "wave3")
    ic = get_path(r, "independent_checks", {})
    check_eq(lane, "independent_checks_all_passed",
             get_path(ic, "all_passed"), True)
    check_eq(lane, "independent_checks_count",
             len(get_path(ic, "checks", {})), 10)
    check_eq(lane, "independent_checks_all_true",
             all(get_path(ic, "checks", {}).values()), True)
    check_eq(lane, "families_exact",
             sorted(get_path(r, "infinite_locally_finite_fabrics.families", {})),
             sorted([
                 "N_chain", "Z_chain", "N_with_top", "parallel_fan",
                 "merged_binary_tree", "infinite_antichain", "infinite_fence",
                 "N_x_N_product", "P_fin_N",
             ]))
    check_eq(lane, "separations_exact",
             get_path(r, "infinite_locally_finite_fabrics.separations"),
             {
                 "cover_generation_not_LF": "parallel_fan",
                 "bounded_cover_valency_not_LF": "merged_binary_tree",
                 "LF_not_PF": "Z_chain",
                 "LF_PF_bounded_valency_not_infinite_chain": "infinite_fence",
                 "incommensurable_past_sizes": "N_x_N_product",
             })
    check_eq(lane, "n_with_top_window5_interval_size",
             get_path(r, "infinite_locally_finite_fabrics.families.N_with_top.windows.0.max_interval_size"),
             6)
    check_eq(lane, "parallel_fan_cover_generation_sizes",
             [x["interval_xy_size"] for x in get_path(
                 r, "infinite_locally_finite_fabrics.parallel_fan_cover_generation", [])],
             [7, 9, 11])
    check_eq(lane, "merged_tree_interval_sizes",
             [x["interval_xy_size"] for x in get_path(
                 r, "infinite_locally_finite_fabrics.merged_tree_windows", [])],
             [5, 9, 17])
    check_eq(lane, "triangle_minimal_unsat",
             get_path(r, "obstructions.triangle_minimal_unsat.minimal_unsat_size"), 1)
    check_eq(lane, "odd_cycle_lengths",
             [x["cycle_length"] for x in get_path(
                 r, "obstructions.odd_cycle_landscape", [])], [4, 6, 8])
    add_check(lane, "odd_cycle_no_smaller_witness",
              all(not x["has_smaller_finite_witness"] for x in get_path(
                  r, "obstructions.odd_cycle_landscape", [])))
    add_check(lane, "decrement_compactness_fails", (
        get_path(r, "obstructions.decrement_counter.every_finite_subset_satisfiable") is True
        and get_path(r, "obstructions.decrement_counter.global_assignment_exists") is False))
    add_check(lane, "cofinal_FIN_fails", (
        get_path(r, "obstructions.cofinal_FIN.every_finite_constraint_subset_satisfiable") is True
        and get_path(r, "obstructions.cofinal_FIN.global_assignment_exists") is False))
    twins = get_path(r, "covering_fibration_twins", {})
    check_eq(lane, "twins_events_configs",
             [(t["num_events"], t["num_configurations"], t["num_maximal_events"])
              for t in get_path(twins, "twins", [])],
             [(8, 11, 2), (12, 16, 3)])
    add_check(lane, "twin_views_equal_to_base",
              all(v["all_views_equal_to_base"] and
                  v["independent_bijection_check_all"]
                  for v in get_path(twins, "cover_view_checks", [])))
    check_eq(lane, "twisted_control_rejected",
             get_path(twins, "negative_control_twisted_view_match"), False)
    check_eq(lane, "no_single_history",
             get_path(twins, "no_single_history"), {
                 "every_event_in_some_configuration": True,
                 "has_global_configuration_of_all_events": False,
                 "num_configurations": 11,
             })
    hl = get_path(r, "causal_horizon_limits", {})
    add_check(lane, "horizon_pairs_equal_past_diff_outside",
              all(p["past_views_equal"] and p["outside_horizon_smaller"] == 0
                  and p["outside_horizon_larger"] == 1
                  for p in get_path(hl, "finite_extension_pairs", [])))
    add_check(lane, "ray_limit_same_past",
              get_path(hl, "ray_limit.same_past_at_every_finite_stage") is True
              and all(r0["finite_endpoint_view_equals_ray_at_n_minus_1"]
                      for r0 in get_path(hl, "ray_limit.rows", [])))
    check_eq(lane, "depth_past_class_counts",
             [len(set(d["codes_h0_to_h4"])) for d in get_path(
                 hl, "depth_truncated_past_universe", [])], [1, 1, 2, 2])


def check_r7() -> None:
    lane = "R7_visuals"
    expected = [
        "fig1_grid_expander_tree.svg",
        "fig2_covering_twins.svg",
        "fig3_repair_lineage.svg",
    ]
    outdir = ROOT / lane / "outputs"
    present = sorted(p.name for p in outdir.glob("*.svg"))
    check_eq(lane, "outputs_exact", present, expected)
    ns = "http://www.w3.org/2000/svg"
    for name in expected:
        path = outdir / name
        ok = False
        detail = "missing"
        if path.is_file():
            try:
                root = ET.fromstring(path.read_text(encoding="utf-8"))
                text = path.read_text(encoding="utf-8")
                cleaned = text.replace("http://www.w3.org/2000/svg", "")
                ok = (root.tag == f"{{{ns}}}svg" and "<script" not in cleaned
                      and "http://" not in cleaned and "https://" not in cleaned)
                detail = f"tag={root.tag}"
            except Exception as exc:  # noqa: BLE001
                detail = f"{type(exc).__name__}: {exc}"
        add_check(lane, f"svg_self_contained:{name}", ok, detail)


def check_r8() -> None:
    lane = "R8_independent"
    r = load_json(lane, "results.json")
    if r is None:
        return
    check_eq(lane, "lane", r.get("lane"), "R8_independent_oracle")
    check_eq(lane, "wave", r.get("wave"), 3)
    check_eq(lane, "schema_version", r.get("schema_version"), 1)
    check_eq(lane, "stdlib_only", r.get("stdlib_only"), True)
    check_eq(lane, "check_count", get_path(r, "summary.check_count"), 14)
    check_eq(lane, "checks_passed", get_path(r, "summary.checks_passed"), 14)
    check_eq(lane, "all_checks_passed", get_path(r, "summary.all_checks_passed"), True)
    check_eq(lane, "benchmark_family_count",
             get_path(r, "summary.benchmark_family_count"), 8)
    check_eq(lane, "covering_graph_count",
             get_path(r, "summary.covering_graph_count"), 8)
    check_eq(lane, "finite_state_instance_count",
             get_path(r, "summary.finite_state_instance_count"), 8)
    check_eq(lane, "crosschecked_lane_count",
             get_path(r, "summary.crosschecked_lane_count"), 4)
    check_eq(lane, "rooted_family_counts",
             get_path(r, "summary.rooted_family_counts"), [1, 2, 8, 128, 32768])
    check_eq(lane, "theorem_checks_all_passed",
             all(c.get("status") == "passed" for c in get_path(r, "theorem_checks", [])),
             True)
    discovered = sorted(d["lane"] for d in get_path(
        r, "crosscheck.wave3_results_discovered", []))
    check_eq(lane, "discovered_lanes_include_r6", discovered,
             sorted(["R1_falsification", "R2_blinded", "R3_geometry",
                     "R4_repair", "R6_infinite_obstructions"]))
    add_check(lane, "targeted_checks_ok",
              get_path(r, "crosscheck.all_targeted_checks_ok") is True)


def check_visual_story() -> None:
    lane = "visual_story"
    html = ROOT / lane / "index.html"
    add_check(lane, "index_html_present", html.is_file())
    if html.is_file():
        text = html.read_text(encoding="utf-8")
        cleaned = text.replace("http://www.w3.org/2000/svg", "")
        add_check(lane, "index_html_self_contained",
                  "<script" in cleaned and "http://" not in cleaned
                  and "https://" not in cleaned and "<noscript" in text)
    add_check(lane, "test_core_mjs_present",
              (ROOT / lane / "test_core.mjs").is_file())


def main() -> int:
    print(f"Wave-3 verification root: {ROOT}")
    run_tests()
    check_r1()
    check_r2()
    check_r3()
    check_r4()
    check_r6()
    check_r7()
    check_r8()
    check_visual_story()

    r5_present = any(p.is_dir() and p.name.startswith("R5")
                     for p in ROOT.iterdir())
    add_check("wave3_index", "R5_absent_recorded", not r5_present,
              f"R5 dirs present={r5_present}")

    lanes_summary = []
    for lane in LANES:
        data = LANE_RESULTS.get(lane, {})
        cmds = data.get("commands", [])
        checks = data.get("checks", [])
        lane_ok = (bool(cmds) and all(c["ok"] for c in cmds)
                   and bool(checks) and all(c["ok"] for c in checks))
        lanes_summary.append({
            "lane": lane,
            "tests_ok": bool(cmds) and all(c["ok"] for c in cmds),
            "checks_ok": bool(checks) and all(c["ok"] for c in checks),
            "n_test_commands": len(cmds),
            "n_checks": len(checks),
            "ok": lane_ok,
            "artifacts": sorted(
                p.name for p in (ROOT / lane).iterdir()
                if p.is_file() and p.suffix in (".json", ".html", ".svg")
            ),
        })

    failed_cmds = [c for c in COMMANDS if not c["ok"]]
    failed_checks = [c for c in CHECKS if not c["ok"]]
    overall = (not failed_cmds) and (not failed_checks) and not r5_present
    summary = {
        "experiment": "wave3_verify_all",
        "scope": "Stdlib-only test execution and committed-artifact invariant"
                 " checks for Wave-3 lanes R1,R2,R3,R4,R6,R7,R8,visual_story;"
                 " R5 is absent and recorded explicitly.  No network access;"
                 " no lane artifact is modified.",
        "stdlib_only": True,
        "r5_absent": not r5_present,
        "lanes": lanes_summary,
        "commands_run": len(COMMANDS),
        "commands_failed": len(failed_cmds),
        "checks_total": len(CHECKS),
        "checks_passed": len(CHECKS) - len(failed_checks),
        "checks_failed": len(failed_checks),
        "overall_ok": overall,
        "checks": CHECKS,
        "commands": COMMANDS,
    }
    SUMMARY_PATH.write_text(
        json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"wrote {SUMMARY_PATH}")
    print(f"commands {summary['commands_run'] - summary['commands_failed']}"
          f"/{summary['commands_run']} passed; checks {summary['checks_passed']}"
          f"/{summary['checks_total']} passed; overall_ok={overall}")
    if not overall:
        for c in failed_cmds:
            print(f"FAILED COMMAND {c['lane']}: {c['command']} rc={c['returncode']}")
        for c in failed_checks:
            print(f"FAILED CHECK {c['lane']}: {c['name']} {c['detail']}")
    return 0 if overall else 1


if __name__ == "__main__":
    raise SystemExit(main())
