#!/usr/bin/env python3
"""Unified exact verification entry point for the Wave-2 causal-fabric lab.

Runs the lab core tests and the L1--L8 lane scripts/tests in a fixed
deterministic order, with no network access, then checks that every expected
output is present, parses as JSON (or SVG), matches its recorded SHA-256 or
stable canonical digest, and satisfies key exact invariants.  Writes
``verification_summary.json`` next to this file and exits 0 iff everything
passes.

Python standard library only.  The three pytest-style lane suites are invoked
with ``python -m pytest`` when pytest is installed; otherwise a small stdlib
runner executes their plain ``test_*`` functions (including a minimal
``pytest.raises`` shim for ``test_lab_core.py``).  Unittest suites always run
through the standard library.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import re
import shlex
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SUMMARY_PATH = ROOT / "verification_summary.json"

# ---------------------------------------------------------------------------
# Expected exact artifacts.  Full-file hashes are used for environment-
# independent deterministic outputs.  L1 carries runtime_seconds/generated_utc
# and L5 carries an environment block, so those two are checked by a canonical
# digest of the stable portion plus explicit key invariants.

EXPECTED_FILE_HASHES = {
    "L2_foliations/results.json": "27880ba08e006a5e651458ebe42272e3e8f2a3367359f0b5a532f4a64b622750",
    "L3_objects_gliders/results.json": "96aff3ae9e27c5f2c57ca3c2cb6d44c8302dc68b2bdbe7073ae926effad87b69",
    "L4_compatibility/results.json": "2a4be0428b452b6775fe2b33afc6878b3cf93435628d80e304580e0e946b9c95",
    "L6_observer/results.json": "dcb1bf128dd2de1088dca5e46abec8d5f136244036b1ff7f1cadbc3ecb8df88c",
    "L8_independent_oracle/results.json": "db5fd32da0953a815f7a84e7ed6d338f43ba1e042408d7948a58fb17ba7e712b",
    "L7_visualizations/outputs/fig1_ca_glider_fabric.svg": "1a639f2be2c36f30f45698c6880ed57ddd51ef9b6326bf334149053991a84464",
    "L7_visualizations/outputs/fig2_foliations.svg": "edae2a58086cf328ed48968a36d43ca0c0f931ada84b98a25e47a5c9f99a5c81",
    "L7_visualizations/outputs/fig3_parity_obstruction.svg": "deb4ef15ab1f6154c0fbec87c2d6bce300102c69ec75780470a146a81b65739b",
}

EXPECTED_L1_FABRIC_HASHES = {
    "L1_ca_spacetime/fabrics/block_cnot.json": "bd1afa004857072ebb610b027aa2b97ee9a1a0bc632f46e07ec6b3461926dac6",
    "L1_ca_spacetime/fabrics/life.json": "2e5ba74a4eec38c7b28a1d87f08296a4dc69781974a7d39584faeab2f07abf23",
    "L1_ca_spacetime/fabrics/radius4_1d_template.json": "df8f0cca840c7f11d6275044071580289cf1fd62c14ae501f256e049abfd09af",
    "L1_ca_spacetime/fabrics/rule110.json": "2a82e56fe54dbbb3c512ea56351ff143746a364c8212d6014bfe6a3fa3780074",
    "L1_ca_spacetime/fabrics/rule90.json": "475025009863390cb2d9f3ff40b987109224a3c14d29b37d0e2ae111c00a31cb",
}

EXPECTED_L1_CORE_DIGEST = "6fd41594237fbf55bdcb9ef6df87deb180feeb3266fae2b623e5178312aef1cd"
EXPECTED_L5_CORE_DIGEST = "534f3118b06a20f00f153a714b193bae90bed8a179073a458e7cd263bf0bc03f"
EXPECTED_L5_PREREG_HASH = "fb60c85ab598dabc267e0a2425aa4f63ea78de67916303adc0d38a23ff0794d4"
EXPECTED_L5_FAMILIES = {
    "async_rewrite", "ca", "constraint_network",
    "control_duplication", "control_noise", "control_period2",
}
EXPECTED_L8_FAMILIES = [
    "chain_3_downsets", "conflicting_pair_2", "coupled_pair_2",
    "diamond_downsets_4", "disjunctive_cause_3", "empty_1",
    "grid_2x3_downsets_6", "ternary_conflict_3",
    "two_plus_two_downsets_4", "vgp_example19_3",
]

COMMANDS: list[dict] = []
CHECKS: list[dict] = []
LANES: list[dict] = []


# ---------------------------------------------------------------------------
# Utilities


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def canonical_digest(obj) -> str:
    text = json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _tail(text: str, limit: int = 1200) -> str:
    text = text.strip()
    return text if len(text) <= limit else text[-limit:]


def add_check(lane: str, name: str, ok: bool, detail: str = "") -> bool:
    ok = bool(ok)
    CHECKS.append({"lane": lane, "name": name, "ok": ok, "detail": detail})
    tag = "PASS" if ok else "FAIL"
    suffix = f" ({detail})" if detail and not ok else ""
    print(f"[{tag}] {lane}: {name}{suffix}")
    return ok


def check_eq(lane: str, name: str, actual, expected) -> bool:
    return add_check(lane, name, actual == expected, f"got {actual!r}, expected {expected!r}")


def check_true(lane: str, name: str, value, detail: str = "") -> bool:
    return add_check(lane, name, value is True, detail or f"got {value!r}")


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


def run_command(lane: str, name: str, argv: list[str], *, timeout: int = 300) -> dict:
    env = os.environ.copy()
    env["PYTHONHASHSEED"] = "0"
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    for key in (
        "http_proxy", "https_proxy", "HTTP_PROXY", "HTTPS_PROXY",
        "ALL_PROXY", "all_proxy",
    ):
        env[key] = ""
    start = time.monotonic()
    try:
        proc = subprocess.run(
            argv,
            cwd=str(ROOT),
            env=env,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        rc, stdout, stderr = proc.returncode, proc.stdout, proc.stderr
    except Exception as exc:  # noqa: BLE001 - report any launch/timeout failure
        rc, stdout, stderr = -1, "", f"{type(exc).__name__}: {exc}"
    duration = round(time.monotonic() - start, 3)
    shown = [("python3" if i == 0 and a == sys.executable else a) for i, a in enumerate(argv)]
    record = {
        "lane": lane,
        "name": name,
        "argv": argv,
        "command": shlex.join(shown),
        "cwd": str(ROOT),
        "returncode": rc,
        "ok": rc == 0,
        "duration_seconds": duration,
        "stdout_tail": _tail(stdout),
        "stderr_tail": _tail(stderr),
    }
    COMMANDS.append(record)
    return record


def load_json(lane: str, rel: str):
    path = ROOT / rel
    if not path.is_file():
        add_check(lane, f"{rel}: exists", False)
        return None
    if not add_check(lane, f"{rel}: exists", True):
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:  # noqa: BLE001
        add_check(lane, f"{rel}: valid JSON", False, f"{type(exc).__name__}: {exc}")
        return None
    add_check(lane, f"{rel}: valid JSON", True)
    return data


def check_file_hash(lane: str, rel: str, expected: str) -> bool:
    path = ROOT / rel
    if not path.is_file():
        return add_check(lane, f"sha256 {rel}", False, "file missing")
    actual = sha256_file(path)
    return add_check(lane, f"sha256 {rel}", actual == expected,
                     f"got {actual}, expected {expected}")


# ---------------------------------------------------------------------------
# Test runners (pytest-style suites with stdlib fallback, unittest suites)

_PYTEST_FALLBACK = r'''
import importlib.util, json, re, sys, traceback, types
from pathlib import Path

class _Raises:
    def __init__(self, exc, match=None):
        self.exc = exc
        self.match = match
    def __enter__(self):
        return self
    def __exit__(self, typ, val, tb):
        if typ is None:
            raise AssertionError(f"DID NOT RAISE {self.exc!r}")
        if not issubclass(typ, self.exc):
            return False
        if self.match is not None and re.search(self.match, str(val)) is None:
            raise AssertionError(f"pattern {self.match!r} not in {str(val)!r}")
        return True

fake = types.ModuleType("pytest")
fake.raises = lambda exc, match=None: _Raises(exc, match)
sys.modules.setdefault("pytest", fake)

ran = 0
failures = []
for arg in sys.argv[1:]:
    path = Path(arg).resolve()
    spec = importlib.util.spec_from_file_location("_w2_test_" + path.stem, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    try:
        spec.loader.exec_module(mod)
    except Exception:
        failures.append({"file": str(path), "test": "<import>", "error": traceback.format_exc()})
        continue
    for name, fn in list(vars(mod).items()):
        if not (name.startswith("test_") and callable(fn)):
            continue
        code = getattr(fn, "__code__", None)
        if code is not None and code.co_argcount:
            continue
        ran += 1
        try:
            fn()
        except Exception:
            failures.append({"file": str(path), "test": name, "error": traceback.format_exc()})

print(json.dumps({"ok": not failures, "tests": ran, "failed": len(failures)}))
if failures:
    for item in failures:
        print(item["test"], item["error"], file=sys.stderr)
    raise SystemExit(1)
'''


def run_pytest_style_suite(lane: str, files: list[str], *, timeout: int = 180) -> None:
    if importlib.util.find_spec("pytest") is not None:
        rec = run_command(
            lane,
            "pytest",
            [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", *files],
            timeout=timeout,
        )
        add_check(lane, "pytest suite passed", rec["returncode"] == 0, rec["stdout_tail"] or rec["stderr_tail"])
    else:
        rec = run_command(
            lane,
            "stdlib test fallback",
            [sys.executable, "-c", _PYTEST_FALLBACK, *files],
            timeout=timeout,
        )
        add_check(lane, "stdlib test fallback passed", rec["returncode"] == 0,
                  rec["stdout_tail"] or rec["stderr_tail"])


def run_unittest_suite(lane: str, start_dir: str, pattern: str = "test_*.py", *, timeout: int = 180) -> None:
    rec = run_command(
        lane,
        "unittest",
        [sys.executable, "-m", "unittest", "discover", "-s", start_dir, "-p", pattern, "-q"],
        timeout=timeout,
    )
    add_check(lane, "unittest suite passed", rec["returncode"] == 0,
              rec["stdout_tail"] or rec["stderr_tail"])


# ---------------------------------------------------------------------------
# Lane checks


def verify_core() -> None:
    lane = "core"
    add_check(lane, "lab_core.py exists", (ROOT / "lab_core.py").is_file())
    add_check(lane, "test_lab_core.py exists", (ROOT / "test_lab_core.py").is_file())
    run_pytest_style_suite(lane, ["test_lab_core.py"])


def verify_l1() -> None:
    lane = "L1"
    rec = run_command(lane, "run_experiment.py", [sys.executable, "L1_ca_spacetime/run_experiment.py"], timeout=300)
    add_check(lane, "run_experiment.py exited 0", rec["returncode"] == 0, rec["stderr_tail"])
    run_pytest_style_suite(lane, ["L1_ca_spacetime/tests/test_name_free.py"])
    data = load_json(lane, "L1_ca_spacetime/results.json")
    if data is None:
        return
    required = {
        "checks", "definitions", "effective_dependence", "fabrics",
        "non_identifiability", "order_invariants", "parameters", "reconstruction",
    }
    add_check(lane, "results schema keys", required <= set(data),
              f"missing {sorted(required - set(data))}")
    add_check(lane, "anonymous output scan passes",
              get_path(data, "checks.anonymous_output_scan.all_fabrics_pass") is True)
    expected_fabrics = {
        "rule90": (2501, 7320, 1.0),
        "rule110": (2501, 7320, 1.0),
        "life": (3328, 27648, 2.0),
        "block_cnot": (1000, 1920, 1.1162),
        "radius4_1d_template": (891, 7290, 1.0843),
    }
    check_eq(lane, "fabric set", sorted(get_path(data, "fabrics", {}).keys()), sorted(expected_fabrics))
    for name, (n_events, n_edges, dim) in expected_fabrics.items():
        f = get_path(data, f"fabrics.{name}", {})
        check_eq(lane, f"{name} n_events", f.get("n_events"), n_events)
        check_eq(lane, f"{name} n_causal_template_edges", f.get("n_causal_template_edges"), n_edges)
        check_eq(lane, f"{name} anonymous dimension estimate",
                 get_path(f, "dimension_estimate_from_anonymous_fabric.dimension_estimate"), dim)
        check_true(lane, f"{name} graded", get_path(f, "rank.graded"))
    expected_eff = {"rule90": 313418, "rule110": 410233, "life": 42824, "block_cnot": 64920}
    for name, pairs in expected_eff.items():
        check_eq(lane, f"{name} multi-step effective pairs",
                 get_path(data, f"effective_dependence.{name}.multi_step_perturbation.effective_pairs"), pairs)

    # Name-free structural dispatch (detector, derived threshold, H budget).
    dispatch_checks = get_path(data, "checks.name_free_structural_dispatch", {})
    check_eq(lane, "structural detectors", dispatch_checks.get("detectors"),
             {"block_cnot": "generic_local", "life": "block_2d",
              "radius4_1d_template": "ring_cycle", "rule110": "ring_cycle",
              "rule90": "ring_cycle"})
    check_eq(lane, "derived overlap thresholds", dispatch_checks.get("derived_thresholds"),
             {"block_cnot": 2, "life": 4, "radius4_1d_template": 8,
              "rule110": 2, "rule90": 2})
    check_eq(lane, "sample ranks", dispatch_checks.get("sample_ranks"),
             {"block_cnot": 1, "life": 1, "radius4_1d_template": 1,
              "rule110": 1, "rule90": 1})
    check_eq(lane, "dimension H budgets", dispatch_checks.get("dimension_H"),
             {"block_cnot": 8, "life": 7, "radius4_1d_template": 8,
              "rule110": 8, "rule90": 8})

    # Exact non-identifiability witnesses (headline boundary facts).
    causal = get_path(data, "non_identifiability.causal_graph_ignores_rule", {})
    check_true(lane, "Rule 90/110 identical template edge set", causal.get("identical_template_edge_set"))
    check_eq(lane, "Rule 90/110 causal-only WL collision",
             (causal.get("wl_causal_only_rule90"), causal.get("wl_causal_only_rule110")),
             ("7126216d8e371f0e", "7126216d8e371f0e"))
    check_true(lane, "Rule 90/110 state-colored WL separation", causal.get("state_colored_signatures_differ"))
    comp = get_path(data, "non_identifiability.complement_gauge_rule90_vs_rule165.isomorphism_with_state_complement", {})
    check_eq(lane, "Rule 90<->165 complement isomorphism",
             (comp.get("n_mapped"), comp.get("states_ok"), comp.get("edges_ok")), (2501, True, True))
    mir = get_path(data, "non_identifiability.mirror_gauge_rule110_vs_rule124.isomorphism_under_spatial_reflection", {})
    check_eq(lane, "Rule 110<->124 mirror isomorphism",
             (mir.get("n_mapped"), mir.get("states_ok"), mir.get("edges_ok")), (2501, True, True))
    degree9 = get_path(data, "non_identifiability.local_degree_9_ambiguity", {})
    check_eq(lane, "degree 9 ambiguity dimensions",
             (get_path(degree9, "radius4_dimension_estimate.dimension_estimate"),
              get_path(degree9, "life_dimension_estimate.dimension_estimate")), (1.0843, 2.0))
    bounded = get_path(data, "non_identifiability.bounded_access_circumference", {})
    check_eq(lane, "bounded access circumference witness",
             (bounded.get("diamonds_equal"), bounded.get("diamond_events")), (True, 49))
    td = get_path(data, "non_identifiability.temporal_direction", {})
    check_true(lane, "causal-only reversal edge isomorphism", td.get("causal_only_time_reversal_edge_isomorphism"))
    check_true(lane, "block CNOT reversed trajectory reproduces forward",
               td.get("block_cnot_reverse_trajectory_reproduces_forward"))

    # Stable canonical digest excludes only the volatile timestamp/runtime fields.
    core = {k: v for k, v in data.items() if k not in ("runtime_seconds", "generated_utc")}
    actual_digest = canonical_digest(core)
    add_check(lane, "canonical stable digest", actual_digest == EXPECTED_L1_CORE_DIGEST,
              f"got {actual_digest}, expected {EXPECTED_L1_CORE_DIGEST}")

    # Fabric files: hashes + independent anonymity/schema scan.
    for rel, expected_hash in EXPECTED_L1_FABRIC_HASHES.items():
        check_file_hash(lane, rel, expected_hash)
    forbidden_top = {"format", "event_schema", "edge_schema", "events", "edges"}
    forbidden_event_keys = {"x", "y", "t", "time", "timestamp", "coord", "cell", "rule"}
    for rel in EXPECTED_L1_FABRIC_HASHES:
        p = ROOT / rel
        if not p.is_file():
            add_check(lane, f"{rel}: anonymity scan", False, "file missing")
            continue
        try:
            fab = json.loads(p.read_text(encoding="utf-8"))
            ok = (
                set(fab) == forbidden_top
                and len(fab["events"]) > 0
                and all(set(e) == {"id", "state"} and e["state"] in (0, 1) for e in fab["events"])
                and all(isinstance(e, list) and len(e) == 2 for e in fab["edges"])
                and not any(k in forbidden_event_keys for e in fab["events"] for k in e)
            )
            add_check(lane, f"{rel}: anonymity scan", ok)
        except Exception as exc:  # noqa: BLE001
            add_check(lane, f"{rel}: anonymity scan", False, f"{type(exc).__name__}: {exc}")


def verify_l2() -> None:
    lane = "L2"
    rec = run_command(lane, "l2_foliations.py", [sys.executable, "L2_foliations/l2_foliations.py"])
    add_check(lane, "l2_foliations.py exited 0", rec["returncode"] == 0, rec["stderr_tail"])
    run_pytest_style_suite(lane, ["L2_foliations/tests/test_l2_foliations.py"])
    check_file_hash(lane, "L2_foliations/results.json", EXPECTED_FILE_HASHES["L2_foliations/results.json"])
    data = load_json(lane, "L2_foliations/results.json")
    if data is None:
        return
    check_eq(lane, "lane field", data.get("lane"), "L2_foliations")
    expected_examples = ["antichain2", "diamond", "n_poset", "single_event", "two_chains", "v_poset"]
    check_eq(lane, "example set", sorted(get_path(data, "examples", {}).keys()), expected_examples)
    expected_counts = {
        "diamond": (4, 2, 3, 2, 6, 3, 1),
        "n_poset": (4, 5, 2, 2, 8, 11, 1),
        "two_chains": (4, 6, 2, 2, 9, 13, 5),
        "v_poset": (3, 2, 2, 2, 5, 3, 1),
        "antichain2": (2, 2, 1, 2, 4, 3, 3),
        "single_event": (1, 1, 1, 1, 2, 1, 1),
    }
    for name, vals in expected_counts.items():
        ex = get_path(data, f"examples.{name}", {})
        inv = ex.get("invariants", {})
        got = (
            inv.get("num_events"), inv.get("num_linear_extensions"),
            inv.get("height"), inv.get("width"), inv.get("num_order_ideals"),
            get_path(ex, "strict_layering_stats.num_foliations"),
            get_path(ex, "cover_preserving_layering_stats.num_foliations"),
        )
        check_eq(lane, f"{name} exact enumeration counts", got, vals)
    checks = data.get("checks", {})
    for key in (
        "all_linear_extension_intersections_recover_causal_order",
        "no_comparable_pair_simultaneous_in_any_strict_layering",
        "every_strict_layering_refines_to_only_linear_extensions",
        "cover_preserving_layerings_are_a_subset_of_strict_layerings",
    ):
        check_true(lane, f"check {key}", checks.get(key))
    r = get_path(data, "retiming.diamond", {})
    check_eq(lane, "diamond retiming slices/simultaneous",
             (r.get("num_slices_sync"), r.get("num_slices_seq"),
              r.get("simultaneous_pairs_sync"), r.get("simultaneous_pairs_seq")), (3, 4, 1, 0))
    check_eq(lane, "diamond retiming foliation identities",
             (r.get("same_causal_order"), r.get("sync_and_seq_induce_same_foliation"),
              r.get("sync_and_reparameterised_induce_same_foliation")), (True, False, True))
    hidden = get_path(data, "spurious_and_hidden.n_poset_hidden_extended_link", {})
    check_eq(lane, "N-poset hidden link witness",
             (hidden.get("appears_as_layer_in_strict_layering"),
              hidden.get("appears_as_layer_in_cover_preserving_layering"),
              hidden.get("is_cutset_meets_every_maximal_chain")), (True, False, False))
    conflict = get_path(data, "spurious_and_hidden.conflict_boundary_spurious_state", {})
    check_true(lane, "conflict boundary spurious state witness",
               conflict.get("conflict_aware_runs") is not None and
               conflict.get("configuration_antichain_slice_pair_a_b_present") is False)


def verify_l3() -> None:
    lane = "L3"
    rec = run_command(lane, "l3_objects_gliders.py", [sys.executable, "L3_objects_gliders/l3_objects_gliders.py"], timeout=240)
    add_check(lane, "l3_objects_gliders.py exited 0", rec["returncode"] == 0, rec["stderr_tail"])
    check_file_hash(lane, "L3_objects_gliders/results.json", EXPECTED_FILE_HASHES["L3_objects_gliders/results.json"])
    data = load_json(lane, "L3_objects_gliders/results.json")
    if data is None:
        return
    required = {
        "ambiguity", "background", "controls", "criteria_tests", "definitions",
        "experiment", "interaction", "lane", "limitations", "rule",
        "scalar_proxy_failure", "scenarios", "sources",
    }
    add_check(lane, "results schema keys", required <= set(data),
              f"missing {sorted(required - set(data))}")
    check_eq(lane, "scenario set", sorted(get_path(data, "scenarios", {}).keys()),
             ["a_glider", "collision", "noise", "pure_ether", "random"])
    c5 = get_path(data, "criteria_tests.C5_background_relative_defect", {})
    counts = {name: get_path(c5, f"{name}.ether.count") for name in c5}
    check_eq(lane, "C5 ether-reference defect counts", counts,
             {"a_glider": 240, "collision": 476, "noise": 1615, "pure_ether": 0, "random": 2355})
    c1 = get_path(data, "criteria_tests.C1_causal_connectedness", {})
    check_eq(lane, "C1 depth-2/depth-3 defect fragments",
             (c1.get("a_glider_defect_events_depth2"), c1.get("a_glider_defect_components_depth2"),
              c1.get("a_glider_defect_events_depth3"), c1.get("a_glider_defect_components_depth3")),
             (240, 4, 442, 1))
    check_eq(lane, "C1 depth-3 connected temporal windows",
             (c1.get("temporal_windows_causally_connected_depth3"),
              c1.get("temporal_windows_total_depth3")), (507, 741))
    c3 = get_path(data, "criteria_tests.C3_periodic_causal_motif", {})
    check_true(lane, "C3 naive traveling wave accepts ether",
               bool(get_path(c3, "pure_ether.periodic_translation_motif")))
    check_true(lane, "C3 naive traveling wave accepts glider",
               bool(get_path(c3, "a_glider.periodic_translation_motif")))
    check_true(lane, "C3 bounded motif isolates glider",
               get_path(c3, "a_glider.bounded_localized_motif") is True and
               get_path(c3, "pure_ether.bounded_localized_motif") is False)
    check_eq(lane, "collision annihilation",
             (get_path(data, "interaction.annihilation_to_background"),
              get_path(data, "interaction.defect_free_from_t")), (True, 58))
    cluster_counts = get_path(data, "interaction.n_components_at") or {}
    check_eq(lane, "time-local interaction clusters at t=2,10,55,60",
             (cluster_counts.get("2"), cluster_counts.get("10"),
              cluster_counts.get("55"), cluster_counts.get("60")), (2, 4, 2, 0))
    check_true(lane, "scalar proxy failure witnesses recorded",
               bool(get_path(data, "scalar_proxy_failure.failure_witnesses")))
    check_true(lane, "limitations recorded", bool(get_path(data, "limitations")))


def verify_l4() -> None:
    lane = "L4"
    rec = run_command(lane, "experiment.py", [sys.executable, "L4_compatibility/experiment.py"])
    add_check(lane, "experiment.py exited 0", rec["returncode"] == 0, rec["stderr_tail"])
    rec2 = run_command(lane, "independent_check.py", [sys.executable, "L4_compatibility/independent_check.py"])
    add_check(lane, "independent_check.py exited 0", rec2["returncode"] == 0, rec2["stderr_tail"])
    payload = None
    lines = [line for line in rec2["stdout_tail"].splitlines() if line.strip()]
    if lines:
        try:
            payload = json.loads(lines[-1])
        except Exception:  # noqa: BLE001
            payload = None
    check_eq(lane, "independent checker summary",
             (get_path(payload, "ok"), get_path(payload, "checks"), get_path(payload, "failed")),
             (True, 65, 0))
    check_file_hash(lane, "L4_compatibility/results.json", EXPECTED_FILE_HASHES["L4_compatibility/results.json"])
    data = load_json(lane, "L4_compatibility/results.json")
    if data is None:
        return
    check_eq(lane, "schema", data.get("schema"), "computation_as_spacetime_wave2_L4_compatibility_v1")
    check_eq(lane, "object set", sorted(get_path(data, "objects", {}).keys()),
             ["join_tree_positive_control", "k4_3coloring", "parity_fiber_tensor",
              "parity_triangle", "round32_corner_witness"])
    h = get_path(data, "summary.headline", {})
    check_eq(lane, "parity triangle obstruction",
             (get_path(h, "parity_triangle.pairwise_consistent"),
              get_path(h, "parity_triangle.global_sections"),
              get_path(h, "parity_triangle.arc_consistent"),
              get_path(h, "parity_triangle.path_consistent")),
             (True, 0, True, False))
    check_eq(lane, "K4 3-coloring obstruction",
             (get_path(h, "k4_3coloring.strong_3_consistent"),
              get_path(h, "k4_3coloring.strong_4_consistent"),
              get_path(h, "k4_3coloring.global_sections")), (True, False, 0))
    check_eq(lane, "join-tree positive control",
             (get_path(h, "join_tree_positive_control.global_sections"),
              get_path(h, "join_tree_positive_control.dp_count_equals_bruteforce")), (24, True))
    check_eq(lane, "Round-32 corner witness",
             (get_path(h, "round32_corner_witness.chart5_loss"),
              get_path(h, "round32_corner_witness.minimal_star_size"),
              get_path(h, "round32_corner_witness.boolean_rank_E5")), (1, 2, 2))
    check_eq(lane, "parity fiber tensor ranks",
             (get_path(h, "parity_fiber_tensor.real_tensor_rank"),
              get_path(h, "parity_fiber_tensor.boolean_rank"),
              get_path(h, "parity_fiber_tensor.decomposable_level")), (2, 4, 3))


def verify_l5() -> None:
    lane = "L5"
    rec = run_command(lane, "run_experiment.py", [sys.executable, "L5_blinded/run_experiment.py"])
    add_check(lane, "run_experiment.py exited 0", rec["returncode"] == 0, rec["stderr_tail"])
    run_pytest_style_suite(lane, ["L5_blinded/tests/test_l5_blinded.py"])
    prereg = ROOT / "L5_blinded/PREREGISTRATION.md"
    actual_prereg = sha256_file(prereg) if prereg.is_file() else None
    add_check(lane, "PREREGISTRATION.md sha256", actual_prereg == EXPECTED_L5_PREREG_HASH,
              f"got {actual_prereg}, expected {EXPECTED_L5_PREREG_HASH}")
    data = load_json(lane, "L5_blinded/results.json")
    if data is None:
        return
    required = {
        "blinding_checks", "dataset_spec", "experiment", "metrics",
        "post_hoc_diagnostics", "preregistration",
    }
    add_check(lane, "results schema keys", required <= set(data),
              f"missing {sorted(required - set(data))}")
    check_eq(lane, "recorded preregistration hash",
             get_path(data, "preregistration.sha256"), EXPECTED_L5_PREREG_HASH)
    check_true(lane, "preregistration frozen before evaluation",
               get_path(data, "preregistration.frozen_before_evaluation"))
    check_eq(lane, "dataset size", get_path(data, "dataset_spec.n_examples"), 92)
    check_eq(lane, "forbidden metadata violations",
             get_path(data, "blinding_checks.forbidden_metadata_violations"), [])
    check_eq(lane, "public format counts",
             get_path(data, "blinding_checks.public_format_counts"),
             {"unlabelled_local_fabric_v1": 92})
    expected_acc = {
        "effective_arity": 0.4674,
        "object_present": 0.9348,
        "dimension": 0.9891,
        "arrow": 0.9565,
    }
    for target, acc in expected_acc.items():
        check_eq(lane, f"{target} accuracy",
                 get_path(data, f"metrics.targets.{target}.accuracy"), acc)
        conf = get_path(data, f"metrics.targets.{target}.confusion_truth_rows_pred_cols", {})
        total = sum(v for row in conf.values() for v in row.values())
        check_eq(lane, f"{target} confusion total", total, 92)
    check_eq(lane, "family set", sorted(get_path(data, "metrics.per_family", {}).keys()),
             sorted(EXPECTED_L5_FAMILIES))
    check_eq(lane, "structured/control sizes",
             (get_path(data, "metrics.structured_families.n"),
              get_path(data, "metrics.negative_controls.n")), (76, 16))
    neg = get_path(data, "metrics.negative_controls", {})
    check_eq(lane, "negative-control false-claim counts",
             (neg.get("false_arity_claims"), neg.get("false_directional_calls"),
              neg.get("false_object_positives")), (0, 0, 1))
    # Stable canonical digest excludes only the environment block.
    core = {k: v for k, v in data.items() if k != "environment"}
    actual_digest = canonical_digest(core)
    add_check(lane, "canonical stable digest", actual_digest == EXPECTED_L5_CORE_DIGEST,
              f"got {actual_digest}, expected {EXPECTED_L5_CORE_DIGEST}")


def verify_l6() -> None:
    lane = "L6"
    rec = run_command(lane, "l6_observer_views.py", [sys.executable, "L6_observer/l6_observer_views.py"])
    add_check(lane, "l6_observer_views.py exited 0", rec["returncode"] == 0, rec["stderr_tail"])
    run_unittest_suite(lane, "L6_observer/tests")
    check_file_hash(lane, "L6_observer/results.json", EXPECTED_FILE_HASHES["L6_observer/results.json"])
    data = load_json(lane, "L6_observer/results.json")
    if data is None:
        return
    required = {
        "checks", "description", "experiment", "graph_fabric",
        "intervention_vs_passive", "literature_anchor",
        "memory_and_record_capacity", "poset_fabric",
    }
    add_check(lane, "results schema keys", required <= set(data),
              f"missing {sorted(required - set(data))}")
    checks = data.get("checks", {})
    check_true(lane, "C3/C6 passive views equal all depths",
               checks.get("c3_c6_passive_views_equal_all_depths_0_to_14"))
    check_true(lane, "C3/C6 never separated pair present",
               checks.get("c3_c6_never_separated_pair_present"))
    check_eq(lane, "graph partition stabilised depth",
             checks.get("graph_partition_stabilised_at_depth"), 4)
    check_eq(lane, "intervention single-lift cut depth",
             checks.get("intervention_single_lift_cut_min_depth"), 3)
    check_true(lane, "fibre-symmetric cut equal", checks.get("fibre_symmetric_cut_equal"))
    check_true(lane, "all poset full-fabric features reconstructible",
               checks.get("all_poset_full_fabric_features_reconstructible"))
    check_eq(lane, "horizon equals saturating counter",
             checks.get("horizon_equals_saturating_counter"),
             {"h0==m1": True, "h1==m2": True, "h2==m3": True, "h3==m4": True})
    check_eq(lane, "K2 causal-past class",
             checks.get("poset_causal_past_class_of_K2"),
             ["DIAMOND@1", "FORK@1", "FORK@2", "FORKCHAIN@1", "K2@1", "K3@1", "TWOC@1"])


def verify_l7() -> None:
    lane = "L7"
    rec = run_command(lane, "generate_visualizations.py",
                      [sys.executable, "L7_visualizations/generate_visualizations.py"])
    add_check(lane, "generate_visualizations.py exited 0", rec["returncode"] == 0, rec["stderr_tail"])
    run_unittest_suite(lane, "L7_visualizations")
    svg_ns = "{http://www.w3.org/2000/svg}svg"
    forbidden = re.compile(r"<script|href\s*=|xlink:href|url\(|@import|<image", re.I)
    for rel, expected in EXPECTED_FILE_HASHES.items():
        if not rel.endswith(".svg"):
            continue
        check_file_hash(lane, rel, expected)
        path = ROOT / rel
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8")
        try:
            root = ET.fromstring(text)
            xml_ok = root.tag == svg_ns
        except Exception:  # noqa: BLE001
            xml_ok = False
        stripped = text.replace('xmlns="http://www.w3.org/2000/svg"', "")
        add_check(lane, f"{Path(rel).name}: valid self-contained SVG",
                  xml_ok and forbidden.search(text) is None and "http" not in stripped)
    add_check(lane, "README.md exists", (ROOT / "L7_visualizations/README.md").is_file())


def verify_l8() -> None:
    lane = "L8"
    # Explicitly exercise the direct-script entry point (not only module form).
    rec = run_command(lane, "direct run_all.py", [sys.executable, "L8_independent_oracle/run_all.py"])
    add_check(lane, "direct run_all.py exited 0", rec["returncode"] == 0, rec["stderr_tail"])
    check_file_hash(lane, "L8_independent_oracle/results.json",
                    EXPECTED_FILE_HASHES["L8_independent_oracle/results.json"])
    data = load_json(lane, "L8_independent_oracle/results.json")
    if data is None:
        return
    check_eq(lane, "schema_version", data.get("schema_version"), 1)
    check_eq(lane, "lane/program", (data.get("lane"), data.get("program")),
             ("L8_independent_oracle", "computation_as_spacetime_wave2"))
    check_true(lane, "stdlib_only flag", data.get("stdlib_only"))
    summary = data.get("summary", {})
    check_true(lane, "all summary checks passed", summary.get("all_checks_passed"))
    check_eq(lane, "summary counts",
             (summary.get("checks_passed"), summary.get("check_count")), (11, 11))
    check_eq(lane, "benchmark families", sorted(data.get("benchmark_families", {}).keys()),
             EXPECTED_L8_FAMILIES)
    theorem_checks = data.get("theorem_checks", [])
    check_eq(lane, "theorem check statuses",
             [(c.get("id"), c.get("status")) for c in theorem_checks],
             [(f"TC-{i:02d}", "passed") for i in range(1, 12)])
    check_eq(lane, "source check count", len(data.get("source_checks", [])), 3)
    check_eq(lane, "named poset/covering/dynamics counts",
             (summary.get("named_poset_count"), summary.get("covering_graph_count"),
              summary.get("dynamics_instance_count")), (8, 6, 8))


def verify_environment() -> None:
    lane = "environment"
    # Static no-network audit: reject imports of network clients in lab Python files.
    net_pattern = re.compile(
        r"^\s*(?:import|from)\s+(?:socket|urllib\.request|http\.client|requests|httpx|ftplib|smtplib|telnetlib)\b",
        re.M,
    )
    offending = []
    for path in sorted(ROOT.rglob("*.py")):
        if path.name == "verify_all.py":
            continue
        if "__pycache__" in path.parts:
            continue
        match = net_pattern.search(path.read_text(encoding="utf-8", errors="replace"))
        if match:
            offending.append(f"{path.relative_to(ROOT)}: {match.group(0).strip()}")
    add_check(lane, "no network-client imports in lab Python files", not offending,
              "; ".join(offending))


# ---------------------------------------------------------------------------
# Main


def main() -> int:
    start = time.monotonic()
    print(f"Wave-2 verifier root: {ROOT}")
    print("Deterministic order: environment -> core -> L1 -> L2 -> L3 -> L4 -> L5 -> L6 -> L7 -> L8")
    verify_environment()
    verify_core()
    verify_l1()
    verify_l2()
    verify_l3()
    verify_l4()
    verify_l5()
    verify_l6()
    verify_l7()
    verify_l8()

    # Summarize per-lane status.
    lane_order = ["environment", "core", "L1", "L2", "L3", "L4", "L5", "L6", "L7", "L8"]
    for lane in lane_order:
        lane_checks = [c for c in CHECKS if c["lane"] == lane]
        lane_commands = [c for c in COMMANDS if c["lane"] == lane]
        LANES.append({
            "lane": lane,
            "ok": all(c["ok"] for c in lane_checks) and all(c["ok"] for c in lane_commands),
            "checks_total": len(lane_checks),
            "checks_passed": sum(1 for c in lane_checks if c["ok"]),
            "commands_total": len(lane_commands),
            "commands_failed": sum(1 for c in lane_commands if not c["ok"]),
        })

    failed_checks = [c for c in CHECKS if not c["ok"]]
    failed_commands = [c for c in COMMANDS if not c["ok"]]
    overall_ok = not failed_checks and not failed_commands
    elapsed = round(time.monotonic() - start, 3)
    summary = {
        "program": "computation_as_spacetime_wave2",
        "verifier": "experiments/computation_as_spacetime/wave2/verify_all.py",
        "python": sys.version.split()[0],
        "stdlib_only_verifier_imports": True,
        "network_used": False,
        "deterministic_order": lane_order,
        "overall_ok": overall_ok,
        "counts": {
            "checks_total": len(CHECKS),
            "checks_passed": sum(1 for c in CHECKS if c["ok"]),
            "checks_failed": len(failed_checks),
            "commands_total": len(COMMANDS),
            "commands_passed": sum(1 for c in COMMANDS if c["ok"]),
            "commands_failed": len(failed_commands),
        },
        "lanes": LANES,
        "expected_file_hashes": EXPECTED_FILE_HASHES,
        "expected_l1_fabric_hashes": EXPECTED_L1_FABRIC_HASHES,
        "expected_l1_core_digest": EXPECTED_L1_CORE_DIGEST,
        "expected_l5_core_digest": EXPECTED_L5_CORE_DIGEST,
        "expected_l5_preregistration_sha256": EXPECTED_L5_PREREG_HASH,
        "checks": CHECKS,
        "commands": COMMANDS,
        "elapsed_seconds": elapsed,
    }
    SUMMARY_PATH.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(
        f"\n{'PASS' if overall_ok else 'FAIL'}: "
        f"{summary['counts']['checks_passed']}/{summary['counts']['checks_total']} checks, "
        f"{summary['counts']['commands_passed']}/{summary['counts']['commands_total']} commands, "
        f"{elapsed}s; wrote {SUMMARY_PATH}"
    )
    if not overall_ok:
        for c in failed_checks:
            print(f"  FAILED CHECK {c['lane']}: {c['name']} - {c['detail']}")
        for c in failed_commands:
            print(f"  FAILED COMMAND {c['lane']}: {c['command']} rc={c['returncode']} - {c['stderr_tail']}")
    return 0 if overall_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
