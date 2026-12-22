"""Tests for Round-13 lane A1 (`refdom-formalism`)."""

from __future__ import annotations

import hashlib
import itertools
import json
import random
from functools import lru_cache
from pathlib import Path

from experiments.round13_refdom_formalism import core
from experiments.round13_refdom_formalism import formalism as fm
from experiments.round13_refdom_formalism import reclassify
from experiments.round13_refdom_formalism import run_all
from experiments.round13_refdom_formalism import witness

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments/round13_refdom_formalism"
CLAIMS_HEADER = [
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


@lru_cache(maxsize=None)
def _results() -> dict:
    return json.loads((LANE / "data/results.json").read_text(encoding="utf-8"))


@lru_cache(maxsize=None)
def _ether() -> core.BackgroundOrbit:
    return witness.rule110_ether_orbit()


@lru_cache(maxsize=None)
def _witness_cert() -> dict:
    return witness.run_witness_certificate(_ether())


@lru_cache(maxsize=None)
def _reclass() -> dict:
    return reclassify.reclassify_unresolved_entries(orbit=_ether())


def test_manifest_and_results_schema():
    manifest = json.loads((LANE / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["lane"] == "round13_refdom_formalism"
    assert manifest["command"] == "python3 -m experiments.round13_refdom_formalism.run_all"
    assert manifest["results_file"] == "data/results.json"
    raw = (LANE / "data/results.json").read_bytes()
    assert hashlib.sha256(raw).hexdigest() == manifest["results_sha256"]
    assert manifest["parameters"] == _results()["caps"]
    for rel, want in manifest["source_sha256"].items():
        path = ROOT / rel
        assert path.exists(), rel
        assert hashlib.sha256(path.read_bytes()).hexdigest() == want, rel
    res = _results()
    assert res["lane"] == "round13_refdom_formalism"
    assert res["round"] == 13
    assert "exact integer/boolean/rational" in res["evidence_type"]
    assert all(res["expected_checks"].values()), res["expected_checks"]


def test_claims_tsv_schema():
    lines = (LANE / "claims.tsv").read_text(encoding="utf-8").splitlines()
    assert lines[0].split("\t") == CLAIMS_HEADER
    assert len(lines) > 5
    allowed = {
        "proved",
        "independently reproduced",
        "numerically supported",
        "conjectural",
        "refuted",
    }
    for line in lines[1:]:
        cols = line.split("\t")
        assert len(cols) == 9, line
        assert cols[0].isdigit(), cols[0]
        assert cols[2] in allowed, cols[2]
        assert cols[7] == "round13-refdom-formalism", cols[7]
        assert cols[8] == "13", cols[8]
        assert cols[1] and cols[3], line


def test_rule_conventions_and_primitives():
    table = [
        core.rule_bit(110, l, c, h)
        for l in (0, 1)
        for c in (0, 1)
        for h in (0, 1)
    ]
    assert table == [0, 1, 1, 1, 0, 1, 1, 0]
    for x in (0, 1, 5, 13, 27, 109, 255):
        for n in (7, 11):
            if x >> n:
                continue
            row = [(x >> i) & 1 for i in range(n)]
            expected = 0
            for i in range(n):
                b = core.rule_bit(
                    110, row[(i - 1) % n], row[i], row[(i + 1) % n]
                )
                expected |= b << i
            assert core.step_row(x, n, 110) == expected
    # shift convention
    assert core.shift_word("0001", 1) == "1000"
    assert core.shift_row(core.int_from_word("0001"), 1, 4) == core.int_from_word("1000")
    assert core.word_from_int(core.int_from_word("0111", 7), 7) == "0111011"
    assert core.periodic_row(core.int_from_word("0111"), 4, 8) == core.int_from_word(
        "01110111", 8
    )
    canon_small, _ = core.canonical_rotation("00110")
    assert canon_small == "00011"
    assert core.minimal_period_word("0101") == 2
    assert core.signed_shift(10, 14) == -4
    assert core.signed_shift(7, 14) == 7
    assert core.signed_shift(0, 14) == 0


def test_background_census_and_ether():
    orbits = core.enumerate_pure_shift_backgrounds(110, 14)
    assert [o.p for o in orbits] == [1, 4, 8, 9, 14]
    ether = core.select_maximal_period_pure_shift(orbits)
    assert ether.word == "00010011011111"
    assert ether.p == 14
    assert ether.s_raw == 10
    assert ether.s_signed == -4
    assert ether.L == 7
    assert core.minimal_period_word(ether.word) == 14
    val = ether.validate(range(0, 29), witness.WITNESS_RING_SIZE, 0)
    assert val["structure_failures"] == 0
    assert val["phase_formula_failures"] == 0
    assert core.rule_reflection_symmetric(110) is False
    assert core.orbit_reflection_invariant(ether) is False
    comp = _results()["round11_data_comparison"]
    assert comp["ether_word_matches"] is True
    assert comp["ether_canonical_word_matches"] is True
    assert comp["ether_p_matches"] is True
    assert comp["ether_s_matches"] is True
    assert comp["ether_L_matches"] is True


def test_phase_formalism_definitions_and_segmentation():
    ether = _ether()
    p = ether.p
    n = 56
    b0 = ether.phase_background_row(n, 0, 0)
    b2 = ether.phase_background_row(n, 0, 2)
    mask = fm.interval_mask_small(12, 42, n)
    row = (b0 & ~mask) | (b2 & mask)
    seg = fm.phase_core_segmentation(ether, row, n, 0)
    assert len(seg.cores) == 2
    assert sorted(c.phase for c in seg.cores) == [0, 2]
    assert all(i.kind == "simple" for i in seg.interfaces)
    assert sum((i.right_phase - i.left_phase) % p for i in seg.interfaces) % p == 0
    # translation covariance and charge invariance
    base_charges = sorted(i.charge_mod_p for i in seg.interfaces)
    for k in range(p):
        seg_k = fm.phase_core_segmentation(ether, core.shift_row(row, k, n), n, 0)
        assert sorted(c.phase for c in seg_k.cores) == sorted(
            (c.phase + k) % p for c in seg.cores
        )
        assert sorted(i.charge_mod_p for i in seg_k.interfaces) == base_charges
    # minimal phase chain on the same row
    chain = fm.minimal_phase_chain_segmentation(ether, row, n, 0)
    assert chain.wall_count == 2
    assert chain.phase_sequence == [0, 2]
    assert chain.charges["charge_balance_mod_p"] is True
    assert chain.charges["charge_sum_mod_p"] == 0
    morphisms = fm.morphisms_from_segmentation(seg, p)
    assert len(morphisms) == 2
    assert all(m.validate() for m in morphisms)
    assert sorted(m.charge_mod for m in morphisms) == [2, 12]
    patch = fm.segment_spacetime_patch(ether, [row, row], 0, n, stride=1)
    assert len(patch) == 2 and patch[0].cores == seg.cores
    # brute-force verification of the minimal DP under the declared outer-hull model
    orb4 = [o for o in core.enumerate_pure_shift_backgrounds(110, 4) if o.p == 4][0]
    small_n = 8
    rng = random.Random(1)
    for _ in range(8):
        x = rng.getrandbits(small_n)
        for t in (0, 1):
            bgs = [orb4.phase_background_row(small_n, t, phi) for phi in range(orb4.p)]
            diff = x ^ bgs[0]
            support = [i for i in range(small_n) if (diff >> i) & 1]
            if not support:
                brute = 0
            else:
                a, b = support[0], support[-1]
                allowed = []
                for i in range(small_n):
                    if not (a <= i <= b):
                        allowed.append([0])
                    else:
                        allowed.append(
                            [
                                phi
                                for phi in range(orb4.p)
                                if ((bgs[phi] >> i) & 1) == ((x >> i) & 1)
                            ]
                        )
                brute = min(
                    sum(
                        1
                        for i in range(small_n)
                        if assign[i] != assign[(i + 1) % small_n]
                    )
                    for assign in itertools.product(*allowed)
                )
            chain_small = fm.minimal_phase_chain_segmentation(orb4, x, small_n, t)
            assert chain_small.wall_count == brute
            assert chain_small.charges["charge_balance_mod_p"] is True


def test_formalism_definitions_and_small_checks():
    ether = _ether()
    checks = fm.run_small_checks(ether)
    expected_false = {
        "rule_reflection_symmetric",
        "orbit_reflection_invariant",
        "reflection_quotiented",
    }
    for key, value in checks.items():
        if key in ("canonical_rotation_offset", "gauge_invariance"):
            continue
        if key == "phase_formula_recurrence_failures":
            assert value == 0
            continue
        if not isinstance(value, bool):
            continue
        if key in expected_false:
            assert value is False, key
        else:
            assert value is True, key
    assert checks["gauge_invariance"]["spatial_translation_charge_invariant"] is True
    assert checks["gauge_invariance"]["temporal_origin_charge_invariant"] is True
    assert checks["gauge_invariance"]["reflection_quotiented"] is False
    # morphism endpoint compatibility / lift validation
    first = fm.make_morphism("a", 0, 8, 14)
    second = fm.make_morphism("b", 8, 0, 14)
    comp = fm.compose_morphisms(first, second)
    assert comp.source_phase == 0 and comp.target_phase == 0
    assert comp.charge_mod == 0 and comp.charge_lift == 0
    try:
        fm.compose_morphisms(fm.make_morphism("c", 0, 3, 14), fm.make_morphism("d", 4, 0, 14))
        raise AssertionError("incompatible endpoints were not rejected")
    except ValueError:
        pass
    bad = fm.Morphism("bad", 0, 3, 14, charge_lift=4)  # 4 != 3 mod 14
    assert bad.validate() is False
    grammar = fm.rewrite_grammar_checks(ether)
    assert grammar["all_non_negative_valid"] is True
    assert grammar["negative_control_invalid"] is True
    census = fm.assumption_census(ether)
    assert len(census) >= 10
    assert any("no closure theorem" in item["declared"] for item in census)


def test_witness_piecewise_prediction_and_kinematics():
    cert = _witness_cert()
    assert cert["ether"] == {
        "word": "00010011011111",
        "p": 14,
        "s_raw": 10,
        "s_signed": -4,
        "L": 7,
    }
    assert cert["ring_size"] == 1120
    assert cert["horizon"] == 420
    assert cert["initial_diff_cells"] == 11
    assert cert["piecewise_prediction"]["mismatch_rows"] == 0
    assert cert["piecewise_prediction"]["mismatch_cells"] == 0
    assert cert["phase_union_row_failures"] == 0
    assert cert["background_phase_formula_failures"] == 0
    left = cert["piecewise_prediction"]["left_interface"]
    right = cert["piecewise_prediction"]["right_interface"]
    assert left["velocity"] == "-1/2"
    assert (left["v_num"], left["v_den"]) == (-1, 2)
    assert left["endpoint_congruence_failures"] == 0
    assert right["velocity"] == "2/3"
    assert (right["v_num"], right["v_den"]) == (2, 3)
    assert right["endpoint_congruence_failures"] == 0
    assert witness.endpoint_congruence_failures(281, -1, 2, 420) == 0
    assert witness.endpoint_congruence_failures(302, 2, 3, 420) == 0
    assert witness.rational_endpoint_position(281, -1, 2, 420) == 71
    assert witness.rational_endpoint_position(302, 2, 3, 420) == 582
    assert witness.interface_positions(0) == (281, 302)
    assert witness.interface_positions(420) == (71, 582)
    ref = cert["reference_free"]
    assert ref["times_checked"] == 421
    assert ref["core_count_failures"] == 0
    assert ref["core_phase_sequence_failures"] == 0
    assert ref["interface_count_or_kind_failures"] == 0
    assert ref["all_times_have_two_cores_and_two_simple_interfaces"] is True


def test_witness_counts_charges_and_hashes():
    cert = _witness_cert()
    det = cert["defect_detector"]
    assert [s["diff_cells"] for s in det["declared_times"]] == [
        11,
        67,
        123,
        179,
        235,
        291,
    ]
    assert [s["span"] for s in det["declared_times"]] == [
        19,
        117,
        215,
        313,
        411,
        509,
    ]
    assert [s["components"] for s in det["declared_times"]] == [
        5,
        26,
        47,
        68,
        89,
        110,
    ]
    assert det["all_declared_counts_match"] is True
    assert det["span_strictly_grows"] is True
    assert det["bounded_span_window_fails_at_T"] is True
    charges = cert["charges"]
    assert charges["charges"] == [6, 8]
    assert charges["charge_sum_mod_p"] == 0
    assert charges["lift_sum"] == 0
    assert charges["composite_charge_mod_p"] == 0
    assert charges["endpoint_closure"] is True
    assert charges["left"]["charge_mod_p"] == 8
    assert charges["left"]["charge_lift"] == -6
    assert charges["right"]["charge_mod_p"] == 6
    assert charges["right"]["charge_lift"] == 6
    hashes = cert["hashes"]
    assert hashes["prediction_matches_spacetime"] is True
    assert hashes["spacetime_sha256"] == hashes["prediction_spacetime_sha256"]
    assert len(hashes["initial_row_sha256"]) == 64
    assert hashes["initial_row_sha256"] == _results()["witness_certificate"]["hashes"][
        "initial_row_sha256"
    ]


def test_witness_reference_free_vs_biased():
    cert = _witness_cert()
    ref = cert["reference_free"]
    assert ref["unmatched_interface_cell_min"] is not None
    assert ref["unmatched_interface_cell_min"] <= ref["unmatched_interface_cell_max"]
    assert len(ref["declared_time_interface_summaries"]) == len(
        witness.WITNESS_DECLARED_TIMES
    )
    for summary in ref["declared_time_interface_summaries"]:
        assert len(summary["cores"]) == 2
        assert sorted(c["phase"] for c in summary["cores"]) == [0, 8]
        assert len(summary["interfaces"]) == 2
        assert all(i["kind"] == "simple" for i in summary["interfaces"])
        assert sorted(i["charge_mod_p"] for i in summary["interfaces"]) == [6, 8]
    # explicit direct row check at T: two cores, two simple interfaces, every cell in phase 0 or 8
    ether = _ether()
    x0 = witness.witness_initial_row(ether)
    row = x0
    for _ in range(17):
        row = core.step_row(row, 1120, 110)
    seg = fm.phase_core_segmentation(ether, row, 1120, 17)
    assert len(seg.cores) == 2
    assert sorted(c.phase for c in seg.cores) == [0, 8]
    assert len(seg.interfaces) == 2
    assert all(i.kind == "simple" for i in seg.interfaces)
    b0 = ether.phase_background_row(1120, 17, 0)
    b8 = ether.phase_background_row(1120, 17, 8)
    assert ((row ^ b0) & ~(b0 ^ b8)) == 0


def test_round11_reclassification_authentication_and_counts():
    res = _reclass()
    data_path = ROOT / reclassify.RECLASSIFY_CAPS["round11_results_path"]
    want_sha = hashlib.sha256(data_path.read_bytes()).hexdigest()
    assert res["source"]["sha256"] == want_sha
    assert res["source"]["unresolved_entries"] == 210
    assert res["source"]["data_consistency_failures_vs_derived_ether"] == 0
    auth = res["hash_authentication"]
    assert auth["entries_checked"] == 210
    assert auth["all_four_hashes_match_all_entries"] is True
    for key in (
        "initial_row_sha256",
        "final_row_sha256",
        "spacetime_sha256",
        "defect_spacetime_sha256",
    ):
        assert auth["hash_matches"][key] == 210
    assert len(res["entries"]) == 210
    assert all(all(rec["hash_checks"].values()) for rec in res["entries"])
    # pair distribution from the committed data
    pair_counter: dict = {}
    for rec in res["entries"]:
        key = "+".join(rec["species_pair"])
        pair_counter[key] = pair_counter.get(key, 0) + 1
    assert pair_counter == {
        "R110-S05+R110-S03": 42,
        "R110-S06+R110-S03": 42,
        "R110-S07+R110-S03": 42,
        "R110-S08+R110-S03": 42,
        "R110-S08+R110-S04": 42,
    }


def test_round11_reclassification_causes_and_explained_count():
    res = _reclass()
    assert res["cause_counts"] == {
        "bare_shifted_phase_domain": 0,
        "single_shifted_domain_particle_pair": 90,
        "multi_domain_chain_bounded": 42,
        "complex_beyond_wall_cap": 77,
        "no_shifted_domain_core": 1,
    }
    expl = res["explained_by_coexisting_phase_domains"]
    assert expl["count"] == 132
    assert expl["nested_counts"] == {
        "wall_count_le_4": 77,
        "wall_count_le_8": 133,
        "wall_count_le_8_with_nonzero_core": 132,
        "without_wall_cap_all_entries_exact_piecewise": 210,
    }
    dist = res["distributions"]
    assert dist["wall_count"] == {
        "3": 5,
        "4": 72,
        "5": 19,
        "6": 16,
        "7": 16,
        "8": 5,
        "9": 20,
        "10": 15,
        "11": 17,
        "12": 16,
        "13": 6,
        "14": 3,
    }
    assert dist["nonzero_core_count"] == {"0": 1, "1": 90, "2": 60, "3": 59}
    assert dist["interface_kind_totals"] == {
        "simple": 208,
        "third_phase_or_defect": 362,
        "nonmonotone_two_phase": 27,
    }
    assert dist["principal_lift_winding"] == {
        "0": 114,
        "1": 60,
        "-1": 28,
        "-2": 5,
        "2": 2,
        "-3": 1,
    }
    checks = res["exact_checks"]
    assert checks["charge_balance_mod_p_failures"] == 0
    assert checks["all_entries_charge_balanced_mod_p"] is True
    assert checks["principal_lift_winding_total"] == 23
    assert all(rec["charge_balance_mod_p"] for rec in res["entries"])
    assert not any(
        rec["segmentation"]["all_interfaces_simple"] for rec in res["entries"]
    )
    witnesses = res["witnesses"]
    assert witnesses["multi_domain_chain_bounded"]["tag"] == "R110-00137"
    assert witnesses["multi_domain_chain_bounded"]["wall_count"] == 4
    assert witnesses["single_shifted_domain_particle_pair"]["tag"] == "R110-00138"
    assert witnesses["complex_beyond_wall_cap"]["tag"] == "R110-00353"
    assert witnesses["complex_beyond_wall_cap"]["wall_count"] == 12
    assert witnesses["no_shifted_domain_core"]["tag"] == "R110-00468"
    assert witnesses["no_shifted_domain_core"]["wall_count"] == 6
    assert "bare_shifted_phase_domain" not in witnesses
    # committed results file must agree with the live reclassification summary
    stored = _results()["reclassification"]
    assert stored["cause_counts"] == res["cause_counts"]
    assert stored["explained_by_coexisting_phase_domains"]["count"] == 132
