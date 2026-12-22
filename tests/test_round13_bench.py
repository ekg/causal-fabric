"""Tests for Round-13 lane `bench` (deterministic exact reference-free benchmark)."""

from __future__ import annotations

import csv
import hashlib
import json
from functools import lru_cache
from pathlib import Path

from experiments.round13_bench import core
from experiments.round13_bench import eca

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments/round13_bench"


@lru_cache(maxsize=None)
def _results():
    return core.collect()


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_rule_conventions_and_ring_primitives():
    assert eca.PANEL == (110, 54, 184, 30, 45, 22, 90, 0, 255)
    table110 = [
        eca.rule_output(110, l, c, h) for l in (0, 1) for c in (0, 1) for h in (0, 1)
    ]
    assert table110 == [0, 1, 1, 1, 0, 1, 1, 0]
    for l in (0, 1):
        for c in (0, 1):
            for h in (0, 1):
                assert eca.rule_output(90, l, c, h) == (l ^ h)
                assert eca.rule_output(0, l, c, h) == 0
                assert eca.rule_output(255, l, c, h) == 1
    # shift_s moves right by s.
    assert eca.int_to_word(eca.shift_int(eca.word_to_int("001"), 1, 3), 3) == "100"
    assert eca.int_to_word(eca.shift_int(eca.word_to_int("100"), -1, 3), 3) == "001"
    # Bitwise ring update matches independent tuple implementation.
    for rule in eca.PANEL:
        for n in (1, 4, 5, 7):
            for x in range(1 << n):
                row = [(x >> i) & 1 for i in range(n)]
                expected = eca.tuple_ring_step(row, rule)
                exp_int = sum(b << i for i, b in enumerate(expected))
                assert eca.ring_step_int(x, rule, n, 1) == exp_int
    # ring_runs matches a direct naive scan for every mask on small rings.
    for n in (1, 2, 3, 5, 8):
        for x in range(1 << n):
            bits = [(x >> i) & 1 for i in range(n)]
            if all(bits):
                naive = [(0, n)]
            elif not any(bits):
                naive = []
            else:
                naive = []
                for i in range(n):
                    if bits[i] and not bits[(i - 1) % n]:
                        ln = 0
                        while ln < n and bits[(i + ln) % n]:
                            ln += 1
                        naive.append((i, ln))
                naive.sort()
            assert core.ring_runs(x, n) == naive


def test_census_and_observation_selection():
    res = _results()
    counts = {
        110: 5, 54: 6, 184: 353, 30: 5, 45: 5, 22: 7, 90: 14, 0: 1, 255: 1
    }
    for rule, cnt in counts.items():
        row = res["background_census"][str(rule)]
        assert row["candidate_count"] == cnt
        assert row["failures"] == 0
    assert res["counts"]["census_candidates_total"] == 397
    assert res["counts"]["census_checks_total"] == 61166
    assert res["counts"]["census_failures_total"] == 0
    c110 = eca.pure_shift_census(110, 14)
    ether = next(c for c in c110["candidates"] if c["word"] == "00010011011111")
    assert (ether["p"], ether["s"], ether["signed_s"], ether["temporal_period"]) == (14, 10, -4, 7)
    assert ether["kind"] == "pure_shift"
    c184 = eca.pure_shift_census(184, 4)
    cand01 = next(c for c in c184["candidates"] if c["word"] == "01")
    assert (cand01["p"], cand01["s"], cand01["temporal_period"]) == (2, 1, 2)
    # Observation-fit selection deterministic and weak margins flagged.
    expected = {
        110: "00010011011111",
        54: "00010111",
        184: "01",
        30: "00001111010011",
        45: "00010111",
        22: "0",
        90: "00011010110111",
        0: "0",
        255: "1",
    }
    sel = res["observation_selection"]
    for rule, word in expected.items():
        assert sel[str(rule)]["selected"]["word"] == word
    weak = sorted(int(k) for k, v in sel.items() if v["weak_margin"])
    assert weak == [30, 54, 90]
    again = core.select_primary_background(110, c110, core.OBSERVATION_CAPS)
    assert again["selected"] == sel["110"]["selected"]
    assert again["margin_fraction"] == sel["110"]["margin_fraction"]


def test_background_families_and_contexts():
    res = _results()
    fams = res["background_families"]
    expected_shapes = {
        "110": (3, 19, 112, 14),
        "54": (3, 13, 32, 8),
        "184": (7, 18, 48, 4),
        "30": (3, 17, 56, 14),
        "45": (3, 14, 96, 8),
        "22": (3, 7, 32, 4),
        "90": (3, 18, 168, 14),
        "0": (1, 1, 32, 1),
        "255": (1, 1, 32, 1),
    }
    for rule, shape in expected_shapes.items():
        f = fams[rule]
        assert (f["background_count"], f["track_count"], f["ring_width"], f["Lmin"]) == shape
        for bg in f["backgrounds"]:
            assert f["ring_width"] % bg["p"] == 0
        assert f["Lmin"] == max(bg["p"] for bg in f["backgrounds"])
    assert res["counts"]["background_families_total"] == 27
    assert res["counts"]["family_tracks_total"] == 108
    # Rule 110 family contains the ether and both p<=4 backgrounds.
    words110 = [b["word"] for b in fams["110"]["backgrounds"]]
    assert words110 == ["0", "0111", "00010011011111"]
    assert next(b for b in fams["110"]["backgrounds"] if b["word"] == "00010011011111")["is_primary"]


def test_reference_free_segmentation_and_bruteforce():
    res = _results()
    # Pure background row: one full-ring segment; rotating shifts the phase.
    c = core.pure_shift_census(110, 14)
    sel = core.select_primary_background(110, c, core.OBSERVATION_CAPS)
    fam = core.declared_family(110, c, sel, core.FAMILY_CAPS)
    ctx = core.build_context(110, fam, core.RING_CAPS)
    n = ctx["ring_width"]
    row = core.background_pattern(ctx, 2, 0)
    seg = core.segment_row(row, 0, ctx)
    assert seg["segment_count"] == 1 and seg["interface_count"] == 0
    assert seg["segments"][0]["start"] == 0 and seg["segments"][0]["length"] == n
    assert seg["segments"][0]["background_id"] == "r110_p14_00010011011111_s10"
    assert seg["segments"][0]["phase"] == 0
    for delta in (1, 3, 7):
        seg_rot = core.segment_row(eca.shift_int(row, delta, n), 0, ctx)
        assert seg_rot["segments"][0]["start"] == 0
        assert seg_rot["segments"][0]["phase"] == delta
    # Gauge and brute-force held-out checks record zero failures.
    assert res["gauge_invariance"]["totals"]["checks"] > 1000
    assert res["gauge_invariance"]["totals"]["failures"] == 0
    assert res["heldout_checks"]["bruteforce_segmentation_totals"]["checks"] == 108
    assert res["heldout_checks"]["bruteforce_segmentation_totals"]["failures"] == 0
    # Full-ring canonicalisation witness is exact.
    canon = res["failure_and_aliasing"]["full_ring_canonicalization"]
    assert canon["checks"] == 6 and canon["failures"] == 0
    assert [r["phase"] for r in canon["results"]] == [1, 3, 7]


def test_rule110_shifted_ether_witness():
    res = _results()
    w = res["rule110_shifted_ether_witness"]
    assert w["word"] == "00010011011111"
    assert w["ring_width"] == 1120
    assert w["interval"] == [281, 302]
    assert w["inserted_phase_delta"] == 8
    assert w["diff_counts"] == [11, 67, 123, 179, 235, 291]
    assert w["expected_diff_counts"] == w["diff_counts"]
    assert w["segment_counts"] == [2] * 6
    assert w["interface_counts"] == [2] * 6
    assert w["unresolved_cells"] == [23] * 6
    assert w["ambiguous_cells"] == [0] * 6
    assert w["gap_lengths_by_sample"] == [[10, 13]] * 6
    assert w["charges_by_sample"] == [[6, 8]] * 6
    assert w["left_interface_starts"] == [281, 239, 197, 155, 113, 71]
    assert w["right_interface_starts"] == [303, 359, 415, 471, 527, 583]
    assert w["left_velocity"] == "-1/2" and w["right_velocity"] == "2/3"
    assert w["charge_sum_mod_14"] == 0
    assert w["reference_free"]["segment_count"] == 2
    assert w["reference_free"]["interface_count"] == 2
    assert w["reference_free"]["interface_zone_cells"] == 23
    assert w["reference_free"]["charges"] == [6, 8]
    assert w["checks"] == 54 and w["failures"] == 0
    assert w["heldout_tuple_checks"] == 12 and w["heldout_tuple_failures"] == 0
    cc = w["charge_closure_long_witness"]
    assert cc["p"] == 14 and cc["base_charges"] == [6, 8]
    assert cc["closure_charges"] == [0, 2, 4, 6, 8, 10, 12]
    assert cc["closure_size"] == 7
    assert cc["growth_rounds"] == 2
    assert cc["new_species_per_round"] == [3, 2]
    assert cc["subgroup_size_formula"] == 7
    assert cc["subgroup_formula_verified"] is True
    # Direct independent recomputation of the witness.
    c110 = eca.pure_shift_census(110, 14)
    w_again = core.rule110_shifted_ether_witness(c110, core.WITNESS_CAPS)
    assert w_again["diff_counts"] == w["diff_counts"]
    assert w_again["evidence_sha256"] == w["evidence_sha256"]


def test_charge_bookkeeping_and_ring_additivity():
    res = _results()
    assert res["ring_charge_totals"]["checks"] == 343
    assert res["ring_charge_totals"]["failures"] == 0
    for rule, pr in res["per_rule"].items():
        cr = pr["cost_row"]
        assert cr["ring_charge_failures"] == 0
        assert cr["charge_consistency"]["forest_failures"] == 0
        assert cr["closure_checks"]["charge_additivity_failures"] == 0
    # Rule-110 ether interface charge histogram includes the long-witness charges.
    cr110 = res["per_rule"]["110"]["cost_row"]
    assert cr110["interface_charges"]["r110_p14_00010011011111_s10"] == [1, 6, 7, 8, 13]
    assert cr110["charge_histogram"]["r110_p14_00010011011111_s10:6"] == 1
    assert cr110["charge_histogram"]["r110_p14_00010011011111_s10:8"] == 1
    # Rule-184 declared family produces only cross-background morphisms (charge undefined).
    cr184 = res["per_rule"]["184"]["cost_row"]
    assert cr184["morphism_type_counts"] == {"cross_background": 448}
    assert all(len(cc["base_charges"]) == 0 for cc in cr184["charge_closures"])


def test_closure_iterations_and_monotonicity():
    res = _results()
    assert res["closure_totals"]["failures"] == 0
    expected_track = {
        "110": (36, 1, [22]),
        "54": (121, 3, [45, 36, 16]),
        "184": (256, 2, [155, 10]),
        "30": (20, 1, [12]),
        "45": (169, 2, [83, 51]),
        "22": (49, 1, [11]),
        "90": (49, 2, [21, 16]),
        "0": (0, 0, []),
        "255": (0, 0, []),
    }
    for rule, (size, rounds, new) in expected_track.items():
        tc = res["per_rule"][rule]["track_closure"]
        assert tc["closure_size"] == size
        assert tc["growth_rounds"] == rounds
        assert tc["new_species_per_round"] == new
        assert tc["fixed_point_reached"] is True
        assert tc["history_sizes"][-1] == size
        assert all(tc["history_sizes"][i] <= tc["history_sizes"][i + 1]
                   for i in range(len(tc["history_sizes"]) - 1))
        assert sum(new) == size - tc["base_size"]
    # Charge closure subgroup formula verified for every background.
    for pr in res["per_rule"].values():
        for cc in pr["charge_closures"]:
            assert cc["fixed_point_reached"] is True
            assert cc["subgroup_formula_verified"] is True
            assert len(cc["closure_charges"]) == cc["subgroup_size_formula"]
    # Exact ether charge closures.
    ccs110 = {cc["background_id"]: cc for cc in res["per_rule"]["110"]["charge_closures"]}
    ether_cc = ccs110["r110_p14_00010011011111_s10"]
    assert ether_cc["base_charges"] == [1, 6, 7, 8, 13]
    assert ether_cc["closure_size"] == 14
    assert ether_cc["growth_rounds"] == 2
    assert ether_cc["new_species_per_round"] == [5, 4]


def test_compressed_representation_costs():
    res = _results()
    expected_totals = {
        "110": 27343837,
        "54": 1089,
        "184": 4472322600761,
        "30": 269,
        "45": 2977620873384,
        "22": 72108639,
        "90": 569706677142,
        "0": 1,
        "255": 1,
    }
    for rule, total in expected_totals.items():
        cr = res["per_rule"][rule]["cost_row"]
        ce = cr["compressed_elementary_grammar"]
        assert ce["admissible_decompositions"] == total
        assert ce["alphabet_size"] == cr["track_count"]
        assert ce["sequence_graph_nodes"] == cr["track_count"] * cr["Lmin"]
        assert ce["sequence_graph_edges"] == (
            cr["track_count"] * (cr["Lmin"] - 1) + ce["transition_edges_phase_change"] + cr["track_count"]
        )
        assert cr["nodes"] == ce["sequence_graph_nodes"]
        assert cr["edges"] == ce["sequence_graph_edges"]
        assert cr["templates"] == ce["morphism_templates"]
        assert cr["grammar_edges"] == ce["transition_edges_phase_change"]
        # Independent grammar bit-cost recomputation.
        bits = core.grammar_bits_cost(
            int(rule),
            cr["ring_width"],
            cr["Lmin"],
            ce["alphabet_size"],
            cr["background_count"],
            max(b["p"] for b in res["background_families"][rule]["backgrounds"]),
            ce["transition_edges_phase_change"],
        )
        assert bits == ce["grammar_bits_cost"]
        expected_keys = {
            "nodes", "edges", "templates", "segment_count_total",
            "interface_charges", "base_observed_morphisms",
            "closure_species_count", "closure_growth_rounds",
            "closure_new_species_per_round", "grammar_vs_species",
            "nullspace_dimension_GF2", "seeds_tested", "collisions_detected",
        }
        assert expected_keys.issubset(cr.keys())
    # Enumerated distinct-word counts where the cap allows.
    assert res["per_rule"]["54"]["cost_row"]["compressed_elementary_grammar"]["admissible_distinct_words"] == 619
    assert res["per_rule"]["30"]["cost_row"]["compressed_elementary_grammar"]["admissible_distinct_words"] == 173
    assert res["per_rule"]["0"]["cost_row"]["compressed_elementary_grammar"]["admissible_distinct_words"] == 1
    assert res["per_rule"]["110"]["cost_row"]["compressed_elementary_grammar"]["enumeration_skipped"] is True
    assert res["per_rule"]["54"]["cost_row"]["compressed_elementary_grammar"]["grammar_cheaper_than_all_words_explicit"] is True
    assert res["per_rule"]["30"]["cost_row"]["compressed_elementary_grammar"]["grammar_cheaper_than_all_words_explicit"] is True
    assert res["per_rule"]["0"]["cost_row"]["compressed_elementary_grammar"]["all_words_explicit_bits"] == 32
    # Nullspace dimensions and independent cycle-space formula.
    assert res["nullspace_totals"]["failures"] == 0
    assert res["per_rule"]["110"]["cost_row"]["nullspace_dimension_GF2"] == 19
    assert res["per_rule"]["110"]["cost_row"]["nullspace_rank_GF2"] == 7
    assert res["per_rule"]["184"]["cost_row"]["nullspace_dimension_GF2"] == 225
    assert res["per_rule"]["184"]["cost_row"]["nullspace_rank_GF2"] == 15
    assert res["per_rule"]["0"]["cost_row"]["nullspace_dimension_GF2"] == 0
    for pr in res["per_rule"].values():
        assert pr["cost_row"]["nullspace"]["formula_verified"] is True
    assert res["heldout_checks"]["synthetic_machinery"]["synthetic_decomposition_total"] == 6
    assert res["heldout_checks"]["synthetic_machinery"]["synthetic_bruteforce_total"] == 6
    assert res["heldout_checks"]["synthetic_machinery"]["failures"] == 0


def test_bias_comparison_reference_free_vs_reference_biased():
    res = _results()
    bc = res["bias_comparison"]
    long_w = bc["rule110_shifted_ether"]
    assert long_w["reference_biased_defect_counts"] == [11, 67, 123, 179, 235, 291]
    assert long_w["reference_free_segment_counts"] == [2] * 6
    assert long_w["reference_free_interface_counts"] == [2] * 6
    assert long_w["reference_free_unresolved_cells"] == [23] * 6
    assert long_w["reference_free_charges"] == [[6, 8]] * 6
    rows = bc["pure_phase_shift_rows"]
    assert len(rows) == 43
    for row in rows:
        assert row["reference_biased_defect_cells"] > 0
        assert row["reference_free_interface_count"] == 0
    # 33 of 43 pure phase-shift rows are one full-ring domain; the 10 exceptions
    # are Rule-184 p3/p4 rows ambiguous inside the declared p<=4 family.
    clean = [r for r in rows if r["reference_free_segment_count"] == 1
             and r["reference_free_unresolved_cells"] == 0]
    assert len(clean) == 33
    aliased = [r for r in rows if r not in clean]
    assert len(aliased) == 10
    assert all(r["background_id"].startswith("r184_p") for r in aliased)
    # Rule-110 ether pure phase shifts in the declared delta set.
    ether_rows = {r["delta"]: r for r in rows
                  if r["background_id"].endswith("00010011011111_s10")}
    assert sorted(ether_rows) == [1, 7, 13]
    assert ether_rows[1]["reference_biased_defect_cells"] == 48
    assert ether_rows[7]["reference_biased_defect_cells"] == 64
    assert ether_rows[1]["reference_free_phases"] == [1]
    assert ether_rows[7]["reference_free_phases"] == [7]
    seed_bias = bc["seed_ensemble"]["110"]
    assert seed_bias["reference_background_id"] == "r110_p14_00010011011111_s10"
    assert seed_bias["defect_cells_total"] == 2594
    assert seed_bias["defect_rows"] == 72
    assert seed_bias["false_defect_rows_with_zero_interfaces"] == 42


def test_failure_and_aliasing_cases():
    res = _results()
    fa = res["failure_and_aliasing"]
    amb = fa["caps_and_phase_label_ambiguity"]
    rows = {r["Lmin"]: r for r in amb["rows"]}
    assert sorted(rows) == [1, 2, 4, 7, 14, 28, 40, 56, 84, 112]
    for lmin in (1, 2):
        assert rows[lmin]["interval_row"]["ambiguous_cells"] == 112
        assert rows[lmin]["interval_row"]["resolved_cells"] == 0
        assert rows[lmin]["interval_row"]["segment_count"] == 0
        assert rows[lmin]["pure_row"]["ambiguous_cells"] == 112
    assert rows[4]["interval_row"]["segment_count"] == 11
    assert rows[4]["interval_row"]["phases"] == [0, 2, 8, 12]
    assert rows[4]["interval_row"]["charges"] == [2, 2]
    for lmin in (7, 14, 28):
        assert rows[lmin]["interval_row"]["segment_count"] == 2
        assert rows[lmin]["interval_row"]["phases"] == [0, 8]
        assert rows[lmin]["interval_row"]["charges"] == [6, 8]
        assert rows[lmin]["interval_row"]["ambiguous_cells"] == 0
        assert rows[lmin]["pure_row"]["segment_count"] == 1
    for lmin in (40, 56, 84):
        assert rows[lmin]["interval_row"]["segment_count"] == 1
        assert rows[lmin]["interval_row"]["phases"] == [0]
    assert rows[112]["interval_row"]["resolved_cells"] == 0
    assert rows[112]["interval_row"]["segment_count"] == 0
    assert amb["minimal_period_agreement_max"] == 4
    assert amb["minimal_period_agreement_checks"] == 13
    assert amb["minimal_period_agreement_failures"] == 0
    assert amb["failures"] == 0
    # No-background rules 0 and 255.
    nb = fa["no_background_rules"]
    assert nb["rules"] == [0, 255]
    assert nb["checks"] == 4 and nb["failures"] == 0
    for row in nb["rows"]:
        assert row["track_count"] == 1
        assert row["phase_transitions_possible"] is False
    r0 = nb["rows"][0]
    assert r0["rule"] == 0
    assert r0["rows"]["all_zero"]["segment_count"] == 1
    assert r0["rows"]["all_one"]["unsegmented"] is True
    assert r0["rows"]["single_one_at_center"]["morphism_types"] == ["same_phase_gap"]
    r255 = nb["rows"][1]
    assert r255["rows"]["all_one"]["segment_count"] == 1
    assert r255["rows"]["all_zero"]["unsegmented"] is True
    # Rule-54 0001 block-shift anomaly is not pure-shift representable.
    blk = fa["rule54_block_shift_anomaly"]
    assert blk["pure_shift_at_q1"] is False
    assert blk["block_relation_verified"] is True
    assert blk["cycle_words"] == ["0001", "1011", "0100", "1110"]
    assert blk["in_pure_shift_census"] is False
    assert blk["segmentation_of_cycle_row"]["unsegmented"] is True
    assert blk["segmentation_of_cycle_row"]["resolved_cells"] == 0
    assert blk["checks"] == 3 and blk["failures"] == 0


def test_heldout_and_external_and_determinism():
    res = _results()
    ho = res["heldout_checks"]
    assert ho["tuple_simulation"]["checks"] == 36
    assert ho["tuple_simulation"]["failures"] == 0
    assert ho["synthetic_machinery"]["checks"] == 9
    assert ho["synthetic_machinery"]["failures"] == 0
    ext = res["external_data_comparison"]
    assert ext["failures"] == 0
    assert ext["checks"] == 3
    for comp in ext["comparisons"]:
        assert comp["present"] is True
        assert len(comp["sha256"]) == 64
        assert all(c["ok"] is True for c in comp["comparisons"])
    # Reproducibility: normalizing the in-memory results through JSON equals
    # the committed data/results.json file (when present).
    data_path = LANE / "data/results.json"
    if data_path.exists():
        stored = json.loads(data_path.read_text())
        fresh = json.loads(json.dumps(res, sort_keys=True))
        assert stored == fresh


def test_manifest_hashes_and_claims_schema():
    manifest = json.loads((LANE / "manifest.json").read_text())
    assert manifest["lane"] == "round13_bench"
    assert manifest["owner"] == "round13-bench"
    assert manifest["command"] == "python3 -m experiments.round13_bench.run_all"
    assert manifest["results_file"] == "data/results.json"
    assert manifest["missing_source_files"] == []
    results_path = LANE / "data/results.json"
    assert manifest["results_sha256"] == _sha256(results_path)
    expected_sources = {
        "experiments/round13_bench/__init__.py",
        "experiments/round13_bench/eca.py",
        "experiments/round13_bench/core.py",
        "experiments/round13_bench/run_all.py",
        "experiments/round13_bench/notes.md",
        "experiments/round13_bench/claims.tsv",
        "tests/test_round13_bench.py",
    }
    assert set(manifest["source_sha256"]) == expected_sources
    for rel, sha in manifest["source_sha256"].items():
        path = ROOT / rel
        assert path.exists(), rel
        assert _sha256(path) == sha, rel
    results = json.loads(results_path.read_text())
    assert manifest["counts"] == results["counts"]
    assert manifest["parameters"] == results["caps"]
    # claims.tsv exact 9-column schema.
    with (LANE / "claims.tsv").open(newline="") as fh:
        reader = csv.reader(fh, delimiter="\t")
        rows = list(reader)
    header = rows[0]
    assert header == [
        "id", "claim", "status", "evidence", "source", "assumptions",
        "strongest_objection", "owner", "round",
    ]
    assert len(rows) >= 10
    ids = set()
    allowed = {"proved", "independently reproduced", "numerically supported",
               "conjectural", "refuted"}
    for row in rows[1:]:
        assert len(row) == 9
        assert row[7] == "round13-bench"
        assert row[8] == "13"
        assert row[2] in allowed
        assert row[0] not in ids
        ids.add(row[0])


def test_scope_and_bounded_caps():
    res = _results()
    assert res["lane"] == "round13_bench"
    assert "bounded" in res["evidence_type"]
    assert "no floating point" in res["evidence_type"]
    caps = res["caps"]
    assert caps["census"]["p_max"] == 14
    assert caps["census"]["panel"] == list(eca.PANEL)
    assert caps["family"]["p_family_max"] == 4
    assert caps["witness"]["ring_width"] == 1120
    assert caps["witness"]["horizon"] == 420
    assert caps["closure"]["iteration_cap"] == 16
    assert caps["compression"]["enumeration_cap"] == 4096
    assert res["checks_summary"]["invariant_failures_total"] == 0
    assert res["counts"]["invariant_failures_total"] == 0
    assert res["counts"]["seeds_tested_total"] == 142
    assert res["counts"]["segmentation_samples_total"] == 593
    assert res["counts"]["segment_count_total"] == 2462
    assert res["counts"]["interface_count_total"] == 935
    assert res["counts"]["collisions_detected_total"] == 41
    assert res["counts"]["bias_witness_rows_total"] == 43
