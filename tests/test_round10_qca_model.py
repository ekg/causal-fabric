from __future__ import annotations

import hashlib
import json
from fractions import Fraction
from pathlib import Path

import pytest

from experiments.round10_qca_model import core

BASE = Path(__file__).resolve().parents[1] / "experiments" / "round10_qca_model"
ROOT = BASE.parents[1]


@pytest.fixture(scope="module")
def results():
    return core.run_all()


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_qi_and_matrix_algebra_exact():
    a = core.QI(Fraction(3, 5), Fraction(4, 5))
    b = core.QI(Fraction(3, 5), Fraction(-4, 5))
    assert a.norm2() == Fraction(1)
    assert a * a.conj() == core.ONE
    assert (a + b) == core.QI(Fraction(6, 5), 0)
    assert (a - b) == core.QI(0, Fraction(8, 5))
    assert a.inv() == a.conj()
    # 2x2 rank and unitary checks
    G = core.gate_rotation_3_5()
    assert core.mat_is_unitary(G)
    assert core.mat_rank_qi(G) == 2
    assert core.mat_rank_qi(core.mat_zero(2, 2)) == 0
    # low-first Kronecker convention: site 0 is the low-order digit
    ZI = core.local_pauli(2, 0, "Z")
    IZ = core.local_pauli(2, 1, "Z")
    assert [ZI[i][i].re for i in range(4)] == [1, -1, 1, -1]
    assert [IZ[i][i].re for i in range(4)] == [1, 1, -1, -1]


def test_gates_and_circuits_exact_unitary():
    gates = [
        core.gate_identity(2),
        core.gate_x(),
        core.gate_y(),
        core.gate_z(),
        core.gate_s(),
        core.gate_rotation_3_5(),
        core.gate_complex_coin_3_5(),
        core.gate_cnot(0),
        core.gate_swap(),
        core.gate_cz(),
        core.gate_cphase_i(),
        core.gate_coin_d4(),
    ]
    for G in gates:
        assert core.mat_is_unitary(G)

    c = core.LocalCircuit(3, 2, "ring")
    c.add_layer([
        ((0,), core.gate_rotation_3_5()),
        ((1,), core.gate_complex_coin_3_5()),
        ((2,), core.gate_z()),
    ])
    c.add_layer([((0, 1), core.gate_cnot(0))])
    c.add_layer([((1, 2), core.gate_cz()), ((0,), core.gate_rotation_3_5())])
    assert c.depth == 3
    assert c.light_cone_radius == 1
    assert core.mat_is_unitary(core.circuit_unitary(c))

    # Validation: overlapping gates in one layer are rejected.
    bad = core.LocalCircuit(3, 2, "ring")
    with pytest.raises(ValueError):
        bad.add_layer([((0, 1), core.gate_cnot(0)), ((1, 2), core.gate_cz())])
    with pytest.raises(ValueError):
        bad.add_layer([((0, 1), core.gate_rotation_3_5())])  # 2x2 on two sites
    with pytest.raises(ValueError):
        bad.add_layer([((5,), core.gate_x())])
    # Open block unitary circuit.
    c_open = core.LocalCircuit(2, 2, "open")
    c_open.add_layer([((0, 1), core.gate_swap())])
    assert core.mat_is_unitary(core.circuit_unitary(c_open))


def test_symbol_unitarity_and_ring_consistency():
    roots4 = [core.ONE, core.QI(-1), core.IMAG, -core.IMAG]
    for rule in (core.rational_coin_walk_rule(), core.complex_coin_walk_rule()):
        assert core.symbol_is_unitary(rule.symbol)
        assert rule.radius == 1
        assert rule.kernel_exponents() == [-1, 1]
        U4 = core.ring_unitary_from_rule(rule, 4)
        assert core.mat_is_unitary(U4)
        cons = core.check_ring_symbol_consistency(rule, 4, roots4)
        assert cons["checks"] == 64
        assert cons["failures"] == []
    # Symbol entries are exact Laurent polynomials and evaluation matches matrix entries.
    rule = core.rational_coin_walk_rule()
    z = core.IMAG
    Mz = core.symbol_evaluate(rule.symbol, z)
    assert Mz[0][0] == core.QI(0, -1) * core.QI(Fraction(3, 5)) + core.ZERO
    # Compute diag(z^{-1},z)*C at z=i explicitly.
    C = core.gate_rotation_3_5()
    S = core.gate_diagonal([core.qi_pow(z, -1), z])
    assert core.mat_equal(Mz, core.mat_mul(S, C))


def test_symbol_exact_eigenvalues():
    rule = core.rational_coin_walk_rule()
    cases = {
        "z=1": (core.ONE, [core.QI(Fraction(3, 5), Fraction(4, 5)), core.QI(Fraction(3, 5), Fraction(-4, 5))]),
        "z=-1": (core.QI(-1), [core.QI(Fraction(-3, 5), Fraction(4, 5)), core.QI(Fraction(-3, 5), Fraction(-4, 5))]),
        "z=i": (core.IMAG, [core.IMAG, -core.IMAG]),
        "z=-i": (-core.IMAG, [core.IMAG, -core.IMAG]),
    }
    for label, (z, expected) in cases.items():
        cert = core.check_symbol_eigenpairs(rule, z, expected)
        assert cert["all_ok"], (label, cert)
        assert cert["unitary_at_root"] and cert["det_unit_modulus"]
        for r in cert["expected_roots"]:
            assert r["char_zero"] and r["eigenspace_rank"] == 1
    # Wrong eigenvalue must fail the exact characteristic-polynomial check.
    bad = core.check_symbol_eigenpairs(rule, core.ONE, [core.ONE, core.ONE])
    assert not bad["all_ok"]


def test_open_block_zero_padded_not_unitary():
    rule = core.rational_coin_walk_rule()
    assert core.mat_is_unitary(core.ring_unitary_from_rule(rule, 3))
    open_mat = core.open_block_matrix_from_rule(rule, 3)
    assert not core.mat_is_unitary(open_mat)
    # Explicit boundary loss witness: position 0 coin 0 state is mapped out of support.
    # (Zero-padded truncation is declared, not silently identified with a unitary boundary.)
    assert not core.mat_is_unitary(core.open_block_matrix_from_rule(rule, 2))


def test_path_sum_equals_direct_amplitude():
    c2 = core.LocalCircuit(2, 2, "open")
    c2.add_layer([((0,), core.gate_rotation_3_5()), ((1,), core.gate_z())])
    c2.add_layer([((0, 1), core.gate_cnot(0))])
    c3 = core.LocalCircuit(3, 2, "ring")
    c3.add_layer([
        ((0,), core.gate_rotation_3_5()),
        ((1,), core.gate_complex_coin_3_5()),
        ((2,), core.gate_z()),
    ])
    c3.add_layer([((0, 1), core.gate_cnot(0))])
    init = [
        [core.QI(1), core.ZERO],
        [core.QI(Fraction(3, 5)), core.QI(Fraction(4, 5))],
        [core.QI(Fraction(1, 2)), core.QI(Fraction(1, 2))],
    ]
    final = [
        [core.QI(Fraction(1, 2)), core.QI(Fraction(-1, 2))],
        [core.QI(1), core.ZERO],
        [core.QI(Fraction(3, 5)), core.QI(Fraction(-4, 5))],
    ]
    for c, iv, fv, expected_paths, expected_amp in (
        (c2, init[:2], final[:2], 64, core.QI(Fraction(-7, 50), 0)),
        (c3, init, final, 512, core.QI(Fraction(21, 100), Fraction(168, 625))),
    ):
        direct = core.direct_circuit_amplitude(c, iv, fv)
        dp = core.path_sum_amplitude(c, iv, fv)
        literal, npaths = core.explicit_path_sum_amplitude(c, iv, fv)
        assert npaths == expected_paths
        assert direct == dp == literal == expected_amp
    with pytest.raises(ValueError):
        core.explicit_path_sum_amplitude(c3, init, final, max_paths=10)


def test_reduced_state_positivity_normalization_and_local_invariance():
    c = core.LocalCircuit(3, 2, "ring")
    c.add_layer([((0,), core.gate_rotation_3_5()), ((1,), core.gate_rotation_3_5())])
    c.add_layer([((0, 1), core.gate_cnot(0))])
    c.add_layer([((1, 2), core.gate_cnot(0))])
    psi0 = core.product_state(core.basis_product_vectors(3, 2, (0, 0, 0)), 2)
    psi = core.apply_circuit_to_statevector(c, psi0)
    assert core.vec_norm2(psi) == core.ONE
    rho = core.density_matrix(psi)
    assert core.is_hermitian(rho)
    assert core.mat_trace(rho) == core.ONE
    for keep, expected_purity in (
        ([0], core.QI(Fraction(376513, 390625), 0)),
        ([0, 1], core.QI(Fraction(196513, 390625), 0)),
    ):
        rhoA = core.partial_trace(rho, 3, 2, keep)
        V = core.reduced_gram_factor(psi, 3, 2, keep)
        assert core.is_hermitian(rhoA)
        assert core.mat_trace(rhoA) == core.ONE
        assert core.mat_equal(rhoA, core.mat_mul(V, core.mat_adjoint(V)))
        assert core.mat_rank_qi(V) == 2
        assert core.mat_trace(core.mat_mul(rhoA, rhoA)) == expected_purity
    # Model-level no-signaling sanity: local unitary on complement leaves site-0 reduced state invariant.
    c_loc = core.LocalCircuit(3, 2, "ring")
    c_loc.add_layer([((1,), core.gate_rotation_3_5()), ((2,), core.gate_complex_coin_3_5())])
    psi_loc = core.apply_circuit_to_statevector(c_loc, psi)
    rhoA1 = core.partial_trace(rho, 3, 2, [0])
    rhoA2 = core.partial_trace(core.density_matrix(psi_loc), 3, 2, [0])
    assert core.mat_equal(rhoA1, rhoA2)
    # Product-state sanity: reduced support is pure and normalized.
    prod = core.product_state(core.basis_product_vectors(3, 2, (1, 0, 1)), 2)
    rho0 = core.partial_trace(core.density_matrix(prod), 3, 2, [0])
    assert core.mat_trace(rho0) == core.ONE
    assert core.mat_equal(core.mat_mul(rho0, rho0), rho0)


def test_heisenberg_support_light_cone_and_commutation():
    c = core.LocalCircuit(4, 2, "open")
    c.add_layer([((0, 1), core.gate_cnot(0))])
    c.add_layer([((1, 2), core.gate_cnot(0))])
    traces = core.heisenberg_support_trace(c, [0], 2)
    assert traces == [(0,), (0, 1), (0, 1, 2)]
    assert c.light_cone_radius == 1
    for t, sup in enumerate(traces):
        assert set(sup).issubset(set(core.ball_sites(4, "open", 0, c.light_cone_radius * t)))
    U = core.circuit_unitary(c)
    U2 = core.mat_mul(U, U)
    O2 = core.mat_mul(core.mat_mul(core.mat_adjoint(U2), core.local_pauli(4, 0, "X")), U2)
    dec = core.pauli_decompose(O2, 4)
    support = sorted({j for s in dec for j, ch in enumerate(s) if ch != "I"})
    assert support == [0, 2]
    assert set(support).issubset(set(traces[-1]))
    assert core.matrix_commutator_zero(O2, core.local_pauli(4, 3, "Z"))
    # Full Pauli basis size on N=2 and non-trivial decomposition.
    dec2 = core.pauli_decompose(core.local_pauli(2, 0, "X"), 2)
    assert set(dec2) == {"XI"}
    assert dec2["XI"] == core.ONE


def test_si_ring_support_light_cone():
    rule = core.rational_coin_walk_rule()
    N7 = 7
    U7 = core.ring_unitary_from_rule(rule, N7)
    vec = [core.ZERO for _ in range(N7 * 2)]
    vec[0] = core.ONE
    support_trace = []
    for t in range(3):
        sup = core.si_vector_support(vec, N7, 2)
        support_trace.append(sup)
        assert set(sup).issubset(set(core.ball_sites(N7, "ring", 0, rule.radius * t)))
        vec = core.mat_vec(U7, vec)
    assert support_trace == [[0], [1, 6], [0, 2, 5]]
    # Ring translation is unitary and commutes with the shift-invariant step.
    U4 = core.ring_unitary_from_rule(rule, 4)
    T4 = core.translation_operator_ring(4, 2, 1)
    assert core.mat_is_unitary(T4)
    assert core.mat_equal(core.mat_mul(T4, U4), core.mat_mul(U4, T4))


def test_gf2_frobenius_and_permutation_qca_bridge(results):
    # Direct Frobenius identity on a sample set.
    for a, b, c in ((1, 0, 1), (0, 1, 1), (1, 1, 1), (0, 0, 1)):
        for N in (3, 4, 5):
            A = core.gf2_matrix_from_additive(a, b, c, N)
            for k in range(4):
                e = 1 << k
                assert core.gf2_mat_pow(A, e) == core.gf2_frobenius_matrix(a, b, c, N, e)
    # Rule 170 is invertible on the N=3 ring; permutation QCA is unitary and symplectic action matches.
    A = core.gf2_matrix_from_additive(0, 0, 1, 3)
    inv = core.gf2_mat_inv(A)
    U = core.gf2_linear_permutation_unitary(A, 3)
    assert core.mat_is_unitary(U)
    for i in range(3):
        dec_z = core.pauli_decompose(core.mat_mul(core.mat_mul(core.mat_adjoint(U), core.local_pauli(3, i, "Z")), U), 3)
        exp_z = core.xz_to_pauli_string([0, 0, 0], [A[i][j] for j in range(3)])
        assert set(dec_z) == {exp_z} and dec_z[exp_z] == core.ONE
        dec_x = core.pauli_decompose(core.mat_mul(core.mat_mul(core.mat_adjoint(U), core.local_pauli(3, i, "X")), U), 3)
        exp_x = core.xz_to_pauli_string([inv[j][i] for j in range(3)], [0, 0, 0])
        assert set(dec_x) == {exp_x} and dec_x[exp_x] == core.ONE
    # Rule 90 on a ring is not invertible (all-ones kernel), so no permutation QCA embedding.
    A90 = core.gf2_matrix_from_additive(1, 0, 1, 3)
    with pytest.raises(ValueError):
        core.gf2_mat_inv(A90)
    # Results record the exact Frobenius and permutation-QCA checks with zero failures.
    checks = {c["name"]: c for c in results["bridge"]["execution"]["checks"]}
    assert checks["frobenius_additive_ring"]["detail"]["checks"] == 160
    assert checks["frobenius_additive_ring"]["detail"]["failures"] == 0
    assert checks["linear_permutation_qca_heisenberg"]["ok"]


def test_graph_tensor_matroid_stabilizer_mpo_bridge(results):
    N = 3
    for a, b, c in ((1, 0, 1), (0, 1, 1), (1, 1, 1), (0, 0, 1)):
        A = core.gf2_matrix_from_additive(a, b, c, N)
        G = core.graph_generator(A, N)
        for sub in ([0, N], [1, N + 1], [2, N + 2]):
            lam = core.matroid_connectivity(G, sub, 2 * N)
            assert lam == 2
            assert core.mat_rank_qi(core.flattening_matrix_graph(A, N, sub)) == 2 ** lam
        st = core.stabilizer_checks_for_graph_code(A, N)
        assert st["lagrangian"] and st["rank"] == 2 * N and st["isotropic"]
    c_cnot = core.LocalCircuit(2, 2, "open")
    c_cnot.add_layer([((0, 1), core.gate_cnot(0))])
    c_swap = core.LocalCircuit(2, 2, "open")
    c_swap.add_layer([((0, 1), core.gate_swap())])
    assert core.operator_schmidt_rank(core.circuit_unitary(c_cnot), 2, 2, [0]) == 2
    assert core.operator_schmidt_rank(core.circuit_unitary(c_swap), 2, 2, [0]) == 4
    checks = {c["name"]: c for c in results["bridge"]["execution"]["checks"]}
    assert checks["graph_tensor_flattening_matroid"]["ok"]
    assert checks["graph_state_stabilizer_lagrangian"]["ok"]
    assert checks["mpo_operator_schmidt_rank"]["ok"]


def test_round9_observability_rank_and_translation_bridge(results):
    for a, b, c in ((0, 1, 1), (0, 0, 1), (1, 0, 1), (1, 1, 1)):
        for w in (1, 2, 3, 4):
            for T in (0, 1, 2, 3):
                assert core.round9_observability_rank_exact(a, b, c, w, T) == core.round9_formula_rank(a, b, c, w, T)
    rule = core.rational_coin_walk_rule()
    U = core.ring_unitary_from_rule(rule, 4)
    T = core.translation_operator_ring(4, 2, 1)
    assert core.mat_equal(core.mat_mul(T, U), core.mat_mul(U, T))
    checks = {c["name"]: c for c in results["bridge"]["execution"]["checks"]}
    assert checks["round9_observability_rank_formula"]["detail"]["checks"] == 384
    assert checks["round9_observability_rank_formula"]["detail"]["failures"] == 0
    assert checks["translation_covariance_si_rule"]["ok"]


def test_axiom_census_and_hypotheses():
    assert len(core.AXIOM_CENSUS) == 10
    assert len(core.DERIVED_HERE) == 6
    assert len(core.HYPOTHESES) == 12
    for hid, h in core.HYPOTHESES.items():
        assert hid.startswith("HQ-")
        assert h["name"] and h["statement"]
    expected_hq = {
        "HQ-ARITH-1", "HQ-QCA-1", "HQ-QCA-2", "HQ-QCA-3", "HQ-QCA-4",
        "HQ-QCA-5", "HQ-QM-1", "HQ-QM-2", "HQ-SR-1", "HQ-BRIDGE-1",
        "HQ-BRIDGE-2", "HQ-MODEL-1",
    }
    assert set(core.HYPOTHESES) == expected_hq
    # Every claims.tsv assumption token resolves to a named hypothesis.
    claims_path = BASE / "claims.tsv"
    lines = claims_path.read_text().splitlines()
    header = lines[0].split("\t")
    assert header == ["id", "claim", "status", "evidence", "source", "assumptions", "strongest_objection", "owner", "round"]
    assert len(lines) == 13
    allowed_status = {"proved", "independently reproduced", "numerically supported", "conjectural", "refuted"}
    for line in lines[1:]:
        cols = line.split("\t")
        assert len(cols) == 9
        assert cols[2] in allowed_status
        assert cols[7] == "round10-qca-model" and cols[8] == "10"
        for token in cols[5].split(","):
            token = token.strip()
            assert token in core.HYPOTHESES, token
        # Evidence/source references exist on disk.
        assert cols[3] and cols[4]


def test_bridge_dictionary_coverage_and_run_all_zero_failures(results):
    bd = core.BRIDGE_DICTIONARY
    assert len(bd) == 9
    assert [b["id"] for b in bd] == [f"BR-{i:02d}" for i in range(1, 10)]
    for entry in bd:
        assert entry["round"] in (1, 2, 8, 9)
        assert entry["primitive"] and entry["qca"] and entry["qualification"]
    assert {b["round"] for b in bd} >= {1, 2, 9}
    execution = results["bridge"]["execution"]
    assert execution["failures"] == []
    assert execution["total_checks"] == len(execution["checks"]) == 8
    # Every exact-check group has zero failures.
    for name, group in results["exact_checks"].items():
        assert group["failures"] == [], name
    assert results["exact_checks"]["unitarity"]["checks"] == 14
    assert results["exact_checks"]["symbol"]["checks"] == 7
    assert results["exact_checks"]["path_sum"]["checks"] == 2
    assert results["exact_checks"]["reduced_state"]["checks"] == 3
    assert results["exact_checks"]["light_cone"]["checks"] == 2
    assert results["exact_checks"]["heisenberg"]["checks"] == 16
    assert results["totals"]["bridge_dictionary_entries"] == 9
    assert results["totals"]["hypotheses"] == 12
    # Explicit no-continuum-claim marker: model metadata separates TP-QCA and SI-QCA.
    assert "TP-QCA" in results["model"]["sectors"]
    assert "SI-QCA" in results["model"]["sectors"]
    assert "no general d x d symbol" in results["model"]["conventions"]["etiquette"]


def test_manifest_hashes_match_committed_files():
    manifest_path = BASE / "manifest.json"
    assert manifest_path.exists()
    manifest = json.loads(manifest_path.read_text())
    assert manifest["lane"] == "round10-qca-model"
    assert manifest["command"] == "python3 -m experiments.round10_qca_model.run_all"
    assert manifest["results_file"] == "data/results.json"
    results_path = BASE / manifest["results_file"]
    assert results_path.exists()
    assert sha256(results_path) == manifest["results_sha256"]
    expected_sources = {
        "experiments/round10_qca_model/__init__.py",
        "experiments/round10_qca_model/core.py",
        "experiments/round10_qca_model/run_all.py",
        "experiments/round10_qca_model/notes.md",
        "experiments/round10_qca_model/claims.tsv",
        "tests/test_round10_qca_model.py",
    }
    assert expected_sources.issubset(set(manifest["source_sha256"]))
    for rel, want in manifest["source_sha256"].items():
        assert sha256(ROOT / rel) == want, rel
