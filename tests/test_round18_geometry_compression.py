"""Tests for the Round-18 lane `round18_geometry_compression`."""

from __future__ import annotations

import hashlib
import json
from fractions import Fraction
from pathlib import Path

from experiments.round18_geometry_compression import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments" / "round18_geometry_compression"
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
    assert RESULTS["lane"] == "round18_geometry_compression"
    assert RESULTS["owner"] == "round18-geometry-compression"
    assert RESULTS["round"] == 18
    assert RESULTS["prefix"] == "R18COMP-"
    assert RESULTS["command"] == "python3 -m experiments.round18_geometry_compression.run_all"
    assert RESULTS["test_command"] == "python3 -m pytest -q tests/test_round18_geometry_compression.py"
    data = (LANE / "data" / "results.json").read_bytes()
    assert hashlib.sha256(data).hexdigest() == MANIFEST["results_sha256"]
    assert len(data) == MANIFEST["results_bytes"]
    for name, want in MANIFEST["source_sha256"].items():
        p = ROOT / name
        assert p.exists(), name
        assert hashlib.sha256(p.read_bytes()).hexdigest() == want, name
    assert "tests/test_round18_geometry_compression.py" in MANIFEST["source_sha256"]
    assert MANIFEST["test_command"] == "python3 -m pytest -q tests/test_round18_geometry_compression.py"
    assert MANIFEST["notes_file"] == "notes.md"
    assert MANIFEST["check_count"] == RESULTS["summary"]["check_count"]
    assert MANIFEST["claim_count"] == 18
    rebuilt = (json.dumps(run_all.build_results(), sort_keys=True, indent=2) + "\n").encode()
    assert hashlib.sha256(rebuilt).hexdigest() == MANIFEST["results_sha256"]


def test_claims_schema_and_statuses():
    lines = (LANE / "claims.tsv").read_text().splitlines()
    rows = [line.split("\t") for line in lines]
    assert rows[0] == ["id", "claim", "status", "evidence", "source",
                       "assumptions", "strongest_objection", "owner", "round"]
    assert len(rows) - 1 == 18
    seen = set()
    for i, r in enumerate(rows[1:], 1):
        assert len(r) == 9, r[0]
        assert r[0] == f"R18COMP-{i:02d}"
        assert r[0] not in seen
        seen.add(r[0])
        assert r[7] == "round18-geometry-compression"
        assert r[8] == "18"
        assert r[2] in {"proved", "independently reproduced",
                        "numerically supported", "conjectural", "refuted"}
        assert all(cell.strip() for cell in r)


def test_hygiene_no_float_no_sibling_no_rng():
    assert not _has_float(RESULTS)
    for rel in ["experiments/round18_geometry_compression/core.py",
                "experiments/round18_geometry_compression/sections.py",
                "experiments/round18_geometry_compression/run_all.py"]:
        text = (ROOT / rel).read_text()
        assert "numpy" not in text
        assert "scipy" not in text
        assert "import random" not in text
        assert "import time" not in text
        assert "datetime" not in text
        assert "math.log" not in text
        assert "float(" not in text
        assert "math.sqrt" not in text
    for rel in ["experiments/round18_geometry_compression/core.py",
                "experiments/round18_geometry_compression/sections.py"]:
        text = (ROOT / rel).read_text()
        assert "experiments.round17_" not in text
        assert "from experiments" not in text
        assert "import experiments" not in text
    assert "Fraction(" not in json.dumps(RESULTS)


def test_all_declared_checks_pass():
    checks = RESULTS["checks"]
    assert len(checks) == RESULTS["summary"]["check_count"] == 41
    assert all(x["ok"] for x in checks), [x["name"] for x in checks if not x["ok"]]
    assert RESULTS["summary"]["all_checks_passed"] is True


def test_slice_space_wedderburn_and_symbolic_rank_spectrum():
    wed = core.wedderburn_data()
    assert wed["conjugated_equals_I2_tensor_rho"] is True
    assert wed["det_P"] == -4
    checks = results_checks = {x["name"]: x["ok"] for x in RESULTS["checks"]}
    assert results_checks["wedderburn_compression_exact"] is True
    sym = core.symbolic_pauli_rank_certificate()
    assert sym["det_B_equals_det_X_squared"] is True
    assert sym["all_3x3_minors_divisible_by_det_X"] is True
    assert sym["square_2x2_minor_identities"] is True
    assert sym["num_3x3_minors_checked"] == 16
    assert RESULTS["slice_spaces"]["symbolic_rank_spectrum"]["det_X_polynomial"] == (
        "c0^2-c1^2-c2^2+c3^2")
    # real rank spectrum matches the symbolic conclusion
    basis = core.slice_matrices("pauli")
    ranks = set()
    for coeff in core._product_ranges([3] * 4):
        cc = [k - 1 for k in coeff]
        M = [[sum(cc[a] * basis[a][i][j] for a in range(4))
              for j in range(4)] for i in range(4)]
        ranks.add(core.rank_q(M))
    assert ranks <= {0, 2, 4}
    assert 2 in ranks and 4 in ranks


def test_trivial_fourier_and_alternating_slices():
    fou = core.fourier_diagonalisation_certificate()
    assert fou["F_M_a_F_inverse_diagonal"] is True
    assert fou["rank_one_element_in_W_triv_exact"] is True
    assert fou["minrank_W_triv"] == 1
    alt = core.alternating_equivalence_certificate()
    assert alt["M_a_alt_equals_s_a_D_M_a_triv_D"] is True
    assert alt["minrank_W_alt"] == 1
    assert core.gf_w_pauli_equivalence_check(3)["M_a_P_equals_P_B_a"] is True


def test_compression_classification_and_Q_pauli():
    gf3 = RESULTS["compression"]["gf3_exhaustive_classification"]
    assert gf3["classes_checked"] == 1600
    assert gf3["dim_histogram"] == {"3": 64, "4": 1536}
    assert gf3["max_diagonal_rank_one_batch_histogram"] == {
        "0": 576, "1": 768, "2": 256}
    assert gf3["diagonal_3space_count"] == 0
    neg = RESULTS["compression"]["rational_negative_control"]
    assert neg["image_dim"] == 4
    assert neg["three_independent_rank_one_matrices_found"] is True
    assert neg["left_factor_rank"] == 2
    assert neg["diagonal_3space_present"] is False
    # T_pauli box and rank forcing
    pauli4 = core.twisted_tensor_4("pauli")
    box = core.box_restriction_certificate(
        pauli4, (4, 4, 4, 4), [[0, 1], [0, 2], [0, 3], [0, 3]])
    assert box["ok"] is True
    assert core.singleton_flattening_ranks(pauli4, 4) == [4, 4, 4, 4]
    assert core.singleton_flattening_ranks(core.unit_tensor(3, 4), 4) == [3, 3, 3, 3]
    assert RESULTS["compression"]["corollary_q_pauli"]["conclusion"] == "Q(T_pauli) = 2"


def test_rank_loci_and_minor_constraint_systems():
    table = RESULTS["rank_loci"]["rank_distribution_tables"]
    assert table["pauli_slice"]["3"]["rank_counts"] == {"0": 1, "2": 32, "4": 48}
    assert table["triv_slice"]["3"]["rank_counts"] == {
        "0": 1, "1": 8, "2": 24, "3": 32, "4": 16}
    assert table["std_slice"]["5"]["rank_counts"] == {
        "0": 1, "2": 144, "4": 480}
    assert table["D3"]["3"]["rank_counts"] == {
        "0": 1, "1": 6, "2": 12, "3": 8}
    minors = RESULTS["rank_loci"]["minor_constraint_systems"]
    assert minors["pauli_slice"]["3"]["nonzero_global_sections"] == 0
    assert minors["triv_slice"]["3"]["nonzero_global_sections"] == 8
    assert minors["triv_slice"]["5"]["nonzero_global_sections"] == 16
    assert minors["D3"]["5"]["nonzero_global_sections"] == 12
    assert minors["pauli_slice"]["3"]["quadratic_form_rank"] == 10
    assert minors["triv_slice"]["3"]["quadratic_form_rank"] == 6
    assert RESULTS["rank_loci"]["closed_form_checks_all_ok"] is True


def test_evaluation_matroids_and_contraction_identity():
    wed = core.wedderburn_data()
    info_p = core.eval_matroid_info(core.slice_matrices("pauli"))
    info_std = core.eval_matroid_info(wed["I2_tensor_M2_basis"])
    assert info_p["num_loops"] == 0 and info_p["parallel_class_sizes"] == [4, 4, 4, 4]
    assert info_std["num_loops"] == 8 and info_std["parallel_class_sizes"] == [2, 2, 2, 2]
    assert info_p["parallel_class_sizes"] != info_std["parallel_class_sizes"]
    info_d3 = core.eval_matroid_info(core.diagonal_algebra_basis(3))
    assert info_d3["num_loops"] == 6 and info_d3["parallel_class_sizes"] == [1, 1, 1]
    # contraction formula verified directly on a small catalogue instance
    cells = [(i, j) for i in range(2) for j in range(4)]
    contr = core.contraction_identity_check(core.slice_matrices("trivial"), cells)
    assert contr["identity_holds"] is True
    assert contr["pairs_verified"] == 6561
    # M_2(F_3) sharp classification
    m2 = RESULTS["matroids"]["gf3_M2_subspace_classification"]
    assert m2["nonzero_subspaces_total"] == 211
    assert m2["all_subspaces_total"] == 212
    assert m2["nonzero_subspace_counts_by_dim"] == {
        "1": 40, "2": 130, "3": 40, "4": 1}
    assert m2["dual_involution_holds"] is True


def test_regularized_invariants_duality_and_negatives():
    md = core.minrank_data()
    assert all(r["witness_valid"] for r in md["rows"])
    assert len(md["complement_rows"]) == 6
    assert all(r["orth_complement_ok"] for r in md["complement_rows"])
    assert md["double_complement_W_std_ok"] is True
    nm = core.minrank_nonmonotone_certificate()
    assert nm["slice_minrank_T"] == 1
    assert nm["slice_minrank_S"] == 3
    assert nm["strict_increase"] is True
    assert all(x["minrank_D_r"] == 1 for x in nm["normalization_failures"])
    tp = core.tensor_power_minrank_certificate()
    assert tp["minrank_W_std_power1"] == 2
    assert tp["minrank_W_std_power2"] == 4
    assert tp["minrank_W_triv_power1"] == 1
    assert tp["minrank_W_triv_power2"] == 1
    assert tp["ranks_of_I4_tensor_Eij_basis"] == [4]
    gl = core.gl_equivalence_algebra_tensors()
    assert gl["fourier_A_triv_equals_16_unit4"] is True
    assert gl["local_maps_apply_M2_equals_A_pauli"] is True
    comp = RESULTS["regularized_duality"]["A_triv_A_pauli_comparison"]
    assert comp["flattening_ranks_equal"] is True
    assert comp["Qtilde_triv"] == 4 and comp["Qtilde_pauli"] == 4
    assert comp["slice_minrank_triv"] == 1 and comp["slice_minrank_pauli"] == 2
    assert RESULTS["open_and_negative"]["scope_summary"]["new_spectral_point"] is False


def test_sources_startup_provenance_recorded():
    src = RESULTS["sources"]
    for rid in ["my0s2c9hkvzrrr", "my0s2y20ye81kf", "my0s3ih64byt2n"]:
        assert rid in src["startup_web_search_response_ids"]
    keys = {s["key"] for s in src["sources"]}
    assert {"CVZ18", "WZ26", "Str87", "HP21", "COMMITTED_SIBLINGS"} <= keys
    w_json = json.dumps(src)
    assert "10.1090/bull/1880" in w_json
    assert "10.1515/crll.1987.375-376.406" in w_json
    assert "my0s2fuqisiayo" in src["unused_misfetch_response_ids"]
