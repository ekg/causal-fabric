"""Round-10 lane W8 run_all: exact certificates for Clifford QCA <-> GF(2) symplectic.

Everything is exact GF(2) / integer / Fraction / Q(zeta_8) arithmetic except the
explicitly labelled numerical reduced-spectrum check in the non-Clifford contrast.
"""

from __future__ import annotations

from fractions import Fraction
import hashlib
import json
from pathlib import Path

from experiments.round10_qm_stabilizer_clifford import core

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]
DATA_DIR = BASE / "data"
RESULTS_PATH = DATA_DIR / "results.json"
SOURCE_PATHS = (
    "experiments/round10_qm_stabilizer_clifford/__init__.py",
    "experiments/round10_qm_stabilizer_clifford/core.py",
    "experiments/round10_qm_stabilizer_clifford/run_all.py",
    "experiments/round10_qm_stabilizer_clifford/notes.md",
    "experiments/round10_qm_stabilizer_clifford/claims.tsv",
    "tests/test_round10_qm_stabilizer_clifford.py",
)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def sanitize(obj):
    if isinstance(obj, Fraction):
        return f"{obj.numerator}/{obj.denominator}"
    if isinstance(obj, dict):
        return {str(k): sanitize(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [sanitize(v) for v in obj]
    if isinstance(obj, (set, frozenset)):
        return [sanitize(v) for v in sorted(obj, key=str)]
    return obj


# ---------------------------------------------------------------------------
# 1. Pauli / Clifford formalism
# ---------------------------------------------------------------------------


def check_pauli_clifford() -> dict:
    failures = []
    gate_checks = 0
    gate_reports = []

    gate_specs = [
        (1, "I", (0,)),
        (1, "H", (0,)),
        (1, "S", (0,)),
        (1, "Sdag", (0,)),
        (1, "X", (0,)),
        (1, "Z", (0,)),
        (2, "H", (0,)),
        (2, "S", (1,)),
        (2, "CNOT", (0, 1)),
        (2, "CNOT", (1, 0)),
        (2, "CZ", (0, 1)),
        (2, "SWAP", (0, 1)),
    ]
    for n, gate, targets in gate_specs:
        U = core.gate_unitary_matrix(n, gate, targets)
        m = core.gate_clifford_map(n, gate, targets)
        ok = True
        for v in range(1 << (2 * n)):
            for p in range(4):
                gv, gp = core.apply_map_to_pauli(m, v, p)
                Q = core.dense_heisenberg_conjugate(U, v, p, n)
                P = core.pauli_matrix(gv, gp, n)
                gate_checks += 1
                if Q != P:
                    ok = False
                    failures.append({
                        "kind": "gate_dense", "n": n, "gate": gate,
                        "targets": list(targets), "v": v, "p": p,
                    })
                    break
            if not ok:
                break
        gate_reports.append({
            "n": n, "gate": gate, "targets": list(targets), "exact_match": ok,
            "symplectic": core.is_symplectic_map(m),
            "linear_homomorphism": core.verify_clifford_map_linearity(m),
        })

    # Circuit maps vs dense unitary and composition order.
    circuit_checks = 0
    circuit_specs = [
        (2, [[("H", (0,))], [("CNOT", (0, 1))]], "bell_2"),
        (2, [[("H", (0,))], [("S", (0,))], [("CNOT", (0, 1))], [("CZ", (0, 1))]], "two_qubit"),
        (3, [[("H", (0,))], [("CNOT", (0, 1))], [("CNOT", (1, 2))]], "ghz_3"),
    ]
    circuit_reports = []
    for n, layers, label in circuit_specs:
        U = core.clifford_map_unitary(n, layers)
        m = core.circuit_clifford_map(n, layers)
        ok = core.is_symplectic_map(m) and core.verify_clifford_map_linearity(m)
        # exhaustive for n=2; basis vectors for n=3 to keep runtime bounded
        if n <= 2:
            iter_vs = range(1 << (2 * n))
            iter_ps = range(4)
        else:
            iter_vs = [1 << k for k in range(2 * n)]
            iter_ps = (0, 2)
        for v in iter_vs:
            for p in iter_ps:
                gv, gp = core.apply_map_to_pauli(m, v, p)
                circuit_checks += 1
                if core.dense_heisenberg_conjugate(U, v, p, n) != core.pauli_matrix(gv, gp, n):
                    ok = False
                    failures.append({"kind": "circuit_dense", "label": label, "v": v, "p": p})
                    break
            if not ok:
                break
        inv = core.inverse_clifford_map(m)
        comp = core.compose_clifford_maps(m, inv)
        inv_ok = comp.images == core.identity_clifford_map(n).images
        if not inv_ok:
            failures.append({"kind": "inverse", "label": label})
        circuit_reports.append({
            "label": label, "n": n, "exact_match": ok,
            "symplectic": core.is_symplectic_map(m),
            "linear_homomorphism": core.verify_clifford_map_linearity(m),
            "inverse_ok": inv_ok,
        })

    # Composition (homomorphism) check against dense matrix product.
    n = 2
    layers1 = [[("H", (0,))], [("S", (0,))]]
    layers2 = [[("CNOT", (0, 1))], [("CZ", (0, 1))]]
    m1 = core.circuit_clifford_map(n, layers1)
    m2 = core.circuit_clifford_map(n, layers2)
    comp_map = core.compose_clifford_maps(m1, m2)
    U1 = core.clifford_map_unitary(n, layers1)
    U2 = core.clifford_map_unitary(n, layers2)
    # compose(m1, m2)(sigma) = m2(m1(sigma)) = phi_{U1 U2}(sigma).
    Ucomp = core.mat_mul(U1, U2)
    comp_checks = 0
    comp_ok = True
    for v in range(1 << (2 * n)):
        for p in range(4):
            gv, gp = core.apply_map_to_pauli(comp_map, v, p)
            comp_checks += 1
            if core.dense_heisenberg_conjugate(Ucomp, v, p, n) != core.pauli_matrix(gv, gp, n):
                comp_ok = False
                failures.append({"kind": "composition_dense", "v": v, "p": p})
                break
        if not comp_ok:
            break

    # Non-Clifford T witness: T^dagger X T is not a Pauli string.
    UT = core.gate_unitary_matrix(1, "T", (0,))
    QX = core.dense_heisenberg_conjugate(UT, 1, 0, 1)
    QZ = core.dense_heisenberg_conjugate(UT, 2, 0, 1)
    t_x_pauli = core.matrix_is_pauli_string(QX, 1)
    t_z_pauli = core.matrix_is_pauli_string(QZ, 1)
    t_witness = {
        "T_dagger_X_T_is_pauli": t_x_pauli is not None,
        "T_dagger_Z_T_is_pauli": t_z_pauli is not None,
        "T_dagger_Z_T_equals_Z": QZ == core.pauli_matrix(2, 0, 1),
        "T_dagger_X_T_entries": [
            [str(x) for x in row] for row in [
                [f"{e.a}+{e.b}i+{e.c}s2+{e.d}i*s2" for e in row] for row in QX
            ]
        ],
        "conclusion": "T is non-Clifford: conjugation sends X to a non-Pauli string",
    }
    if t_x_pauli is not None:
        failures.append({"kind": "T_not_nonclifford"})

    return {
        "gate_dense_checks": gate_checks,
        "gate_dense_failures": [f for f in failures if f.get("kind") == "gate_dense"],
        "gate_reports": gate_reports,
        "circuit_dense_checks": circuit_checks,
        "circuit_reports": circuit_reports,
        "composition_checks": comp_checks,
        "composition_exact": comp_ok,
        "nonclifford_T_witness": t_witness,
        "failures": failures,
    }


# ---------------------------------------------------------------------------
# 2. Locality, banded GF(2) map, finite propagation, no-signaling
# ---------------------------------------------------------------------------


def crossing_cost(model: core.CircuitQCA, subset_A) -> int:
    A = set(subset_A)
    cost = 0
    for layer in model.layers:
        for gate, targets in layer:
            ts = set(targets)
            if (ts & A) and (ts - A):
                if gate in ("CNOT", "CZ"):
                    cost += 1  # operator Schmidt rank 2 -> at most 1 bit
                elif gate == "SWAP":
                    cost += 2  # operator Schmidt rank 4 -> at most 2 bits
    return cost


def check_locality() -> dict:
    model_specs = []
    for N in (8, 10, 12):
        model_specs.append(core.model_cluster_ring(N))
    for N in (8, 10, 12):
        model_specs.append(core.model_hadamard_cnot_ring(N))
    model_specs.append(core.model_cnot_ladder_ring(8))
    model_specs.append(core.model_swap_ring(8))

    # Also include the explicit Rule-170 shift QCA (finite-radius unitary).
    N = 8
    F = core.additive_ring_matrix(0, 0, 1, N)
    shift_map = core.clifford_map_from_classical_matrix(N, F)
    qca_reports = {}
    failures = []
    total_checks = 0
    ns_checks = 0
    ns_failures = []

    for model in model_specs:
        name = f"{model.name}_N{model.n_sites}"
        step_map = core.clifford_map_of_circuit_qca(model)
        symp = core.is_symplectic_map(step_map)
        lin = core.verify_clifford_map_linearity(step_map)
        R = model.step_radius
        rows = []
        for t in range(0, 4):
            mt = core.qca_step_map(model, t)
            bw = core.symplectic_matrix_bandwidth_on_ring(mt)
            max_sup = max(core.max_image_support(mt, q) for q in range(model.n_sites))
            prop_rad = max(core.propagation_radius_of_map(mt, q) for q in range(model.n_sites))
            bound = t * R
            ok = bw <= bound and prop_rad <= bound and max_sup <= 2 * bound + 1
            total_checks += 1
            if not ok:
                failures.append({"model": name, "t": t, "bw": bw, "bound": bound})
            rows.append({
                "t": t, "matrix_bandwidth": bw, "propagation_radius": prop_rad,
                "max_image_support_size": max_sup, "bound_radius": bound, "ok": ok,
            })
            if t >= 1:
                # no-signaling: A={0}, B outside cyclic distance > t*R
                cone_radius = t * R
                B = [q for q in range(model.n_sites)
                     if core.cyclic_distance_on_ring(q, 0, model.n_sites) > cone_radius]
                if B:
                    ns_checks += 1
                    if not core.no_signaling_check(mt, [0], B, model.n_sites):
                        ns_failures.append({"model": name, "t": t, "direction": "forward_B_to_A"})
                inv = core.inverse_clifford_map(mt)
                cone = set(core.causality_cone_sites(0, cone_radius, model.n_sites))
                for bi in (0, model.n_sites):
                    ns_checks += 1
                    sup = set(core.support_set_of_map_image(inv, bi))
                    if not sup <= cone:
                        ns_failures.append({
                            "model": name, "t": t, "direction": "inverse_A_cone",
                            "support": sorted(sup), "cone": sorted(cone),
                        })
        qca_reports[name] = {
            "model": model.name, "n": model.n_sites, "step_radius": R,
            "layer_radii": list(model.layer_radii),
            "symplectic": symp, "linear_homomorphism": lin,
            "dynamic_checks": rows,
        }
        if not symp or not lin:
            failures.append({"model": name, "symplectic": symp, "linear": lin})

    # Rule-170 shift QCA step map (radius 1).
    shift_ok = core.is_symplectic_map(shift_map) and core.verify_clifford_map_linearity(shift_map)
    shift_rows = []
    for t in range(0, 5):
        mt = core.clifford_map_power(shift_map, t)
        bw = core.symplectic_matrix_bandwidth_on_ring(mt)
        prop_rad = max(core.propagation_radius_of_map(mt, q) for q in range(N))
        ok = bw <= t and prop_rad <= t
        total_checks += 1
        if not ok:
            failures.append({"model": "rule170_shift_N8", "t": t})
        shift_rows.append({
            "t": t, "matrix_bandwidth": bw, "propagation_radius": prop_rad,
            "max_image_support_size": max(core.max_image_support(mt, q) for q in range(N)),
            "bound_radius": t, "ok": ok,
        })
    qca_reports["rule170_shift_N8"] = {
        "model": "rule170_shift", "n": N, "step_radius": 1,
        "symplectic": core.is_symplectic_map(shift_map),
        "linear_homomorphism": core.verify_clifford_map_linearity(shift_map),
        "dynamic_checks": shift_rows,
    }
    if not shift_ok:
        failures.append({"model": "rule170_shift_N8", "symplectic_or_linear": False})

    return {
        "qca_reports": qca_reports,
        "locality_checks": total_checks,
        "locality_failures": failures,
        "no_signaling_checks": ns_checks,
        "no_signaling_failures": ns_failures,
    }


# ---------------------------------------------------------------------------
# 3. Exact link to additive GF(2) CA and Round-9 operator algebra
# ---------------------------------------------------------------------------


def edge_row_support_table(a: int, b: int, c: int, w: int, T: int) -> dict:
    A = core.additive_open_matrix(a, b, c, w)
    edge_rows = [1 << 0] if w == 1 else [1 << 0, 1 << (w - 1)]
    cur = edge_rows
    rows = []
    for t in range(T + 1):
        rows.extend(cur)
        if t < T:
            cur = [core.row_mul_gf2(r, A, w) for r in cur]
    support_sizes = []
    cur = edge_rows
    for t in range(T + 1):
        support_sizes.append([r.bit_count() for r in cur])
        if t < T:
            cur = [core.row_mul_gf2(r, A, w) for r in cur]
    return {
        "w": w, "T": T,
        "edge_row_support_sizes_by_t": support_sizes,
        "span_rank": core.gf2_rank(rows),
        "formula_rank": core.additive_formula_rank(a, b, c, w, T),
    }


def z_action_rows_from_map(m: core.CliffordMap) -> list:
    n = m.n
    out = []
    for k in range(n):
        v, _p = core.apply_map_to_pauli(m, 1 << (n + k), 0)
        out.append(v >> n)
    return out


def check_additive_bridge() -> dict:
    parts = core.affine_linear_parts()
    failures = []
    rank_checks = 0
    for (a, b, c) in parts:
        for w in range(1, 9):
            for T in range(0, 7):
                r_span = core.additive_z_observable_span_rank(a, b, c, w, T)
                r_dir = core.additive_observability_rank(a, b, c, w, T)
                r_form = core.additive_formula_rank(a, b, c, w, T)
                rank_checks += 1
                if not (r_span == r_dir == r_form):
                    failures.append({
                        "kind": "rank", "part": [a, b, c], "w": w, "T": T,
                        "span": r_span, "direct": r_dir, "formula": r_form,
                    })

    # Round-9 baseline cross-check (optional import; read-only).
    r9_cross = {"available": False}
    try:
        from experiments.round9_coord_horizon import core as r9core  # type: ignore

        r9_cross["available"] = True
        r9_checks = 0
        r9_failures = []
        for rule, (a, b, c), _e in r9core.affine_rules():
            for w in range(1, 7):
                for T in range(0, 5):
                    ours = core.additive_z_observable_span_rank(a, b, c, w, T)
                    theirs = r9core.observability_rank_exact(a, b, c, w, T)
                    formula = r9core.formula_rank(a, b, c, w, T)
                    r9_checks += 1
                    if not (ours == theirs == formula):
                        r9_failures.append({
                            "rule": rule, "part": [a, b, c], "w": w, "T": T,
                            "ours": ours, "r9_exact": theirs, "r9_formula": formula,
                        })
        r9_cross.update({
            "affine_rules": len(r9core.affine_rules()),
            "widths": [1, 2, 3, 4, 5, 6],
            "horizons": [0, 1, 2, 3, 4],
            "checks": r9_checks,
            "failures": r9_failures,
        })
    except Exception as exc:  # noqa: BLE001
        r9_cross["error"] = repr(exc)

    # Frobenius A^{2^k} = a L^{2^k} + b I + c R^{2^k} on periodic rings.
    frob_checks = 0
    frob_failures = []
    for (a, b, c) in parts:
        for N in range(2, 10):
            for k in range(0, 5):
                lhs = core.frobenius_lhs(a, b, c, N, k)
                rhs = core.frobenius_rhs(a, b, c, N, k)
                frob_checks += 1
                if lhs != rhs:
                    frob_failures.append({"part": [a, b, c], "N": N, "k": k})
    frob_examples = []
    for label, part, N, k in (
        ("rule150_N4_k1_wrap_cancel", (1, 1, 1), 4, 1),
        ("rule150_N8_k1", (1, 1, 1), 8, 1),
        ("rule90_N5_k1", (1, 0, 1), 5, 1),
        ("rule102_N5_k1", (0, 1, 1), 5, 1),
        ("rule170_N8_k2", (0, 0, 1), 8, 2),
    ):
        lhs = core.frobenius_lhs(*part, N, k)
        frob_examples.append({
            "label": label, "part": list(part), "N": N, "k": k,
            "row_support_sizes": sorted(set(r.bit_count() for r in lhs)),
            "rows": lhs,
        })

    # Periodic-ring invertibility classification exactly on N=2..9.
    invert_checks = 0
    invert_table = {}
    for (a, b, c) in parts:
        row = []
        for N in range(2, 10):
            A = core.additive_ring_matrix(a, b, c, N)
            inv = core.gf2_mat_inv(A, N) is not None
            row.append(bool(inv))
            invert_checks += 1
        invert_table[str((a, b, c))] = row
    # Predicted closed-form classification checks.
    classification_failures = []
    for (a, b, c) in parts:
        for N in range(2, 10):
            A = core.additive_ring_matrix(a, b, c, N)
            inv = core.gf2_mat_inv(A, N) is not None
            if (a, b, c) in ((0, 1, 0), (0, 0, 1), (1, 0, 0)):
                pred = True
            elif (a, b, c) == (1, 1, 1):
                pred = (N % 3 != 0)
            else:
                pred = False
            if pred != inv:
                classification_failures.append({"part": [a, b, c], "N": N, "pred": pred, "actual": inv})

    # Clifford realizability of invertible additive rules.
    realizability = {}
    for label, part, N in (
        ("rule170_shift", (0, 0, 1), 8),
        ("rule204_identity", (0, 1, 0), 8),
    ):
        a, b, c = part
        F = core.additive_ring_matrix(a, b, c, N)
        m = core.clifford_map_from_classical_matrix(N, F)
        z_rows = z_action_rows_from_map(m)
        z_matches = z_rows == F
        symp = core.is_symplectic_map(m)
        lin = core.verify_clifford_map_linearity(m)
        t_rows = []
        mt = core.identity_clifford_map(N)
        for t in range(0, 5):
            bw = core.symplectic_matrix_bandwidth_on_ring(mt)
            prop = max(core.propagation_radius_of_map(mt, q) for q in range(N))
            t_rows.append({
                "t": t, "matrix_bandwidth": bw, "propagation_radius": prop,
                "max_support_size": max(core.max_image_support(mt, q) for q in range(N)),
                "bound_radius": t,
            })
            mt = core.compose_clifford_maps(m, mt)
        realizability[label] = {
            "part": list(part), "N": N, "symplectic": symp,
            "linear_homomorphism": lin, "z_action_matches_F": z_matches,
            "z_action_rows": z_rows, "time_evolution": t_rows,
        }
        if not (symp and lin and z_matches):
            failures.append({"kind": "realizable_rule", "label": label})

    # Rule-150 obstruction: Z-action is local radius 1, but X-action range grows with N.
    rule150_rows = []
    for N in (2, 4, 5, 7, 8, 10, 11, 13, 14):
        F = core.additive_ring_matrix(1, 1, 1, N)
        Finv = core.gf2_mat_inv(F, N)
        if Finv is None:
            rule150_rows.append({"N": N, "invertible": False, "divisible_by_3": N % 3 == 0})
            continue
        m = core.clifford_map_from_classical_matrix(N, F)
        x_sizes = []
        x_radii = []
        for j in range(N):
            sup = [i for i in range(N) if (Finv[i] >> j) & 1]
            x_sizes.append(len(sup))
            x_radii.append(max(core.cyclic_distance_on_ring(i, j, N) for i in sup) if sup else 0)
        z_radii = []
        for k in range(N):
            sup = [i for i in range(N) if (F[k] >> i) & 1]
            z_radii.append(max(core.cyclic_distance_on_ring(i, k, N) for i in sup) if sup else 0)
        rule150_rows.append({
            "N": N, "invertible": True, "divisible_by_3": N % 3 == 0,
            "symplectic": core.is_symplectic_map(m),
            "z_action_max_radius": max(z_radii),
            "x_action_max_radius": max(x_radii),
            "x_action_max_support_size": max(x_sizes),
        })
    realizability["rule150_obstruction"] = {
        "reason": (
            "F is local of radius 1 and invertible on rings with 3 not dividing N, "
            "but F^{-1} (hence the X-Heisenberg images) has support radius growing "
            "with N on the infinite line; the permutation unitary U_F therefore has "
            "nonlocal Heisenberg action on X and is not a finite-radius Clifford QCA."
        ),
        "rows": rule150_rows,
    }

    # Non-invertible additive parts: exact obstruction table.
    obstruction_rows = []
    for part in ((0, 0, 0), (1, 0, 1), (0, 1, 1), (1, 1, 0)):
        a, b, c = part
        for N in range(2, 10):
            A = core.additive_ring_matrix(a, b, c, N)
            rank = core.gf2_rank(A)
            obstruction_rows.append({
                "part": list(part), "N": N, "rank": rank, "nullity": N - rank,
                "invertible": rank == N,
            })
    realizability["noninvertible_parts"] = {
        "reason": (
            "The Z-subalgebra linear action is an endomorphism; a Clifford unitary "
            "on the same w qubits requires an invertible symplectic map. These parts "
            "(including Rules 90, 102, 60 linear parts) are singular on every periodic "
            "ring tested and by the (1+x) polynomial factor argument."
        ),
        "rows": obstruction_rows,
    }

    # CNOT-ladder QCA: local period-2 Z-action with local inverse.
    N = 8
    ladder = core.model_cnot_ladder_ring(N)
    lm = core.clifford_map_of_circuit_qca(ladder)
    F_ladder = z_action_rows_from_map(lm)
    Finv_ladder = core.gf2_mat_inv(F_ladder, N)
    realizability["cnot_ladder_z_action"] = {
        "N": N,
        "z_action_rows": F_ladder,
        "row_support_sizes": [r.bit_count() for r in F_ladder],
        "inverse_row_support_sizes": [r.bit_count() for r in Finv_ladder] if Finv_ladder else None,
        "max_row_radius": max(
            core.cyclic_distance_on_ring(i, j, N)
            for i, r in enumerate(F_ladder) for j in range(N) if (r >> j) & 1
        ),
    }

    support_tables = []
    for part in ((1, 0, 1), (0, 1, 1), (1, 1, 1), (0, 0, 1)):
        support_tables.append({
            "part": list(part),
            "rows": [edge_row_support_table(*part, 8, T) for T in range(0, 5)],
        })

    return {
        "linear_parts": [list(p) for p in parts],
        "rank_checks": rank_checks,
        "rank_failures": failures,
        "round9_crosscheck": r9_cross,
        "frobenius_checks": frob_checks,
        "frobenius_failures": frob_failures,
        "frobenius_examples": frob_examples,
        "periodic_invertibility_checks": invert_checks,
        "periodic_invertibility_table": invert_table,
        "periodic_invertibility_classification_failures": classification_failures,
        "clifford_realizability": realizability,
        "support_rank_tables": support_tables,
    }


# ---------------------------------------------------------------------------
# 4. Stabilizer states, graph tensors, normal forms, MPO bond dimension
# ---------------------------------------------------------------------------


def _expected_purity_cyc8(entropy_bits: int) -> core.Cyc8:
    return core.Cyc8(Fraction(1, 1 << entropy_bits))


def check_stabilizer_states() -> dict:
    failures = []
    dense_checks = 0
    dense_reports = []
    cases = []

    # GHZ via H(0) + CNOT chain.
    for N in (4, 6):
        layers = [[("H", (0,))]] + [[("CNOT", (i, i + 1))] for i in range(N - 1)]
        gens = core.stabilizer_generators_of_state_from_circuit(N, layers)
        cases.append((f"ghz_{N}", N, gens, layers))

    # Cluster ring state prepared by cluster QCA at t=1.
    for N in (4, 6):
        model = core.model_cluster_ring(N)
        gens = core.stabilizer_generators_after_qca_steps(model, 1)
        cases.append((f"cluster_ring_{N}", N, gens, model.layers))

    # Path graph state via H all + CZ path.
    for N in (4, 6):
        edges = [(i, i + 1) for i in range(N - 1)]
        gens = core.graph_state_generators(N, edges)
        layers = [[("H", (q,)) for q in range(N)], [("CZ", e) for e in edges]]
        cases.append((f"path_graph_{N}", N, gens, layers))

    # QCA-evolved state (Hadamard+CNOT ring N=6, t=1).
    model = core.model_hadamard_cnot_ring(6)
    cases.append((
        "hadamard_cnot_ring_6_t1", 6,
        core.stabilizer_generators_after_qca_steps(model, 1), model.layers,
    ))

    for label, N, gens, layers in cases:
        if not core.is_lagrangian_group(gens, N):
            failures.append({"kind": "not_lagrangian", "case": label})
            continue
        vec = core.dense_state_from_layers(N, layers, 1)
        norm2 = core.dense_state_norm2(vec)
        if norm2 != core.CYC_ONE:
            failures.append({"kind": "norm", "case": label})
        stab_ok = core.check_pauli_generators_on_dense_state(vec, gens, N)
        dense_checks += 1
        if not stab_ok:
            failures.append({"kind": "dense_stabilizer", "case": label})
        cuts = []
        for ell in range(1, N):
            A = list(range(ell))
            S = core.stabilizer_entropy_from_generators(gens, A, N)
            S_dual = core.stabilizer_entropy_dual(gens, A, N)
            rank_q = core.dense_schmidt_rank(vec, N, A)
            purity = core.dense_reduced_purity_exact(vec, N, A)
            expected_rank = 1 << S
            expected_purity = _expected_purity_cyc8(S)
            dense_checks += 3
            ok = (S == S_dual) and (rank_q == expected_rank) and (purity == expected_purity)
            if not ok:
                failures.append({
                    "kind": "dense_cut", "case": label, "cut": A,
                    "S": S, "S_dual": S_dual, "rank_q": rank_q,
                    "purity": str(purity), "expected_purity": str(expected_purity),
                })
            cuts.append({
                "A": A, "entropy_bits": S, "schmidt_rank": rank_q,
                "expected_schmidt_rank": expected_rank,
                "purity": str(purity.a),
            })
        dense_reports.append({
            "case": label, "n": N, "norm2": f"{norm2.a}", "stabilizer_eigenstate_ok": stab_ok,
            "cuts": cuts,
        })

    # Tripartite normal-form counts cross-checked against experiments.matroids.stabilizer.
    tri_cases = []
    # GHZ3, GHZ6, cluster ring6, path6, star4, triangle3, QCA hadamard_cnot6 t=1
    layers_ghz3 = [[("H", (0,))], [("CNOT", (0, 1))], [("CNOT", (1, 2))]]
    tri_cases.append(("ghz3", 3, core.stabilizer_generators_of_state_from_circuit(3, layers_ghz3), [[0], [1], [2]]))
    layers_ghz6 = [[("H", (0,))]] + [[("CNOT", (i, i + 1))] for i in range(5)]
    tri_cases.append(("ghz6", 6, core.stabilizer_generators_of_state_from_circuit(6, layers_ghz6), [[0, 1], [2, 3], [4, 5]]))
    model = core.model_cluster_ring(6)
    tri_cases.append(("cluster_ring6", 6, core.stabilizer_generators_after_qca_steps(model, 1), [[0, 1], [2, 3], [4, 5]]))
    tri_cases.append(("path6", 6, core.graph_state_generators(6, [(i, i + 1) for i in range(5)]), [[0, 1], [2, 3], [4, 5]]))
    tri_cases.append(("star4", 4, core.graph_state_generators(4, [(0, 1), (0, 2), (0, 3)]), [[0], [1], [2, 3]]))
    tri_cases.append(("triangle3", 3, core.graph_state_generators(3, [(0, 1), (1, 2), (2, 0)]), [[0], [1], [2]]))
    model = core.model_hadamard_cnot_ring(6)
    tri_cases.append(("hadamard_cnot_ring6_t1", 6, core.stabilizer_generators_after_qca_steps(model, 1), [[0, 1], [2, 3], [4, 5]]))

    tri_reports = []
    tri_checks = 0
    tri_failures = []
    matroids_available = False
    try:
        from experiments.matroids import stabilizer as mstab  # type: ignore
        matroids_available = True
    except Exception:  # noqa: BLE001
        mstab = None
    for label, N, gens, parties in tri_cases:
        ours = core.tripartite_normal_form_counts(gens, parties, N)
        tri_checks += 1
        report = {"case": label, "ours": ours}
        if mstab is not None:
            L = [v for v, _p in gens]
            theirs = mstab.tripartite_counts(L, parties, N)
            match = (
                ours["g"] == theirs.g
                and (ours["e_AB"], ours["e_AC"], ours["e_BC"]) == theirs.e_tuple
                and ours["s"] == theirs.s_tuple
            )
            report["matroids_counts"] = {
                "g": theirs.g, "e": list(theirs.e_tuple), "s": list(theirs.s_tuple),
            }
            report["match_matroids"] = match
            if not match:
                tri_failures.append({"case": label, "ours": ours})
        tri_reports.append(report)

    # Exact cluster boundary formula on cycle and path graph states.
    cluster_formula_checks = 0
    cluster_formula_failures = []
    for N in range(4, 11):
        ring_edges = [(i, (i + 1) % N) for i in range(N)]
        gens_ring = core.graph_state_generators(N, ring_edges)
        for ell in range(1, N):
            for i in range(N):
                A = [(i + j) % N for j in range(ell)]
                S = core.stabilizer_entropy_from_generators(gens_ring, A, N)
                expected = min(ell, N - ell, 2)
                cluster_formula_checks += 1
                if S != expected:
                    cluster_formula_failures.append({
                        "lattice": "cycle", "N": N, "start": i, "ell": ell,
                        "S": S, "expected": expected,
                    })
        path_edges = [(i, i + 1) for i in range(N - 1)]
        gens_path = core.graph_state_generators(N, path_edges)
        for ell in range(1, N):
            for i in range(0, N - ell + 1):
                A = list(range(i, i + ell))
                S = core.stabilizer_entropy_from_generators(gens_path, A, N)
                cuts = (1 if i > 0 else 0) + (1 if i + ell < N else 0)
                expected = min(ell, N - ell, cuts)
                cluster_formula_checks += 1
                if S != expected:
                    cluster_formula_failures.append({
                        "lattice": "path", "N": N, "start": i, "ell": ell,
                        "S": S, "expected": expected,
                    })

    # Cluster QCA circuit state equals cycle graph state for N=4,6,8,10 (rref comparison).
    qca_graph_matches = []
    for N in (4, 6, 8, 10):
        model = core.model_cluster_ring(N)
        state_gens = core.stabilizer_generators_after_qca_steps(model, 1)
        edges = [(i, (i + 1) % N) for i in range(N)]
        graph_gens = core.graph_state_generators(N, edges)
        same = core.gf2_rref([v for v, _p in state_gens]) == core.gf2_rref([v for v, _p in graph_gens])
        qca_graph_matches.append({"N": N, "rref_equals_cycle_graph": same})
        if not same:
            failures.append({"kind": "cluster_qca_graph_mismatch", "N": N})

    # MPO bond dimension = Schmidt rank for contiguous cuts (cluster ring 6).
    model = core.model_cluster_ring(6)
    gens6 = core.stabilizer_generators_after_qca_steps(model, 1)
    vec6 = core.dense_state_from_layers(6, model.layers, 1)
    mpo_rows = []
    for A in ([0], [0, 1], [0, 1, 2], [0, 1, 2, 3], [1, 2]):
        S = core.stabilizer_entropy_from_generators(gens6, A, 6)
        rank_q = core.dense_schmidt_rank(vec6, 6, A)
        mpo_rows.append({
            "A": A, "entropy_bits": S,
            "mpo_bond_dimension": 1 << S,
            "dense_flattening_rank": rank_q,
            "match": rank_q == (1 << S),
        })
        if rank_q != (1 << S):
            failures.append({"kind": "mpo_bond", "A": A})

    return {
        "dense_checks": dense_checks,
        "dense_reports": dense_reports,
        "failures": failures,
        "tripartite_checks": tri_checks,
        "tripartite_reports": tri_reports,
        "tripartite_failures": tri_failures,
        "matroids_baseline_available": matroids_available,
        "cluster_formula_checks": cluster_formula_checks,
        "cluster_formula_failures": cluster_formula_failures,
        "cluster_qca_graph_matches": qca_graph_matches,
        "mpo_bond_rows": mpo_rows,
    }


# ---------------------------------------------------------------------------
# 5. Explicit Clifford QCA examples, entanglement growth/area law, no-signaling
# ---------------------------------------------------------------------------


def check_qca_examples() -> dict:
    failures = []
    models = [
        core.model_cluster_ring(6),
        core.model_cluster_ring(8),
        core.model_cluster_ring(10),
        core.model_hadamard_cnot_ring(6),
        core.model_hadamard_cnot_ring(8),
        core.model_hadamard_cnot_ring(12),
        core.model_swap_ring(8),
        core.model_cnot_ladder_ring(8),
    ]
    reports = {}
    entropy_checks = 0
    bound_checks = 0
    bound_failures = []
    for model in models:
        N = model.n_sites
        name = f"{model.name}_N{N}"
        t_reports = []
        for t in (1, 2, 3):
            gens = core.stabilizer_generators_after_qca_steps(model, t)
            if not core.is_lagrangian_group(gens, N):
                failures.append({"kind": "qca_state_not_lagrangian", "model": name, "t": t})
                continue
            profile = []
            for ell in range(1, N):
                A0 = list(range(ell))
                S0 = core.stabilizer_entropy_from_generators(gens, A0, N)
                profile.append(S0)
                entropy_checks += 1
                # Check all translates satisfy the gate-count bound and qubit bound.
                for start in range(N):
                    A = [(start + j) % N for j in range(ell)]
                    S = core.stabilizer_entropy_from_generators(gens, A, N)
                    c_cost = crossing_cost(model, A)
                    bound = t * c_cost
                    qubit_bound = min(ell, N - ell)
                    bound_checks += 1
                    if S > bound or S > qubit_bound:
                        bound_failures.append({
                            "model": name, "t": t, "start": start, "ell": ell,
                            "S": S, "gate_bound": bound, "qubit_bound": qubit_bound,
                        })
            t_reports.append({
                "t": t, "start0_profile_by_ell": profile,
                "crossing_cost_start0": [crossing_cost(model, list(range(ell))) for ell in range(1, N)],
            })
        reports[name] = {
            "model": model.name, "n": N, "step_radius": model.step_radius,
            "layer_radii": list(model.layer_radii),
            "entropy_tables": t_reports,
        }

    # Exact cluster t=1 boundary formula on QCA state (ring even N).
    cluster_boundary_checks = 0
    cluster_boundary_failures = []
    for N in (6, 8, 10):
        model = core.model_cluster_ring(N)
        gens = core.stabilizer_generators_after_qca_steps(model, 1)
        for ell in range(1, N):
            for start in range(N):
                A = [(start + j) % N for j in range(ell)]
                S = core.stabilizer_entropy_from_generators(gens, A, N)
                exp = min(ell, N - ell, 2)
                cluster_boundary_checks += 1
                if S != exp:
                    cluster_boundary_failures.append({
                        "N": N, "start": start, "ell": ell, "S": S, "expected": exp,
                    })

    return {
        "reports": reports,
        "entropy_checks": entropy_checks,
        "bound_checks": bound_checks,
        "bound_failures": bound_failures,
        "cluster_boundary_checks": cluster_boundary_checks,
        "cluster_boundary_failures": cluster_boundary_failures,
        "failures": failures,
    }


# ---------------------------------------------------------------------------
# 6. Non-Clifford dense contrast (bounded exact + numerically labelled entropy)
# ---------------------------------------------------------------------------


def check_non_clifford_contrast() -> dict:
    failures = []
    layers_clifford = [[("H", (0,))], [("CNOT", (0, 1))]]
    layers_T = [[("H", (0,))], [("T", (0,))], [("H", (0,))], [("CNOT", (0, 1))]]
    vec_clifford = core.dense_state_from_layers(2, layers_clifford, 1)
    vec_T = core.dense_state_from_layers(2, layers_T, 1)

    norm_clifford = core.dense_state_norm2(vec_clifford)
    norm_T = core.dense_state_norm2(vec_T)
    if norm_clifford != core.CYC_ONE or norm_T != core.CYC_ONE:
        failures.append({"kind": "nonclifford_norm"})

    rank_clifford = core.dense_schmidt_rank(vec_clifford, 2, [0])
    rank_T = core.dense_schmidt_rank(vec_T, 2, [0])
    purity_clifford = core.dense_reduced_purity_exact(vec_clifford, 2, [0])
    purity_T = core.dense_reduced_purity_exact(vec_T, 2, [0])
    stabs_clifford = core.counting_pauli_stabilizers_dense(vec_clifford, 2)
    stabs_T = core.counting_pauli_stabilizers_dense(vec_T, 2)

    vals_clifford, ent_clifford, tol_clifford = core.dense_reduced_spectrum_numeric(vec_clifford, 2, [0])
    vals_T, ent_T, tol_T = core.dense_reduced_spectrum_numeric(vec_T, 2, [0])

    exact_checks = 0
    exact_checks += 2  # norms
    exact_checks += 2  # schmidt ranks
    exact_checks += 2  # purities
    # Non-stabilizer certificate: purity 3/4 is not 2^{-k}.
    purity_T_is_power_of_half = any(
        purity_T == core.Cyc8(Fraction(1, 1 << k)) for k in range(0, 8)
    )
    if rank_clifford != 2 or rank_T != 2:
        failures.append({"kind": "nonclifford_rank"})
    if purity_clifford != core.Cyc8(Fraction(1, 2)):
        failures.append({"kind": "clifford_purity"})
    if purity_T == core.Cyc8(Fraction(1, 2)):
        failures.append({"kind": "T_purity_unexpected"})
    if purity_T_is_power_of_half:
        failures.append({"kind": "T_state_looks_stabilizer"})
    # Exact eigenvalue check of T-state reduced spectrum: 1/2 +- sqrt(2)/4.
    expected_eig_a = Fraction(1, 2) + Fraction(1, 4)
    expected_eig_b = Fraction(1, 2) - Fraction(1, 4)
    eigenvalues_exact_ok = (
        vals_T[0] > vals_T[1] and abs(vals_T[0] - (0.5 + 2**0.5 / 4)) < 1e-12
        and abs(vals_T[1] - (0.5 - 2**0.5 / 4)) < 1e-12
    )
    if not eigenvalues_exact_ok:
        failures.append({"kind": "T_eigenvalue_formula", "vals": [float(x) for x in vals_T]})

    return {
        "clifford": {
            "norm2": f"{norm_clifford.a}",
            "schmidt_rank": rank_clifford,
            "purity": str(purity_clifford.a),
            "stabilizers": stabs_clifford,
            "numeric_entropy": ent_clifford,
            "numeric_tolerance": tol_clifford,
        },
        "T_circuit": {
            "norm2": f"{norm_T.a}",
            "schmidt_rank": rank_T,
            "purity": str(purity_T.a),
            "purity_is_power_of_half": purity_T_is_power_of_half,
            "stabilizers": stabs_T,
            "eigenvalues_numeric": [float(x) for x in vals_T],
            "eigenvalues_expected_exact": ["1/2+sqrt(2)/4", "1/2-sqrt(2)/4"],
            "numeric_entropy": ent_T,
            "numeric_tolerance": tol_T,
        },
        "exact_checks": exact_checks,
        "failures": failures,
    }


# ---------------------------------------------------------------------------
# Run all and manifest
# ---------------------------------------------------------------------------


def run_all() -> dict:
    pauli = check_pauli_clifford()
    locality = check_locality()
    additive = check_additive_bridge()
    stabilizer = check_stabilizer_states()
    examples = check_qca_examples()
    nonclifford = check_non_clifford_contrast()

    totals = {
        "pauli_clifford_failures": len(pauli["failures"]),
        "locality_failures": len(locality["locality_failures"]) + len(locality["no_signaling_failures"]),
        "no_signaling_failures": len(locality["no_signaling_failures"]),
        "additive_rank_failures": len(additive["rank_failures"]),
        "additive_round9_failures": len(additive["round9_crosscheck"].get("failures", []))
        if additive["round9_crosscheck"].get("available") else None,
        "frobenius_failures": len(additive["frobenius_failures"]),
        "invertibility_classification_failures": len(
            additive["periodic_invertibility_classification_failures"]
        ),
        "stabilizer_dense_failures": len(stabilizer["failures"]),
        "tripartite_failures": len(stabilizer["tripartite_failures"]),
        "cluster_formula_failures": len(stabilizer["cluster_formula_failures"]),
        "mpo_mismatches": sum(1 for r in stabilizer["mpo_bond_rows"] if not r["match"]),
        "qca_example_failures": len(examples["failures"]) + len(examples["bound_failures"])
        + len(examples["cluster_boundary_failures"]),
        "nonclifford_failures": len(nonclifford["failures"]),
        "exact_clifford_only": True,
        "numeric_evidence_label": "only dense_reduced_spectrum_numeric entries, tolerance 1e-12",
    }

    conventions = {
        "pauli_vector_space": "GF(2)^{2n}, X_q bit q, Z_q bit n+q, packed x | (z << n)",
        "pauli_phase": "operator = i^p X^x Z^z with p in Z/4; multiplication phase 2*popcount(z1&x2)",
        "hermitian_condition": "p = popcount(x&z) mod 2; canonical phase popcount(x&z) mod 4",
        "heisenberg_convention": "phi_U(sigma) = U^dagger sigma U; for U_F|x>=|F x>, Z_k -> Z^{row k of F}",
        "clifford_gate_set": ["H", "S", "Sdag", "X", "Z", "CNOT", "CZ", "SWAP"],
        "non_clifford_gate": "T = diag(1, zeta_8) in Q(zeta_8), used only in dense contrast",
        "dense_field": "Q(zeta_8) = Q(i, sqrt2), represented exactly as a + b i + c sqrt2 + d i sqrt2 over Q",
        "lattice_models": "periodic rings Z_N, N even >=4 for brickwork models; finite-ring locality checks",
        "numeric_evidence": "dense_reduced_spectrum_numeric only; tolerance 1e-12; not a certificate for exact entropy",
    }

    return {
        "lane": "round10-qm-stabilizer-clifford",
        "conventions": conventions,
        "pauli_clifford": pauli,
        "locality": locality,
        "additive_bridge": additive,
        "stabilizer_states": stabilizer,
        "qca_examples": examples,
        "non_clifford_contrast": nonclifford,
        "totals": totals,
    }


def main() -> None:
    results = run_all()
    DATA_DIR.mkdir(exist_ok=True)
    RESULTS_PATH.write_text(json.dumps(sanitize(results), indent=2, sort_keys=True) + "\n")
    source_hashes = {}
    for rel in SOURCE_PATHS:
        path = ROOT / rel
        if path.exists():
            source_hashes[rel] = sha256(path)
    manifest = {
        "lane": "round10-qm-stabilizer-clifford",
        "results_file": "data/results.json",
        "results_sha256": sha256(RESULTS_PATH),
        "source_sha256": source_hashes,
        "command": "python3 -m experiments.round10_qm_stabilizer_clifford.run_all",
        "deterministic": True,
    }
    (BASE / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    print(
        "round10_qm_stabilizer_clifford:",
        "pauli_failures", results["totals"]["pauli_clifford_failures"],
        "locality_failures", results["totals"]["locality_failures"],
        "additive_rank_failures", results["totals"]["additive_rank_failures"],
        "frobenius_failures", results["totals"]["frobenius_failures"],
        "stabilizer_dense_failures", results["totals"]["stabilizer_dense_failures"],
        "tripartite_failures", results["totals"]["tripartite_failures"],
        "cluster_formula_failures", results["totals"]["cluster_formula_failures"],
        "qca_example_failures", results["totals"]["qca_example_failures"],
        "nonclifford_failures", results["totals"]["nonclifford_failures"],
    )


if __name__ == "__main__":
    main()
