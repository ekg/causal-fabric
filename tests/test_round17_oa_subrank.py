"""Tests for Round-17 Wave-8 lane `round17_oa_subrank`."""

from __future__ import annotations

import hashlib
import json
from fractions import Fraction
from pathlib import Path

from experiments.round17_oa_subrank import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments" / "round17_oa_subrank"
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
    assert RESULTS["lane"] == "round17_oa_subrank"
    assert RESULTS["owner"] == "round17-oa-subrank"
    assert RESULTS["round"] == 17
    assert RESULTS["prefix"] == "R17OASUB-"
    assert RESULTS["command"] == "python3 -m experiments.round17_oa_subrank.run_all"
    assert RESULTS["test_command"] == "python3 -m pytest -q tests/test_round17_oa_subrank.py"
    data = (LANE / "data" / "results.json").read_bytes()
    assert hashlib.sha256(data).hexdigest() == MANIFEST["results_sha256"]
    assert len(data) == MANIFEST["results_bytes"]
    for name, want in MANIFEST["source_sha256"].items():
        p = ROOT / name
        assert p.exists(), name
        assert hashlib.sha256(p.read_bytes()).hexdigest() == want, name
    assert MANIFEST["test_command"] == "python3 -m pytest -q tests/test_round17_oa_subrank.py"
    assert MANIFEST["notes_file"] == "notes.md"
    assert MANIFEST["check_count"] == RESULTS["summary"]["check_count"]
    assert MANIFEST["claim_count"] == 14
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
        assert r[0] == "%02d" % int(r[0])
        assert r[7] == "round17-oa-subrank"
        assert r[8] == "17"
        assert r[2] in {"proved", "independently reproduced",
                        "numerically supported", "conjectural", "refuted"}
        assert all(cell.strip() for cell in r)


def test_hygiene_no_float_no_sibling_no_rng():
    assert not _has_float(RESULTS)
    for rel in ["experiments/round17_oa_subrank/core.py",
                "experiments/round17_oa_subrank/sections.py",
                "experiments/round17_oa_subrank/run_all.py"]:
        text = (ROOT / rel).read_text()
        assert "numpy" not in text
        assert "scipy" not in text
        assert "import random" not in text
        assert "import time" not in text
        assert "datetime" not in text
        assert "math.log" not in text
        assert "float(" not in text
        assert "math.sqrt" not in text
    for rel in ["experiments/round17_oa_subrank/core.py",
                "experiments/round17_oa_subrank/sections.py"]:
        text = (ROOT / rel).read_text()
        assert "experiments.round17_" not in text
        assert "from experiments" not in text
    assert "Fraction(" not in json.dumps(RESULTS)


def test_all_declared_checks_pass():
    checks = RESULTS["checks"]
    assert len(checks) == RESULTS["summary"]["check_count"] == 13
    assert all(x["ok"] for x in checks), [x["name"] for x in checks if not x["ok"]]
    assert RESULTS["summary"]["all_checks_passed"] is True


def test_exact_box_recomputation():
    oa_p = core.oa_tensor(False)
    oa_m = core.oa_tensor(True)
    dims = (4, 4, 4, 4)
    for T in (oa_p, oa_m):
        c = core.box_certificate(T, dims, core.OA_SINGLE_BOX)
        assert c["certified"] and c["r"] == 3
    for kind in ("trivial", "pauli"):
        T = core.twisted_tensor(kind)
        c = core.box_certificate(T, dims, core.TWISTED_SINGLE_BOX)
        assert c["certified"] and c["r"] == 2
        S, sd = core.twisted_square(kind)
        subsets = [
            core.TWISTED_SQUARE_BOX_A,
            core.TWISTED_SQUARE_BOX_B,
            core.TWISTED_SQUARE_BOX_C,
            core.TWISTED_SQUARE_BOX_C,
        ]
        c2 = core.box_certificate(S, sd, subsets)
        assert c2["certified"] and c2["r"] == 6
        assert c2["exact_unit_after_last_leg_scaling"] is True
        assert len(c2["terms"]) == 6
    assert RESULTS["box_certificates"]["T_pauli_square_r6"]["r"] == 6
    # OA square r=9 product box
    S1, S2, S3, S4 = core.OA_SINGLE_BOX
    sq_subsets = [
        sorted(a * 4 + b for a in S1 for b in S1),
        sorted(a * 4 + b for a in S2 for b in S2),
        sorted(a * 4 + b for a in S3 for b in S3),
        sorted(a * 4 + b for a in S4 for b in S4),
    ]
    S, sd = core.oa_square(False)
    c9 = core.box_certificate(S, sd, sq_subsets)
    assert c9["certified"] and c9["r"] == 9
    assert RESULTS["box_searches"]["twisted_N16_r6"]["solutions"] > 0
    assert RESULTS["box_searches"]["twisted_N16_r7"]["solutions"] == 0
    assert RESULTS["box_searches"]["twisted_N16_r7"]["exhaustive"] is True
    assert RESULTS["box_searches"]["oa16_r10"]["solutions"] == 0
    assert RESULTS["box_searches"]["oa16_r10"]["exhaustive"] is True


def test_profiles_balanced_tightness_recomputed():
    dims = (4, 4, 4, 4)
    assert core.cut_profile(core.oa_tensor(False), dims) == [4, 16, 16, 4, 16, 4, 4]
    assert core.cut_profile(core.oa_tensor(True), dims) == [4, 16, 16, 4, 16, 4, 4]
    assert core.cut_profile(core.twisted_tensor("trivial"), dims) == [4, 4, 16, 4, 16, 4, 4]
    assert core.cut_profile(core.twisted_tensor("pauli"), dims) == [4, 4, 16, 4, 16, 4, 4]
    for T in (core.oa_tensor(False), core.oa_tensor(True),
              core.twisted_tensor("trivial"), core.twisted_tensor("pauli")):
        b = core.balanced_report(T, dims)
        assert b["balanced"]
        assert b["gram_scalars"] == ["4", "4", "4", "4"]
        assert b["normalized_flat_eigenvalues"] == ["1/4", "1/4", "1/4", "1/4"]
        tr = core.tightness_report(T)
        assert tr["tight_in_standard_basis_possible"] is False
    assert core.tightness_report(core.oa_tensor(False))["rank"] == 13
    assert core.tightness_report(core.twisted_tensor("trivial"))["rank"] == 10


def test_cluster_and_fourier_recomputed():
    cl = core.cluster_equivalence_certificate()
    assert cl["H2_squared_is_2I"] is True
    assert cl["H_tensor2_path4_equals_4_TG1"] is True
    assert cl["TG1_profile"] == [2, 2, 4, 2, 4, 2, 2]
    fo = core.fourier_certificates()
    assert fo["H4_squared_is_4I"] is True
    assert fo["transforms"]["OA_plus"]["equals_16_permuted_OA_plus"] is True
    assert fo["transforms"]["OA_minus"]["support"] == 256
    assert fo["transforms"]["T_trivial"]["equals_16_permuted_T_trivial"] is True
    assert fo["transforms"]["T_pauli"]["support"] == 64


def test_graph_family_and_party_ranks_recomputed():
    T1, d1 = core.t1_family(1)
    G, dG = core.graph_tensor_gm_independent(1)
    assert T1 == G and d1 == dG
    assert core.cut_profile(T1, d1) == [8, 8, 8, 2, 4, 4, 4]
    assert core.max_cut_gm(1) == 3 and core.min_cut_gm(1) == 1
    assert core.max_cut_gm(2) == 4 and core.max_cut_gm(3) == 5
    assert core.graph_cut_ranks_formula(1) == [8, 8, 8, 2, 4, 4, 4]
    r_oa_1 = core.party_variable_ranks(1, "oa")
    assert r_oa_1["all_pairs_independent"] is True
    assert r_oa_1["pair_stacked_ranks"] == {
        "AB": 4, "AC": 4, "AD": 4, "BC": 4, "BD": 4, "CD": 4
    }
    r_tw_1 = core.party_variable_ranks(1, "twisted")
    assert r_tw_1["only_CD_dependent"] is True
    assert r_tw_1["pair_stacked_ranks"]["CD"] == 2
    assert core.party_variable_ranks(2, "oa")["all_pairs_independent"] is True
    assert core.party_variable_ranks(2, "twisted")["only_CD_dependent"] is True


def test_hypergraph_classification_and_interval_ledger():
    hyper = core.enumerate_hypergraph_profiles()
    assert hyper["num_profiles"] == 46
    assert hyper["OA_plus_profile_present"] is False
    assert hyper["twisted_profile_present"] is False
    assert Fraction(12, 5) ** 2 < 6 < Fraction(5, 2) ** 2
    assert 6 > 5
    rows = RESULTS["endpoint_table"]
    assert len(rows) == 7
    tw = [r for r in rows if "T_trivial" in r["pair"]][0]
    assert tw["Q_tilde"] == ["[sqrt(6),4]", "[sqrt(6),4]"]
    assert len(RESULTS["open_ledger"]) == 7
    assert RESULTS["startup_web_search"]["executed_before_edits"] is True


def test_sources_recorded_with_versions():
    keys = [s["key"] for s in RESULTS["sources"]["primary"]]
    for k in ["VC17", "CVZ_GRAPH", "CVZ", "VZ26", "CGS23", "ALP26",
              "BCFLN26", "STR88", "STR69", "SHITOV19"]:
        assert k in keys
    blob = json.dumps(RESULTS["sources"])
    assert "1603.03964" in blob and "1609.07476" in blob
    assert "1709.07851" in blob and "2611.34664" in blob
    assert "2212.01668" in blob and "2604.01386" in blob
    assert "2604.18283" in blob
    assert "Theorem 1.1.37" in blob and "Question 1.3.2" in blob
