"""Tests for the Round-17 Wave-9 audit lane ``round17_tcsf_audit``."""

from __future__ import annotations

import hashlib
import json
from fractions import Fraction
from pathlib import Path

from experiments.round17_tcsf_audit import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments" / "round17_tcsf_audit"
RESULTS_PATH = LANE / "data" / "results.json"
RESULTS = json.loads(RESULTS_PATH.read_text(encoding="utf-8"))
MANIFEST = json.loads((LANE / "manifest.json").read_text(encoding="utf-8"))


def _has_float(obj) -> bool:
    if isinstance(obj, float):
        return True
    if isinstance(obj, dict):
        return any(_has_float(v) for v in obj.values())
    if isinstance(obj, list):
        return any(_has_float(v) for v in obj)
    return False


def test_results_schema_and_manifest_hashes():
    assert RESULTS["lane"] == "round17_tcsf_audit"
    assert RESULTS["owner"] == "round17-tcsf-audit"
    assert RESULTS["round"] == 17
    assert RESULTS["prefix"] == "R17TCSFA-"
    assert RESULTS["command"] == "python3 -m experiments.round17_tcsf_audit.run_all"
    assert RESULTS["test_command"] == "python3 -m pytest -q tests/test_round17_tcsf_audit.py"
    assert MANIFEST["results_file"] == "data/results.json"
    data = RESULTS_PATH.read_bytes()
    assert hashlib.sha256(data).hexdigest() == MANIFEST["results_sha256"]
    assert len(data) == MANIFEST["results_bytes"]
    for name, want in MANIFEST["source_sha256"].items():
        p = ROOT / name
        assert p.exists(), name
        assert hashlib.sha256(p.read_bytes()).hexdigest() == want, name
    assert MANIFEST["claim_count"] == 12
    assert MANIFEST["check_count"] == RESULTS["summary"]["check_count"]
    assert MANIFEST["notes_file"] == "notes.md"
    assert MANIFEST.get("determinism_self_check") is True


def test_claims_schema_and_statuses():
    lines = (LANE / "claims.tsv").read_text(encoding="utf-8").splitlines()
    rows = [line.split("\t") for line in lines]
    assert rows[0] == ["id", "claim", "status", "evidence", "source",
                       "assumptions", "strongest_objection", "owner", "round"]
    assert len(rows) - 1 == 12
    seen = set()
    allowed = {"proved", "independently reproduced", "conjectural",
               "open", "refuted", "numerically supported"}
    for i, r in enumerate(rows[1:], start=1):
        assert len(r) == 9, r[0]
        assert r[0] == "R17TCSFA-%02d" % i
        assert r[0] not in seen
        seen.add(r[0])
        assert r[2] in allowed
        assert r[7] == "round17-tcsf-audit"
        assert r[8] == "17"
        assert all(cell.strip() for cell in r)


def test_hygiene_static_and_results_json():
    assert not _has_float(RESULTS)
    scan = run_all._scan_json(RESULTS)
    assert scan["float_paths"] == []
    assert scan["complex_paths"] == []
    assert scan["fraction_text_paths"] == []
    for rel in ["experiments/round17_tcsf_audit/__init__.py",
                "experiments/round17_tcsf_audit/core.py",
                "experiments/round17_tcsf_audit/sections.py",
                "experiments/round17_tcsf_audit/run_all.py"]:
        res = run_all._scan_ast(ROOT / rel, "experiments.round17_tcsf_audit")
        assert res["ok"], res
        assert not res["float_literals"]
        assert not res["complex_literals"]
        assert not res["forbidden_imports"]
        assert not res["sibling_lane_imports"]
    assert RESULTS["no_substitution_audit"]["all_static_ok"] is True


def test_all_declared_checks_pass():
    checks = RESULTS["checks"]
    assert len(checks) == RESULTS["summary"]["check_count"] == 7
    assert all(c["ok"] for c in checks), [c["name"] for c in checks if not c["ok"]]
    assert RESULTS["summary"]["all_checks_passed"] is True
    assert RESULTS["summary"]["checks_passed"] == 7


def test_deterministic_rebuild_matches_committed_hash():
    rebuilt = run_all.canonical_json(run_all.build_results()) + "\n"
    assert hashlib.sha256(rebuilt.encode("utf-8")).hexdigest() == MANIFEST["results_sha256"]
    assert len(rebuilt.encode("utf-8")) == MANIFEST["results_bytes"]


def test_support_and_exact_profiles_independent():
    for n in (0, 1, 2):
        for kind in ("trivial", "pauli"):
            T, dims = core.make_tensor(n, kind)
            assert dims == (4 ** n,) * 4
            assert core.support_is_graph_form(n, T)["support_equals_graph_form"]
            prof = core.cut_profile_exact(T, dims)
            assert prof == core.profile_formula(n)
            assert core.min_singleton_cut_rank(T, dims) == 4 ** n
            assert core.coefficient_report(T)["all_coefficients_in_pm1"]
    # exact Pauli coefficient counts
    T1, _ = core.make_tensor(1, "pauli")
    c1 = core.coefficient_report(T1)["coefficient_counts"]
    assert c1 == {"-1": 4, "1": 12}
    T2, _ = core.make_tensor(2, "pauli")
    c2 = core.coefficient_report(T2)["coefficient_counts"]
    assert c2 == {"-1": 96, "1": 160}
    # tensor square identities
    for kind in ("trivial", "pauli"):
        T1, _ = core.make_tensor(1, kind)
        T2, _ = core.make_tensor(2, kind)
        assert core.tensor_square(T1)[0] == T2


def test_boxes_gauge_and_counterexamples():
    # n=1 <2>_4 and n=2 <6>_4 boxes certified for both tensors
    for kind in ("trivial", "pauli"):
        T1, d1 = core.make_tensor(1, kind)
        b1 = core.box_certificate(T1, d1, core.subsets_from_triples(core.N1_BOX_TRIPLES))
        assert b1["certified"] and b1["r"] == 2
        assert b1["exact_unit_after_last_leg_scaling"]
        T2, d2 = core.make_tensor(2, kind)
        b2 = core.box_certificate(T2, d2, core.subsets_from_triples(core.N2_BOX_TRIPLES))
        assert b2["certified"] and b2["r"] == 6
        assert b2["exact_unit_after_last_leg_scaling"]
        b3 = core.box_certificate(T2, d2, core.subsets_from_triples(core.COMMITTED_N2_BOX_TRIPLES))
        assert b3["certified"] and b3["r"] == 6
    # repeated-label obstruction
    obs = core.repeated_label_gauge_obstruction()
    assert obs["a_distinct"] and obs["b_distinct"] and not obs["c_distinct"]
    assert obs["pauli_coefficients"] == [-1, 1]
    assert obs["single_D_leg_scaling_exists"] is False
    assert obs["is_matching"] is False
    # extra terms box
    extra = core.extra_terms_box_counterexample()
    assert extra["inside_count"] == 4
    assert extra["matching"] is False
    assert extra["certified"] is False
    # exhaustive n=1 TCS <-> box equivalence
    eq = core.equivalence_check_n1()
    assert all(row["sets_equal"] for row in eq)
    assert [row["num_tcs_subsets"] for row in eq] == [16, 48, 0, 0]
    assert [row["num_valid_boxes"] for row in eq] == [16, 48, 0, 0]
    # n=0
    T0, d0 = core.make_tensor(0, "trivial")
    b0 = core.box_certificate(T0, d0, [[0], [0], [0], [0]])
    assert b0["certified"] and b0["r"] == 1


def test_exact_arithmetic_and_rate_identities():
    arith = core.arithmetic_report()
    comp = arith["comparisons"]
    assert comp["x_gt_3"]["x_gt_3"] is True
    assert comp["x_lt_4"]["x_lt_4"] is True
    assert comp["x_gt_5_2"]["x_gt_5_2"] is True
    assert comp["x_gt_sqrt5"]["x_gt_sqrt5"] is True
    assert comp["x_gt_sqrt6"]["x_gt_sqrt6"] is True
    assert arith["rational_bracket"]["lower_ok"] is True
    assert arith["rational_bracket"]["upper_ok"] is True
    assert arith["cube_identity_9pow3_over_2pow4"] is True
    # exact identity: (729/16) = (9/2^(4/3))^3; check integer powers
    assert 9 ** 3 == 729 and 2 ** 4 == 16
    # binomial squeeze exact integer checks
    binom = core.binomial_entropy_report()
    assert binom["all_exact_checks_passed"] is True
    assert binom["pairs_checked"] == 3321
    for row in binom["specific_exponent_checks"]:
        assert row["upper_ok"] and row["lower_ok"]
    # theta(2) cross-check: (2*3/2^(5/3))^3 = 27/4 = (3/2^(2/3))^3
    # via integer powers: 6^3 / 2^5 = 216/32 = 27/4
    assert Fraction(6 ** 3, 2 ** 5) == Fraction(27, 4)
    assert Fraction(9 ** 3, 2 ** 4) == Fraction(729, 16)


def test_capped_searches_and_maxima():
    # small exact searches (fast)
    res = core.search_tcs(2, 2, 1000)
    assert res["num_solutions_normalised"] == 8 and res["exhaustive"]
    assert res["witness_valid"]
    res3 = core.search_tcs(3, 3, 1000)
    assert res3["num_solutions_normalised"] == 0 and res3["exhaustive"]
    # committed/rebuilt results record the capped m=4 exhaustive searches
    searches = RESULTS["tcs_boxes_gauge_search"]["searches"]
    assert searches["m4_r6"]["nodes"] == 247537
    assert searches["m4_r6"]["node_cap_hit"] is False
    assert searches["m4_r6"]["exhaustive"] is True
    assert searches["m4_r6"]["num_solutions_normalised"] == 10752
    assert searches["m4_r7"]["nodes"] == 247537
    assert searches["m4_r7"]["exhaustive"] is True
    assert searches["m4_r7"]["num_solutions_normalised"] == 0
    assert RESULTS["tcs_boxes_gauge_search"]["maxima_M_m"] == {
        "m0": 1, "m1": 1, "m2": 2, "m3": 2, "m4": 6,
    }
    # independently validate the n=2 witness as a TCS set in F_2^4
    assert core.is_tcs(4, core.N2_BOX_TRIPLES)
    assert core.is_tcs(4, core.COMMITTED_N2_BOX_TRIPLES)
    assert not core.is_tcs(4, core.N2_BOX_TRIPLES[:5] + [(3, 3, 0)])
    assert core.subset_monotonicity_witness()["full_is_tcs"] is True


def test_verdict_registers_and_provenance():
    verdicts = RESULTS["verdict_ledger"]
    assert len(verdicts) == 12
    statuses = {v["status"] for v in verdicts}
    assert {"confirmed", "qualified", "open"} <= statuses
    assert statuses <= {"confirmed", "qualified", "refuted", "open"}
    assert all(v["status"] == "open" for v in verdicts if v["id"] == "V12")
    assert len(RESULTS["attempted_overclaims_refuted"]) == 5
    assert all(v["status"] == "refuted" for v in RESULTS["attempted_overclaims_refuted"])
    assert len(RESULTS["discrepancy_register"]) >= 11
    assert len(RESULTS["qualification_register"]) >= 9
    assert len(RESULTS["open_risk_register"]) >= 8
    assert len(RESULTS["open_ledger"]) >= 6
    bracket = RESULTS["subrank_vs_Q_tilde"]["coherent_bracket"]
    assert bracket["upper_imported_not_kleinberg"] is True
    assert bracket["exact_Q_tilde_open"] is True
    keys = {s["key"] for s in RESULTS["sources"]["primary"]}
    assert {"KLEINBERG16", "BCCGNU17", "KSS18", "PEBBODY18",
            "CVZ_UNIV", "CVZ_GRAPH", "STR88"} <= keys
    for s in RESULTS["sources"]["primary"]:
        for q in s.get("verified_statements", []):
            assert len(q["quote_sha256"]) == 64
    assert RESULTS["startup_web_search"]["performed_before_any_lane_edit"] is True
