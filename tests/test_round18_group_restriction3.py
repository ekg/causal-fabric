"""Tests for Round-18 lane ``round18_group_restriction3``."""

from __future__ import annotations

import ast
import hashlib
import json
import math
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LANE_DIR = ROOT / "experiments" / "round18_group_restriction3"
TEST_FILE = ROOT / "tests" / "test_round18_group_restriction3.py"
LANE_FILES = ["__init__.py", "core.py", "sections.py", "run_all.py", "notes.md", "claims.tsv"]

ALLOWED_IMPORTS = {
    "__future__", "ast", "fractions", "hashlib", "itertools", "json", "math",
    "pathlib", "subprocess", "sys", "pytest",
}


def _load_results():
    return json.loads((LANE_DIR / "data" / "results.json").read_text(encoding="utf-8"))


def _load_manifest():
    return json.loads((LANE_DIR / "manifest.json").read_text(encoding="utf-8"))


def _sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def test_schema_and_prefix():
    r = _load_results()
    assert r["lane"] == "round18_group_restriction3"
    assert r["owner"] == "round18-group-restriction3"
    assert r["round"] == 18
    assert r["prefix"] == "R18GR3-"
    assert r["summary"]["check_count"] == 10
    assert r["summary"]["records"] == 27
    assert r["summary"]["failures"] == []
    assert r["summary"]["pairs"] == 67
    assert r["summary"]["pairs_separated"] == 67
    assert r["summary"]["pairs_all_n_separated"] == 67
    assert r["parameters"]["no_floating_point"] is True
    assert r["parameters"]["no_randomness"] is True
    assert r["parameters"]["no_sibling_imports"] is True


def test_manifest_hashes_match_committed_files():
    m = _load_manifest()
    assert m["lane"] == "round18_group_restriction3"
    assert m["results_sha256"] == _sha(LANE_DIR / "data" / "results.json")
    assert m["results_bytes"] == (LANE_DIR / "data" / "results.json").stat().st_size
    assert m["check_count"] == 10
    assert m["claim_count"] == 11
    expected = {("experiments/round18_group_restriction3/" + n): (LANE_DIR / n) for n in LANE_FILES}
    expected["tests/test_round18_group_restriction3.py"] = TEST_FILE
    for rel, path in expected.items():
        assert rel in m["source_sha256"], rel
        assert m["source_sha256"][rel] == _sha(path), rel


def test_deterministic_rebuild():
    before = (LANE_DIR / "data" / "results.json").read_bytes()
    proc = subprocess.run(
        [sys.executable, "-m", "experiments.round18_group_restriction3.run_all"],
        cwd=str(ROOT), capture_output=True, text=True, timeout=150,
    )
    assert proc.returncode == 0, proc.stderr[-2000:]
    after = (LANE_DIR / "data" / "results.json").read_bytes()
    assert before == after
    assert b"NaN" not in after and b"Infinity" not in after


def test_claims_tsv_format():
    lines = [ln for ln in (LANE_DIR / "claims.tsv").read_text(encoding="utf-8").splitlines() if ln.strip()]
    assert lines[0].split("\t") == [
        "id", "claim", "status", "evidence", "source", "assumptions",
        "strongest_objection", "owner", "round",
    ]
    allowed = {"proved", "independently reproduced", "conditional", "open", "refuted"}
    ids = []
    for ln in lines[1:]:
        cols = ln.split("\t")
        assert len(cols) == 9, ln[:80]
        assert cols[0].startswith("R18GR3-")
        assert cols[2] in allowed, cols[2]
        assert cols[7] == "round18-group-restriction3"
        assert cols[8] == "18"
        ids.append(cols[0])
    assert len(ids) == len(set(ids)) == 11


def test_ast_hygiene_no_floats_and_allowed_imports():
    paths = [LANE_DIR / n for n in ["__init__.py", "core.py", "sections.py", "run_all.py"]]
    paths.append(TEST_FILE)
    for path in paths:
        src = path.read_text(encoding="utf-8")
        tree = ast.parse(src)
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant):
                assert not isinstance(node.value, float), "%s:%s float literal" % (path.name, node.lineno)
                assert not isinstance(node.value, complex), "%s:%s complex literal" % (path.name, node.lineno)
            own = "experiments.round18_group_restriction3"
            if isinstance(node, ast.Import):
                for a in node.names:
                    root = a.name.split(".")[0]
                    if a.name.startswith("experiments"):
                        assert a.name == own or a.name.startswith(own + "."), "sibling import %s" % a.name
                        continue
                    assert root in ALLOWED_IMPORTS, "%s imports %s" % (path.name, a.name)
            if isinstance(node, ast.ImportFrom):
                mod = node.module or ""
                root = mod.split(".")[0]
                if node.level == 0:
                    if mod.startswith("experiments"):
                        assert mod == own or mod.startswith(own + "."), "sibling import %s" % mod
                        continue
                    assert root in ALLOWED_IMPORTS, "%s imports from %s" % (path.name, mod)
        if path.name != TEST_FILE.name:
            for bad in ("num" + "py", "sci" + "py", "time." , "datetime"):
                assert bad not in src, "%s contains %s" % (path.name, bad)
            assert ("ran" + "dom") not in src.replace("no_" + "randomness", "").replace("random" + "ness", "")


def test_key_certificates():
    r = _load_results()
    c = r["checks"]
    # cocycle axioms
    cat = c["C02_catalogue"]["result"]
    assert cat["all_cocycle_violations_zero"] is True
    assert cat["all_support_equals_d_squared"] is True
    assert cat["all_concise"] is True
    assert cat["all_block_sum_deg2_equals_d"] is True
    assert cat["all_regular_character_ok"] is True
    assert cat["num_records"] == 27
    # Frobenius probes
    assert c["C03_projective_rep_and_frobenius_formula"]["result"]["all_probe_checks_agree"] is True
    # I_d table and sibling cross-check
    c04 = c["C04_exact_I_d_table"]["result"]
    assert c04["all_bound_ok"] is True
    assert c04["all_rational"] is True
    assert c04["sibling_cross_check"]["all_match"] is True
    by = {row["name"]: row["I_d"] for row in c04["table"]}
    assert by["C4_triv"] == 0
    assert by["F2_2_triv"] == 192
    assert by["D4_triv"] == 5160960
    assert by["Q8_triv"] == -15482880
    assert by["Z2Z4_nontriv"] == -5160960
    assert by["D4_nontriv"] == 0
    assert by["Z3_2_triv"] == 734832000
    assert by["Z3_2_nondeg"] == -235146240
    assert by["Z2Z6_triv"] == 19865154355200
    assert by["C4Z4_triv"] == 501172122685538304000
    assert by["Q16_triv"] == -21253537350549504000
    assert len(by) == 27
    # R_d ratio
    c05 = c["C05_R_d_and_separations"]["result"]
    assert c05["R8_D4_over_Q8_is_3_pow_8"] is True
    assert len(c05["R_defined_records"]) == 19
    assert len(c05["R_undefined_records"]) == 8
    # LP structure
    c06 = c["C06_LP_structure"]["result"]
    assert c06["all_histograms_match_formula"] is True
    assert c06["all_ratios_one"] is True
    assert c06["all_cycle_product_formula_ok"] is True
    hists = {row["name"]: row["histogram"] for row in c06["table"]}
    assert hists["C4_triv"] == [[2, 2], [4, 4]]
    assert hists["F2_2_triv"] == [[2, 6]]
    assert hists["D4_triv"] == [[2, 20], [4, 8]]
    assert hists["Q8_triv"] == [[2, 4], [4, 24]]
    assert hists["Z2Z4_nontriv"] == [[2, 12], [4, 16]]
    # rank spectrum / minrank
    c07 = c["C07_rank_spectrum_and_multiplier"]["result"]
    assert c07["all_rank_spectrum_probes_agree"] is True
    assert c07["all_minrank_witnesses_ok"] is True
    # A_m family
    c08 = c["C08_alt_contraction_family"]["result"]
    assert c08["all_A2_computed"] is True
    assert c08["A2_zero_records"] == []
    a2 = {row["name"]: row["cut_flattening_ranks"] for row in c08["m2_table"]}
    assert a2["C4_triv"]["01|23"] == 4
    assert a2["F2_2_triv"]["01|23"] == 3
    assert a2["D4_triv"]["02|13"] == 400
    assert a2["Q8_triv"]["02|13"] == 528
    assert a2["D8_triv"]["02|13"] == 8768
    assert a2["Q16_triv"]["02|13"] == 10816
    # ledger and all-n
    c09 = c["C09_separation_ledger_and_all_n"]["result"]
    assert c09["ledger"]["num_separated"] == 67
    assert c09["ledger"]["unseparated_pairs"] == []
    assert c09["all_n"]["num_all_n_separated"] == 67
    assert c09["all_n"]["unseparated_all_n"] == []
    pt = c09["pt_only_certificate"]
    assert pt["pt_rank_before"] == 4 and pt["pt_rank_after_filter"] == 16
    assert pt["pt_rank_changes"] is True
    # provenance
    assert r["startup_web_search_ids"] == ["my145z6m0w1qo6"]
    assert r["fetch_response_ids"] == ["my1461iefhiyen"]


def test_independent_recomputation():
    """Recompute a few invariants from core.py independently of results.json."""
    sys.path.insert(0, str(ROOT))
    from experiments.round18_group_restriction3 import core as C

    assert C.is_prime_mr(C.MOD) and C.MOD % 24 == 1 and 2 * math.factorial(16) < C.MOD
    om = C.primitive_root_of_unity(24)
    specs = [
        ({"name": "C4_triv", "group": ("abelian", (4,)), "cocycle": ("trivial",), "twisted": True}, 0),
        ({"name": "F2_2_triv", "group": ("abelian", (2, 2)), "cocycle": ("trivial",), "twisted": True}, 192),
        ({"name": "D4_triv", "group": ("dihedral", 4), "cocycle": ("trivial",), "twisted": False}, 5160960),
        ({"name": "Q8_triv", "group": ("dicyclic", 2), "cocycle": ("trivial",), "twisted": False}, -15482880),
        ({"name": "Z2Z4_nontriv", "group": ("abelian", (2, 4)),
          "cocycle": ("bicharacter", [[0, 0], [1, 0]], 2), "twisted": True}, -5160960),
        ({"name": "D4_nontriv", "group": ("dihedral", 4), "cocycle": ("d4_spin",), "twisted": False}, 0),
    ]
    for sp, want in specs:
        rec = C.build_record(sp, om)
        assert rec["cocycle_check"]["violations"] == 0
        assert rec["block_check"]["regular_character_ok"] is True
        tc = C.exact_top_coefficient(rec, om, om)
        assert tc["rational"] is True and tc["bound_ok"] is True
        I = math.factorial(rec["order"]) * C.inversion_sign(rec) * tc["c_top"]
        assert I == want, (rec["name"], I, want)
    # R_8 ratio 6561
    rec_d = C.build_record(specs[2][0], om)
    rec_q = C.build_record(specs[3][0], om)
    I_d = 5160960
    I_q = -15482880
    assert Fraction(I_q, I_d) ** 8 == 6561
    # LP histograms
    rec4 = C.build_record(specs[1][0], om)
    assert C.lp_invariants(rec4)["cycle_length_histogram"] == [[2, 6]]
    recdn = C.build_record(specs[5][0], om)
    assert C.lp_invariants(recdn)["cycle_length_histogram"] == [[2, 20], [4, 8]]
    # minrank witness and rank spectrum
    assert C.minrank_witness(rec_q, om)["equals_min_block_degree"] is True
    assert C.rank_spectrum_checks(rec_q, om)["all_agree"] is True
    # PT filter certificate
    cert = C.pt_rank_filter_certificate(rec4)
    assert cert["pt_rank_before"] == 4 and cert["pt_rank_after_filter"] == 16
