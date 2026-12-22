from __future__ import annotations

from fractions import Fraction
import hashlib
import json
from pathlib import Path

import pytest

from experiments.round10_qca_nosignal import core, run_all

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "experiments/round10_qca_nosignal"
F = Fraction
ACCEPTED_STATUSES = {
    "proved",
    "independently reproduced",
    "numerically supported",
    "conjectural",
    "refuted",
}


def _bell2_state():
    return core.state_from_amplitudes(
        {0: core.GQ(F(3, 5), F(0)), 3: core.GQ(F(0), F(4, 5))}, 2
    )


def _phi2_state():
    return core.state_from_amplitudes(
        {1: core.GQ(F(4, 5), F(0)), 2: core.GQ(F(0), F(3, 5))}, 2
    )


def _ghz3_state():
    return core.state_from_amplitudes(
        {0: core.GQ(F(3, 5), F(0)), 7: core.GQ(F(0), F(4, 5))}, 3
    )


def _superp3_state():
    return core.state_from_amplitudes(
        {
            0: core.GQ(F(1, 5), F(0)),
            1: core.GQ(F(0), F(2, 5)),
            2: core.GQ(F(2, 5), F(0)),
            5: core.GQ(F(0), F(4, 5)),
        },
        3,
    )


def _state4a():
    return core.state_from_amplitudes(
        {0: core.GQ(F(3, 5), F(0)), 15: core.GQ(F(0), F(4, 5))}, 4
    )


def _state4b():
    return core.state_from_amplitudes(
        {
            0: core.GQ(F(1, 5), F(0)),
            1: core.GQ(F(0), F(2, 5)),
            6: core.GQ(F(2, 5), F(0)),
            11: core.GQ(F(0), F(4, 5)),
        },
        4,
    )


def _state5a():
    return core.state_from_amplitudes(
        {0: core.GQ(F(3, 5), F(0)), 31: core.GQ(F(0), F(4, 5))}, 5
    )


def _state5b():
    return core.state_from_amplitudes(
        {
            0: core.GQ(F(1, 5), F(0)),
            5: core.GQ(F(0), F(2, 5)),
            17: core.GQ(F(2, 5), F(0)),
            30: core.GQ(F(0), F(4, 5)),
        },
        5,
    )


def _povm_effects_1q():
    half = F(1, 2)
    return [
        core.rows_to_matrix([[1, 0], [0, 0]]),
        core.rows_to_matrix([[0, 0], [0, 1]]),
        core.rows_to_matrix([[half, half], [half, half]]),
        core.rows_to_matrix([[half, -half], [-half, half]]),
    ]


def _mixed_from_pairs(pairs):
    n = len(pairs[0][1])
    out = core.mat_zero(n)
    for weight, psi in pairs:
        rho = core.matrix_from_vector(psi)
        out = core.mat_add(out, core.mat_scale(rho, weight))
    return out


# ---------------------------------------------------------------------------
# Core algebra and gates
# ---------------------------------------------------------------------------


def test_exact_arithmetic_gates_and_channels():
    z = core.GQ(F(3, 5), F(4, 5))
    assert z.abs2() == F(1)
    assert z * z.conj() == core.GQ(1)
    assert z / z == core.GQ(1)
    assert core.GQ_I ** 4 == core.GQ(1)
    assert core.GQ_I * core.GQ_I == core.GQ(-1)
    with pytest.raises(ZeroDivisionError):
        core.GQ(1) / core.GQ(0)

    for M in core.SINGLE_QUBIT_MATRICES.values():
        assert core.mat_is_unitary(M)
    for M in (core.MSWAP, core.MCNOT, core.MCZ):
        assert core.mat_is_unitary(M)

    for idx in range(4):
        c = idx & 1
        t = (idx >> 1) & 1
        out = c | ((c ^ t) << 1)
        col = [core.MCNOT[r][idx] for r in range(4)]
        assert col[out] == core.GQ(1)
        assert all(col[r] == core.GQ(0) for r in range(4) if r != out)

    channels = core.named_single_qubit_channels()
    assert len(channels) == 9
    for name, kraus in channels.items():
        assert core.is_cptp(kraus), name

    # Block local superoperator equals explicit full-matrix conjugation.
    tq = core.two_qubit_gate
    sq = core.single_qubit_gate
    circ = core.Circuit(
        "crosscheck3",
        3,
        "ring",
        2,
        ((tq("CNOT", 0, 1),), (tq("SWAP", 1, 2), sq("RHAD", 0))),
    )
    U = core.circuit_unitary(circ)
    assert core.mat_is_unitary(U)
    O = core.region_pauli_operator(["X", "Z"], [0, 2], 3)
    f_block = core.apply_circuit_to_operator_forward(O, circ)
    f_full = core.mat_mul(core.mat_mul(U, O), core.mat_dagger(U))
    assert core.mat_equal(f_block, f_full)
    p_block = core.apply_circuit_to_operator_pullback(O, circ)
    p_full = core.mat_mul(core.mat_mul(core.mat_dagger(U), O), U)
    assert core.mat_equal(p_block, p_full)

    # Non-unitary Kraus map block formula equals explicit embedded sum.
    psi = _bell2_state()
    rho = core.matrix_from_vector(psi)
    K0 = core.rows_to_matrix([[1, 1], [0, 1]])
    K1 = core.rows_to_matrix([[0, 2], [1, 0]])
    block = core.apply_local_superoperator(rho, [K0, K1], [1], 2)
    full = core.mat_zero(4)
    for K in (K0, K1):
        Ke = core.embed_local_operator(K, [1], 2)
        full = core.mat_add(full, core.mat_mul(core.mat_mul(Ke, rho), core.mat_dagger(Ke)))
    assert core.mat_equal(block, full)

    # Exact operator support conventions.
    assert core.exact_operator_support(core.pauli_operator("X", 0, 2), 2) == {0}
    assert core.exact_operator_support(
        core.region_pauli_operator(["X", "Z"], [0, 1], 2), 2
    ) == {0, 1}
    assert core.exact_operator_support(core.mat_identity(4), 2) == set()


def test_declared_states_normalized_and_hermitian():
    for psi in (
        _bell2_state(),
        _phi2_state(),
        _ghz3_state(),
        _superp3_state(),
        _state4a(),
        _state4b(),
        _state5a(),
        _state5b(),
    ):
        assert core.state_norm2(psi) == core.GQ(1)
        rho = core.matrix_from_vector(psi)
        assert core.is_hermitian(rho)
        assert core.mat_trace(rho) == core.GQ(1)


# ---------------------------------------------------------------------------
# Light cone support certificates
# ---------------------------------------------------------------------------


def test_light_cone_support_and_tightness():
    tq = core.two_qubit_gate
    sq = core.single_qubit_gate

    # Maximal-speed SWAP chain: X@0 reaches site 2 in 2 layers.
    circ = core.Circuit(
        "swap_chain3",
        3,
        "line",
        2,
        ((tq("SWAP", 0, 1),), (tq("SWAP", 1, 2),)),
    )
    assert circ.radius == 1 and circ.depth == 2
    O = core.pauli_operator("X", 0, 3)
    evolved = core.apply_circuit_to_operator_forward(O, circ)
    assert core.exact_operator_support(evolved, 3) == {2}
    cone = core.light_cone([0], 1, 2, "line")
    assert {2} <= cone
    assert max(abs(s) for s in {2}) == circ.radius * circ.depth
    structural = core.propagate_support([0], circ, "forward")
    assert set(structural["support"]) <= cone
    assert {2} <= set(structural["support"])
    pull = core.apply_circuit_to_operator_pullback(
        core.pauli_operator("Z", 0, 3), circ
    )
    assert core.exact_operator_support(pull, 3) == {1}
    assert {1} <= core.light_cone([0], 1, 2, "line")

    # Bounded finite circuit scan: exact support is always inside cone and
    # inside the structural support set.
    circuits = [
        core.Circuit(
            "ring4",
            4,
            "ring",
            2,
            (
                (tq("SWAP", 0, 1), sq("RHAD", 2), sq("BSPLIT", 3)),
                (tq("CNOT", 1, 2), sq("S", 0), sq("X", 3)),
            ),
        ),
        core.Circuit(
            "open4",
            4,
            "open",
            2,
            (
                (tq("SWAP", 0, 1), sq("RHAD", 2), sq("S", 3)),
                (tq("SWAP", 2, 3), sq("X", 0), sq("S", 1)),
            ),
        ),
        core.Circuit(
            "ring5_r2",
            5,
            "ring",
            2,
            ((tq("CNOT", 0, 2), sq("S", 1), sq("RHAD", 3), sq("X", 4)),),
        ),
    ]
    for c in circuits:
        n = c.n_sites
        for site in range(n):
            for name in ("X", "Z", "Y"):
                op = core.pauli_operator(name, site, n)
                evolved = core.apply_circuit_to_operator_forward(op, c)
                exact = core.exact_operator_support(evolved, n)
                cone = core.light_cone([site], c.radius, c.depth, c.lattice, n)
                struct = set(core.propagate_support([site], c, "forward")["support"])
                assert exact <= cone
                assert exact <= struct
                assert struct <= cone
                pulled = core.apply_circuit_to_operator_pullback(op, c)
                assert core.exact_operator_support(pulled, n) <= cone

    # Line structural certificate (no finite matrix needed).
    line_circ = core.Circuit(
        "line_struct",
        None,
        "line",
        2,
        (
            (tq("SWAP", 0, 1), sq("RHAD", 2)),
            (tq("SWAP", 1, 2), sq("S", 0)),
        ),
    )
    struct = core.propagate_support([0], line_circ, "forward")
    cone = core.light_cone([0], line_circ.radius, line_circ.depth, "line")
    assert set(struct["support"]) <= cone


# ---------------------------------------------------------------------------
# Causal order
# ---------------------------------------------------------------------------


def test_causal_order_partial_order():
    for lattice, n, r, t_max in (("ring", 4, 1, 2), ("open", 4, 1, 2), ("ring", 5, 2, 2)):
        pts = core.spacetime_points(lattice, n, t_max)
        rel = {}
        for x, t in pts:
            for y, tp in pts:
                via_cone = core.influence_cone_intersection(x, t, y, tp, r, lattice, n)
                via_dist = core.influence_distance(x, t, y, tp, r, lattice, n)
                via_path = core.causal_path_exists(x, t, y, tp, r, lattice, n)
                assert via_cone == via_dist == via_path
                rel[((x, t), (y, tp))] = via_dist
        # Reflexivity.
        assert all(rel[(p, p)] for p in pts)
        # Antisymmetry.
        for p in pts:
            for q in pts:
                if rel[(p, q)] and rel[(q, p)]:
                    assert p == q
        # Transitivity.
        for p in pts:
            for q in pts:
                if not rel[(p, q)]:
                    continue
                for s in pts:
                    if rel[(q, s)]:
                        assert rel[(p, s)]
        # Same-time distinct events are spacelike-incomparable.
        for t in range(t_max + 1):
            for x in range(n):
                for y in range(n):
                    if x != y:
                        assert not rel[((x, t), (y, t))]
                        assert not rel[((y, t), (x, t))]
        # Future cone upward closure.
        for x, t in pts:
            fut = core.future_cone_point(x, t, r, t_max, lattice, n)
            for q in list(fut):
                for s in pts:
                    if rel[(q, s)]:
                        assert s in fut

    assert core.influence_distance(0, 0, 1, 1, 1, "ring", 5) is True
    assert core.influence_distance(0, 0, 3, 1, 1, "ring", 5) is False
    assert core.influence_distance(3, 1, 0, 0, 1, "ring", 5) is False
    # Cone intersection definition agrees with distance on edge cases.
    assert core.influence_cone_intersection(0, 0, 3, 1, 1, "ring", 5) is False
    assert core.influence_cone_intersection(0, 0, 1, 1, 1, "ring", 5) is True


# ---------------------------------------------------------------------------
# Spacelike commutators
# ---------------------------------------------------------------------------


def test_spacelike_commutators_and_timelike_witness():
    tq = core.two_qubit_gate
    sq = core.single_qubit_gate
    dist = core.Circuit(
        "ring5_d1",
        5,
        "ring",
        2,
        ((tq("SWAP", 0, 1), tq("SWAP", 2, 3), sq("RHAD", 4)),),
    )
    # d(0,3)=2 > r*t=1: evolved X@0 commutes with all local Paulis at site 3.
    O0 = core.pauli_operator("X", 0, 5)
    evolved = core.apply_circuit_to_operator_forward(O0, dist)
    supp = core.exact_operator_support(evolved, 5)
    assert 3 not in supp
    assert supp <= core.light_cone([0], 1, 1, "ring", 5)
    for p in ("X", "Z", "Y"):
        O3 = core.pauli_operator(p, 3, 5)
        assert core.mat_is_zero(core.mat_commutator(evolved, O3))

    # Timelike witness: d(0,1)=1 <= r*t=1, X@0 reaches site 1 and fails to commute.
    O1 = core.pauli_operator("Z", 1, 5)
    assert not core.mat_is_zero(core.mat_commutator(evolved, O1))

    # Disjoint tensor-factor supports commute exactly.
    OA = core.region_pauli_operator(["X", "Z"], [0, 2], 4)
    OB = core.region_pauli_operator(["Z", "X"], [1, 3], 4)
    assert core.mat_is_zero(core.mat_commutator(OA, OB))
    assert core.exact_operator_support(OA, 4) == {0, 2}
    assert core.exact_operator_support(OB, 4) == {1, 3}


# ---------------------------------------------------------------------------
# No-signaling
# ---------------------------------------------------------------------------


def test_kinematic_no_signaling_channels_and_povms():
    channels = core.named_single_qubit_channels()
    effects = _povm_effects_1q()
    states = [
        (2, core.matrix_from_vector(_bell2_state())),
        (
            2,
            _mixed_from_pairs([(F(1, 3), _bell2_state()), (F(2, 3), _phi2_state())]),
        ),
        (3, core.matrix_from_vector(_ghz3_state())),
        (3, core.matrix_from_vector(_superp3_state())),
    ]
    for n, rho in states:
        rho_a_before = core.partial_trace_density(rho, [0], n)
        probs_before = [
            core.mat_trace(core.mat_mul(rho_a_before, M)) for M in effects
        ]
        rho_b_before = core.partial_trace_density(rho, [1], n)
        for name, kraus in channels.items():
            rho_after = core.apply_local_superoperator(rho, kraus, [1], n)
            assert core.mat_trace(rho_after) == core.GQ(1), name
            assert core.is_hermitian(rho_after), name
            rho_a_after = core.partial_trace_density(rho_after, [0], n)
            assert core.mat_equal(rho_a_before, rho_a_after), name
            probs_after = [
                core.mat_trace(core.mat_mul(rho_a_after, M)) for M in effects
            ]
            assert probs_after == probs_before, name
        # Nontrivial witness: X on B changes B marginal but not A.
        rho_x = core.apply_local_superoperator(rho, channels["unitary_X"], [1], n)
        rho_b_after = core.partial_trace_density(rho_x, [1], n)
        assert not core.mat_equal(rho_b_before, rho_b_after)
        assert core.mat_equal(
            core.partial_trace_density(rho_x, [0], n), rho_a_before
        )

    # Composed channel is CPTP and still leaves rho_A invariant.
    kraus = tuple(
        core.mat_mul(K2, K1)
        for K2 in channels["amplitude_damp_16_25"]
        for K1 in channels["unitary_S"]
    )
    assert core.is_cptp(kraus)
    rho = core.matrix_from_vector(_bell2_state())
    before = core.partial_trace_density(rho, [0], 2)
    after = core.partial_trace_density(
        core.apply_local_superoperator(rho, kraus, [1], 2), [0], 2
    )
    assert core.mat_equal(before, after)


def test_commuting_local_unitaries():
    sq = core.single_qubit_gate
    circ = core.Circuit(
        "comm2", 2, "open", 2, ((sq("S", 0), sq("BSPLIT", 1)),)
    )
    U = core.circuit_unitary(circ)
    assert core.mat_equal(U, core.mat_kron(core.MBSPLIT, core.MS))
    U_A = core.embed_local_operator(core.MS, [0], 2)
    U_B = core.embed_local_operator(core.MBSPLIT, [1], 2)
    assert core.mat_is_zero(core.mat_commutator(U_A, U_B))
    assert core.mat_equal(U, core.mat_mul(U_A, U_B))

    rho = core.matrix_from_vector(_bell2_state())
    rho_a = core.partial_trace_density(rho, [0], 2)
    rho_a_after = core.partial_trace_density(
        core.apply_circuit_to_operator_forward(rho, circ), [0], 2
    )
    expected = core.mat_mul(core.mat_mul(core.MS, rho_a), core.mat_dagger(core.MS))
    assert core.mat_equal(rho_a_after, expected)

    # rho_A is independent of the remote unitary choice.
    results = []
    for B in (core.MID, core.MX, core.MBSPLIT):
        gate = core.Gate("Bgate", (1,), core.rows_to_matrix(B))
        c = core.Circuit("remote", 2, "open", 2, ((sq("S", 0), gate),))
        results.append(
            core.partial_trace_density(
                core.apply_circuit_to_operator_forward(rho, c), [0], 2
            )
        )
    assert core.mat_equal(results[0], results[1])
    assert core.mat_equal(results[0], results[2])


def _evolve_channel_then_circuit(psi, kraus, op_sites, circuit, measure_sites):
    n = circuit.n_sites
    out = core.mat_zero(1 << len(measure_sites))
    for K in kraus:
        v = core.apply_local_op_to_vector(psi, K, op_sites, n)
        v = core.apply_circuit_to_vector(v, circuit)
        out = core.mat_add(
            out, core.reduced_density_from_pure(v, measure_sites, n)
        )
    return out


def test_dynamical_spacelike_no_signaling():
    tq = core.two_qubit_gate
    sq = core.single_qubit_gate
    channels = core.named_single_qubit_channels()
    subset = (
        "identity",
        "unitary_X",
        "unitary_S",
        "unitary_BSPLIT",
        "mixture_I_X_9_25",
        "amplitude_damp_16_25",
    )
    p1 = core.rows_to_matrix([[0, 0], [0, 1]])
    specs = [
        (
            core.Circuit(
                "ring5_d1",
                5,
                "ring",
                2,
                ((tq("SWAP", 0, 1), tq("SWAP", 2, 3), sq("RHAD", 4)),),
            ),
            [_state5a(), _state5b()],
            0,
            3,
            2,  # timelike site
        ),
        (
            core.Circuit(
                "open4_d2_b",
                4,
                "open",
                2,
                (
                    (tq("SWAP", 0, 1), sq("RHAD", 2), sq("S", 3)),
                    (tq("SWAP", 2, 3), sq("X", 0), sq("S", 1)),
                ),
            ),
            [_state4a(), _state4b()],
            0,
            3,
            2,  # timelike site
        ),
    ]
    for circ, states, op_site, measure_site, timelike_site in specs:
        n = circ.n_sites
        d = core.lattice_distance(circ.lattice, n, op_site, measure_site)
        assert d > circ.radius * circ.depth  # spacelike in declared model
        for psi in states:
            baseline = _evolve_channel_then_circuit(
                psi, (core.MID,), [op_site], circ, [measure_site]
            )
            prob_before = core.mat_trace(core.mat_mul(baseline, p1))
            for cname in subset:
                rho_m = _evolve_channel_then_circuit(
                    psi, channels[cname], [op_site], circ, [measure_site]
                )
                assert core.mat_equal(baseline, rho_m), (circ.name, cname)
                assert core.mat_trace(core.mat_mul(rho_m, p1)) == prob_before
            # Timelike operation inside the past cone changes the reduced state.
            timed_before = _evolve_channel_then_circuit(
                psi, (core.MID,), [timelike_site], circ, [measure_site]
            )
            timed_after = _evolve_channel_then_circuit(
                psi, (core.MX,), [timelike_site], circ, [measure_site]
            )
            assert not core.mat_equal(timed_before, timed_after)


# ---------------------------------------------------------------------------
# Nonlocal counterexamples / superluminal witnesses
# ---------------------------------------------------------------------------


def test_nonlocal_gate_violations_and_signaling_witness():
    tq = core.two_qubit_gate
    sq = core.single_qubit_gate
    n = 5
    cone_r1 = core.light_cone([0], 1, 1, "ring", n)
    assert cone_r1 == frozenset({0, 1, 4})

    swap_long = core.Circuit(
        "nonlocal_swap",
        n,
        "ring",
        2,
        ((tq("SWAP", 0, 3), sq("S", 1), sq("RHAD", 2), sq("X", 4)),),
    )
    assert swap_long.radius == 2
    evolved = core.apply_circuit_to_operator_forward(
        core.pauli_operator("X", 0, n), swap_long
    )
    exact = core.exact_operator_support(evolved, n)
    assert exact == {3}
    assert not exact <= set(cone_r1)

    cnot_long = core.Circuit(
        "nonlocal_cnot_0_3",
        n,
        "ring",
        2,
        ((tq("CNOT", 0, 3), sq("S", 1), sq("RHAD", 2), sq("X", 4)),),
    )
    evolved_x = core.apply_circuit_to_operator_forward(
        core.pauli_operator("X", 0, n), cnot_long
    )
    assert core.exact_operator_support(evolved_x, n) == {0, 3}
    assert not {0, 3} <= set(cone_r1)

    # Signaling witness: B={3} at t=0 to A={0} at t=1 is spacelike for r=1.
    psi = core.state_from_amplitudes(
        {0: core.GQ(F(3, 5), F(0)), 8: core.GQ(F(0), F(4, 5))}, n
    )
    cnot_b_to_a = core.Circuit(
        "nonlocal_cnot_3_to_0",
        n,
        "ring",
        2,
        ((tq("CNOT", 3, 0), sq("S", 1), sq("RHAD", 2), sq("X", 4)),),
    )
    P1_A = core.embed_local_operator(core.rows_to_matrix([[0, 0], [0, 1]]), [0], n)

    def prob_A1(initial_psi, op_matrix, circuit):
        v = core.apply_local_op_to_vector(initial_psi, op_matrix, [3], n)
        v = core.apply_circuit_to_vector(v, circuit)
        return core.probability_pure(v, P1_A)

    p_base = prob_A1(psi, core.MID, cnot_b_to_a)
    p_x = prob_A1(psi, core.MX, cnot_b_to_a)
    assert p_base == F(16, 25)
    assert p_x == F(9, 25)
    assert p_x - p_base == F(-7, 25)

    # Same task with a local nearest-neighbour layer: exact invariance.
    local_circuit = core.Circuit(
        "local_layer",
        n,
        "ring",
        2,
        ((tq("SWAP", 1, 2), tq("SWAP", 3, 4), sq("RHAD", 0)),),
    )
    psi2 = core.state_from_amplitudes(
        {1: core.GQ(F(3, 5), F(0)), 8: core.GQ(F(0), F(4, 5))}, n
    )
    p_local_before = prob_A1(psi2, core.MID, local_circuit)
    p_local_after = prob_A1(psi2, core.MX, local_circuit)
    assert p_local_before == p_local_after == F(337, 625)

    # Exact spacelike commutator: zero locally, nonzero for the nonlocal gate.
    evolved_local = core.apply_circuit_to_operator_forward(
        core.pauli_operator("Z", 0, n), local_circuit
    )
    assert core.mat_is_zero(
        core.mat_commutator(evolved_local, core.pauli_operator("X", 3, n))
    )
    evolved_nonlocal = core.apply_circuit_to_operator_forward(
        core.pauli_operator("Z", 0, n), cnot_b_to_a
    )
    assert not core.mat_is_zero(
        core.mat_commutator(evolved_nonlocal, core.pauli_operator("X", 3, n))
    )


# ---------------------------------------------------------------------------
# Composition
# ---------------------------------------------------------------------------


def test_composition_and_repeated_period():
    tq = core.two_qubit_gate
    sq = core.single_qubit_gate
    c1 = core.Circuit(
        "c1", 3, "ring", 2, ((tq("SWAP", 0, 1), sq("S", 2)),)
    )
    c2 = core.Circuit(
        "c2", 3, "ring", 2, ((tq("SWAP", 1, 2), sq("RHAD", 0)),)
    )
    concat = core.concatenate_circuits("concat", c1, c2)
    # Structural support composition.
    f_cat = core.propagate_support([0], concat, "forward")
    f_seq = core.propagate_support(
        core.propagate_support([0], c1, "forward")["support"], c2, "forward"
    )
    assert f_cat["support"] == f_seq["support"]
    p_cat = core.propagate_support([0], concat, "pullback")
    p_seq = core.propagate_support(
        core.propagate_support([0], c2, "pullback")["support"], c1, "pullback"
    )
    assert p_cat["support"] == p_seq["support"]

    # Exact unitary and operator composition.
    U1 = core.circuit_unitary(c1)
    U2 = core.circuit_unitary(c2)
    assert core.mat_equal(core.circuit_unitary(concat), core.mat_mul(U2, U1))
    O = core.region_pauli_operator(["X", "Z"], [0, 2], 3)
    f_cat = core.apply_circuit_to_operator_forward(O, concat)
    f_seq = core.apply_circuit_to_operator_forward(
        core.apply_circuit_to_operator_forward(O, c1), c2
    )
    assert core.mat_equal(f_cat, f_seq)
    p_cat = core.apply_circuit_to_operator_pullback(O, concat)
    p_seq = core.apply_circuit_to_operator_pullback(
        core.apply_circuit_to_operator_pullback(O, c2), c1
    )
    assert core.mat_equal(p_cat, p_seq)

    # Repeated QCA period cone chain and support bound.
    twice = core.concatenate_circuits("twice", c1, c1)
    cone_chain = core.light_cone(
        core.light_cone([0], c1.radius, c1.depth, "ring", 3),
        c1.radius,
        c1.depth,
        "ring",
        3,
    )
    cone2 = core.light_cone([0], c1.radius, 2 * c1.depth, "ring", 3)
    assert set(cone_chain) == set(cone2)
    for p in ("X", "Z"):
        evolved = core.apply_circuit_to_operator_forward(
            core.pauli_operator(p, 0, 3), twice
        )
        assert core.exact_operator_support(evolved, 3) <= set(cone2)


# ---------------------------------------------------------------------------
# Committed artifacts: model scope, results, manifest, claims
# ---------------------------------------------------------------------------


def test_model_scope_and_caps():
    model = run_all.model_declaration()
    assert "C^2" in model["local_hilbert_space"]
    assert "Gaussian rational" in model["arithmetic_field"]
    assert model["lattices"]
    assert model["caps"]["max_n_sites_exact_matrices"] == 5
    assert model["caps"]["max_depth"] == 3
    assert len(model["caps"]["causal_order_configs"]) == 5

    results_path = BASE / "data/results.json"
    assert results_path.exists()
    results = json.loads(results_path.read_text())
    assert results["lane"] == "round10-qca-nosignal"
    assert results["model"] == model
    totals = results["totals"]
    assert totals["total_failures"] == 0
    assert totals["total_checks"] == 1198
    expected_sections = {
        "arithmetic_and_gates": 47,
        "causal_order": 35,
        "composition": 32,
        "light_cone_support": 357,
        "no_signaling": 454,
        "spacelike_commutators": 266,
        "superluminal_counterexamples": 7,
    }
    for name, count in expected_sections.items():
        assert totals[name] == {"checks": count, "failures": 0}
        assert results["sections"][name]["failures"] == []

    # Key witness values committed in results.json.
    sup = results["sections"]["superluminal_counterexamples"]
    assert sup["nonlocal_swap"]["violates_light_cone"] is True
    assert sup["nonlocal_cnot_0_3"]["violates_light_cone"] is True
    sig = sup["signaling_witness"]
    assert sig["probability_A1_without_X3"] == "16/25"
    assert sig["probability_A1_with_X3"] == "9/25"
    assert sig["probability_delta"] == "-7/25"
    assert sig["signals"] is True
    assert sig["local_circuit_signals"] is False
    assert sup["nonlocal_spacelike_commutator_nonzero"] is True
    assert sup["local_spacelike_commutator_zero"] is True

    tight = results["sections"]["light_cone_support"]["tightness_witnesses"]
    assert tight and all(w["reaches_cone_radius"] for w in tight)


def test_manifest_results_and_claims():
    results_path = BASE / "data/results.json"
    manifest_path = BASE / "manifest.json"
    claims_path = BASE / "claims.tsv"
    assert results_path.exists() and manifest_path.exists() and claims_path.exists()

    manifest = json.loads(manifest_path.read_text())
    assert manifest["lane"] == "round10-qca-nosignal"
    assert manifest["results_file"] == "data/results.json"
    assert manifest["command"] == "python3 -m experiments.round10_qca_nosignal.run_all"
    assert manifest["deterministic"] is True
    assert manifest["results_sha256"] == hashlib.sha256(
        results_path.read_bytes()
    ).hexdigest()

    source_hashes = manifest["source_sha256"]
    expected_sources = [
        "experiments/round10_qca_nosignal/__init__.py",
        "experiments/round10_qca_nosignal/core.py",
        "experiments/round10_qca_nosignal/run_all.py",
        "experiments/round10_qca_nosignal/notes.md",
        "experiments/round10_qca_nosignal/claims.tsv",
        "tests/test_round10_qca_nosignal.py",
    ]
    for rel in expected_sources:
        assert rel in source_hashes, rel
        path = ROOT / rel
        assert path.exists(), rel
        assert hashlib.sha256(path.read_bytes()).hexdigest() == source_hashes[rel], rel

    # claims.tsv exact 9-column header and formats.
    lines = claims_path.read_text().splitlines()
    assert lines[0] == (
        "id\tclaim\tstatus\tevidence\tsource\tassumptions\t"
        "strongest_objection\towner\tround"
    )
    rows = [line.split("\t") for line in lines[1:]]
    assert len(rows) >= 8
    seen_ids = set()
    for row in rows:
        assert len(row) == 9, row
        cid, claim, status, evidence, source, assumptions, objection, owner, rnd = row
        assert cid and cid not in seen_ids
        assert not cid.startswith("round10")
        seen_ids.add(cid)
        assert claim and evidence and source and assumptions and objection
        assert status in ACCEPTED_STATUSES
        assert owner == "round10-qca-nosignal"
        assert rnd == "10"
