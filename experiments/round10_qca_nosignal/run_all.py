"""Deterministic exact certificate suite for the round-10 qca-nosignal lane.

Run from the repository root:
    python3 -m experiments.round10_qca_nosignal.run_all

Writes data/results.json and manifest.json (with SHA-256 hashes of all owned
source files).  All arithmetic is exact Gaussian rational Q(i); every bounded
scan is declared with its caps and is supporting evidence only.
"""
from __future__ import annotations

from fractions import Fraction
import hashlib
import json
from pathlib import Path
from typing import Dict, List, Sequence, Tuple

from . import core

ROOT = Path(__file__).resolve().parents[2]
BASE = Path(__file__).resolve().parent
DATA_DIR = BASE / "data"
RESULTS_PATH = DATA_DIR / "results.json"
MANIFEST_PATH = BASE / "manifest.json"
LANE = "round10-qca-nosignal"
SOURCE_PATHS = [
    "experiments/round10_qca_nosignal/__init__.py",
    "experiments/round10_qca_nosignal/core.py",
    "experiments/round10_qca_nosignal/run_all.py",
    "experiments/round10_qca_nosignal/notes.md",
    "experiments/round10_qca_nosignal/claims.tsv",
    "tests/test_round10_qca_nosignal.py",
]


# ---------------------------------------------------------------------------
# Serialization helpers
# ---------------------------------------------------------------------------


def sanitize(obj):
    if isinstance(obj, core.GQ):
        return obj.format()
    if isinstance(obj, Fraction):
        return {"num": obj.numerator, "den": obj.denominator}
    if isinstance(obj, dict):
        return {str(k): sanitize(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [sanitize(v) for v in obj]
    if isinstance(obj, (set, frozenset)):
        return sorted(sanitize(v) for v in obj)
    return obj


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _amp(n_sites: int, spec: Sequence[Tuple[int, object]]) -> List[core.GQ]:
    entries = {}
    for idx, val in spec:
        entries[idx] = val
    return core.state_from_amplitudes(entries, n_sites)


F = Fraction


def _g(re: Fraction, im: Fraction = Fraction(0)) -> core.GQ:
    return core.GQ(re, im)


def _check(checks: List[dict], name: str, ok: bool, detail: str = "") -> None:
    checks.append({"name": name, "ok": bool(ok), "detail": detail})


# ---------------------------------------------------------------------------
# Declared exact states
# ---------------------------------------------------------------------------


def declared_states() -> Dict[str, Dict[str, object]]:
    return {
        "bell_exact_2": {
            "n": 2,
            "vector": _amp(2, [(0, _g(F(3, 5))), (3, _g(F(0), F(4, 5)))]),
        },
        "phi_exact_2": {
            "n": 2,
            "vector": _amp(2, [(1, _g(F(4, 5))), (2, _g(F(0), F(3, 5)))]),
        },
        "ghz_exact_3": {
            "n": 3,
            "vector": _amp(3, [(0, _g(F(3, 5))), (7, _g(F(0), F(4, 5)))]),
        },
        "superp_exact_3": {
            "n": 3,
            "vector": _amp(
                3,
                [
                    (0, _g(F(1, 5))),
                    (1, _g(F(0), F(2, 5))),
                    (2, _g(F(2, 5))),
                    (5, _g(F(0), F(4, 5))),
                ],
            ),
        },
        "state_exact_4a": {
            "n": 4,
            "vector": _amp(4, [(0, _g(F(3, 5))), (15, _g(F(0), F(4, 5)))]),
        },
        "state_exact_4b": {
            "n": 4,
            "vector": _amp(
                4,
                [
                    (0, _g(F(1, 5))),
                    (1, _g(F(0), F(2, 5))),
                    (6, _g(F(2, 5))),
                    (11, _g(F(0), F(4, 5))),
                ],
            ),
        },
        "state_exact_5a": {
            "n": 5,
            "vector": _amp(5, [(0, _g(F(3, 5))), (31, _g(F(0), F(4, 5)))]),
        },
        "state_exact_5b": {
            "n": 5,
            "vector": _amp(
                5,
                [
                    (0, _g(F(1, 5))),
                    (5, _g(F(0), F(2, 5))),
                    (17, _g(F(2, 5))),
                    (30, _g(F(0), F(4, 5))),
                ],
            ),
        },
    }


def mixed_density_from_pure_states(
    pairs: Sequence[Tuple[Fraction, Sequence[core.GQ]]]
) -> core.Matrix:
    n = len(pairs[0][1])
    out = core.mat_zero(n)
    for weight, psi in pairs:
        rho = core.matrix_from_vector(psi)
        out = core.mat_add(out, core.mat_scale(rho, weight))
    return out


# ---------------------------------------------------------------------------
# Declared circuits
# ---------------------------------------------------------------------------


def declared_circuits() -> Dict[str, core.Circuit]:
    sq = core.single_qubit_gate
    tq = core.two_qubit_gate
    return {
        "ring3_d1": core.Circuit(
            "ring3_d1",
            3,
            "ring",
            2,
            ((tq("SWAP", 0, 1), sq("S", 2)),),
        ),
        "ring3_d2": core.Circuit(
            "ring3_d2",
            3,
            "ring",
            2,
            ((tq("CNOT", 0, 1),), (tq("CNOT", 1, 2),)),
        ),
        "ring4_d2_mixed": core.Circuit(
            "ring4_d2_mixed",
            4,
            "ring",
            2,
            (
                (tq("SWAP", 0, 1), sq("RHAD", 2), sq("BSPLIT", 3)),
                (tq("CNOT", 1, 2), sq("S", 0), sq("X", 3)),
            ),
        ),
        "ring5_d1_local": core.Circuit(
            "ring5_d1_local",
            5,
            "ring",
            2,
            ((tq("SWAP", 0, 1), tq("SWAP", 2, 3), sq("RHAD", 4)),),
        ),
        "ring5_d2_mixed": core.Circuit(
            "ring5_d2_mixed",
            5,
            "ring",
            2,
            (
                (tq("SWAP", 0, 1), tq("CNOT", 2, 3), sq("RHAD", 4)),
                (tq("SWAP", 1, 2), sq("BSPLIT", 3), sq("S", 0), sq("X", 4)),
            ),
        ),
        "ring5_radius2": core.Circuit(
            "ring5_radius2",
            5,
            "ring",
            2,
            ((tq("CNOT", 0, 2), sq("S", 1), sq("RHAD", 3), sq("X", 4)),),
        ),
        "open4_d2": core.Circuit(
            "open4_d2",
            4,
            "open",
            2,
            (
                (tq("SWAP", 0, 1), sq("RHAD", 2), sq("S", 3)),
                (tq("CNOT", 1, 2), sq("X", 0), sq("S", 3)),
            ),
        ),
        "open4_d2_b": core.Circuit(
            "open4_d2_b",
            4,
            "open",
            2,
            (
                (tq("SWAP", 0, 1), sq("RHAD", 2), sq("S", 3)),
                (tq("SWAP", 2, 3), sq("X", 0), sq("S", 1)),
            ),
        ),
        "open4_d3": core.Circuit(
            "open4_d3",
            4,
            "open",
            2,
            (
                (tq("SWAP", 0, 1), sq("S", 2), sq("X", 3)),
                (tq("SWAP", 1, 2), sq("RHAD", 0), sq("S", 3)),
                (tq("SWAP", 2, 3), sq("BSPLIT", 0), sq("X", 1)),
            ),
        ),
        "open5_d2": core.Circuit(
            "open5_d2",
            5,
            "open",
            2,
            (
                (tq("SWAP", 0, 1), tq("SWAP", 2, 3), sq("RHAD", 4)),
                (tq("CNOT", 1, 2), sq("BSPLIT", 0), sq("S", 3), sq("X", 4)),
            ),
        ),
    }


def prefix_circuit(circuit: core.Circuit, t: int) -> core.Circuit:
    if t < 0 or t > circuit.depth:
        raise ValueError("prefix time out of range")
    return core.Circuit(
        f"{circuit.name}_prefix{t}",
        circuit.n_sites,
        circuit.lattice,
        circuit.d,
        circuit.layers[:t],
    )


# ---------------------------------------------------------------------------
# Section 1: exact arithmetic, gates, local-operator embedding
# ---------------------------------------------------------------------------


def check_arithmetic_and_gates() -> dict:
    gates: List[dict] = []
    fails: List[dict] = []

    z = core.GQ(F(3, 5), F(4, 5))
    _check(gates, "gq_norm_unit", z.abs2() == F(1))
    _check(gates, "gq_conj", (z * z.conj()).im == 0)
    _check(gates, "gq_division", (z / z) == core.GQ_ONE)
    _check(gates, "gq_power", (core.GQ_I ** 4) == core.GQ_ONE)
    _check(gates, "gq_i_squared", (core.GQ_I * core.GQ_I) == core.GQ(-1))

    for name, M in sorted(core.SINGLE_QUBIT_MATRICES.items()):
        _check(gates, f"unitary_1q_{name}", core.mat_is_unitary(M))
    for name, M in (("SWAP", core.MSWAP), ("CNOT", core.MCNOT), ("CZ", core.MCZ)):
        _check(gates, f"unitary_2q_{name}", core.mat_is_unitary(M))

    # Explicit CNOT/SWAP permutation actions on local basis states.
    for idx in range(4):
        c = idx & 1
        t = (idx >> 1) & 1
        out = c | ((c ^ t) << 1)
        col = [core.MCNOT[r][idx] for r in range(4)]
        _check(
            gates,
            f"cnot_basis_{idx}",
            col[out] == core.GQ_ONE
            and all(col[r] == core.GQ_ZERO for r in range(4) if r != out),
        )
        a = idx & 1
        b = (idx >> 1) & 1
        swap_out = b | (a << 1)
        col = [core.MSWAP[r][idx] for r in range(4)]
        _check(
            gates,
            f"swap_basis_{idx}",
            col[swap_out] == core.GQ_ONE
            and all(col[r] == core.GQ_ZERO for r in range(4) if r != swap_out),
        )

    channels = core.named_single_qubit_channels()
    for name, kraus in sorted(channels.items()):
        _check(gates, f"cptp_{name}", core.is_cptp(kraus))

    # Cross-check block local superoperator against explicit full matrices on N=3.
    circ = declared_circuits()["ring3_d2"]
    U = core.circuit_unitary(circ)
    _check(gates, "circuit_unitary_ring3_d2", core.mat_is_unitary(U))
    O = core.region_pauli_operator(["X", "Z"], [0, 2], 3)
    F_block = core.apply_circuit_to_operator_forward(O, circ)
    F_full = core.mat_mul(core.mat_mul(U, O), core.mat_dagger(U))
    _check(gates, "forward_block_equals_full", core.mat_equal(F_block, F_full))
    P_block = core.apply_circuit_to_operator_pullback(O, circ)
    P_full = core.mat_mul(core.mat_mul(core.mat_dagger(U), O), U)
    _check(gates, "pullback_block_equals_full", core.mat_equal(P_block, P_full))

    # Cross-check non-unitary Kraus map on N=2 against explicit full embedding.
    state2 = _amp(2, [(0, _g(F(3, 5))), (3, _g(F(0), F(4, 5)))])
    rho2 = core.matrix_from_vector(state2)
    K0 = core.rows_to_matrix([[1, 1], [0, 1]])
    K1 = core.rows_to_matrix([[0, 2], [1, 0]])
    block = core.apply_local_superoperator(rho2, [K0, K1], [1], 2)
    full = core.mat_zero(4)
    for K in (K0, K1):
        Ke = core.embed_local_operator(K, [1], 2)
        term = core.mat_mul(core.mat_mul(Ke, rho2), core.mat_dagger(Ke))
        full = core.mat_add(full, term)
    _check(gates, "kraus_block_equals_full", core.mat_equal(block, full))

    # Reduced density matrix of pure state cross-checked against density partial trace.
    psi = declared_states()["ghz_exact_3"]["vector"]
    rho = core.matrix_from_vector(psi)
    for keep in ([0], [1], [0, 2]):
        a = core.reduced_density_from_pure(psi, keep, 3)
        b = core.partial_trace_density(rho, keep, 3)
        _check(gates, f"reduced_equals_partial_trace_{keep}", core.mat_equal(a, b))

    # Declared states are exactly normalized.
    for name, spec in declared_states().items():
        _check(
            gates,
            f"state_normalized_{name}",
            core.state_norm2(spec["vector"]) == core.GQ_ONE,
        )

    fails = [c for c in gates if not c["ok"]]
    return {
        "checks": len(gates),
        "failures": fails,
        "named_1q_gates": sorted(core.SINGLE_QUBIT_MATRICES),
        "named_2q_gates": ["SWAP", "CNOT", "CZ"],
        "channels": sorted(channels),
    }


# ---------------------------------------------------------------------------
# Section 2: light-cone support certificates
# ---------------------------------------------------------------------------


def _operator_certificate(
    circuit: core.Circuit,
    operator: core.Matrix,
    label: str,
    initial_support: Sequence[int],
    direction: str = "forward",
    include_operator_evolution: bool = True,
) -> Tuple[dict, List[dict]]:
    support = sorted(initial_support)
    struct = core.propagate_support(support, circuit, direction)
    cone = sorted(core.light_cone(support, circuit.radius, circuit.depth, circuit.lattice, circuit.n_sites))
    if include_operator_evolution:
        if direction == "forward":
            evolved = core.apply_circuit_to_operator_forward(operator, circuit)
        else:
            evolved = core.apply_circuit_to_operator_pullback(operator, circuit)
        exact = sorted(core.exact_operator_support(evolved, circuit.n_sites))
    else:
        exact = None
    checks = []
    checks.append(
        {
            "name": f"{label}_structural_within_cone",
            "ok": set(struct["support"]) <= set(cone),
            "detail": f"struct={struct['support']} cone={cone}",
        }
    )
    if exact is not None:
        checks.append(
            {
                "name": f"{label}_exact_within_cone",
                "ok": set(exact) <= set(cone),
                "detail": f"exact={exact} cone={cone}",
            }
        )
        checks.append(
            {
                "name": f"{label}_exact_within_structural",
                "ok": set(exact) <= set(struct["support"]),
                "detail": f"exact={exact} struct={struct['support']}",
            }
        )
    cert = {
        "circuit": circuit.name,
        "lattice": circuit.lattice,
        "n_sites": circuit.n_sites,
        "radius": circuit.radius,
        "depth": circuit.depth,
        "direction": direction,
        "initial_support": support,
        "structural_support": struct["support"],
        "exact_support": exact,
        "cone": cone,
        "max_distance_structural": struct["max_distance"],
        "cone_radius": circuit.radius * circuit.depth,
    }
    return cert, checks


def check_light_cone_support() -> dict:
    circuits = declared_circuits()
    all_checks: List[dict] = []
    samples: List[dict] = []

    for cname, circ in sorted(circuits.items()):
        assert circ.n_sites is not None
        n = circ.n_sites
        sites_to_test = list(range(min(n, 3)))
        for site in sites_to_test:
            for pauli in ("X", "Z", "Y"):
                op = core.pauli_operator(pauli, site, n)
                cert, checks = _operator_certificate(
                    circ, op, f"{cname}_{pauli}{site}", [site], "forward"
                )
                all_checks.extend(checks)
                if len(samples) < 12:
                    samples.append(cert)
        # Region operator on two adjacent sites.
        a, b = 0, 1 if n > 1 else 0
        if n > 1:
            op = core.region_pauli_operator(["X", "Z"], [a, b], n)
            cert, checks = _operator_certificate(
                circ, op, f"{cname}_XZ_{a}{b}", [a, b], "forward"
            )
            all_checks.extend(checks)

    # Pullback certificates on depth >= 2 circuits.
    for cname in ("ring4_d2_mixed", "ring5_d2_mixed", "open4_d2"):
        circ = circuits[cname]
        assert circ.n_sites is not None
        n = circ.n_sites
        for site in range(min(n, 3)):
            for pauli in ("X", "Z"):
                op = core.pauli_operator(pauli, site, n)
                cert, checks = _operator_certificate(
                    circ, op, f"{cname}_pull_{pauli}{site}", [site], "pullback"
                )
                all_checks.extend(checks)
                if len(samples) < 16:
                    samples.append(cert)

    # Line lattice structural-only certificates (no finite matrix needed).
    line_circ = core.Circuit(
        "line_d2",
        None,
        "line",
        2,
        (
            (
                core.two_qubit_gate("SWAP", 0, 1),
                core.two_qubit_gate("SWAP", -2, -1),
                core.single_qubit_gate("RHAD", 2),
            ),
            (
                core.two_qubit_gate("SWAP", 1, 2),
                core.two_qubit_gate("CNOT", -3, -2),
                core.single_qubit_gate("S", 0),
            ),
        ),
    )
    for support in ([0], [0, 1], [-1]):
        struct = core.propagate_support(support, line_circ, "forward")
        cone = sorted(
            core.light_cone(support, line_circ.radius, line_circ.depth, "line", None)
        )
        all_checks.append(
            {
                "name": f"line_structural_{support}",
                "ok": set(struct["support"]) <= set(cone),
                "detail": f"struct={struct['support']} cone={cone}",
            }
        )

    # Tightness witnesses: support reaches the maximal cone radius r*depth.
    tight = []
    tight_specs = [
        ("swaps_open4_d2", circuits["open4_d2"], "X", 0),
        ("swaps_ring5_d2", circuits["ring5_d2_mixed"], "X", 0),
        ("cnots_ring4_d2", circuits["ring4_d2_mixed"], "X", 0),
    ]
    for label, circ, pauli, site in tight_specs:
        assert circ.n_sites is not None
        op = core.pauli_operator(pauli, site, circ.n_sites)
        evolved = core.apply_circuit_to_operator_forward(op, circ)
        exact = sorted(core.exact_operator_support(evolved, circ.n_sites))
        max_d = 0
        for s in exact:
            d = core.lattice_distance(circ.lattice, circ.n_sites, s, site)
            max_d = max(max_d, d)
        tight.append(
            {
                "label": label,
                "circuit": circ.name,
                "initial": [site],
                "exact_support": exact,
                "max_distance": max_d,
                "cone_radius": circ.radius * circ.depth,
                "reaches_cone_radius": max_d == circ.radius * circ.depth,
            }
        )

    failures = [c for c in all_checks if not c["ok"]]
    return {
        "checks": len(all_checks),
        "failures": failures,
        "samples": samples,
        "tightness_witnesses": tight,
        "caps": {
            "max_n_sites": 5,
            "max_depth": 3,
            "tested_sites_per_circuit": 3,
            "paulis": ["X", "Z", "Y"],
        },
    }


# ---------------------------------------------------------------------------
# Section 3: causal order on the declared lattice
# ---------------------------------------------------------------------------


def check_causal_order() -> dict:
    configs = [
        ("ring", 5, 1, 3),
        ("ring", 7, 1, 3),
        ("ring", 5, 2, 2),
        ("open", 5, 1, 3),
        ("open", 6, 2, 2),
    ]
    checks: List[dict] = []
    per_config = []
    for lattice, n, r, t_max in configs:
        pts = core.spacetime_points(lattice, n, t_max)
        rel: Dict[Tuple[Tuple[int, int], Tuple[int, int]], bool] = {}
        dist_mismatches = []
        path_mismatches = []
        for (x, t) in pts:
            for (y, tp) in pts:
                via_cone = core.influence_cone_intersection(x, t, y, tp, r, lattice, n)
                via_dist = core.influence_distance(x, t, y, tp, r, lattice, n)
                rel[((x, t), (y, tp))] = via_dist
                if via_cone != via_dist:
                    dist_mismatches.append([x, t, y, tp])
                if core.causal_path_exists(x, t, y, tp, r, lattice, n) != via_dist:
                    path_mismatches.append([x, t, y, tp])
        _check(
            checks,
            f"{lattice}{n}_r{r}_cone_equals_distance",
            len(dist_mismatches) == 0,
            f"{len(pts) ** 2} pairs, {len(dist_mismatches)} mismatches",
        )
        _check(
            checks,
            f"{lattice}{n}_r{r}_path_equals_distance",
            len(path_mismatches) == 0,
            f"{len(path_mismatches)} mismatches",
        )

        reflex_bad = [p for p in pts if not rel[(p, p)]]
        _check(checks, f"{lattice}{n}_r{r}_reflexive", not reflex_bad)

        trans_bad = []
        trans_count = 0
        for p in pts:
            for q in pts:
                if not rel[(p, q)]:
                    continue
                for s in pts:
                    if rel[(q, s)]:
                        trans_count += 1
                        if not rel[(p, s)]:
                            trans_bad.append([p, q, s])
        _check(
            checks,
            f"{lattice}{n}_r{r}_transitive",
            not trans_bad,
            f"{trans_count} composable pairs, {len(trans_bad)} violations",
        )

        antisym_bad = []
        for p in pts:
            for q in pts:
                if rel[(p, q)] and rel[(q, p)] and p != q:
                    antisym_bad.append([p, q])
        _check(
            checks,
            f"{lattice}{n}_r{r}_antisymmetric",
            not antisym_bad,
            f"{len(antisym_bad)} violations",
        )

        # Same-time distinct events are spacelike-incomparable.
        incomparable_bad = []
        for t in range(t_max + 1):
            for x in range(n):
                for y in range(n):
                    if x == y:
                        continue
                    if rel[((x, t), (y, t))] or rel[((y, t), (x, t))]:
                        incomparable_bad.append([x, y, t])
        _check(
            checks,
            f"{lattice}{n}_r{r}_same_time_incomparable",
            not incomparable_bad,
            f"{len(incomparable_bad)} violations",
        )

        # Cone closure: Fut(x,t) is upward closed and Past(y,t') downward closed.
        cone_bad = []
        for (x, t) in pts:
            fut = core.future_cone_point(x, t, r, t_max, lattice, n)
            for (y, tp) in list(fut):
                for (q, tq) in pts:
                    if rel[((y, tp), (q, tq))] and (q, tq) not in fut:
                        cone_bad.append([x, t, y, tp, q, tq])
        _check(
            checks,
            f"{lattice}{n}_r{r}_future_cone_upward_closed",
            not cone_bad,
            f"{len(cone_bad)} violations",
        )

        per_config.append(
            {
                "lattice": lattice,
                "n_sites": n,
                "r": r,
                "t_max": t_max,
                "points": len(pts),
                "relation_pairs_true": sum(1 for v in rel.values() if v),
                "transitive_composable_pairs": trans_count,
                "cone_distance_mismatches": len(dist_mismatches),
                "path_distance_mismatches": len(path_mismatches),
            }
        )

    # Explicit sample spacelike/timelike instances.
    examples = {
        "ring5_r1_timelike_0_0_to_1_1": core.influence_distance(0, 0, 1, 1, 1, "ring", 5),
        "ring5_r1_spacelike_0_0_to_3_1": core.influence_distance(0, 0, 3, 1, 1, "ring", 5),
        "ring5_r1_spacelike_3_1_to_0_0": core.influence_distance(3, 1, 0, 0, 1, "ring", 5),
        "open5_r1_timelike_0_0_to_2_2": core.influence_distance(0, 0, 2, 2, 1, "open", 5),
        "open5_r1_spacelike_0_0_to_3_2": core.influence_distance(0, 0, 3, 2, 1, "open", 5),
    }

    failures = [c for c in checks if not c["ok"]]
    return {
        "checks": len(checks),
        "failures": failures,
        "per_config": per_config,
        "examples": examples,
    }


# ---------------------------------------------------------------------------
# Section 4: exact spacelike commutators
# ---------------------------------------------------------------------------


def check_spacelike_commutators() -> dict:
    circuits = declared_circuits()
    checks: List[dict] = []
    samples: List[dict] = []

    specs = [
        ("ring5_d1_local", 1),
        ("ring5_d2_mixed", 1),
        ("open4_d2", 2),
    ]
    for cname, t_final in specs:
        circ = circuits[cname]
        assert circ.n_sites is not None
        n = circ.n_sites
        prefix = prefix_circuit(circ, t_final)
        r = prefix.radius
        for x in range(n):
            for y in range(n):
                if x == y:
                    continue
                d = core.lattice_distance(circ.lattice, n, x, y)
                if d <= r * t_final:
                    continue  # not spacelike at this final time
                for pauli_x in ("X", "Z", "Y"):
                    O_x = core.pauli_operator(pauli_x, x, n)
                    evolved = core.apply_circuit_to_operator_forward(O_x, prefix)
                    supp = core.exact_operator_support(evolved, n)
                    _check(
                        checks,
                        f"{cname}_spacelike_{pauli_x}{x}_t{t_final}_support_excludes_{y}",
                        y not in supp,
                        f"support={sorted(supp)}",
                    )
                    for pauli_y in ("X", "Z", "Y"):
                        O_y = core.pauli_operator(pauli_y, y, n)
                        comm = core.mat_commutator(evolved, O_y)
                        _check(
                            checks,
                            f"{cname}_spacelike_comm_0_{t_final}_{x}_{y}_{pauli_x}_{pauli_y}",
                            core.mat_is_zero(comm),
                            f"d={d} r*t={r * t_final}",
                        )
                        if len(samples) < 8:
                            samples.append(
                                {
                                    "circuit": circ.name,
                                    "time": t_final,
                                    "initial_pauli": f"{pauli_x}@{x}",
                                    "measurement_pauli": f"{pauli_y}@{y}",
                                    "lattice_distance": d,
                                    "cone_radius": r * t_final,
                                    "evolved_support": sorted(supp),
                                    "commutator_is_zero": core.mat_is_zero(comm),
                                }
                            )

    # Disjoint tensor-factor supports commute (exact finite lemma checks).
    n = 4
    disjoint_pairs = [
        (core.region_pauli_operator(["X", "Z"], [0, 2], n), core.region_pauli_operator(["Z", "X"], [1, 3], n)),
        (core.pauli_operator("X", 0, n), core.region_pauli_operator(["Y", "Z", "Z"], [1, 2, 3], n)),
    ]
    for idx, (OA, OB) in enumerate(disjoint_pairs):
        _check(
            checks,
            f"disjoint_support_commutes_{idx}",
            core.mat_is_zero(core.mat_commutator(OA, OB)),
        )

    # Timelike witness: maximal-speed SWAP gives nonzero commutator at distance 1.
    c_swap = circuits["open4_d2"]
    prefix = prefix_circuit(c_swap, 2)
    O0 = core.pauli_operator("X", 0, 4)
    evolved = core.apply_circuit_to_operator_forward(O0, prefix)
    comm_timelike = core.mat_commutator(evolved, core.pauli_operator("Z", 1, 4))
    timelike = {
        "circuit": c_swap.name,
        "time": 2,
        "initial": "X@0",
        "measurement": "Z@1",
        "evolved_support": sorted(core.exact_operator_support(evolved, 4)),
        "commutator_is_zero": core.mat_is_zero(comm_timelike),
    }

    # Overlapping support does not have to commute (exact nonzero witness).
    overlap = core.mat_commutator(
        core.pauli_operator("X", 0, 4), core.pauli_operator("Z", 0, 4)
    )

    failures = [c for c in checks if not c["ok"]]
    return {
        "checks": len(checks),
        "failures": failures,
        "samples": samples,
        "timelike_witness": timelike,
        "overlap_commutator_nonzero": not core.mat_is_zero(overlap),
    }


# ---------------------------------------------------------------------------
# Section 5: operational no-signaling certificates
# ---------------------------------------------------------------------------


def _povm_effects_1q() -> List[Tuple[str, core.Matrix]]:
    half = F(1, 2)
    Mplus = core.rows_to_matrix([[half, half], [half, half]])
    Mminus = core.rows_to_matrix([[half, -half], [-half, half]])
    return [
        ("Z0", core.rows_to_matrix([[1, 0], [0, 0]])),
        ("Z1", core.rows_to_matrix([[0, 0], [0, 1]])),
        ("Xplus", Mplus),
        ("Xminus", Mminus),
    ]


def _reduced_state_channel_checks() -> Tuple[List[dict], List[dict]]:
    states = declared_states()
    channels = core.named_single_qubit_channels()
    effects = _povm_effects_1q()

    # Build mixed states for N=2 and N=3.
    mixed2 = {
        "mixed_2": mixed_density_from_pure_states(
            [
                (F(1, 3), states["bell_exact_2"]["vector"]),
                (F(2, 3), states["phi_exact_2"]["vector"]),
            ]
        )
    }
    mixed3 = {
        "mixed_3": mixed_density_from_pure_states(
            [
                (F(1, 3), states["ghz_exact_3"]["vector"]),
                (F(2, 3), states["superp_exact_3"]["vector"]),
            ]
        )
    }
    cases = [
        ("bell_exact_2", 2, 0, 1, core.matrix_from_vector(states["bell_exact_2"]["vector"])),
        ("phi_exact_2", 2, 0, 1, core.matrix_from_vector(states["phi_exact_2"]["vector"])),
        ("mixed_2", 2, 0, 1, mixed2["mixed_2"]),
        ("ghz_exact_3", 3, 0, 1, core.matrix_from_vector(states["ghz_exact_3"]["vector"])),
        ("superp_exact_3", 3, 0, 1, core.matrix_from_vector(states["superp_exact_3"]["vector"])),
        ("mixed_3", 3, 0, 1, mixed3["mixed_3"]),
    ]
    checks: List[dict] = []
    witnesses: List[dict] = []
    for sname, n, a_site, b_site, rho in cases:
        rho_a_before = core.partial_trace_density(rho, [a_site], n)
        probs_before = {
            ename: core.mat_trace(core.mat_mul(rho_a_before, M))
            for ename, M in effects
        }
        rho_b_before = core.partial_trace_density(rho, [b_site], n)
        for cname, kraus in sorted(channels.items()):
            rho_after = core.apply_local_superoperator(rho, kraus, [b_site], n)
            _check(
                checks,
                f"{sname}_{cname}_trace_preserved",
                core.mat_trace(rho_after) == core.GQ_ONE,
            )
            _check(
                checks,
                f"{sname}_{cname}_hermitian_preserved",
                core.is_hermitian(rho_after),
            )
            rho_a_after = core.partial_trace_density(rho_after, [a_site], n)
            _check(
                checks,
                f"{sname}_{cname}_rhoA_invariant",
                core.mat_equal(rho_a_before, rho_a_after),
            )
            for ename, M in effects:
                prob_after = core.mat_trace(core.mat_mul(rho_a_after, M))
                _check(
                    checks,
                    f"{sname}_{cname}_povm_{ename}_invariant",
                    prob_after == probs_before[ename],
                )
            rho_b_after = core.partial_trace_density(rho_after, [b_site], n)
            if cname == "unitary_X":
                witnesses.append(
                    {
                        "state": sname,
                        "channel": cname,
                        "rhoA_equal": core.mat_equal(rho_a_before, rho_a_after),
                        "rhoB_changed": not core.mat_equal(rho_b_before, rho_b_after),
                    }
                )

    # Composed channels remain CPTP and still leave rho_A invariant.
    comp_specs = [
        ("S_then_amplitude_damp", ["unitary_S", "amplitude_damp_16_25"]),
        ("X_then_reset", ["unitary_X", "reset_to_0"]),
        ("mixture_X_then_mixture_Z", ["mixture_I_X_9_25", "mixture_I_Z_9_25"]),
    ]
    for cname_comp, seq in comp_specs:
        kraus = core.named_single_qubit_channels()[seq[0]]
        for name in seq[1:]:
            nxt = core.named_single_qubit_channels()[name]
            kraus = tuple(
                core.mat_mul(K2, K1) for K2 in nxt for K1 in kraus
            )
        _check(checks, f"composed_cptp_{cname_comp}", core.is_cptp(kraus))
        for sname, n, a_site, b_site, rho in cases[:3]:
            before = core.partial_trace_density(rho, [a_site], n)
            after = core.partial_trace_density(
                core.apply_local_superoperator(rho, kraus, [b_site], n), [a_site], n
            )
            _check(
                checks,
                f"composed_{cname_comp}_{sname}_rhoA_invariant",
                core.mat_equal(before, after),
            )

    return checks, witnesses


def _commuting_local_unitary_checks() -> Tuple[List[dict], List[dict]]:
    checks: List[dict] = []
    witnesses: List[dict] = []
    sq = core.single_qubit_gate
    tq = core.two_qubit_gate

    # N=2 layer with disjoint single-site gates on A={0}, B={1}.
    c2 = core.Circuit(
        "comm2", 2, "open", 2, ((sq("S", 0), sq("BSPLIT", 1)),)
    )
    U = core.circuit_unitary(c2)
    expected = core.mat_kron(core.MBSPLIT, core.MS)
    _check(checks, "comm2_full_equals_tensor_product", core.mat_equal(U, expected))
    U_A = core.embed_local_operator(core.MS, [0], 2)
    U_B = core.embed_local_operator(core.MBSPLIT, [1], 2)
    _check(
        checks,
        "comm2_local_unitaries_commute",
        core.mat_is_zero(core.mat_commutator(U_A, U_B)),
    )
    _check(checks, "comm2_full_equals_UA_UB", core.mat_equal(U, core.mat_mul(U_A, U_B)))

    psi = declared_states()["bell_exact_2"]["vector"]
    rho = core.matrix_from_vector(psi)
    rho_a = core.partial_trace_density(rho, [0], 2)
    rho_a_evolved = core.partial_trace_density(
        core.apply_circuit_to_operator_forward(rho, c2), [0], 2
    )
    expected_rho_a = core.mat_mul(core.mat_mul(core.MS, rho_a), core.mat_dagger(core.MS))
    _check(checks, "comm2_rhoA_equals_UA_rhoA_UA_dag", core.mat_equal(rho_a_evolved, expected_rho_a))

    # Independence from the remote unitary U_B: three choices give same rho_A.
    rho_a_results = []
    for b_gate_matrix in (core.MID, core.MX, core.MBSPLIT):
        c = core.Circuit(
            "comm2_remote",
            2,
            "open",
            2,
            ((sq("S", 0), core.Gate("Bgate", (1,), tuple(tuple(x for x in row) for row in b_gate_matrix))),),
        )
        rho_a_results.append(
            core.partial_trace_density(core.apply_circuit_to_operator_forward(rho, c), [0], 2)
        )
    same = all(core.mat_equal(rho_a_results[0], r) for r in rho_a_results[1:])
    _check(checks, "comm2_rhoA_independent_of_UB", same)
    witnesses.append(
        {
            "case": "comm2",
            "rhoA_independent_of_UB": same,
            "rhoA_equals_UA_conjugated": core.mat_equal(rho_a_evolved, expected_rho_a),
        }
    )

    # N=3 layer: A={0}, B={1}, R={2}.
    c3 = core.Circuit(
        "comm3", 3, "open", 2, ((sq("RHAD", 0), sq("X", 1), sq("BSPLIT", 2)),)
    )
    U3 = core.circuit_unitary(c3)
    expected3 = core.mat_kron(core.MBSPLIT, core.mat_kron(core.MX, core.MRHAD))
    _check(checks, "comm3_full_equals_tensor_product", core.mat_equal(U3, expected3))
    psi3 = declared_states()["ghz_exact_3"]["vector"]
    rho3 = core.matrix_from_vector(psi3)
    rho3_a = core.partial_trace_density(rho3, [0], 3)
    res3 = []
    for b_mat in (core.MID, core.MX, core.MS, core.MBSPLIT):
        c = core.Circuit(
            "comm3_remote",
            3,
            "open",
            2,
            ((sq("RHAD", 0), core.Gate("Bgate", (1,), tuple(tuple(x for x in row) for row in b_mat)), sq("BSPLIT", 2)),),
        )
        res3.append(
            core.partial_trace_density(core.apply_circuit_to_operator_forward(rho3, c), [0], 3)
        )
    same3 = all(core.mat_equal(res3[0], r) for r in res3[1:])
    _check(checks, "comm3_rhoA_independent_of_UB", same3)
    expected3_a = core.mat_mul(core.mat_mul(core.MRHAD, rho3_a), core.mat_dagger(core.MRHAD))
    _check(checks, "comm3_rhoA_equals_UA_rhoA_UA_dag", core.mat_equal(res3[0], expected3_a))

    return checks, witnesses


def _apply_channel_to_pure_then_circuit(
    psi: Sequence[core.GQ],
    kraus: Sequence[Sequence[Sequence[core.GQ]]],
    op_sites: Sequence[int],
    circuit: core.Circuit,
    measure_sites: Sequence[int],
) -> core.Matrix:
    assert circuit.n_sites is not None
    n = circuit.n_sites
    out = core.mat_zero(1 << len(measure_sites))
    for K in kraus:
        v = core.apply_local_op_to_vector(psi, K, op_sites, n)
        v = core.apply_circuit_to_vector(v, circuit)
        rho = core.reduced_density_from_pure(v, measure_sites, n)
        out = core.mat_add(out, rho)
    return out


def _dynamical_spacelike_checks() -> Tuple[List[dict], List[dict]]:
    circuits = declared_circuits()
    states = declared_states()
    channels = core.named_single_qubit_channels()
    checks: List[dict] = []
    witnesses: List[dict] = []

    specs = [
        {
            "label": "ring5_d1_site0_to_site3",
            "circuit": circuits["ring5_d1_local"],
            "state_names": ["state_exact_5a", "state_exact_5b"],
            "op_site": 0,
            "measure_site": 3,
            "timelike_site": 2,
        },
        {
            "label": "open4_d2_b_site0_to_site3",
            "circuit": circuits["open4_d2_b"],
            "state_names": ["state_exact_4a", "state_exact_4b"],
            "op_site": 0,
            "measure_site": 3,
            "timelike_site": 2,
        },
    ]
    channel_subset = [
        "identity",
        "unitary_X",
        "unitary_S",
        "unitary_RHAD",
        "unitary_BSPLIT",
        "mixture_I_X_9_25",
        "amplitude_damp_16_25",
    ]
    for spec in specs:
        circ = spec["circuit"]
        assert circ.n_sites is not None
        n = circ.n_sites
        op_site = spec["op_site"]
        measure_site = spec["measure_site"]
        d = core.lattice_distance(circ.lattice, n, op_site, measure_site)
        for sname in spec["state_names"]:
            psi = states[sname]["vector"]
            baseline = _apply_channel_to_pure_then_circuit(
                psi, (core.MID,), [op_site], circ, [measure_site]
            )
            prob_one_before = core.mat_trace(
                core.mat_mul(
                    baseline, core.rows_to_matrix([[0, 0], [0, 1]])
                )
            )
            for cname in channel_subset:
                kraus = channels[cname]
                rho_m = _apply_channel_to_pure_then_circuit(
                    psi, kraus, [op_site], circ, [measure_site]
                )
                _check(
                    checks,
                    f"{spec['label']}_{sname}_{cname}_reduced_invariant",
                    core.mat_equal(baseline, rho_m),
                    f"d={d} r*t={circ.radius * circ.depth}",
                )
                prob_one_after = core.mat_trace(
                    core.mat_mul(
                        rho_m, core.rows_to_matrix([[0, 0], [0, 1]])
                    )
                )
                _check(
                    checks,
                    f"{spec['label']}_{sname}_{cname}_prob_invariant",
                    prob_one_after == prob_one_before,
                )
            # Timelike witness: operation inside the past cone changes rho.
            timelike_circ = prefix_circuit(circ, circ.depth)
            prev_timelike = _apply_channel_to_pure_then_circuit(
                psi, (core.MID,), [spec["timelike_site"]], timelike_circ, [measure_site]
            )
            changed = _apply_channel_to_pure_then_circuit(
                psi, (core.MX,), [spec["timelike_site"]], timelike_circ, [measure_site]
            )
            witnesses.append(
                {
                    "label": spec["label"],
                    "state": sname,
                    "spacelike_distance": d,
                    "cone_radius": circ.radius * circ.depth,
                    "timelike_site": spec["timelike_site"],
                    "timelike_operation_changes_measured_reduced_state": not core.mat_equal(
                        prev_timelike, changed
                    ),
                }
            )
    return checks, witnesses


def check_no_signaling() -> dict:
    kin_checks, kin_witnesses = _reduced_state_channel_checks()
    comm_checks, comm_witnesses = _commuting_local_unitary_checks()
    dyn_checks, dyn_witnesses = _dynamical_spacelike_checks()
    checks = kin_checks + comm_checks + dyn_checks
    failures = [c for c in checks if not c["ok"]]
    return {
        "checks": len(checks),
        "failures": failures,
        "kinematic_checks": len(kin_checks),
        "commuting_unitary_checks": len(comm_checks),
        "dynamical_spacelike_checks": len(dyn_checks),
        "witnesses": kin_witnesses + comm_witnesses + dyn_witnesses,
        "caps": {
            "summed_channels": sorted(core.named_single_qubit_channels()),
            "states": sorted(declared_states()),
            "dynamical_channel_subset": [
                "identity",
                "unitary_X",
                "unitary_S",
                "unitary_RHAD",
                "unitary_BSPLIT",
                "mixture_I_X_9_25",
                "amplitude_damp_16_25",
            ],
        },
    }


# ---------------------------------------------------------------------------
# Section 6: superluminal counterexamples (nonlocal gate witnesses)
# ---------------------------------------------------------------------------


def check_superluminal_witnesses() -> dict:
    sq = core.single_qubit_gate
    tq = core.two_qubit_gate
    checks: List[dict] = []

    # (a) Nonlocal SWAP on ring N=5: declared nearest-neighbour radius r=1.
    n = 5
    swap_long = core.Circuit(
        "ring5_nonlocal_swap_0_3",
        n,
        "ring",
        2,
        ((tq("SWAP", 0, 3), sq("S", 1), sq("RHAD", 2), sq("X", 4)),),
    )
    O = core.pauli_operator("X", 0, n)
    evolved = core.apply_circuit_to_operator_forward(O, swap_long)
    exact = sorted(core.exact_operator_support(evolved, n))
    cone_r1 = sorted(core.light_cone([0], 1, 1, "ring", n))
    _check(
        checks,
        "nonlocal_swap_support_violates_declared_r1_cone",
        not set(exact) <= set(cone_r1),
        f"exact={exact} cone={cone_r1}",
    )

    # (b) Nonlocal CNOT controlled at 0, target at 3.
    cnot_long = core.Circuit(
        "ring5_nonlocal_cnot_0_3",
        n,
        "ring",
        2,
        ((tq("CNOT", 0, 3), sq("S", 1), sq("RHAD", 2), sq("X", 4)),),
    )
    evolved_x = core.apply_circuit_to_operator_forward(
        core.pauli_operator("X", 0, n), cnot_long
    )
    exact_x = sorted(core.exact_operator_support(evolved_x, n))
    _check(
        checks,
        "nonlocal_cnot_support_violates_declared_r1_cone",
        not set(exact_x) <= set(cone_r1),
        f"exact={exact_x} cone={cone_r1}",
    )

    # (c) Operational signaling witness: B={3} operation at t=0, A={0}
    # measurement at t=1, spacelike under r=1 (d=2 > 1).
    psi = _amp(n, [(0, _g(F(3, 5))), (8, _g(F(0), F(4, 5)))])  # site3 excited
    cnot_b_to_a = core.Circuit(
        "ring5_nonlocal_cnot_3_to_0",
        n,
        "ring",
        2,
        ((tq("CNOT", 3, 0), sq("S", 1), sq("RHAD", 2), sq("X", 4)),),
    )
    P1_A = core.embed_local_operator(core.rows_to_matrix([[0, 0], [0, 1]]), [0], n)

    def prob_A1(initial_psi, op_sites, op_matrix, circuit):
        v = core.apply_local_op_to_vector(initial_psi, op_matrix, op_sites, n)
        v = core.apply_circuit_to_vector(v, circuit)
        return core.probability_pure(v, P1_A)

    p_baseline = prob_A1(psi, [3], core.MID, cnot_b_to_a)
    p_after_x = prob_A1(psi, [3], core.MX, cnot_b_to_a)
    delta = p_after_x - p_baseline
    _check(
        checks,
        "nonlocal_cnot_allows_signaling",
        p_after_x != p_baseline,
        f"P1(A) {p_baseline} -> {p_after_x}",
    )

    # Same operational task with the local nearest-neighbour circuit: invariant.
    local_circuit = core.Circuit(
        "ring5_local_layer",
        n,
        "ring",
        2,
        ((tq("SWAP", 1, 2), tq("SWAP", 3, 4), sq("RHAD", 0)),),
    )
    # Use a state with support at site 3 and site 0 so the measurement at 0 is
    # not identically zero; vary the local operation on site 3.
    psi2 = _amp(
        n,
        [
            (1, _g(F(3, 5))),
            (8, _g(F(0), F(4, 5))),
        ],
    )
    p_local_before = prob_A1(psi2, [3], core.MID, local_circuit)
    p_local_after = prob_A1(psi2, [3], core.MX, local_circuit)
    _check(
        checks,
        "local_circuit_blocks_signaling",
        p_local_before == p_local_after,
        f"P1(A) {p_local_before} == {p_local_after}",
    )

    # (d) Exact commutator of spacelike observables is nonzero under nonlocal gate.
    evolved_Z0 = core.apply_circuit_to_operator_forward(
        core.pauli_operator("Z", 0, n), cnot_b_to_a
    )
    O_X3 = core.pauli_operator("X", 3, n)
    comm_nonlocal = core.mat_commutator(evolved_Z0, O_X3)
    _check(
        checks,
        "nonlocal_gate_spacelike_commutator_nonzero",
        not core.mat_is_zero(comm_nonlocal),
    )
    evolved_Z0_local = core.apply_circuit_to_operator_forward(
        core.pauli_operator("Z", 0, n), local_circuit
    )
    comm_local = core.mat_commutator(evolved_Z0_local, O_X3)
    _check(
        checks,
        "local_circuit_spacelike_commutator_zero",
        core.mat_is_zero(comm_local),
    )

    # (e) Open-block nonlocal CNOT(0,3) violates the r=1 cone.
    open_long = core.Circuit(
        "open4_nonlocal_cnot_0_3",
        4,
        "open",
        2,
        ((tq("CNOT", 0, 3), sq("S", 1), sq("RHAD", 2)),),
    )
    evolved_o = core.apply_circuit_to_operator_forward(
        core.pauli_operator("X", 0, 4), open_long
    )
    exact_o = sorted(core.exact_operator_support(evolved_o, 4))
    cone_o = sorted(core.light_cone([0], 1, 1, "open", 4))
    _check(
        checks,
        "open_nonlocal_cnot_violates_declared_r1_cone",
        not set(exact_o) <= set(cone_o),
        f"exact={exact_o} cone={cone_o}",
    )

    failures = [c for c in checks if not c["ok"]]
    return {
        "checks": len(checks),
        "failures": failures,
        "nonlocal_swap": {
            "declared_radius": 1,
            "actual_gate_radius": swap_long.radius,
            "initial_support": [0],
            "exact_support": exact,
            "cone_r1_t1": cone_r1,
            "violates_light_cone": not set(exact) <= set(cone_r1),
        },
        "nonlocal_cnot_0_3": {
            "initial_support": [0],
            "exact_support": exact_x,
            "cone_r1_t1": cone_r1,
            "violates_light_cone": not set(exact_x) <= set(cone_r1),
        },
        "signaling_witness": {
            "declared_radius": 1,
            "operation_site": 3,
            "operation_time": 0,
            "measurement_site": 0,
            "measurement_time": 1,
            "lattice_distance": 2,
            "r_times_dt": 1,
            "spacelike_in_declared_model": True,
            "probability_A1_without_X3": str(p_baseline),
            "probability_A1_with_X3": str(p_after_x),
            "probability_delta": str(delta),
            "signals": p_after_x != p_baseline,
            "local_circuit_probability_without_X3": str(p_local_before),
            "local_circuit_probability_with_X3": str(p_local_after),
            "local_circuit_signals": p_local_before != p_local_after,
        },
        "nonlocal_spacelike_commutator_nonzero": not core.mat_is_zero(comm_nonlocal),
        "local_spacelike_commutator_zero": core.mat_is_zero(comm_local),
    }


# ---------------------------------------------------------------------------
# Section 7: composition
# ---------------------------------------------------------------------------


def check_composition() -> dict:
    checks: List[dict] = []
    circuits = declared_circuits()

    # Structural support composition on ring and open.
    for c1_name, c2_name in (
        ("open4_d2", "open4_d3"),
        ("ring5_d1_local", "ring5_d2_mixed"),
        ("ring5_d1_local", "ring5_d1_local"),
    ):
        c1 = circuits[c1_name]
        c2 = circuits[c2_name]
        if (c1.n_sites, c1.lattice) != (c2.n_sites, c2.lattice):
            continue
        concat = core.concatenate_circuits(f"{c1.name}+{c2.name}", c1, c2)
        assert c1.n_sites is not None
        for init in ([0], [0, 1] if c1.n_sites > 1 else [0], [c1.n_sites - 1]):
            f = core.propagate_support(init, concat, "forward")
            f1 = core.propagate_support(init, c1, "forward")
            f2 = core.propagate_support(f1["support"], c2, "forward")
            _check(
                checks,
                f"struct_forward_compose_{c1_name}_{c2_name}_{init}",
                f["support"] == f2["support"],
            )
            p = core.propagate_support(init, concat, "pullback")
            p2 = core.propagate_support(init, c2, "pullback")
            p1 = core.propagate_support(p2["support"], c1, "pullback")
            _check(
                checks,
                f"struct_pullback_compose_{c1_name}_{c2_name}_{init}",
                p["support"] == p1["support"],
            )

    # Exact circuit composition on finite N=3.
    c1 = circuits["ring3_d1"]
    c2 = core.Circuit(
        "ring3_d1b",
        3,
        "ring",
        2,
        ((core.two_qubit_gate("SWAP", 1, 2), core.single_qubit_gate("RHAD", 0)),),
    )
    concat = core.concatenate_circuits("ring3_concat", c1, c2)
    U1 = core.circuit_unitary(c1)
    U2 = core.circuit_unitary(c2)
    Uc = core.circuit_unitary(concat)
    _check(
        checks,
        "exact_unitary_compositional",
        core.mat_equal(Uc, core.mat_mul(U2, U1)),
    )
    O = core.region_pauli_operator(["X", "Z"], [0, 2], 3)
    F_cat = core.apply_circuit_to_operator_forward(O, concat)
    F_seq = core.apply_circuit_to_operator_forward(
        core.apply_circuit_to_operator_forward(O, c1), c2
    )
    _check(checks, "exact_forward_compositional", core.mat_equal(F_cat, F_seq))
    P_cat = core.apply_circuit_to_operator_pullback(O, concat)
    P_seq = core.apply_circuit_to_operator_pullback(
        core.apply_circuit_to_operator_pullback(O, c2), c1
    )
    _check(checks, "exact_pullback_compositional", core.mat_equal(P_cat, P_seq))

    # Repeated QCA period: two applications of a depth-D radius-r period.
    repeated_records = []
    for cname in ("open4_d2", "ring5_d1_local", "ring5_d2_mixed"):
        c = circuits[cname]
        assert c.n_sites is not None
        n = c.n_sites
        twice = core.concatenate_circuits(f"{c.name}_twice", c, c)
        cone2 = core.light_cone([0], c.radius, 2 * c.depth, c.lattice, n)
        cone_chain = core.light_cone(
            core.light_cone([0], c.radius, c.depth, c.lattice, n),
            c.radius,
            c.depth,
            c.lattice,
            n,
        )
        _check(
            checks,
            f"cone_chain_equals_repeated_{cname}",
            set(cone_chain) == set(cone2),
        )
        for pauli in ("X", "Z"):
            O = core.pauli_operator(pauli, 0, n)
            exact = core.exact_operator_support(
                core.apply_circuit_to_operator_forward(O, twice), n
            )
            _check(
                checks,
                f"repeated_period_support_within_cone_{cname}_{pauli}",
                exact <= set(cone2),
                f"exact={sorted(exact)} cone={sorted(cone2)}",
            )
            repeated_records.append(
                {
                    "circuit": c.name,
                    "pauli": pauli,
                    "exact_support": sorted(exact),
                    "cone_2rD": sorted(cone2),
                }
            )

    # No-signaling persists under channel composition (exact check folded from
    # section 5; here re-check via a single composed channel and two states).
    states = declared_states()
    channels = core.named_single_qubit_channels()
    rho = core.matrix_from_vector(states["bell_exact_2"]["vector"])
    kraus = tuple(
        core.mat_mul(K2, K1)
        for K2 in channels["amplitude_damp_16_25"]
        for K1 in channels["unitary_BSPLIT"]
    )
    _check(checks, "composed_channel_cptp", core.is_cptp(kraus))
    before = core.partial_trace_density(rho, [0], 2)
    after = core.partial_trace_density(
        core.apply_local_superoperator(rho, kraus, [1], 2), [0], 2
    )
    _check(checks, "composed_channel_rhoA_invariant", core.mat_equal(before, after))

    failures = [c for c in checks if not c["ok"]]
    return {
        "checks": len(checks),
        "failures": failures,
        "repeated_period_records": repeated_records,
    }


# ---------------------------------------------------------------------------
# Model declaration and main
# ---------------------------------------------------------------------------


def model_declaration() -> dict:
    return {
        "local_hilbert_space": "H_site = C^2 (d = 2 qubit)",
        "arithmetic_field": "exact Gaussian rationals Q(i); no floating point",
        "lattices": ["open block {0..N-1}", "ring Z_N", "infinite line Z (structural only)"],
        "basis_ordering": "integer index = sum_i s_i 2^i (site 0 least significant)",
        "gate_local_ordering": "sites tuple position j is local index bit j",
        "circuit": "ordered layers of pairwise-disjoint local unitary gates; layer 0 first; U = V_{D-1}...V_0",
        "radius": "circuit radius r = max gate support diameter in declared lattice metric",
        "depth": "D = number of layers",
        "forward_propagation": "phi_t(O) = U_t O U_t^dag (support in future cone)",
        "pullback_propagation": "alpha_t(O) = U_t^dag O U_t (support in backward cone)",
        "causal_order": "x influences y iff future cone of x intersects past cone of y; equivalently d(x,y) <= r(t'-t) for t <= t'",
        "no_signaling": "for spacelike-disjoint regions A,B any local CPTP operation on B leaves rho_A and all A-POVM probabilities invariant",
        "caps": {
            "max_n_sites_exact_matrices": 5,
            "max_depth": 3,
            "causal_order_configs": [
                ["ring", 5, 1, 3],
                ["ring", 7, 1, 3],
                ["ring", 5, 2, 2],
                ["open", 5, 1, 3],
                ["open", 6, 2, 2],
            ],
        },
    }


def run_all() -> dict:
    arithmetic = check_arithmetic_and_gates()
    light_cone = check_light_cone_support()
    causal = check_causal_order()
    commutators = check_spacelike_commutators()
    no_signaling = check_no_signaling()
    superluminal = check_superluminal_witnesses()
    composition = check_composition()

    sections = {
        "arithmetic_and_gates": arithmetic,
        "light_cone_support": light_cone,
        "causal_order": causal,
        "spacelike_commutators": commutators,
        "no_signaling": no_signaling,
        "superluminal_counterexamples": superluminal,
        "composition": composition,
    }
    totals = {}
    for name, sec in sections.items():
        totals[name] = {
            "checks": sec["checks"],
            "failures": len(sec["failures"]),
        }
    totals["total_checks"] = sum(v["checks"] for v in totals.values())
    totals["total_failures"] = sum(v["failures"] for v in totals.values() if isinstance(v, dict))

    return {
        "lane": LANE,
        "model": model_declaration(),
        "sections": sections,
        "totals": totals,
    }


def main() -> None:
    results = run_all()
    DATA_DIR.mkdir(exist_ok=True)
    RESULTS_PATH.write_text(
        json.dumps(sanitize(results), indent=2, sort_keys=True) + "\n"
    )
    source_hashes = {}
    for rel in SOURCE_PATHS:
        path = ROOT / rel
        if path.exists():
            source_hashes[rel] = sha256(path)
    manifest = {
        "lane": LANE,
        "results_file": "data/results.json",
        "results_sha256": sha256(RESULTS_PATH),
        "source_sha256": source_hashes,
        "command": "python3 -m experiments.round10_qca_nosignal.run_all",
        "deterministic": True,
    }
    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    print(
        "round10_qca_nosignal totals:",
        json.dumps(results["totals"], sort_keys=True),
    )


if __name__ == "__main__":
    main()
