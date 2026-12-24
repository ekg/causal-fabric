"""Tests for the Round-18 Wave-4 independent source/novelty audit lane."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from experiments.round18_source_novelty import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments" / "round18_source_novelty"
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
    assert RESULTS["lane"] == "round18_source_novelty"
    assert RESULTS["owner"] == "round18-source-novelty"
    assert RESULTS["round"] == 18
    assert RESULTS["prefix"] == "R18SRC-"
    assert RESULTS["command"] == "python3 -m experiments.round18_source_novelty.run_all"
    assert RESULTS["test_command"] == "python3 -m pytest -q tests/test_round18_source_novelty.py"
    data = (LANE / "data" / "results.json").read_bytes()
    assert hashlib.sha256(data).hexdigest() == MANIFEST["results_sha256"]
    assert len(data) == MANIFEST["results_bytes"]
    for name, want in MANIFEST["source_sha256"].items():
        p = ROOT / name
        assert p.exists(), name
        assert hashlib.sha256(p.read_bytes()).hexdigest() == want, name
    assert "tests/test_round18_source_novelty.py" in MANIFEST["source_sha256"]
    assert MANIFEST["test_command"] == "python3 -m pytest -q tests/test_round18_source_novelty.py"
    assert MANIFEST["notes_file"] == "notes.md"
    assert MANIFEST["check_count"] == RESULTS["summary"]["check_count"] == 15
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
    for i, r in enumerate(rows[1:], 1):
        assert len(r) == 9, r[0]
        assert r[0] == "R18SRC-%02d" % i
        assert r[0] not in seen
        seen.add(r[0])
        assert r[7] == "round18-source-novelty"
        assert r[8] == "18"
        assert r[2] in {"proved", "independently reproduced", "qualified",
                        "conjectural", "refuted", "open"}
        assert all(cell.strip() for cell in r)


def test_hygiene_no_float_no_sibling_no_banned_tokens():
    assert not _has_float(RESULTS)
    banned = ["num" + "py", "sci" + "py", "import " + "random",
              "import " + "time", "date" + "time", "math." + "log",
              "math." + "sqrt", "fl" + "oat("]
    for rel in ["experiments/round18_source_novelty/core.py",
                "experiments/round18_source_novelty/sections.py",
                "experiments/round18_source_novelty/run_all.py"]:
        text = (ROOT / rel).read_text()
        for tok in banned:
            assert tok not in text, (rel, tok)
    for rel in ["experiments/round18_source_novelty/core.py",
                "experiments/round18_source_novelty/sections.py"]:
        text = (ROOT / rel).read_text()
        assert "from " + "experiments" not in text
        assert "import " + "experiments" not in text
        assert "import " + "round18_" not in text
    blob = json.dumps(RESULTS)
    assert "Fraction(" not in blob
    assert "float(" not in blob


def test_all_declared_checks_pass():
    checks = RESULTS["checks"]
    assert len(checks) == RESULTS["summary"]["check_count"] == 15
    assert all(x["ok"] for x in checks), [x["name"] for x in checks if not x["ok"]]
    assert RESULTS["summary"]["all_checks_passed"] is True
    assert RESULTS["summary"]["checks_failed"] == 0
    assert RESULTS["summary"]["checks_passed"] == 15


def test_source_ledger_quote_hashes_and_metadata():
    sources = {s["id"]: s for s in RESULTS["sources"]}
    required = {
        "KLEINBERG16", "CLVW20", "HEXAGON2612_04515V1", "KMZ20V3",
        "KMZ20CCC", "LANDSBERG06", "CVZ18", "VZ26", "VBCLNWZ25",
        "HSMR2019", "KARI2024", "MANADA_KASHYAP06", "PIROLI_CIRAC20",
        "GORDIENKO_SCHNABEL18", "BURCIU_NATALE13", "STRASSEN69", "WINOGRAD71",
    }
    assert set(sources) == required
    for sid, s in sources.items():
        for q in s["quotes"]:
            assert q["sha256"] == core.sha256_text(q["text"]), (sid, q["key"])
        payload = {k: v for k, v in s.items() if k != "record_sha256"}
        assert s["record_sha256"] == core.sha256_text(
            json.dumps(payload, sort_keys=True, separators=(",", ":"))), sid
        for key in ("authors", "title", "version", "url", "doi",
                    "response_ids", "fetch_status", "theorem_labels"):
            assert s[key] not in (None, "", []), (sid, key)
    assert sources["KLEINBERG16"]["doi"] == "10.48550/arXiv.1605.08416"
    assert sources["CLVW20"]["doi"] == "10.21468/SciPostPhys.9.3.042"
    assert sources["KMZ20V3"]["doi"] == "10.19086/da.73322"
    assert sources["KMZ20CCC"]["doi"] == "10.4230/LIPIcs.CCC.2020.35"
    assert sources["LANDSBERG06"]["doi"] == "10.1090/S0894-0347-05-00506-0"
    assert sources["CVZ18"]["doi"] == "10.1090/jams/996"
    assert sources["HSMR2019"]["doi"] == "10.1016/j.amc.2019.03.060"
    assert sources["PIROLI_CIRAC20"]["doi"] == "10.1103/PhysRevLett.125.190402"
    assert sources["GORDIENKO_SCHNABEL18"]["doi"] == "10.1016/j.jalgebra.2018.01.009"
    assert sources["BURCIU_NATALE13"]["doi"] == "10.1063/1.4774293"
    assert sources["VZ26"]["authors"] == ["Peter Vrana", "Jeroen Zuiddam"]
    assert sources["VBCLNWZ25"]["authors"] == [
        "Maxim van den Berg", "Matthias Christandl", "Vladimir Lysikov",
        "Harold Nieuwboer", "Michael Walter", "Jeroen Zuiddam"]
    assert "AI-generated" in sources["HEXAGON2612_04515V1"]["venue"]
    assert "Theorem 1.1" in sources["CVZ18"]["theorem_labels"]
    assert "Theorem 3.30" in sources["CVZ18"]["theorem_labels"]
    assert "Theorem 3.35" in sources["CVZ18"]["theorem_labels"]
    assert "Theorem 3 (body Theorem 17)" in sources["KMZ20CCC"]["theorem_labels"]
    assert "Theorem 6.1" in sources["KMZ20V3"]["theorem_labels"]


def test_startup_and_fetch_records():
    assert len(RESULTS["startup_searches"]) == 4
    assert all(x["response_id"].startswith("my0y")
               for x in RESULTS["startup_searches"])
    fr = RESULTS["fetch_records"]
    assert len(fr) >= 30
    assert sum(1 for x in fr if x["status"] == "dns_failure") == 2
    assert any(x["status"] == "fetched_via_mirror" and "r.jina.ai" in x["url"]
               for x in fr)
    assert any(x["status"] == "fetch_failed" and "scipost.org" in x["url"]
               for x in fr)
    assert any(x["status"] == "bot_challenge_anubis" for x in fr)
    assert any(x.get("title", "").startswith("Machine learning") for x in fr)
    assert any(x.get("title", "").startswith("Relativistic Viscous") for x in fr)
    # Hexagon source record must flag direct failure and mirror route
    hexsrc = [s for s in RESULTS["sources"] if s["id"] == "HEXAGON2612_04515V1"][0]
    assert hexsrc["fetch_status"].startswith("dns_failure_direct")
    assert "r.jina.ai" in hexsrc["mirror_url"]
    assert "EAI_AGAIN" in hexsrc["direct_fetch_error"]


def test_kleinberg_and_clvw_core():
    kr = core.kleinberg_report(40)
    assert kr["all_ok"] and kr["n_checked"] == 40
    assert kr["selected_rows"][0]["n"] == 1
    rr = core.rate_report()
    assert rr["all_ok"]
    expected_cubes = {
        "r1": "27/4", "r2": "729/16", "r3": "19683/64", "r4": "531441/256",
    }
    for k, v in expected_cubes.items():
        val = core.tri_rate_cube(int(k[1:]))
        assert str(val) == v
    assert rr["checks"]["r2_above_sqrt6"] and rr["checks"]["r2_below_4"]
    box = core.m2_box_report()
    assert box["all_ok"]
    assert box["box_inside_terms"] == [[0, 0, 0], [1, 3, 2]]
    assert box["size3_total_boxes"] == 64
    assert box["size3_equal_unit3"] == 0
    assert box["size3_max_diagonal_terms"] < 3
    assert core.unit_tensor(2) == {(0, 0, 0): 1, (1, 1, 1): 1}


def test_hexagon_and_kmz_core():
    hr = core.hexagon_report()
    assert hr["all_ok"]
    assert hr["rect_bound"] == "3"
    assert hr["exact_values"] == {"Q1": 1, "Q2": 2, "Q3": 6, "Q4": 9}
    assert hr["Q5_window"] == [12, 14]
    assert all(r["witness_size"] == r["expected_size"]
               and r["projections_distinct"] and r["off_diagonal_terms"] == 0
               for r in hr["witness_report"]["rows"])
    assert hr["clvw_comparison"]["2"]["strict_or_exact_equals_clvw"] is True
    assert hr["clvw_comparison"]["3"]["quadratic_generic_upper"] == 6
    assert hr["clvw_comparison"]["4"]["strict_or_exact_lt_clvw"] is True
    km = core.kmz_report()
    assert km["all_ok"]
    vals = {r["m"]: r["formula"] for r in km["rows"]}
    assert vals == {1: 1, 2: 3, 3: 7, 4: 12, 5: 19, 6: 27}
    assert km["rows"][1]["clvw_da_bound"] == 2
    assert km["rows"][1]["ccc_quoted_bound"] == 3
    assert km["field_scope_interval"] == {"lower": 2, "upper": 3}


def test_landsberg_cvz_vz26_moment_core():
    sr = core.strassen_report()
    assert sr["all_ok"] and sr["term_count"] == 7
    assert sr["equals_M2"] and sr["support_size"] == 8
    assert 2 * 4 - 1 == 7
    assert core.rect_factorization_report()["all_ok"]
    assert core.cvz_remark17_factor_report()["all_ok"]
    p4 = core.p4_witness_report()
    assert p4["all_ok"]
    assert p4["total"] == "1"
    assert p4["marginals"] == [
        ["1/2", "1/2", "0", "0"],
        ["1/3", "1/3", "1/3", "0"],
        ["1/4", "1/4", "1/4", "1/4"],
    ]
    assert p4["n2_c4_condition"] is True


def test_ca_and_group_algebra_core():
    hs = core.hsrm_report(4, 60)
    assert hs["all_ok"]
    assert hs["invertible_n_checked_3_not_dividing_n"] == 38
    assert hs["failures"] == []
    assert hs["n4_invertible_but_4_mod_3_eq_1"] is True
    assert hs["n3_gcd_nonconstant"] is True
    # direct HSM R theorem-4 spot check: n=7 -> k=2 -> support {1,6,4,3,0}
    d7 = core.hsrm_dk_x3_mask(7)
    assert core.mask_support(d7, 7) == [0, 1, 3, 4, 6]
    assert core.gf2_poly_mul_mod(core.hsrm_p_mask(7), d7, 7) == 1
    cr = core.cocycle_report()
    assert cr["all_ok"]
    assert cr["cocycle_identity_all_64"] is True
    assert cr["twisted_algebra_associative_all_64"] is True
    assert cr["beta_alternating_bicharacter"] is True
    assert cr["beta_radical"] == [0]
    assert cr["center_dim_trivial"] == 4 and cr["center_dim_pauli"] == 1
    assert cr["pauli_matrix_rep_all_16"] is True


def test_clash_register_and_novelty_ledger():
    clashes = RESULTS["clash_register"]
    assert len(clashes) == 12
    assert [c["id"] for c in clashes] == ["SRC-C%02d" % i for i in range(1, 13)]
    assert all(c["severity"] in {"minor", "moderate", "major"}
               for c in clashes)
    assert all(c["severity"] != "major" for c in clashes)
    nov = RESULTS["novelty_verdicts"]
    assert len(nov) == 17
    counts = {}
    for n in nov:
        counts[n["verdict"]] = counts.get(n["verdict"], 0) + 1
    assert counts == {"prior": 14, "prior_or_concurrent_unrefereed": 2,
                      "unrefereed_ai_generated_claim": 1}
    assert RESULTS["summary"]["novelty_verdict_counts"] == counts
    ev = sections.committed_evidence()
    m = ev["markers"]
    assert m["mm_connection_author_J_Zuiddam"] is True
    assert m["algebraic_sep_author_Zuiddam_only"] is True
    assert m["spectral_frontier_author_Zuiddam_only"] is True
    assert m["gauge_kleinberg_wrong_title"] is True
    assert m["ca_spacetime_piroli_two_authors"] is True
    assert m["ca_spacetime_has_sierra_live"] is False
    assert m["ca_bridge_audit_sierra_historical"] is True
    assert m["coherent_obstruction_KMZ_CCC_numbering"] is True
    assert m["mm_audit_novelty_refuted"] is True
    assert m["mm_connection_secondary_summary_refuted"] is True
    assert m["coherent_algebra_no_priority_hexagon"] is True
    assert m["coherent_algebra_hexagon_ai_generated"] is True
    assert m["algebraic_sep_kleinberg_conditional"] is True
    assert m["gauge_2503_conditional"] is True
    assert m["ca_spacetime_not_found_priority"] is True
    assert m["ca_nonlinear_no_priority"] is True
    assert m["ca_spacetime_HSMR_T4"] is True
    assert m["ca_nonlinear_HSMR_T4"] is True
    assert m["wave1_KMZ_version_clash"] is True


def test_committed_file_hashes_and_residuals():
    ev = sections.committed_evidence()
    for key, rec in ev["files"].items():
        p = ROOT / rec["path"]
        assert p.exists(), rec["path"]
        assert hashlib.sha256(p.read_bytes()).hexdigest() == rec["sha256"], key
    risks = RESULTS["residual_risks"]
    openl = RESULTS["open_ledger"]
    assert len(risks) == 12 and len(openl) == 7
    assert any("Hexagon" in x for x in risks)
    assert any("SciPost" in x for x in risks)
    assert any("field scope" in x or "algebraically closed" in x for x in risks)
    assert any("OPEN-SRC-1" in x for x in openl)
    assert any("OPEN-SRC-4" in x for x in openl)
