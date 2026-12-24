"""Tests for the Round-18 independent Wave-2 audit lane."""

from __future__ import annotations

import hashlib
import json
from fractions import Fraction
from pathlib import Path

from experiments.round18_wave2_audit import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments" / "round18_wave2_audit"
RESULTS = json.loads((LANE / "data" / "results.json").read_text(encoding="utf-8"))
MANIFEST = json.loads((LANE / "manifest.json").read_text(encoding="utf-8"))
REBUILT = run_all.build_results()
REBUILT_BLOB = (json.dumps(REBUILT, sort_keys=True, indent=2) + "\n").encode("utf-8")


def _has_float(obj) -> bool:
    if isinstance(obj, float):
        return True
    if isinstance(obj, dict):
        return any(_has_float(v) for v in obj.values())
    if isinstance(obj, list):
        return any(_has_float(v) for v in obj)
    return False


def test_schema_manifest_hygiene_and_determinism():
    assert RESULTS["lane"] == "round18_wave2_audit"
    assert RESULTS["owner"] == "round18-wave2-audit"
    assert RESULTS["round"] == 18
    assert RESULTS["prefix"] == "R18W2AUD-"
    assert RESULTS["command"] == "python3 -m experiments.round18_wave2_audit.run_all"
    assert RESULTS["test_command"] == "python3 -m pytest -q tests/test_round18_wave2_audit.py"
    assert RESULTS["audited_base_commit"] == "fc638b4"
    data = (LANE / "data" / "results.json").read_bytes()
    assert hashlib.sha256(data).hexdigest() == MANIFEST["results_sha256"]
    assert len(data) == MANIFEST["results_bytes"]
    assert hashlib.sha256(REBUILT_BLOB).hexdigest() == MANIFEST["results_sha256"]
    for name, want in MANIFEST["source_sha256"].items():
        p = ROOT / name
        assert p.exists(), name
        assert hashlib.sha256(p.read_bytes()).hexdigest() == want, name
    assert not _has_float(RESULTS)
    banned = ["numpy", "scipy", "import random", "import time", "datetime", "float(", "math.sqrt", "math.log"]
    for rel in ["experiments/round18_wave2_audit/core.py",
                "experiments/round18_wave2_audit/sections.py",
                "experiments/round18_wave2_audit/run_all.py"]:
        text = (ROOT / rel).read_text(encoding="utf-8")
        for b in banned:
            assert b not in text, (rel, b)
        for forbidden in ["import experiments", "from experiments", "experiments.round17_", "experiments.round18_coherent_algebra"]:
            assert forbidden not in text, (rel, forbidden)
        for ln in text.splitlines():
            s = ln.strip()
            if s.startswith(("import ", "from ")):
                assert "round18_" not in s or "round18_wave2_audit" in s, (rel, s)


def test_static_target_hashes_and_claims_schema():
    snap = RESULTS["target_snapshot"]
    assert set(sections.TARGET_LANES).issubset(snap)
    assert set(sections.REMEDIATION_LANES).issubset(snap)
    for lane, info in snap.items():
        for rel, sha in info["file_sha256"].items():
            p = ROOT / rel if rel.startswith("tests/") else ROOT / "experiments" / lane / rel
            assert p.exists(), p
            assert hashlib.sha256(p.read_bytes()).hexdigest() == sha, p
    lines = (LANE / "claims.tsv").read_text(encoding="utf-8").splitlines()
    rows = [ln.split("\t") for ln in lines]
    assert rows[0] == ["id", "claim", "status", "evidence", "source",
                       "assumptions", "strongest_objection", "owner", "round"]
    assert len(rows) - 1 == MANIFEST["claim_count"] == 15
    allowed = {"confirmed", "qualified", "refuted", "open"}
    for idx, r in enumerate(rows[1:], start=1):
        assert len(r) == 9, r[0]
        assert r[0] == "R18W2AUD-%02d" % idx
        assert r[2] in allowed
        assert r[7] == "round18-wave2-audit" and r[8] == "18"
        assert all(c.strip() for c in r)


def test_all_checks_pass_and_verdict_ledger():
    checks = RESULTS["checks"]
    assert len(checks) == RESULTS["summary"]["check_count"]
    assert len({c["name"] for c in checks}) == len(checks)
    assert all(c["ok"] for c in checks), [c["name"] for c in checks if not c["ok"]]
    assert RESULTS["summary"]["all_checks_passed"] is True
    ledger = RESULTS["verdict_ledger"]
    counts = {"confirmed": 0, "qualified": 0, "refuted": 0, "open": 0}
    for e in ledger:
        counts[e["verdict"]] += 1
    assert counts == RESULTS["verdict_counts"]
    assert counts["confirmed"] > 0 and counts["qualified"] > 0 and counts["refuted"] > 0
    assert len(RESULTS["discrepancy_register"]) == 12
    assert {d["id"] for d in RESULTS["discrepancy_register"]} == {"W2A-D%02d" % i for i in range(1, 13)}


def test_key_recomputations():
    # coherent algebra
    assert core.target_n_table(8) == [4, 13, 46, 163, 582, 2076, 7415, 26483]
    assert core.quadratic_refinement_bound(2) == 2
    assert core.quadratic_refinement_bound(3) == 6
    assert core.quadratic_refinement_bound(4) == 9
    assert core.pauli_algebra_check(1)["algebra_iso_M_2pow_n"]
    assert core.pauli_algebra_check(2)["algebra_iso_M_2pow_n"]
    assert core.structure_tensor_n1_check()["equals_four_times_transposed_output_M2"]
    # geometric OA bug (historical)
    P = core.oa_geom(False)
    assert P[0] == core.twisted4(1, "trivial")[0]
    assert core.cut_profile(core.oa_spectral(False)) == [4, 16, 16, 4, 16, 4, 4]
    # identity edge case in CA bridge
    f204 = core.eca_global_map(204, 3)
    assert all(f204[x] == x for x in range(8))
    assert core.dependency_radius_set(core.dependency_set_global(f204, 3), 3) == 0
    # spectral Holder count and qtilde
    rp = core.rank_product_report()
    assert rp["certificate_count_weight_splits"] == 48 and rp["strict_positive_count"] == 48
    qr = core.qtilde_rtilde_report()
    assert qr["kron_identity"]["equals_M2"] and qr["seven_term_rank_certificate"]["sum_equals_M2"]
    assert qr["M2_Q_bounds"] == [2, 4] and qr["M2_R_bounds"] == [4, 7]
    # CA DFA state counts and spectra (read from rebuilt results; avoid
    # re-running the heavy n=4/power-pair charpoly recomputation in pytest)
    tr = RESULTS["audit_reports"]["ca_nonlinear"]["transducer"]
    assert tr["nonlinear_window_classes"]["1"]["num_states"] == 3
    assert tr["nonlinear_window_classes"]["45"]["num_states"] == 4
    assert tr["power_pair_window_classes"]["24"]["2"]["num_states"] == 10
    assert tr["power_pair_window_classes"]["66"]["2"]["num_states"] == 8
    cs = RESULTS["audit_reports"]["ca_nonlinear"]["complete_spectra"]
    assert cs["n3"]["num_classes"] == 72 and cs["n3"]["orbit_histogram"] == {"2": 16, "4": 56}
    assert cs["n4_four_classes_distinct"] is True
    assert cs["power_pair_k2"]["36,219_vs_126,129"]["classes_equal"] is False
    # light algebraic identity check
    assert core.holder_sign_half(3, 2) == 1
    assert core.holder_sign_third(3, 2) == 1
