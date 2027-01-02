"""pytest contract for Wave-5 R12 operational factorization lab."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
RESULTS = HERE / "results.json"


def test_results_present_and_scoped():
    res = json.loads(RESULTS.read_text())
    assert res["schema"] == "computation_as_spacetime_wave5_R12_operational_factorization_v1"
    assert "operational" in res["scope"]
    for key in ("T1_singleton_upper_bound", "T2_injective_output_zero_premium",
                "T3_constant_output_constant_mask_zero", "T4_fixed_R_bound"):
        assert key in res["theorems"]


def test_exhaustive_boxes_zero_premium():
    res = json.loads(RESULTS.read_text())
    r3 = res["exhaustive_R3_A1"]
    assert r3["n_specs"] == 576 and r3["n_feasible"] == 72
    assert r3["premium_peak_distribution"] == {"0": 72}
    assert r3["max_raw_join_loss"] == 0
    assert r3["all_prime_multiplicity_1"]
    assert r3["box_nerve_H1_distribution"] == {"0": 72}
    r4 = res["exhaustive_R4_grid_A1"]
    assert r4["n_specs"] == 256 and r4["n_feasible"] == 24
    assert r4["premium_peak_distribution"] == {"0": 24}
    assert r4["max_raw_join_loss"] == 0
    assert r4["all_prime_multiplicity_1"]


def test_singleton_upper_bound():
    res = json.loads(RESULTS.read_text())
    assert res["singleton_upper_bound_checks"]
    assert all(row["lossless_witness_ok"] and row["raw_join_loss"] == 0
               for row in res["singleton_upper_bound_checks"])


def test_round34_positive_premium_and_replay():
    res = json.loads(RESULTS.read_text())
    pos = res["round34_positive_premium"]
    assert pos["available"] and pos["matches"]
    assert pos["peak_premium"] == 3 and pos["total_premium"] == 3
    rep = res["round34_witness_replay"]
    assert rep["own_verifier_accepts"] and rep["matches_expected"]
    assert rep["reachable_pairs"] == 9
    assert rep["raw_join_loss"] == 1
    assert rep["box_nerve_H1_gf2"] == 0
    assert rep["support_cover_H1_gf2"] == [0, 0]
    assert rep["conflict_order_rho"] == 3
    assert rep["all_prime_multiplicity_1"]


def test_independent_checker_passes():
    proc = subprocess.run([sys.executable, str(HERE / "independent_check.py")],
                          capture_output=True, text=True, timeout=120)
    assert proc.returncode == 0, proc.stdout + proc.stderr
    out = json.loads(proc.stdout)
    assert out["ok"] and out["checks"] >= 50 and out["failures"] == []
