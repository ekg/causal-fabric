"""Tests for Round-17 lane `realize`."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from experiments.round17_realize import core, run_all

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments" / "round17_realize"
RESULTS = json.loads((LANE / "data" / "results.json").read_text())
MANIFEST = json.loads((LANE / "manifest.json").read_text())


def test_results_schema_and_manifest_hashes():
    assert RESULTS["lane"] == "round17_realize"
    assert RESULTS["owner"] == "round17-realize"
    assert RESULTS["round"] == 17
    assert RESULTS["prefix"] == "R17REAL-"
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
        assert r[7] == "round17-realize"
        assert r[8] == "17"
        assert r[2] in {"proved", "independently reproduced", "numerically supported", "conjectural", "refuted"}


def test_finite_checks_and_summary():
    assert RESULTS["summary"]["check_count"] == 7
    assert RESULTS["summary"]["check_failures"] == 0
    assert RESULTS["summary"]["all_ok"] is True
    for c in RESULTS["finite_checks"]:
        assert c["ok"] is True, c["name"]
    names = {c["name"] for c in RESULTS["finite_checks"]}
    assert "cw_asymptotic_rank_correction" in names
    assert "gp8_perimeter_identity_condition" in names
    assert "delta4_m2_omega_equivalence" in names


def test_matrix_rank_additivity():
    A = [[core.F(1), core.F(2)], [core.F(2), core.F(4)]]
    B = [[core.F(1), core.F(0)], [core.F(0), core.F(1)]]
    rA = core._rank_frac_matrix(A)
    rB = core._rank_frac_matrix(B)
    rD = core._rank_frac_matrix(core._block_diag(A, B))
    assert (rA, rB, rD) == (1, 2, 3)


def test_theorem_scope_and_conditional_labels():
    t = RESULTS["theorems"]
    assert "omega>2" in t["T4_balanced_Delta4_M2"]
    assert "conditional" in t["T5_balanced_Y3_U3"].lower()
    assert "GP1-GP7" in t["T2_realization_GP1_7"]
    assert "GP8" in t["T2_realization_GP1_7"]
    assert "does not eliminate local filtering" in t["T6_scope"].lower()
