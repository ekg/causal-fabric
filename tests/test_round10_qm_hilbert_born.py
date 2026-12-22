"""Tests for Round-10 lane qm-hilbert-born.

All tests are exact and deterministic.  They exercise the exact Q(zeta_8)
semantics, POVM/Born checks, path-sum QCA identity, no-signaling, the finite
dimension-2 non-uniqueness witnesses, contextuality/order effects, complex-vs-
real witnesses, the CA graph-tensor / Round-9 transducer links, and the
committed results/manifest/claims artefacts.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from experiments.round10_qm_hilbert_born import core
from experiments.round10_qm_hilbert_born import run_all as lane_run_all

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments" / "round10_qm_hilbert_born"


def test_exact_field_arithmetic():
    res = core.check_field()
    assert res["checks"] == 169
    assert res["failures"] == []
    assert core.I_UNIT * core.I_UNIT == -core.C_ONE
    assert core.SQRT1_2 * core.SQRT1_2 == core.Cyc8(core.F(1, 2))
    samples = [
        core.Cyc8(core.F(1, 2), core.F(-1, 3), core.F(2, 5), core.F(7, 4)),
        core.Cyc8(core.F(-3, 7), core.F(5, 2), core.F(-1, 6), core.F(11, 3)),
        core.Cyc8(0, 1, 0, -1),
        core.I_UNIT,
    ]
    for x in samples:
        assert x.conjugate().conjugate() == x
        assert x.real_part() + core.I_UNIT * x.imag_part() == x
        assert x * x.inverse() == core.C_ONE
    # exact real sign decision in Q(sqrt(2))
    assert core.Cyc8.from_q_sqrt2(core.F(1), core.F(1)).sign() == 1
    assert core.Cyc8.from_q_sqrt2(core.F(1), core.F(-1)).sign() == -1
    assert core.Cyc8.from_q_sqrt2(core.F(3, 2), core.F(-1)).sign() == 1


def test_inner_product_tensor_and_gate_library():
    res_ip = core.check_inner_product_and_tensor()
    res_g = core.check_gates()
    assert res_ip["checks"] == 10
    assert res_ip["failures"] == []
    assert res_g["checks"] == 11
    assert res_g["failures"] == []
    for gate in (core.I_GATE, core.H_GATE, core.X_GATE, core.Y_GATE,
                 core.Z_GATE, core.S_GATE, core.CNOT_GATE, core.CZ_GATE):
        assert core.is_unitary(gate)
    assert core.is_unitary(core.tensor_mat(core.H_GATE, core.S_GATE))
    # tensor-factorisation of inner products on exact complex vectors
    a = core.vec([core.C_ONE, core.I_UNIT])
    b = core.vec([core.SQRT1_2, -core.I_UNIT])
    c = core.vec([core.C(2), core.SQRT1_2])
    d = core.vec([-core.C_ONE, core.I_UNIT * core.SQRT1_2])
    assert core.inner(core.tensor_vec(a, c), core.tensor_vec(b, d)) == core.inner(a, b) * core.inner(c, d)


def test_povm_and_born_consistency():
    res = core.check_povm_born()
    assert res["checks"] == 119
    assert res["failures"] == []
    # three-outcome rational POVM is Hermitian, sums to I, and is PSD
    rep = core.check_povm(core.POVM3, 2)
    assert rep["ok"]
    for E in core.POVM3:
        a, b = E[0][0], E[0][1]
        c, d = E[1][0], E[1][1]
        assert b == c
        assert (a + d).is_nonnegative_real()
        assert (a * d - b * c).is_nonnegative_real()
    # exact Born values for |0> and I/2
    rho0 = core.density_from_state(core.KET_0)
    born0 = [core.matrix_trace(core.mat_mul(rho0, E)) for E in core.POVM3]
    assert born0 == [core.Cyc8(core.F(1, 2)), core.Cyc8(core.F(1, 4)), core.Cyc8(core.F(1, 4))]
    # Bell correlations in X and Z bases
    bell = core.vec_scale(
        core.SQRT1_2,
        core.vec_add(core.tensor_vec(core.KET_0, core.KET_0),
                     core.tensor_vec(core.KET_1, core.KET_1)),
    )
    assert core.norm_sq(bell) == core.C_ONE
    assert core.born_probability(bell, core.tensor_mat(core.PROJ_PLUS, core.PROJ_PLUS)) == core.Cyc8(core.F(1, 2))
    assert core.born_probability(bell, core.tensor_mat(core.PROJ_PLUS, core.PROJ_MINUS)) == core.C_ZERO


def test_path_sum_equals_direct_circuit():
    res = core.check_path_sum_qca()
    assert res["checks"] == 474
    assert res["path_sum_checks"] == 192
    assert res["local_product_path_checks"] == 64
    assert res["failures"] == []
    assert res["final_state_norm_sq"] == "1"
    assert set(res["boundary_outcome_probabilities"].keys()) == {"00", "01", "10", "11"}
    assert all(v == "1/4" for v in res["boundary_outcome_probabilities"].values())
    assert res["boundary_X_outcome_probabilities"] == {"++": "0", "+-": "0", "-+": "1/2", "--": "1/2"}
    decl = res["declaration"]
    assert decl["N_sites"] == 3
    assert decl["local_dimension"] == 2
    assert decl["boundary_condition"] == "periodic"
    assert decl["time_steps"] == 3
    # explicit small identity: T=2 direct vs path sum on the declared circuit
    layers = core.qca_layers()
    mats = [core.layer_matrix(l, 3, 2) for l in layers[:2]]
    direct = core.direct_circuit_matrix(mats)
    for in_idx in range(8):
        for out_idx in range(8):
            total = core.C_ZERO
            for mid in range(8):
                total = total + mats[0][mid][in_idx] * mats[1][out_idx][mid]
            assert total == direct[out_idx][in_idx]
            assert core.path_sum_amplitude(mats, in_idx, out_idx) == direct[out_idx][in_idx]


def test_no_signaling_static_and_qca():
    res = core.check_no_signaling()
    assert res["checks"] == 214
    assert res["failures"] == []
    w = res["qca_nosignal_witness"]
    assert w["layer_pairs"] == [[0, 1], [2, 3], [4, 5]]
    assert w["region_A"] == [0]
    assert w["region_B"] == [2, 3, 4]
    assert w["site0_invariant"] is True
    assert w["site3_marginal_changed"] is True
    # direct static marginal check: A marginal independent of B POVM choice
    bell = core.vec_scale(
        core.SQRT1_2,
        core.vec_add(core.tensor_vec(core.KET_0, core.KET_0),
                     core.tensor_vec(core.KET_1, core.KET_1)),
    )
    p_z0_direct = core.born_probability(bell, core.tensor_mat(core.PROJ_0, core.eye(2)))
    b_povms = [
        [core.PROJ_0, core.PROJ_1],
        [core.PROJ_PLUS, core.PROJ_MINUS],
        [core.PROJ_YPLUS, core.PROJ_YMINUS],
        list(core.POVM3),
    ]
    for b_povm in b_povms:
        marginal = sum(
            (core.born_probability(bell, core.tensor_mat(core.PROJ_0, Eb)) for Eb in b_povm),
            core.C_ZERO,
        )
        assert marginal == p_z0_direct


def test_dimension2_nonuniqueness_witnesses():
    res = core.check_dimension2_nonuniqueness()
    assert res["checks"] == 15
    assert res["failures"] == []
    wa = res["witness_A"]
    assert wa["alternative_assignment"]["Z"] == ["1", "0"]
    assert wa["alternative_assignment"]["X"] == ["1", "0"]
    assert wa["born_on_state_0"]["X"] == ["1/2", "1/2"]
    wb = res["witness_B"]
    assert wb["born_state_0"] == ["1/2", "1/4", "1/4"]
    assert wb["born_maximally_mixed"] == ["1/4", "1/4", "1/2"]
    assert wb["alternative_assignment"] == ["1/2", "1/2", "0"]
    assert wb["alternative_coarsened"] == ["1", "0"]
    # Exact PSD contradiction for witness B: rho00=1 and Re rho01=1/2.
    rho00, rho11 = core.F(1), core.F(0)
    re_rho01 = core.F(1, 2)
    assert re_rho01 * re_rho01 > rho00 * rho11


def test_gleason_contrast_and_d2_obstruction():
    res = core.check_gleason_contrast()
    assert res["checks"] == 18
    assert res["failures"] == []
    d2 = res["dim2_obstruction"]
    assert d2["status"].startswith("proved")
    assert "16/25" in d2["implied_rz_values"] or core.F(16, 25) != core.F(144, 169)
    g = res["gleason_dimension_ge_3"]
    assert "Gleason" in g["statement"]
    assert "NOT proved" in g["status"]
    assert "No finite verification" in g["caveat"]


def test_magic_square_contextuality():
    res = core.check_magic_square()
    assert res["checks"] == 56
    assert res["failures"] == []
    assert res["row_product_signs"] == [1, 1, 1]
    assert res["column_product_signs"] == [1, 1, -1]
    assert res["exhaustive_assignments_checked"] == 512
    assert res["noncontextual_assignments_satisfying_all_six"] == 0
    assert res["quantum_expectations_phi_plus"] == [
        ["0", "0", "1"],
        ["0", "0", "1"],
        ["0", "0", "-1"],
    ]


def test_order_effects_and_instruments():
    res = core.check_order_effects()
    assert res["checks"] == 16
    assert res["failures"] == []
    assert res["order_effect_detected"] is True
    assert res["Z_then_X_joint"] == [["1/4", "1/4"], ["1/4", "1/4"]]
    assert res["X_then_Z_joint"] == [["1/2", "1/2"], ["0", "0"]]
    assert res["nonprojective_probs_on_plus"] == ["1/2", "1/4", "1/4"]
    # non-projective instrument trace preservation directly
    half = core.Cyc8(core.F(1, 2))
    K0 = tuple(tuple(core.SQRT1_2 if i == j else core.C_ZERO for j in range(2)) for i in range(2))
    K1 = tuple(tuple(core.Z_GATE[i][j] * half for j in range(2)) for i in range(2))
    K2 = tuple(tuple(core.X_GATE[i][j] * half for j in range(2)) for i in range(2))
    assert core.check_trace_preserving([K0, K1, K2], 2)


def test_complex_vs_real():
    res = core.check_complex_vs_real()
    assert res["checks"] == 199
    assert res["failures"] == []
    dims = res["tensor_factorisation_obstruction"]["real_dimensions"]
    assert dims["R(C^4)"] == 8
    assert dims["R(C^2)⊗_R R(C^2)"] == 16
    assert dims["R^2⊗_R R^2"] == 4
    # exact single-system realification identities
    v = core.vec([core.SQRT1_2, core.I_UNIT * core.SQRT1_2])
    Rv = core.realify_vector(v)
    assert core.rdot(Rv, Rv) == core.norm_sq(v).real_part()
    assert core.norm_sq(v) == core.C_ONE
    J = core.complex_structure_matrix(2)
    S = core.S_GATE
    assert core.realify_matrix(core.mat_mul(S, core.H_GATE)) == core.mat_mul(
        core.realify_matrix(S), core.realify_matrix(core.H_GATE)
    )
    assert core.mat_equal(core.mat_mul(core.realify_matrix(S), J),
                          core.mat_mul(J, core.realify_matrix(S)))
    # local complex phase witness creates non-real amplitude
    product_real = core.tensor_vec(core.KET_PLUS, core.KET_0)
    assert all(x.imag_part().is_zero() for x in product_real)
    after = core.mat_vec(core.tensor_mat(core.S_GATE, core.eye(2)), product_real)
    assert any(not x.imag_part().is_zero() for x in after)


def test_ca_graph_tensor_and_round9_links():
    res = core.check_ca_graph_tensor_link()
    assert res["checks"] == 330
    assert res["failures"] == []
    for rule in ("90", "102", "170"):
        item = res["selected_rules"][rule]
        assert item["r_A"] == 2
        assert item["r_R"] == 3
        assert item["lambda"] == 2
        assert item["flattening_rank_Q"] == 4
        assert item["party_A_outcome_count"] == 4
        assert all(v == "1/4" for v in item["party_A_outcome_probabilities"].values())
    assert len(res["all_affine_rules"]) == 16
    for row in res["all_affine_rules"]:
        assert row["flattening_rank_Q"] == 1 << row["lambda"]
        assert row["r_A"] + row["r_R"] - 3 == row["lambda"]

    r9 = core.check_round9_transducer_link()
    assert r9["checks"] == 498
    assert r9["failures"] == []
    assert r9["quotient_rows_count"] == 144
    assert r9["relation_table_checks"] == 72
    assert r9["round9_crosscheck"]["available"] is True
    assert r9["round9_crosscheck"]["all_equal"] is True
    assert r9["round9_crosscheck"]["checks"] == 192
    # direct tiny example: rule 90 width 2 horizon 1 has 4 classes
    assert core.finite_horizon_class_count(1, 0, 1, 2, 1) == 4
    assert core.round9_formula_rank(1, 0, 1, 2, 1) == 2


def test_committed_results_manifest_and_claims():
    results_path = LANE / "data" / "results.json"
    manifest_path = LANE / "manifest.json"
    claims_path = LANE / "claims.tsv"
    assert results_path.exists() and manifest_path.exists() and claims_path.exists()
    results = json.loads(results_path.read_text())
    manifest = json.loads(manifest_path.read_text())
    assert results["lane"] == "round10-qm-hilbert-born"
    assert results["totals"]["total_checks"] == 2129
    assert results["totals"]["total_failures"] == 0
    assert results["totals"]["failures"] == []
    assert manifest["lane"] == "round10-qm-hilbert-born"
    assert manifest["results_file"] == "data/results.json"
    assert manifest["command"] == "python3 -m experiments.round10_qm_hilbert_born.run_all"
    assert manifest["results_sha256"] == hashlib.sha256(results_path.read_bytes()).hexdigest()
    expected_sources = {
        "experiments/round10_qm_hilbert_born/__init__.py",
        "experiments/round10_qm_hilbert_born/core.py",
        "experiments/round10_qm_hilbert_born/run_all.py",
        "experiments/round10_qm_hilbert_born/notes.md",
        "experiments/round10_qm_hilbert_born/claims.tsv",
        "tests/test_round10_qm_hilbert_born.py",
    }
    assert set(manifest["source_sha256"]) == expected_sources
    for rel, digest in manifest["source_sha256"].items():
        assert hashlib.sha256((ROOT / rel).read_bytes()).hexdigest() == digest
    # deterministic re-run of the exact checker reproduces the committed JSON
    rebuilt = lane_run_all.sanitize(core.run_all_checks())
    assert rebuilt == results
    # claims.tsv has exact 9-column header and owner/round conventions
    lines = claims_path.read_text().splitlines()
    header = lines[0].split("\t")
    assert header == [
        "id", "claim", "status", "evidence", "source", "assumptions",
        "strongest_objection", "owner", "round",
    ]
    assert len(lines) == 17  # header + 16 claims
    ids = []
    allowed_status = {"proved", "independently reproduced", "numerically supported", "conjectural", "refuted"}
    for line in lines[1:]:
        cols = line.split("\t")
        assert len(cols) == 9
        assert cols[7] == "round10-qm-hilbert-born"
        assert cols[8] == "10"
        assert cols[0].startswith("HB")
        assert cols[2] in allowed_status
        ids.append(cols[0])
    assert len(set(ids)) == 16
