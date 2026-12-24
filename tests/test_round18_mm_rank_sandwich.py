"""Tests for Round-18 Wave-6 lane `round18_mm_rank_sandwich`."""

from __future__ import annotations

import hashlib
import json
from fractions import Fraction
from pathlib import Path

from experiments.round18_mm_rank_sandwich import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments" / "round18_mm_rank_sandwich"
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
    assert RESULTS["lane"] == "round18_mm_rank_sandwich"
    assert RESULTS["owner"] == "round18-mm-rank-sandwich"
    assert RESULTS["round"] == 18
    assert RESULTS["prefix"] == "R18MMR-"
    assert RESULTS["command"] == "python3 -m experiments.round18_mm_rank_sandwich.run_all"
    assert RESULTS["test_command"] == (
        "python3 -m pytest -q tests/test_round18_mm_rank_sandwich.py"
    )
    data = (LANE / "data" / "results.json").read_bytes()
    assert hashlib.sha256(data).hexdigest() == MANIFEST["results_sha256"]
    assert len(data) == MANIFEST["results_bytes"]
    for name, want in MANIFEST["source_sha256"].items():
        p = ROOT / name
        assert p.exists(), name
        assert hashlib.sha256(p.read_bytes()).hexdigest() == want, name
    assert MANIFEST["notes_file"] == "notes.md"
    assert MANIFEST["claim_count"] == 14
    assert MANIFEST["check_count"] == RESULTS["summary"]["check_count"]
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
        assert r[7] == "round18-mm-rank-sandwich"
        assert r[8] == "18"
        assert r[2] in {"proved", "independently reproduced",
                        "numerically supported", "conjectural", "refuted"}
        assert all(cell.strip() for cell in r)


def test_hygiene_no_float_no_sibling_no_rng():
    assert not _has_float(RESULTS)
    for rel in ["experiments/round18_mm_rank_sandwich/core.py",
                "experiments/round18_mm_rank_sandwich/sections.py",
                "experiments/round18_mm_rank_sandwich/run_all.py"]:
        text = (ROOT / rel).read_text()
        assert "numpy" not in text
        assert "scipy" not in text
        assert "import random" not in text
        assert "import time" not in text
        assert "datetime" not in text
        assert "math.log" not in text
        assert "float(" not in text
        assert "math.sqrt" not in text
    for rel in ["experiments/round18_mm_rank_sandwich/core.py",
                "experiments/round18_mm_rank_sandwich/sections.py"]:
        text = (ROOT / rel).read_text()
        assert "experiments.round17_" not in text
        assert "experiments.round18_" not in text
        assert "from experiments" not in text
    assert "Fraction(" not in json.dumps(RESULTS)


def test_all_declared_checks_pass():
    checks = RESULTS["checks"]
    assert len(checks) == RESULTS["summary"]["check_count"] == 13
    assert len({c["name"] for c in checks}) == len(checks)
    assert all(x["ok"] for x in checks), [x["name"] for x in checks if not x["ok"]]
    assert RESULTS["summary"]["all_checks_passed"] is True


def test_identities_and_slice_space_recomputed():
    for r, s in [(2, 2), (2, 3), (3, 3)]:
        assert core.kronecker_mm_identity(r, s)["equal"]
    for r in [2, 3, 4]:
        sl = core.slice_block_identity_check(r)
        assert sl["all_basis_slices_rank_r"]
        assert sl["rank_formula_ok"]
        assert sl["no_nonzero_slice_rank_below_r"]
        assert core.elementary_rank_lower_from_slices(r)["rank_lower_bound"] == r * r + 1
    assert core.elementary_rank_lower_from_slices(1)["valid"] is False


def test_quadratic_bounds_and_square_windows():
    assert core.simple_rect_upper(2, 2, 2) == 3
    assert core.integer_refinement_upper(2, 2, 2) == 2
    assert core.integer_refinement_upper(4, 4, 4) == 9
    assert core.integer_refinement_upper(5, 5, 5) == 15
    assert core.integer_refinement_upper(8, 8, 8) == 35
    # explicit square matchings r=1..6 verified exactly
    for r in [1, 2, 3, 4, 5, 6]:
        cert = core.verify_coordinate_triples(
            r, r, r, core.formula_square_triples(r))
        assert cert["certified"], r
    # exhaustive coordinate maxima r=2..5
    maxima = {r: core.max_coordinate_matching(r, r, r)["max_matching"]
              for r in [2, 3, 4, 5]}
    assert maxima == {2: 2, 3: 6, 4: 9, 5: 12}
    tab = {row["r"]: row for row in core.square_bounds_table()}
    assert tab[2]["window"] == [2, 2]
    assert tab[3]["window"] == [6, 6]
    assert tab[4]["window"] == [9, 9]
    assert tab[5]["window"] == [12, 14]
    assert tab[7]["window"] == [18, 27]
    assert tab[8]["window"] == [21, 35]
    assert tab[16]["window"] == [45, 135]
    assert tab[32]["window"] == [93, 527]


def test_rectangular_table_and_symmetry_recomputed():
    rect = core.rectangular_table()
    assert rect["format_count"] == 64
    assert rect["exact_count"] == 61
    assert rect["open_count"] == 3
    assert sorted(tuple(r["dims"]) for r in rect["open_rows"]) == [
        (3, 4, 4), (4, 3, 4), (4, 4, 3)]
    by = {tuple(r["dims"]): r for r in rect["rows"]}
    assert by[(2, 2, 3)]["window"] == [3, 3]
    assert by[(2, 2, 4)]["window"] == [4, 4]
    assert by[(2, 3, 4)]["window"] == [4, 4]
    assert by[(3, 3, 4)]["window"] == [6, 6]
    assert by[(3, 4, 4)]["window"] == [7, 8]
    assert by[(4, 4, 4)]["window"] == [9, 9]
    assert core.q_symmetry_checks()["table_permutation_invariant"]
    # independent exact contraction for rectangular exact values
    for dims, pats in [((2, 2, 3), [(0, 1), (-1, 2)]),
                       ((2, 3, 4), [(0, 1, 2), (-1, -1, 3)])]:
        b, a, c = dims
        tris = sorted((i, j, v) for i, p in enumerate(pats)
                      for j, v in enumerate(p) if v >= 0)
        assert core.verify_coordinate_triples(b, a, c, tris)["certified"]
    # min-dim-1 family exact formula
    m1 = core.min_dim_one_family_table()
    assert len(m1) == 37
    for row in m1:
        dims = row["dims"]
        if dims[1] == 1:
            want = min(dims[0], dims[2])
        elif dims[2] == 1:
            want = min(dims[0], dims[1])
        else:
            want = min(dims[1], dims[2])
        assert row["Q_exact"] == want
        assert row["R_equals_border_R_equals_R_tilde"] == dims[0] * dims[1] * dims[2]


def test_rank_and_border_certificates_recomputed():
    st = core.strassen_m2_certificate()
    assert st["terms"] == 7 and st["equal_to_M2"]
    m4 = core.rank_m4_upper_49_certificate()
    assert m4["term_count"] == 49 and m4["equal_to_M4"]
    for r in [2, 3, 4, 5]:
        assert core.naive_rank_upper(r)["equals_tensor"]
    # KMZ formula samples and symmetry
    assert core.kmz_border_value(2, 2, 2) == 3
    assert core.kmz_border_value(3, 3, 3) == 7
    assert core.kmz_border_value(4, 4, 4) == 12
    assert core.kmz_border_value(5, 5, 5) == 19
    assert core.kmz_border_value(8, 8, 8) == 48
    assert core.kmz_border_value(2, 2, 3) == 4
    assert core.kmz_border_value(2, 2, 4) == 4
    assert core.kmz_border_value(2, 3, 4) == 6
    assert core.kmz_border_value(3, 4, 4) == 10
    assert core.kmz_bound_symmetry_checks()["symmetric_all_permutations_1_to_4"]
    # independent numeric checks of cited bounds arithmetic
    assert 2 * 4 - 1 == 7
    assert 2 * 9 - 1 == 17
    assert 2 * 16 - 1 == 31
    assert 7 < 27 and 17 < 27 and 31 < 49


def test_asymptotic_omega_and_spectrum_statements():
    asym = core.asymptotic_data()
    assert asym["omega_upper_input"] == "2371552/1000000"
    assert asym["omega_upper_simplified"] == "74111/31250"
    assert Fraction(2371552, 1000000) == Fraction(74111, 31250)
    assert Fraction(74111, 31250) < Fraction(12, 5)
    assert 2 ** 12 < 7 ** 5
    assert 3 ** 12 < 14 ** 5
    assert 2 ** 24 < 32 ** 5
    assert 2 ** 24 < 49 ** 5
    assert asym["conditional_flags"]["omega_gt_2_proved"] is False
    assert asym["conditional_flags"]["no_omega_gt_2_claim"] is True
    assert asym["power_bounds"]["M2"]["Q_tilde"] == 4
    assert asym["power_bounds"]["M2"]["R_tilde"] == "2^omega"
    assert asym["power_bounds"]["M4"]["Q_tilde"] == 16
    assert asym["power_bounds"]["M4"]["R_tilde"] == "4^omega"
    assert RESULTS["asymptotic_spectrum"]["power_bounds"]["M2"]["Rtilde_lt_7"]


def test_twisted_group_algebra_recomputed():
    tw = core.twisted_algebra_data()
    assert tw["pauli_products_all_16_ok"]
    assert tw["pauli_cocycle_all_64_ok"]
    assert tw["pauli_basis_rank"] == 4
    assert tw["after_leg3_bit_swap_equals_4_M2"]
    assert tw["fourier_H2_equals_4I"]
    assert tw["fourier_S_trivial_equals_16_unit4"]
    assert tw["invariants"]["S_pauli"]["Q"] == 2
    assert tw["invariants"]["S_pauli"]["R"] == 7
    assert tw["invariants"]["S_pauli"]["Q_tilde"] == 4
    assert tw["invariants"]["S_trivial"]["Q_tilde"] == 4
    assert tw["invariants"]["S_trivial"]["R"] == 4


def test_t_g3_profile_lower_and_boxes_recomputed():
    prof = core.t_g3_profile()
    assert prof["support"] == 64
    assert prof["profile"] == [8, 8, 64, 8, 64, 8, 8]
    assert prof["min_singleton_rank"] == 8
    assert prof["crossing_cut_mask5_rank"] == 64
    assert prof["balanced_singleton_marginals"]["balanced"]
    low = core.t_g3_lower_certificate()
    assert low["certified"] and low["r"] == 4 and low["N"] == 8
    assert core.clean_box_group_max(2)["r"] == 2
    assert core.clean_box_group_max(3)["r"] == 2
    assert RESULTS["t_g3"]["Q_window"] == [4, 7]
    assert RESULTS["t_g3"]["rank_equals_border_rank"] == 64


def test_graph_obstruction_and_sources_recorded():
    g = core.graph_obstruction_k3()
    assert g["total_3_regular_bipartite_graphs_5x5"] == 2040
    assert g["block_form_graphs"] == 600
    assert g["total_block_forms"] == 600
    assert g["graphs_with_multiple_block_forms"] == 0
    assert g["block_form_unique_repeated_class"] == 600
    assert g["block_structure_matches_repeated_class"] == 600
    src = RESULTS["sources"]
    keys = [s["key"] for s in src["primary"]]
    for k in ["HEXAGON2612", "KMZ20", "WZ25", "VZ26", "CVZ23",
              "LANDSBERG06", "STRASSEN69_87", "VVWXZ24", "CLVW20",
              "ALMAN_LI26"]:
        assert k in keys
    blob = json.dumps(src)
    assert "2612.04515" in blob and "my0ydngz2w0r0n" in blob
    assert "my0yefn5mnz3je" in blob
    assert "Theorem 4.22" in blob
    assert "Theorem 6.1" in blob
    assert "omega <= 2.371552" in blob
    assert RESULTS["open_ledger"]["no_priority_claim"] is True
    assert RESULTS["open_ledger"]["open"]
    assert RESULTS["open_ledger"]["honest_negatives"]
    assert RESULTS["open_ledger"]["conditional_dependencies"]
