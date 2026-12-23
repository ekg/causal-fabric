"""Tests for Round-17 Wave-6 lane `endpoint_exact`."""

from __future__ import annotations

import hashlib
import json
from fractions import Fraction
from pathlib import Path

from experiments.round17_endpoint_exact import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments" / "round17_endpoint_exact"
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
    assert RESULTS["lane"] == "round17_endpoint_exact"
    assert RESULTS["owner"] == "round17-endpoint-exact"
    assert RESULTS["round"] == 17
    assert RESULTS["prefix"] == "R17EXACT-"
    assert RESULTS["command"] == "python3 -m experiments.round17_endpoint_exact.run_all"
    assert RESULTS["test_command"] == "python3 -m pytest -q tests/test_round17_endpoint_exact.py"
    data = (LANE / "data" / "results.json").read_bytes()
    assert hashlib.sha256(data).hexdigest() == MANIFEST["results_sha256"]
    assert len(data) == MANIFEST["results_bytes"]
    for name, want in MANIFEST["source_sha256"].items():
        p = ROOT / name
        assert p.exists(), name
        assert hashlib.sha256(p.read_bytes()).hexdigest() == want, name
    assert MANIFEST["test_command"] == "python3 -m pytest -q tests/test_round17_endpoint_exact.py"
    assert MANIFEST["notes_file"] == "notes.md"
    assert MANIFEST["check_count"] == RESULTS["summary"]["check_count"] == 14
    assert MANIFEST["claim_count"] == 16
    rebuilt = (json.dumps(run_all.build_results(), sort_keys=True, indent=2) + "\n").encode()
    assert hashlib.sha256(rebuilt).hexdigest() == MANIFEST["results_sha256"]


def test_claims_schema_and_statuses():
    lines = (LANE / "claims.tsv").read_text().splitlines()
    rows = [line.split("\t") for line in lines]
    assert rows[0] == ["id", "claim", "status", "evidence", "source",
                       "assumptions", "strongest_objection", "owner", "round"]
    assert len(rows) - 1 == 16
    seen = set()
    for r in rows[1:]:
        assert len(r) == 9, r[0]
        assert r[0] not in seen
        seen.add(r[0])
        assert r[0] == "%02d" % int(r[0])
        assert r[7] == "round17-endpoint-exact"
        assert r[8] == "17"
        assert r[2] in {"proved", "independently reproduced",
                        "numerically supported", "conjectural", "refuted"}
        assert all(cell.strip() for cell in r)


def test_hygiene_no_float_no_sibling_no_rng():
    assert not _has_float(RESULTS)
    for rel in ["experiments/round17_endpoint_exact/core.py",
                "experiments/round17_endpoint_exact/sections.py",
                "experiments/round17_endpoint_exact/run_all.py"]:
        text = (ROOT / rel).read_text()
        assert "numpy" not in text
        assert "scipy" not in text
        assert "import random" not in text
        assert "import time" not in text
        assert "datetime" not in text
        assert "math.log" not in text
        assert "float(" not in text
        assert "math.sqrt" not in text
    for rel in ["experiments/round17_endpoint_exact/core.py",
                "experiments/round17_endpoint_exact/sections.py"]:
        text = (ROOT / rel).read_text()
        assert "experiments.round17_" not in text
        assert "from experiments" not in text
    assert "Fraction(" not in json.dumps(RESULTS)


def test_checks_and_summary():
    assert RESULTS["summary"]["check_count"] == 14
    assert RESULTS["summary"]["check_failures"] == 0
    assert RESULTS["summary"]["failed_checks"] == []
    assert RESULTS["summary"]["ok"] is True
    assert len(RESULTS["checks"]) == 14
    names = [c["name"] for c in RESULTS["checks"]]
    assert names == [
        "sources_and_status",
        "tensor_profiles",
        "box_restrictions",
        "monomial_boxes",
        "wedderburn_direct_sum",
        "d4_q8_endpoints",
        "rect_degeneration",
        "w4_external_bracket",
        "endpoint_table",
        "no_declared_separator",
        "git_no_go",
        "reductions_open",
        "quantum_functionals",
        "open_ledger",
    ]
    for ch in RESULTS["checks"]:
        assert ch["ok"] is True, ch["name"]


def test_independent_profiles():
    # independently recompute cut ranks with core (exact Q(i) elimination)
    assert core.cut_profile_ranks(core.k4_tensor(), (4, 4, 4, 4)) == [4, 4, 16, 4, 4, 4, 4]
    d4 = core.group_tensor(*core.group_d4())
    q8 = core.group_tensor(*core.group_q8())
    assert core.cut_profile_ranks(d4, (8, 8, 8, 8)) == [8, 8, 20, 8, 8, 8, 8]
    assert core.cut_profile_ranks(q8, (8, 8, 8, 8)) == [8, 8, 20, 8, 8, 8, 8]
    assert core.cut_profile_ranks(core.oa_tensor(False), (4, 4, 4, 4)) == [4, 16, 16, 4, 16, 4, 4]
    assert core.cut_profile_ranks(core.oa_tensor(True), (4, 4, 4, 4)) == [4, 16, 16, 4, 16, 4, 4]
    assert core.cut_profile_ranks(core.twisted_tensor("trivial"), (4, 4, 4, 4)) == [4, 4, 16, 4, 16, 4, 4]
    assert core.cut_profile_ranks(core.twisted_tensor("pauli"), (4, 4, 4, 4)) == [4, 4, 16, 4, 16, 4, 4]
    assert core.cut_profile_ranks(core.rect_tensor(False), (2, 2, 2, 2)) == [2, 2, 4, 2, 4, 2, 2]
    assert core.cut_profile_ranks(core.rect_tensor(True), (2, 2, 2, 2)) == [2, 2, 4, 2, 4, 2, 2]
    assert core.t_support(core.k4_tensor()) == 16
    assert core.t_support(core.oa_tensor(False)) == 16
    assert core.t_support(core.rect_tensor(False)) == 4
    assert core.t_support(d4) == 512
    # T1_m1 / T2_m1 profiles
    T1, d1 = core.t1_family(1)
    T2, d2 = core.t2_family(1)
    assert core.cut_profile_ranks(T1, d1) == [8, 8, 8, 2, 4, 4, 4]
    assert core.cut_profile_ranks(T2, d2) == [8, 8, 8, 2, 4, 4, 4]


def test_independent_box_certificates():
    oa_sets = [[0, 1, 2], [0, 1, 2], [1, 2, 3], [0, 1, 3]]
    for sign in (False, True):
        cert = core.box_restriction_certificate(core.oa_tensor(sign), (4, 4, 4, 4), oa_sets)
        assert cert["certified"] is True
        assert cert["r"] == 3
        assert cert["inside_count"] == 3
        # coefficients all nonzero
        assert all(v != "0" for _, v in cert["matching"])
    for kind in ("trivial", "pauli"):
        cert = core.box_restriction_certificate(
            core.twisted_tensor(kind), (4, 4, 4, 4),
            [[0, 1], [0, 2], [0, 3], [0, 3]])
        assert cert["certified"] is True
        assert cert["r"] == 2


def test_independent_monomial_search():
    assert core.max_monomial_box_n1(core.twisted_tensor("trivial"), (4, 4, 4, 4))["max_r"] == 2
    assert core.max_monomial_box_n1(core.twisted_tensor("pauli"), (4, 4, 4, 4))["max_r"] == 2
    assert core.max_monomial_box_n1(core.oa_tensor(False), (4, 4, 4, 4))["max_r"] == 3
    assert core.max_monomial_box_n1(core.oa_tensor(True), (4, 4, 4, 4))["max_r"] == 3
    assert core.max_monomial_box_n1(core.k4_tensor(), (4, 4, 4, 4))["max_r"] == 2
    assert core.max_monomial_box_n1(core.rect_tensor(False), (2, 2, 2, 2))["max_r"] == 1


def test_wedderburn_character_certificates():
    tab = core.character_tables()
    ortho = core.character_orthogonality(tab)
    for name in ("D4", "Q8"):
        assert ortho[name]["ok"] is True
        assert ortho[name]["one_dim_chars_orthonormal"] is True
        assert ortho[name]["regular_character_decomposition"] is True
        assert ortho[name]["two_dim_irrep_orthonormal"] is True
        assert ortho[name]["two_dim_irrep_span_rank"] == 4
        assert ortho[name]["dimension_count"] == 8
    assert core.group_axioms(*core.group_d4())["ok"] is True
    assert core.group_axioms(*core.group_q8())["ok"] is True
    # exact cut-rank relation 4 + K_4 = D4 = Q8
    k4r = core.cut_profile_ranks(core.k4_tensor(), (4, 4, 4, 4))
    d4r = core.cut_profile_ranks(core.group_tensor(*core.group_d4()), (8, 8, 8, 8))
    q8r = core.cut_profile_ranks(core.group_tensor(*core.group_q8()), (8, 8, 8, 8))
    assert [4 + r for r in k4r] == d4r == q8r == [8, 8, 20, 8, 8, 8, 8]


def test_rect_degeneration_certificate():
    for conj in (False, True):
        cert = core.rect_degeneration_certificate(conj)
        assert cert["T_at_eps0_zero"] is True
        assert cert["eps1_support"] == [
            [0, 0, 0, 1], [0, 0, 1, 0], [0, 1, 0, 0], [1, 0, 0, 0]]
        assert cert["locally_equivalent_to_W4"] is True
        assert len(cert["eps1_coefficients"]) == 4
        # all coefficients nonzero
        assert all(v != "0" for v in cert["eps1_coefficients"].values())
    # bracket certificates are exact integer inequalities
    br = core.algebraic_bracket_certificates()
    assert br["bracket_ok"] is True
    assert 7 ** 4 * 27 < 256 * 256
    assert 9 ** 4 * 27 > 5 ** 4 * 256
    assert core.w_n_asymptotic_subrank(4)["expression"] == "4 / 3^(3/4)"


def test_endpoint_table_and_verdicts():
    table = RESULTS["endpoint_table"]
    assert table["count"] == 7
    rows = {r["pair"]: r for r in table["rows"]}
    assert rows["OA_plus_vs_OA_minus"]["Q_tilde"]["OA_plus"] == [3, 4]
    assert rows["OA_plus_vs_OA_minus"]["Q_tilde"]["OA_minus"] == [3, 4]
    assert rows["T_trivial_vs_T_pauli"]["Q_tilde"]["T_trivial"] == ["sqrt(5)", 4]
    assert rows["Rectangle_conjugate_pair"]["Q_tilde"]["T_rect"] == ["4/3^(3/4)", 2]
    assert rows["D4_vs_Q8"]["R_tilde"]["D4"] == [20, 20]
    assert rows["D4_vs_Q8"]["Q_tilde"]["D4"] == [6, 8]
    assert rows["D4_vs_Q8"]["R_tilde"]["Q8"] == [20, 20]
    assert rows["T1_m_vs_T2_m"]["R_tilde"]["T2_m"] == ["4*2^m", "4*2^m"]
    assert RESULTS["no_declared_separator"]["no_unconditional_pair"] is True
    assert RESULTS["git_no_go"]["T_rect_is_balanced"].startswith("all four singleton cuts are flat")
    assert RESULTS["reductions_open"]["open_reductions"][0].startswith("omega > 2")
    assert RESULTS["reductions_open"]["open_reductions"][2].startswith("Q~(K_4)")
    assert RESULTS["open_ledger"]["count"] == 8
    assert RESULTS["d4_q8_endpoints"]["D4_R_tilde_exact"] == 20
    assert RESULTS["d4_q8_endpoints"]["Q_tilde_interval"] == [6, 8]


def test_no_external_imports_and_deterministic_runner():
    # runner's source_sha256 must cover the expected six owned lane files plus test
    expected = {
        "experiments/round17_endpoint_exact/__init__.py",
        "experiments/round17_endpoint_exact/core.py",
        "experiments/round17_endpoint_exact/sections.py",
        "experiments/round17_endpoint_exact/run_all.py",
        "experiments/round17_endpoint_exact/notes.md",
        "experiments/round17_endpoint_exact/claims.tsv",
        "tests/test_round17_endpoint_exact.py",
    }
    assert expected.issubset(set(MANIFEST["source_sha256"].keys()))
    # deterministic rebuild twice
    r1 = (json.dumps(run_all.build_results(), sort_keys=True, indent=2) + "\n").encode()
    r2 = (json.dumps(run_all.build_results(), sort_keys=True, indent=2) + "\n").encode()
    assert r1 == r2
