"""Tests for the Round-12 cybernetic-criterion lane.

Every test is exact: Boolean / integer / rational arithmetic or SHA-256
comparison over the committed lane artifacts.  The tests re-derive key numbers
with the lane's own code and cross-check the lane's committed
``data/results.json`` against ``manifest.json`` and against the merged
``round12_bench`` data where relevant.
"""

from __future__ import annotations

import csv
import hashlib
import json
import os

import pytest

from experiments.round12_cybernetic import core, criteria, discovery, panel, suffcheck

LANE_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "experiments",
    "round12_cybernetic",
)
REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTS_PATH = os.path.join(LANE_DIR, "data", "results.json")
MANIFEST_PATH = os.path.join(LANE_DIR, "manifest.json")
CLAIMS_PATH = os.path.join(LANE_DIR, "claims.tsv")
BENCH_RESULTS = os.path.join(REPO_ROOT, "experiments", "round12_bench", "data", "results.json")
CLOSURE_MODEL_RESULTS = os.path.join(
    REPO_ROOT, "experiments", "round12_closure_model", "data", "results.json"
)


@pytest.fixture(scope="module")
def results():
    with open(RESULTS_PATH, "r", encoding="utf-8") as fh:
        return json.load(fh)


@pytest.fixture(scope="module")
def manifest():
    with open(MANIFEST_PATH, "r", encoding="utf-8") as fh:
        return json.load(fh)


def sha256_file(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def test_rule_and_background_conventions_exact():
    # canonical ECA bit formula
    assert core.rule_bit(110, 1, 0, 1) == 1
    assert core.rule_bit(184, 1, 1, 1) == 1
    # bitwise ring step equals the literal tuple implementation
    for rule in (110, 54, 184, 30, 90, 0, 255, 204):
        x = 0b10110100111
        n = 11
        assert core.ring_step(x, rule, n) == core.row_to_int(
            core.tuple_step(core.int_to_row(x, n), rule)
        )
    # shift convention: pattern moves right for s > 0
    # cell 0 is leftmost: a pattern at cell 0 moves to cell 1 for s = 1
    assert core.int_to_word(core.shift(core.word_to_int("100"), 1, 3), 3) == "010"
    # Rule-110 ether and Rule-184 alternating background verified by the phase formula
    for word, p, s, rule in (("00010011011111", 14, 10, 110), ("01", 2, 1, 184)):
        w = core.word_to_int(word)
        assert core.ring_step(w, rule, p) == core.shift(w, s, p)
        temporal = p // core.gcd(p, s) if s else 1
        cur = w
        for t in range(temporal):
            assert cur == core.shift(w, (s * t) % p, p)
            cur = core.ring_step(cur, rule, p)
        assert cur == w
    # reflection symmetry metadata (Rule-110 refutation preserved)
    assert core.reflected_rule(110) == 124
    assert not core.reflection_symmetric(110)
    assert core.reflection_symmetric(204)
    assert core.reflection_symmetric(90)


def test_logical_relations_and_verdict_precedence(results):
    logic = results["criteria_logic"]
    assert logic["models_total"] == 64
    assert logic["verdict_functional"] is True
    implications = {tuple(x) for x in logic["implications"]}
    for a, b in (
        ("STRONG", "FIN"),
        ("STRONG", "FF"),
        ("STRONG", "TOT"),
        ("STRONG", "SEP"),
        ("STRONG", "FIX"),
        ("STRONG", "SUFFICIENT"),
        ("SUFFICIENT", "TOT"),
        ("WEAK", "FIN"),
        ("ESC", "FOREIGN"),
        ("FOREIGN", "ESC"),
    ):
        assert (a, b) in implications
    # the predicates are pairwise independent: TOT does not imply SEP
    non_impl = {n["claim"]: n for n in logic["non_implications"]}
    assert "TOT => SEP" in non_impl
    assert "concrete_witness" in non_impl["TOT => SEP"]
    assert "FIN => TOT" in non_impl
    assert "FIX => TOT" in non_impl
    assert logic["implication_count"] == len(logic["implications"])
    assert logic["non_implication_count"] == len(logic["non_implications"])

    # verdict precedence: exclusive and exhaustive for every model
    for bits in [
        dict(zip(criteria.PREDICATES, mask))
        for mask in [
            (True, True, True, True, True, False),
            (True, True, False, True, True, False),
            (True, True, True, True, False, False),
            (True, True, True, True, True, True),
            (False, True, True, True, True, False),
        ]
    ]:
        assert criteria.evaluate_verdict(bits, True) in {
            "strong_closure",
            "weak_closure",
            "hierarchy_bounded",
            "non_closure_foreign",
            "undetermined_within_caps",
        }
    assert criteria.evaluate_verdict(
        {"FIN": True, "FF": True, "TOT": True, "SEP": True, "FIX": True, "ESC": False}, True
    ) == "strong_closure"
    assert criteria.evaluate_verdict(
        {"FIN": True, "FF": True, "TOT": False, "SEP": False, "FIX": True, "ESC": False}, True
    ) == "weak_closure"
    assert criteria.evaluate_verdict(
        {"FIN": False, "FF": True, "TOT": True, "SEP": True, "FIX": True, "ESC": False}, False
    ) == "vacuous"


def test_panel_classification_matches_own_and_bench_data(results):
    rows = {int(r["rule"]): r for r in results["panel_classification"]["rules"]}
    assert sorted(rows) == sorted(list(core.PANEL) + list(core.EXTRA_WITNESS_RULES))
    assert rows[110]["verdict"] == "weak_closure"
    assert rows[54]["verdict"] == "strong_closure"
    assert rows[184]["verdict"] == "strong_closure"
    for rule in (30, 45, 22, 90, 0, 255):
        assert rows[rule]["verdict"] == "vacuous"
        assert rows[rule]["species_total"] == 0
    assert rows[204]["verdict"] == "strong_closure"
    # predicate vectors are consistent with the verdict definition
    for rule, row in rows.items():
        assert row["verdict"] == criteria.evaluate_verdict(
            row["predicates"], row["species_total"] > 0
        )
        assert row["predicates"]["FIN"] or row["species_total"] == 0 or row["predicates"]["ESC"]

    # independent recomputation with this lane's own code
    caps = dict(core.CAPS)
    recomputed = panel.classify_rule(110, caps)
    assert recomputed["verdict"] == rows[110]["verdict"]
    assert recomputed["species_ids"] == rows[110]["species_ids"]
    assert recomputed["record_sha256"] == rows[110]["record_sha256"]
    assert recomputed["predicates"] == rows[110]["predicates"]

    # cross-check against merged bench data (species ids and verdicts)
    if os.path.exists(BENCH_RESULTS):
        with open(BENCH_RESULTS, "r", encoding="utf-8") as fh:
            bench = json.load(fh)
        bench_rows = {int(r["rule"]): r for r in bench["panel_results"]}
        for rule in core.PANEL:
            mine = sorted(rows[rule]["species_ids"])
            theirs = sorted(sp["id"] for sp in bench_rows[rule]["species_records"])
            assert mine == theirs
            assert rows[rule]["verdict"] == bench_rows[rule]["closure"]["status"]


def test_sufficiency_free_flow_and_reproduction(results):
    caps = dict(core.CAPS)
    tot = results["suffcheck"]["totals"]
    assert tot["ff_failures"] == 0
    assert tot["reproduction_failures"] == 0
    assert tot["ff_checks"] > 0
    assert tot["reproduction_checks"] > 0

    ff54 = suffcheck.free_flow_summary(54, caps)
    assert ff54["failures"] == 0
    assert ff54["species_total"] == 4
    # the law holds only at declared alignments: misaligned probes fail
    for cert in ff54["certificates"]:
        assert cert["misaligned_probe"]["law_holds_when_misaligned"] is False
        assert cert["misaligned_probe"]["failures"] > 0

    rep184 = suffcheck.event_driven_reproduction(184, caps)
    assert rep184["failures"] == 0
    assert rep184["blocked_unresolved_rows"] == 0
    assert rep184["checks"] > 0
    statuses = {row["status"] for row in rep184["rows"]}
    assert {"free_passthrough", "annihilation", "emergent_resolved"} <= statuses

    # Rule 110 cannot be predicted: one unresolved row blocks it
    rep110 = suffcheck.event_driven_reproduction(110, caps)
    assert rep110["blocked_unresolved_rows"] == 1


def test_touching_shock_and_separation_holdout(results):
    caps = dict(core.CAPS)
    shock = results["intrinsic_statements"]["rule184_touching_shock"]
    assert shock["declared_separation_table_total"] is True
    assert shock["any_foreign"] is True
    foreign = [w for w in shock["touching_offset_witnesses"] if w["status"] == "foreign"]
    assert len(foreign) == 1
    assert foreign[0]["delta"] == 1
    assert foreign[0]["final_defect_count"] > int(caps["span_max"])
    free = [w for w in shock["touching_offset_witnesses"] if w["delta"] == 3]
    assert free and free[0]["status"] == "free_passthrough"

    sep184 = suffcheck.separation_holdout(184, caps)
    assert sep184["failures"] == 0
    assert sep184["sep_holds_on_declared_keys"] is True
    sep110 = suffcheck.separation_holdout(110, caps)
    assert sep110["failures"] == 1
    failed = [r for r in sep110["rows"] if r.get("ok") is False]
    assert len(failed) == 1
    assert failed[0]["status_declared"] == "unresolved"
    assert failed[0]["status_holdout"] == "foreign"


def test_free_flow_falsifiability_and_misalignment_control(results):
    caps = dict(core.CAPS)
    witness = results["obstruction_instances"]["free_flow_failure_witness"]
    assert len(witness["perturbations"]) == 2
    for pert in witness["perturbations"]:
        assert pert["refuted"] is True
        assert pert["failures"] == pert["checks"] > 0
    # recompute with own code
    res = discovery.closure_for_rule(110, caps)
    sp = res["species_records"][0]
    cert = criteria.free_flow_certificate(sp, 110, caps)
    assert cert["failures"] == 0
    recomputed = criteria.free_flow_failure_witness(sp, 110, caps)
    assert all(p["refuted"] for p in recomputed["perturbations"])


def test_rule90_light_cone_no_species_obstruction(results):
    lc = results["intrinsic_statements"]["rule90_light_cone"]
    assert lc["span_sequence"] == [2 * t + 1 for t in range(16)]
    assert lc["span_sequence_matches"] is True
    assert lc["tuple_simulation_matches"] is True
    assert lc["certificate_accepted"] is False
    assert lc["first_exceeds_span_cap"] == 7
    assert core.CAPS["span_max"] == 14
    # Rule 90 is additive over GF(2): verify A(x XOR y) = A(x) XOR A(y) on a ring
    n = 16
    for x, y in ((0b1011, 0b1101), (0b1111000011110000, 0b1000000000000001)):
        assert core.ring_step(x ^ y, 90, n) == core.ring_step(x, 90, n) ^ core.ring_step(y, 90, n)
    # bounded census: no species on any scanned background within caps
    disc = discovery.discover(90, dict(core.CAPS))
    assert len(disc["species"]) == 0


def test_rule0_rule255_exhaustive_vacuity(results):
    for rule in (0, 255):
        block = results["intrinsic_statements"]["rule0_rule255_exhaustive"][str(rule)]
        assert block["configs_checked"] == 256
        assert block["all_configs_map_to_uniform_in_one_step_and_fixed"] is True
        uniform = 0 if rule == 0 else (1 << 8) - 1
        for x in range(1 << 8):
            y = core.ring_step(x, rule, 8)
            assert y == uniform
            assert core.ring_step(y, rule, 8) == y


def test_generator_analysis_and_naive_obstruction_refuted(results):
    caps = dict(core.CAPS)
    rows = {int(r["rule"]): r for r in results["panel_classification"]["rules"]}
    assert rows[204]["generator_count"] == 1
    assert rows[204]["composite_count"] == 7
    assert rows[54]["generator_count"] == 2
    assert rows[184]["generator_count"] == 4
    assert rows[110]["generator_count"] == 2

    wide = results["obstruction_instances"]["rule54_wider_span_census"]
    assert wide["species_widths"] == sorted(wide["species_widths"])
    assert max(wide["species_widths"]) > int(caps["span_max"])
    assert wide["generator_count"] == 2
    assert wide["obstruction_bounds_vs_span_cap_14"]["escapes"] is True
    assert wide["naive_obstruction_refuted"] is True

    # recompute the decomposition of the widest Rule-54 species with own code
    caps_wide = dict(caps)
    caps_wide["span_max"] = 30
    caps_wide["ring_width_min"] = 128
    res = discovery.closure_for_rule(54, caps_wide, background="00010111")
    gens = criteria.generator_analysis(res["species_records"])
    assert gens["generator_count"] == 2
    assert gens["max_generator_width"] == 6
    assert set(gens["composite_ids"]) == set(wide["decompositions"])

    fam = results["intrinsic_statements"]["rule204_identity_family"]
    assert fam["failures"] == 0
    assert fam["description_with_one_generator_exact"] is True
    assert all(r["rigid_identity"] and r["decomposes_into_k_single_cells"] for r in fam["rows"])


def test_compactness_gap_and_obstruction_bounds(results):
    gap = results["intrinsic_statements"]["compactness_gap"]
    assert gap["strictly_increasing_histories"] == 364
    assert gap["decidable_from_finite_history"] is False
    bounds = criteria.obstruction_bounds(14, [2, 6, 10, 14, 18, 22])
    assert bounds["escapes"] is True
    assert bounds["smallest_escaping_width"] == 18
    inside = criteria.obstruction_bounds(14, [2, 6, 10, 14])
    assert inside["escapes"] is False
    assert inside["finite_description_possible_in_class"] is True


def test_cap_and_background_verdict_flips(results):
    caps = dict(core.CAPS)
    w1 = results["representation_witnesses"]["w1_cap_flip_rule110"]
    assert w1["verdict_flipped"] is True
    assert w1["declared_caps"]["verdict"] == "weak_closure"
    assert w1["collision_horizon_16"]["verdict"] == "strong_closure"
    assert w1["q_max_2"]["verdict"] == "vacuous"
    # recompute the horizon-16 flip with own code
    caps_h = dict(caps)
    caps_h["collision_horizon"] = 16
    assert panel.classify_rule(110, caps_h)["verdict"] == "strong_closure"

    w2 = results["representation_witnesses"]["w2_background_flip_rule54"]
    assert w2["verdict_flipped"] is True
    assert w2["background_0"]["verdict"] == "vacuous"
    assert w2["background_0011"]["verdict"] == "vacuous"
    assert w2["background_00010111"]["verdict"] == "strong_closure"
    assert panel.classify_rule(54, caps, background="0")["verdict"] == "vacuous"
    assert panel.classify_rule(54, caps, background="00010111")["verdict"] == "strong_closure"


def test_reflection_equivalence_witness_and_objective_flip(results):
    w4 = results["representation_witnesses"]["w4_equivalence_reflection_rule204"]
    assert w4["rule_reflection_symmetric"] is True
    assert w4["species_total"] == 8
    assert w4["merged_classes"] == 7
    assert w4["species_count_changed"] is True
    assert len(w4["merged_pairs_or_groups"]) == 1
    assert w4["verdict_changed"] is False
    # asymmetric rules refuse the reflection quotient
    caps = dict(core.CAPS)
    refused = panel.reflection_species_merges(184, caps, background="01")
    assert refused["rule_reflection_symmetric"] is False
    assert refused["reflection_quotient_declared"] is False
    assert refused["species_count_changed"] is False

    w5 = results["representation_witnesses"]["w5_objective_background_selection_rule184"]
    assert w5["selected_background"] == "01"
    rows = {r["word"]: r for r in w5["rows"]}
    assert rows["01"]["velocity_class_count"] == 2
    assert rows["001"]["species_count"] > rows["01"]["species_count"]
    assert rows["001"]["velocity_class_count"] == 1


def test_round11_growth_witness_from_committed_data(results):
    growth = results["round11_growth_witness"]
    assert growth["available"] is True
    if os.path.exists(CLOSURE_MODEL_RESULTS):
        assert growth["source_sha256"] == sha256_file(CLOSURE_MODEL_RESULTS)
    assert growth["input_species_count"] == 7
    assert growth["new_species_count"] == 3
    assert growth["input_max_width"] == 27
    assert growth["new_max_width"] == 38
    assert growth["strict_width_increase"] is True
    assert growth["growth_round_observed"] is True
    assert growth["outcome_counts"] == {
        "annihilation": 96,
        "emergent_resolved": 238,
        "unresolved": 210,
    }
    assert "bounded evidence" in growth["label"]


def test_manifest_hashes_and_results_integrity(results, manifest):
    assert manifest["lane"] == "round12-cybernetic"
    assert manifest["round"] == 12
    assert manifest["results_file"] == "data/results.json"
    assert manifest["command"] == "python3 -m experiments.round12_cybernetic.run_all"
    assert manifest["results_sha256"] == sha256_file(RESULTS_PATH)
    for rel, digest in manifest["source_sha256"].items():
        assert digest is not None, rel
        path = os.path.join(REPO_ROOT, rel)
        assert os.path.exists(path), rel
        assert digest == sha256_file(path), rel
    assert results["lane"] == "round12-cybernetic"
    assert results["round"] == 12
    assert results["checks_summary"]["all_ok"] is True
    assert results["caps"]["p_max"] == 14
    assert results["data_sources"]["closure_model_results"]["sha256"] is not None


def test_no_floating_point_in_results():
    def walk(obj, path=""):
        if isinstance(obj, float):
            raise AssertionError("float found at %s" % path)
        if isinstance(obj, dict):
            for k, v in obj.items():
                walk(v, path + "/" + str(k))
        elif isinstance(obj, list):
            for i, v in enumerate(obj):
                walk(v, path + "/%d" % i)

    with open(RESULTS_PATH, "r", encoding="utf-8") as fh:
        walk(json.load(fh))


def test_claims_tsv_schema_and_coverage():
    with open(CLAIMS_PATH, "r", encoding="utf-8") as fh:
        rows = list(csv.reader(fh, delimiter="\t"))
    header = rows[0]
    assert header == [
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
    body = rows[1:]
    assert len(body) >= 10
    seen = set()
    for row in body:
        assert len(row) == 9, row[0]
        cid, claim, status, evidence, source, assumptions, objection, owner, rnd = row
        assert cid and not cid.startswith("R12")
        assert cid not in seen
        seen.add(cid)
        assert owner == "round12-cybernetic"
        assert rnd == "12"
        assert claim and evidence and source and assumptions and objection
        assert status.split()[0] in {
            "proved",
            "independently",
            "refuted",
            "conjectural",
            "numerically",
        }, status


def test_theorem_register_and_reproduction_section(results):
    theorems = {t["id"]: t for t in results["theorems"]}
    assert set(theorems) == {
        "T1_sufficiency",
        "T2_bounded_obstruction",
        "T3_width_obstruction",
        "T4_compactness_gap",
        "T5_failure_precisions",
        "T6_intrinsic_vs_representation",
        "T7_growth_witness",
    }
    assert theorems["T1_sufficiency"]["label"] == "proved"
    assert theorems["T1_sufficiency"]["machine_check"]["reproduction_failures"] == 0
    assert "H1" in " ".join(theorems["T1_sufficiency"]["hypotheses"])
    assert theorems["T3_width_obstruction"]["refuted_naive_form"]
    assert theorems["T7_growth_witness"]["machine_check"]["growth_round_observed"] is True
    # every theorem carries an explicit label
    for tid, th in theorems.items():
        assert th["label"]
        assert th["statement"]
        assert th["machine_check"] is not None
