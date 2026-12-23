"""Tests for Round-17 Wave-9 lane `round17_tcsf`."""

from __future__ import annotations

import hashlib
import json
from fractions import Fraction
from pathlib import Path

from experiments.round17_tcsf import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments" / "round17_tcsf"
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


def test_results_schema_manifest_hashes():
    assert RESULTS["lane"] == "round17_tcsf"
    assert RESULTS["owner"] == "round17-tcsf"
    assert RESULTS["round"] == 17
    assert RESULTS["prefix"] == "R17TCSF-"
    assert RESULTS["command"] == "python3 -m experiments.round17_tcsf.run_all"
    assert RESULTS["test_command"] == "python3 -m pytest -q tests/test_round17_tcsf.py"
    data = (LANE / "data" / "results.json").read_bytes()
    assert hashlib.sha256(data).hexdigest() == MANIFEST["results_sha256"]
    assert len(data) == MANIFEST["results_bytes"]
    for name, want in MANIFEST["source_sha256"].items():
        p = ROOT / name
        assert p.exists(), name
        assert hashlib.sha256(p.read_bytes()).hexdigest() == want, name
    assert MANIFEST["test_command"] == "python3 -m pytest -q tests/test_round17_tcsf.py"
    assert MANIFEST["notes_file"] == "notes.md"
    assert MANIFEST["check_count"] == RESULTS["summary"]["check_count"] == 14
    assert MANIFEST["check_failures"] == RESULTS["summary"]["check_failures"] == 0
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
    statuses = set()
    for r in rows[1:]:
        assert len(r) == 9, r[0]
        assert r[0] not in seen
        seen.add(r[0])
        assert r[0] == "R17TCSF-%02d" % int(r[0].split("-")[1])
        assert r[7] == "round17-tcsf"
        assert r[8] == "17"
        assert r[2] in {"proved", "independently reproduced",
                        "numerically supported", "conjectural", "refuted"}
        statuses.add(r[2])
        assert all(cell.strip() for cell in r)
    assert {"proved", "independently reproduced", "conjectural", "refuted"} <= statuses


def test_hygiene_no_float_no_sibling_no_rng():
    assert not _has_float(RESULTS)
    for rel in ["experiments/round17_tcsf/core.py",
                "experiments/round17_tcsf/sections.py",
                "experiments/round17_tcsf/run_all.py"]:
        text = (ROOT / rel).read_text()
        assert "numpy" not in text
        assert "scipy" not in text
        assert "import random" not in text
        assert "import time" not in text
        assert "datetime" not in text
        assert "math.log" not in text
        assert "float(" not in text
        assert "math.sqrt" not in text
    for rel in ["experiments/round17_tcsf/core.py",
                "experiments/round17_tcsf/sections.py"]:
        text = (ROOT / rel).read_text()
        assert "experiments.round17_" not in text
        assert "from experiments" not in text
    assert "Fraction(" not in json.dumps(RESULTS)
    assert RESULTS["startup_web_search"]["executed_before_edits"] is True


def test_all_declared_checks_pass():
    checks = RESULTS["checks"]
    assert len(checks) == RESULTS["summary"]["check_count"] == 14
    assert all(x["ok"] for x in checks), [x["name"] for x in checks if not x["ok"]]
    assert RESULTS["summary"]["all_checks_passed"] is True
    assert RESULTS["summary"]["check_failures"] == 0


def test_support_and_pauli_phase_recomputation():
    for n in (1, 2):
        sc = core.support_certificate(n, check_xor_closure=False)
        assert sc["expected_support_size"] == 16 ** n
        for kind in ("trivial", "pauli"):
            kd = sc["kinds"][kind]
            assert kd["support_size"] == 16 ** n
            assert kd["support_equals_Ab_AxorB_duplicated"] is True
            assert kd["coordinate3_equals_coordinate4"] is True
            assert kd["marginal_counts_ok"] is True
            assert kd["all_coefficients_nonzero"] is True
            assert kd["all_coefficients_in_pm1"] is True
        Tt, _ = core.twisted_power("trivial", n)
        Tp, _ = core.twisted_power("pauli", n)
        assert set(Tt.keys()) == set(Tp.keys())
        assert sorted(set(Tt.values())) == [1]
        assert sorted(set(Tp.values())) == [-1, 1]
        N = 4 ** n
        assert len(Tt) == N * N
        for A in range(N):
            for B in range(N):
                key = (A, B, A ^ B, A ^ B)
                assert Tt[key] == 1
                assert Tp[key] == core.pauli_phase_power(A, B, n)


def test_cut_profiles_flattening_and_scope():
    dims4 = (4, 4, 4, 4)
    for kind in ("trivial", "pauli"):
        prof = core.cut_profile(core.twisted_tensor(kind), dims4)
        assert prof == [4, 4, 16, 4, 16, 4, 4]
        for n in (1, 2):
            fs = core.flattening_structure_certificate(n, kind)
            assert fs["rows"] == 4 ** n
            assert fs["max_column_nonzero_count"] == 1
            assert fs["every_row_nonzero"] is True
            assert fs["structural_rank_equals_rows"] is True
            assert fs["rank"] == 4 ** n
    assert RESULTS["cut_profiles"]["T_trivial"] == [4, 4, 16, 4, 16, 4, 4]
    c4 = core.graph_tensor_c4_profile()
    assert c4["cut_profile"] == [4, 4, 16, 4, 4, 4, 4]
    assert c4["cut_profile"] != RESULTS["cut_profiles"]["T_trivial"]


def test_box_tcs_equivalence_and_explicit_boxes():
    for m in (1, 2):
        bf = core.brute_force_box_tcs_equivalence(m)
        assert bf["equivalence_ok"] is True
        assert bf["mismatches"] == 0
    assert RESULTS["box_tcs_equivalence"]["m2"]["equal_size_triples_checked"] == 346
    # single-copy boxes
    for kind in ("trivial", "pauli"):
        cs = core.monomial_box_certificate(1, kind, *core.SINGLE_SIGNED_BOX)
        cu = core.monomial_box_certificate(1, kind, *core.SINGLE_UNSIGNED_BOX)
        assert cs["certified_monomial_restriction"] is True and cs["r"] == 2
        assert cu["certified_monomial_restriction"] is True and cu["r"] == 2
        assert cs["restricted_equals_unit_tensor"] is True
    signed_pauli = RESULTS["box_certificates"]["single_copy"]["signed_pauli"]
    assert signed_pauli["coefficients"] == [1, -1]
    assert signed_pauli["last_leg_weights"] == ["1", "-1"]
    # square r=6 boxes (both witness and prior explicit)
    for kind in ("trivial", "pauli"):
        for box in (core.SQUARE_WITNESS_BOX, core.PRIOR_EXPLICIT_BOX):
            c = core.monomial_box_certificate(2, kind, *box)
            assert c["certified_monomial_restriction"] is True and c["r"] == 6
            assert c["restricted_equals_unit_tensor"] is True
            assert c["matching"] is True
    assert RESULTS["box_certificates"]["square_r6"]["witness_pauli"]["minus_one_count"] == 2
    assert RESULTS["box_certificates"]["square_r6"]["prior_pauli"]["minus_one_count"] == 3
    # direct exact rescaling identity on the witness box
    Tp, _ = core.twisted_power("pauli", 2)
    cert = core.monomial_box_certificate(2, "pauli", *core.SQUARE_WITNESS_BOX)
    selected = cert["selected_lists"]
    weights = [Fraction(s) for s in cert["last_leg_weights"]]
    out = core.apply_monomial_restriction(Tp, selected, weights)
    assert out == {(j, j, j, j): Fraction(1) for j in range(6)}


def test_bounded_tcs_search_recomputed():
    r23 = core.search_tcs(2, 3, node_cap=1000000)
    assert r23["solutions"] == 0 and r23["exhaustive"] is True
    Tp2, _ = core.twisted_power("pauli", 2)
    r46 = core.search_tcs(4, 6, node_cap=1000000, coeff_tensor=Tp2)
    assert r46["solutions"] == 10752
    assert r46["nodes"] == 247537
    assert r46["exhaustive"] is True and r46["node_cap_hit"] is False
    assert r46["coefficient_stats"]["checked_solutions"] == 10752
    assert r46["coefficient_stats"]["all_coefficients_nonzero"] is True
    assert r46["coefficient_stats"]["all_coefficients_pm1"] is True
    assert r46["coefficient_stats"]["all_last_leg_distinct"] is True
    assert r46["coefficient_stats"]["minus_one_coefficient_count"] == 18432
    assert r46["coefficient_stats"]["plus_one_coefficient_count"] == 46080
    r47 = core.search_tcs(4, 7, node_cap=1000000)
    assert r47["solutions"] == 0
    assert r47["nodes"] == 247537
    assert r47["exhaustive"] is True and r47["node_cap_hit"] is False
    assert RESULTS["small_case_tcs_searches"]["tau"] == {"1": 1, "2": 2, "4": 6}
    assert RESULTS["small_case_tcs_searches"]["size_one_witness_ok"] is True
    witness = RESULTS["small_case_tcs_searches"]["searches"]["m4_r6"]["witness"]
    assert witness["A"] == [0, 1, 4, 6, 9, 10]
    assert witness["B"] == [0, 2, 8, 11, 14, 15]
    assert witness["C"] == [0, 3, 5, 7, 12, 13]
    assert witness["A"] == core.SQUARE_WITNESS_BOX[0]
    assert witness["B"] == core.SQUARE_WITNESS_BOX[1]
    assert witness["C"] == core.SQUARE_WITNESS_BOX[2]


def test_endpoint_kleinberg_kss_arithmetic():
    ep = core.endpoint_arithmetic_certificate()
    cmp = ep["comparisons"]
    assert cmp["x_gt_sqrt6"] is True and cmp["x_lt_sqrt6"] is False
    assert cmp["x_gt_sqrt5"] is True
    assert cmp["x_gt_5_over_2"] is True
    assert cmp["x_gt_3"] is True and cmp["x_gt_2"] is True
    assert cmp["x_lt_4"] is True and cmp["x_lt_6"] is True
    assert cmp["sqrt6_lt_5_over_2"] is True
    assert cmp["x_squared_gt_6"] is True and cmp["x_squared_lt_16"] is True
    assert ep["x_cubed"] == "729/16"
    assert ep["x6_num"] == 531441 and ep["x6_den"] == 256
    assert ep["rational_bracket"]["exact_cube_check"] is True
    # exact rational check of the bracket by integer cubes
    scale = 10 ** 6
    assert 729 * scale ** 3 > 16 * 3571652 ** 3
    assert 729 * scale ** 3 < 16 * 3571653 ** 3
    kss = core.kss_q2_theta_certificate()
    assert kss["derivative_negative_below_half"] is True
    assert kss["derivative_positive_above_half"] is True
    assert kss["theta"] == "3/2^{2/3}"
    assert kss["theta_cubed"] == "27/4"
    assert kss["theta_squared"] == "9/2^{4/3}"
    kl = core.kleinberg_bound_certificate({1: 1, 2: 2, 4: 6})
    assert [(r["m"], r["dim_L_exact"], r["kleinberg_upper_exact"],
             r["kleinberg_upper_abstract"]) for r in kl["rows"]] == [
        (1, 1, 3, 6), (2, 1, 3, 6), (4, 5, 15, 24)]
    assert all(r["tau_le_exact_upper"] and r["sum_lt_2_single_binomial"]
               for r in kl["rows"])


def test_asymptotic_interval_and_open_ledger():
    asym = RESULTS["asymptotic_subrank"]
    assert asym["monomial_asymptotic_subrank_exact"]["T_trivial"] == "9/2^{4/3}"
    assert asym["monomial_asymptotic_subrank_exact"]["T_pauli"] == "9/2^{4/3}"
    assert asym["subrank_interval"]["T_trivial"]["lower"] == "9/2^{4/3}"
    assert asym["subrank_interval"]["T_trivial"]["upper"] == "4"
    assert asym["subrank_interval"]["T_pauli"]["lower"] == "9/2^{4/3}"
    assert asym["subrank_interval"]["T_pauli"]["upper"] == "4"
    assert asym["prior_interval"]["T_trivial"]["lower"] == "sqrt(6)"
    assert asym["subrank_interval"]["T_trivial"]["lower_exact_for_Q_tilde"] is False
    assert asym["subrank_interval"]["T_pauli"]["lower_exact_for_Q_tilde"] is False
    assert asym["exact_Q_tilde_known"] is False
    assert len(RESULTS["open_ledger"]) == 6
    assert len(RESULTS["honest_negatives"]) == 7
    assert "9/2^{4/3}" in RESULTS["open_ledger"][0]
    assert "9/2^{4/3}" in RESULTS["open_ledger"][1]
    # imported prior data and scope
    imported = RESULTS["imported_prior_results"]
    assert imported["prior_monomial_box_max_n2"]["T_trivial_square"] == 6
    assert imported["prior_monomial_box_max_n2"]["T_pauli_square"] == 6
    assert imported["prior_monomial_box_max_n2"]["OA_plus_square"] == 9
    assert imported["wave4_pauli_scope"]["partial_transpose_rho01_rank"] == {
        "T_trivial": 4, "T_pauli": 16}
    assert imported["prior_search_witness_agreement"]["matches_our_search_witness"] is True
    assert "not LU/GL-equivalent" in RESULTS["scope_notes"]["pauli_rescaling_scope"]
    assert "[4,4,16,4,4,4,4]" in RESULTS["scope_notes"]["graph_tensor_scope"]


def test_sources_and_startup():
    src = RESULTS["sources"]["primary"]
    by_key = {s["key"]: s for s in src}
    for req in ("KLEINBERG16", "KSS16", "CVZ17", "CVZ_GRAPH", "VC17",
                "STR87", "STR88", "STR91", "ELKIN11", "FUKLEINBERG14",
                "BCCGNSU17", "PEABODY16"):
        assert req in by_key
    k = by_key["KLEINBERG16"]
    assert "1605.08416v1" in k["arxiv"]
    assert "26 May 2016" in k["version_date"]
    assert "Theorem 1" in " ".join(k["used"])
    assert "Definition 1" in " ".join(k["used"])
    assert len(k["source_archive_sha256"]) == 64
    assert k["source_archive_sha256"] == (
        "4a098cb69e9a9bf22d8a62e34c879376e2ce108619f3ac055b5ebc4ebfe349d3")
    kss = by_key["KSS16"]
    assert "1607.00047v3" in kss["arxiv"]
    assert kss["doi"] == "10.19086/da.3734"
    assert "Discrete Analysis 2018:12" in kss["journal"]
    assert len(kss["source_archive_sha256"]) == 64
    cvz = by_key["CVZ17"]
    assert "1709.07851v3" in cvz["arxiv"]
    assert cvz["doi"] == "10.1090/jams/996"
    assert "J. Amer. Math. Soc." in cvz["journal"]
    assert "M-restriction" in cvz["quoted"]["free_diagonal"]
    st = RESULTS["startup_web_search"]
    assert st["executed_before_edits"] is True
    assert st["search_response_ids"] == ["my0ohkuvxsnlfb", "my0ohj9jpt6zss"]
    assert len(st["queries"]) == 6
    assert len(st["fetch_response_ids"]) == 4
    assert len(st["direct_eprint_downloads"]) == 5
    assert "1607.00047" in st["failed_fetches"][0]
    # all stored source archive hashes are 64 hex chars
    for d in st["direct_eprint_downloads"]:
        assert len(d["sha256"]) == 64
        assert all(ch in "0123456789abcdef" for ch in d["sha256"])
