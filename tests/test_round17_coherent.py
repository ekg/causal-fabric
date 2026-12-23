"""Tests for Round-17 Wave-9 lane `round17_coherent`."""

from __future__ import annotations

import hashlib
import json
from fractions import Fraction
from pathlib import Path

from experiments.round17_coherent import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments" / "round17_coherent"
RESULTS = json.loads((LANE / "data" / "results.json").read_text())
MANIFEST = json.loads((LANE / "manifest.json").read_text())


def _has_float(obj) -> bool:
    if isinstance(obj, float):
        return True
    if isinstance(obj, dict):
        return any(_has_float(v) for v in obj.values())
    if isinstance(obj, list):
        return any(_has_float(v) for v in obj)
    return False


def test_results_schema_and_manifest_hashes():
    assert RESULTS["lane"] == "round17_coherent"
    assert RESULTS["owner"] == "round17-coherent"
    assert RESULTS["round"] == 17
    assert RESULTS["prefix"] == "R17COHER-"
    assert RESULTS["command"] == "python3 -m experiments.round17_coherent.run_all"
    assert RESULTS["test_command"] == "python3 -m pytest -q tests/test_round17_coherent.py"
    data = (LANE / "data" / "results.json").read_bytes()
    assert hashlib.sha256(data).hexdigest() == MANIFEST["results_sha256"]
    assert len(data) == MANIFEST["results_bytes"]
    for name, want in MANIFEST["source_sha256"].items():
        p = ROOT / name
        assert p.exists(), name
        assert hashlib.sha256(p.read_bytes()).hexdigest() == want, name
    assert MANIFEST["notes_file"] == "notes.md"
    assert MANIFEST["check_count"] == RESULTS["summary"]["check_count"]
    assert MANIFEST["claim_count"] == 13
    rebuilt = (json.dumps(run_all.build_results(), sort_keys=True, indent=2) + "\n").encode()
    assert hashlib.sha256(rebuilt).hexdigest() == MANIFEST["results_sha256"]


def test_claims_schema_and_statuses():
    lines = (LANE / "claims.tsv").read_text().splitlines()
    rows = [line.split("\t") for line in lines]
    assert rows[0] == ["id", "claim", "status", "evidence", "source",
                       "assumptions", "strongest_objection", "owner", "round"]
    assert len(rows) - 1 == 13
    seen = set()
    for r in rows[1:]:
        assert len(r) == 9, r[0]
        assert r[0] not in seen
        seen.add(r[0])
        assert r[0] == "R17COHER-%02d" % int(r[0].split("-")[1])
        assert r[7] == "round17-coherent"
        assert r[8] == "17"
        assert r[2] in {"proved", "independently reproduced",
                        "numerically supported", "conjectural", "refuted"}
        assert all(cell.strip() for cell in r)


def test_hygiene_no_float_no_sibling_no_rng():
    assert not _has_float(RESULTS)
    for rel in ["experiments/round17_coherent/core.py",
                "experiments/round17_coherent/sections.py",
                "experiments/round17_coherent/run_all.py"]:
        text = (ROOT / rel).read_text()
        assert "numpy" not in text
        assert "scipy" not in text
        assert "import random" not in text
        assert "import time" not in text
        assert "datetime" not in text
        assert "math.log" not in text
        assert "float(" not in text
        assert "math.sqrt" not in text
    for rel in ["experiments/round17_coherent/core.py",
                "experiments/round17_coherent/sections.py"]:
        text = (ROOT / rel).read_text()
        assert "experiments.round17_" not in text
        assert "from experiments" not in text
    assert "Fraction(" not in json.dumps(RESULTS)


def test_all_declared_checks_pass():
    checks = RESULTS["checks"]
    assert len(checks) == RESULTS["summary"]["check_count"] == 10
    assert all(x["ok"] for x in checks), [x["name"] for x in checks if not x["ok"]]
    assert RESULTS["summary"]["all_checks_passed"] is True


def test_profiles_and_box_maxima_recomputed():
    dims4 = (4, 4, 4, 4)
    triv, dt = core.tensor_trivial()
    pauli, dp = core.tensor_pauli()
    oa, do = core.oa_tensor(False)
    tg1, dg1 = core.t_g1()
    assert dt == dp == do == dims4 and dg1 == (2, 2, 2, 2)
    assert core.cut_profile(triv, dt) == [4, 4, 16, 4, 16, 4, 4]
    assert core.cut_profile(pauli, dp) == [4, 4, 16, 4, 16, 4, 4]
    assert core.cut_profile(oa, do) == [4, 16, 16, 4, 16, 4, 4]
    assert core.cut_profile(tg1, dg1) == [2, 2, 4, 2, 4, 2, 2]
    assert core.max_monomial_box_n1(triv, dt)["max_r"] == 2
    assert core.max_monomial_box_n1(pauli, dp)["max_r"] == 2
    assert core.max_monomial_box_n1(oa, do)["max_r"] == 3
    assert core.max_monomial_box_n1(tg1, dg1)["max_r"] == 1
    c2 = core.box_certificate(triv, dt, [[0, 1], [0, 2], [0, 3], [0, 3]])
    assert c2["certified"] and c2["r"] == 2
    c3 = core.box_certificate(oa, do, [[0, 1, 2], [0, 1, 2], [1, 2, 3], [0, 1, 3]])
    assert c3["certified"] and c3["r"] == 3 and c3["exact_unit_after_last_leg_scaling"]


def test_tcs_certificates_and_entropy_brackets_recomputed():
    assert core.search_tcs_f2(1, 2, 60000)["solutions"] == 0
    assert core.search_tcs_f2(2, 2, 60000)["solutions"] > 0
    assert core.search_tcs_f2(2, 3, 60000)["solutions"] == 0
    witness = [(0, 0, 0), (1, 6, 7), (2, 9, 11),
               (4, 14, 10), (8, 13, 5), (15, 12, 3)]
    v = core.verify_tcs_f2(4, witness)
    assert v["certified"] and v["r"] == 6
    e = core.entropy_bound_certificates()
    assert e["all_ok"]
    assert 4 * (1889 ** 3) < 27 * (10 ** 9) < 4 * (1890 ** 3)
    assert 16 * (3571 ** 3) < 729 * (10 ** 9) < 16 * (3572 ** 3)
    assert 3 ** 3 * 16 < 729 < 4 ** 3 * 16
    assert 4 * 6 < 25
    assert 3571 * 2 > 5000


def test_coherent_counterexample_and_fourier_pauli_recomputed():
    d = core.dense_coherent_counterexample()
    assert d["inverse_verified"]
    assert d["T_full_support_all_nonzero"]
    assert d["T_monomial_box_max_n1"]["max_r"] == 1
    assert d["unit2_monomial_box_max_n1"]["max_r"] == 2
    assert d["T_back_equals_unit2"]
    assert d["strict_coherent_gap"]
    assert d["single_copy_Q_T_exact"] == 2
    inv = core.coherent_basis_invariance_check()
    assert inv["T_trivial"]["profile_preserved"]
    assert inv["T_pauli"]["profile_preserved"]
    fourier = core.fourier_certificates()
    assert fourier["H4_squared_is_4I"]
    assert fourier["T_trivial_fourier_support"] == 16
    assert fourier["T_trivial_fourier_equals_16_permuted_itself"]
    assert fourier["T_pauli_fourier_support"] == 64
    assert fourier["T_pauli_fourier_coeff_counts"] == {"-8": 16, "8": 48}
    pt = core.partial_transpose_certificate()
    assert pt["T_trivial"]["rho_AB_rank"] == 4
    assert pt["T_pauli"]["rho_AB_rank"] == 4
    assert pt["T_trivial"]["partial_transpose_rank"] == 4
    assert pt["T_pauli"]["partial_transpose_rank"] == 16
    assert pt["ranks_differ"]
    for fn in (core.tensor_trivial, core.tensor_pauli):
        T, dims = fn()
        b = core.singleton_gram_diagonal(T, dims)
        assert b["balanced_scalar_singleton_grams"]
        assert b["gram_scalars"] == ["4", "4", "4", "4"]


def test_bounds_ledger_and_sources():
    sc = RESULTS["single_copy_bounds"]
    assert sc["OA_plus"]["Q_exact"] == 3
    assert sc["T_G1"]["Q_exact"] == 1
    assert sc["T_trivial"]["Q_exact"] is None
    assert sc["T_pauli"]["Q_exact"] is None
    assert sc["T_trivial"]["Q_upper"] == 3
    assert RESULTS["asymptotic_bounds"]["interval_T_trivial_T_pauli"] == [
        "2^{2 H_2(1/3)}", "4"
    ]
    keys = [s["key"] for s in RESULTS["sources"]["primary"]]
    for k in ["KLEINBERG16", "KSS18", "CVZ18", "STR88", "VZ26", "ALP26"]:
        assert k in keys
    blob = json.dumps(RESULTS["sources"])
    assert "1605.08416" in blob and "1607.00047" in blob
    assert "1709.07851" in blob and "2611.34664" in blob
    assert "Theorem 1" in blob and "Theorem 13" in blob
    assert RESULTS["startup_web_search"]["executed_before_edits"] is True
    assert RESULTS["startup_web_search"]["web_search_response_ids"] == ["my0oihgytjmg92"]
    assert len(RESULTS["open_ledger"]) == 8
