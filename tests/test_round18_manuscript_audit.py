"""Tests for Round-18 lane `round18_manuscript_audit`.

Lane-local exact tests only: no full-suite pytest, no sibling imports, no
floats/RNG/clock.  Every numeric expectation is recomputed independently of
`core.py` where practical.
"""

from __future__ import annotations

import ast
import csv
import hashlib
import json
from fractions import Fraction
from itertools import product
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
LANE_DIR = ROOT / "experiments" / "round18_manuscript_audit"
TEST_FILE = ROOT / "tests" / "test_round18_manuscript_audit.py"

from experiments.round18_manuscript_audit import core, sections  # noqa: E402

LANE_FILES = [
    LANE_DIR / "__init__.py",
    LANE_DIR / "claims.tsv",
    LANE_DIR / "core.py",
    LANE_DIR / "notes.md",
    LANE_DIR / "run_all.py",
    LANE_DIR / "sections.py",
    TEST_FILE,
]


# ---------------------------------------------------------------------------
# hygiene: no floats / RNG / clock / sibling imports
# ---------------------------------------------------------------------------


def _lane_sources():
    return {p: p.read_text(encoding="utf-8") for p in LANE_FILES}


def test_lane_files_exist():
    for p in LANE_FILES:
        assert p.exists(), p


def test_no_float_literals_in_lane_code():
    for path in (LANE_DIR / "core.py", LANE_DIR / "sections.py",
                 LANE_DIR / "run_all.py", TEST_FILE):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, float):
                raise AssertionError(f"float literal in {path}: {node.value}")
            if isinstance(node, ast.Constant) and isinstance(node.value, complex):
                raise AssertionError(f"complex literal in {path}")


BANNED_MODULES = {"math", "random", "time", "datetime", "secrets",
                  "numpy", "scipy", "statistics", "decimal"}


def _imported_modules(tree):
    mods = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                mods.add(alias.name.split(".")[0])
        if isinstance(node, ast.ImportFrom):
            mods.add((node.module or "").split(".")[0])
    return mods


def test_no_float_or_inexact_modules_in_lane_code():
    """Only exact int/Fraction arithmetic: no float()/round() calls and no
    float-producing stdlib/numeric modules in the lane implementation."""
    for path in (LANE_DIR / "core.py", LANE_DIR / "sections.py",
                 LANE_DIR / "run_all.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        assert not (_imported_modules(tree) & BANNED_MODULES), path
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
                assert node.func.id not in ("float", "round", "complex"), path


def test_no_rng_or_clock_usage():
    """No RNG/clock tokens in the lane implementation files."""
    for path in (LANE_DIR / "core.py", LANE_DIR / "sections.py",
                 LANE_DIR / "run_all.py"):
        src = path.read_text(encoding="utf-8")
        tree = ast.parse(src)
        assert not (_imported_modules(tree)
                    & {"random", "time", "datetime", "secrets"}), path
        for token in ("time.time", "time.perf_counter", "datetime.now",
                      "os.urandom"):
            assert token not in src, f"{token} in {path}"


def test_no_sibling_imports():
    for path in (LANE_DIR / "core.py", LANE_DIR / "sections.py",
                 LANE_DIR / "run_all.py", TEST_FILE):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    assert "round18" not in alias.name, (path, alias.name)
            if isinstance(node, ast.ImportFrom):
                mod = node.module or ""
                if "round18" in mod and "manuscript_audit" not in mod:
                    raise AssertionError(f"sibling import in {path}: {mod}")


def test_lane_does_not_write_outside_ownership():
    for path in (LANE_DIR / "core.py", LANE_DIR / "sections.py",
                 LANE_DIR / "run_all.py"):
        src = path.read_text(encoding="utf-8")
        assert "write_text" not in src or path.name == "run_all.py"
        assert "write_bytes" not in src or path.name == "run_all.py"
    runner = (LANE_DIR / "run_all.py").read_text(encoding="utf-8")
    assert 'RESULTS_PATH = LANE / "data" / "results.json"' in runner
    assert 'MANIFEST_PATH = LANE / "manifest.json"' in runner


# ---------------------------------------------------------------------------
# independent exact linear algebra helpers for the tests
# ---------------------------------------------------------------------------


def _rank(rows):
    A = [[Fraction(x) for x in row] for row in rows]
    if not A or not A[0]:
        return 0
    n, m = len(A), len(A[0])
    r = 0
    for c in range(m):
        piv = None
        for i in range(r, n):
            if A[i][c] != 0:
                piv = i
                break
        if piv is None:
            continue
        A[r], A[piv] = A[piv], A[r]
        inv = Fraction(1) / A[r][c]
        A[r] = [x * inv for x in A[r]]
        for i in range(n):
            if i != r and A[i][c] != 0:
                f = A[i][c]
                A[i] = [a - f * b for a, b in zip(A[i], A[r])]
        r += 1
        if r == n:
            break
    return r


def _det(rows):
    A = [[Fraction(x) for x in row] for row in rows]
    n = len(A)
    d = Fraction(1)
    for c in range(n):
        piv = None
        for i in range(c, n):
            if A[i][c] != 0:
                piv = i
                break
        if piv is None:
            return Fraction(0)
        if piv != c:
            A[c], A[piv] = A[piv], A[c]
            d = -d
        d *= A[c][c]
        for i in range(c + 1, n):
            if A[i][c] != 0:
                f = A[i][c] / A[c][c]
                A[i] = [a - f * b for a, b in zip(A[i], A[c])]
    return d


# ---------------------------------------------------------------------------
# Pauli section certificates
# ---------------------------------------------------------------------------


def test_pauli_slice_identity_and_determinants_independently():
    S = core.pauli_slices()
    Q0 = [[1, 0, 0, 1], [1, 0, 0, -1], [0, 1, 1, 0], [0, 1, -1, 0]]
    Q1s = [[1, 0, 0, 1], [1, 0, 0, -1], [0, 1, 1, 0], [0, -1, 1, 0]]
    assert _det(Q0) == 4 and _det(Q1s) == -4
    Xs = [[[1, 0], [0, 1]], [[1, 0], [0, -1]], [[0, 1], [1, 0]],
          [[0, 1], [-1, 0]]]
    for c in range(4):
        lhs = core.matmul(core.matmul(core.transpose(Q0), S[c]), Q1s)
        I2 = core.eye(2)
        rhs = core.scale(core.kron(Xs[c], I2), 2)
        assert lhs == rhs
        assert _det(S[c]) != 0


def test_pauli_box_lower_bound_and_sign_split():
    rep = core.pauli_proof_checks()
    assert rep["box_terms"] == [[0, 0, 0, 0, 1], [1, 2, 3, 3, 1]]
    assert rep["box_size_two_matching"] is True
    assert rep["T_pauli_sign_counts"] == {"plus": 12, "minus": 4}
    assert rep["naive_singular_span_counterexample"] == {
        "ranks": [1, 1, 1], "span_rank": 3, "sum_det": "-1"}


def test_case_A_label_patterns_60():
    pat = core.case_A_label_patterns()
    assert pat["valid_patterns"] == 60
    assert pat["nonzero_only_patterns"] == 36
    assert pat["with_one_zero_slot"] == 24
    assert pat["all_have_singleton_label"] is True


# ---------------------------------------------------------------------------
# M_2 / padding certificates
# ---------------------------------------------------------------------------


def test_m2_slice_block_identity_independently():
    S = {0: [[(0, 0), (1, 2)]], 1: [[(2, 0), (3, 2)]],
         2: [[(0, 1), (1, 3)]], 3: [[(2, 1), (3, 3)]]}
    for c0, c1, c2, c3 in product((-1, 0, 1), repeat=4):
        cs = (c0, c1, c2, c3)
        M = [[0] * 4 for _ in range(4)]
        for a in range(4):
            for (b, cc) in S[a][0]:
                M[b][cc] += cs[a]
        N = [[c0, c2], [c1, c3]]
        permuted = [M[0], M[2], M[1], M[3]]
        assert permuted == [[N[0][0], N[0][1], 0, 0],
                            [N[1][0], N[1][1], 0, 0],
                            [0, 0, N[0][0], N[0][1]],
                            [0, 0, N[1][0], N[1][1]]]
        assert _rank(M) == 2 * _rank(N)
        assert _rank(M) in (0, 2, 4)


def test_m2_box_and_kronecker_product():
    rep = core.m2_slice_block_checks()
    assert rep["slice_supports_match_manuscript"] is True
    assert rep["box_inside_terms"] == [[0, 0, 0], [1, 3, 2]]
    assert rep["box_size_two_matching"] is True
    assert rep["M2_tensor_M2_equals_M4"] is True
    assert rep["nonzero_slice_ranks_on_grid"] == [0, 2, 4]
    assert rep["no_rank_one_slice_element"] is True


def test_padding_profiles():
    rep = core.padding_checks()
    assert rep["M_2"]["profile"] == [4, 4, 4, 1, 4, 4, 4]
    assert rep["Delta_4"]["profile"] == [4, 4, 4, 1, 4, 4, 4]
    assert rep["M_2"]["support"] == 8 and rep["Delta_4"]["support"] == 4


# ---------------------------------------------------------------------------
# coherent threshold arithmetic
# ---------------------------------------------------------------------------


def test_threshold_table_exact():
    rows = core.threshold_table(8)
    assert [r["target_r"] for r in rows] == [4, 13, 46, 163, 582, 2076, 7415, 26483]
    for r in rows:
        n = r["n"]
        assert 16 ** n * r["target_r"] ** 3 > 729 ** n
        assert 16 ** n * (r["target_r"] - 1) ** 3 <= 729 ** n
        assert r["q_m2n_upper"] == 2 ** (n - 1) * (2 ** n + 1) - 1
    assert [r["q_m2n_upper"] for r in rows[:6]] == [2, 9, 35, 135, 527, 2079]
    assert all(r["bound_below_target"] for r in rows[:5])
    assert rows[5]["bound_below_target"] is False
    assert rows[0]["class_K_equals_target"] is True
    assert all(r["class_K_above_target"] for r in rows[1:])
    assert 9 ** 3 == 729 and 27 * 16 == 432 and 9 ** 3 > 27 * 16


# ---------------------------------------------------------------------------
# group-basis and catalogue certificates
# ---------------------------------------------------------------------------


def test_group_basis_profiles_and_pt_ranks():
    rep = core.group_basis_checks()
    assert rep["F2_2_trivial"]["pt_rank"] == 4
    assert rep["F2_2_pauli"]["pt_rank"] == 16
    assert rep["F2_3_trivial"]["pt_rank"] == 8
    assert rep["F2_3_k1"]["pt_rank"] == 32
    assert rep["C_4_trivial"]["pt_rank"] == 4
    for name, row in rep.items():
        d = row["d"]
        assert row["profile"] == [d, d, d * d, d, d * d, d, d], name
        assert row["singleton_gram_equals_d_I"] is True, name
        assert row["support_size"] == d * d, name


def test_oa_corrected_catalogue_values():
    rep = core.oa_and_catalogue_checks()
    assert rep["OA_plus"]["profile"] == [4, 16, 16, 4, 16, 4, 4]
    assert rep["OA_minus"]["profile"] == [4, 16, 16, 4, 16, 4, 4]
    assert rep["OA_plus"]["pt_rank"] == 16
    assert rep["OA_minus"]["pt_rank"] == 16
    assert rep["OA_plus"]["generated_algebra_dim"] == 16
    assert rep["OA_plus"]["word_span_dims_m1_to_m3"] == [16, 16, 16]
    assert rep["T_trivial"]["profile"] == [4, 4, 16, 4, 16, 4, 4]
    assert rep["T_pauli"]["profile"] == [4, 4, 16, 4, 16, 4, 4]
    assert rep["T_pauli"]["word_span_dims_m1_to_m3"] == [4, 16, 16]
    assert rep["K4"]["word_span_dims_m1_to_m3"] == [4, 16, 16]
    assert rep["K4"]["profile"] == [4, 4, 16, 4, 4, 4, 4]
    assert rep["T_trivial"]["generated_algebra_dim"] == 4
    assert rep["OA_plus"]["singleton_gram_equals_4I"] is True
    assert rep["OA_minus"]["singleton_gram_equals_4I"] is True


def test_gf4_multiplication_is_a_field():
    for x in range(4):
        for y in range(4):
            assert core.gf4_mul(x, y) == core.gf4_mul(y, x)
            assert core.gf4_mul(x, 1) == x
            assert core.gf4_mul(x, 0) == 0
    # distributivity / associativity on all triples
    for x, y, z in product(range(4), repeat=3):
        assert core.gf4_mul(x, y ^ z) == core.gf4_mul(x, y) ^ core.gf4_mul(x, z)
        assert core.gf4_mul(core.gf4_mul(x, y), z) == core.gf4_mul(
            x, core.gf4_mul(y, z))
    assert core.gf4_mul(2, 2) == 3  # omega^2 = omega + 1


# ---------------------------------------------------------------------------
# operator-matriod certificates
# ---------------------------------------------------------------------------


def test_operator_matriod_separation():
    rep = core.matched_pair_spectra_checks()
    assert rep["identical_Gram_charpolys_all_masks"] is True
    assert rep["maxrank_T_sk"] == 2
    assert rep["maxrank_S_prime"] == 3
    assert rep["S_prime_witness_det"] == "-2"
    assert rep["ncrank_T_sk"] == 3
    assert rep["ncrank_S_prime"] == 3
    assert rep["blowup_T_sk"]["found"] is True
    assert rep["blowup_T_sk"]["rank"] == 6
    assert rep["blowup_T_sk"]["rank_over_d"] == "3"
    assert rep["row_col_witness"]["maxrank_product"] == 2
    for name in ("T_sk", "S_prime"):
        assert rep[name]["1"]["gram_equals_2I"] is True
        assert rep[name]["3"]["charpoly_equals_L6_L_minus_2_cubed"] is True
        assert rep[name]["7"]["charpoly_equals_L26_L_minus_6"] is True


# ---------------------------------------------------------------------------
# CA certificates
# ---------------------------------------------------------------------------


def test_ca_rule150_formulas():
    rep = core.ca_checks()
    assert rep["all_formula_checks_pass"] is True
    for row in rep["rows"]:
        n = row["n"]
        assert row["P_times_Q_equals_1"] is True
        assert row["rho_P"] == 1
        assert row["rho_Q"] == (n - 1) // 2
        assert row["support_Q_size"] == 2 * ((n - (n % 3)) // 3) + 1
        assert row["P_equals_Q_iff_n_eq_4"] is True
    assert rep["audit_counterexamples"]["N8_131_109"] == {
        "inverse": True, "rho": [1, 3], "W_R_min": [32, 64],
        "masks_differ": True}
    assert rep["audit_counterexamples"]["N5_19_13"]["W_R_min"] == [20, 30]
    assert all(f["matches_4N_vs_N_squared"] for f in rep["rule150_power_family"])


# ---------------------------------------------------------------------------
# artifact consistency, provenance, manuscript structure
# ---------------------------------------------------------------------------


def test_claims_prefix_and_counts():
    with (LANE_DIR / "claims.tsv").open(encoding="utf-8", newline="") as fh:
        rows = list(csv.reader(fh, delimiter="\t"))
    header, body = rows[0], [r for r in rows[1:] if r]
    assert header == ["id", "claim", "status", "evidence", "source",
                      "assumptions", "strongest_objection", "owner", "round"]
    assert len(body) == 15
    assert all(len(r) == 9 for r in body)
    assert [r[0] for r in body] == [f"R18MANA-{i:02d}" for i in range(1, 16)]
    allowed = {"proved", "independently reproduced", "conjectural", "refuted"}
    assert all(r[2] in allowed for r in body)
    assert all(r[7] == "round18-manuscript-audit" for r in body)
    assert all(r[8] == "18" for r in body)


def test_results_summary_matches_claims_and_manifest():
    res_path = LANE_DIR / "data" / "results.json"
    man_path = LANE_DIR / "manifest.json"
    if not (res_path.exists() and man_path.exists()):
        pytest.skip("lane runner not executed yet")
    res = json.loads(res_path.read_text(encoding="utf-8"))
    man = json.loads(man_path.read_text(encoding="utf-8"))
    assert res["lane"] == man["lane"] == "round18_manuscript_audit"
    assert res["prefix"] == man["prefix"] == "R18MANA-"
    assert res["summary"]["claim_count"] == man["claim_count"] == 15
    assert res["summary"]["check_count"] == man["check_count"]
    assert res["summary"]["all_checks_passed"] is True
    assert res["summary"]["failed_checks"] == []
    assert man["results_sha256"] == hashlib.sha256(
        res_path.read_bytes()).hexdigest()
    assert man["results_bytes"] == res_path.stat().st_size
    for rel, want in man["source_sha256"].items():
        got = hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()
        assert got == want, rel


def test_refuted_promotion_audit_flags():
    rep = core.refuted_promotion_audit_wrapper()
    cc = rep["coherent_construction"]
    assert cc["theorem2_open_in_claims"] is True
    assert cc["finite_bound_not_promoted_in_results"] is True
    assert cc["exploration_note_marked_nonevidence"] is True
    assert cc["no_proved_claim_mentions_Q_le_2pow2n_minus_1"] is True
    assert cc["n2_brackets_promoted"] == {"T_pauli": [6, 12],
                                          "T_trivial": [6, 16]}
    assert rep["ca_bridge"]["refuted_claim_recorded"] is True
    assert rep["ca_bridge"]["narrowed_to_permutation_shifts"] is True
    assert rep["ca_spacetime"]["n4_identity_scope_in_claims"] is True
    assert rep["ca_spacetime"]["identity_omega_zero_in_claims"] is True
    assert rep["ca_spacetime"]["n_ge_5_separation_scope_in_claims"] is True
    assert rep["geometry_monotones"]["claims_corrected_oa_profile_present"] is True
    assert rep["geometry_monotones"]["independent_OA_plus_profile"] == [
        4, 16, 16, 4, 16, 4, 4]
    assert rep["operator_matroids"]["claims_oa_dim_w_16"] is True


def test_manuscript_structure_and_missing_reference():
    st = core.manuscript_structure()
    assert st["statement_count"] == 13
    assert st["statements_without_any_proof_block"] == ["5.2", "5.3"]
    assert st["cited_ids_not_defined_in_body_nor_references"] == []
    assert st["cited_arxiv_not_in_reference_list"] == ["arXiv:1809.08185v2"]
    assert st["reference_entries"] == 21
    assert st["unterminated_italic_tail"] is not None
    assert all(st["open_problem_keywords_present"].values())


def test_artifact_counts_and_single_goal_spec_mismatch():
    cons = core.artifact_consistency()
    assert cons["lane_count_base"] == 27
    assert cons["claims"]["claims_total"] == 4397
    assert cons["claims"]["claims_round18"] == 387
    assert cons["claims"]["status_counts_round18"] == {
        "proved": 255, "independently reproduced": 98,
        "conjectural": 22, "refuted": 12}
    assert cons["claims"]["tests_files"] == 282
    assert cons["manifest_claim_count_mismatches"] == []
    assert cons["results_hash_ok"] == 27 and cons["results_hash_bad"] == []
    assert len(cons["source_hash_bad"]) == 5
    assert all(b["key"] == "audited_target_sha256"
               for b in cons["source_hash_bad"])
    assert cons["goal_spec_certificate_count_mismatches"] == [
        {"lane": "wave2_audit", "goal": 12, "actual": 15}]
    assert cons["report_ledger_check_count_mismatches"] == []
    assert cons["manuscript_appendix_check_count_mismatches"] == []
    assert cons["status_doc_claims"]["hash_arithmetic_source_plus_results"] is True


def test_verdict_and_discrepancy_ledgers():
    res = sections.build_results()
    ledger = res["verdict_ledger"]
    assert ledger["total"] == len(ledger["entries"]) == 20
    assert set(ledger["counts"]) <= {"confirmed", "qualified", "refuted", "open"}
    assert sum(ledger["counts"].values()) == 20
    assert ledger["counts"] == {"confirmed": 10, "qualified": 10}
    assert all(e["evidence"] for e in ledger["entries"])
    reg = res["discrepancy_register"]
    assert reg["total"] == len(reg["entries"]) == 17
    assert [e["id"] for e in reg["entries"]] == [f"D{i:02d}" for i in range(1, 18)]
    for e in reg["entries"]:
        assert e["detail"] and e["recommendation"] and e["severity"]
    assert reg["severity_counts"] == {"medium": 3, "low": 10,
                                      "informational": 4}
    assert len(res["correction_recommendations"]) == 6


def test_open_problems_and_residual_risks_nonempty():
    res = sections.build_results()
    oa = res["open_and_residual"]
    assert len(oa["open"]) >= 4
    assert len(oa["residual_risks"]) >= 3
    docs = res["data"]["docs_open_problems"]
    assert docs["core_docs_preserve_open_frontier"] is True
    assert docs["counterexamples_ledger_preserves_open"] is True


def test_all_lane_checks_pass_in_runner_output():
    res = sections.build_results()
    failed = [c["name"] for c in res["checks"] if not c["ok"]]
    assert failed == []
    assert res["summary"]["all_checks_passed"] is True
    assert res["summary"]["check_count"] == len(res["checks"]) >= 16


def test_startup_provenance_recorded():
    start = core.startup_provenance()
    assert len(start["response_ids"]) == 6
    assert all(v for v in start["response_ids"].values())
    assert start["unverified"] == ["HEX2612"]
    assert start["verified_count"] == 8
    assert "1809.08185" in json.dumps(start)


def test_lane_writes_only_owned_paths():
    """The runner hashes only its own files and writes only its own
    results.json / manifest.json."""
    runner = (LANE_DIR / "run_all.py").read_text(encoding="utf-8")
    assert runner.count("write_bytes") == 1
    assert runner.count("write_text") == 1
    for rel in ("manuscript_round18.md", "STATUS.md", "GOAL_SPEC.md",
                "report_round18.md", "README.md"):
        assert rel not in runner
    # every hashed source path is owned by this lane
    from experiments.round18_manuscript_audit import run_all as lane_runner
    for rel in lane_runner.SOURCE_FILES:
        assert (rel.startswith("experiments/round18_manuscript_audit/")
                or rel == "tests/test_round18_manuscript_audit.py"), rel
