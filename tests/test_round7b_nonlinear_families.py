"""Tests for Round-7B lane 6: nonlinear compressed-prediction candidate families."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from experiments.round7b_nonlinear_families import block_ca as bc
from experiments.round7b_nonlinear_families import checks as ch
from experiments.round7b_nonlinear_families import monoids as mo
from experiments.round7b_nonlinear_families import queries as q
from experiments.round7b_nonlinear_families import rules as rl
from experiments.round7b_nonlinear_families.slp import SLP, periodic_slp

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments/round7b_nonlinear_families"


def test_slp_and_monoid_exactness_battery():
    res = ch.check_slp_monoid_battery()
    assert res["failures"] == 0
    assert res["words_checked"] == 10
    assert res["checks"] == 9864


def test_rule_classification_counts_and_transforms():
    res = ch.check_classification_and_properties()
    assert res["failures"] == 0
    counts = res["counts"]
    assert counts == {
        "affine": 16,
        "monotone": 20,
        "antitone": 20,
        "one_sided_left": 16,
        "one_sided_right": 16,
        "one_sided_union": 28,
        "left_permutive": 16,
        "right_permutive": 16,
        "middle_permutive": 16,
        "number_conserving": 5,
        "nilpotent_order_le_4": 3,
    }
    assert res["lists"]["number_conserving_rules"] == (170, 184, 204, 226, 240)
    assert res["lists"]["one_sided_rules"] == (
        0, 3, 12, 15, 17, 34, 48, 51, 60, 63, 68, 85, 102, 119, 136,
        153, 170, 187, 192, 195, 204, 207, 221, 238, 240, 243, 252, 255,
    )
    assert res["lists"]["self_dual_monotone"] == (170, 204, 232, 240)
    assert res["antitone_input_complement_is_monotone"] is True
    assert res["antitone_output_complement_is_monotone"] is True
    assert res["nilpotence_order_le_4"] == {0: 1, 8: 2, 64: 2}
    # coverage accounting: exact primary algorithm methods
    cov = res["coverage"]
    assert cov["covered_count"] == 54
    assert cov["uncovered_count"] == 202
    assert cov["counts"] == {
        "affine": 15,
        "antitone_majority_reduction": 1,
        "antitone_periodic_local": 6,
        "monotone_chain_maxplus": 4,
        "monotone_local_one_step": 2,
        "monotone_majority_anchor": 1,
        "monotone_range_monoid": 8,
        "nilpotent": 3,
        "one_sided_local_or_reflected": 12,
        "traffic_prefix_max": 2,
        "uncovered_generic_cone": 202,
    }
    assert set(cov["methods"]["uncovered_generic_cone"]) >= {7, 21, 30, 31, 87, 110}


def test_one_sided_and_monotone_family_battery_and_larger_widths():
    small = ch.check_family_battery()
    assert small["failures"] == 0
    assert small["rules_count"] == 58
    assert small["checks"] == 89784
    larger = ch.check_larger_width_selected()
    assert larger["result"]["failures"] == 0
    assert larger["result"]["rules_count"] == 46
    assert larger["result"]["checks"] == 105984


def test_eventual_period_and_nilpotence_witnesses():
    res = ch.check_eventual_period_and_nilpotence_witnesses()
    assert res["failures"] == 0
    assert res["self_dual_majority_232"] is True
    assert res["rule23_reduction_ok"] is True
    assert res["rule23_reduction_checks"] == 372
    rows = {r["rule"]: r for r in res["eventual_period_rows"]}
    assert set(rows) == {1, 5, 19, 51, 55, 95, 127}
    assert rows[1]["transient_q"] == 1 and rows[1]["period_p"] == 2
    assert rows[19]["transient_q"] == 2 and rows[19]["period_p"] == 2
    assert rows[51]["transient_q"] == 0 and rows[51]["period_p"] == 2
    assert all(r["identity_Fq_eq_Fqp_and_Fq1_eq_Fqp1"] for r in rows.values())
    # exact window assignment counts follow (q+p+1)-radius window
    assert rows[1]["window_assignments_checked"] == 512
    assert rows[19]["window_assignments_checked"] == 2048


def test_large_time_and_large_compressed_periodic_rows():
    small = ch.check_large_time_small_rings()
    assert small["failures"] == 0
    assert small["checks"] == 2232
    # only capped affine high-popcount cases are skipped
    assert small["capped_skips"] == 144
    large = ch.check_large_compressed_periodic_rows()
    assert large["failures"] == 0
    assert large["checks"] == 2340
    assert large["capped_skips"] == 36
    p_rows = large["patterns"]
    assert len(p_rows) == 3
    # SLP compression: huge N with small g and small depth
    assert p_rows[1]["N"] == 5 * (1 << 30)
    assert p_rows[1]["g_nodes"] <= 50
    assert p_rows[1]["depth"] <= 50
    assert p_rows[2]["N"] == 7 * (1 << 30)


def test_affine_support_counts_shortcuts_and_cap():
    res = ch.check_affine_support_and_shortcuts()
    assert res["failures"] == 0
    assert res["rule150_T15_support"] == 21
    assert res["rule150_T15_raw_terms"] == 81
    assert res["cap_enforced_T16383_max1000"] == {
        "offsets_is_none": True,
        "raw_terms": 2187,
        "capped": True,
    }
    table = res["support_table"]
    # rules 60, 90, 102 have exactly 2^popcount(T) support for T >= 1
    for rule in (60, 90, 102):
        rows = table[rule]
        for row in rows:
            if row["T"] == 0:
                assert row["support_size"] == 1
            else:
                assert row["support_size"] == 1 << row["popcount"]
                assert row["raw_terms"] == 1 << row["popcount"]
    # rule 150 collisions: T=3 has 9 raw terms but support 5; T=15 81 vs 21
    r150 = {row["T"]: row for row in table[150]}
    assert r150[3]["support_size"] == 5
    assert r150[3]["raw_terms"] == 9
    assert r150[15]["support_size"] == 21
    assert r150[15]["raw_terms"] == 81
    # power-of-two shortcut for all affine rules via direct counter check
    s = SLP.from_word((1, 0, 1, 1, 0))
    eng = q.RulePredictionEngine(s)
    assert eng.predict(150, 2, 1 << 20) in (0, 1)
    assert eng.counters["affine_terms"] == 3  # 3 linear taps of rule 150
    eng2 = q.RulePredictionEngine(s)
    assert eng2.predict(60, 0, (1 << 20) - 1) in (0, 1)
    assert eng2.counters["affine_terms"] == 0  # range shortcut, no point terms


def test_block_ca_families_and_margolus_negative_check():
    res = ch.check_block_ca_battery()
    assert res["failures"] == 0
    assert res["block_bits"] == 3
    assert res["phi"] == (0, 1, 2, 4, 3, 5, 6, 7)
    assert res["phi_affine"] is False
    assert res["pair_bijections_affine"] == {
        "b": 2,
        "num_permutations": 24,
        "num_affine": 24,
        "all_affine": True,
    }
    marg = res["margolus_pair_check"]
    assert marg["num_pair_bijections"] == 24
    assert marg["num_eca_hits"] == 4
    assert marg["eca_rules"] == (51, 204)
    assert res["center_bijection_anf"]["max_anf_degree"] == 2
    assert res["center_bijection_anf"]["nonlinear"] is True
    assert res["additive_equiv_anf"]["max_anf_degree"] == 2
    assert res["additive_equiv_anf"]["nonlinear"] is True
    small = res["small_block_rows"]
    assert small[0]["checks"] == 5376 and small[0]["failures"] == 0
    assert small[1]["checks"] == 36864 and small[1]["failures"] == 0
    huge = res["huge_periodic"]
    assert huge["bit_width"] == 9 * (1 << 18)
    assert huge["checks"] == 96 and huge["failures"] == 0


def test_uncovered_and_permutivity_baseline():
    res = ch.check_uncovered_and_permutivity()
    assert res["failures"] == 0
    assert res["rule30_left_permutive"] is True
    assert res["rule30_affine"] is False
    assert res["rule30_method"] == "uncovered_generic_cone"
    deps = res["rule30_dependency_rows_T_le_4"]
    assert [r["T"] for r in deps] == [1, 2, 3, 4]
    assert all(r["full_window"] for r in deps)
    assert deps[0]["dependency_offsets"] == [-1, 0, 1]
    assert deps[3]["dependency_offsets"] == [-4, -3, -2, -1, 0, 1, 2, 3, 4]
    assert res["generic_cone_checks"] == 3360
    assert res["generic_cone_failures"] == 0
    stats = res["generic_cone_rule30_w4_T3_i0_stats"]
    assert stats == {
        "rule_evals": 8,
        "base_queries": 4,
        "slp_visits": 12,
        "memo_states": 12,
    }


def test_specific_constructive_witnesses():
    # SLP reverse/complement and periodic compression
    s = periodic_slp((1, 0, 1), 8)
    assert s.length == 24
    assert s.expand() == (1, 0, 1) * 8
    assert s.reverse().expand() == tuple(reversed((1, 0, 1) * 8))
    assert s.complement().expand() == tuple(1 - b for b in (1, 0, 1) * 8)
    # Chain rules at T=1 are local; Rule 168 vs 234 complement relation
    slp = SLP.from_word((1, 1, 0, 1, 0, 1, 1))
    eng = q.RulePredictionEngine(slp)
    assert eng.predict(168, 3, 1) == rl.rule_bit(168, slp.point(2)[0], slp.point(3)[0], slp.point(4)[0])
    assert eng.predict(234, 3, 1) == rl.rule_bit(234, slp.point(2)[0], slp.point(3)[0], slp.point(4)[0])
    # Affine support cap raises in query engine when enumeration is capped
    capped_eng = q.RulePredictionEngine(SLP.from_word((1, 0, 1, 1, 0, 1)))
    try:
        capped_eng.predict(150, 0, (1 << 14) - 1)
    except q.AffineEnumerationCapExceeded:
        pass
    else:
        raise AssertionError("expected affine enumeration cap exception")
    # Block additive-equivalent uses 2^popcount(T) block queries
    block_slp = periodic_slp((1, 0, 1, 1, 0, 0), 4)  # 8 blocks of 3 bits
    phi = (0, 1, 2, 4, 3, 5, 6, 7)
    phi_inv = bc.perm_inverse(phi)
    time = 5
    out = bc.additive_equiv_block_query(block_slp, 3, phi, phi_inv, 4, time, max_submasks=4096)
    assert out["submask_count"] == 1 << time.bit_count()
    assert out["block_queries"] == 1 << time.bit_count()
    assert out["bit_queries"] == 3 * (1 << time.bit_count())


def test_committed_results_and_manifest_reproduce_exactly():
    manifest = json.loads((LANE / "data" / "manifest.json").read_text())
    results_path = LANE / "data" / "results.json"
    raw = results_path.read_bytes()
    assert manifest["results_file"] == "results.json"
    assert manifest["results_bytes"] == len(raw)
    assert manifest["results_sha256"] == hashlib.sha256(raw).hexdigest()
    results = json.loads(raw)
    assert results["lane"] == "round7b_nonlinear_families"
    assert results["summary"]["all_checks_zero_failures"] is True
    assert results["summary"]["algorithm_covered_rules"] == 54
    assert results["summary"]["uncovered_rules"] == 202
    assert results["checks"]["family_battery"]["failures"] == 0
    assert results["checks"]["family_battery"]["checks"] == 89784
    assert results["checks"]["larger_width_selected"]["result"]["failures"] == 0
    assert results["checks"]["large_time_small_rings"]["failures"] == 0
    assert results["checks"]["large_compressed_periodic_rows"]["failures"] == 0
    assert results["checks"]["affine_support_shortcuts"]["failures"] == 0
    assert results["checks"]["block_ca"]["failures"] == 0
    assert results["checks"]["uncovered_permutivity"]["failures"] == 0
    assert manifest["parameters"]["large_compressed_repeats"] == 1 << 30
    assert manifest["parameters"]["block_ca_block_bits"] == 3
    # source hashes listed in manifest match current files
    for name, digest in manifest["source_sha256"].items():
        assert hashlib.sha256((LANE / name).read_bytes()).hexdigest() == digest
