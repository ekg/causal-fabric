"""Tests for Round-14 lane A1 (``org_formalism``).

Covers manifest/schema/claims, deterministic recomputation, exact closure
modalities, spacetime witness evolution and hashes, reaction realization,
organizational predicate vectors and counterexamples, truth-table coverage,
recruitment/reproduction schemas and gauge/identifiability witnesses.
"""

from __future__ import annotations

import ast
import hashlib
import json
from functools import lru_cache
from pathlib import Path

import pytest

from experiments.round14_org_formalism import cases, core, run_all

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments/round14_org_formalism"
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
ALLOWED_STATUSES = {
    "proved",
    "independently reproduced",
    "numerically supported",
    "conjectural",
    "refuted",
}


@lru_cache(maxsize=None)
def _results() -> dict:
    return json.loads((LANE / "data/results.json").read_text(encoding="utf-8"))


@lru_cache(maxsize=None)
def _manifest() -> dict:
    return json.loads((LANE / "manifest.json").read_text(encoding="utf-8"))


@lru_cache(maxsize=None)
def _claims() -> list:
    lines = (LANE / "claims.tsv").read_text(encoding="utf-8").strip().split("\n")
    assert lines[0].split("\t") == CLAIMS_HEADER
    rows = []
    for line in lines[1:]:
        cells = line.split("\t")
        assert len(cells) == 9, line
        rows.append(dict(zip(CLAIMS_HEADER, cells)))
    return rows


# ---------------------------------------------------------------------------
# Schema, manifest, claims, provenance, exactness
# ---------------------------------------------------------------------------


def test_manifest_and_results_schema():
    manifest = _manifest()
    assert manifest["lane"] == "round14_org_formalism"
    assert manifest["owner"] == "round14-org-formalism"
    assert manifest["round"] == 14
    assert manifest["command"] == "python3 -m experiments.round14_org_formalism.run_all"
    assert manifest["test_command"] == "python3 -m pytest -q tests/test_round14_org_formalism.py"
    assert manifest["results_file"] == "data/results.json"
    raw = (LANE / "data/results.json").read_bytes()
    assert hashlib.sha256(raw).hexdigest() == manifest["results_sha256"]
    assert manifest["results_bytes"] == len(raw)
    res = _results()
    assert manifest["parameters"] == res["caps"]
    assert res["lane"] == "round14_org_formalism"
    assert res["owner"] == "round14-org-formalism"
    assert res["round"] == 14
    assert "exact integer" in res["evidence_type"]
    for rel, want in manifest["source_sha256"].items():
        p = ROOT / rel
        assert p.exists(), rel
        assert hashlib.sha256(p.read_bytes()).hexdigest() == want, rel
    for required in (
        "tests/test_round14_org_formalism.py",
        "experiments/round14_org_formalism/notes.md",
        "experiments/round14_org_formalism/claims.tsv",
        "experiments/round14_org_formalism/core.py",
        "experiments/round14_org_formalism/run_all.py",
    ):
        assert required in manifest["source_sha256"]


def test_claims_tsv_schema():
    rows = _claims()
    assert 10 <= len(rows) <= 15
    assert len(rows) == 15
    assert [r["id"] for r in rows] == [f"{i:02d}" for i in range(1, len(rows) + 1)]
    for row in rows:
        assert row["status"] in ALLOWED_STATUSES, row
        assert row["owner"] == "round14-org-formalism"
        assert row["round"] == "14"
        assert row["claim"].strip()
        assert row["evidence"].strip()
        assert row["source"].strip()
        assert row["assumptions"].strip()
        assert row["strongest_objection"].strip()
    assert any(row["status"] == "refuted" for row in rows)


def test_notes_and_scope_statements_present():
    text = (LANE / "notes.md").read_text(encoding="utf-8")
    for needle in (
        "Algebraic closure",
        "Dynamical closure",
        "Organizational closure",
        "PERTURB_RECOVER",
        "REPAIR",
        "RECRUIT",
        "REPRODUCE",
        "MAINTAIN",
        "Gauge / representation / identifiability statement",
        "no biological-agency",
        "Limitations and next step",
    ):
        assert needle in text, needle
    # Explicitly check no claim of actual life/agency/physical constants.
    lowered = text.lower()
    for forbidden in ("is alive", "actual life claim", "proves biological", "completed theory of life"):
        assert forbidden not in lowered


def test_deterministic_recomputation():
    recomputed = json.loads(json.dumps(run_all.build_results(), sort_keys=True))
    assert recomputed == _results()
    again = json.loads(json.dumps(run_all.build_results(), sort_keys=True))
    assert again == recomputed
    assert hashlib.sha256(
        (json.dumps(recomputed, indent=2, sort_keys=True, ensure_ascii=True) + "\n").encode("utf-8")
    ).hexdigest() == _manifest()["results_sha256"]


def test_checks_all_pass():
    res = _results()
    checks = res["checks"]
    assert checks["total"] == len(checks["items"])
    assert checks["total"] >= 80
    assert checks["failures"] == 0
    assert checks["failed_keys"] == []
    assert checks["all_passed"] is True
    assert res["summary"]["checks_total"] == checks["total"]
    assert res["summary"]["checks_failures"] == 0
    assert res["summary"]["all_checks_passed"] is True


def test_formalism_schema_and_axiom_census():
    res = _results()
    formalism = res["formalism"]
    assert set(formalism) == {
        "algebraic_closure",
        "dynamical_closure",
        "organizational_closure",
        "gauge_identifiability",
    }
    alg = formalism["algebraic_closure"]
    assert alg["phi_phase_order"] == ["discover", "collide", "extend", "realize", "minimize"]
    assert "cap_escape" in alg["outcome_classes"]
    assert "unresolved" in alg["outcome_classes"]
    assert "foreign" in alg["outcome_classes"]
    for modality in (
        "strong_closure",
        "weak_closure",
        "round_fixed_point",
        "cap_escape",
        "unresolved",
        "foreign",
    ):
        assert modality in alg["closure_modalities"]
    dyn = formalism["dynamical_closure"]
    assert "background" in " ".join(dyn["witness_fields"])
    assert "event_certificate" in " ".join(dyn["witness_fields"])
    assert "hashes" in " ".join(dyn["witness_fields"])
    org = formalism["organizational_closure"]
    for name in (
        "PERSIST",
        "ALG",
        "REAL",
        "PERTURB_RECOVER",
        "REPAIR",
        "RECRUIT",
        "REPRODUCE",
        "MAINTAIN",
    ):
        assert name in org["predicates"]
    gauge = formalism["gauge_identifiability"]
    assert gauge["intrinsic_vs_declared"]
    assert "declared" in gauge["identifiability_statement"].lower()
    census = res["axiom_census"]
    ids = [entry["id"] for entry in census]
    assert ids == [f"A{i}" for i in range(1, 21)]
    assert all(entry["statement"].strip() and entry["role"].strip() for entry in census)


def test_caps_declared_and_finite():
    caps = _results()["caps"]
    assert caps == _manifest()["parameters"]
    assert caps["truth_table_models"] == 128
    assert caps["deterministic_seed"].startswith("none")
    int_caps = [v for k, v in caps.items() if isinstance(v, int)]
    assert len(int_caps) >= 12
    assert all(v > 0 and v < 10**6 for v in int_caps)
    assert "float" in _results()["evidence_type"]


def test_prior_artifact_provenance():
    res = _results()
    files = res["prior_artifact_provenance"]["files"]
    assert len(files) == 3
    for item in files:
        assert item["exists"] is True
        p = ROOT / item["path"]
        assert p.exists()
        raw = p.read_bytes()
        assert len(raw) == item["bytes"]
        assert hashlib.sha256(raw).hexdigest() == item["sha256"]
        assert item["top_level_keys"]
    align = res["prior_artifact_provenance"]["alignment"]
    assert align["prior_outcomes_subset_of_declared_vocabulary"] is True
    assert align["prior_modalities_covered"] is True
    assert align["round13_cybernetics_has_level2_level3"] is True
    assert align["round13_closure_theory_has_conventions_and_reproduction"] is True


# ---------------------------------------------------------------------------
# Algebraic closure
# ---------------------------------------------------------------------------


def test_closure_cases_and_modalities():
    closure = _results()["closure_cases"]
    expected = {
        "strong_closure": "strong_closure",
        "weak_closure_unresolved": "weak_closure_unresolved",
        "cap_escape": "cap_escape_non_closure",
        "foreign": "foreign_non_closure",
        "hierarchy_bounded": "hierarchy_bounded",
        "vacuous": "vacuous",
    }
    for name, verdict in expected.items():
        assert closure[name]["modalities"]["closure_verdict"] == verdict
    strong = closure["strong_closure"]
    assert strong["orbit"]["rounds_run"] == 2
    assert strong["orbit"]["strict_rounds"] == 1
    assert strong["orbit"]["final_species"] == ["a", "b", "c"]
    assert strong["orbit"]["rounds"][0]["new_species"] == ["c"]
    assert strong["modalities"]["strong_closure"] is True
    assert strong["modalities"]["weak_closure"] is True
    assert strong["modalities"]["round_fixed_point"] is True
    assert strong["repeat_deterministic"] is True
    weak = closure["weak_closure_unresolved"]["modalities"]
    assert weak["weak_closure"] and weak["round_fixed_point"] and not weak["strong_closure"] and weak["unresolved"]
    cap = closure["cap_escape"]
    assert cap["modalities"]["cap_escape"] and not cap["modalities"]["weak_closure"]
    assert cap["orbit"]["rounds"][-1]["cap_escape_witnesses"]
    foreign = closure["foreign"]
    assert foreign["modalities"]["foreign"] and not foreign["modalities"]["weak_closure"]
    assert foreign["orbit"]["rounds"][-1]["foreign_witnesses"][0]["foreign_products"] == ["q"]
    hierarchy = closure["hierarchy_bounded"]
    assert hierarchy["modalities"]["hierarchy_bounded"] and not hierarchy["modalities"]["round_fixed_point"]
    assert hierarchy["orbit"]["orbit_species"] == [["s1"], ["s1", "s2"], ["s1", "s2", "s3"]]
    assert closure["vacuous"]["modalities"]["vacuous"]
    voc = closure["outcome_class_vocabulary"]
    assert voc["all_observed_in_declared_vocabulary"] is True
    assert set(voc["observed_in_cases"]).issubset(set(core.OUTCOME_CLASSES))


def test_realize_hook_separation_and_phi_determinism():
    closure = _results()["closure_cases"]
    sep = closure["realize_hook_separation"]
    assert sep["default_verdict"] == "strong_closure"
    assert sep["default_final_species"] == ["a", "b"]
    assert sep["filtered_verdict"] == "weak_closure_unresolved"
    assert sep["filtered_final_species"] == ["a"]
    assert sep["filtered_realize_rejected"]["rejected"]
    # Independent recomputation of Phi determinism and inflation.
    state = cases.strong_closure_state()
    report = core.phi_iterate(state, max_rounds=5)
    again = core.phi_iterate(state, max_rounds=5)
    assert report["final_species"] == ["a", "b", "c"]
    assert report["deterministic_state_hashes"] == again["deterministic_state_hashes"]
    assert report["modalities"]["strong_closure"] is True
    assert report["inflationary_all_rounds"] is True
    prev = set(report["initial_species"])
    for species_list in report["orbit_species"][1:]:
        assert prev.issubset(set(species_list))
        prev = set(species_list)


# ---------------------------------------------------------------------------
# Dynamical closure and reaction realization
# ---------------------------------------------------------------------------


def test_witness_evolution_hashes_and_event_certificate():
    dupl = _results()["dynamical_cases"]["rule90_duplication"]
    witness = dupl["witness"]
    ev = core.evolve_witness(witness)
    assert ev["rows"] == ["000010000", "000101000"]
    assert ev["initial_sha256"] == witness["hashes"]["initial_sha256"]
    assert ev["final_sha256"] == witness["hashes"]["final_sha256"]
    assert ev["trajectory_sha256"] == witness["hashes"]["trajectory_sha256"]
    verification = core.verify_witness(witness)
    assert verification["verified"] is True
    assert verification["event_certificate"]["verified"] is True
    assert verification["event_certificate"]["covers_start"] is True
    assert verification["event_certificate"]["covers_horizon"] is True
    # Tamper detection.
    tampered = dict(witness)
    tampered["initial_word"] = "000000000"
    assert core.verify_witness(tampered)["verified"] is False
    # Event certificate missing horizon coverage must fail.
    bad_event = dict(witness)
    bad_event["event_certificate"] = {
        "method": "event_interface_checkpoints",
        "events": [{"t": 0, "kind": "x"}],
        "checkpoints": [{"t": 0, "row_word": "000010000"}],
    }
    assert core.verify_witness(bad_event)["event_certificate"]["verified"] is False


def test_pure_shift_background_verification():
    zero = core.verify_pure_shift_background(90, "0", 0, 0, "line", 9, 2)
    assert zero["pure_shift_verified"] is True
    assert zero["temporal_period_L"] == 1
    phase0 = core.verify_pure_shift_background(184, "01", 1, 0, "ring", 16, 4)
    phase1 = core.verify_pure_shift_background(184, "01", 1, 1, "ring", 16, 4)
    assert phase0["pure_shift_verified"] and phase1["pure_shift_verified"]
    assert phase0["minimal_period"] == 2
    assert phase0["temporal_period_L"] == 2


def test_reaction_realization_exact_and_rule0_counterexample():
    dupl = _results()["dynamical_cases"]["rule90_duplication"]
    assert dupl["verification"]["verified"] is True
    assert dupl["verification"]["event_certificate"]["verified"] is True
    assert dupl["realization"]["realized"] is True
    assert dupl["realization"]["decoded_solutions"] == [["X", "X"]]
    assert dupl["realization"]["initial_reconstruction_match"] is True
    rule0 = _results()["dynamical_cases"]["rule0_realization_failure"]
    assert rule0["realization"]["realized"] is False
    assert rule0["realization"]["initial_reconstruction_match"] is True
    assert rule0["realization"]["decoded_solutions"] == [[]]
    vec = rule0["predicate_evaluation"]["predicate_vector"]
    assert vec["ALG"] is True and vec["REAL"] is False


def test_real_without_alg_counterexample():
    vec = _results()["truth_table"]["case_predicate_vectors"]["real_without_alg"]
    assert vec["REAL"] is True
    assert vec["ALG"] is False
    assert vec["MAINTAIN"] is False


def test_rule184_car_counterexamples():
    car = _results()["dynamical_cases"]["rule184_car"]
    vec = car["predicate_evaluation"]["predicate_vector"]
    assert vec["PERSIST"] is True
    assert vec["ALG"] is True and vec["REAL"] is True
    assert vec["ORG_UNIT"] is True
    assert vec["PERTURB_RECOVER"] is False
    assert vec["REPAIR"] is False
    assert vec["MAINTAIN"] is False
    assert car["witness_summary"]["event_certificate"]["verified"] is True
    assert car["witness_summary"]["hashes"]["trajectory_sha256"] == (
        "e23b20298f183ffef722d41dd464470c65a0458bc957bc45aedfb723a20edb85"
    )
    for pert in car["predicate_evaluation"]["predicates"]["PERTURB_RECOVER"]["per_perturbation"]:
        assert pert["witness_verified"] is True
        assert pert["first_return_t"] is None
        assert pert["success"] is False
    for wid in ("flip_car_cell_0", "add_car_cell_8"):
        entry = car["perturbation_witnesses"][wid]
        assert entry["modeled_witness"]["hashes"]["trajectory_sha256"] == entry["trajectory_sha256"]
        assert all(count != 1 for count in entry["row_one_counts"][1:])


# ---------------------------------------------------------------------------
# Organizational predicates
# ---------------------------------------------------------------------------


def test_rule232_perturbation_repair_separation():
    ones = _results()["organization_cases"]["ones_all_ones"]
    cases_map = ones["cases"]
    baseline = cases_map["ones_baseline_single"]["predicate_evaluation"]["predicate_vector"]
    assert all(baseline[p] for p in core.MAINTAIN_REQUIRED)
    assert baseline["MAINTAIN"] is True
    assert baseline["RECRUIT"] is False and baseline["REPRODUCE"] is False
    recover_only = cases_map["ones_recover_no_repair"]["predicate_evaluation"]["predicate_vector"]
    assert recover_only["PERTURB_RECOVER"] is True and recover_only["REPAIR"] is False
    assert recover_only["MAINTAIN"] is False
    repair_only = cases_map["ones_repair_no_recover"]["predicate_evaluation"]["predicate_vector"]
    assert repair_only["REPAIR"] is True and repair_only["PERTURB_RECOVER"] is False
    assert repair_only["MAINTAIN"] is False
    persist_no_alg = cases_map["ones_persist_no_alg"]["predicate_evaluation"]["predicate_vector"]
    assert persist_no_alg["PERSIST"] is True and persist_no_alg["ALG"] is False
    summary = cases_map["ones_baseline_single"]["evidence_summary"]
    assert summary["single_hole_row_one_counts"] == [15, 16, 16, 16, 16]
    assert summary["pair_holes_row_one_counts"] == [14, 14, 14, 14, 14]


def test_maintain_composition_and_non_implications():
    tt = _results()["truth_table"]
    coverage = {entry["implication"]: entry for entry in tt["headline_coverage"]}
    assert coverage["MAINTAIN => REPRODUCE"]["valid"] is False
    assert coverage["MAINTAIN => REPRODUCE"]["concrete_cases"] == ["ones_baseline_single"]
    assert coverage["MAINTAIN => RECRUIT"]["valid"] is False
    assert coverage["ORG_UNIT => MAINTAIN"]["valid"] is False
    assert coverage["PERSIST and ALG and REAL => MAINTAIN"]["valid"] is False
    assert coverage["ORG_UNIT => MAINTAIN"]["concrete_cases"]
    for rhs in ("PERSIST", "ALG", "REAL", "PERTURB_RECOVER", "REPAIR"):
        assert coverage[f"MAINTAIN => {rhs}"]["valid"] is True
    # compose_maintain direct check.
    base = {name: {"truth": True} for name in core.BASE_PREDICATES}
    base["RECRUIT"]["truth"] = False
    base["REPRODUCE"]["truth"] = False
    comp = core.compose_maintain(base)
    assert comp["MAINTAIN"] is True and comp["ORG_UNIT"] is True
    assert comp["excluded_from_maintain"] == ["RECRUIT", "REPRODUCE"]
    base["REPAIR"]["truth"] = False
    comp2 = core.compose_maintain(base)
    assert comp2["MAINTAIN"] is False
    assert comp2["ORG_UNIT"] is True


def test_recruit_uptake_positive_and_negative():
    rec = _results()["organization_cases"]["recruitment"]
    vec = rec["positive_predicate_evaluation"]["predicate_vector"]
    assert vec["RECRUIT"] is True
    assert vec["REAL"] is False and vec["ALG"] is False and vec["MAINTAIN"] is False
    per_req = rec["positive_predicate_evaluation"]["predicates"]["RECRUIT"]["per_requirement"][0]
    assert per_req["success"] is True
    match = per_req["matching_uptake_reactions"][0]
    assert match["consumed_environment_resources"] == ["R"]
    assert match["component_net_gain"] == 1
    for name, variant in rec["negative_variants"].items():
        assert variant["truth"] is False, name
        assert variant["per_requirement"], name


def test_reproduction_heritable_variation_and_duplication_separation():
    repro = _results()["organization_cases"]["reproduction"]
    checks = repro["trace_checks"]
    assert checks["with_heritable_variation"]["COPY"] is True
    assert checks["with_heritable_variation"]["VARIATION_INTRODUCED"] is True
    assert checks["with_heritable_variation"]["VARIATION_INHERITED"] is True
    assert checks["with_heritable_variation"]["REPRODUCE"] is True
    assert checks["mere_duplication_no_variation"]["COPY"] is True
    assert checks["mere_duplication_no_variation"]["REPRODUCE"] is False
    assert checks["variation_not_inherited"]["VARIATION_INTRODUCED"] is True
    assert checks["variation_not_inherited"]["VARIATION_INHERITED"] is False
    assert checks["variation_not_inherited"]["REPRODUCE"] is False
    assert checks["nonviable_offspring"]["COPY"] is False
    assert checks["nonviable_offspring"]["REPRODUCE"] is False
    assert repro["rule90_ca_copy_check"]["COPY"] is True
    assert repro["rule90_ca_copy_check"]["REPRODUCE"] is False
    vec = repro["reproduce_only_evaluation"]["predicate_vector"]
    assert vec["REPRODUCE"] is True
    assert vec["MAINTAIN"] is False and vec["PERSIST"] is False and vec["RECRUIT"] is False
    # Direct recomputation of the schema checker.
    recomputed = core.check_reproduction(repro["schema"], repro["traces"]["with_heritable_variation"])
    assert recomputed["REPRODUCE"] is True
    assert recomputed["issues"] == []
    # Conflict/missing-parent negative controls.
    bad_trace = [
        {"step": 0, "copies": [{"id": "p0", "parent": None, "mark": "m0", "structures": ["X"], "alive": True}]},
        {"step": 1, "copies": [{"id": "c1", "parent": "ghost", "mark": "m1", "structures": ["X"], "alive": True}]},
    ]
    bad = core.check_reproduction(repro["schema"], bad_trace)
    assert bad["REPRODUCE"] is False
    assert any(issue["issue"].startswith("parent") for issue in bad["issues"])


# ---------------------------------------------------------------------------
# Truth table, gauge witnesses, static checks
# ---------------------------------------------------------------------------


def test_truth_table_and_concrete_coverage():
    tt = _results()["truth_table"]
    assert tt["models_total"] == 128
    assert tt["implication_count"] == len(tt["implications"]) == 8
    assert tt["non_implication_count"] == len(tt["non_implications"]) == 64
    assert sorted(map(tuple, tt["implications"])) == sorted(
        [
            ("MAINTAIN", "ALG"),
            ("MAINTAIN", "ORG_UNIT"),
            ("MAINTAIN", "PERSIST"),
            ("MAINTAIN", "PERTURB_RECOVER"),
            ("MAINTAIN", "REAL"),
            ("MAINTAIN", "REPAIR"),
            ("ORG_UNIT", "ALG"),
            ("ORG_UNIT", "REAL"),
        ]
    )
    named = {ni["claim"] for ni in tt["non_implications"]}
    for claim in (
        "ALG => REAL",
        "REAL => ALG",
        "PERSIST => PERTURB_RECOVER",
        "PERTURB_RECOVER => REPAIR",
        "REPAIR => PERTURB_RECOVER",
        "RECRUIT => REAL",
        "REPRODUCE => MAINTAIN",
        "MAINTAIN => REPRODUCE",
        "MAINTAIN => RECRUIT",
    ):
        assert claim in named, claim
    assert tt["uncovered_invalid_headline"] == []
    invalid = [e for e in tt["headline_coverage"] if not e["valid"]]
    assert len(invalid) == 19
    for entry in invalid:
        assert entry["concrete_cases"], entry
        for case_id in entry["concrete_cases"]:
            vector = tt["case_predicate_vectors"][case_id]
            # Recover lhs/rhs from the ledger entry.
            ledger = next(e for e in tt["headline_ledger"] if e["implication"] == entry["implication"])
            assert core._eval_formula(ledger["lhs"], vector)
            assert not core._eval_formula(ledger["rhs"], vector)
    # Independent recomputation of the truth table counts.
    recomputed = core.build_truth_table(run_all.HEADLINE_LEDGER)
    assert recomputed["models_total"] == 128
    assert recomputed["implication_count"] == 8
    assert recomputed["non_implication_count"] == 64
    assert all(not e["valid"] for e in recomputed["headline_ledger"] if e["implication"] in {
        "ALG => REAL",
        "REAL => ALG",
        "PERSIST => PERTURB_RECOVER",
        "PERTURB_RECOVER => REPAIR",
        "REPAIR => PERTURB_RECOVER",
        "RECRUIT => REAL",
        "REPRODUCE => MAINTAIN",
        "MAINTAIN => REPRODUCE",
        "ALG and REAL => MAINTAIN",
    })


def test_gauge_identifiability_witnesses():
    gauge = _results()["gauge_witnesses"]
    tr = gauge["translation"]
    assert tr["translation_commutes"] is True
    assert tr["commutation_failures"] == 0
    assert tr["normalized_hashes_equal"] is True
    assert tr["raw_trajectory_hashes_differ"] is True
    ph = gauge["background_phase"]
    assert ph["phase_rows_shift_related"] is True
    assert ph["phase_relation_failures"] == 0
    assert ph["pure_shift_phase0"]["pure_shift_verified"] is True
    assert ph["pure_shift_phase1"]["pure_shift_verified"] is True
    ro = gauge["readout_sensitivity"]
    assert ro["fine_persist"] is False and ro["coarse_persist"] is True
    assert ro["verdict_changes_with_readout"] is True
    win = gauge["observation_window_sensitivity"]
    assert win["full_window_persist"] is True and win["restricted_window_persist"] is False
    assert win["verdict_changes_with_window"] is True
    assert win["restricted_window_failure_times"] == [4, 5, 6, 7, 8]
    rel = gauge["representation_relabel"]
    assert rel["modalities_equal"] is True
    assert rel["raw_state_hashes_differ"] is True
    dec = gauge["decomposition_sensitivity"]
    assert dec["atomic_alg_truth"] is True and dec["decomposed_alg_truth"] is False
    assert dec["verdict_changes_with_decomposition"] is True


def test_no_sibling_lane_imports_and_stdlib_only():
    for rel in (
        "experiments/round14_org_formalism/core.py",
        "experiments/round14_org_formalism/cases.py",
        "experiments/round14_org_formalism/run_all.py",
    ):
        tree = ast.parse((ROOT / rel).read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    assert not alias.name.startswith("experiments.round1"), (rel, alias.name)
                    assert alias.name not in ("random", "time", "datetime"), (rel, alias.name)
            elif isinstance(node, ast.ImportFrom):
                if node.module:
                    assert not node.module.startswith("experiments.round1"), (rel, node.module)
                    assert node.module not in ("random", "time", "datetime"), (rel, node.module)
    # Lane's exactness convention: no float arithmetic in core/cases/run_all source.
    for rel in (
        "experiments/round14_org_formalism/core.py",
        "experiments/round14_org_formalism/cases.py",
        "experiments/round14_org_formalism/run_all.py",
    ):
        tree = ast.parse((ROOT / rel).read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, float):
                pytest.fail(f"float literal in {rel}: {node.value}")
