"""Tests for Round-20 lane ``round20_prior_art``."""

from __future__ import annotations

import ast
import hashlib
import json
from pathlib import Path

import pytest

from experiments.round20_prior_art import core, sections

ROOT = Path(__file__).resolve().parents[1]
LANE_DIR = ROOT / "experiments" / "round20_prior_art"
RESULTS_PATH = LANE_DIR / "data" / "results.json"
MANIFEST_PATH = LANE_DIR / "manifest.json"
CLAIMS_PATH = LANE_DIR / "claims.tsv"
TEST_PATH = Path(__file__).resolve()


def _load():
    return json.loads(RESULTS_PATH.read_text(encoding="utf-8"))


def _manifest():
    return json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))


def _checks():
    return {c["name"]: c for c in _load()["checks"]}


def test_schema_manifest_and_claim_ledger():
    res = _load()
    man = _manifest()
    assert res["lane"] == "round20_prior_art"
    assert res["owner"] == "round20-prior-art"
    assert res["round"] == 20
    assert res["prefix"] == "R20PRIOR-"
    assert res["baseline_commit"] == "2fa96cc"
    assert res["summary"]["all_checks_passed"] is True
    assert res["summary"]["failed_checks"] == []
    assert res["summary"]["check_count"] == len(res["checks"]) == 4
    assert res["summary"]["claim_count"] == man["claim_count"] == 8
    assert man["claim_ids"] == ["R20PRIOR-%02d" % i for i in range(1, 9)]
    lines = [ln for ln in CLAIMS_PATH.read_text(encoding="utf-8").splitlines() if ln.strip()]
    header = lines[0].split("\t")
    assert header[:3] == ["id", "claim", "status"]
    assert len(lines) - 1 == man["claim_count"]
    for ln in lines[1:]:
        cols = ln.split("\t")
        assert len(cols) == len(header)
        assert cols[0].startswith("R20PRIOR-")
        assert cols[2].strip() != ""
        assert cols[7] == "round20-prior-art"
        assert cols[8] == "20"


def test_manifest_hashes_and_hygiene():
    man = _manifest()
    blob = RESULTS_PATH.read_bytes()
    assert man["results_sha256"] == hashlib.sha256(blob).hexdigest()
    assert man["results_bytes"] == len(blob)
    for rel, digest in man["source_sha256"].items():
        p = ROOT / rel
        assert p.exists(), rel
        assert hashlib.sha256(p.read_bytes()).hexdigest() == digest, rel
    assert str(TEST_PATH.relative_to(ROOT)) in man["source_sha256"]
    res = _load()
    assert res["command"] == "python3 -m experiments.round20_prior_art.run_all"
    assert res["test_command"] == "python3 -m pytest -q tests/test_round20_prior_art.py"
    forbidden = {"numpy", "scipy", "random", "time", "datetime", "math",
                 "statistics", "decimal", "sympy", "networkx", "pandas"}
    for path in [LANE_DIR / "__init__.py", LANE_DIR / "core.py",
                 LANE_DIR / "sections.py", LANE_DIR / "run_all.py"]:
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, float):
                pytest.fail("float literal in %s" % path.name)
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                mod = ""
                if isinstance(node, ast.Import):
                    names = [a.name.split(".")[0] for a in node.names]
                else:
                    mod = node.module or ""
                    names = [mod.split(".")[0]]
                for nm in names:
                    assert nm not in forbidden, (path.name, nm)
                    if nm == "experiments":
                        assert "round20_prior_art" in mod
                        assert "round19" not in mod
    for name in ("__init__.py", "core.py", "sections.py", "run_all.py",
                 "notes.md", "claims.tsv"):
        assert (LANE_DIR / name).exists(), name


def test_tool_access_and_source_ledger():
    ta = _checks()["tool_access_verification_and_provenance"]
    assert ta["passed"] is True
    assert ta["tool_access"]["web_search_extension_tool"]["available"] is False
    assert ta["tool_access"]["https_retrieval"]["available"] is True
    assert all(v["http_status"] == 200 for v in ta["tool_access"]["https_retrieval"]["verified"])
    assert len(ta["tool_access"]["retrieval_blocks"]) >= 3
    cov = _checks()["source_ledger_coverage_and_integrity"]
    assert cov["passed"] is True
    assert cov["source_count"] == 38
    assert cov["uncovered_topics"] == []
    assert cov["missing_fields"] == []
    assert cov["bad_quote_hashes"] == []
    for topic in sections.TOPICS:
        assert cov["topic_hits"][topic], topic
    # required source IDs present
    ids = set(cov["source_ids"])
    for required in ("MEAGHER2007_THESIS", "KATONA2004", "BUSH1952", "HELL_NESETRIL1990",
                     "BONAMY2017_2019_MULTICOLORING", "STINSON1984", "TARRY1900",
                     "GADOULEAU2013_CLOSURE", "GADOULEAU2014_ENTROPY", "ZHANG_YEUNG1998",
                     "DOUGHERTY2011", "KORNER1973_GRAPH_ENTROPY", "SIMONYI2006_SURVEY",
                     "BARTO_KOZIK2009", "GROHE2007_TREEWIDTH", "BEERI_FAGIN_MAIER_YANNAKAKIS1983",
                     "GOTTLOB_LEONE_SCARCELLO2001", "DODUNEKOV_SIMONIS1998",
                     "MANGANIELLO2008_SPREAD_CODES", "GORLA_RAVAGNANI2013_PARTIAL_SPREADS", "LPS1988", "STIER_LPS_NOTES", "HOFFMAN1970", "SPIELMAN_SAGT2025", "FRIEDMAN2008", "ERDOS1959"):
        assert required in ids, required
    # every source has caveat text and conservative verdict
    for s in _load()["sources"]:
        assert s["caveats"].strip()
        assert s["novelty_verdict"] != "novel_priority_claim"


def test_four_state_and_gstar_exact_checks():
    chk = _checks()["four_state_model_and_corrected_Gstar_relation"]
    assert chk["passed"] is True
    hom = chk["four_state_homomorphism"]
    assert hom["ok"] is True
    assert hom["balanced_count"] == 3
    assert hom["balanced_clique_K3"] is True
    assert all(r["mismatches"] == 0 for r in hom["rows"])
    assert hom["rows"][-1]["n"] == 4 and hom["rows"][-1]["graphs_checked"] == 64
    g = chk["gstar_and_oa_arithmetic"]
    assert g["ok"] is True
    assert g["witness_product"] == 2048
    assert g["r4_star_product"] == 1458
    assert g["distinct_only_variant_product"] == 2916
    assert g["katona_4_max_binary_qi_family"] == 3
    assert g["oa_parameters"]["equivalent_mols_of_order_6"] == 2
    assert "QI(4,2)=K3" in chk["relations"]["four_state_model"] or "QI(4,2) = K3" in chk["relations"]["four_state_model"]
    assert "2048" in chk["relations"]["corrected_G_star"]


def test_novelty_verdicts_and_uncertainty():
    nu = _checks()["novelty_verdicts_and_uncertainty_register"]
    assert nu["passed"] is True
    verdicts = {v["id"]: v["verdict"] for v in nu["novelty_verdicts"]}
    assert verdicts["NV-01"] == "classical_restatement_anchor"
    assert verdicts["NV-02"] == "finite_exact_repair_special_case"
    assert verdicts["NV-07"] == "background_not_reproved"
    assert all(v != "novel_priority_claim" for v in verdicts.values())
    assert len(nu["uncertainty_register"]) >= 5
    text = " ".join(nu["uncertainty_register"])
    assert "web_search" in text
    assert "Tarry" in text


def test_core_four_state_small_graphs():
    vertices, adj, balanced = core.qi_4_2_graph()
    assert len(vertices) == 8  # constant + 7 binary partitions
    assert len(balanced) == 3
    assert all(balanced[j] in adj[balanced[i]]
               for i in range(3) for j in range(i + 1, 3))
    assert core.check_four_state_homomorphism()["ok"] is True
    assert core.check_gstar_and_oa_arithmetic()["ok"] is True
