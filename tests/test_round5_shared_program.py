"""Tests for Round 5 lane 2 shared-program CA benchmark.

Tests cover exact truth-table/ANF/OBDD compilation and serializations, the
integer shared-program threshold solver and boundary inequalities, the
committed manifest/hash/verification totals, held-out and exhaustive threshold
counts and witnesses, exact-minimum-order OBDD effects, runtime-unit
separation, and claims/notes structure.
"""

from __future__ import annotations

import csv
import hashlib
import json
import random
from pathlib import Path

import pytest

from experiments.context4_use import core as c4
from experiments.contextual_use import core as base
from experiments.round5_shared_program import core as sp
from experiments.round5_shared_program import run_benchmark as rb

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments/round5_shared_program"
RESULTS_PATH = LANE / "results.json"
MANIFEST_PATH = LANE / "manifest.json"
CLAIMS_PATH = LANE / "claims.tsv"
NOTES_PATH = LANE / "notes.md"

ALLOWED_STATUSES = {"proved", "independently reproduced", "numerically supported", "conjectural", "refuted"}
THRESHOLD_FIELDS = sp.THRESHOLD_LIST_FIELDS
MODE_ORDER = rb.MODE_ORDER
COMPARISON_PAIRS = sp.THRESHOLD_PAIRS


@pytest.fixture(scope="module")
def results():
    return json.loads(RESULTS_PATH.read_text())


@pytest.fixture(scope="module")
def manifest():
    return json.loads(MANIFEST_PATH.read_text())


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _decode_threshold(values):
    return dict(zip(THRESHOLD_FIELDS, values))


def _totals_from_compact(row: dict, mode_name: str, convention: str = "full"):
    m = row["modes"][mode_name]
    if convention == "full":
        return int(m["pf"]), int(m["sf"])
    return int(m["pr"]), int(m["sr"])


def _find_heldout_row(results: dict, rule: int, cfg_prefix: str, env: str) -> dict:
    for row in results["held_out"]["rows"]:
        if row["rule"] == rule and row["config_id"].startswith(cfg_prefix) and row["env"] == env:
            return row
    raise AssertionError(f"row not found: {rule} {cfg_prefix} {env}")


def _expected_threshold_from_compact(row: dict, cname: str, convention: str = "full"):
    a, b = COMPARISON_PAIRS[cname]
    m = row["modes"]
    if convention == "full":
        pa, sa = int(m[a]["pf"]), int(m[a]["sf"])
        pb, sb = int(m[b]["pf"]), int(m[b]["sf"])
    else:
        pa, sa = int(m[a]["pr"]), int(m[a]["sr"])
        pb, sb = int(m[b]["pr"]), int(m[b]["sr"])
    return sp.threshold_to_list(
        sp.compact_threshold(sp.threshold_crossing(a, pa, sa, b, pb, sb))
    )


# ---------------------------------------------------------------------------
# Manifest, hashes, determinism
# ---------------------------------------------------------------------------


def test_manifest_hashes_determinism_and_verification(results, manifest):
    assert results["benchmark"] == "round5_shared_program"
    assert results["seed"] == rb.SEED == 20250410
    assert results["held_out_rule_sample"] == rb.HELD_OUT_RULE_SAMPLE
    assert results["held_out_rule_sample"] == sorted(
        random.Random(20250410).sample(range(256), 16)
    )
    entry = manifest["files"]["results.json"]
    assert entry["bytes"] == RESULTS_PATH.stat().st_size
    assert entry["sha256"] == _sha256(RESULTS_PATH)
    assert manifest["source_files"]["core.py"] == _sha256(LANE / "core.py")
    assert manifest["source_files"]["run_benchmark.py"] == _sha256(LANE / "run_benchmark.py")
    for artifact in ("notes.md", "claims.tsv"):
        if artifact in manifest.get("lane_artifacts", {}):
            assert manifest["lane_artifacts"][artifact] == _sha256(LANE / artifact)
    assert manifest["command"] == "python3 -m experiments.round5_shared_program.run_benchmark"
    assert manifest["parameters"]["held_out_rule_sample"] == rb.HELD_OUT_RULE_SAMPLE
    assert results["held_out"]["row_count"] == len(results["held_out"]["rows"]) == 272
    assert results["exhaustive"]["row_count"] == len(results["exhaustive"]["rows"]) == 1024
    # Every row has the declared 14 modes.
    for row in results["held_out"]["rows"]:
        assert set(row["modes"].keys()) == set(MODE_ORDER)
    for row in results["exhaustive"]["rows"]:
        assert len(row["pf"]) == len(MODE_ORDER)
        assert len(row["sf"]) == len(MODE_ORDER)

    v = results["verification_global"]
    assert v["analysis_cache"]["errors"] == 0
    assert v["analysis_cache"]["response_mismatches"] == 0
    assert v["analysis_cache"]["quotients_built"] == 956
    assert v["analysis_cache"]["response_baselines_built"] == 956
    assert v["analysis_cache"]["minimality_pairs_checked"] == 7391
    assert v["analysis_cache"]["minimality_pairs_distinguished"] == 7391
    assert v["analysis_cache"]["coupled_checks"] == 13120
    assert v["analysis_cache"]["robust_checks"] == 470
    assert v["all_rows"]["total_errors"] == 0
    assert v["all_rows"]["total_checks"] == 2642076
    output_bit_checks = sum(
        v["all_rows"][k] for k in (
            "ctx_anf_checked", "ctx_obdd_checked", "ctx_context_anf_checked",
            "free_anf_checked", "free_obdd_checked", "flat_anf_checked",
            "flat_obdd_checked", "encoder_checks", "local_rule_checks",
        )
    )
    cell_checks = sum(
        v["all_rows"][k] for k in (
            "ctx_cell_checks", "free_cell_checks", "flat_cell_checks",
        )
    )
    assert output_bit_checks == 2421352
    assert cell_checks == 220724
    assert output_bit_checks + cell_checks == v["all_rows"]["total_checks"]
    assert v["held_out"]["total_errors"] == 0
    assert v["exhaustive"]["total_errors"] == 0
    assert (
        v["held_out"]["total_checks"] + v["exhaustive"]["total_checks"]
        == v["all_rows"]["total_checks"]
        == 2642076
    )
    assert results["held_out"]["summary"]["response_baseline_matches"] == 272
    assert results["held_out"]["summary"]["free_response_baseline_matches"] == 272
    assert results["exhaustive"]["summary"]["response_baseline_matches"] == 1024
    assert results["exhaustive"]["summary"]["free_response_baseline_matches"] == 1024
    assert results["held_out"]["summary"]["verification_totals"] == v["held_out"]
    assert results["exhaustive"]["summary"]["verification_totals"] == v["exhaustive"]


# ---------------------------------------------------------------------------
# Exact integer threshold solver
# ---------------------------------------------------------------------------


def test_threshold_solver_exact_boundaries_and_randomized():
    # Hand-checked cases: (pa,sa,pb,sb,kind,n_star,max_n,tie)
    cases = [
        (10, 1, 0, 5, "a_wins_from_n", 3, None, None),
        (100, 1, 0, 5, "a_wins_from_n", 26, None, 25),
        (8, 2, 100, 2, "a_always_wins", 1, None, None),
        (0, 0, 1, 0, "a_always_wins", 1, None, None),
        (5, 1, 5, 1, "always_tie", None, None, None),
        (5, 2, 5, 1, "b_always_wins", None, 0, None),
        (0, 2, 0, 1, "b_always_wins", None, 0, None),
        (0, 2, 20, 1, "a_wins_through_n", 1, 19, 20),
        (0, 2, 19, 1, "a_wins_through_n", 1, 18, 19),
        (0, 2, 3, 1, "a_wins_through_n", 1, 2, 3),
        (0, 2, 1, 1, "b_wins_except_tie", None, 0, 1),
        (2, 2, 2, 1, "b_always_wins", None, 0, None),
    ]
    for pa, sa, pb, sb, kind, n_star, max_n, tie in cases:
        res = sp.threshold_crossing("a", pa, sa, "b", pb, sb)
        assert res["kind"] == kind
        assert res["n_star_strict_a_win"] == n_star
        assert res["max_n_strict_a_win"] == max_n
        assert res["tie_at_n"] == tie
        assert res["a_always_wins"] == (kind == "a_always_wins")
        assert res["always_tie"] == (kind == "always_tie")
        assert res["b_always_wins"] == (kind == "b_always_wins")

    # Arbitrary abstract copy counts use exact Python integers.
    huge = sp.threshold_crossing("a", 10**18, 1, "b", 0, 2)
    assert huge["kind"] == "a_wins_from_n"
    assert huge["n_star_strict_a_win"] == 10**18 + 1
    assert huge["tie_at_n"] == 10**18

    rng = random.Random(20250502)
    ns = list(range(1, 600)) + [1000, 10_000]
    for _ in range(300):
        pa = rng.randint(0, 100)
        pb = rng.randint(0, 100)
        sa = rng.randint(0, 8)
        sb = rng.randint(0, 8)
        res = sp.threshold_crossing("a", pa, sa, "b", pb, sb)
        strict = [n for n in ns if pa + n * sa < pb + n * sb]
        ties = [n for n in ns if pa + n * sa == pb + n * sb]
        kind = res["kind"]
        if kind == "a_always_wins":
            assert len(strict) == len(ns) and not ties
        elif kind == "always_tie":
            assert len(ties) == len(ns) and not strict
        elif kind == "b_always_wins":
            assert not strict and not ties
        elif kind == "a_wins_from_n":
            n_star = res["n_star_strict_a_win"]
            assert strict == [n for n in ns if n >= n_star]
            assert n_star == 1 or n_star - 1 not in strict
        elif kind == "a_wins_through_n":
            max_n = res["max_n_strict_a_win"]
            assert strict == [n for n in ns if n <= max_n]
            assert max_n in strict
        elif kind == "b_wins_except_tie":
            assert not strict
            assert ties and res["tie_at_n"] in ties
        else:
            raise AssertionError(kind)
        if res["tie_at_n"] is not None:
            n = res["tie_at_n"]
            assert pa + n * sa == pb + n * sb
            assert ties and n == ties[0]


# ---------------------------------------------------------------------------
# Exact ANF / OBDD compilation and serializations
# ---------------------------------------------------------------------------


def test_anf_obdd_truth_table_exactness_and_serialization():
    rng = random.Random(20250503)
    for nvars in range(0, 7):
        for _ in range(8):
            funcs = [rng.getrandbits(1 << nvars) for _ in range(4)]
            anf = sp.synth_anf_circuit(funcs, nvars)
            av = sp.verify_anf_circuit(anf)
            assert av["ok"] and av["errors"] == 0
            idx_width = max(1, base.ceil_log2(anf["node_count"]))
            assert anf["index_width"] == idx_width
            assert anf["node_count"] == nvars + 2 + anf["gate_count"]
            assert anf["netlist_bits"] == anf["gate_count"] * (2 + 2 * idx_width) + 4 * idx_width
            # Explicit ANF term evaluation agrees on every assignment.
            terms = [sp.anf_terms(tt, nvars) for tt in funcs]
            for assignment in range(1 << nvars):
                for j, tt in enumerate(funcs):
                    value = 0
                    for mask in terms[j]:
                        monomial = 1
                        for v in range(nvars):
                            if (mask >> v) & 1:
                                monomial &= (assignment >> v) & 1
                        value ^= monomial
                    assert value == ((tt >> assignment) & 1)

            for order in (list(range(nvars)), list(reversed(range(nvars)))):
                obdd = sp.synth_obdd_program(funcs, nvars, order)
                ov = sp.verify_obdd(obdd)
                assert ov["ok"] and ov["errors"] == 0
                assert all(low != high for _, low, high in obdd["nodes"])
                assert len(set(obdd["nodes"])) == len(obdd["nodes"])
                lvl_w = max(1, base.ceil_log2(nvars)) if nvars > 0 else 1
                child_w = max(1, base.ceil_log2(obdd["node_count"] + 2))
                assert obdd["level_bits"] == lvl_w
                assert obdd["child_bits"] == child_w
                assert obdd["netlist_bits"] == (
                    obdd["node_count"] * (lvl_w + 2 * child_w) + 4 * child_w
                )
                assert ov["max_node_visits"] <= 4 * nvars

    # Exact minimum order never exceeds declared candidate order best.
    funcs = [0b10110100101101001011010010110100, 0b01101001100101101001011010010110]
    for nvars in (2, 3, 4):
        f = [rng.getrandbits(1 << nvars) for _ in range(3)]
        exact = sp.compile_obdd_best(f, nvars, nvars, 0, exact_min_order=True)
        cand = sp.compile_obdd_best(f, nvars, nvars, 0, exact_min_order=False)
        assert exact["order_search"] == "exhaustive_all_permutations"
        assert cand["order_search"] == "declared_candidate_orders"
        assert exact["netlist_bits"] <= cand["netlist_bits"]
        assert exact["candidate_best_netlist_bits"] == cand["netlist_bits"]
        assert sp.verify_obdd(exact)["ok"]


def test_local_rule_compilation_all_256_rules():
    for rule in range(256):
        info = sp.compile_local_rule(rule)
        assert info["anf_verify"]["ok"] and info["obdd_verify"]["ok"]
        assert info["anf_gate_count"] >= 0
        assert info["anf_netlist_bits"] >= 0
        assert info["obdd_node_count"] >= 0
    assert sp.compile_local_rule(0)["anf_gate_count"] == 0
    assert sp.compile_local_rule(0)["obdd_node_count"] == 0
    assert sp.compile_local_rule(255)["anf_gate_count"] == 0


# ---------------------------------------------------------------------------
# Exact machine/mode recomputation for representative rows
# ---------------------------------------------------------------------------


def test_sample_row_recomputation_and_task_machine_equality(results):
    rule, w, h, N, final = 20, 4, 3, 6, True
    env = base.fixed_boundary_environment(0, h)
    free_env = base.free_environment(h)
    q_ctx = base.build_quotient(rule, w, h, env["B"], [0], final)
    q_free = base.build_quotient(rule, w, h, free_env["B"], [0], final)
    resp = c4.response_function_analysis(rule, w, h, env["B"], [0], final)
    cmp = c4.compare_response_to_quotient(resp, q_ctx)
    assert cmp["matches"]
    assert q_ctx["class_counts"] == [1, 1, 1, 1]
    assert q_free["class_counts"] == [1, 2, 4, 6]
    built = sp.build_modes(q_ctx, env, q_free, rule, exact_min_obdd=False)
    assert built["verification"]["total_errors"] == 0
    assert built["verification"]["total_checks"] == 2001
    row = _find_heldout_row(results, rule, "c04_w4h3N6", "fixed0")
    # Exact mode values match the committed row.
    for name in MODE_ORDER:
        assert row["modes"][name]["pf"] == built["modes"][name]["program_bits_full"]
        assert row["modes"][name]["sf"] == built["modes"][name]["state_bits_full"]
        assert row["modes"][name]["pr"] == built["modes"][name]["program_bits_runtime"]
        assert row["modes"][name]["sr"] == built["modes"][name]["state_bits_runtime"]
    assert row["ctx_class_counts"] == [1, 1, 1, 1]
    assert row["free_class_counts"] == [1, 2, 4, 6]
    # Threshold boundaries directly evaluated.
    shared = row["modes"]["task_machine_shared_tables"]
    otf = row["modes"]["full_state_on_the_fly"]
    assert (shared["pf"], shared["sf"], otf["pf"], otf["sf"]) == (12, 0, 8, 4)
    assert sp.total_bits(row["modes"]["task_machine_shared_tables"], 1, "full") == 12
    assert sp.total_bits(row["modes"]["full_state_on_the_fly"], 1, "full") == 12
    assert sp.total_bits(row["modes"]["task_machine_shared_tables"], 2, "full") == 12
    assert sp.total_bits(row["modes"]["full_state_on_the_fly"], 2, "full") == 16
    t = _decode_threshold(row["thresholds_full"]["task_shared_tables_vs_full_otf"])
    assert t["kind"] == "a_wins_from_n" and t["n_star"] == 2 and t["tie_n"] == 1
    # Flat machine matches quotient valid cells and state width.
    flat = sp.flat_machine_data(q_ctx)
    assert flat["state_bits"] == base.ceil_log2(sum(q_ctx["class_counts"])) == 2
    flat_anf = sp.synth_anf_circuit(flat["functions"], flat["nvars"])
    assert sp.verify_anf_circuit(flat_anf)["ok"]
    for t_layer in range(h):
        for cid in range(q_ctx["class_counts"][t_layer]):
            for b in q_ctx["alphabet"][t_layer]:
                nxt = q_ctx["transition_next"][t_layer][cid][b]
                flat_id = flat["offsets"][t_layer] + cid
                flat_nxt = flat["offsets"][t_layer + 1] + nxt
                code = flat["boundary_values"].index(b)
                assignment = flat_id | (code << flat["state_bits"])
                expected = tuple(((flat_nxt >> j) & 1) for j in range(flat["state_bits"])) + (
                    (q_ctx["output_code"][t_layer][cid] >> 1) & 1,
                    q_ctx["output_code"][t_layer][cid] & 1,
                )
                assert sp.eval_anf_circuit(flat_anf, assignment) == expected


def test_mode_program_and_state_accounting_from_components(results):
    """Recompute every held-out mode's program/state bits from stored components."""
    for row in results["held_out"]["rows"]:
        c = row["components"]
        modes = row["modes"]
        env = int(modes["task_machine_shared_tables"]["es"])
        w = int(row["w"])
        p_ctx = int(row["ctx_persistent_bits"])
        p_free = int(row["free_persistent_bits"])
        iface = int(c["ctx_interface_bits"])
        term = int(c["ctx_terminal_output_table_bits"])
        all_enc = int(c["ctx_all_layer_encoder_table_bits"])
        init_enc = int(c["ctx_init_encoder_table_bits"])
        trans = int(c["ctx_transition_table_bits"])
        ftrans = int(c["free_transition_table_bits"])
        fterm = int(c["free_terminal_output_table_bits"])
        fall = int(c["free_all_layer_encoder_table_bits"])
        finit = int(c["free_init_encoder_table_bits"])
        anf = int(c["ctx_anf_transition_bits"])
        obdd = int(c["ctx_obdd_transition_bits"])
        c_anf = int(c["ctx_context_anf_transition_bits"])
        cb = int(c["ctx_context_codebook_bits"])
        ftab = int(c["flat_table_bits"])
        fcode = int(c["flat_codebook_bits"])
        fterm_tab = int(c["flat_terminal_table_bits"])
        fall_tab = int(c["flat_all_layer_encoder_table_bits"])
        finit_tab = int(c["flat_init_encoder_table_bits"])
        fanf = int(c["flat_anf_bits"])
        fobdd = int(c["flat_obdd_bits"])
        flat_bits = int(modes["flat_state_shared_tables"]["bb"])

        def check(name, pf, pr, sf, sr):
            m = modes[name]
            assert m["pf"] == pf, (row["rule"], row["config_id"], row["env"], name, "pf", m["pf"], pf)
            assert m["pr"] == pr, (row["rule"], row["config_id"], row["env"], name, "pr", m["pr"], pr)
            assert m["sf"] == sf, (row["rule"], row["config_id"], row["env"], name, "sf", m["sf"], sf)
            assert m["sr"] == sr, (row["rule"], row["config_id"], row["env"], name, "sr", m["sr"], sr)

        check("full_state_on_the_fly", c["full_otf_rule_parameter_bits"],
              c["full_otf_rule_parameter_bits"], w + env, w + env)
        check("full_state_shared_table", c["full_state_table_bits"],
              c["full_state_table_bits"], w + env, w + env)
        check("task_machine_per_instance_tables", 0, 0,
              env + p_ctx + trans + term + all_enc + iface,
              env + p_ctx + trans + term + init_enc + iface)
        check("uncontextual_per_instance_tables", 0, 0,
              env + p_free + ftrans + fterm + fall,
              env + p_free + ftrans + fterm + finit)
        check("task_machine_shared_tables", trans + term + all_enc + iface,
              trans + term + init_enc + iface, p_ctx + env, p_ctx + env)
        check("uncontextual_shared_tables", ftrans + fterm + fall,
              ftrans + fterm + finit, p_free + env, p_free + env)
        check("task_machine_anf_circuit", anf + term + all_enc + iface,
              anf + term + init_enc + iface, p_ctx + env, p_ctx + env)
        check("uncontextual_anf_circuit", c["free_anf_transition_bits"] + fterm + fall,
              c["free_anf_transition_bits"] + fterm + finit, p_free + env, p_free + env)
        check("task_machine_obdd", obdd + term + all_enc + iface,
              obdd + term + init_enc + iface, p_ctx + env, p_ctx + env)
        check("uncontextual_obdd", c["free_obdd_transition_bits"] + fterm + fall,
              c["free_obdd_transition_bits"] + fterm + finit, p_free + env, p_free + env)
        check("context_parameterized_anf_circuit", c_anf + cb + term + all_enc + iface,
              c_anf + cb + term + init_enc + iface, p_ctx + env, p_ctx + env)
        check("flat_state_shared_tables", ftab + fcode + fterm_tab + fall_tab + iface,
              ftab + fcode + fterm_tab + finit_tab + iface, flat_bits + env, flat_bits + env)
        check("flat_state_anf_circuit", fanf + fcode + fterm_tab + fall_tab + iface,
              fanf + fcode + fterm_tab + finit_tab + iface, flat_bits + env, flat_bits + env)
        check("flat_state_obdd", fobdd + fcode + fterm_tab + fall_tab + iface,
              fobdd + fcode + fterm_tab + finit_tab + iface, flat_bits + env, flat_bits + env)
        # Gate/node/table counts and separate runtime fields.
        assert modes["task_machine_anf_circuit"]["g"] == c["ctx_anf_transition_gates"]
        assert modes["context_parameterized_anf_circuit"]["g"] == c["ctx_context_anf_gates"]
        assert modes["task_machine_obdd"]["nd"] == c["ctx_obdd_transition_nodes"]
        assert modes["task_machine_shared_tables"]["tb"] == c["ctx_transition_entries"]
        assert modes["full_state_on_the_fly"]["g"] is None
        assert modes["task_machine_shared_tables"]["g"] is None
        assert modes["task_machine_shared_tables"]["rc"] == 0
        assert modes["full_state_on_the_fly"]["rc"] == w

    # Component totals agree with per-row components and documented exact sums.
    ho = results["held_out"]
    ct = ho["summary"]["component_totals"]
    for field in rb.COMPONENT_FIELDS:
        vals = [int(r["components"][field]) for r in ho["rows"]]
        assert ct[field]["sum"] == sum(vals)
        assert ct[field]["min"] == min(vals)
        assert ct[field]["max"] == max(vals)
    assert ct["ctx_interface_bits"]["sum"] == 6784
    assert ct["ctx_all_layer_encoder_table_bits"]["sum"] == 7114
    assert ct["ctx_init_encoder_table_bits"]["sum"] == 1984
    assert ct["ctx_terminal_output_table_bits"]["sum"] == 2352
    assert ct["ctx_preprocessing_cell_evals"]["sum"] == 31728
    assert ct["env_preprocessing_cell_evals"]["sum"] == 8776
    assert ct["ctx_compiled_encoder_anf_all_bits"]["sum"] == 44891
    assert ct["ctx_compiled_encoder_obdd_all_bits"]["sum"] == 22708
    ex_ct = results["exhaustive"]["summary"]["component_totals"]
    assert ex_ct["ctx_interface_bits"]["sum"] == 27136
    assert ex_ct["ctx_all_layer_encoder_table_bits"]["sum"] == 9416
    assert ex_ct["ctx_init_encoder_table_bits"]["sum"] == 0
    assert ex_ct["ctx_preprocessing_cell_evals"]["sum"] == 31532
    assert ex_ct["env_preprocessing_cell_evals"]["sum"] == 36352


def test_all_committed_thresholds_match_compact_mode_values(results):
    # Held-out full + runtime thresholds independently re-derived from compact modes.
    for row in results["held_out"]["rows"]:
        for cname in rb.KEY_COMPARISONS:
            stored = row["thresholds_full"][cname]
            assert stored[0] in {
                "a_always_wins", "a_wins_from_n", "a_wins_through_n",
                "b_always_wins", "b_wins_except_tie", "always_tie",
            }
            assert stored == _expected_threshold_from_compact(row, cname, "full"), (
                row["rule"], row["config_id"], row["env"], cname, stored
            )
        for cname in rb.RUNTIME_KEY_COMPARISONS:
            stored = row["thresholds_runtime"][cname]
            assert stored == _expected_threshold_from_compact(row, cname, "runtime"), (
                row["rule"], row["config_id"], row["env"], cname, stored
            )
        # Boundary check at n_star-1/n_star/n_star+1 for >= n thresholds.
        for cname, vals in row["thresholds_full"].items():
            t = _decode_threshold(vals)
            a, b = COMPARISON_PAIRS[cname]
            ma, mb = row["modes"][a], row["modes"][b]
            if t["kind"] == "a_wins_from_n":
                n = t["n_star"]
                assert n >= 2
                assert sp.total_bits(ma, n - 1, "full") >= sp.total_bits(mb, n - 1, "full")
                assert sp.total_bits(ma, n, "full") < sp.total_bits(mb, n, "full")
                if t["tie_n"] is not None:
                    assert t["tie_n"] == n - 1
                    assert sp.total_bits(ma, n - 1, "full") == sp.total_bits(mb, n - 1, "full")
            elif t["kind"] == "a_wins_through_n":
                mx = t["max_n"]
                assert sp.total_bits(ma, 1, "full") < sp.total_bits(mb, 1, "full")
                assert sp.total_bits(ma, mx, "full") < sp.total_bits(mb, mx, "full")
                assert sp.total_bits(ma, mx + 1, "full") >= sp.total_bits(mb, mx + 1, "full")
                if t["tie_n"] is not None:
                    assert t["tie_n"] == mx + 1
                    assert sp.total_bits(ma, mx + 1, "full") == sp.total_bits(mb, mx + 1, "full")

    # Exhaustive compact rows: stored threshold lists match arrays.
    for row in results["exhaustive"]["rows"]:
        for cname, stored in row["thresholds_full"].items():
            a, b = COMPARISON_PAIRS[cname]
            ia, ib = MODE_ORDER.index(a), MODE_ORDER.index(b)
            res = sp.threshold_crossing(
                a, row["pf"][ia], row["sf"][ia], b, row["pf"][ib], row["sf"][ib]
            )
            assert stored == sp.threshold_to_list(sp.compact_threshold(res))


# ---------------------------------------------------------------------------
# Exact summary counts, conditions, negative results
# ---------------------------------------------------------------------------


def test_exact_heldout_and_exhaustive_summary_counts(results):
    ho = results["held_out"]["summary"]
    ex = results["exhaustive"]["summary"]
    assert ho["condition_breakdowns"]["counts"] == {
        "ctx_persistent_bits_lt_w": 166,
        "ctx_persistent_bits_eq_w": 106,
        "ctx_persistent_bits_gt_w": 0,
        "ctx_persistent_bits_lt_free": 119,
        "ctx_persistent_bits_eq_free": 153,
        "ctx_persistent_bits_gt_free": 0,
        "flat_state_bits_gt_w": 117,
        "flat_state_bits_eq_w": 69,
        "flat_state_bits_lt_w": 86,
        "flat_state_bits_gt_ctx": 270,
        "flat_state_bits_eq_ctx": 2,
        "env_restricted": 132,
        "env_full_alphabet": 140,
    }
    assert ex["condition_breakdowns"]["counts"] == {
        "ctx_persistent_bits_lt_w": 544,
        "ctx_persistent_bits_eq_w": 480,
        "ctx_persistent_bits_gt_w": 0,
        "ctx_persistent_bits_lt_free": 364,
        "ctx_persistent_bits_eq_free": 660,
        "ctx_persistent_bits_gt_free": 0,
        "flat_state_bits_gt_w": 624,
        "flat_state_bits_eq_w": 400,
        "flat_state_bits_lt_w": 0,
        "flat_state_bits_gt_ctx": 1024,
        "flat_state_bits_eq_ctx": 0,
        "env_restricted": 538,
        "env_full_alphabet": 486,
    }

    expected_ho = {
        "task_shared_tables_vs_full_otf": {"a_always_wins": 16, "a_wins_from_n": 150, "b_always_wins": 106},
        "task_per_instance_tables_vs_full_otf": {"a_wins_through_n": 16, "b_always_wins": 208, "b_wins_except_tie": 48},
        "task_shared_tables_vs_task_per_instance_tables": {"a_wins_from_n": 272},
        "task_shared_tables_vs_uncontextual_shared_tables": {"a_always_wins": 110, "a_wins_from_n": 13, "always_tie": 80, "b_always_wins": 69},
        "task_anf_vs_task_shared_tables": {"a_always_wins": 2, "b_always_wins": 270},
        "task_obdd_vs_task_anf": {"a_always_wins": 268, "b_always_wins": 4},
        "task_obdd_vs_task_shared_tables": {"a_always_wins": 6, "always_tie": 36, "b_always_wins": 230},
        "context_parameterized_anf_vs_task_anf": {"a_always_wins": 96, "always_tie": 36, "b_always_wins": 140},
        "context_parameterized_anf_vs_task_shared_tables": {"b_always_wins": 272},
        "flat_tables_vs_task_shared_tables": {"b_always_wins": 272},
        "flat_obdd_vs_task_obdd": {"b_always_wins": 272},
        "flat_tables_vs_full_otf": {"a_wins_from_n": 86, "b_always_wins": 186},
        "flat_anf_vs_task_anf": {"a_wins_through_n": 18, "b_always_wins": 254},
        "full_shared_table_vs_full_otf": {"a_always_wins": 87, "always_tie": 22, "b_always_wins": 163},
    }
    for cname, kinds in expected_ho.items():
        assert ho["thresholds_full"][cname]["kind_counts"] == kinds, cname

    expected_ex = {
        "task_shared_tables_vs_full_otf": {"a_always_wins": 40, "a_wins_from_n": 504, "b_always_wins": 480},
        "task_per_instance_tables_vs_full_otf": {"a_wins_through_n": 40, "b_always_wins": 728, "b_wins_except_tie": 256},
        "task_shared_tables_vs_task_per_instance_tables": {"a_wins_from_n": 1024},
        "task_shared_tables_vs_uncontextual_shared_tables": {"a_always_wins": 388, "a_wins_from_n": 32, "always_tie": 256, "b_always_wins": 348},
        "task_anf_vs_task_shared_tables": {"b_always_wins": 1024},
        "task_obdd_vs_task_anf": {"a_always_wins": 1024},
        "task_obdd_vs_task_shared_tables": {"always_tie": 237, "b_always_wins": 787},
        "context_parameterized_anf_vs_task_anf": {"a_always_wins": 358, "always_tie": 128, "b_always_wins": 538},
        "flat_tables_vs_task_shared_tables": {"b_always_wins": 1024},
        "flat_obdd_vs_task_obdd": {"b_always_wins": 1024},
        "flat_tables_vs_full_otf": {"b_always_wins": 1024},
        "flat_anf_vs_task_anf": {"a_wins_through_n": 96, "b_always_wins": 928},
        "full_shared_table_vs_full_otf": {"a_always_wins": 468, "always_tie": 64, "b_always_wins": 492},
    }
    for cname, kinds in expected_ex.items():
        assert ex["thresholds_full"][cname]["kind_counts"] == kinds, cname

    # Exact finite n* ranges from distributions.
    def nstar_range(summary, cname):
        dist = summary["thresholds_full"][cname]["n_star_distribution"]
        vals = [int(k) for k in dist]
        return min(vals), max(vals)

    assert nstar_range(ho, "task_shared_tables_vs_full_otf") == (1, 209)
    assert nstar_range(ex, "task_shared_tables_vs_full_otf") == (1, 81)
    assert nstar_range(ho, "flat_tables_vs_full_otf") == (11, 192)
    assert ho["thresholds_full"]["task_shared_tables_vs_task_per_instance_tables"]["n_star_distribution"] == {"2": 272}
    assert ex["thresholds_full"]["task_shared_tables_vs_task_per_instance_tables"]["n_star_distribution"] == {"2": 1024}
    assert ho["thresholds_full"]["task_per_instance_tables_vs_full_otf"]["max_n_distribution"] == {"1": 16}
    assert ex["thresholds_full"]["task_per_instance_tables_vs_full_otf"]["max_n_distribution"] == {"1": 40}
    assert ho["thresholds_full"]["flat_anf_vs_task_anf"]["max_n_distribution"] == {"12": 9, "20": 9}
    assert ex["thresholds_full"]["flat_anf_vs_task_anf"]["max_n_distribution"] == {"12": 64, "20": 32}

    # Condition breakdown exact splits for key threshold questions.
    ho_shared = ho["condition_breakdowns"]["task_shared_tables_vs_full_otf"]
    assert ho_shared["ctx_persistent_bits_lt_w"]["task_shared_tables_vs_full_otf"]["kind_counts"] == {
        "a_always_wins": 16, "a_wins_from_n": 150
    }
    assert ho_shared["ctx_persistent_bits_eq_w"]["task_shared_tables_vs_full_otf"]["kind_counts"] == {
        "b_always_wins": 106
    }
    ex_shared = ex["condition_breakdowns"]["task_shared_tables_vs_full_otf"]
    assert ex_shared["ctx_persistent_bits_lt_w"]["task_shared_tables_vs_full_otf"]["kind_counts"] == {
        "a_always_wins": 40, "a_wins_from_n": 504
    }
    assert ex_shared["ctx_persistent_bits_eq_w"]["task_shared_tables_vs_full_otf"]["kind_counts"] == {
        "b_always_wins": 480
    }

    # Runtime convention shift preserved conditions; representative exact counts.
    assert ho["thresholds_runtime"]["task_shared_tables_vs_full_otf"]["kind_counts"] == {
        "a_always_wins": 16, "a_wins_from_n": 150, "b_always_wins": 106
    }
    assert ho["thresholds_runtime"]["task_shared_tables_vs_uncontextual_shared_tables"]["kind_counts"] == {
        "a_always_wins": 104, "a_wins_from_n": 19, "always_tie": 80, "b_always_wins": 69
    }
    assert ex["thresholds_runtime"]["task_shared_tables_vs_uncontextual_shared_tables"]["kind_counts"] == {
        "a_always_wins": 346, "a_wins_from_n": 74, "always_tie": 256, "b_always_wins": 348
    }

    # Context codebook effect exactly as reported.
    assert ho["context_codebook_effect"] == {
        "with_codebook_kind_counts": {"a_always_wins": 96, "always_tie": 36, "b_always_wins": 140},
        "transition_only_no_codebook_kind_counts": {"a_always_wins": 132, "always_tie": 140},
        "restricted_with_codebook": {"a_always_wins": 96, "always_tie": 36},
        "restricted_no_codebook": {"a_always_wins": 132},
        "full_alphabet_with_codebook": {"b_always_wins": 140},
        "full_alphabet_no_codebook": {"always_tie": 140},
    }
    assert ex["context_codebook_effect"] == {
        "with_codebook_kind_counts": {"a_always_wins": 358, "always_tie": 128, "b_always_wins": 538},
        "transition_only_no_codebook_kind_counts": {"a_always_wins": 521, "always_tie": 498, "b_always_wins": 5},
        "restricted_with_codebook": {"a_always_wins": 358, "always_tie": 128, "b_always_wins": 52},
        "restricted_no_codebook": {"a_always_wins": 521, "always_tie": 12, "b_always_wins": 5},
        "full_alphabet_with_codebook": {"b_always_wins": 486},
        "full_alphabet_no_codebook": {"always_tie": 486},
    }

    # Exact-min OBDD search summary.
    assert ho["exact_min_obdd_effect"] == {
        "rows_with_exact_min_search": 128,
        "exact_strictly_smaller_rows": 21,
        "exact_equal_rows": 107,
        "exact_strictly_larger_rows": 0,
        "gain_bits_min": 10,
        "gain_bits_max": 61,
        "gain_bits_sum": 508,
        "gain_bits_distribution": {"10": 5, "11": 2, "20": 2, "22": 4, "24": 2, "33": 2, "36": 2, "61": 2},
    }
    assert ex["exact_min_obdd_effect"]["rows_with_exact_min_search"] == 0


def test_exact_min_obdd_recomputation_and_row_order_search(results):
    exact_rows = [r for r in results["held_out"]["rows"] if r["exact_min_obdd_used"]]
    assert len(exact_rows) == 128
    for row in results["held_out"]["rows"]:
        assert row["obdd_transition_bits"] <= row["obdd_candidate_best_transition_bits"]
        if row["exact_min_obdd_used"]:
            assert row["obdd_order_search"] == ["exhaustive_all_permutations"]
        else:
            assert row["obdd_order_search"] == ["declared_candidate_orders"]
    # Recompute one exact-min search row and check gain is small and exact.
    rule, w, h, N, final = 77, 3, 3, 5, True
    env = base.ring_environment([rule] * w + [0] * (N - w), list(range(w)), h, init_q_states=None)
    free_env = base.free_environment(h)
    q_ctx = base.build_quotient(rule, w, h, env["B"], [0], final)
    q_free = base.build_quotient(rule, w, h, free_env["B"], [0], final)
    built_exact = sp.build_modes(q_ctx, env, q_free, rule, exact_min_obdd=True)
    built_cand = sp.build_modes(q_ctx, env, q_free, rule, exact_min_obdd=False)
    ex_bits = built_exact["components"]["compiled"]["ctx_obdd_transition_bits"]
    cand_bits = built_exact["components"]["compiled"]["ctx_obdd_candidate_best_transition_bits"]
    cand_actual = built_cand["components"]["compiled"]["ctx_obdd_transition_bits"]
    assert cand_bits == cand_actual
    assert ex_bits <= cand_bits
    assert built_exact["components"]["compiled"]["ctx_obdd_order_search"] == ["exhaustive_all_permutations"]
    row = _find_heldout_row(results, rule, "c03_w3h3N5", "ring_ext0")
    assert row["obdd_transition_bits"] == ex_bits
    assert row["obdd_candidate_best_transition_bits"] == cand_bits


# ---------------------------------------------------------------------------
# Witnesses and threshold boundary facts
# ---------------------------------------------------------------------------


def test_witness_rows_and_specific_threshold_examples(results):
    witnesses = results["held_out"]["witnesses"]
    expected_non_null = [
        "shared_tables_wins_from_n_example",
        "shared_tables_never_beats_full_otf_p_eq_w",
        "task_shared_tables_vs_uncontextual_always_wins",
        "task_shared_tables_vs_uncontextual_loses",
        "anf_smaller_than_shared_tables",
        "obdd_smaller_than_anf",
        "obdd_smaller_than_shared_tables",
        "context_parameterized_smaller_than_generic_anf",
        "context_parameterized_loses_full_alphabet",
        "flat_anf_wins_through_n",
        "flat_state_loses_to_layer_encoding",
        "per_instance_tables_tie_at_one_then_lose",
    ]
    for key in expected_non_null:
        assert witnesses[key] is not None, key
        w = witnesses[key]
        assert w["thresholds_full"]
        # Witness row is a compact row with all 14 modes and full threshold list.
        assert set(w["modes"].keys()) == set(MODE_ORDER)
        assert set(w["thresholds_full"]) == set(rb.KEY_COMPARISONS)

    w = witnesses["shared_tables_never_beats_full_otf_p_eq_w"]
    assert w["ctx_persistent_bits"] == w["w"]
    t = _decode_threshold(w["thresholds_full"]["task_shared_tables_vs_full_otf"])
    assert t["kind"] in ("b_always_wins", "b_wins_except_tie")
    assert t["ds"] == 0 and t["dp"] > 0
    w = witnesses["task_shared_tables_vs_uncontextual_loses"]
    t = _decode_threshold(w["thresholds_full"]["task_shared_tables_vs_uncontextual_shared_tables"])
    assert t["kind"] in ("b_always_wins", "b_wins_except_tie")
    w = witnesses["anf_smaller_than_shared_tables"]
    assert _decode_threshold(w["thresholds_full"]["task_anf_vs_task_shared_tables"])["kind"] == "a_always_wins"
    w = witnesses["flat_anf_wins_through_n"]
    t = _decode_threshold(w["thresholds_full"]["flat_anf_vs_task_anf"])
    assert t["kind"] == "a_wins_through_n"
    assert t["max_n"] in (12, 20) and t["ds"] > 0 and t["dp"] < 0
    w = witnesses["per_instance_tables_tie_at_one_then_lose"]
    t = _decode_threshold(w["thresholds_full"]["task_shared_tables_vs_task_per_instance_tables"])
    assert t["kind"] == "a_wins_from_n" and t["n_star"] == 2 and t["tie_n"] == 1

    # Specific examples documented in notes.
    r20 = _find_heldout_row(results, 20, "c04_w4h3N6", "fixed0")
    assert _decode_threshold(r20["thresholds_full"]["task_shared_tables_vs_full_otf"])["n_star"] == 2
    assert _decode_threshold(r20["thresholds_full"]["task_shared_tables_vs_full_otf"])["tie_n"] == 1
    r20_re = _find_heldout_row(results, 20, "c04_w4h3N6", "ring_ext0")
    t = _decode_threshold(r20_re["thresholds_full"]["task_shared_tables_vs_full_otf"])
    assert t["kind"] == "a_wins_from_n" and t["n_star"] == 26 and t["tie_n"] is None
    r20_ring = _find_heldout_row(results, 20, "c04_w4h3N6", "ring")
    assert _decode_threshold(r20_ring["thresholds_full"]["task_shared_tables_vs_uncontextual_shared_tables"])["kind"] == "b_always_wins"
    assert r20_ring["modes"]["task_machine_shared_tables"]["pf"] == 186
    assert r20_ring["modes"]["uncontextual_shared_tables"]["pf"] == 134
    # r20 w4 ring still eventually beats full OTF at n*=179 (state saving 1).
    t = _decode_threshold(r20_ring["thresholds_full"]["task_shared_tables_vs_full_otf"])
    assert t["kind"] == "a_wins_from_n" and t["n_star"] == 179 and t["tie_n"] == 178
    r102 = _find_heldout_row(results, 102, "c06_w4h2N6", "ring")
    t = _decode_threshold(r102["thresholds_full"]["task_shared_tables_vs_full_otf"])
    assert t["kind"] == "a_wins_from_n" and t["n_star"] == 209 and t["tie_n"] == 208
    assert _decode_threshold(r102["thresholds_full"]["task_anf_vs_task_shared_tables"])["kind"] == "a_always_wins"
    assert _decode_threshold(r102["thresholds_full"]["task_anf_vs_task_shared_tables"])["dp"] == -5
    r57 = _find_heldout_row(results, 57, "c02_w2h3N4", "fixed0")
    t = _decode_threshold(r57["thresholds_full"]["flat_anf_vs_task_anf"])
    assert t["kind"] == "a_wins_through_n" and t["max_n"] == 12 and t["tie_n"] == 13
    assert t["dp"] == -26 and t["ds"] == 2


# ---------------------------------------------------------------------------
# Runtime / storage separation and flat state verification
# ---------------------------------------------------------------------------


def test_runtime_units_and_flat_state_accounting_are_separate(results):
    row = _find_heldout_row(results, 20, "c04_w4h3N6", "ring_ext0")
    modes = row["modes"]
    assert modes["full_state_on_the_fly"]["rc"] == 4
    assert modes["full_state_on_the_fly"]["rl"] == 0
    assert modes["full_state_shared_table"]["rc"] == 0
    assert modes["full_state_shared_table"]["rl"] == 1
    assert modes["task_machine_shared_tables"]["rc"] == 0
    assert modes["task_machine_shared_tables"]["rl"] == 1
    assert modes["task_machine_shared_tables"]["rb"] == 2
    assert modes["task_machine_anf_circuit"]["rg"] == 16
    assert modes["task_machine_anf_circuit"]["rb"] == 6
    assert modes["context_parameterized_anf_circuit"]["rg"] == 2
    assert modes["context_parameterized_anf_circuit"]["rb"] == 2
    assert modes["task_machine_obdd"]["rn"] == 14
    assert modes["task_machine_obdd"]["g"] is None and modes["task_machine_obdd"]["nd"] == 8
    assert modes["flat_state_shared_tables"]["bb"] == 3
    assert modes["flat_state_shared_tables"]["sf"] == 5
    assert modes["task_machine_shared_tables"]["bb"] == 1
    assert modes["task_machine_shared_tables"]["es"] == 2

    # For layer ANF, runtime gate evaluations/horizon equals total transition gates.
    for r in results["held_out"]["rows"][:40]:
        m = r["modes"]["task_machine_anf_circuit"]
        assert m["rg"] == m["g"]
        c = r["modes"]["context_parameterized_anf_circuit"]
        assert c["rg"] == c["g"]
        f = r["modes"]["flat_state_anf_circuit"]
        assert f["rg"] == f["g"] * r["h"]
        # Full OTF and table lookups are separate unit fields.
        assert r["modes"]["full_state_on_the_fly"]["rc"] == r["w"]
        assert r["modes"]["full_state_on_the_fly"]["rl"] == 0
        for name in ("task_machine_shared_tables", "uncontextual_shared_tables",
                     "flat_state_shared_tables", "task_machine_per_instance_tables"):
            assert r["modes"][name]["rl"] == 1
            assert r["modes"][name]["rc"] == 0

    # total_bits matches mode compact fields at several n and both conventions.
    for r in results["held_out"]["rows"][:20]:
        for name in MODE_ORDER:
            m = r["modes"][name]
            for n in (1, 2, 10, 1000000):
                m_full = {"program_bits_full": m["pf"], "state_bits_full": m["sf"]}
                m_run = {"program_bits_runtime": m["pr"], "state_bits_runtime": m["sr"]}
                assert sp.total_bits(m_full, n, "full") == m["pf"] + n * m["sf"]
                assert sp.total_bits(m_run, n, "runtime") == m["pr"] + n * m["sr"]


# ---------------------------------------------------------------------------
# Claims / notes structure
# ---------------------------------------------------------------------------


def test_claims_and_notes_structure():
    rows = list(csv.reader(CLAIMS_PATH.open(), delimiter="\t"))
    assert rows[0] == [
        "id", "claim", "status", "evidence", "source", "assumptions",
        "strongest_objection", "owner", "round",
    ]
    assert len(rows) >= 10
    ids = set()
    for r in rows[1:]:
        assert len(r) == 9
        assert r[0] not in ids
        ids.add(r[0])
        assert r[2] in ALLOWED_STATUSES, r[2]
        assert r[1].strip() and r[3].strip() and r[4].strip()
        assert r[7] == "lane-2-round5-shared-program"
        assert r[8] == "5"
    notes = NOTES_PATH.read_text()
    assert len(notes) > 1000
    for required in [
        "M_total(n) = M_program + n * M_state",
        "no asymptotic",
        "2,642,076",
        "n*=209",
        "refuted",
        "flat state",
        "codebook",
    ]:
        assert required in notes, required
    for bad in ["TODO", "TBD", "placeholder", "FIXME"]:
        assert bad not in notes
    # Every report label used is in the allowed protocol status set.
    assert {"proved", "numerically supported", "refuted"}.issubset(
        {r[2] for r in rows[1:]}
    )
