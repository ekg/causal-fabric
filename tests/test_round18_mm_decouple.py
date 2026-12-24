"""Tests for the Round-18 lane `round18_mm_decouple`."""

from __future__ import annotations

import hashlib
import json
from fractions import Fraction
from pathlib import Path

from experiments.round18_mm_decouple import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments" / "round18_mm_decouple"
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


def test_schema_manifest_and_deterministic_rebuild():
    assert RESULTS["lane"] == "round18_mm_decouple"
    assert RESULTS["owner"] == "round18-mm-decouple"
    assert RESULTS["round"] == 18
    assert RESULTS["prefix"] == "R18MMD-"
    assert RESULTS["command"] == "python3 -m experiments.round18_mm_decouple.run_all"
    assert RESULTS["test_command"] == "python3 -m pytest -q tests/test_round18_mm_decouple.py"
    data = (LANE / "data" / "results.json").read_bytes()
    assert hashlib.sha256(data).hexdigest() == MANIFEST["results_sha256"]
    assert len(data) == MANIFEST["results_bytes"]
    for name, want in MANIFEST["source_sha256"].items():
        p = ROOT / name
        assert p.exists(), name
        assert hashlib.sha256(p.read_bytes()).hexdigest() == want, name
    assert MANIFEST["check_count"] == RESULTS["summary"]["check_count"]
    assert MANIFEST["claim_count"] == 16
    assert hashlib.sha256(REBUILT_BLOB).hexdigest() == MANIFEST["results_sha256"]


def test_claims_schema_and_statuses():
    lines = (LANE / "claims.tsv").read_text(encoding="utf-8").splitlines()
    rows = [line.split("\t") for line in lines]
    assert rows[0] == ["id", "claim", "status", "evidence", "source",
                       "assumptions", "strongest_objection", "owner", "round"]
    assert len(rows) - 1 == 16
    allowed = {"proved", "independently reproduced", "conditional", "open",
               "refuted/negative"}
    seen = set()
    for idx, r in enumerate(rows[1:], start=1):
        assert len(r) == 9, (idx, len(r))
        assert r[0] == "R18MMD-%02d" % idx
        assert r[0] not in seen
        seen.add(r[0])
        assert r[2] in allowed, r
        assert r[7] == "round18-mm-decouple"
        assert r[8] == "18"
        assert all(cell.strip() for cell in r)
    statuses = [r[2] for r in rows[1:]]
    assert "proved" in statuses and "open" in statuses and "conditional" in statuses


def test_hygiene_no_float_no_clock_no_sibling_imports():
    assert not _has_float(RESULTS)
    banned = ["numpy", "scipy", "import random", "import time", "datetime",
              "float(", "math.sqrt", "math.log"]
    for rel in ["experiments/round18_mm_decouple/core.py",
                "experiments/round18_mm_decouple/sections.py",
                "experiments/round18_mm_decouple/run_all.py"]:
        text = (ROOT / rel).read_text(encoding="utf-8")
        for b in banned:
            assert b not in text, (rel, b)
        for ln in text.splitlines():
            s = ln.strip()
            if s.startswith(("import ", "from ")):
                assert "experiments" not in s, (rel, s)
                assert "round17_" not in s and "round18_" not in s, (rel, s)
    assert "Fraction(" not in json.dumps(RESULTS)


def test_all_declared_checks_pass():
    checks = RESULTS["checks"]
    assert len(checks) == RESULTS["summary"]["check_count"] == 12
    assert len({c["name"] for c in checks}) == len(checks)
    assert all(c["ok"] for c in checks), [c["name"] for c in checks if not c["ok"]]
    assert RESULTS["summary"]["checks_passed"] == 12
    assert RESULTS["summary"]["all_checks_passed"] is True


def test_wedderburn_and_group_cocycle_recomputed():
    v4 = core.v4_table()
    assert core.group_axioms(v4)["group"]
    assert core.cocycle_axioms(v4, core.pauli_sign, 4)["valid"]
    assert core.cocycle_axioms(v4, core.alternating_sign, 4)["valid"]
    for kind in ("trivial", "pauli"):
        w = core.wedderburn_v4(kind)
        assert w["certificate"]["Q_invertible"]
        assert w["certificate"]["algebra_mult_equals_A"]
    ws3 = core.wedderburn_s3()
    assert ws3["rep_hom_ok"] and ws3["certificate"]["algebra_mult_equals_A"]
    wd4 = core.wedderburn_d4()
    assert wd4["rep_hom_ok"] and wd4["certificate"]["algebra_mult_equals_A"]
    wz = core.wedderburn_z2_3_pauli()
    assert wz["rep_hom_ok"] and wz["certificate"]["algebra_mult_equals_A"]
    # Q8 table is a genuine group after the fix
    assert core.group_axioms(core.q8_table())["group"]
    # matched flat profiles V4 Pauli vs Delta_4
    A, dA = core.group_cocycle_tensor(v4, core.pauli_sign, 4)
    D, dD = core.delta_tensor(4)
    pA = core.profile_report(A, dA, "A")
    pD = core.profile_report(D, dD, "D")
    assert pA["ranks"] == pD["ranks"] == [4, 4, 4]
    assert pA["all_flat"] and pD["all_flat"]


def test_slice_space_constraints_recomputed():
    c_delta = core.slice_space_block_certificate([1, 1, 1, 1])
    c_m2 = core.slice_space_block_certificate([2])
    c_s3 = core.slice_space_block_certificate([1, 1, 2])
    assert c_delta["slice_space_dim"] == 4 and c_delta["rank_one_span_dim"] == 4
    assert c_m2["slice_space_dim"] == 4 and c_m2["rank_one_span_dim"] == 0
    assert c_m2["maxrank"] == 4
    assert c_s3["slice_space_dim"] == 6 and c_s3["rank_one_span_dim"] == 2
    assert c_s3["rank_one_span_dim"] < c_s3["local_dim"]


def test_alt3_exact_certificates_recomputed():
    alt, dims = core.alternating_tensor(3)
    prof = core.profile_report(alt, dims, "Alt_3")
    assert prof["ranks"] == [3, 3, 3] and prof["all_flat"]
    T5, _ = core.det3_five_term_decomposition()
    assert T5 == alt
    sl = core.alt_slice_rank_certificate()
    assert sl["slice_space_dim"] == 3
    assert sl["basis_slice_ranks"] == [2, 2, 2]
    assert sl["all_basis_slices_skew"]
    assert sl["maxrank"] == 2
    assert sl["monomial_box_r2"]["certified"] and sl["monomial_box_r2"]["r"] == 2
    assert sl["monomial_box_search"]["exhaustive"]
    assert sl["monomial_box_search"]["best_r"] == 2
    assert sl["no_rank3_slice"]


def test_oa_p4_graph_and_omega_recomputed():
    for kind in ("trivial", "pauli"):
        T, dims = core.twisted_4party_tensor(kind)
        prof = core.profile_report(T, dims, kind)
        assert prof["ranks"] == [4, 4, 16, 4, 16, 4, 4]
        assert prof["all_flat"] and len(T) == 16
    for minus in (False, True):
        T, dims = core.oa_tensor(minus)
        prof = core.profile_report(T, dims, "OA")
        assert prof["ranks"] == [4, 16, 16, 4, 16, 4, 4]
        assert prof["all_flat"] and len(T) == 16
    p4 = core.p4_weighted_marginals()
    assert p4["weights_sum"] == "1"
    assert p4["unique_rest_fibres"]
    assert p4["marginals"][0] == ["1/2", "1/2", "0", "0"]
    assert p4["marginals"][1] == ["1/3", "1/3", "1/3", "0"]
    assert p4["marginals"][2] == ["1/4", "1/4", "1/4", "1/4"]
    ob = core.omega_bracket_exact()
    assert ob["reduction_exact"] and ob["upper_lt_3"] and ob["comparison_exact"]
    # C4 and P4 graph cut formula
    for edges, name in [([(0, 1), (1, 2), (2, 3), (3, 0)], "C4"),
                        ([(0, 1), (1, 2), (2, 3)], "P4")]:
        T, dims, verts, elist, inc = core.graph_tensor(edges)
        prof = core.profile_report(T, dims, name)
        assert prof["all_flat"]
        for cut in prof["cuts"]:
            cs = core.cut_sizes_from_edges(len(verts), elist, cut["mask"])
            assert cut["rank"] == 2 ** cs


def test_manifest_claims_and_summary_consistent():
    assert RESULTS["summary"]["check_failures"] == 0
    assert MANIFEST["notes_file"] == "notes.md"
    assert "no proof" in RESULTS["theorems"]["D3_asymptotic_separation_iff_omega"].lower()
    assert "no proof of omega>2" in MANIFEST["notes"] or "no proof of omega>2" in RESULTS["residual_risks"][-1]
    # honest negative preserved
    assert any("omega" in x.lower() and "open" in x.lower()
               for x in RESULTS["open_ledger"])
