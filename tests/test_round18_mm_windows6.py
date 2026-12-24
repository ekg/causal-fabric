"""Tests for Round-18 lane `round18_mm_windows6`."""

from __future__ import annotations

import hashlib
import json
from fractions import Fraction
from pathlib import Path

from experiments.round18_mm_windows6 import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments" / "round18_mm_windows6"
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
    assert RESULTS["lane"] == "round18_mm_windows6"
    assert RESULTS["owner"] == "round18-mm-windows6"
    assert RESULTS["round"] == 18
    assert RESULTS["prefix"] == "R18MW6-"
    assert RESULTS["command"] == (
        "python3 -m experiments.round18_mm_windows6.run_all"
    )
    assert RESULTS["test_command"] == (
        "python3 -m pytest -q tests/test_round18_mm_windows6.py"
    )
    data = (LANE / "data" / "results.json").read_bytes()
    assert hashlib.sha256(data).hexdigest() == MANIFEST["results_sha256"]
    assert len(data) == MANIFEST["results_bytes"]
    for name, want in MANIFEST["source_sha256"].items():
        p = ROOT / name
        assert p.exists(), name
        assert hashlib.sha256(p.read_bytes()).hexdigest() == want, name
    assert MANIFEST["notes_file"] == "notes.md"
    assert MANIFEST["claim_count"] == 11
    assert MANIFEST["check_count"] == RESULTS["summary"]["check_count"]
    rebuilt = (
        json.dumps(run_all.build_results(), sort_keys=True, indent=2) + "\n"
    ).encode()
    assert hashlib.sha256(rebuilt).hexdigest() == MANIFEST["results_sha256"]


def test_claims_schema_and_statuses():
    lines = (LANE / "claims.tsv").read_text().splitlines()
    rows = [line.split("\t") for line in lines]
    assert rows[0] == ["id", "claim", "status", "evidence", "source",
                       "assumptions", "strongest_objection", "owner", "round"]
    assert len(rows) - 1 == 11
    seen = set()
    for r in rows[1:]:
        assert len(r) == 9, (r[0], len(r))
        assert r[0] not in seen
        seen.add(r[0])
        assert r[0] == "R18MW6-%02d" % int(r[0].split("-")[-1])
        assert r[7] == "round18-mm-windows6"
        assert r[8] == "18"
        assert r[2] in {"proved", "independently reproduced",
                        "numerically supported", "conjectural", "refuted"}
        assert all(cell.strip() for cell in r)


def test_hygiene_no_float_no_sibling_no_rng():
    assert not _has_float(RESULTS)
    for rel in ["experiments/round18_mm_windows6/core.py",
                "experiments/round18_mm_windows6/sections.py",
                "experiments/round18_mm_windows6/run_all.py"]:
        text = (ROOT / rel).read_text()
        for bad in ["numpy", "scipy", "import random", "import time",
                    "datetime", "math.log", "float(", "math.sqrt"]:
            assert bad not in text, (rel, bad)
    for rel in ["experiments/round18_mm_windows6/core.py",
                "experiments/round18_mm_windows6/sections.py"]:
        text = (ROOT / rel).read_text()
        assert "experiments.round17_" not in text
        assert "experiments.round18_" not in text
        assert "from experiments" not in text
    dumped = json.dumps(RESULTS)
    assert "Fraction(" not in dumped
    assert "NaN" not in dumped and "Infinity" not in dumped


def test_all_declared_checks_pass():
    checks = RESULTS["checks"]
    assert len(checks) == RESULTS["summary"]["check_count"] == 10
    assert len({c["name"] for c in checks}) == len(checks)
    assert all(x["ok"] for x in checks), [
        x["name"] for x in checks if not x["ok"]
    ]
    assert RESULTS["summary"]["all_checks_passed"] is True


def test_catalogue_dims_1_to_6_exact_bounds():
    cat = RESULTS["catalogue"]
    rows = cat["rows"]
    assert len(rows) == 216
    assert cat["summary"]["format_count"] == 216
    assert cat["summary"]["min_dim_one_formats"] == 91
    assert cat["symmetry"]["formats_checked"] == 216
    assert cat["symmetry"]["all_invariant"] is True
    by_fmt = {tuple(r["format"]): r for r in rows}
    # independent recomputation of bounds on sample formats
    assert core.quadratic_upper(5, 5, 5) == Fraction(15)
    assert core.integer_refinement_upper(5, 5, 5)["bound"] == 15
    assert core.integer_refinement_upper(4, 4, 4)["bound"] == 9
    assert core.integer_refinement_upper(3, 3, 5)["bound"] == 7
    assert core.kmz_border_value(5, 5, 5) == 19
    assert by_fmt[(5, 5, 5)]["Q_upper"] == 15
    assert by_fmt[(5, 5, 5)]["lower"] == 12
    assert by_fmt[(5, 5, 5)]["exact"] is False
    assert by_fmt[(3, 3, 5)]["lower"] == 6
    assert by_fmt[(3, 3, 5)]["Q_upper"] == 7
    assert by_fmt[(3, 3, 5)]["exact"] is False
    # all min-dim-one rows are exact
    for r in rows:
        if min(r["format"]) == 1:
            assert r["exact"] is True
            assert r["lower"] == r["Q_upper"]
    # exact_own_witness rows match OWN_WITNESSES counts against upper
    for r in rows:
        fmt = tuple(r["format"])
        if fmt in core.OWN_WITNESSES and min(fmt) != 1:
            assert r["lower"] == len(core.OWN_WITNESSES[fmt])
            assert r["exact"] == (r["lower"] == r["Q_upper"])
    # cited rows
    assert by_fmt[(4, 4, 4)]["exact"] is True
    assert by_fmt[(4, 4, 4)]["status"] == "exact_cited_lower"
    assert by_fmt[(3, 4, 4)]["exact"] is True
    assert by_fmt[(3, 4, 4)]["Q_upper"] == 8


def test_witnesses_recomputed_independently():
    # explicit closure recomputation without using core.clean_coordinate
    for fmt, triples in core.OWN_WITNESSES.items():
        b, a, c = fmt
        T = set(triples)
        P0 = {(i, j) for (i, j, k) in T}
        P1 = {(j, k) for (i, j, k) in T}
        P2 = {(k, i) for (i, j, k) in T}
        assert len(P0) == len(P1) == len(P2) == len(T), fmt
        surv = {(i, j, k) for i in range(b) for j in range(a)
                for k in range(c)
                if (i, j) in P0 and (j, k) in P1 and (k, i) in P2}
        assert surv == T, fmt
        cert = core.verify_coordinate_witness(b, a, c, triples)
        assert cert["ok"] is True and cert["clean"] is True
    w = RESULTS["witnesses"]
    assert w["witness_count"] == 10
    assert w["all_ok"] is True


def test_targets_335_and_m5():
    t = RESULTS["targets"]["Q(M_{3,3,5})"]
    assert t["window"] == [6, 7]
    assert t["witness_size"] == 6 and t["witness_ok"] is True
    assert t["integer_refinement_bound"] == 7
    assert t["quadratic_min"] == "15/2"
    assert t["equality_consistent_with_b3_c5"] is True
    assert t["sum_1_over_t"] == "3"
    assert t["sum_1_over_u"] == "5"
    nogo = RESULTS["targets"]["ansatz_nogo_3x5"]
    assert nogo["subsets_checked"] == 6435
    assert nogo["underlying_graph_clique_ge4"] == 6435
    assert nogo["no_complete_directed_K4"] == 1710
    assert nogo["equality_profile_cell_sets"] == 930
    assert nogo["equality_profile_with_complete_directed_K4"] == 210
    assert "does NOT prove" in nogo["scope"]
    # independent small recomputation of exact counts via core
    fresh = core.cell_ansatz_nogo_3x5()
    assert fresh["subsets_checked"] == 6435
    assert fresh["equality_profile_with_complete_directed_K4"] == 210
    m5 = RESULTS["targets"]["Q(M_5)"]
    assert m5["window"] == [12, 14]
    assert m5["integer_refinement_upper"] == 15
    assert m5["improved_upper_13"] is False
    assert core.quadratic_upper(5, 5, 5) == Fraction(15)


def test_rank_and_kmz_and_no_omega():
    rb = RESULTS["targets"]["rank_brackets"]
    cert = core.strassen_m2_check()
    assert cert["equal_to_M2"] is True
    assert cert["terms"] == 7
    assert cert["support_terms"] == 8
    assert rb["R_M3_window"] == [17, 23]
    assert rb["R_M4_window"] == [31, 48]
    assert rb["Rbar_M4_window"] == [29, 48]
    assert "characteristic-2" in rb["rank47_F2_caveat"]
    assert rb["smaller_decomposition_found"] is False
    # independent recomputation of M_2 tensor coefficients from Strassen terms
    terms = core._strassen_alpha_beta_gamma()
    assert len(terms) == 7
    A_idx = [(i, j) for i in range(2) for j in range(2)]
    B_idx = [(j, k) for j in range(2) for k in range(2)]
    C_idx = [(k, i) for i in range(2) for k in range(2)]
    coeff = {}
    for al, be, ga in terms:
        for ia, a in enumerate(A_idx):
            for ib, b in enumerate(B_idx):
                for ic, c in enumerate(C_idx):
                    coeff[(a, b, c)] = coeff.get((a, b, c), Fraction(0)) + (
                        al[ia] * be[ib] * ga[ic]
                    )
    for i in range(2):
        for j in range(2):
            for k in range(2):
                assert coeff[((i, j), (j, k), (k, i))] == Fraction(1)
    assert sum(1 for v in coeff.values() if v != 0) == 8
    kmz = RESULTS["targets"]["kmz_and_asymptotic"]
    vals = [kmz["squares"][str(r)]["Qbar_C_KMZ"] for r in range(2, 7)]
    assert vals == [3, 7, 12, 19, 27]
    assert kmz["omega_gt_2_proved"] is False
    targets = RESULTS["targets"]["status_after_lane"]
    assert targets["Q(M_{3,3,5})"]["changed"] is False
    assert targets["Q(M_5)"]["changed"] is False
    assert targets["R(M_3)"]["changed"] is False
    assert targets["R(M_4)"]["changed"] is False
    assert targets["omega_gt_2"]["proved"] is False


def test_provenance_and_open_ledger():
    prov = RESULTS["provenance"]
    ids = prov["startup"]["fetch_content_response_ids"]
    assert "my14apdcdc4uri" in ids
    for want in ["my1432si4k8lrx", "my14316bbcfohc"]:
        assert want in prov["startup"]["web_search_response_ids"]
    src_ids = {s["id"] for s in prov["sources"]}
    assert {"CHL19", "KMZ20", "WZ25", "LANDSBERG06",
            "HEXAGON26", "DPS25", "RANK47"} <= src_ids
    assert prov["lane_prefix"] == "R18MW6-"
    neg = RESULTS["honest_negatives"]["items"]
    assert len(neg) >= 6
    assert any("omega > 2" in x for x in neg)
    ledger = RESULTS["open_ledger"]
    assert len(ledger["open_items"]) >= 7
    assert ledger["window_brackets"]["Q(M_{3,3,5})"] == "[6,7]"
    assert ledger["window_brackets"]["Q(M_5)"] == "[12,14]"

