"""Tests for Round-17 Wave-8 lane `ftilde_status`."""

from __future__ import annotations

import hashlib
import json
from fractions import Fraction as F
from pathlib import Path

from experiments.round17_ftilde_status import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments" / "round17_ftilde_status"
RESULTS = json.loads((LANE / "data" / "results.json").read_text())
MANIFEST = json.loads((LANE / "manifest.json").read_text())

CHECK_NAMES = [
    "sources_and_status",
    "minimal_spectral_envelope",
    "exact_tensor_catalog",
    "filtered_entropy_certificate",
    "deficit_bounds_and_criteria",
    "declared_pairs_and_localization",
    "axiom_insufficiency_toy",
    "open_ledger_and_deciders",
]


def _has_float(obj) -> bool:
    if isinstance(obj, float):
        return True
    if isinstance(obj, dict):
        return any(_has_float(v) for v in obj.values())
    if isinstance(obj, list):
        return any(_has_float(v) for v in obj)
    return False


def test_results_schema_and_manifest_hashes():
    assert RESULTS["lane"] == "round17_ftilde_status"
    assert RESULTS["owner"] == "round17-ftilde-status"
    assert RESULTS["round"] == 17
    assert RESULTS["prefix"] == "R17FSTAT-"
    assert RESULTS["command"] == "python3 -m experiments.round17_ftilde_status.run_all"
    assert RESULTS["test_command"] == (
        "python3 -m pytest -q tests/test_round17_ftilde_status.py")
    data = (LANE / "data" / "results.json").read_bytes()
    assert hashlib.sha256(data).hexdigest() == MANIFEST["results_sha256"]
    assert len(data) == MANIFEST["results_bytes"]
    for name, want in MANIFEST["source_sha256"].items():
        p = ROOT / name
        assert p.exists(), name
        assert hashlib.sha256(p.read_bytes()).hexdigest() == want, name
    assert MANIFEST["notes_file"] == "notes.md"
    assert MANIFEST["check_count"] == RESULTS["summary"]["check_count"] == 8
    assert MANIFEST["claim_count"] == 12
    assert MANIFEST["prefix"] == "R17FSTAT-"
    rebuilt = (json.dumps(run_all.build_results(), sort_keys=True,
                          indent=2) + "\n").encode()
    assert hashlib.sha256(rebuilt).hexdigest() == MANIFEST["results_sha256"]


def test_claims_schema_and_statuses():
    lines = (LANE / "claims.tsv").read_text(encoding="utf-8").splitlines()
    rows = [line.split("\t") for line in lines]
    assert rows[0] == ["id", "claim", "status", "evidence", "source",
                       "assumptions", "strongest_objection", "owner", "round"]
    assert len(rows) - 1 == 12
    seen = set()
    for r in rows[1:]:
        assert len(r) == 9, r[0]
        assert r[0] not in seen
        seen.add(r[0])
        assert r[0] == f"{int(r[0]):02d}"
        assert r[7] == "round17-ftilde-status"
        assert r[8] == "17"
        assert r[2] in {"proved", "independently reproduced",
                        "numerically supported", "open", "conjectural",
                        "refuted"}
        assert all(cell.strip() for cell in r)
    assert [r[0] for r in rows[1:]] == [f"{i:02d}" for i in range(1, 13)]


def test_hygiene_no_float_no_sibling_no_rng():
    assert not _has_float(RESULTS)
    for rel in ["experiments/round17_ftilde_status/core.py",
                "experiments/round17_ftilde_status/sections.py",
                "experiments/round17_ftilde_status/run_all.py"]:
        text = (ROOT / rel).read_text(encoding="utf-8")
        assert "numpy" not in text
        assert "scipy" not in text
        assert "import random" not in text
        assert "import time" not in text
        assert "datetime" not in text
        assert "math.log" not in text
        assert "float(" not in text
        assert "math.sqrt" not in text
    for rel in ["experiments/round17_ftilde_status/core.py",
                "experiments/round17_ftilde_status/sections.py"]:
        text = (ROOT / rel).read_text(encoding="utf-8")
        assert "experiments.round17_" not in text
        assert "from experiments" not in text
    assert "Fraction(" not in json.dumps(RESULTS)


def test_checks_and_summary():
    assert RESULTS["summary"]["check_count"] == 8
    assert RESULTS["summary"]["check_failures"] == 0
    assert RESULTS["summary"]["failed_checks"] == []
    assert RESULTS["summary"]["ok"] is True
    names = [c["name"] for c in RESULTS["checks"]]
    assert names == CHECK_NAMES
    for c in RESULTS["checks"]:
        assert c["ok"] is True, c["name"]


def test_sources_and_minimal_envelope():
    d = RESULTS["checks"][0]["data"]
    sw = d["startup_web_search"]
    assert sw["performed_before_any_lane_edit"] is True
    assert sw["main_response_id"] == "my0j9t5v114cew"
    assert "my0jacvxj2g0wu" in sw["fetch_content_ids"]
    ids = [s["id"] for s in d["sources"]]
    assert ids == ["CVZ", "BCFLN", "VZ26", "SDW26", "ALP26", "BV25",
                   "STR88", "STR91"]

    e = RESULTS["checks"][1]["data"]
    assert e["direct_sum_lt2_gt_lt3_gt_equals_lt5"] is True
    assert e["product_flat"] is True
    assert e["product_profile_ranks"] == [6] * 7
    assert all(c["all_cuts_flat"] for c in e["exact_flat_checks"])
    assert [c["profile_ranks"] for c in e["exact_flat_checks"]] == [
        [2] * 7, [3] * 7, [5] * 7]


def test_exact_tensor_catalog_and_filter():
    c = RESULTS["checks"][2]["data"]
    assert c["S_1_5"]["ranks"] == [2, 4, 2, 2, 4, 2, 2]
    assert c["Q_12_13"]["ranks"] == [2, 4, 4, 2, 4, 2, 2]
    assert c["S_1_5"]["all_spectra_certified"] is True
    assert c["Q_12_13"]["all_spectra_certified"] is True
    assert c["S_1_5"]["norm2"] == 10
    assert c["Q_12_13"]["norm2"] == 52
    assert c["S_1_5"]["all_cuts_flat"] is False
    assert c["Q_12_13"]["all_cuts_flat"] is False
    assert c["S_entropy"]["two_power_identity_5_10_over_4_cubed"] is True
    assert c["S_entropy"]["17_over_10_lt_H"] is True
    assert c["S_entropy"]["H_lt_9_over_5"] is True
    assert c["Q_entropy"]["two_power_identity_13_13_over_2_24"] is True
    assert c["Q_entropy"]["Delta1_positive_13_13_lt_2_50"] is True
    assert c["Q_entropy"]["Delta1_lt_1_over_5_13_65_gt_2_237"] is True
    assert c["Choi_obstruction_S_1_5"]["entrywise_square_det"] == -15
    assert c["Choi_obstruction_S_1_5"]["entrywise_square_rank"] == 2

    f = RESULTS["checks"][3]["data"]
    assert f["weights_before"] == [1, 4, 4, 1]
    assert f["weights_after"] == [1, 8, 8, 4]
    assert f["H_after_gt_H_before"] is True
    assert f["H_after_identity_21_21_over_2_56"] is True
    assert f["H_after_gt_17_over_10"] is True
    assert f["H_after_lt_9_over_5"] is True
    assert f["source_bounds"]["S_4_1_over_625_lt_2"] is True
    assert f["source_bounds"]["Q_optimizer_saturation_E_theta_equals_H"] is True


def test_deficit_pairs_toy_and_ledger():
    d = RESULTS["checks"][4]["data"]
    assert d["S_1_5"]["ladder_ok"] is True
    assert d["Q_12_13"]["ladder_ok"] is True
    assert d["criteria"]["refuted_R_additivity"]["verified"] is True
    assert d["S_1_5"]["ladder_n_le_2"][0]["eps_n"] == "256/625"
    assert d["Q_12_13"]["ladder_n_le_2"][0]["eps_n"] == "16384/28561"
    # exact n=2 epsilons from the Fraction powers
    assert d["S_1_5"]["ladder_n_le_2"][1]["eps_n"] == str(F(256, 625) ** 8)
    assert d["Q_12_13"]["ladder_n_le_2"][1]["eps_n"] == str(
        F(16384, 28561) ** 8)

    p = RESULTS["checks"][5]["data"]
    assert all(p["flat_pair_checks"].values())
    assert p["D4_Q8"]["product"] == "5242880"
    assert p["D4_Q8"]["product_equals_20_times_2_18"] is True
    assert p["D4_Q8"]["rank_profile"] == [8, 8, 20, 8, 8, 8, 8]

    t = RESULTS["checks"][6]["data"]
    assert t["w(s)"] == 2 and t["w(t)"] == 1 and t["w(st)"] == 4
    assert t["w_sum_pow3"] == 45
    assert t["w_sum_pow3_gt_27"] is True
    assert t["grid_supermultiplicative_checked_a_b_le_3"] is True
    assert t["one_generator_toy_ok"] is True

    o = RESULTS["checks"][7]["data"]
    assert len(o["ledger"]) == 7
    assert all(item["status"] == "open" for item in o["ledger"])
    assert len(o["negative_findings"]) >= 4


def test_core_exact_helpers():
    assert core.rank_int([[1, 2], [2, 4]]) == 1
    assert core.entropy_cmp_rational([1, 1], [1, 1]) == 0
    assert core.entropy_cmp_rational([1, 8, 8, 4], [1, 4, 4, 1]) == 1
    assert core.entropy_gt_rational([1, 8, 8, 4], F(17, 10)) is True
    # characteristic polynomial sanity for a 2x2 diagonal matrix
    cp = core.charpoly_fraction([[F(2), F(0)], [F(0), F(3)]])
    assert cp == [F(6), F(-5), F(1)]
    S = core.tensor_S_1_5()
    Q = core.tensor_Q_12_13()
    assert core.profile_ranks(S) == [2, 4, 2, 2, 4, 2, 2]
    assert core.profile_ranks(Q) == [2, 4, 4, 2, 4, 2, 2]
