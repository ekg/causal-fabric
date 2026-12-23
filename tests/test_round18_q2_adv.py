"""Tests for Round-18 adversarial lane ``round18_q2_adv``."""

from __future__ import annotations

import hashlib
import json
from fractions import Fraction
from pathlib import Path

from experiments.round18_q2_adv import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments" / "round18_q2_adv"
RESULTS = json.loads((LANE / "data" / "results.json").read_text())
MANIFEST = json.loads((LANE / "manifest.json").read_text())


def _has_float(obj):
    if isinstance(obj, float):
        return True
    if isinstance(obj, dict):
        return any(_has_float(v) for v in obj.values())
    if isinstance(obj, list):
        return any(_has_float(v) for v in obj)
    return False


def test_results_schema_and_manifest_hashes():
    assert RESULTS["lane"] == "round18_q2_adv"
    assert RESULTS["owner"] == "round18-q2-adv"
    assert RESULTS["round"] == 18
    assert RESULTS["prefix"] == "R18Q2A-"
    assert RESULTS["command"] == "python3 -m experiments.round18_q2_adv.run_all"
    assert RESULTS["test_command"] == "python3 -m pytest -q tests/test_round18_q2_adv.py"
    data = (LANE / "data" / "results.json").read_bytes()
    assert hashlib.sha256(data).hexdigest() == MANIFEST["results_sha256"]
    assert len(data) == MANIFEST["results_bytes"]
    for name, want in MANIFEST["source_sha256"].items():
        p = ROOT / name
        assert p.exists(), name
        assert hashlib.sha256(p.read_bytes()).hexdigest() == want, name
    assert MANIFEST["test_command"] == "python3 -m pytest -q tests/test_round18_q2_adv.py"
    assert MANIFEST["notes_file"] == "notes.md"
    assert MANIFEST["check_count"] == RESULTS["summary"]["check_count"] == 10
    rebuilt = (json.dumps(run_all.build_results(), sort_keys=True, indent=2) + "\n").encode()
    assert hashlib.sha256(rebuilt).hexdigest() == MANIFEST["results_sha256"]


def test_claims_schema_and_statuses():
    lines = (LANE / "claims.tsv").read_text().splitlines()
    rows = [line.split("\t") for line in lines]
    assert rows[0] == ["id", "claim", "status", "evidence", "source",
                       "assumptions", "strongest_objection", "owner", "round"]
    assert len(rows) - 1 == 14
    seen = set()
    for r in rows[1:]:
        assert len(r) == 9, r[0]
        assert r[0] not in seen
        seen.add(r[0])
        assert r[0].startswith("R18Q2A-")
        assert r[7] == "round18-q2-adv"
        assert r[8] == "18"
        assert r[2] in {"proved", "independently reproduced",
                        "numerically supported", "conjectural", "refuted"}
        assert all(cell.strip() for cell in r)
    assert MANIFEST["claim_count"] == len(rows) - 1 == 14


def test_hygiene_no_float_no_sibling_no_rng():
    assert not _has_float(RESULTS)
    for rel in ["experiments/round18_q2_adv/core.py",
                "experiments/round18_q2_adv/sections.py",
                "experiments/round18_q2_adv/run_all.py"]:
        text = (ROOT / rel).read_text()
        assert "numpy" not in text
        assert "scipy" not in text
        assert "import random" not in text
        assert "import time" not in text
        assert "datetime" not in text
        assert "math.log" not in text
        assert "float(" not in text
        assert "math.sqrt" not in text
        assert "round18_q2_proof" not in text
    for rel in ["experiments/round18_q2_adv/core.py",
                "experiments/round18_q2_adv/sections.py"]:
        text = (ROOT / rel).read_text()
        assert "experiments.round17_" not in text
        assert "from experiments" not in text
        assert "round18_q2_proof" not in text
    assert "Fraction(" not in json.dumps(RESULTS)


def test_all_declared_checks_pass():
    checks = RESULTS["checks"]
    assert len(checks) == RESULTS["summary"]["check_count"] == 10
    assert all(x["ok"] for x in checks), [x["name"] for x in checks if not x["ok"]]
    assert RESULTS["summary"]["all_checks_passed"] is True
    summary = RESULTS["summary"]
    assert summary["main_result"] == "Q(T_pauli)=2 over C (independently proved in this lane)"


def test_exact_identities_recomputed():
    pa = core.pauli_algebra_report()
    assert pa["all_ok"] and pa["products_checked"] == 16 and pa["mismatches"] == 0
    assert pa["trace_pairing"] == [[2, 0, 0, 0], [0, 2, 0, 0], [0, 0, 2, 0], [0, 0, 0, -2]]
    ti = core.tensor_pauli_identity_report()
    assert ti["all_ok"] and ti["basis_tuples_checked"] == 256
    rc = core.reduction_contraction_report()
    assert rc["all_ok"] and rc["entries_checked"] == 81
    T = core.t_pauli_tensor()
    assert len(T) == 16
    assert sum(1 for v in T.values() if v == 1) == 12
    assert sum(1 for v in T.values() if v == -1) == 4
    assert core.flattening_ranks(T) == [4, 4, 16, 4, 16, 4, 4]


def test_slice_space_structure_and_conjugacy_recomputed():
    ss = core.slice_space_report()
    assert ss["all_ok"]
    assert ss["slice_ranks"] == [4, 4, 4, 4]
    assert ss["slice_space_dimension"] == 4
    assert ss["det_W_equals_delta_squared"] is True
    assert ss["det_M_equals_minus_delta_squared"] is True
    assert ss["rank_profile_grid_minus1_to_1"] == {"0": 1, "2": 32, "4": 48}
    assert ss["has_rank_one_element_in_grid"] is False
    assert ss["has_rank_three_element_in_grid"] is False
    assert all(ss["conjugacy_checks_K_Wi_eq_Ti_K"])
    assert ss["conjugacy_K_det"] == "4"
    assert core.det4_exact(core.CONJ_K) == 4
    assert all(ss["M_c_equals_W_c_times_CZ"])
    # independent check of the polynomial det identity on W basis at (1,2,0,0)
    coeffs = (1, 2, 0, 0)
    M = [
        [
            sum(coeffs[c] * core.W_BASIS[c][i][j] for c in range(4))
            for j in range(4)
        ]
        for i in range(4)
    ]
    delta = coeffs[0] ** 2 - coeffs[1] ** 2 - coeffs[2] ** 2 + coeffs[3] ** 2
    assert core.det4_exact(M) == Fraction(delta * delta) == Fraction(9)


def test_box_and_obstruction_certificates_recomputed():
    T = core.t_pauli_tensor()
    box = core.box_restriction_report(T, [[0, 1], [0, 2], [0, 3], [0, 3]])
    assert box["equals_unit_tensor_2"] is True
    assert box["nonzero_restricted_coefficients"] == {"0,0,0,0": "1", "1,1,1,1": "1"}
    d = core.delta_pairing_rank_report()
    assert d["all_ok"] and d["rank"] == 3 and d["nonzero_entries"] == 3
    naive = core.singular_basis_counterexample()
    assert naive["inference_invalid"]
    assert naive["individual_ranks"] == [1, 1, 1]
    assert naive["span_dimension"] == 3
    assert naive["sum_det"] == -1 and naive["sum_rank"] == 2
    sp = core.support_partition_report()
    assert sp["all_ok"] and sp["ordered_support_triples"] == 60
    assert sp["size_pattern_counts"] == {"1,1,1": 24, "2,1,1": 36}
    assert all(det != 0 for det in sp["unused_coord_R_P_d_dets"])


def test_rank1_ratios_and_complete_coset_enumeration_recomputed():
    pairs = [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)]
    expected_roots = {
        (0, 1): ["1+0i", "-1+0i"],
        (0, 2): ["1+0i", "-1+0i"],
        (0, 3): ["0+1i", "0+-1i"],
        (1, 2): ["0+1i", "0+-1i"],
        (1, 3): ["1+0i", "-1+0i"],
        (2, 3): ["1+0i", "-1+0i"],
    }
    for p in pairs:
        rep = core._rank1_ratio_roots(p)
        assert rep["polynomial_checks_ok"]
        assert set(rep["roots"]) == set(expected_roots[p])
    ce = core.coset_enumeration_report()
    assert ce["all_ok"]
    assert ce["configurations"] == 72
    assert ce["all_invertible_coset_count_distribution"] == {"2": 72}
    assert ce["all_invertible_pattern_distribution"] == {"0,1,1": 24, "1,0,1": 24, "1,1,0": 24}
    assert ce["every_configuration_has_all_invertible_coset"] is True
    assert ce["total_all_invertible_cosets"] == 144
    assert ce["all_invertible_cosets_are_singleton_block_indices"] is True
    assert ce["detail_reports_ok"] is True
    rule = core.coset_rule_explanation_report()
    assert rule["all_ok"] and rule["mismatches"] == 0


def test_verdict_ledger_discrepancies_sources_and_open_risks():
    ledger = RESULTS["verdict_ledger"]
    assert len(ledger) == 13
    counts = {}
    for v in ledger:
        counts[v["verdict"]] = counts.get(v["verdict"], 0) + 1
    assert counts == {"confirmed": 8, "qualified": 2, "refuted": 2, "open": 1}
    assert RESULTS["verdict_counts"] == counts
    assert any(v["verdict"] == "refuted" for v in ledger)
    assert any(v["verdict"] == "open" for v in ledger)
    assert len(RESULTS["discrepancy_register"]) == 6
    assert len(RESULTS["qualification_register"]) >= 5
    assert len(RESULTS["open_risks"]) >= 5
    # source quote hashes recomputed from stored exact quote strings
    sources = RESULTS["sources"]
    assert len(sources) == 3
    quote_count = 0
    for src in sources:
        assert src.get("version")
        assert src.get("url") or src["id"] == "S3"
        for q in src["quotes"]:
            quote_count += 1
            assert hashlib.sha256(q["text"].encode("utf-8")).hexdigest() == q["quote_sha256"]
    assert quote_count == 5
    s1 = [s for s in sources if s["id"] == "S1"][0]
    assert "1709.07851v3" in s1["version"]
    assert s1["doi"] == "10.1090/jams/996"
    s2 = [s for s in sources if s["id"] == "S2"][0]
    assert "1206.6625v2" in s2["version"]
    assert s2["doi"] == "10.1063/1.4774293"
    # known quote hashes
    allq = {q["key"]: q["quote_sha256"] for s in sources for q in s["quotes"]}
    assert allq["restriction"] == "0ef12ff43e53295832969955bc9108f96f76aa13a652aa1242a92b7862bb6414"
    assert allq["subrank"] == "0a4082603fdb8d5d37205345c38213a7377c967b8a8eefafabe184110490045a"
    assert allq["cocycle"] == "c814e002bd115a0c1b685f436d3d32898dc4ac8cf178a5114e12835573cf9383"
