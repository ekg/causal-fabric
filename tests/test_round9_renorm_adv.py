from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

from experiments.round9_renorm_adv import core
from experiments.round9_renorm_adv import run_all

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments/round9_renorm_adv"
TARGET_LANES = (
    "round9_coord_horizon",
    "round9_renorm_additive",
    "round9_renorm_horizon",
    "round9_renorm_compose",
)


def test_affine_partition_and_rule_convention():
    partition = core.affine_partition()
    assert partition["count"] == 16
    assert partition["class_counts"] == {
        "independent_cells": 4,
        "one_sided": 8,
        "two_sided": 4,
    }
    assert partition["rules_by_class"]["independent_cells"] == [0, 51, 204, 255]
    assert partition["rules_by_class"]["one_sided"] == [
        15, 60, 85, 102, 153, 170, 195, 240
    ]
    assert partition["rules_by_class"]["two_sided"] == [90, 105, 150, 165]
    # rule convention f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1
    # rule 90: y = x_{i-1} XOR x_{i+1}
    assert core.rule_bit(90, 1, 0, 0) == 1
    assert core.rule_bit(90, 0, 0, 1) == 1
    assert core.rule_bit(90, 1, 0, 1) == 0
    assert core.rule_bit(90, 0, 1, 0) == 0
    # rule 102: y = x_i XOR x_{i+1}
    assert core.rule_bit(102, 0, 1, 0) == 1
    assert core.rule_bit(102, 0, 0, 1) == 1
    assert core.rule_bit(102, 0, 1, 1) == 0
    # rule 170: y = x_{i+1}
    assert core.rule_bit(170, 0, 0, 1) == 1
    assert core.rule_bit(170, 0, 1, 0) == 0
    assert core.affine_form(90) == (1, 0, 1, 0)
    assert core.affine_form(204) == (0, 1, 0, 0)
    assert core.affine_form(110) is None  # nonlinear rule is not affine


def test_difference_lemma_input_and_offset_cancellation():
    for rule, _form in core.affine_rules():
        for w in (1, 2, 3):
            assert core.verify_difference_lemma(rule, w, "open") == 0
            assert core.verify_difference_lemma(rule, w, "ring") == 0
            assert core.verify_difference_lemma(rule, w, "reflecting") == 0
            assert core.verify_difference_lemma(rule, w, "open_fixed_zero") == 0
            assert core.verify_difference_lemma_clamped(rule, w) == 0


def test_exact_rank_matches_unified_and_piecewise_formula():
    for rule, (a, b, c, _e) in core.affine_rules():
        alpha = core.alpha_of(a, c)
        for w in range(1, 9):
            for T in range(0, 7):
                exact = core.observability_rank(rule, w, T)
                assert exact == core.predicted_rank(alpha, w, T), (rule, w, T)
                assert exact == core.predicted_rank_piecewise(a, b, c, w, T), (rule, w, T)


def test_degenerate_width_and_horizon_cases():
    for rule, (a, _b, c, _e) in core.affine_rules():
        alpha = core.alpha_of(a, c)
        for T in range(0, 7):
            # w = 1: the two output ports read the same cell, rank is always 1
            assert core.observability_rank(rule, 1, T) == 1
        for w in range(1, 9):
            # T = 0: only the current edge pair is observed
            assert core.observability_rank(rule, w, 0) == min(w, 2)
        assert core.predicted_rank(alpha, 1, 0) == 1


def test_behavioural_quotient_matches_rank_and_kernel_partition():
    for rule, (a, _b, c, _e) in core.affine_rules():
        alpha = core.alpha_of(a, c)
        for w in (1, 2, 3, 4):
            for T in (0, 1, 2):
                quotient = core.behavioral_quotient(rule, w, T)
                rank = core.observability_rank(rule, w, T)
                assert quotient["num_classes"] == 1 << rank, (rule, w, T)
                assert rank == core.predicted_rank(alpha, w, T), (rule, w, T)
                kernel = core.kernel_quotient(rule, w, T)
                assert kernel["classes"] == quotient["classes"], (rule, w, T)


def test_behavioural_quotient_width_five_sample():
    for rule in (0, 90, 102, 170, 204, 255):
        for T in (0, 1, 2):
            quotient = core.behavioral_quotient(rule, 5, T)
            rank = core.observability_rank(rule, 5, T)
            assert quotient["num_classes"] == 1 << rank, (rule, T)


def test_unbounded_horizon_partition_refinement():
    for rule, (a, _b, c, _e) in core.affine_rules():
        alpha = core.alpha_of(a, c)
        for w in range(1, 6):
            quotient = core.full_horizon_quotient(rule, w)
            assert quotient["is_power_of_two"]
            assert quotient["num_classes"] == 1 << core.declared_unbounded_rank(w, alpha)


def test_compose_minimize_witnesses_and_criterion():
    strict = [
        core.compose_minimize(204, 2, 2, 1),
        core.compose_minimize(102, 4, 4, 2),
        core.compose_minimize(90, 4, 4, 1),
    ]
    assert [
        (
            record["local_state_bits"],
            record["global_state_bits"],
            record["compression_bits"],
        )
        for record in strict
    ] == [(4, 2, 2), (8, 4, 4), (8, 4, 4)]
    assert all(record["strict_compression"] for record in strict)

    equality = core.compose_minimize(90, 2, 2, 1)
    assert equality["local_state_bits"] == 4
    assert equality["global_state_bits"] == 4
    assert not equality["strict_compression"]

    boundary = core.compose_minimize(90, 4, 4, 3)  # beta = 2*3 + 2 = 8 = w1 + w2
    assert boundary["predicate_beta_equals_w"]
    assert boundary["compression_bits"] == 0

    for rule, (a, _b, c, _e) in core.affine_rules():
        alpha = core.alpha_of(a, c)
        for w1 in (1, 2, 3, 5):
            for w2 in (1, 2, 3, 5):
                for T in (0, 1, 2, 3):
                    record = core.compose_minimize(rule, w1, w2, T)
                    beta = alpha * T + 2
                    assert record["submultiplicative"]
                    assert record["global_matches_theorem"]
                    assert record["strict_compression"] == (beta < w1 + w2)
                    assert record["local_state_bits"] - record["global_state_bits"] == (
                        record["compression_bits"]
                    )


def test_own_horizon_fast_jump_witness():
    witness = core.own_horizon_product(90, 4, 8, 0, 2)
    assert witness["child_rank"] == 2
    assert witness["own_horizon_product_bits"] == 4
    assert witness["global_bits"] == 6
    assert not witness["sufficient"]


def test_product_realization_replacement_invariance():
    for rule in (0, 90, 102, 170, 204):
        for w1, w2 in ((1, 1), (1, 2), (2, 1), (2, 2), (1, 3)):
            for T in (0, 1, 2):
                record = core.product_realization_check(rule, w1, w2, T)
                assert record["replacement_invariance"], (rule, w1, w2, T)
                assert record["submultiplicative"], (rule, w1, w2, T)
                assert record["global_classes"] == 1 << core.observability_rank(
                    rule, w1 + w2, T
                )


def test_temporal_blocking_preserves_row_span():
    for rule, _form in core.affine_rules():
        for w in (1, 3, 4, 6):
            for tau in (1, 2, 3):
                for L in (1, 3, 6):
                    blocked = core.blocked_observation_rows(rule, w, tau, L)
                    one_step = core.observation_rows(rule, w, L - 1)
                    assert core.gf2_rank(blocked) == core.gf2_rank(one_step)
                    assert core.span_equal(blocked, one_step)


def test_temporal_blocking_behavioural_and_dropped_output_witness():
    for rule in (0, 90, 102, 170, 204):
        for w in (1, 2, 3):
            for tau, blocks in ((1, 2), (2, 1), (2, 2)):
                blocked = core.blocked_behavioral_quotient(rule, w, tau, blocks)
                one_step = core.behavioral_quotient(rule, w, blocks * tau - 1)
                assert blocked["classes"] == one_step["classes"], (rule, w, tau, blocks)

    full = core.gf2_rank(core.blocked_observation_rows(102, 4, 2, 4, keep="full"))
    edges = core.gf2_rank(core.blocked_observation_rows(102, 4, 2, 4, keep="block_edges"))
    assert full == 4
    assert edges == 3


def test_regime_sequences_labels_and_cost_units():
    tables = core.regime_tables()
    assert tables["closed_form_failures"] == []
    assert tables["exact_rank_failures"] == []

    independent = tables["tables"]["independent_cells|linear_w"]
    assert independent["state_bits"][:4] == [1, 2, 2, 2]
    assert independent["labels"]["state_bits"]["unit_label"] == "H1"
    assert independent["labels"]["state_count"]["unit_label"] == "H1"

    one_sided_linear = tables["tables"]["one_sided|linear_w"]
    assert one_sided_linear["state_bits"][:5] == [1, 2, 4, 8, 16]
    assert one_sided_linear["labels"]["state_bits"]["unit_label"] == "H3"
    assert one_sided_linear["labels"]["state_count"]["unit_label"] == "H4"

    one_sided_log = tables["tables"]["one_sided|log_k"]
    assert one_sided_log["state_bits"][3:] == [5, 6, 7, 8, 9, 10, 11, 12]
    assert one_sided_log["labels"]["state_bits"]["unit_label"] == "H2"
    assert one_sided_log["labels"]["state_count"]["unit_label"] == "polynomial_in_w"
    assert one_sided_log["state_count_growth"]["tail_classification"] == {
        "label": "polynomial_in_w",
        "degree": 1,
        "constant": 4,
    }

    two_sided_log = tables["tables"]["two_sided|log_k"]
    assert two_sided_log["state_bits"][3:] == [8, 10, 12, 14, 16, 18, 20, 22]
    assert two_sided_log["labels"]["state_bits"]["unit_label"] == "H2"

    for entry in tables["tables"].values():
        # state bits are never exponential in width: r <= w for every rule
        for k, bits in enumerate(entry["state_bits"]):
            assert bits <= 1 << k

    cost = core.cost_vector(90, 8, 7, tau=4)
    assert cost["state_bits"] == 8
    assert cost["state_count"] == 256
    assert cost["table_entries"] == 256 * 4 ** 4
    assert cost["interface_bits_per_block"] == 16
    assert cost["clock_bits_stationary"] == 0
    assert cost["clock_bits_explicit_phase_counter"] == 2
    assert core.cost_vector(90, 1, 0)["output_bits_effective_per_step"] == 1


def test_output_convention_counterexamples():
    next_edge = core.observability_rank(90, 3, 0, output="next_edge")
    assert next_edge == 1
    assert core.predicted_rank(2, 3, 0) == 2
    assert core.observability_rank(0, 2, 0, output="next_edge") == 0
    assert core.observability_rank(102, 2, 0, output="left_only") == 1
    assert core.observability_rank(90, 4, 0, output="full_state") == 4


def test_boundary_model_counterexamples_and_coincidences():
    assert core.observability_rank(90, 4, 1, clamped=True) == 2
    assert core.predicted_rank(2, 4, 1) == 4
    for rule, (a, _b, c, _e) in core.affine_rules():
        alpha = core.alpha_of(a, c)
        for w in (1, 2, 3, 4, 6):
            for T in (0, 1, 2, 4):
                assert core.observability_rank(
                    rule, w, T, boundary="open_fixed_zero"
                ) == core.predicted_rank(alpha, w, T)
                assert core.observability_rank(
                    rule, w, T, boundary="ring"
                ) == core.predicted_rank(alpha, w, T)
                assert core.observability_rank(
                    rule, w, T, boundary="reflecting"
                ) == core.predicted_rank(alpha, w, T)


def test_fixed_background_initial_state_witness():
    witness = core.background_quotient(204, 4, 0)
    assert witness["reachable_rows"] == 1
    assert witness["background_classes"] == 1
    assert witness["all_rows_classes"] == 4
    assert witness["differs_from_all_rows"]
    assert core.reachable_rows(204, 4, 0, steps=1) == [0]


def test_non_affine_scope_is_bounded():
    # rule 1 at w = 3, T = 1 has a non-power-of-two quotient, so the affine
    # closed form is not a nonlinear result
    quotient = core.behavioral_quotient(1, 3, 1)
    assert quotient["num_classes"] == 7
    assert quotient["num_classes"] != 1 << core.observability_rank(1, 3, 1)


def test_coord_horizon_results_reproduced_exactly():
    comparison = core.compare_coord_horizon()
    assert comparison["status"] == "compared"
    assert comparison["committed_counts"] == {
        "affine_rules_count": 16,
        "rank_checks": 1440,
        "rank_failures": 0,
        "composition_cases": 1280,
        "strict_compression_cases": 860,
    }
    assert comparison["recomputed_counts"] == comparison["committed_counts"]
    assert comparison["count_mismatches"] == {}
    assert comparison["regime_field_mismatches"] == []
    assert comparison["exact_match"]
    recomputed = comparison["recomputed"]
    assert recomputed["rank_grid"]["failures"] == []
    assert recomputed["rank_grid"]["unified_vs_piecewise_failures"] == []
    assert recomputed["composition"]["criterion_failure_count"] == 0
    assert recomputed["composition"]["submultiplicativity_failure_count"] == 0


def test_target_manifest_hash_bindings():
    report = core.verify_target_manifests()
    for lane in TARGET_LANES:
        assert report[lane]["results_hash_match"], lane
        assert report[lane]["source_mismatches"] == [], lane
        assert report[lane]["source_missing"] == [], lane
        assert report[lane]["source_files_checked"] > 0


def test_claims_tsv_contract():
    path = LANE / "claims.tsv"
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        assert reader.fieldnames == [
            "id", "claim", "status", "evidence", "source",
            "assumptions", "strongest_objection", "owner", "round",
        ]
        rows = list(reader)
    assert rows
    allowed = {
        "proved", "independently reproduced", "numerically supported",
        "conjectural", "refuted",
    }
    for row in rows:
        assert row["owner"] == "round9-renorm-adv"
        assert row["round"] == "9"
        assert row["status"] in allowed
        assert row["claim"].strip()
        assert row["evidence"].strip()
        assert row["strongest_objection"].strip()


def test_notes_records_verdicts():
    text = (LANE / "notes.md").read_text()
    for needle in (
        "independently reproduced",
        "1440",
        "1280",
        "860",
        "1920",
        "refuted",
        "H1",
        "H4",
    ):
        assert needle in text, needle


def test_committed_results_and_manifest_hashes():
    results_path = LANE / "data/results.json"
    manifest_path = LANE / "manifest.json"
    results = json.loads(results_path.read_text())
    manifest = json.loads(manifest_path.read_text())

    assert manifest["lane"] == "round9_renorm_adv"
    assert manifest["results_file"] == "data/results.json"
    assert manifest["command"] == "python3 -m experiments.round9_renorm_adv.run_all"
    assert manifest["results_sha256"] == hashlib.sha256(
        results_path.read_bytes()
    ).hexdigest()

    for rel, expected in manifest["source_sha256"].items():
        path = ROOT / rel
        assert path.exists(), rel
        assert hashlib.sha256(path.read_bytes()).hexdigest() == expected, rel
    assert "tests/test_round9_renorm_adv.py" in manifest["source_sha256"]
    assert "experiments/round9_renorm_adv/notes.md" in manifest["source_sha256"]
    assert "experiments/round9_renorm_adv/claims.tsv" in manifest["source_sha256"]

    assert results["affine_rules"]["count"] == 16
    replication = results["replication"]
    assert replication["rank_grid"]["cases"] == 1440
    assert replication["rank_grid"]["failures"] == []
    assert replication["extended_rank_grid"]["cases"] == 2240
    assert replication["extended_rank_grid"]["failures"] == []
    assert replication["behavioural_quotient"]["cases"] == 304
    assert replication["behavioural_quotient"]["failures"] == []
    assert replication["behavioural_quotient"]["kernel_partition_failures"] == []
    assert replication["unbounded_horizon"]["cases"] == 96
    assert replication["unbounded_horizon"]["failures"] == []
    for mode, entry in replication["difference_lemma"].items():
        assert entry["failures"] == 0, mode
    assert replication["b_and_e_independence"]["failures"] == []

    compose = results["compose_minimize"]
    assert compose["cases"] == 1280
    assert compose["strict_compression_cases"] == 860
    assert compose["criterion_failure_count"] == 0
    assert compose["submultiplicativity_grid"]["cases"] == 2880
    assert compose["submultiplicativity_grid"]["failures"] == 0

    product = results["product_realization"]
    assert product["cases"] == 288
    assert product["replacement_invariance_failure_count"] == 0
    assert product["submultiplicativity_failure_count"] == 0

    blocking = results["temporal_blocking"]
    assert blocking["cases"] == 1920
    assert blocking["rank_failure_count"] == 0
    assert blocking["span_failure_count"] == 0
    assert blocking["behavioural_blocking"]["cases"] == 240
    assert blocking["behavioural_blocking"]["failure_count"] == 0
    assert blocking["dropped_intrablock_witness"]["full_output_rank"] == 4
    assert blocking["dropped_intrablock_witness"]["block_edge_only_rank"] == 3

    regimes = results["regimes"]
    assert regimes["closed_form_failures"] == []
    assert regimes["exact_rank_failures"] == []

    adversarial = results["adversarial"]
    mismatches = {
        entry["label"]: entry["mismatches"]
        for entry in adversarial["output_conventions"] + adversarial["boundary_models"]
        if "label" in entry
    }
    assert mismatches == {
        "next_edge": 224,
        "left_only": 320,
        "full_state": 184,
        "clamped_dirichlet": 192,
    }
    boundary = {
        entry["boundary"]: entry
        for entry in adversarial["boundary_models"]
        if "boundary" in entry
    }
    assert boundary["ring"]["cases"] == 2816
    assert boundary["ring"]["mismatches"] == 0
    assert boundary["reflecting"]["cases"] == 896
    assert boundary["reflecting"]["mismatches"] == 0
    assert boundary["open_fixed_zero"]["mismatches"] == 0

    witnesses = adversarial["named_witnesses"]
    assert witnesses["next_edge_rule90_w3_T0"]["actual_rank"] == 1
    assert witnesses["next_edge_rule90_w3_T0"]["formula_rank"] == 2
    assert witnesses["left_only_rule102_w2_T0"]["actual_rank"] == 1
    assert witnesses["full_state_rule90_w4_T0"]["actual_rank"] == 4
    assert witnesses["clamped_rule90_w4_T1"]["actual_rank"] == 2

    initial = adversarial["initial_state_set"]
    assert initial["named_witness_rule204_w4_T0"]["background_classes"] == 1
    assert initial["named_witness_rule204_w4_T0"]["all_rows_classes"] == 4

    reproduction = results["coord_horizon_reproduction"]
    assert reproduction["exact_match"]
    assert reproduction["count_mismatches"] == {}
    assert reproduction["regime_field_mismatches"] == []


def test_build_results_is_deterministic_on_cheap_sections():
    first = run_all.behavioural_replication()
    second = run_all.behavioural_replication()
    assert first == second
    first_compose = run_all.compose_minimize_replication()
    second_compose = run_all.compose_minimize_replication()
    assert first_compose == second_compose
