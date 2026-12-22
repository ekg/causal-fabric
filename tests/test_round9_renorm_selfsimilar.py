from __future__ import annotations

import csv
import hashlib
import json
from fractions import Fraction
from pathlib import Path

from experiments.round9_renorm_selfsimilar import core

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "experiments/round9_renorm_selfsimilar"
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
    assert core.affine_parts(30) is None
    by_alpha = {"0": [], "1": [], "2": []}
    for rule, (a, b, c), e in rules:
        by_alpha[str(core.alpha_of(a, c))].append(rule)
    assert by_alpha == {
        "0": [0, 51, 204, 255],
        "1": [15, 60, 85, 102, 153, 170, 195, 240],
        "2": [90, 105, 150, 165],
    }
    assert core.affine_parts(90) == ((1, 0, 1), 0)
    assert core.affine_parts(150) == ((1, 1, 1), 0)
    assert core.affine_parts(102) == ((0, 1, 1), 0)
    assert core.affine_parts(170) == ((0, 0, 1), 0)
    # rule convention calibration
    for l in (0, 1):
        for c in (0, 1):
            for h in (0, 1):
                assert core.rule_bit(90, l, c, h) == (l ^ h)
                assert core.rule_bit(102, l, c, h) == (c ^ h)
                assert core.rule_bit(170, l, c, h) == h


def test_frobenius_ring_and_line_exact_scans():
    ring = core.frobenius_ring_checks()
    assert ring["ring_operator_checks"] == 608
    assert ring["ring_operator_failures"] == []
    assert ring["coefficient_checks"] == 128
    assert ring["coefficient_failures"] == []
    line = core.frobenius_line_checks()
    assert line["line_support_checks"] == 112
    assert line["line_support_failures"] == []
    # explicit identity checks: A^{2^k} = a S^{-2^k}+b S^{2^k}+b I on rings
    for rule, (a, b, c), _e in core.affine_rules():
        for N, k in ((4, 1), (8, 2), (17, 4)):
            lhs = core.mat_pow(core.ring_matrix(a, b, c, N), 1 << k)
            rhs = core.naive_shift_power_ring(a, b, c, N, k)
            assert core.rows_equal(lhs, rhs), (rule, N, k)
    # exact k=4 example: 2^4=16; on ring N=16 all shifts collide to identity
    for rule, (a, b, c), _e in core.affine_rules():
        A16 = core.ring_matrix(a, b, c, 16)
        A16_16 = core.mat_pow(A16, 16)
        scalar = (a + b + c) & 1
        expected = [(1 << i) if scalar else 0 for i in range(16)]
        assert A16_16 == expected


def test_frobenius_open_block_anomaly_and_boundary_caveat():
    scan = core.open_block_anomaly_scan()
    assert scan["zero_anomaly_checks"] == 312
    assert scan["zero_anomaly_failures"] == []
    assert scan["two_sided_anomaly_checks"] == 104
    assert scan["two_sided_anomaly_pattern_failures"] == []
    assert scan["two_sided_k1_formula_checks"] == 44
    assert scan["two_sided_k1_formula_failures"] == []
    witnesses = scan["witnesses"]
    assert witnesses["rule90_w4_k1"] == [[0, 0], [3, 3]]
    assert witnesses["rule90_w8_k2"] == [
        [0, 2], [1, 1], [2, 0], [5, 7], [6, 6], [7, 5]
    ]
    assert witnesses["rule170_w4_k1"] == []
    assert witnesses["rule204_w4_k1"] == []
    # anomaly is independent of b and e: all four two-sided rules coincide
    for w, k in ((4, 1), (8, 2), (10, 3)):
        deltas = []
        for a, b, c in ((1, 0, 1), (1, 1, 1)):
            lhs = core.mat_pow(core.open_matrix(a, b, c, w), 1 << k)
            rhs = core.naive_shift_power_open(a, b, c, w, k)
            deltas.append([x ^ y for x, y in zip(lhs, rhs)])
        assert deltas[0] == deltas[1]
    # k=1 proved formula: Delta_1 = diag(1,0,...,0,1) for w=2
    lhs = core.mat_pow(core.open_matrix(1, 0, 1, 2), 2)
    rhs = core.naive_shift_power_open(1, 0, 1, 2, 1)
    delta = [x ^ y for x, y in zip(lhs, rhs)]
    assert delta == [1, 2]  # (0,0) and (1,1)


def test_affine_constant_transport_and_open_boundary_distortion():
    assert core.constant_survival_parity(1, 0, 0) == 1
    assert core.constant_survival_parity(0, 1, 1) == 0
    assert core.effective_constant_after_doubling(1, 0, 0, 1, 1) == 0
    assert core.effective_constant_after_doubling(0, 1, 1, 1, 2) == 1
    mapping = {}
    for rule, (a, b, c), e in core.affine_rules():
        e2 = core.effective_constant_after_doubling(a, b, c, e, 1)
        mapping[rule] = core.rule_of_parts(a, b, c, e2)
    assert mapping[15] == 240
    assert mapping[51] == 204
    assert mapping[85] == 170
    assert mapping[105] == 150
    assert mapping[60] == 60
    assert mapping[165] == 165
    # ring transition factor scan confirms e_eff exactly, and naive e fails
    tf = core.ring_decimation_transition_factor_scan()
    assert tf["state_checks"] == 13888
    assert tf["failures"] == []
    assert tf["fiber_checks"] == 112
    assert tf["fiber_failures"] == []
    assert tf["offset_checks"] == 112
    assert tf["offset_failures"] == []
    assert tf["naive_e_cases_with_mismatch"] == 28
    assert tf["naive_e_state_mismatches"] == 3472
    witness = tf["naive_e_witness"]
    assert witness["rule"] == 15 and witness["N"] == 4 and witness["k"] == 1
    assert witness["effective_constant"] == 0
    assert witness["actual_decimated_state"] != witness["same_constant_prediction"]

    offset = core.open_block_affine_offset_scan()
    assert offset["checks"] == 80
    assert offset["mismatch_count"] == 29
    w = offset["witness_rule195_w4_k1"]
    assert w["rule"] == 195 and w["w"] == 4 and w["k"] == 1
    assert w["open_offset_bits_low_to_high"] == [0, 1, 1, 1]
    assert w["ring_uniform_offset_bits_low_to_high"] == [1, 1, 1, 1]


def test_h5_weak_rank_profile_and_dyadic_defect():
    rank_scan = core.rank_formula_scan()
    assert rank_scan["checks"] == 896
    assert rank_scan["failures"] == []
    # formula independent of b,e within alpha class on declared check grid
    for w, T in ((1, 0), (1, 5), (3, 1), (8, 0), (8, 6)):
        for rule, (a, b, c), _e in core.affine_rules():
            assert core.observability_rank_open(a, b, c, w, T) == min(
                w, (a + c) * T + 2
            )
    defect = core.doubling_defect_scan()
    assert defect["checks"] == 560
    assert defect["failures"] == []
    assert defect["formula_vs_predicate_failures"] == []
    assert defect["direct_rank_checks"] == 1120
    assert defect["direct_rank_failures"] == []
    assert defect["defect_0_witness"]["defect"] == 0
    assert defect["defect_1_witness"]["defect"] == 1
    for rule, (a, b, c), _e in core.affine_rules():
        alpha = a + c
        for w in (1, 2, 4, 8):
            for T in (0, 1, 2, 3):
                expected = 1 if w >= alpha * T + 2 else 0
                assert core.doubling_defect_formula(a, b, c, w, T) == expected
                r1 = core.formula_rank(a, b, c, w, T)
                r2 = core.formula_rank(a, b, c, 2 * w, 2 * T)
                assert Fraction(r1, w) - Fraction(r2, 2 * w) == Fraction(
                    expected, w
                )
    # normalized scaled-profile limit checks
    lim = core.normalized_profile_limit_checks()
    assert lim["checks"] == 656
    assert lim["failures"] == []
    tables = core.scaled_profile_tables()
    assert sorted(tables) == ["1/1", "1/2", "1/4", "2/1"]
    for rho_key, entry in tables.items():
        rho = Fraction(entry["rho_num"], entry["rho_den"])
        for alpha_key, rows in entry["by_alpha"].items():
            alpha = int(alpha_key)
            limit = min(Fraction(1), alpha * rho)
            for row in rows:
                assert row["limit_num"] == limit.numerator
                assert row["limit_den"] == limit.denominator
                assert Fraction(row["normalized_num"], row["normalized_den"]) == Fraction(
                    row["rank"], row["w"]
                )
    # exact finite-scale formula r(w,rho*w)/w = min(1, alpha*rho+2/w)
    for rule, (a, b, c), _e in core.affine_rules():
        alpha = a + c
        for rn, rd in ((1, 4), (1, 2), (1, 1), (2, 1)):
            for k in range(0, 11):
                w = 1 << k
                if (rn * w) % rd:
                    continue
                T = (rn * w) // rd
                r = core.formula_rank(a, b, c, w, T)
                assert Fraction(r, w) == min(
                    Fraction(1), Fraction(alpha * rn, rd) + Fraction(2, w)
                )


def test_h5_strong_ring_decimation_factor_certificate():
    op = core.ring_decimation_operator_scan()
    assert op["checks"] == 352
    assert op["failures"] == []
    # explicit example: Ring Rule 102, N=4, k=1 -> width 2
    a, b, c = 0, 1, 1
    P = core.decimation_rows(4, 1)
    A4_2 = core.mat_pow(core.ring_matrix(a, b, c, 4), 2)
    lhs = core.mat_mul_rows(P, A4_2)
    rhs = core.mat_mul_rows(core.ring_matrix(a, b, c, 2), P)
    assert lhs == rhs
    # state dimension sequence at N=16
    sd = core.ring_state_dimension_sequence()
    assert sd["checks"] == 80
    assert sd["failures"] == []
    assert sd["decimated_widths_N16"] == [16, 8, 4, 2, 1]
    assert sd["state_counts_N16"] == [1 << 16, 1 << 8, 1 << 4, 1 << 2, 1 << 1]
    for row in sd["records"]:
        d = 1 << row["k"]
        assert row["decimated_width"] == 16 // d
        assert row["rank_time_doubled"] == d * row["rank_decimated"]
        assert row["decimated_state_count"] == 1 << row["decimated_width"]
    # transition-table factor scan exact counts and explicit small example
    tf = core.ring_decimation_transition_factor_scan()
    assert tf["state_checks"] == 13888
    assert tf["failures"] == []
    assert tf["fiber_checks"] == 112
    assert tf["fiber_failures"] == []
    assert len(tf["case_records"]) == 112
    # Rule 105 (s=1) loses its affine constant after time doubling
    rec = [
        r for r in tf["case_records"]
        if r["rule"] == 105 and r["N"] == 4 and r["k"] == 1
    ][0]
    assert rec["e_effective"] == 0 and rec["fiber_size"] == 4


def test_within_alpha_distinctions_and_reflection():
    within = core.within_alpha_evidence()
    assert within["reflection_checks"] == 16
    assert within["reflection_failures"] == []
    b1 = within["b_witnesses"]["alpha1_b0_vs_b1"]
    assert b1["b0"]["rank"] == 4 and b1["b1"]["rank"] == 3
    assert b1["b0"]["image_size"] == 16 and b1["b1"]["image_size"] == 8
    b2 = within["b_witnesses"]["alpha2_b0_vs_b1"]
    assert b2["b0"]["rank"] == 2 and b2["b1"]["rank"] == 4
    assert b2["b0"]["fixed_points"] == 1 and b2["b1"]["fixed_points"] == 4
    b0 = within["b_witnesses"]["alpha0_b0_vs_b1"]
    assert b0["b0"]["image_size"] == 1 and b0["b1"]["image_size"] == 8
    e1 = within["e_witnesses"]["alpha1_e0_vs_e1"]
    assert e1["e0"]["fixed_points"] == 2 and e1["e1"]["fixed_points"] == 0
    e2 = within["e_witnesses"]["alpha2_e0_vs_e1"]
    assert e2["e0"]["fixed_points"] == 2 and e2["e1"]["fixed_points"] == 0
    assert e2["e0"]["cycle_counts"] != e2["e1"]["cycle_counts"]
    e0 = within["e_witnesses"]["alpha0_e0_vs_e1"]
    assert e0["e0"]["fixed_points"] == 8 and e0["e1"]["fixed_points"] == 0
    subtypes = {row["rule"]: row for row in within["decimation_subtypes"]}
    assert len(subtypes) == 16
    for row in subtypes.values():
        assert row["rule_after_2step"] == core.rule_of_parts(
            row["a"], row["b"], row["c"], row["e_after_2step"]
        )
    assert {r: subtypes[r]["rule_after_2step"] for r in (15, 51, 85, 105)} == {
        15: 240, 51: 204, 85: 170, 105: 150
    }


def test_refutation_witnesses():
    refs = {row["id"]: row for row in core.refutation_witnesses()}
    assert sorted(refs) == ["RF1", "RF2", "RF3", "RF4", "RF5", "RF6"]
    assert all(row["status"] == "refuted" for row in refs.values())
    assert refs["RF1"]["witness"]["anomaly_support"] == [[0, 0], [3, 3]]
    assert refs["RF2"]["witness"]["effective_constant_after_2steps"] == 0
    assert refs["RF2"]["witness"]["image_rule"] == 240
    assert refs["RF3"]["witness"]["defect"] == 1
    assert refs["RF4"]["witness"]["right_port_retained"] is False
    assert refs["RF5"]["witness"]["b_witness_rule170_vs_102_ringN4"]["b1"]["rank"] == 3
    assert refs["RF6"]["witness"]["ring_width_2_rank"] == 0
    assert refs["RF6"]["witness"]["ring_width_3_rank"] == 2


def test_claims_ledger_header_and_ownership():
    with (BASE / "claims.tsv").open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f, delimiter="\t")
        assert reader.fieldnames == COLUMNS
        rows = list(reader)
    assert len(rows) >= 10
    ids = [row["id"] for row in rows]
    assert len(set(ids)) == len(ids)
    valid_status = {
        "proved", "independently reproduced", "numerically supported",
        "conjectural", "refuted",
    }
    for row in rows:
        assert row["owner"] == "round9-renorm-selfsimilar"
        assert row["round"] == "9"
        assert row["status"] in valid_status
        for col in COLUMNS:
            assert row[col].strip() != ""


def test_results_manifest_hashes_and_counts():
    results = json.loads((BASE / "data/results.json").read_text())
    manifest = json.loads((BASE / "manifest.json").read_text())
    assert manifest["lane"] == "round9_renorm_selfsimilar"
    assert manifest["results_file"] == "data/results.json"
    assert manifest["results_sha256"] == sha256(BASE / "data/results.json")
    assert manifest["command"] == "python3 -m experiments.round9_renorm_selfsimilar.run_all"
    expected_sources = {
        "experiments/round9_renorm_selfsimilar/__init__.py",
        "experiments/round9_renorm_selfsimilar/core.py",
        "experiments/round9_renorm_selfsimilar/run_all.py",
        "experiments/round9_renorm_selfsimilar/notes.md",
        "experiments/round9_renorm_selfsimilar/claims.tsv",
        "tests/test_round9_renorm_selfsimilar.py",
    }
    assert set(manifest["source_sha256"]) == expected_sources
    for rel, want in manifest["source_sha256"].items():
        assert sha256(ROOT / rel) == want, rel
    # committed results are exactly the deterministic run_all output
    assert results == core.run_all()
    s = results["summary"]
    assert s["frobenius_ring_operator_checks"] == 608
    assert s["frobenius_ring_operator_failures"] == 0
    assert s["frobenius_line_support_checks"] == 112
    assert s["frobenius_line_support_failures"] == 0
    assert s["open_zero_anomaly_checks"] == 312
    assert s["open_zero_anomaly_failures"] == 0
    assert s["open_two_sided_anomaly_checks"] == 104
    assert s["open_two_sided_anomaly_pattern_failures"] == 0
    assert s["rank_formula_checks"] == 896
    assert s["rank_formula_failures"] == 0
    assert s["doubling_defect_checks"] == 560
    assert s["doubling_defect_failures"] == 0
    assert s["normalized_limit_checks"] == 656
    assert s["normalized_limit_failures"] == 0
    assert s["ring_decimation_operator_checks"] == 352
    assert s["ring_decimation_operator_failures"] == 0
    assert s["ring_transition_state_checks"] == 13888
    assert s["ring_transition_failures"] == 0
    assert s["state_dimension_checks"] == 80
    assert s["state_dimension_failures"] == 0
    assert s["refutation_count"] == 6
    assert len(results["refutations"]) == 6
