"""Tests for Round-14 lane A3 (panel-org)."""

from __future__ import annotations

import hashlib
import json
from functools import lru_cache
from pathlib import Path

from experiments.round14_panel_org import core
from experiments.round14_panel_org import run_all

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments/round14_panel_org"
PRIOR12 = ROOT / "experiments/round12_panel_closure/data/results.json"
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
STATUS_LABELS = {
    "proved",
    "independently reproduced",
    "numerically supported",
    "conjectural",
    "refuted",
}
EXPECTED_CATEGORIES = {
    110: "unresolved_non_closure",
    54: "dynamically_closed_no_maintenance",
    184: "dynamically_closed_no_maintenance",
    30: "algebraic_only",
    45: "algebraic_only",
    22: "algebraic_only",
    90: "algebraic_only",
    0: "vacuous",
    255: "vacuous",
    170: "dynamically_closed_no_maintenance",
    204: "dynamically_closed_no_maintenance",
    60: "algebraic_only",
    102: "algebraic_only",
}


@lru_cache(maxsize=None)
def _results() -> dict:
    return json.loads((LANE / "data/results.json").read_text(encoding="utf-8"))


@lru_cache(maxsize=None)
def _manifest() -> dict:
    return json.loads((LANE / "manifest.json").read_text(encoding="utf-8"))


@lru_cache(maxsize=None)
def _by_rule() -> dict:
    return {int(r["rule"]): r for r in _results()["panel_results"]}


def test_manifest_and_schema():
    manifest = _manifest()
    results = _results()
    assert manifest["lane"] == "round14_panel_org"
    assert manifest["owner"] == "round14-panel-org"
    assert manifest["round"] == 14
    assert manifest["command"] == "python3 -m experiments.round14_panel_org.run_all"
    assert manifest["test_command"] == (
        "python3 -m pytest -q tests/test_round14_panel_org.py"
    )
    assert manifest["results_file"] == "data/results.json"
    raw = (LANE / "data/results.json").read_bytes()
    assert hashlib.sha256(raw).hexdigest() == manifest["results_sha256"]
    assert len(raw) == manifest["results_bytes"]
    assert set(manifest["source_sha256"]) == set(run_all.SOURCE_FILES)
    for rel, want in manifest["source_sha256"].items():
        path = ROOT / rel
        assert path.exists(), rel
        assert hashlib.sha256(path.read_bytes()).hexdigest() == want, rel
    assert manifest["parameters"]["panel"] == list(core.PANEL)
    assert manifest["parameters"]["caps"] == results["caps"]
    assert results["lane"] == "round14_panel_org"
    assert results["round"] == 14
    assert results["owner"] == "round14-panel-org"
    assert "exact finite Boolean/integer" in results["evidence_type"]
    assert "no floating point" in results["evidence_type"]
    assert [r["rule"] for r in results["panel_results"]] == list(core.PANEL)
    assert set(results["definitions"]["categories"]) == {
        "vacuous",
        "algebraic_only",
        "dynamically_closed_no_maintenance",
        "organizationally_self_maintaining_candidate",
        "unresolved_non_closure",
    }


def test_claims_tsv_schema():
    lines = (LANE / "claims.tsv").read_text(encoding="utf-8").splitlines()
    assert lines[0].split("\t") == CLAIMS_HEADER
    assert 10 <= len(lines) - 1 <= 15
    ids = set()
    statuses = set()
    for line in lines[1:]:
        cols = line.split("\t")
        assert len(cols) == 9, line
        assert cols[0].isdigit(), cols[0]
        ids.add(cols[0])
        assert cols[2] in STATUS_LABELS, cols[2]
        statuses.add(cols[2])
        assert cols[7] == "round14-panel-org"
        assert cols[8] == "14"
        for col in cols:
            assert col.strip() != ""
    assert len(ids) == len(lines) - 1
    assert "proved" in statuses
    assert "independently reproduced" in statuses
    assert "refuted" in statuses


def test_eca_and_background_convention():
    for rule in (110, 54, 184, 30, 90, 0, 255):
        for n in (1, 2, 3, 4):
            for x in range(1 << n):
                assert core.fast_ring_step(x, rule, n) == core.ring_step(x, rule, n)
    assert core.int_to_word(core.shift_int(core.word_to_int("001"), 1, 3), 3) == "100"
    assert core.int_to_word(core.shift_int(core.word_to_int("100"), -1, 3), 3) == "001"
    # Exact rule convention: local truth-table bit.
    assert core.rule_output(110, 1, 0, 0) == (110 >> 4) & 1
    assert core.rule_output(184, 1, 1, 0) == (184 >> 6) & 1


def test_primary_backgrounds():
    rows = _by_rule()
    assert rows[110]["primary_background"]["canonical_word"] == "00010011011111"
    assert rows[110]["primary_background"]["p"] == 14
    assert rows[110]["primary_background"]["L"] == 7
    assert rows[110]["primary_background"]["shift_s"] == 10
    assert rows[110]["primary_background"]["signed_shift"] == -4
    assert rows[184]["primary_background"]["canonical_word"] == "01"
    assert rows[184]["primary_background"]["p"] == 2
    assert rows[54]["primary_background"]["canonical_word"] == "00010111"
    assert rows[54]["primary_background"]["p"] == 8
    assert rows[0]["primary_background"]["canonical_word"] == "0"
    assert rows[255]["primary_background"]["canonical_word"] == "1"
    # Every selected background is an exact pure-shift cycle under our own code.
    for rule, row in rows.items():
        bg = row["primary_background"]
        assert bg["pure_shift"] is True
        x = core.word_to_int(bg["canonical_word"])
        p = int(bg["p"])
        s = int(bg["shift_s"])
        assert core.fast_ring_step(x, rule, p) == core.shift_int(x, s, p)


def test_trivial_vacuity():
    lemma = _results()["lemmas"]["trivial_vacuity_rule0_rule255"]
    assert lemma["total_failures"] == 0
    assert lemma["total_checks"] == 1020
    for row in lemma["rows"]:
        assert row["spatial_species_count"] == 0
        assert row["algebraic_active_count"] == 0
        assert row["classification"] == "vacuous"
    # Independent exhaustive check on widths 1..6.
    for rule, bit in ((0, 0), (255, 1)):
        for n in range(1, 7):
            target = ((1 << n) - 1) if bit else 0
            for x in range(1 << n):
                assert core.fast_ring_step(x, rule, n) == target


def test_algebraic_closure():
    rows = _by_rule()
    assert rows[0]["algebraic"]["final_count"] == 0
    assert rows[255]["algebraic"]["final_count"] == 0
    assert rows[0]["algebraic"]["status"] == "vacuous"
    for rule in (110, 54, 184, 30, 45, 22, 90, 170, 204, 60, 102):
        alg = rows[rule]["algebraic"]
        assert alg["final_count"] == 17
        assert alg["elementary_active_count"] == 4
        assert alg["status"] == "fixed_point_at_width_cap"
        assert alg["fixed_point_at_width_cap"] is True
        assert alg["width_cap_escape_products_total"] > 0
    # Independent recomputation for Rule 30 under the declared caps.
    bg30 = rows[30]["primary_background"]
    bg_rec = core.enumerate_pure_shift_backgrounds(30)["orbits"][0]
    assert bg_rec["canonical_word"] == bg30["canonical_word"]
    alg30 = core.algebraic_closure(30, bg_rec)
    assert alg30["final_species"] == rows[30]["algebraic"]["final_species"]
    assert alg30["final_count"] == 17


def test_prior_species_matches():
    prior = json.loads(PRIOR12.read_text(encoding="utf-8"))
    prior_by_rule = {int(r["rule"]): r for r in prior["panel_results"]}
    results = _results()
    matches = results["prior_comparison"]["species_parameter_matches_vs_round12"]
    for key in ("110", "184", "54"):
        assert matches[key]["exact_multiset_match"] is True
    rows = _by_rule()

    def params(recs):
        return sorted([int(sp["q"]), int(sp["d"]), int(sp["minimal_window_width"])] for sp in recs)

    assert params(rows[110]["discovery"]["species"]) == params(
        prior_by_rule[110]["discovery"]["species"]
    )
    assert params(rows[184]["discovery"]["species"]) == params(
        prior_by_rule[184]["discovery"]["species"]
    )
    witness54 = results["cap_and_gauge_witnesses"][
        "rule54_background_family_general_cycle"
    ]["variant"]
    witness_params = sorted(
        [int(row[1]), int(row[2]), int(row[3])]
        for row in witness54["species_parameters"]
    )
    assert witness_params == params(prior_by_rule[54]["discovery"]["species"])


def test_rule110_and_witnesses():
    rows = _by_rule()
    r110 = rows[110]
    assert r110["classification"]["category"] == "unresolved_non_closure"
    assert r110["dynamic_closure"]["modality"] == "weak_closure_unresolved"
    assert r110["dynamic_closure"]["outcome_totals"] == {"unresolved": 1}
    assert r110["discovery"]["species_count"] == 2
    assert r110["discovery"]["template_verification_failures"] == 0
    assert r110["maintenance"]["candidate_criteria_met"] is False
    assert r110["maintenance"]["perturbation_recovery"]["recovered"] == 0
    assert r110["maintenance"]["deletion_repair"]["recovered"] == 0
    assert r110["maintenance"]["resource_recruitment"]["recruited"] == 0
    w = _results()["cap_and_gauge_witnesses"]
    assert w["rule110_q_max_4"]["verdict_changed"] is True
    assert w["rule110_q_max_4"]["variant"]["species_count"] == 1
    assert (
        w["rule110_q_max_4"]["variant"]["classification"]
        == "dynamically_closed_no_maintenance"
    )
    assert w["rule110_background_zero"]["verdict_changed"] is True
    assert w["rule110_background_zero"]["variant"]["species_count"] == 0
    assert w["rule110_background_zero"]["variant"]["classification"] == "algebraic_only"


def test_rule54_witnesses():
    rows = _by_rule()
    r54 = rows[54]
    assert r54["classification"]["category"] == "dynamically_closed_no_maintenance"
    assert r54["dynamic_closure"]["modality"] == "degenerate_empty_domain"
    assert r54["discovery"]["species_count"] == 4
    w = _results()["cap_and_gauge_witnesses"]
    fam = w["rule54_background_family_general_cycle"]
    assert fam["verdict_changed"] is True
    assert fam["variant"]["species_count"] == 5
    assert fam["variant"]["dynamic_modality"] == "weak_closure_unresolved"
    assert fam["variant"]["classification"] == "unresolved_non_closure"
    assert fam["variant"]["dynamic_outcome_totals"] == {
        "annihilation": 2,
        "resolved_known": 2,
        "unresolved": 4,
    }
    assert w["rule54_general_cycle_seed_len_max_2"]["verdict_changed"] is True
    assert (
        w["rule54_general_cycle_seed_len_max_2"]["variant"]["classification"]
        == "dynamically_closed_no_maintenance"
    )
    refl = w["rule54_reflection_equivalence_general_cycle"]
    assert refl["rule_reflection_symmetric"] is True
    assert refl["species_count_default"] == 5
    assert refl["species_count_under_declared_reflection"] == 3
    assert len(refl["merged_pairs"]) == 2
    # Rule 110 is not reflection symmetric.
    assert rows[110]["symmetry"]["reflected_rule"] == 124
    assert rows[110]["symmetry"]["reflection_symmetric"] is False


def test_rule184_lemma():
    rows = _by_rule()
    r184 = rows[184]
    assert r184["classification"]["category"] == "dynamically_closed_no_maintenance"
    assert r184["dynamic_closure"]["modality"] == "strong_closure"
    assert r184["dynamic_closure"]["outcome_totals"] == {
        "annihilation": 5,
        "resolved_known": 4,
    }
    assert r184["discovery"]["species_count"] == 6
    assert r184["maintenance"]["persistence"]["verified"] is True
    assert r184["maintenance"]["perturbation_recovery"]["recovered"] == 0
    ident = _results()["lemmas"]["affine_and_structural"]["exact_identities"]
    assert ident["rule184_particle_number_conservation"]["failures"] == 0
    assert ident["rule184_particle_number_conservation"]["checks"] == 510
    assert ident["rule184_signed_background_charge"]["failures"] == 0
    assert ident["rule184_signed_background_charge"]["checks"] == 336
    # Independent ring check widths 1..6.
    for n in range(1, 7):
        for x in range(1 << n):
            assert core.fast_ring_step(x, 184, n).bit_count() == x.bit_count()


def test_affine_and_identities():
    lemma = _results()["lemmas"]["affine_and_structural"]
    assert {r["rule"] for r in lemma["affine_rules"]} == {
        0,
        60,
        90,
        102,
        170,
        204,
        255,
    }
    assert {r["rule"] for r in lemma["nonlinear_rules"]} == {
        110,
        54,
        184,
        30,
        45,
        22,
    }
    assert lemma["superposition_failures"] == 0
    assert lemma["superposition_checks"] == 28672
    for name in (
        "rule170_shift_minus1",
        "rule204_identity",
        "rule90_left_xor_right",
    ):
        assert lemma["exact_identities"][name]["failures"] == 0
        assert lemma["exact_identities"][name]["checks"] == 510
    for rule in (170, 204, 90):
        for n in range(1, 6):
            for x in range(1 << n):
                if rule == 170:
                    assert core.fast_ring_step(x, 170, n) == core.shift_int(x, -1, n)
                elif rule == 204:
                    assert core.fast_ring_step(x, 204, n) == x
                else:
                    assert core.fast_ring_step(x, 90, n) == (
                        core.shift_int(x, -1, n) ^ core.shift_int(x, 1, n)
                    )


def test_maintenance_panel():
    rows = _by_rule()
    for rule, row in rows.items():
        m = row["maintenance"]
        assert m["candidate_criteria_met"] is False, rule
        if row["discovery"]["species_count"] == 0:
            assert row["classification"]["category"] in ("vacuous", "algebraic_only")
        else:
            assert m["primary_species_id"] is not None
            for trial_key in (
                "perturbation_recovery",
                "deletion_repair",
                "resource_recruitment",
            ):
                t = m[trial_key]
                assert t["trials"] >= 1
                assert 0 <= t["recovered" if "recovered" in t else "recruited"] <= t["trials"]
            assert m["reproduction"]["heritable_variation_tested"] is False
    counts = _results()["counts"]
    assert counts["organizationally_self_maintaining_candidate_rules"] == []
    assert counts["total_maintenance_trials"]["perturbation"] == 22
    assert counts["total_maintenance_trials"]["deletion"] == 10
    assert counts["total_maintenance_trials"]["resource_recruitment"] == 40


def test_classification_summary():
    rows = _by_rule()
    for rule, category in EXPECTED_CATEGORIES.items():
        assert rows[rule]["classification"]["category"] == category, rule
    counts = _results()["counts"]
    assert counts["rules_total"] == 13
    assert counts["category_counts"] == {
        "algebraic_only": 6,
        "dynamically_closed_no_maintenance": 4,
        "unresolved_non_closure": 1,
        "vacuous": 2,
    }
    assert counts["species_counts_by_rule"] == {
        "110": 2,
        "54": 4,
        "184": 6,
        "30": 0,
        "45": 0,
        "22": 0,
        "90": 0,
        "0": 0,
        "255": 0,
        "170": 8,
        "204": 8,
        "60": 0,
        "102": 0,
    }
    assert counts["total_spatial_species"] == 28
    assert counts["total_template_verification_failures"] == 0
    assert counts["total_background_orbits"] == 5481
    assert counts["total_background_states_enumerated"] == 425958
    # Category separation: identical algebraic status splits across categories.
    assert len({rows[r]["algebraic"]["status"] for r in (110, 54, 30)}) == 1
    assert len({rows[r]["classification"]["category"] for r in (110, 54, 30)}) == 3


def test_counterexamples():
    ces = {c["id"]: c for c in _results()["counterexamples"]}
    assert sorted(ces) == [f"CE{i}" for i in range(1, 10)]
    assert ces["CE1"]["evidence"]["rule"] == 30
    assert ces["CE1"]["evidence"]["spatial_species_count"] == 0
    assert ces["CE1"]["evidence"]["algebraic_final_count"] == 17
    assert ces["CE2"]["evidence"]["rule"] == 110
    assert ces["CE3"]["evidence"]["rule"] == 184
    assert ces["CE3"]["evidence"]["dynamic_outcome_totals"] == {
        "annihilation": 5,
        "resolved_known": 4,
    }
    assert ces["CE7"]["evidence"]["verdict_changed"] is True
    esc = ces["CE8"]["evidence"]["rules"]
    assert esc["110"]["width_cap_escape_products_total"] > 0
    assert esc["0"]["final_count"] == 0


def test_checks_summary():
    checks = _results()["checks_summary"]
    assert checks["fast_ring_step_vs_naive"]["failures"] == 0
    assert checks["fast_ring_step_vs_naive"]["checks"] == 806
    assert checks["fast_ring_step_vs_naive"]["shift_convention_ok"] is True
    assert checks["species_zero_valid_alignments_total"] == 0
    assert checks["species_patch_consistency_failures_total"] == 0
    assert checks["template_verification"]["checks"] == 868
    assert checks["template_verification"]["failures"] == 0
    assert checks["trivial_vacuity"]["failures"] == 0
    assert checks["affine_superposition"]["failures"] == 0
