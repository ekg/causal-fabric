"""Deterministic lane runner for ``round19_cybernetics``.

    python3 -m experiments.round19_cybernetics.run_all

Writes ``data/results.json`` and ``manifest.json`` (sorted keys, indent 2,
trailing newline, no floats anywhere) and prints a check summary.
"""

import ast
import hashlib
import json
import os
import sys

from . import sections as S
from . import core as C

LANE = "round19_cybernetics"
OWNER = "round19-cybernetics"
ROUND = 19
PREFIX = "R19CYB-"
BASE_COMMIT = "03b9fd9"

HERE = os.path.dirname(os.path.abspath(__file__))
TEST_PATH = os.path.join(os.path.dirname(os.path.dirname(HERE)), "tests",
                         "test_round19_cybernetics.py")

FORBIDDEN_IMPORTS = {
    "numpy", "scipy", "random", "secrets", "time", "datetime",
    "statistics", "cmath", "decimal", "sympy", "mpmath", "torch",
    "sklearn", "pandas",
}


def sha256_file(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def ast_discipline_report():
    out = []
    for name in ("__init__.py", "core.py", "sections.py", "run_all.py"):
        path = os.path.join(HERE, name)
        with open(path, "r", encoding="utf-8") as fh:
            src = fh.read()
        tree = ast.parse(src)
        float_literals = 0
        bad_imports = []
        sibling_imports = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, float):
                float_literals += 1
            if isinstance(node, ast.Import):
                for al in node.names:
                    root = al.name.split(".")[0]
                    if root in FORBIDDEN_IMPORTS:
                        bad_imports.append(al.name)
                    if al.name.startswith("experiments."):
                        sibling_imports.append(al.name)
            if isinstance(node, ast.ImportFrom):
                mod = node.module or ""
                root = mod.split(".")[0]
                if root in FORBIDDEN_IMPORTS:
                    bad_imports.append(mod)
                if mod.startswith("experiments."):
                    sibling_imports.append(mod)
        out.append({
            "file": name,
            "float_literals": float_literals,
            "forbidden_imports": bad_imports,
            "sibling_imports": sibling_imports,
            "ok": float_literals == 0 and not bad_imports
                  and not sibling_imports,
        })
    return out


def has_float(obj):
    if isinstance(obj, float):
        return True
    if isinstance(obj, dict):
        return any(has_float(v) for v in obj.values())
    if isinstance(obj, (list, tuple)):
        return any(has_float(v) for v in obj)
    return False


def _build_checks(results):
    checks = []

    def add(cid, name, passed, detail):
        checks.append({"id": cid, "name": name,
                       "passed": bool(passed), "detail": detail})

    sources = results["sources"]
    conv = results["conventions"]
    one_uni = results["one_shot_universes"]
    one_ex = results["one_shot_examples"]
    inter = results["interactive_examples"]
    inter_uni = results["interactive_universe"]
    adapt_uni = results["adaptation_family_universe"]
    equiv = results["one_shot_frame_equivalence"]
    disc = results["discipline_scan"]

    quote_hashes_ok = all(len(it["quote_sha256_ascii"]) == len(it["quotes"])
                          for it in sources["items"])
    add("C01", "conventions, BRIEF base model and primary sources",
        conv["no_floats_no_rng_no_clock_no_sibling_import"]
        and quote_hashes_ok and len(sources["items"]) == 5
        and all(it["quotes"] or "caveats" in it for it in sources["items"]),
        "5 primary sources with URLs/DOIs/locators/caveats; BRIEF base "
        "model definitions and caps present")

    add("C02", "one-shot exact blockwise partition condition and Helly "
        "obstruction",
        one_ex["helly_pairwise_compatible_no_common_action"]
        ["pairwise_compatible"]
        and one_ex["helly_pairwise_compatible_no_common_action"]
        ["helly_failure"]
        and one_ex["helly_pairwise_compatible_no_common_action"]["tau"] == 2
        and one_uni["D2_A2_Z2"]["ashby_violations"] == 0
        and one_uni["D3_A3_Z3"]["goals"]["singleton_0"]
        ["ashby_violations"] == 0
        and one_uni["D3_A3_Z3"]["goals"]["size2_01"]
        ["pairwise_but_no_common_helly_failures"] == 48,
        "blockwise common-action condition; 3x3 Helly witness; exhaustive "
        "19683-table universe scanned with 216 column-injective tables; "
        "48 Helly failures (size-2 goal)")

    add("C03", "exact integer Ashby requisite-variety inequality, tight "
        "witness and failures",
        one_ex["ashby_tight_equality"]["column_injective"]
        and one_ex["ashby_tight_equality"]["ashby_violations"] == 0
        and one_ex["ashby_tight_equality"]["min_response_variety"] == 2
        and one_ex["ashby_counterexample_noninjective_column"]
        ["violates_bound"]
        and not one_ex["ashby_counterexample_noninjective_column"]
        ["column_injective"]
        and one_ex["restricted_actuator_counterexample"]["column_injective"]
        and one_ex["restricted_actuator_counterexample"]
        ["full_policy_count"] == 0,
        "V_O*V_R_used>=D exact under column injectivity; tight equality "
        "2*2=4=D; noninjective constant table violates (1<4); restricted "
        "actuator satisfies bound but has no good regulator")

    add("C04", "deterministic good-regulator model theorem, partial "
        "observation and exact-behavior corollaries",
        one_ex["partial_observation_counterexample"]["column_injective"]
        and one_ex["partial_observation_counterexample"]
        ["obs_trivial_ok"] is False
        and one_ex["partial_observation_counterexample"]
        ["obs_discrete_ok"] is True
        and one_ex["exact_behavior_corollary"]["full_policy_count"] == 1
        and one_ex["exact_behavior_corollary"]
        ["necessary_product_image_F_times_used_actions_ge_D"],
        "partial observation aliases incompatible demands; exact behavior "
        "corollary realizes F=[0,1,0,1] with V_O*V_R=2*2=4")

    add("C05", "finite time-unrolling DAG certificates (BRIEF partition "
        "network class)",
        all(one_ex[k] for k in ("ashby_tight_equality",))
        and inter["probe_action_dependent_observation"]["unrolled_dag"]
        ["all_ok"]
        and inter["memory_necessity"]["unrolled_dag"]["all_ok"]
        and inter["adaptation_unknown_regime"]["unrolled_dag_theta0"]
        ["all_ok"]
        and inter["adaptation_unknown_regime"]["unrolled_dag_theta1"]
        ["all_ok"]
        and inter["probe_action_dependent_observation"]["unrolled_dag"]
        ["acyclic"]
        and inter["memory_necessity"]["unrolled_dag"]["acyclic"],
        "probe T=2 (13 vertices/13 edges, depth 9), memory T=3 (18/18, "
        "depth 13) and adaptation T=2 (has 4 Omega words) unroll with "
        "0 local kernel/output/capacity/DAG failures")

    add("C06", "belief-state recursion equivalence",
        inter_uni["belief_dp_agrees_with_bruteforce"]
        == inter_uni["frames"] == 4096
        and equiv["agree"] == equiv["checks"] == 2224
        and inter["memory_necessity"]["belief_dp"]["win"]
        and inter["probe_action_dependent_observation"]["belief_dp_win"],
        "belief DP matches brute-force history strategies on all 4096 T=2 "
        "X=2 frames and blockwise condition on all 2224 T=1 frame checks")

    add("C07", "exhaustive small interactive frame universe",
        inter_uni["frames"] == 4096
        and inter_uni["open_loop_solvable"] == 2352
        and inter_uni["memoryless_solvable"] == 2256
        and inter_uni["full_history_solvable"] == 2352
        and inter_uni["open_mem_hist_cross_table"] ==
        {"111": 2256, "000": 1744, "101": 96}
        and inter_uni["memoryless_but_not_open"] == 0
        and inter_uni["action_dependent_solvable_with_no_state_only_h_prime"]
        == 0,
        "4096 frames: open=history=2352, memoryless=2256; cross-table "
        "{111:2256, 000:1744, 101:96}; 0 feedback-only frames in this X=2 "
        "universe; explicit X=4 probe gives strict separation")

    add("C08", "action-dependent observation / feedback probe counterexample",
        inter["probe_action_dependent_observation"]
        ["open_loop_winning_sequences"] == []
        and inter["probe_action_dependent_observation"]
        ["memoryless_winning_policies"] == [[0, 1]]
        and inter["probe_action_dependent_observation"]
        ["action_independent_constant_observation"]["belief_dp_win"]
        is False,
        "probe frame: 0 open-loop sequences, 1 memoryless observation "
        "policy, constant action-independent observation has no winning "
        "strategy; static initial partition argument invalid")

    add("C09", "memory-necessity counterexample (minimal memory = 2)",
        inter["memory_necessity"]["memoryless_winning_count"] == 0
        and inter["memory_necessity"]["full_history_winning_count"] == 16
        and inter["memory_necessity"]["m2_controller_enumeration"]
        ["winning_controllers"] == 24
        and inter["memory_necessity"]["m2_controller_enumeration"]
        ["total_controllers"] == 256
        and inter["memory_necessity"]["final_step_safe_sets"]
        ["safe_intersection"] == [],
        "0/4 memoryless policies and 0/4 m=1 controllers win; 24/256 "
        "two-state controllers win; final beliefs {3},{4} share current "
        "observation 0 with disjoint safe sets {0},{1}")

    add("C10", "unknown-regime adaptation exact family and frame",
        adapt_uni["both_individually_regulable_but_no_common_policy"] == 308
        and adapt_uni["both_individually_regulable_and_identical_obs_no_common"]
        == 100
        and inter["adaptation_unknown_regime"]
        ["common_open_loop_sequences"] == []
        and inter["adaptation_unknown_regime"]
        ["common_memoryless_policies"] == []
        and inter["adaptation_unknown_regime"]
        ["common_time_aware_trees"] == [[0, [1, 2]]]
        and inter["adaptation_unknown_regime"]["joint_m2_controller_count"]
        == 24,
        "one-shot 64-model universe: 308 ordered individually-regulable "
        "pairs lack a common policy and 100 share observations with "
        "conflict; explicit 2-model frame: 0 common open-loop/memoryless, "
        "exactly 1 time-aware tree, 24/1296 joint two-state controllers")

    add("C11", "honest limits, caps and discipline scan",
        len(results["limits_and_open"]["honest_limits"]) >= 5
        and all(d["ok"] for d in disc)
        and results["conventions"]["caps"] == S.CAPS,
        "explicit limits/open problems and caps; AST scan shows 0 float "
        "literals, 0 forbidden imports, 0 sibling imports in evidence "
        "modules")

    add("C12", "determinism and no-float output",
        results["determinism"]["rerun_equal"] is True
        and not has_float(results),
        "two independent builds agree on canonical payload hash; results "
        "contain no floating-point values")

    return checks


def compute_base():
    conventions = S.section_conventions()
    sources = S.section_sources()
    one_examples = S.one_shot_examples()
    interactive_examples = S.interactive_examples()
    one_uni = S.enumerate_one_shot()
    inter_uni = S.enumerate_interactive_universe()
    adapt_uni = S.enumerate_adaptation_family_one_shot()
    equiv = S.enumerate_one_shot_frame_equivalence()
    limits = S.section_limits()
    discipline = ast_discipline_report()

    return {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "prefix": PREFIX,
        "base_commit": BASE_COMMIT,
        "status": "proved/finite-checked",
        "startup_web_search": {
            "response_ids": sources["startup_web_search_response_ids"],
            "additional_search_response_ids":
                sources["additional_search_response_ids"],
            "fetch_response_ids": sources["fetch_response_ids"],
        },
        "sources": sources,
        "conventions": conventions,
        "one_shot_universes": one_uni,
        "one_shot_examples": one_examples,
        "interactive_examples": interactive_examples,
        "interactive_universe": inter_uni,
        "adaptation_family_universe": adapt_uni,
        "one_shot_frame_equivalence": equiv,
        "limits_and_open": limits,
        "discipline_scan": discipline,
    }


def run():
    base1 = compute_base()
    base2 = compute_base()
    rerun_equal = (C.canonical_json(base1) == C.canonical_json(base2))
    results = dict(base1)
    results["determinism"] = {"rerun_equal": bool(rerun_equal)}
    checks = _build_checks(results)
    results["checks"] = checks
    results["check_count"] = len(checks)
    results["failed_checks"] = [c["id"] for c in checks if not c["passed"]]
    final_no_det = dict(results)
    final_no_det.pop("determinism")
    payload_hash = C.sha256_ascii(C.canonical_json(final_no_det))
    results["determinism"]["payload_sha256_excluding_determinism"] = payload_hash
    # rebuild checks after determinism hash is complete (same logical values)
    checks = _build_checks(results)
    results["checks"] = checks
    results["check_count"] = len(checks)
    results["failed_checks"] = [c["id"] for c in checks if not c["passed"]]

    if has_float(results):
        raise AssertionError("results contains a floating-point value")

    data_dir = os.path.join(HERE, "data")
    os.makedirs(data_dir, exist_ok=True)
    results_path = os.path.join(data_dir, "results.json")
    payload = json.dumps(results, sort_keys=True, indent=2) + "\n"
    with open(results_path, "w", encoding="utf-8") as fh:
        fh.write(payload)
    rb = payload.encode("utf-8")

    source_hashes = {}
    for name in ("__init__.py", "core.py", "sections.py", "run_all.py",
                 "notes.md", "claims.tsv"):
        path = os.path.join(HERE, name)
        if os.path.exists(path):
            source_hashes[os.path.join("experiments", LANE, name)] = sha256_file(path)
    if os.path.exists(TEST_PATH):
        source_hashes["tests/test_round19_cybernetics.py"] = \
            sha256_file(TEST_PATH)

    claim_ids = []
    claims_path = os.path.join(HERE, "claims.tsv")
    if os.path.exists(claims_path):
        with open(claims_path, "r", encoding="utf-8") as fh:
            lines = [ln.rstrip("\n") for ln in fh if ln.strip()]
        for ln in lines[1:]:
            claim_ids.append(ln.split("\t")[0])

    manifest = {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "prefix": PREFIX,
        "base_commit": BASE_COMMIT,
        "command": "python3 -m experiments.round19_cybernetics.run_all",
        "test_command": "python3 -m pytest -q tests/test_round19_cybernetics.py",
        "results_file": "experiments/round19_cybernetics/data/results.json",
        "results_sha256": C.sha256_ascii(payload),
        "results_bytes": len(rb),
        "source_sha256": source_hashes,
        "claim_count": len(claim_ids),
        "claim_ids": claim_ids,
        "check_count": len(checks),
        "failed_checks": results["failed_checks"],
        "caps": S.CAPS,
        "theorem_index": {
            "R19CYB-01": "declared interactive/feedback extension and source "
                         "provenance",
            "R19CYB-02": "one-shot exact blockwise information/partition "
                         "condition and Helly obstruction",
            "R19CYB-03": "exact integer Ashby requisite variety under "
                         "column injectivity, tightness and failures",
            "R19CYB-04": "deterministic good-regulator/model theorem and "
                         "converse/partial-observation cases",
            "R19CYB-05": "feedback unrolling into a layered finite DAG in "
                         "the BRIEF partition-network class",
            "R19CYB-06": "exact belief-state recursion and minimal-memory "
                         "decision-condition bound",
            "R19CYB-07": "action-dependent observation and feedback probe "
                         "separation",
            "R19CYB-08": "memory-necessity exact certificate",
            "R19CYB-09": "unknown-regime adaptation/internal-model cost "
                         "family census and explicit 2-model frame",
            "R19CYB-10": "exhaustive bounded enumeration ledger",
            "R19CYB-11": "resource signatures, exact bit bounds and "
                         "certificates",
            "R19CYB-12": "honest limits, caveats and open problems",
        },
        "no_floats_no_rng_no_clock_no_sibling_import": True,
    }
    manifest_path = os.path.join(HERE, "manifest.json")
    with open(manifest_path, "w", encoding="utf-8") as fh:
        fh.write(json.dumps(manifest, sort_keys=True, indent=2) + "\n")

    passed = sum(1 for c in checks if c["passed"])
    print("lane %s: %d/%d checks passed" % (LANE, passed, len(checks)))
    for c in checks:
        print("  [%s] %s - %s" % ("ok" if c["passed"] else "FAIL",
                                  c["id"], c["name"]))
    print("results_sha256=%s bytes=%d" % (manifest["results_sha256"], len(rb)))
    return 0 if passed == len(checks) else 1


if __name__ == "__main__":
    sys.exit(run())
