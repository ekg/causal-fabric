from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

from experiments.round10_qm_stabilizer_clifford import core, run_all

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "experiments/round10_qm_stabilizer_clifford"
ACCEPTED_STATUSES = {
    "proved",
    "independently reproduced",
    "numerically supported",
    "conjectural",
    "refuted",
}
CLAIMS_HEADER = [
    "id", "claim", "status", "evidence", "source",
    "assumptions", "strongest_objection", "owner", "round",
]


@pytest.fixture(scope="module")
def results():
    return run_all.run_all()


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_manifest_claims_and_hashes():
    manifest = json.loads((BASE / "manifest.json").read_text())
    assert manifest["lane"] == "round10-qm-stabilizer-clifford"
    assert manifest["results_file"] == "data/results.json"
    assert manifest["command"] == "python3 -m experiments.round10_qm_stabilizer_clifford.run_all"
    assert manifest["deterministic"] is True
    assert manifest["results_sha256"] == _sha(BASE / "data/results.json")
    assert set(manifest["source_sha256"]) == set(run_all.SOURCE_PATHS)
    for rel, digest in manifest["source_sha256"].items():
        assert digest == _sha(ROOT / rel), f"hash mismatch for {rel}"

    lines = (BASE / "claims.tsv").read_text().splitlines()
    assert lines[0].split("\t") == CLAIMS_HEADER
    assert len(lines) >= 10
    seen_ids = set()
    for line in lines[1:]:
        cols = line.split("\t")
        assert len(cols) == 9, line
        cid, claim, status, evidence, source, assumptions, objection, owner, rnd = cols
        assert cid not in seen_ids
        seen_ids.add(cid)
        assert not cid.startswith("round10")
        assert status in ACCEPTED_STATUSES
        assert owner == "round10-qm-stabilizer-clifford"
        assert rnd == "10"
        assert claim and evidence and source and assumptions and objection


def test_pauli_clifford_formalism():
    # Exact Pauli multiplication and Hermiticity conventions.
    vx, v = 1, 2  # X_0, Z_0 on n=1
    mv, mp = core.pauli_mul(vx, 0, v, 0, 1)
    assert (mv, mp) == (3, 0)  # X Z = -i Y = i^0 XZ
    mv2, mp2 = core.pauli_mul(v, 0, vx, 0, 1)
    assert (mv2, mp2) == (3, 2)  # Z X = i Y = i^2 XZ
    assert core.symplectic_inner(vx, v, 1) == 1
    assert core.pauli_is_hermitian(3, 1, 1)  # Y = i XZ
    assert core.pauli_is_hermitian(3, 3, 1)  # -Y
    assert not core.pauli_is_hermitian(1, 1, 1)  # i X not Hermitian

    # Every declared gate map matches exact Q(zeta_8) dense conjugation.
    for n, gate, targets in (
        (1, "H", (0,)), (1, "S", (0,)), (1, "X", (0,)),
        (2, "H", (1,)), (2, "S", (0,)),
        (2, "CNOT", (0, 1)), (2, "CZ", (0, 1)), (2, "SWAP", (0, 1)),
    ):
        U = core.gate_unitary_matrix(n, gate, targets)
        m = core.gate_clifford_map(n, gate, targets)
        assert core.is_symplectic_map(m)
        assert core.verify_clifford_map_linearity(m)
        for vv in range(1 << (2 * n)):
            for pp in range(4):
                gv, gp = core.apply_map_to_pauli(m, vv, pp)
                assert core.dense_heisenberg_conjugate(U, vv, pp, n) == core.pauli_matrix(gv, gp, n)
        inv = core.inverse_clifford_map(m)
        assert core.compose_clifford_maps(m, inv).images == core.identity_clifford_map(n).images

    # Circuit composition order and dense unitary agreement (n=2, all Paulis).
    n = 2
    layers1 = [[("H", (0,))], [("S", (0,))]]
    layers2 = [[("CNOT", (0, 1))], [("CZ", (0, 1))]]
    m1 = core.circuit_clifford_map(n, layers1)
    m2 = core.circuit_clifford_map(n, layers2)
    comp = core.compose_clifford_maps(m1, m2)  # m2 o m1
    U1 = core.clifford_map_unitary(n, layers1)
    U2 = core.clifford_map_unitary(n, layers2)
    Ucomp = core.mat_mul(U1, U2)
    for vv in range(16):
        for pp in range(4):
            gv, gp = core.apply_map_to_pauli(comp, vv, pp)
            assert core.dense_heisenberg_conjugate(Ucomp, vv, pp, n) == core.pauli_matrix(gv, gp, n)

    # Non-Clifford T witness (exact Q(zeta_8) matrices).
    UT = core.gate_unitary_matrix(1, "T", (0,))
    QX = core.dense_heisenberg_conjugate(UT, 1, 0, 1)
    QZ = core.dense_heisenberg_conjugate(UT, 2, 0, 1)
    assert core.matrix_is_pauli_string(QX, 1) is None
    assert QZ == core.pauli_matrix(2, 0, 1)


def test_locality_band_and_no_signaling():
    for model in (
        core.model_cluster_ring(8),
        core.model_hadamard_cnot_ring(8),
        core.model_cnot_ladder_ring(8),
        core.model_swap_ring(8),
    ):
        N = model.n_sites
        R = model.step_radius
        base = core.clifford_map_of_circuit_qca(model)
        assert core.is_symplectic_map(base)
        assert core.verify_clifford_map_linearity(base)
        for t in range(0, 4):
            mt = core.qca_step_map(model, t)
            bound = t * R
            assert core.symplectic_matrix_bandwidth_on_ring(mt) <= bound
            assert max(core.propagation_radius_of_map(mt, q) for q in range(N)) <= bound
            if t >= 1:
                B = [q for q in range(N)
                     if core.cyclic_distance_on_ring(q, 0, N) > bound]
                if B:
                    assert core.no_signaling_check(mt, [0], B, N)
                inv = core.inverse_clifford_map(mt)
                cone = set(core.causality_cone_sites(0, bound, N))
                for bi in (0, N):
                    assert set(core.support_set_of_map_image(inv, bi)) <= cone

    # Rule-170 shift QCA step map, radius 1.
    N = 8
    F = core.additive_ring_matrix(0, 0, 1, N)
    m = core.clifford_map_from_classical_matrix(N, F)
    assert core.is_symplectic_map(m)
    for t in range(0, 4):
        mt = core.clifford_map_power(m, t)
        assert core.symplectic_matrix_bandwidth_on_ring(mt) <= t
        assert max(core.max_image_support(mt, q) for q in range(N)) == 1


def test_additive_rank_frobenius_and_obstruction():
    parts = core.affine_linear_parts()
    assert len(parts) == 8
    for (a, b, c) in parts:
        for w in range(1, 7):
            for T in range(0, 6):
                r_span = core.additive_z_observable_span_rank(a, b, c, w, T)
                r_dir = core.additive_observability_rank(a, b, c, w, T)
                r_form = core.additive_formula_rank(a, b, c, w, T)
                assert r_span == r_dir == r_form
        for N in range(2, 9):
            for k in range(0, 4):
                assert core.frobenius_lhs(a, b, c, N, k) == core.frobenius_rhs(a, b, c, N, k)

    # Wrap cancellation witness: Rule 150 on N=4 has A^2 = I.
    assert core.frobenius_lhs(1, 1, 1, 4, 1) == core.gf2_mat_identity(4)
    # Rule 90 singular on every ring tested; Rule 150 invertible iff 3 does not divide N.
    for N in range(2, 8):
        assert core.gf2_mat_inv(core.additive_ring_matrix(1, 0, 1, N), N) is None
    for N in range(2, 10):
        inv = core.gf2_mat_inv(core.additive_ring_matrix(1, 1, 1, N), N)
        assert (inv is not None) == (N % 3 != 0)

    # Rule-170 shift embeds; Rule-150 U_F is symplectic but X-action is nonlocal at N=8.
    N = 8
    F170 = core.additive_ring_matrix(0, 0, 1, N)
    m170 = core.clifford_map_from_classical_matrix(N, F170)
    assert core.is_symplectic_map(m170)
    zrows = []
    for k in range(N):
        v, _p = core.apply_map_to_pauli(m170, 1 << (N + k), 0)
        zrows.append(v >> N)
    assert zrows == F170

    F150 = core.additive_ring_matrix(1, 1, 1, N)
    m150 = core.clifford_map_from_classical_matrix(N, F150)
    assert core.is_symplectic_map(m150)
    rad = max(core.propagation_radius_of_map(m150, q) for q in range(N))
    assert rad == 3  # X images from F^{-1} exceed the radius-1 Z action
    F150inv = core.gf2_mat_inv(F150, N)
    max_x_size = max(
        sum(1 for i in range(N) if (F150inv[i] >> j) & 1) for j in range(N)
    )
    assert max_x_size == 5

    # CNOT ladder Z-action is local with local inverse.
    ladder = core.model_cnot_ladder_ring(N)
    lm = core.clifford_map_of_circuit_qca(ladder)
    Frows = []
    for k in range(N):
        v, _p = core.apply_map_to_pauli(lm, 1 << (N + k), 0)
        Frows.append(v >> N)
    assert core.gf2_mat_inv(Frows, N) is not None
    assert max(r.bit_count() for r in Frows) <= 3
    assert max(
        core.cyclic_distance_on_ring(i, j, N)
        for i, r in enumerate(Frows) for j in range(N) if (r >> j) & 1
    ) <= 2


def test_stabilizer_entropy_dense_tripartite_and_mpo():
    # GHZ4 from circuit.
    N = 4
    layers = [[("H", (0,))]] + [[("CNOT", (i, i + 1))] for i in range(N - 1)]
    gens = core.stabilizer_generators_of_state_from_circuit(N, layers)
    assert core.is_lagrangian_group(gens, N)
    vec = core.dense_state_from_layers(N, layers, 1)
    assert core.dense_state_norm2(vec) == core.CYC_ONE
    assert core.check_pauli_generators_on_dense_state(vec, gens, N)
    for A in ([0], [0, 1], [0, 1, 2]):
        S = core.stabilizer_entropy_from_generators(gens, A, N)
        assert S == core.stabilizer_entropy_dual(gens, A, N) == 1
        assert core.dense_schmidt_rank(vec, N, A) == 2
        assert core.dense_reduced_purity_exact(vec, N, A) == core.Cyc8(core.Fraction(1, 2))
    counts = core.tripartite_normal_form_counts(gens, [[0], [1], [2, 3]], N)
    assert counts["g"] == 1 and counts["e_AB"] == counts["e_AC"] == counts["e_BC"] == 0
    assert counts["s"] == (1, 1, 1)

    # Cluster ring 6 QCA state and cycle graph state coincide; boundary formula.
    N = 6
    model = core.model_cluster_ring(N)
    cgens = core.stabilizer_generators_after_qca_steps(model, 1)
    cycle_edges = [(i, (i + 1) % N) for i in range(N)]
    ggens = core.graph_state_generators(N, cycle_edges)
    assert core.gf2_rref([v for v, _p in cgens]) == core.gf2_rref([v for v, _p in ggens])
    for ell in range(1, N):
        for start in range(N):
            A = [(start + j) % N for j in range(ell)]
            assert core.stabilizer_entropy_from_generators(cgens, A, N) == min(ell, N - ell, 2)
    cvec = core.dense_state_from_layers(N, model.layers, 1)
    assert core.check_pauli_generators_on_dense_state(cvec, cgens, N)
    assert core.dense_schmidt_rank(cvec, N, [0]) == 2
    assert core.dense_schmidt_rank(cvec, N, [0, 1]) == 4
    assert core.dense_reduced_purity_exact(cvec, N, [0, 1]) == core.Cyc8(core.Fraction(1, 4))
    counts6 = core.tripartite_normal_form_counts(cgens, [[0, 1], [2, 3], [4, 5]], N)
    assert counts6["g"] == 0
    assert (counts6["e_AB"], counts6["e_AC"], counts6["e_BC"]) == (1, 1, 1)
    assert counts6["s"] == (2, 2, 2)


def test_cluster_boundary_formula_path_and_cycle():
    for N in range(4, 9):
        ring_gens = core.graph_state_generators(N, [(i, (i + 1) % N) for i in range(N)])
        for ell in range(1, N):
            for start in range(N):
                A = [(start + j) % N for j in range(ell)]
                S = core.stabilizer_entropy_from_generators(ring_gens, A, N)
                assert S == min(ell, N - ell, 2)
        path_gens = core.graph_state_generators(N, [(i, i + 1) for i in range(N - 1)])
        for ell in range(1, N):
            for start in range(0, N - ell + 1):
                A = list(range(start, start + ell))
                S = core.stabilizer_entropy_from_generators(path_gens, A, N)
                cuts = (1 if start > 0 else 0) + (1 if start + ell < N else 0)
                assert S == min(ell, N - ell, cuts)


def test_qca_models_entropy_growth_bound():
    for model in (
        core.model_cluster_ring(8),
        core.model_hadamard_cnot_ring(8),
        core.model_swap_ring(8),
        core.model_cnot_ladder_ring(8),
    ):
        N = model.n_sites
        for t in (1, 2):
            gens = core.stabilizer_generators_after_qca_steps(model, t)
            assert core.is_lagrangian_group(gens, N)
            for ell in range(1, N):
                for start in range(N):
                    A = [(start + j) % N for j in range(ell)]
                    S = core.stabilizer_entropy_from_generators(gens, A, N)
                    assert S <= t * run_all.crossing_cost(model, A)
                    assert S <= min(ell, N - ell)
            if model.name == "cluster_ring" and t == 1:
                for ell in range(1, N):
                    A = list(range(ell))
                    assert core.stabilizer_entropy_from_generators(gens, A, N) == min(ell, N - ell, 2)
            if model.name in ("swap_ring", "cnot_ladder_ring"):
                assert all(
                    core.stabilizer_entropy_from_generators(gens, list(range(ell)), N) == 0
                    for ell in range(1, N)
                )


def test_non_clifford_dense_contrast():
    layers_clifford = [[("H", (0,))], [("CNOT", (0, 1))]]
    layers_T = [[("H", (0,))], [("T", (0,))], [("H", (0,))], [("CNOT", (0, 1))]]
    vc = core.dense_state_from_layers(2, layers_clifford, 1)
    vt = core.dense_state_from_layers(2, layers_T, 1)
    assert core.dense_state_norm2(vc) == core.CYC_ONE
    assert core.dense_state_norm2(vt) == core.CYC_ONE
    assert core.dense_schmidt_rank(vc, 2, [0]) == 2
    assert core.dense_schmidt_rank(vt, 2, [0]) == 2
    purity_c = core.dense_reduced_purity_exact(vc, 2, [0])
    purity_t = core.dense_reduced_purity_exact(vt, 2, [0])
    assert purity_c == core.Cyc8(core.Fraction(1, 2))
    assert purity_t == core.Cyc8(core.Fraction(3, 4))
    assert not any(purity_t == core.Cyc8(core.Fraction(1, 1 << k)) for k in range(0, 8))
    stab_c = core.counting_pauli_stabilizers_dense(vc, 2)
    stab_t = core.counting_pauli_stabilizers_dense(vt, 2)
    assert stab_c["distinct_strings"] == 3
    assert stab_t["distinct_strings"] == 1
    vals_c, ent_c, tol_c = core.dense_reduced_spectrum_numeric(vc, 2, [0])
    vals_t, ent_t, tol_t = core.dense_reduced_spectrum_numeric(vt, 2, [0])
    assert tol_c == tol_t == 1e-12
    assert abs(ent_c - 1.0) < 1e-12
    assert abs(ent_t - 0.6008760366928562) < 1e-9
    assert abs(vals_t[0] - (0.5 + 2 ** 0.5 / 4)) < 1e-12
    assert abs(vals_t[1] - (0.5 - 2 ** 0.5 / 4)) < 1e-12


def test_run_all_totals_and_results_file(results):
    totals = results["totals"]
    assert totals["pauli_clifford_failures"] == 0
    assert totals["locality_failures"] == 0
    assert totals["no_signaling_failures"] == 0
    assert totals["additive_rank_failures"] == 0
    assert totals["additive_round9_failures"] == 0
    assert totals["frobenius_failures"] == 0
    assert totals["invertibility_classification_failures"] == 0
    assert totals["stabilizer_dense_failures"] == 0
    assert totals["tripartite_failures"] == 0
    assert totals["cluster_formula_failures"] == 0
    assert totals["mpo_mismatches"] == 0
    assert totals["qca_example_failures"] == 0
    assert totals["nonclifford_failures"] == 0
    assert results["pauli_clifford"]["gate_dense_checks"] == 480
    assert results["pauli_clifford"]["composition_checks"] == 64
    assert results["locality"]["locality_checks"] == 37
    assert results["locality"]["no_signaling_checks"] == 62
    assert results["additive_bridge"]["rank_checks"] == 448
    assert results["additive_bridge"]["round9_crosscheck"]["checks"] == 480
    assert results["additive_bridge"]["frobenius_checks"] == 320
    assert results["stabilizer_states"]["dense_checks"] == 94
    assert results["stabilizer_states"]["cluster_formula_checks"] == 525
    assert results["stabilizer_states"]["matroids_baseline_available"] is True
    assert all(r["match_matroids"] for r in results["stabilizer_states"]["tripartite_reports"])
    assert results["qca_examples"]["bound_checks"] == 1518
    assert results["qca_examples"]["bound_failures"] == []
    assert results["non_clifford_contrast"]["failures"] == []

    text = (BASE / "data/results.json").read_text()
    assert "NaN" not in text and "Infinity" not in text
    data = json.loads(text)
    assert data["lane"] == "round10-qm-stabilizer-clifford"
    assert data["conventions"]["heisenberg_convention"].startswith("phi_U")
    assert data["totals"]["exact_clifford_only"] is True
    assert "tolerance 1e-12" in data["totals"]["numeric_evidence_label"]
