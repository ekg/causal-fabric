"""Tests for Round-17 lane `fourparty`."""

from __future__ import annotations

import hashlib
import json
from fractions import Fraction as F
from pathlib import Path

from experiments.round17_fourparty import core, run_all

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments" / "round17_fourparty"
RESULTS = json.loads((LANE / "data" / "results.json").read_text())
MANIFEST = json.loads((LANE / "manifest.json").read_text())


def test_results_schema_and_manifest_hashes():
    assert RESULTS["lane"] == "round17_fourparty"
    assert RESULTS["owner"] == "round17-fourparty"
    assert RESULTS["round"] == 17
    assert RESULTS["prefix"] == "R17FOUR-"
    data = (LANE / "data" / "results.json").read_bytes()
    assert hashlib.sha256(data).hexdigest() == MANIFEST["results_sha256"]
    assert len(data) == MANIFEST["results_bytes"]
    for name, want in MANIFEST["source_sha256"].items():
        p = ROOT / name
        assert p.exists(), name
        assert hashlib.sha256(p.read_bytes()).hexdigest() == want, name
    rebuilt = (json.dumps(run_all.build_results(), sort_keys=True, indent=2) + "\n").encode()
    assert hashlib.sha256(rebuilt).hexdigest() == MANIFEST["results_sha256"]


def test_claims_schema_and_count():
    lines = (LANE / "claims.tsv").read_text().splitlines()
    rows = [line.split("\t") for line in lines]
    assert rows[0] == ["id", "claim", "status", "evidence", "source",
                       "assumptions", "strongest_objection", "owner", "round"]
    assert len(rows) - 1 == 7
    for r in rows[1:]:
        assert len(r) == 9, r[0]
        assert r[7] == "round17-fourparty"
        assert r[8] == "17"
        assert r[2] in {"proved", "independently reproduced", "numerically supported", "conjectural", "refuted"}


def test_all_finite_checks_pass():
    assert RESULTS["summary"]["check_count"] >= 6
    assert RESULTS["summary"]["check_failures"] == 0
    assert RESULTS["summary"]["all_ok"] is True
    assert all(c["ok"] for c in RESULTS["finite_checks"])


def test_balanced_matched_B_and_connectivity():
    p1 = RESULTS["profiles"]["T1"]
    p2 = RESULTS["profiles"]["T2"]
    assert p1["dims"] == p2["dims"] == [8, 4, 4, 2]
    ranks1 = [c["rank"] for c in p1["cuts"]]
    ranks2 = [c["rank"] for c in p2["cuts"]]
    assert ranks1 == ranks2 == [8, 4, 8, 4, 8, 4, 2]
    assert all(c["flat"] for c in p1["cuts"] + p2["cuts"])
    assert all(c["rank"] > 1 for c in p1["cuts"] + p2["cuts"])
    # D singleton check
    spD1 = core.cut_gram_and_spectrum(core.tensor_T1(), 8)
    spD2 = core.cut_gram_and_spectrum(core.tensor_T2(), 8)
    assert spD1["flat"] and spD2["flat"] and spD1["rank"] == spD2["rank"] == 2


def test_exact_tensor_rank_separation():
    assert len(core.tensor_T1()) == 16
    assert len(core.tensor_T2()) == 8
    assert RESULTS["row_space_obstruction"]["no_rank_one_row_space"] is True
    assert RESULTS["row_space_obstruction"]["block_structure_ok"] is True
    assert RESULTS["row_space_obstruction"]["A_row_rank"] == 8
    sep = [c for c in RESULTS["finite_checks"]
           if c["name"] == "exact_tensor_rank_separation_T1_gt_T2"][0]
    assert sep["ok"] is True
    assert sep["detail"] == {"R_T2": 8, "R_T1": ">=9 (<=14 audited; support <=16)"}
    upper = [c for c in RESULTS["finite_checks"]
             if c["name"] == "T1_explicit_strassen_bell_14_term_upper"][0]
    assert upper["ok"] is True and upper["detail"]["R_T1_upper"] == 14


def test_general_connected_n_party_family():
    row = [c for c in RESULTS["finite_checks"]
           if c["name"] == "general_connected_balanced_n_party_family_all_n_ge4"][0]
    assert row["ok"] is True
    rows = row["detail"]["rows_m1_m2_m3"]
    assert [r["n"] for r in rows] == [4, 5, 6]
    assert [r["support_T2"] for r in rows] == [8, 16, 32]
    assert [r["T2_exact_rank"] for r in rows] == [8, 16, 32]
    assert [r["T1_rank_lower"] for r in rows] == [9, 17, 33]
    assert [r["T1_rank_upper_best"] for r in rows] == [14, 28, 56]
    assert all(r["all_cuts_flat_ranks_match"] and r["all_cut_ranks_gt1"] for r in rows)


def test_concise_and_restriction_incomparable():
    row = [c for c in RESULTS["finite_checks"]
           if c["name"] == "both_tensors_concise_and_restriction_incomparable"][0]
    assert row["ok"] is True
    assert row["detail"]["singleton_flattening_ranks_T1"] == [8, 4, 4, 2]
    assert row["detail"]["singleton_flattening_ranks_T2"] == [8, 4, 4, 2]


def test_exact_gram_flatness_certificate():
    t = core.tensor_T1()
    sp = core.cut_gram_and_spectrum(t, 3)  # AB|CD
    assert sp["rank"] == 8
    assert sp["zero_multiplicity_S"] == 24 and sp["zero_multiplicity_comp"] == 0
    assert sp["flat"] is True
    assert RESULTS["parameters"]["caps"]["matrix_max_dim"] == 128
    assert sp["trace"] == "16"
    assert sp["normalized_nonzero_eigenvalue"] == "1/8"
