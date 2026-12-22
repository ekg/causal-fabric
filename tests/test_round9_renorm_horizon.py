from __future__ import annotations

import csv
import hashlib
import itertools
import json
from pathlib import Path

from experiments.round9_renorm_horizon import core

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "experiments/round9_renorm_horizon"
COLUMNS = [
    "id",
    "claim",
    "status",
    "evidence",
    "source",
    "assumptions",
    "strongest_objection",
    "owner",
    "round",
]


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_affine_classification_and_alpha_partition():
    rules = core.affine_rules()
    assert len(rules) == 16
    assert {r for r, _, _ in rules} == {
        0, 15, 51, 60, 85, 90, 102, 105, 150, 153, 165, 170, 195, 204, 240, 255
    }
    by_alpha = {"0": [], "1": [], "2": []}
    for rule, (a, _b, c), _e in rules:
        by_alpha[str(core.alpha_of(a, c))].append(rule)
    assert by_alpha == {
        "0": [0, 51, 204, 255],
        "1": [15, 60, 85, 102, 153, 170, 195, 240],
        "2": [90, 105, 150, 165],
    }
    # rule convention calibration on all triples
    for l in (0, 1):
        for c in (0, 1):
            for h in (0, 1):
                assert core.rule_bit(90, l, c, h) == (l ^ h)
                assert core.rule_bit(102, l, c, h) == (c ^ h)
                assert core.rule_bit(170, l, c, h) == h
                assert core.rule_bit(150, l, c, h) == (l ^ c ^ h)
    assert core.affine_parts(30) is None


def test_unified_formula_matches_exact_rank():
    rules = core.affine_rules()
    for rule, (a, b, c), _e in rules:
        for w in range(1, 7):
            for T in range(0, 6):
                assert core.observability_rank_exact(a, b, c, w, T) == core.formula_rank(
                    a, b, c, w, T
                )
    # formula is independent of b and e (all rules in an alpha class agree)
    for w, T in ((8, 1), (8, 4), (16, 2), (16, 8), (32, 5)):
        by_alpha = {}
        for rule, (a, b, c), _e in rules:
            val = core.observability_rank_exact(a, b, c, w, T)
            assert val == min(w, (a + c) * T + 2)
            by_alpha.setdefault(a + c, set()).add(val)
        assert all(len(v) == 1 for v in by_alpha.values())
        assert by_alpha[0] == {min(w, 2)}
        assert by_alpha[1] == {min(w, T + 2)}
        assert by_alpha[2] == {min(w, 2 * T + 2)}
    # explicit edge cases
    assert core.formula_rank(0, 0, 0, 1, 7) == 1
    assert core.formula_rank(0, 1, 0, 5, 0) == 2
    assert core.formula_rank(0, 1, 0, 5, 10) == 2
    assert core.formula_rank(0, 0, 1, 5, 0) == 2
    assert core.formula_rank(1, 0, 1, 9, 1) == 4
    assert core.formula_rank(1, 0, 1, 9, 5) == 9


def test_coordinator_baseline_agreement():
    rules = core.affine_rules()
    for rule, (a, b, c), _e in rules:
        for w in range(1, 9):
            for T in range(0, 7):
                assert core.formula_rank(a, b, c, w, T) == core.coordinator_piecewise_rank(
                    a, b, c, w, T
                )
    scan = core.scan_formula_rank()
    assert scan["coordinator_grid_checks"] == 1440
    assert scan["failures"] == []
    assert scan["coordinator_piecewise_agreement_failures"] == []
    assert scan["total_checks"] == 2080


def test_behavioral_quotient_matches_kernel():
    for rule, _, _ in core.affine_rules():
        for w in (1, 2):
            for T in (0, 1, 2):
                res = core.behavioral_quotient_case(rule, w, T)
                assert res["classes"] == res["expected_classes"]
                assert res["pair_failures"] == []
    # one larger case and a concrete zero-horizon readout check
    res = core.behavioral_quotient_case(90, 3, 2)
    assert res["classes"] == 1 << core.formula_rank(1, 0, 1, 3, 2)
    res0 = core.behavioral_quotient_case(90, 2, 0)
    assert res0["classes"] == 4
    assert res0["rank"] == 2
    scan = core.scan_behavioral_quotient()
    assert scan["total_checks"] == 240
    assert scan["failures"] == []


def test_temporal_blocking_rank_and_span_invariance():
    for rule, (a, b, c), _e in core.affine_rules():
        for w in (1, 2, 4, 8):
            for tau in (1, 2, 3):
                for L in sorted({1, tau, 2 * tau, tau + 1}):
                    if L > 8:
                        continue
                    blocked = core.block_observability_rows(a, b, c, w, tau, L)
                    orig = core.observability_rows(a, b, c, w, L - 1)
                    exp = core.formula_rank(a, b, c, w, L - 1)
                    rb = core.gf2_rank(blocked, w)
                    ro = core.gf2_rank(orig, w)
                    assert rb == ro == exp
                    assert set(blocked).issubset(set(orig))
                    assert core.gf2_rank(blocked + orig, w) == ro
    # aligned example from notes: Rule 90 w=8 L=8 (T=7), tau=1,2,4,8
    for tau in (1, 2, 4, 8):
        rows = core.block_observability_rows(1, 0, 1, 8, tau, 8)
        assert core.gf2_rank(rows, 8) == 8
        assert core.formula_rank(1, 0, 1, 8, 7) == 8
    scan = core.scan_temporal_blocking()
    assert scan["rank_checks"] == 1920
    assert scan["rank_failures"] == []
    assert scan["span_checks"] == 1920
    assert scan["span_failures"] == []


def test_block_system_simulation_matches_direct():
    alphabet = [(0, 0), (0, 1), (1, 0), (1, 1)]
    for rule, (a, b, c), e in core.affine_rules():
        for w in (1, 2):
            for tau in (2, 3):
                for X in range(1 << w):
                    for inputs in itertools.product(alphabet, repeat=tau):
                        x_direct, y_direct = core.direct_block(
                            a, b, c, e, w, tau, X, inputs
                        )
                        assert core.block_state_formula(a, b, c, e, w, tau, X, inputs) == x_direct
                        assert core.block_outputs_formula(a, b, c, e, w, tau, X, inputs) == y_direct
    scan = core.scan_temporal_blocking()
    assert scan["block_simulation_checks"] == 7680
    assert scan["block_simulation_failures"] == []


def test_dropped_intrablock_output_loses_rank():
    witness = core.scan_temporal_blocking()["dropped_intrablock_output_witness"]
    assert witness == {
        "rule": 102,
        "w": 4,
        "tau": 2,
        "L": 4,
        "full_output_rank": 4,
        "block_boundary_only_rank": 3,
        "full_output_state_bits": 4,
        "block_boundary_only_state_bits": 3,
    }


def test_blocking_cost_vector_separation():
    rows = core.blocking_cost_table()
    assert [row["tau"] for row in rows] == [1, 2, 4, 8]
    assert [row["state_bits"] for row in rows] == [8, 8, 8, 8]
    assert [row["q"] for row in rows] == [256, 256, 256, 256]
    assert [row["table_entries"] for row in rows] == [1024, 4096, 65536, 16777216]
    assert [row["program_bits_table"] for row in rows] == [8192, 32768, 524288, 134217728]
    assert [row["program_bits_local"] for row in rows] == [13, 14, 15, 16]
    assert [row["interface_bits_per_step"] for row in rows] == [4, 4, 4, 4]
    assert [row["interface_bits_per_block"] for row in rows] == [4, 8, 16, 32]
    assert [row["clock_bits_explicit"] for row in rows] == [0, 1, 2, 3]
    assert [row["microsteps_per_block"] for row in rows] == [1, 2, 4, 8]
    # exact local-program convention: 8 + bitlength(w) + bitlength(tau)
    rec = core.cost_record(1, 0, 1, 8, 7, tau=8)
    assert rec["program_bits_local"] == 8 + (8).bit_length() + (8).bit_length()
    assert rec["program_bits_local"] == 16


def test_compression_criterion_and_witnesses():
    strict = core.compose_vs_minimize(1, 0, 1, 4, 4, 1)
    assert strict["beta"] == 4
    assert strict["local_product_state_bits"] == 8
    assert strict["global_minimized_state_bits"] == 4
    assert strict["compression_bits"] == 4
    assert strict["strict_compression"] is True
    strict0 = core.compose_vs_minimize(0, 1, 1, 2, 2, 0)
    assert strict0["beta"] == 2
    assert strict0["local_product_state_bits"] == 4
    assert strict0["global_minimized_state_bits"] == 2
    assert strict0["compression_bits"] == 2
    no_comp = core.compose_vs_minimize(1, 0, 1, 2, 2, 2)
    assert no_comp["beta"] == 6
    assert no_comp["compression_bits"] == 0
    assert no_comp["no_compression"] is True
    boundary = core.compose_vs_minimize(1, 0, 1, 4, 4, 3)
    assert boundary["beta"] == 8 == boundary["w_global"]
    assert boundary["compression_bits"] == 0
    assert boundary["boundary_beta_equals_w"] is True
    # criterion and equal-split compression formula against direct ranks
    for rule, (a, b, c), _e in core.affine_rules():
        for w1 in range(1, 5):
            for w2 in range(1, 5):
                for T in range(0, 4):
                    rec = core.compose_vs_minimize(a, b, c, w1, w2, T)
                    direct_local = (
                        core.observability_rank_exact(a, b, c, w1, T)
                        + core.observability_rank_exact(a, b, c, w2, T)
                    )
                    direct_global = core.observability_rank_exact(a, b, c, w1 + w2, T)
                    assert rec["local_product_state_bits"] == direct_local
                    assert rec["global_minimized_state_bits"] == direct_global
                    assert rec["strict_compression"] == (rec["beta"] < w1 + w2)
                    assert rec["no_compression"] == (rec["beta"] >= w1 + w2)
        for k in range(1, 7):
            w = 1 << k
            for T in (0, 1, 2, 4):
                rec = core.compose_vs_minimize(a, b, c, w // 2, w // 2, T)
                beta = rec["beta"]
                expected = min(beta, w - beta) if beta < w else 0
                assert rec["compression_bits"] == expected
    scan = core.scan_compression()
    assert scan["checks"] == 2880
    assert scan["failures"] == []


def test_dyadic_rank_sequences_and_regime_classes():
    expected = {
        "constant_T2": {
            0: [1, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2],
            1: [1, 2, 4, 4, 4, 4, 4, 4, 4, 4, 4],
            2: [1, 2, 4, 6, 6, 6, 6, 6, 6, 6, 6],
        },
        "log_k": {
            0: [1, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2],
            1: [1, 2, 4, 5, 6, 7, 8, 9, 10, 11, 12],
            2: [1, 2, 4, 8, 10, 12, 14, 16, 18, 20, 22],
        },
        "linear_w": {
            0: [1, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2],
            1: [1, 2, 4, 8, 16, 32, 64, 128, 256, 512, 1024],
            2: [1, 2, 4, 8, 16, 32, 64, 128, 256, 512, 1024],
        },
        "linear_half_w": {
            0: [1, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2],
            1: [1, 2, 4, 6, 10, 18, 34, 66, 130, 258, 514],
            2: [1, 2, 4, 8, 16, 32, 64, 128, 256, 512, 1024],
        },
    }
    reps = {0: 204, 1: 102, 2: 90}
    for sched, by_alpha in expected.items():
        for alpha, seq in by_alpha.items():
            rows = core.rank_sequence(reps[alpha], sched, 10)
            assert [row["state_bits"] for row in rows] == seq
            # all rules in same alpha class have identical sequence
            for rule, (a, _b, c), _e in core.affine_rules():
                if core.alpha_of(a, c) == alpha:
                    got = [r["state_bits"] for r in core.rank_sequence(rule, sched, 10)]
                    assert got == seq
    # H2 thresholds and exact state counts
    assert core.rank_sequence(102, "log_k", 10)[2]["state_bits"] == 4
    assert core.rank_sequence(102, "log_k", 10)[2]["state_bits"] == 2 + 2
    assert core.rank_sequence(90, "log_k", 10)[3]["state_bits"] == 8
    assert core.rank_sequence(90, "log_k", 10)[3]["state_bits"] == 2 * 3 + 2
    for k in range(3, 11):
        w = 1 << k
        r = core.rank_sequence(90, "log_k", 10)[k]["state_bits"]
        assert r == 2 * k + 2
        assert (1 << r) == 4 * w * w
    for k in range(2, 11):
        w = 1 << k
        r = core.rank_sequence(102, "log_k", 10)[k]["state_bits"]
        assert r == k + 2
        assert (1 << r) == 4 * w
    # H3 linear exactness
    for k in range(0, 11):
        w = 1 << k
        assert core.rank_sequence(90, "linear_w", 10)[k]["state_bits"] == w
        assert core.rank_sequence(102, "linear_w", 10)[k]["state_bits"] == w
        assert core.rank_sequence(90, "linear_half_w", 10)[k]["state_bits"] == w
    for k in range(3, 11):
        w = 1 << k
        assert core.rank_sequence(102, "linear_half_w", 10)[k]["state_bits"] == w // 2 + 2
    # H1 fixed horizon saturation
    for k in range(0, 11):
        w = 1 << k
        assert core.rank_sequence(90, "constant_T2", 10)[k]["state_bits"] == min(w, 6)
        assert core.rank_sequence(102, "constant_T2", 10)[k]["state_bits"] == min(w, 4)
        assert core.rank_sequence(204, "constant_T2", 10)[k]["state_bits"] == min(w, 2)
    # H4 separated cost coordinates for linear schedule (alpha=2, k up to 4)
    regimes = core.scan_regimes()
    assert regimes["rank_sequence_agreement_failures"] == []
    costs = regimes["schedules"]["linear_w"]["cost_tables"]["2"]
    for row in costs:
        w = row["w"]
        assert row["state_bits"] == w
        assert row["q"] == 1 << w
        assert row["table_entries"] == 4 * (1 << w)
        assert row["program_bits_table"] == 4 * w * (1 << w)
        assert row["interface_bits_per_step"] == 4
        assert row["normalized_num"] == w and row["normalized_den"] == w


def test_own_horizon_product_safe_and_fast_jump_failure():
    scan = core.scan_own_horizon_products()
    for sched, rows in scan["tables"].items():
        for row in rows:
            assert row["own_horizon_product_sufficient"] is True, (sched, row)
            assert row["same_horizon_product_sufficient"] is True, (sched, row)
    failure = scan["fast_jump_failure_witness"]
    assert failure["rule"] == 90
    assert failure["w_prev"] == 4 and failure["w"] == 8
    assert failure["T_prev"] == 0 and failure["T"] == 2
    assert failure["child_own_horizon_state_bits"] == 2
    assert failure["own_horizon_product_state_bits"] == 4
    assert failure["child_same_horizon_state_bits"] == 4
    assert failure["same_horizon_product_state_bits"] == 8
    assert failure["global_minimized_state_bits"] == 6
    assert failure["own_horizon_product_sufficient"] is False


def test_refutation_witnesses():
    refs = {row["id"]: row for row in core.refutation_witnesses()}
    assert sorted(refs) == ["R1", "R2", "R3", "R4", "R5"]
    assert all(row["status"] == "refuted" for row in refs.values())
    r1 = refs["R1"]
    assert {r["state_bits"] for r in r1["witness"]["sequence"]} == {4}
    r2 = refs["R2"]
    for row in r2["witness"]["sequence"]:
        assert row["state_bits"] == row["w"]
        assert row["state_count"] == (1 << row["w"])
        assert row["state_bits_equal_width"] is True
    r3 = refs["R3"]
    assert {r["state_bits"] for r in r3["witness"]["width_1_never_reduced"]} == {1}
    assert {r["state_bits"] for r in r3["witness"]["width_2_never_reduced"]} == {2}
    r4 = refs["R4"]
    assert {row["state_bits"] for row in r4["witness"]["records"]} == {8}
    assert [row["tau"] for row in r4["witness"]["records"]] == [1, 2, 4, 8]
    r5 = refs["R5"]
    for row in r5["witness"]["sequence"]:
        assert row["state_bits"] == 2 * row["k"] + 2
        assert row["state_count_over_w_squared"] == 4


def test_claims_ledger_header_and_ownership():
    with (BASE / "claims.tsv").open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f, delimiter="\t")
        assert reader.fieldnames == COLUMNS
        rows = list(reader)
    assert len(rows) == 20
    ids = [row["id"] for row in rows]
    assert len(set(ids)) == len(ids)
    valid_status = {"proved", "independently reproduced", "numerically supported", "conjectural", "refuted"}
    for row in rows:
        assert row["owner"] == "round9-renorm-horizon"
        assert row["round"] == "9"
        assert row["status"] in valid_status
        for col in COLUMNS:
            assert row[col].strip() != ""


def test_results_manifest_hashes_and_counts():
    results = json.loads((BASE / "data/results.json").read_text())
    manifest = json.loads((BASE / "manifest.json").read_text())
    assert manifest["lane"] == "round9_renorm_horizon"
    assert manifest["results_file"] == "data/results.json"
    assert manifest["results_sha256"] == sha256(BASE / "data/results.json")
    expected_sources = {
        "experiments/round9_renorm_horizon/core.py",
        "experiments/round9_renorm_horizon/run_all.py",
        "experiments/round9_renorm_horizon/__init__.py",
        "experiments/round9_renorm_horizon/notes.md",
        "experiments/round9_renorm_horizon/claims.tsv",
        "tests/test_round9_renorm_horizon.py",
    }
    assert set(manifest["source_sha256"]) == expected_sources
    for rel, want in manifest["source_sha256"].items():
        assert sha256(ROOT / rel) == want, rel
    # committed results are exactly the deterministic run_all output
    assert results == core.run_all()
    assert results["formula_rank_scan"]["total_checks"] == 2080
    assert results["formula_rank_scan"]["failures"] == []
    assert results["formula_rank_scan"]["coordinator_grid_checks"] == 1440
    assert results["behavioral_quotient_scan"]["total_checks"] == 240
    assert results["behavioral_quotient_scan"]["failures"] == []
    assert results["temporal_blocking_scan"]["rank_checks"] == 1920
    assert results["temporal_blocking_scan"]["rank_failures"] == []
    assert results["temporal_blocking_scan"]["span_checks"] == 1920
    assert results["temporal_blocking_scan"]["span_failures"] == []
    assert results["temporal_blocking_scan"]["block_simulation_checks"] == 7680
    assert results["temporal_blocking_scan"]["block_simulation_failures"] == []
    assert results["compression_scan"]["checks"] == 2880
    assert results["compression_scan"]["failures"] == []
    assert results["coordinator_baseline"]["verified"] is True
    assert len(results["refutations"]) == 5
    assert all(row["status"] == "refuted" for row in results["refutations"])
