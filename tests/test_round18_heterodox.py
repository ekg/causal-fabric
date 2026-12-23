"""Lane-local tests for the Round-18 heterodox audit lane.

Run only this file:
    python3 -m pytest -q tests/test_round18_heterodox.py

Tests verify committed results/manifest consistency, hashes, claims schema,
static hygiene, and re-run the lightweight exact counterexamples and the
deterministic check suite (the whole lane runs in well under a second).
"""

from __future__ import annotations

import ast
import csv
import hashlib
import json
from fractions import Fraction
from pathlib import Path

import pytest

from experiments.round18_heterodox import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE_DIR = ROOT / "experiments" / "round18_heterodox"
RESULTS = LANE_DIR / "data" / "results.json"
MANIFEST = LANE_DIR / "manifest.json"
CLAIMS = LANE_DIR / "claims.tsv"


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def load_results():
    return json.loads(RESULTS.read_text(encoding="utf-8"))


def load_manifest():
    return json.loads(MANIFEST.read_text(encoding="utf-8"))


def _has_float(obj) -> bool:
    if isinstance(obj, float):
        return True
    if isinstance(obj, dict):
        return any(_has_float(v) for v in obj.values())
    if isinstance(obj, list):
        return any(_has_float(v) for v in obj)
    return False


def test_committed_results_and_manifest():
    res = load_results()
    man = load_manifest()
    assert res["lane"] == sections.LANE == "round18_heterodox"
    assert res["owner"] == sections.OWNER == "round18-heterodox"
    assert res["prefix"] == sections.PREFIX == "R18HET-"
    assert res["round"] == 18
    assert res["audited_base"] == sections.AUDITED_BASE == "fe1be4a"
    assert res["audited_head"] == sections.AUDITED_HEAD == "fe1be4a"
    assert res["check_count"] == len(res["checks"]) == 22
    assert res["failed_checks"] == []
    assert all(c["ok"] for c in res["checks"])
    assert len({c["id"] for c in res["checks"]}) == 22
    # manifest bindings
    assert man["results_sha256"] == sha256_file(RESULTS)
    assert man["results_bytes"] == RESULTS.stat().st_size
    assert man["check_count"] == res["check_count"]
    assert man["failed_checks"] == []
    assert man["lane"] == sections.LANE
    assert man["owner"] == sections.OWNER
    assert man["prefix"] == sections.PREFIX
    assert man["round"] == 18
    assert man["audited_base"] == sections.AUDITED_BASE
    with CLAIMS.open(encoding="utf-8") as fh:
        n_claims = sum(1 for line in fh if line.strip()) - 1
    assert man["claim_count"] == n_claims == 18
    # verdict ledger
    vl = res["verdict_ledger"]
    assert vl["total"] == len(vl["entries"]) == 23
    assert vl["counts"] == man["verdict_counts"]
    assert sum(vl["counts"].values()) == 23
    assert "refuted" not in vl["counts"]
    # structured registers
    assert len(res["definitions_audit"]) >= 6
    assert len(res["hidden_assumptions"]) >= 6
    assert len(res["conflation_risks"]) >= 6
    assert len(res["critique_items"]) >= 6
    assert len(res["redirected_questions"]) >= 6
    assert len(res["campaign_classification"]) == 6
    assert len(res["primary_sources"]) >= 4
    assert len(res["novelty_verdicts"]) >= 4
    assert len(res["residual_risks"]) >= 5
    assert res["startup_web_search"]["search_response_id"] == "my0rr66j0gdjzk"
    # CA check numbers stored
    ca = res["exact_computations"]["ca_static_causal"]
    assert ca["cuts_checked"] == 1022
    assert ca["lambda_profiles_every_cut_equal"] is True
    assert ca["tensors_distinct"] is True
    assert ca["min_radius1_depth_T1"] == 1
    assert ca["min_radius1_depth_T2"] == 2
    assert ca["rule150_transfer_order_d_N"] == 3
    # audited target hashes
    for rel, digest in man["audited_target_sha256"].items():
        p = ROOT / rel
        assert p.exists(), rel
        assert digest == sha256_file(p), rel


def test_claims_schema_and_manifest_hashes():
    with CLAIMS.open(encoding="utf-8") as fh:
        reader = csv.DictReader(fh, delimiter="\t")
        rows = list(reader)
        cols = reader.fieldnames or []
    assert cols == [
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
    assert len(rows) == 18
    ids = [r["id"] for r in rows]
    assert len(ids) == len(set(ids))
    allowed = {
        "proved",
        "independently reproduced",
        "numerically supported",
        "conjectural",
        "refuted",
    }
    for r in rows:
        assert r["id"].startswith("R18HET-")
        assert r["owner"] == "round18-heterodox"
        assert r["round"] == "18"
        assert r["status"] in allowed
        assert r["claim"].strip()
    man = load_manifest()
    assert man["claim_count"] == len(rows)
    assert man["prefix"] == "R18HET-"
    for rel, digest in man["owned_source_sha256"].items():
        p = ROOT / rel
        assert p.exists(), rel
        assert digest == sha256_file(p), rel


def test_static_hygiene():
    forbidden = {"numpy", "scipy", "random", "time", "datetime", "sympy"}
    modules = [
        LANE_DIR / "__init__.py",
        LANE_DIR / "core.py",
        LANE_DIR / "sections.py",
        LANE_DIR / "run_all.py",
        Path(__file__).resolve(),
    ]
    for p in modules:
        tree = ast.parse(p.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for a in node.names:
                    assert a.name.split(".")[0] not in forbidden, (p.name, a.name)
                    assert not (
                        a.name.startswith("experiments.")
                        and not a.name.startswith("experiments.round18_heterodox")
                    ), (p.name, a.name)
            elif isinstance(node, ast.ImportFrom):
                mod = node.module or ""
                assert mod.split(".")[0] not in forbidden, (p.name, mod)
                assert not (
                    mod.startswith("experiments.")
                    and not mod.startswith("experiments.round18_heterodox")
                ), (p.name, mod)
            elif isinstance(node, ast.Constant):
                assert not isinstance(node.value, (float, complex)), p.name
    text = RESULTS.read_text(encoding="utf-8")
    assert "Fraction(" not in text
    assert not _has_float(json.loads(text))


def test_exact_counterexamples_recomputed():
    res = load_results()
    ex = res["exact_computations"]

    # classical hyperdeterminant / three-tangle
    hd = core.hyperdeterminant_report()
    assert hd["det_ghz"] == "1"
    assert hd["det_w"] == "0"
    assert hd["det_d2_is_two"] is True
    assert hd["three_tangle_ghz"] == "1"
    assert hd["three_tangle_w"] == "0"
    assert hd["three_tangle_d2"] == "8/9"
    assert hd == ex["hyperdeterminant_classical_separation"]

    # B profile
    bp = core.b_profile_report_3qubit()
    assert bp["D2_W_profile_equal"] is True
    assert bp["D2_normalized_spectrum"] == ["1/3", "2/3"]
    assert bp["GHZ_normalized_spectrum"] == ["1/2", "1/2"]

    # exact ranks
    rk = core.rank_D2_W_report()
    assert rk["R_D2"] == 2 and rk["R_W"] == 3
    assert rk["det_grid_identity_minus_beta_squared"] is True
    assert rk["rank_one_locus_single_line"] is True
    assert rk == ex["ranks_D2_W"]

    # LogF gap identities
    lg = core.log_gap_report()
    assert lg["gap_positive"] is True
    assert lg["gap_equals_one_third_log2_32_over_27"] is True
    assert lg["P_theta_gap_positive"] is True
    assert lg == ex["log_gap"]

    # P_theta rescaling identity
    pt = core.p_theta_rescaling_report()
    assert pt["all_scale_identities_hold"] is True
    assert pt["all_gaps_positive"] is True
    assert all(r["H_D2_equals_L"] for r in pt["rows"])
    assert pt == ex["P_theta_rescaling"]

    # moment polytope vs B point
    mp = core.moment_polytope_vs_b_report()
    assert mp["D2_polytope_max_strictly_above_B_point"] is True
    assert mp["W_polytope_max_equals_B_point"] is True
    assert mp == ex["moment_polytope_vs_B"]

    # coherent counterexample
    coh = core.coherent_counterexample_report()
    assert coh["Q_M_of_T_standard_basis"] == 1
    assert coh["Q_M_of_unit2"] == 2
    assert coh["Ainv_cubed_T_equals_unit2"] is True
    assert coh["strict_coherent_gap"] is True
    assert coh == ex["coherent_counterexample"]

    # twisted invariants and PT non-invariance
    tw = core.twisted_invariants_report()
    assert tw["identical_complete_profile"] is True
    assert tw["trivial"]["cut_profile"] == [4, 4, 16, 4, 16, 4, 4]
    assert tw["pauli"]["cut_profile"] == [4, 4, 16, 4, 16, 4, 4]
    assert tw["trivial"]["pt01_rank"] == 4
    assert tw["pauli"]["pt01_rank"] == 16
    assert tw["spectator_filter_witness"]["pt_rank_changed_under_invertible_filter"] is True
    assert tw["spectator_filter_witness"]["filtered_trivial_matches_pauli_pt_rank"] is True
    assert tw == ex["twisted_invariants"]

    # Wave-9 constant and witness
    w9 = core.wave9_constant_report()
    assert w9["bracket_verified_by_integer_cubes"] is True
    assert w9["theta_squared_equals_c"] is True
    assert w9["binomial_all_below_limit"] is True
    wit = core.n2_tricolored_witness_report()
    assert wit["is_tricolored_sum_free"] is True
    assert wit["pauli_coefficients"] == [1, 1, 1, -1, -1, 1]


def test_ca_static_causal_recomputed():
    ca = core.ca_static_causal_report(N=5, max_depth=4)
    assert ca["lambda_profiles_every_cut_equal"] is True
    assert ca["tensors_distinct"] is True
    assert ca["cuts_checked"] == 1022
    assert ca["min_radius1_depth_T1"] == 1
    assert ca["min_radius1_depth_T2"] == 2
    assert ca["min_depth_differs"] is True
    assert ca["search_cap_hit"] is False
    res = load_results()
    assert ca == res["exact_computations"]["ca_static_causal"]


def test_deterministic_checks_match_committed():
    res = load_results()
    hygiene = run_all.build_hygiene()
    assert hygiene["all_ok"] is True
    checks = run_all.build_checks(hygiene)
    assert len(checks) == res["check_count"]
    assert [c["id"] for c in checks] == [c["id"] for c in res["checks"]]
    assert all(c["ok"] for c in checks)
    assert [c["id"] for c in checks if not c["ok"]] == []
    counts = core.verdict_counts(sections.VERDICT_ENTRIES)
    assert counts == res["verdict_ledger"]["counts"]


def test_no_target_claim_refuted_and_honest_limits():
    res = load_results()
    entries = res["verdict_ledger"]["entries"]
    allowed = {
        "confirmed",
        "confirmed_with_qualification",
        "confirmed_with_reframing",
        "confirmed_with_counterexample",
    }
    assert len(entries) == 23
    for e in entries:
        assert e["verdict"] in allowed
        assert "refuted" not in e["verdict"]
        assert e["audit_note"].strip()
    assert len(res["residual_risks"]) >= 5
    assert any(
        "open" in q["status"] or "no_monotone" in q["status"]
        for q in res["redirected_questions"]
    )
    # campaign classification has both substantive and vacuous/conditional terms
    verdicts = [c["verdict"] for c in res["campaign_classification"]]
    assert len(verdicts) == 6
    assert any("substantive" in v for v in verdicts)
    # primary source provenance
    fetched = [s for s in res["primary_sources"] if s["status"] == "fetched_verified"]
    assert len(fetched) >= 4
    for s in res["primary_sources"]:
        assert s["quote_sha256"] == hashlib.sha256(s["quote"].encode("utf-8")).hexdigest()
