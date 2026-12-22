from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

from experiments.round9_renorm_additive import core

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments/round9_renorm_additive"


def test_affine_rules_and_class_partition():
    rules = core.affine_rules()
    assert len(rules) == 16
    by_rule = {rule: (a, b, c, e) for rule, (a, b, c), e in rules}
    assert set(by_rule) == {
        0, 15, 51, 60, 85, 90, 102, 105, 150, 153, 165, 170, 195, 204, 240, 255
    }
    counts = {"independent_cells": 0, "one_sided": 0, "two_sided": 0}
    for rule, (a, b, c, e) in by_rule.items():
        counts[core.linear_part_class(a, b, c)] += 1
    assert counts == {"independent_cells": 4, "one_sided": 8, "two_sided": 4}
    assert sorted(r for r, (a, b, c, e) in by_rule.items() if a == 0 and c == 0) == [
        0, 51, 204, 255
    ]
    assert sorted(r for r, (a, b, c, e) in by_rule.items() if a == 1 and c == 1) == [
        90, 105, 150, 165
    ]


def test_exact_rank_matches_unified_and_piecewise_formula():
    for rule, (a, b, c), e in core.affine_rules():
        for w in range(1, 9):
            for T in range(0, 7):
                exact = core.observability_rank(a, b, c, w, T)
                unified = core.formula_rank(a, b, c, w, T)
                assert exact == unified, (rule, w, T, exact, unified)
        for T in range(0, 5):
            assert core.observability_rank(a, b, c, 1, T) == 1


def test_affine_constant_and_b_do_not_change_rank():
    # Rule 90 and rule 165 share (a,b,c)=(1,0,1) and differ only in e.
    assert core.affine_parts(90) == ((1, 0, 1), 0)
    assert core.affine_parts(165) == ((1, 0, 1), 1)
    # Rule 102 and rule 170 share (a,c)=(0,1) and differ in b.
    assert core.affine_parts(102) == ((0, 1, 1), 0)
    assert core.affine_parts(170) == ((0, 0, 1), 0)
    for w in range(1, 6):
        for T in range(0, 4):
            # Full Mealy refinement sees e and b; quotient class count must match.
            assert core.mealy_class_count(1, 0, 1, 0, w, T) == core.mealy_class_count(
                1, 0, 1, 1, w, T
            )
            assert core.mealy_class_count(0, 1, 1, 0, w, T) == core.mealy_class_count(
                0, 0, 1, 0, w, T
            )
            assert core.observability_rank(0, 1, 1, w, T) == core.observability_rank(
                0, 0, 1, w, T
            )


def test_mealy_partition_refinement_matches_rank():
    for rule, (a, b, c), e in core.affine_rules():
        for w in range(1, 6):
            for T in range(0, 5):
                got = core.mealy_class_count(a, b, c, e, w, T)
                exp = 1 << core.formula_rank(a, b, c, w, T)
                assert got == exp, (rule, w, T, got, exp)
            infinite = core.mealy_class_count(a, b, c, e, w, None)
            exp_inf = 1 << core.formula_rank_infinite(a, b, c, w)
            assert infinite == exp_inf, (rule, w, infinite, exp_inf)


def test_output_convention_counterexamples():
    next_edge = core.alternative_rank_witness(90, 3, 0, "next_edge_pair", "open")
    assert next_edge["exact_rank"] == 1
    assert next_edge["declared_formula_rank"] == 2
    assert next_edge["differs"]

    zero_next = core.alternative_rank_witness(0, 2, 0, "next_edge_pair", "open")
    assert zero_next["exact_rank"] == 0
    assert zero_next["declared_formula_rank"] == 2

    left_only = core.alternative_rank_witness(102, 2, 0, "left_edge", "open")
    assert left_only["exact_rank"] == 1
    assert left_only["declared_formula_rank"] == 2

    full_state = core.alternative_rank_witness(90, 4, 0, "full_state", "open")
    assert full_state["exact_rank"] == 4
    assert full_state["declared_formula_rank"] == 2


def test_boundary_model_counterexamples_and_coincidences():
    clamped = core.alternative_rank_witness(
        90, 4, 1, "current_edge_pair", "clamped_dirichlet"
    )
    assert clamped["exact_rank"] == 2
    assert clamped["declared_formula_rank"] == 4
    assert clamped["differs"]

    ring = core.alternative_rank_witness(90, 6, 2, "current_edge_pair", "ring")
    assert ring["exact_rank"] == 6
    assert ring["declared_formula_rank"] == 6
    assert not ring["differs"]

    reflecting = core.alternative_rank_witness(
        102, 4, 2, "current_edge_pair", "reflecting"
    )
    assert reflecting["exact_rank"] == 4
    assert reflecting["declared_formula_rank"] == 4
    assert not reflecting["differs"]

    # Fixed-zero exterior has the same difference operator as the open block.
    for rule, (a, b, c), e in core.affine_rules():
        for w in range(1, 6):
            for T in range(0, 4):
                assert core.observability_rank_open_zero_absorbing(
                    a, b, c, w, T
                ) == core.observability_rank(a, b, c, w, T)


def test_fixed_background_initial_state_witness():
    witness = core.initial_state_witness()
    assert witness["rule"] == 204
    assert witness["all_rows_quotient_state_count"] == 4
    assert witness["reachable_state_count"] == 1
    assert witness["differs"]


def test_submultiplicativity_and_strict_compression_witnesses():
    for rule, (a, b, c), e in core.affine_rules():
        for w1 in (1, 2, 4):
            for w2 in (1, 2, 4):
                for T in (0, 1, 2, 4):
                    r1 = core.observability_rank(a, b, c, w1, T)
                    r2 = core.observability_rank(a, b, c, w2, T)
                    rg = core.observability_rank(a, b, c, w1 + w2, T)
                    assert rg <= r1 + r2

    strict = [
        core.compose_minimize_exact(0, 1, 0, 2, 2, 1),
        core.compose_minimize_exact(0, 1, 1, 4, 4, 2),
        core.compose_minimize_exact(1, 0, 1, 4, 4, 1),
    ]
    assert [(x["local_product_state_bits"], x["global_minimized_state_bits"],
             x["compression_bits"]) for x in strict] == [
        (4, 2, 2), (8, 4, 4), (8, 4, 4)
    ]
    assert all(x["strict_compression"] for x in strict)

    equality = core.compose_minimize_exact(1, 0, 1, 2, 2, 1)
    assert equality["local_product_state_bits"] == 4
    assert equality["global_minimized_state_bits"] == 4
    assert not equality["strict_compression"]


def test_dyadic_table_and_regimes_match_formula():
    table = core.dyadic_compose_table(1, 0, 1, T=1, k_max=3)
    by_k = {row["k"]: row for row in table}
    assert by_k[1]["global_minimized_state_bits"] == 2
    assert not by_k[1]["strict_compression"]
    assert by_k[3]["global_minimized_state_bits"] == 4
    assert by_k[3]["local_product_state_bits"] == 8
    assert by_k[3]["strict_compression"]

    for rule in (204, 102, 90):
        parts = core.affine_parts(rule)
        assert parts is not None
        (a, b, c), e = parts
        table_by_schedule = core.regime_table(a, b, c, k_max=5)
        assert set(table_by_schedule) == {"constant_T1", "log_Tk", "linear_Tw"}
        for rows in table_by_schedule.values():
            for row in rows:
                assert row["rank_exact"] == row["rank_formula"]
                assert row["state_count"] == 1 << row["rank_exact"]
                assert row["interface_port_bits_per_step"] == 4
                assert row["clock_bits"] == 0

    classifications = core.regime_classification()
    assert set(classifications) == {"independent_cells", "one_sided", "two_sided"}
    for class_entry in classifications.values():
        assert set(class_entry) == {"constant_T1", "log_Tk", "linear_Tw"}
        for labels in class_entry.values():
            assert set(labels) == {"state_bits", "state_count", "table_entries"}


def test_cost_units_kept_separate():
    cost = core.cost_vector(1, 0, 1, 4, 1, "open")
    assert cost["quotient_state_bits"] == 4
    assert cost["quotient_state_count"] == 16
    assert cost["input_ports_bits_per_step"] == 2
    assert cost["output_ports_bits_per_step"] == 2
    assert cost["interface_port_bits_per_step"] == 4
    assert cost["transition_table_entries"] == 64
    assert cost["output_table_entries"] == 16
    assert cost["clock_bits"] == 0

    ring = core.cost_vector(1, 0, 1, 4, 1, "ring")
    assert ring["input_ports_bits_per_step"] == 0
    assert ring["interface_port_bits_per_step"] == 2
    assert ring["transition_table_entries"] == 16

    w1 = core.cost_vector(1, 0, 1, 1, 0, "open")
    assert w1["effective_output_bits"] == 1
    assert w1["quotient_state_bits"] == 1


def test_claims_tsv_contract():
    path = LANE / "claims.tsv"
    with path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f, delimiter="\t")
        assert reader.fieldnames == [
            "id", "claim", "status", "evidence", "source",
            "assumptions", "strongest_objection", "owner", "round",
        ]
        rows = list(reader)
    assert len(rows) == 12
    allowed = {
        "proved", "independently reproduced", "numerically supported",
        "conjectural", "refuted",
    }
    for row in rows:
        assert row["owner"] == "round9-renorm-additive"
        assert row["round"] == "9"
        assert row["status"] in allowed
        assert row["claim"].strip()
        assert row["evidence"].strip()


def test_committed_results_and_manifest_hashes():
    results_path = LANE / "data/results.json"
    manifest_path = LANE / "manifest.json"
    results = json.loads(results_path.read_text())
    manifest = json.loads(manifest_path.read_text())

    assert manifest["lane"] == "round9_renorm_additive"
    assert manifest["results_file"] == "data/results.json"
    assert manifest["command"] == "python3 -m experiments.round9_renorm_additive.run_all"

    results_sha = hashlib.sha256(results_path.read_bytes()).hexdigest()
    assert manifest["results_sha256"] == results_sha

    for rel, expected in manifest["source_sha256"].items():
        path = ROOT / rel
        assert path.exists(), rel
        assert hashlib.sha256(path.read_bytes()).hexdigest() == expected, rel
    assert "tests/test_round9_renorm_additive.py" in manifest["source_sha256"]

    summary = results["summary"]
    assert summary["affine_rules_count"] == 16
    assert summary["class_counts"] == {
        "independent_cells": 4, "one_sided": 8, "two_sided": 4
    }
    assert summary["theorem_rank_checks"] == 1440
    assert summary["theorem_rank_failures"] == 0
    assert summary["mealy_checks"] == 480
    assert summary["mealy_failures"] == 0
    assert summary["mealy_infinite_checks"] == 96
    assert summary["mealy_infinite_failures"] == 0
    assert summary["submultiplicativity_checks"] == 2880
    assert summary["submultiplicativity_failures"] == 0
    assert summary["strict_compression_witness_count"] == 3
    assert summary["sensitivity_mismatches_by_mode"] == {
        "next_edge_pair": 224,
        "left_edge_only": 320,
        "full_state": 184,
        "open_zero_absorbing": 0,
        "ring_periodic": 0,
        "reflecting": 0,
        "clamped_dirichlet": 192,
    }
    assert summary["sensitivity_checks_by_mode"]["ring_periodic"] == 2816
    assert summary["sensitivity_checks_by_mode"]["reflecting"] == 896
    assert results["theorem_checks"]["failures"] == []
    assert results["mealy_checks"]["failures"] == []
    assert results["mealy_checks"]["infinite_horizon_failures"] == []
    assert results["renormalization"]["submultiplicativity"]["failures"] == []
