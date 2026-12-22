"""Generate exact results and manifest for the Round-10 entanglement-geometry lane.

Run from the repo root:
    python3 -m experiments.round10_qca_entanglement_geometry.run_all
"""
from __future__ import annotations

import hashlib
import json
from fractions import Fraction
from pathlib import Path

from experiments.round10_qca_entanglement_geometry import core

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]

SOURCE_FILES = [
    "experiments/round10_qca_entanglement_geometry/__init__.py",
    "experiments/round10_qca_entanglement_geometry/core.py",
    "experiments/round10_qca_entanglement_geometry/run_all.py",
    "experiments/round10_qca_entanglement_geometry/notes.md",
    "experiments/round10_qca_entanglement_geometry/claims.tsv",
    "tests/test_round10_qca_entanglement_geometry.py",
]


def _new_checks():
    return {"total": 0, "failures": []}


def _add(chk, condition, label):
    chk["total"] += 1
    if not condition:
        chk["failures"].append(label)


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _bit_count(x: int) -> int:
    return x.bit_count()


# ---------------------------------------------------------------------------
# Geometry configurations
# ---------------------------------------------------------------------------


def geometry_configs():
    out = []
    for n in range(4, 9):
        out.append({
            "geometry": "open",
            "n": n,
            "edges_layers": core.brickwork_edges_open(n),
            "cut_mask": (1 << (n // 2)) - 1,
        })
    for n in (4, 6, 8):
        out.append({
            "geometry": "ring_even",
            "n": n,
            "edges_layers": core.brickwork_edges_ring_even(n),
            "cut_mask": (1 << (n // 2)) - 1,
        })
    for name, n, rows, cols, cut_mask in (
        ("patch_2x2", 4, 2, 2, (1 << 0) | (1 << 2)),
        ("patch_2x3", 6, 2, 3, (1 << 0) | (1 << 3)),
        ("patch_2x4", 8, 2, 4, (1 << 0) | (1 << 1) | (1 << 4) | (1 << 5)),
    ):
        out.append({
            "geometry": name,
            "n": n,
            "edges_layers": core.brickwork_edges_patch(rows, cols),
            "cut_mask": cut_mask,
        })
    return out


# ---------------------------------------------------------------------------
# Section A: exact area-law lemma checks
# ---------------------------------------------------------------------------


def area_law_section():
    checks = _new_checks()
    values = [
        Fraction(3, 5), Fraction(4, 5), Fraction(1, 3), Fraction(2, 3),
        Fraction(-1, 5), Fraction(4, 5), Fraction(2, 7), Fraction(3, 7),
    ]

    def build_mps(n, bond_dims, seed):
        tensors = []
        pos = seed
        for i in range(n):
            cp, cn = bond_dims[i], bond_dims[i + 1]
            T = []
            for a in range(cp):
                row = []
                for bit in range(2):
                    col = []
                    for b in range(cn):
                        col.append(values[pos % len(values)])
                        pos += 1 + (a + b + bit + i) % 3
                    row.append(col)
                T.append(row)
            tensors.append(T)
        return core.mps_state_vector(bond_dims, tensors)

    mps_configs = [
        (4, [1, 2, 2, 2, 1], 1),
        (4, [1, 3, 3, 3, 1], 2),
        (4, [1, 2, 3, 2, 1], 3),
        (5, [1, 2, 2, 2, 2, 1], 4),
        (5, [1, 3, 2, 3, 2, 1], 5),
    ]
    mps_rows = []
    for n, bond_dims, seed in mps_configs:
        vec = build_mps(n, bond_dims, seed)
        cut_rows = []
        for k in range(1, n):
            data = core.state_entropy_data(vec, n, (1 << k) - 1)
            chi = bond_dims[k]
            _add(checks, data["rank"] <= chi,
                 f"mps rank > chi: n={n} seed={seed} cut={k} rank={data['rank']} chi={chi}")
            cut_rows.append({
                "cut": k,
                "bond_dimension_chi": chi,
                "flattening_rank": data["rank"],
                "rank_le_chi": data["rank"] <= chi,
                "flat_spectrum": data["flat_spectrum"],
                "saturated_rank": data["rank"] == chi,
            })
        mps_rows.append({
            "n": n,
            "bond_dims": bond_dims,
            "seed": seed,
            "cuts": cut_rows,
        })

    # Equality witnesses for the cut-dimension bound.
    def bell_vector(m):
        vec = [Fraction(0)] * (1 << (2 * m))
        for bits in range(1 << m):
            x = 0
            for i in range(m):
                if (bits >> i) & 1:
                    x |= (1 << (2 * i)) | (1 << (2 * i + 1))
            vec[x] = Fraction(1)
        return vec

    equality_rows = []
    for m in (1, 2, 3, 4):
        vec = bell_vector(m)
        n = 2 * m
        mask = sum(1 << (2 * i) for i in range(m))
        data = core.state_entropy_data(vec, n, mask)
        _add(checks, data["rank"] == (1 << m) and data["flat_spectrum"],
             f"bell network equality failed m={m}: {data}")
        equality_rows.append({
            "witness": "m_bell_pairs_cut_dim_2",
            "num_bonds": m,
            "n_qubits": n,
            "rank": data["rank"],
            "flat_spectrum": data["flat_spectrum"],
            "purity": data["purity"],
            "exact_entropy_bits_int": data["exact_entropy_bits_int"],
            "bond_bound_bits": m,
            "tight": data["rank"] == (1 << m) and data["flat_spectrum"],
        })
    # Qudit maximally entangled pair of local dimension chi=3 (data-level check).
    vec3 = [Fraction(0)] * 9
    for i in range(3):
        vec3[i * 3 + i] = Fraction(1)
    d3 = core.schmidt_data(vec3, 3, 3)
    _add(checks, d3["rank"] == 3 and d3["flat_spectrum"] and d3["exact_entropy_log2_arg"] == 3,
         f"chi=3 equality failed: {d3}")
    equality_rows.append({
        "witness": "single_qudit_bond_chi_3",
        "num_bonds": 1,
        "bond_dimension_chi": 3,
        "rank": d3["rank"],
        "flat_spectrum": d3["flat_spectrum"],
        "purity": d3["purity"],
        "exact_entropy_log2_arg": d3["exact_entropy_log2_arg"],
        "exact_entropy_bits_int": d3["exact_entropy_bits_int"],
        "bond_bound_bits": "log2(3)",
        "tight": True,
    })
    # GHZ witnesses across single-wire and multi-wire cuts.
    for n in (3, 4):
        gates = [("H", 0)] + [("CNOT", i, i + 1) for i in range(n - 1)]
        for mask in (1, (1 << (n - 1)) - 1):
            st = core.clifford_state_entropy(n, gates, mask)
            bound = min(_bit_count(mask), n - _bit_count(mask))
            _add(checks, st["entropy_bits"] == bound,
                 f"ghz tight failed n={n} mask={mask} got={st['entropy_bits']} bound={bound}")
            equality_rows.append({
                "witness": "ghz_stabilizer_cut",
                "n_qubits": n,
                "mask": mask,
                "rank": st["schmidt_rank"],
                "flat_spectrum": st["flat_spectrum"],
                "exact_entropy_bits_int": st["entropy_bits"],
                "bond_bound_bits": bound,
                "tight": st["entropy_bits"] == bound,
            })
    # Product state strict slack.
    prod = core.state_entanglement_q(4, [], 0b0011)
    _add(checks, prod["rank"] == 1 and prod["flat_spectrum"],
         "product state witness expected rank 1 flat")
    equality_rows.append({
        "witness": "product_state_slack",
        "n_qubits": 4,
        "mask": 3,
        "rank": prod["rank"],
        "flat_spectrum": prod["flat_spectrum"],
        "exact_entropy_bits_int": prod["exact_entropy_bits_int"],
        "bond_bound_bits": 2,
        "tight": False,
    })

    # Independent exact rational cross-checks of stabilizer state/operator entropy.
    cross_rows = []
    for n in (3, 4):
        edges = core.geometry_edges("open", n)
        gates = []
        for t in range(2):
            for a, b in edges[t % len(edges)]:
                gates.append(("CNOT", a, b))
                gates.append(("CZ", a, b))
        # State: stabilizer |+>^n = H^{all}|0>^n; rational dense starts from
        # unnormalised all-ones vector (scale invariant rank/spectrum).
        mask = (1 << (n // 2)) - 1
        stab = core.clifford_state_entropy(
            n, [("H", q) for q in range(n)] + gates, mask)
        dense_gates = []
        for g in gates:
            if g[0] == "CNOT":
                dense_gates.append(((g[1], g[2]), core.CNOT_MATRIX))
            elif g[0] == "CZ":
                dense_gates.append(((g[1], g[2]), core.CZ_MATRIX))
        vec = [Fraction(1)] * (1 << n)
        for qubits, matrix in dense_gates:
            vec = core.apply_gate_to_statevector(vec, n, qubits, matrix)
        dense = core.state_entropy_data(vec, n, mask)
        ok = (
            dense["rank"] == stab["schmidt_rank"]
            and dense["flat_spectrum"]
            and dense["exact_entropy_bits_int"] == stab["entropy_bits"]
        )
        _add(checks, ok, f"clifford/rational state cross-check failed n={n}: {stab} vs {dense}")
        cross_rows.append({
            "kind": "state",
            "n": n,
            "mask": mask,
            "stabilizer_entropy_bits": stab["entropy_bits"],
            "rational_rank": dense["rank"],
            "rational_flat": dense["flat_spectrum"],
            "rational_entropy_bits_int": dense["exact_entropy_bits_int"],
            "match": ok,
        })
        # Operator cross-check via exact rational Choi vector.
        a_qubits = tuple(q for q in range(n) if (mask >> q) & 1)
        op_stab = core.clifford_choi_operator_entropy(n, gates, a_qubits)
        op_dense = core.operator_entanglement_q(n, dense_gates, a_qubits)
        ok_op = (
            op_dense["rank"] == op_stab["operator_schmidt_rank"]
            and op_dense["flat_spectrum"]
        )
        _add(checks, ok_op, f"clifford/rational operator cross-check failed n={n}")
        cross_rows.append({
            "kind": "operator",
            "n": n,
            "a_qubits": list(a_qubits),
            "stabilizer_operator_rank": op_stab["operator_schmidt_rank"],
            "stabilizer_entropy_bits": op_stab["operator_entropy_bits"],
            "rational_operator_rank": op_dense["rank"],
            "rational_flat": op_dense["flat_spectrum"],
            "match": ok_op,
        })

    return {
        "mps_bond_checks": {
            "description": "Exact rational MPS states with declared bond dimensions; flattening rank <= bond dimension at every cut.",
            "configs": mps_rows,
        },
        "equality_witnesses": equality_rows,
        "clifford_rational_crosschecks": cross_rows,
        "checks": checks,
    }


# ---------------------------------------------------------------------------
# Section B: Round-9 boundary-transducer / additive-CA bridge
# ---------------------------------------------------------------------------


def boundary_bridge_section():
    checks = _new_checks()
    rules = core.affine_rules()
    rule_rows = [
        {"rule": r, "a": a, "b": b, "c": c, "constant": e}
        for r, (a, b, c), e in rules
    ]

    # Rank formula scan for all affine rules.
    rank_checks = _new_checks()
    for rule, (a, b, c), _ in rules:
        for w in range(1, 11):
            for T in range(0, 9):
                got = core.observability_rank_exact(a, b, c, w, T)
                exp = core.formula_rank(a, b, c, w, T)
                _add(rank_checks, got == exp,
                     f"rank formula mismatch rule={rule} w={w} T={T} got={got} exp={exp}")
    checks["total"] += rank_checks["total"]
    checks["failures"].extend(rank_checks["failures"])

    # Boundary graph state entropy equals observable rank and formula.
    graph_checks = _new_checks()
    for rule, (a, b, c), _ in rules:
        for w in (1, 2, 3, 4, 6, 8):
            for T in (0, 1, 2, 3):
                bg = core.boundary_graph_entropy(a, b, c, w, T)
                exp = core.formula_rank(a, b, c, w, T)
                ok = (
                    bg["entropy_bits"] == exp
                    and bg["map_rank"] == exp
                    and bg["entropy_equals_map_rank"]
                    and bg["flat_spectrum"]
                )
                _add(graph_checks, ok,
                     f"boundary graph entropy mismatch rule={rule} w={w} T={T}: {bg} exp={exp}")
    checks["total"] += graph_checks["total"]
    checks["failures"].extend(graph_checks["failures"])

    # Direct rational support flattening + flat-spectrum certificate (small).
    support_checks = _new_checks()
    support_flat_count = 0
    for rule, (a, b, c), _ in rules:
        for w in (1, 2, 3):
            for T in (0, 1):
                basis, n_out = core.boundary_graph_code_basis(a, b, c, w, T)
                ncols = w + n_out
                mask_in = (1 << w) - 1
                data = core.code_flattening_support_data(basis, mask_in, ncols)
                cert = core.flat_spectrum_certificate_int_rows(data["matrix"])
                lam = data["lambda"]
                ok = (
                    cert["rank"] == (1 << lam)
                    and cert["flat_spectrum"]
                    and lam == core.formula_rank(a, b, c, w, T)
                )
                _add(support_checks, ok,
                     f"support flattening check failed rule={rule} w={w} T={T}")
                support_flat_count += 1 if (cert["flat_spectrum"] and cert["rank"] == (1 << lam)) else 0
    checks["total"] += support_checks["total"]
    checks["failures"].extend(support_checks["failures"])

    # Structural cone vs exact influence / exact observable rank.
    cone_checks = _new_checks()
    strict_count = 0
    equal_count = 0
    cone_scan_rows = 0
    for rule, (a, b, c), _ in rules:
        for w in (1, 2, 3, 4, 6, 8):
            for T in (0, 1, 2, 3):
                r = core.observability_rank_exact(a, b, c, w, T)
                f = core.formula_rank(a, b, c, w, T)
                width = core.structural_cone_width(w, T)
                cols = core.exact_influence_columns(a, b, c, w, T)
                structural_sites = set(range(0, min(w, T + 1))) | set(
                    range(max(0, w - T - 1), w))
                ok = (
                    r == f
                    and r <= len(cols) <= width
                    and set(cols) <= structural_sites
                )
                _add(cone_checks, ok,
                     f"cone/influence check failed rule={rule} w={w} T={T}")
                cone_scan_rows += 1
                if r < width:
                    strict_count += 1
                else:
                    equal_count += 1
    checks["total"] += cone_checks["total"]
    checks["failures"].extend(cone_checks["failures"])

    examples = []
    for rule in (90, 102, 170, 150, 60, 204):
        (a, b, c), _ = core.affine_parts(rule)
        for w, T in ((8, 0), (8, 1), (8, 2), (8, 3), (4, 2)):
            r = core.observability_rank_exact(a, b, c, w, T)
            cols = core.exact_influence_columns(a, b, c, w, T)
            width = core.structural_cone_width(w, T)
            examples.append({
                "rule": rule,
                "a": a, "b": b, "c": c,
                "w": w,
                "T": T,
                "exact_entropy_bits": r,
                "formula_rank": core.formula_rank(a, b, c, w, T),
                "structural_cone_width": width,
                "exact_influence_columns": cols,
                "exact_influence_size": len(cols),
                "strictly_below_structural_cone": r < width,
            })

    # Scaled three-party graph-tensor check (t=1,2; N=3t; T=t; ring).
    scaled_rows = []
    scaled_checks = _new_checks()
    for rule in (90, 102, 170):
        for t in (1, 2):
            N = 3 * t
            F = core.ca_evolve_map_rows(rule, N, t, ring=True)
            basis = core.graph_code_basis(F, N)
            party_entropies = []
            for p in range(3):
                cells = list(range(p * t, (p + 1) * t))
                mask = 0
                for c in cells:
                    mask |= 1 << c
                    mask |= 1 << (N + c)
                s = core.code_connectivity(basis, mask, 2 * N)
                party_entropies.append(s)
                _add(scaled_checks, s <= 2 * t,
                     f"scaled party entropy exceeds 2t rule={rule} t={t} party={p} s={s}")
            scaled_rows.append({
                "rule": rule,
                "t": t,
                "N": N,
                "steps": t,
                "party_entropies": party_entropies,
                "party_qubit_bound": 2 * t,
                "all_maximal": all(s == 2 * t for s in party_entropies),
            })
    checks["total"] += scaled_checks["total"]
    checks["failures"].extend(scaled_checks["failures"])

    return {
        "affine_rules": rule_rows,
        "rank_formula_scan": {
            "rules": len(rules),
            "w_range": "1..10",
            "T_range": "0..8",
            "checks": rank_checks["total"],
            "failures": len(rank_checks["failures"]),
            "failure_details": rank_checks["failures"],
        },
        "boundary_graph_entropy_scan": {
            "w_values": [1, 2, 3, 4, 6, 8],
            "T_values": [0, 1, 2, 3],
            "checks": graph_checks["total"],
            "failures": len(graph_checks["failures"]),
            "failure_details": graph_checks["failures"],
            "identity": "S(initial-vs-boundary graph stabilizer state) = log2 rank of graph code = observability rank = formula_rank",
        },
        "support_flattening_checks": {
            "w_values": [1, 2, 3],
            "T_values": [0, 1],
            "checks": support_checks["total"],
            "flat_rank_equals_2_lambda": support_flat_count,
            "failures": len(support_checks["failures"]),
            "failure_details": support_checks["failures"],
        },
        "structural_vs_exact_cone": {
            "scan_rows": cone_scan_rows,
            "strictly_below_structural_cone_rows": strict_count,
            "equal_to_structural_cone_rows": equal_count,
            "failures": len(cone_checks["failures"]),
            "failure_details": cone_checks["failures"],
            "examples": examples,
        },
        "scaled_three_party_cut": scaled_rows,
        "checks": checks,
    }


# ---------------------------------------------------------------------------
# Section C: finite exact experiments N=4..8
# ---------------------------------------------------------------------------


def finite_experiments_section():
    checks = _new_checks()
    configs = geometry_configs()

    clifford_rows = []
    for cfg in configs:
        n = cfg["n"]
        mask = cfg["cut_mask"]
        a_qubits = tuple(q for q in range(n) if (mask >> q) & 1)
        wire = min(len(a_qubits), n - len(a_qubits))
        for depth in (1, 2, 3):
            gates = core.clifford_brickwork_circuit(n, cfg["edges_layers"], depth)
            se = core.clifford_state_entropy(n, gates, mask)
            oe = core.clifford_choi_operator_entropy(n, gates, a_qubits)
            occ, prod = core.spacetime_cut_rank_bound_clifford(gates, mask)
            power2 = prod > 0 and (prod & (prod - 1)) == 0
            bound_bits = prod.bit_length() - 1 if power2 else None
            ok = (
                power2
                and se["entropy_bits"] <= bound_bits
                and se["entropy_bits"] <= wire
                and oe["operator_entropy_bits"] <= bound_bits
                and oe["operator_entropy_bits"] <= 2 * wire
            )
            _add(checks, ok,
                 f"clifford bound failed {cfg['geometry']} n={n} depth={depth}")
            clifford_rows.append({
                "geometry": cfg["geometry"],
                "n": n,
                "depth": depth,
                "cut_mask": mask,
                "state_entropy_bits": se["entropy_bits"],
                "state_schmidt_rank": se["schmidt_rank"],
                "operator_entropy_bits": oe["operator_entropy_bits"],
                "operator_schmidt_rank": oe["operator_schmidt_rank"],
                "crossing_occurrences": occ,
                "cut_rank_bound": prod,
                "cut_rank_bound_bits": bound_bits,
                "wire_bound_bits": wire,
                "operator_wire_bound_bits": 2 * wire,
                "state_tight": se["entropy_bits"] == bound_bits,
                "operator_tight": oe["operator_entropy_bits"] == bound_bits,
            })

    # MPO bond dimensions for selected circuits.
    mpo_selected = [
        ("open", 4, 2),
        ("open", 6, 3),
        ("ring_even", 6, 2),
        ("patch_2x3", 6, 2),
    ]
    mpo_rows = []
    mpo_checks = _new_checks()
    for geom, n, depth in mpo_selected:
        if geom == "open":
            edges = core.brickwork_edges_open(n)
        elif geom == "ring_even":
            edges = core.brickwork_edges_ring_even(n)
        else:
            edges = core.brickwork_edges_patch(2, 3)
        gates = core.clifford_brickwork_circuit(n, edges, depth)
        state_dims = []
        for k in range(1, n):
            mask = (1 << k) - 1
            s = core.clifford_state_entropy(n, gates, mask)["entropy_bits"]
            rank = 1 << s
            _add(mpo_checks, s <= min(k, n - k),
                 f"state MPS bond exceeds wire bound {geom} n={n} cut={k}")
            state_dims.append({
                "cut": k,
                "schmidt_rank": rank,
                "entropy_bits": s,
                "wire_bound_bits": min(k, n - k),
            })
        op_dims = core.operator_prefix_bond_dimensions_clifford(n, gates)
        op_rows = []
        for row in op_dims:
            k = row["cut"]
            mask = (1 << k) - 1
            occ, prod = core.spacetime_cut_rank_bound_clifford(gates, mask)
            bound_bits = prod.bit_length() - 1
            _add(mpo_checks, row["operator_entropy_bits"] <= bound_bits
                 and row["operator_entropy_bits"] <= 2 * min(k, n - k),
                 f"operator MPO bond exceeds bound {geom} n={n} cut={k}")
            op_rows.append({
                "cut": k,
                "operator_schmidt_rank": row["operator_schmidt_rank"],
                "operator_entropy_bits": row["operator_entropy_bits"],
                "cut_rank_bound_bits": bound_bits,
                "operator_wire_bound_bits": 2 * min(k, n - k),
            })
        mpo_rows.append({
            "geometry": geom,
            "n": n,
            "depth": depth,
            "state_mps_bond_dims": state_dims,
            "operator_mpo_bond_dims": op_rows,
        })
    checks["total"] += mpo_checks["total"]
    checks["failures"].extend(mpo_checks["failures"])

    # Clifford light-cone / Heisenberg support scan.
    cone_checks = _new_checks()
    cone_rows = []
    total_paulis = 0
    saturated = 0
    strict_support = 0
    max_exact = 0
    max_struct = 0
    for cfg in configs:
        n = cfg["n"]
        edges = cfg["edges_layers"]
        for depth in (1, 2, 3):
            gates = core.clifford_brickwork_circuit(n, edges, depth)
            for q in range(n):
                struct = set(core.structural_support_from_layers(n, [q], edges, depth))
                max_struct = max(max_struct, len(struct))
                for xb, zb in ((1, 0), (0, 1), (1, 1)):
                    p = core.pauli_pack(
                        n, (1 << q) if xb else 0, (1 << q) if zb else 0)
                    evolved = core.conjugate_pauli_string(n, gates, p)
                    supp = set(core.pauli_support(evolved, n))
                    total_paulis += 1
                    max_exact = max(max_exact, len(supp))
                    ok = supp <= struct and len(supp) > 0
                    _add(cone_checks, ok,
                         f"Pauli support outside cone {cfg['geometry']} n={n} depth={depth} q={q}")
                    if supp == struct:
                        saturated += 1
                    else:
                        strict_support += 1
            cone_rows.append({
                "geometry": cfg["geometry"],
                "n": n,
                "depth": depth,
                "gates": len(gates),
            })
    checks["total"] += cone_checks["total"]
    checks["failures"].extend(cone_checks["failures"])

    # Dense rational state experiments.
    dense_state_checks = _new_checks()
    dense_state_rows = []
    for cfg in configs:
        n = cfg["n"]
        mask = cfg["cut_mask"]
        wire = min(_bit_count(mask), n - _bit_count(mask))
        for depth in (1, 2):
            gates = core.dense_brickwork_circuit(n, cfg["edges_layers"], depth)
            se = core.state_entanglement_q(n, gates, mask)
            occ, prod = core.spacetime_cut_rank_bound_q(gates, mask)
            bound_bits = prod.bit_length() - 1 if (prod & (prod - 1)) == 0 else None
            ok = (
                (prod & (prod - 1)) == 0
                and se["rank"] <= prod
                and se["rank"] <= (1 << wire)
            )
            _add(dense_state_checks, ok,
                 f"dense state bound failed {cfg['geometry']} n={n} depth={depth}")
            dense_state_rows.append({
                "geometry": cfg["geometry"],
                "n": n,
                "depth": depth,
                "cut_mask": mask,
                "schmidt_rank": se["rank"],
                "flat_spectrum": se["flat_spectrum"],
                "purity": se["purity"],
                "exact_entropy_bits_int": se["exact_entropy_bits_int"],
                "exact_entropy_log2_arg": se["exact_entropy_log2_arg"],
                "entropy_lower_renyi2_bits_num": se.get("entropy_lower_renyi2_bits_num"),
                "entropy_upper_rank_bits_num": se.get("entropy_upper_rank_bits_num"),
                "crossing_occurrences": occ,
                "cut_rank_bound": prod,
                "cut_rank_bound_bits": bound_bits,
                "wire_bound_bits": wire,
                "rank_tight_with_cut_rank_bound": se["rank"] == prod,
            })
    checks["total"] += dense_state_checks["total"]
    checks["failures"].extend(dense_state_checks["failures"])

    # Dense rational operator experiments (small exact scope).
    dense_op_checks = _new_checks()
    dense_op_rows = []
    dense_op_cases = [
        ("open", 4, 1, 0b0011),
        ("open", 4, 2, 0b0011),
        ("open", 4, 3, 0b0011),
        ("open", 4, 2, 1),
        ("open", 4, 2, 0b0111),
        ("open", 6, 1, 0b000111),
        ("open", 6, 2, 0b000111),
        ("ring_even", 4, 2, 0b0011),
        ("patch_2x2", 4, 2, (1 << 0) | (1 << 2)),
    ]
    for geom, n, depth, mask in dense_op_cases:
        if geom == "open":
            edges = core.brickwork_edges_open(n)
        elif geom == "ring_even":
            edges = core.brickwork_edges_ring_even(n)
        else:
            edges = core.brickwork_edges_patch(2, 2)
        gates = core.dense_brickwork_circuit(n, edges, depth)
        a_qubits = tuple(q for q in range(n) if (mask >> q) & 1)
        oe = core.operator_entanglement_q(n, gates, a_qubits)
        occ, prod = core.spacetime_cut_rank_bound_q(gates, mask)
        op_wire = 2 * min(len(a_qubits), n - len(a_qubits))
        ok = oe["rank"] <= prod and oe["rank"] <= (1 << op_wire)
        _add(dense_op_checks, ok,
             f"dense operator bound failed {geom} n={n} depth={depth} mask={mask}")
        dense_op_rows.append({
            "geometry": geom,
            "n": n,
            "depth": depth,
            "a_qubits": list(a_qubits),
            "operator_schmidt_rank": oe["rank"],
            "flat_spectrum": oe["flat_spectrum"],
            "purity": oe["purity"],
            "exact_entropy_bits_int": oe["exact_entropy_bits_int"],
            "exact_entropy_log2_arg": oe["exact_entropy_log2_arg"],
            "entropy_lower_renyi2_bits_num": oe.get("entropy_lower_renyi2_bits_num"),
            "entropy_upper_rank_bits_num": oe.get("entropy_upper_rank_bits_num"),
            "crossing_occurrences": occ,
            "cut_rank_bound": prod,
            "cut_rank_bound_bits": prod.bit_length() - 1,
            "operator_wire_bound_bits": op_wire,
            "rank_tight_with_cut_rank_bound": oe["rank"] == prod,
        })
    checks["total"] += dense_op_checks["total"]
    checks["failures"].extend(dense_op_checks["failures"])

    # Additive CA graph tensors on N=4..8 rings/open chains, exact GF(2).
    graph_checks = _new_checks()
    graph_rows = []
    for rule in (0, 60, 90, 102, 150, 170, 204):
        for n in range(4, 9):
            for ring in (False, True):
                F = core.ca_evolve_map_rows(rule, n, 1, ring=ring)
                k = n // 2
                mask = 0
                for i in range(k):
                    mask |= 1 << i
                    mask |= 1 << (n + i)
                ent = core.linear_map_graph_state_entropy(F, n, mask)
                wire_bound = 2 * min(k, n - k)
                _add(graph_checks, ent["entropy_bits"] <= wire_bound
                     and ent["flat_spectrum"],
                     f"graph state bound failed rule={rule} n={n} ring={ring}")
                graph_rows.append({
                    "rule": rule,
                    "n": n,
                    "ring": ring,
                    "cut_cells": k,
                    "entropy_bits": ent["entropy_bits"],
                    "schmidt_rank": ent["schmidt_rank"],
                    "flat_spectrum": ent["flat_spectrum"],
                    "cell_cut_wire_bound_bits": wire_bound,
                })
    checks["total"] += graph_checks["total"]
    checks["failures"].extend(graph_checks["failures"])

    return {
        "clifford_circuits": clifford_rows,
        "clifford_mpo_bond_dims": mpo_rows,
        "clifford_lightcone": {
            "geometry_depth_configs": cone_rows,
            "total_single_site_pauli_tests": total_paulis,
            "support_saturated_structural_cone": saturated,
            "support_strictly_inside_structural_cone": strict_support,
            "max_exact_support_size": max_exact,
            "max_structural_support_size": max_struct,
            "containment_failures": len(cone_checks["failures"]),
            "failure_details": cone_checks["failures"],
        },
        "dense_circuits_state": dense_state_rows,
        "dense_circuits_operator": dense_op_rows,
        "graph_states": graph_rows,
        "checks": checks,
    }


# ---------------------------------------------------------------------------
# Section D: operator entanglement vs causal cones
# ---------------------------------------------------------------------------


def operator_entanglement_section():
    checks = _new_checks()
    gate_table = []
    gate_cases = [
        ("CNOT", core.CNOT_MATRIX, 2, True, 1),
        ("CZ", core.CZ_MATRIX, 2, True, 1),
        ("SWAP", core.SWAP_MATRIX, 4, True, 2),
        ("DENSE2", core.DENSE2_MATRIX, 4, False, None),
    ]
    for name, matrix, exp_rank, exp_flat, exp_bits in gate_cases:
        data = core.operator_entanglement_matrix_q(matrix, 2, 2)
        ok = data["rank"] == exp_rank and data["flat_spectrum"] == exp_flat
        if exp_bits is not None:
            ok = ok and data["exact_entropy_bits_int"] == exp_bits
        _add(checks, ok, f"gate op entanglement table mismatch {name}: {data}")
        gate_table.append({
            "gate": name,
            "operator_schmidt_rank": data["rank"],
            "flat_spectrum": data["flat_spectrum"],
            "purity": data["purity"],
            "exact_entropy_bits_int": data["exact_entropy_bits_int"],
            "exact_entropy_log2_arg": data["exact_entropy_log2_arg"],
            "entropy_lower_renyi2_bits_num": data.get("entropy_lower_renyi2_bits_num"),
            "entropy_upper_rank_bits_num": data.get("entropy_upper_rank_bits_num"),
        })

    # Single Pauli string operator entanglement is zero (rank 1) on n=4.
    pauli_checks = _new_checks()
    n4 = 4
    mask4 = 0b0011
    a4 = (0, 1)
    pauli_strings_tested = 0
    for site_choices in range(4 ** n4):
        # Enumerate all Pauli strings with support <= 2 sites.
        tmp = site_choices
        x = 0
        z = 0
        support = 0
        for q in range(n4):
            digit = tmp % 4
            tmp //= 4
            if digit:
                support += 1
                if digit in (1, 3):
                    x |= 1 << q
                if digit in (2, 3):
                    z |= 1 << q
        if support > 2:
            continue
        p = core.pauli_pack(n4, x, z)
        data = core.pauli_string_operator_entanglement(p, n4, a4)
        _add(pauli_checks, data["rank"] == 1 and data["flat_spectrum"],
             f"Pauli operator rank !=1 p={p}")
        pauli_strings_tested += 1

    # Heisenberg evolution of Pauli strings through Clifford circuits.
    evolved_tested = 0
    linearity_checks = 0
    symplectic_checks = 0
    for geom, n, depth in (("open", 4, 2), ("open", 6, 2), ("ring_even", 6, 2)):
        if geom == "open":
            edges = core.brickwork_edges_open(n)
        else:
            edges = core.brickwork_edges_ring_even(n)
        gates = core.clifford_brickwork_circuit(n, edges, depth)
        a_qubits = tuple(range(n // 2))
        # Single-site and pair Pauli basis strings.
        tests = []
        for q in range(n):
            for xb, zb in ((1, 0), (0, 1), (1, 1)):
                tests.append(core.pauli_pack(
                    n, (1 << q) if xb else 0, (1 << q) if zb else 0))
        for q1 in range(n):
            for q2 in range(q1 + 1, n):
                tests.append(core.pauli_pack(n, (1 << q1) | (1 << q2), 0))
                tests.append(core.pauli_pack(n, 0, (1 << q1) | (1 << q2)))
        for p in tests:
            evolved = core.conjugate_pauli_string(n, gates, p)
            data = core.pauli_string_operator_entanglement(evolved, n, a_qubits)
            _add(pauli_checks, data["rank"] == 1 and data["flat_spectrum"],
                 f"evolved Pauli rank !=1 {geom} n={n} p={p}")
            evolved_tested += 1
        # Linearity and symplectic preservation on single-qubit Pauli basis.
        basis_paulis = []
        for q in range(n):
            basis_paulis.append(core.pauli_pack(n, 1 << q, 0))
            basis_paulis.append(core.pauli_pack(n, 0, 1 << q))
        images = [core.conjugate_pauli_string(n, gates, p) for p in basis_paulis]
        for i in range(len(basis_paulis)):
            for j in range(i + 1, len(basis_paulis)):
                lhs = core.conjugate_pauli_string(
                    n, gates, basis_paulis[i] ^ basis_paulis[j])
                rhs = images[i] ^ images[j]
                _add(pauli_checks, lhs == rhs,
                     f"Clifford conjugation not GF(2)-linear {geom} n={n}")
                linearity_checks += 1
                lhs_s = core.symplectic_inner(images[i], images[j], n)
                rhs_s = core.symplectic_inner(basis_paulis[i], basis_paulis[j], n)
                _add(pauli_checks, lhs_s == rhs_s,
                     f"Clifford conjugation not symplectic {geom} n={n}")
                symplectic_checks += 1
        # Stabilizer generator images remain an isotropic Lagrangian space.
        L = core.clifford_state_stabilizer(n, gates)
        _add(pauli_checks, len(L) == n,
             f"stabilizer images not full rank {geom} n={n}")
        for i in range(len(L)):
            for j in range(i + 1, len(L)):
                _add(pauli_checks, core.symplectic_inner(L[i], L[j], n) == 0,
                     f"stabilizer images not isotropic {geom} n={n}")
    checks["total"] += pauli_checks["total"]
    checks["failures"].extend(pauli_checks["failures"])

    # Growth table: Clifford vs dense on open n=4 balanced cut.
    growth_rows = []
    n = 4
    mask = 0b0011
    edges = core.brickwork_edges_open(n)
    for depth in (1, 2, 3):
        cg = core.clifford_brickwork_circuit(n, edges, depth)
        se = core.clifford_state_entropy(n, cg, mask)
        oe = core.clifford_choi_operator_entropy(n, cg, (0, 1))
        occ, prod = core.spacetime_cut_rank_bound_clifford(cg, mask)
        growth_rows.append({
            "depth": depth,
            "clifford_state_entropy_bits": se["entropy_bits"],
            "clifford_operator_entropy_bits": oe["operator_entropy_bits"],
            "crossing_occurrences": occ,
            "cut_rank_bound_bits": prod.bit_length() - 1,
        })
    dense_growth = []
    for depth in (1, 2, 3):
        dg = core.dense_brickwork_circuit(n, edges, depth)
        se = core.state_entanglement_q(n, dg, mask)
        oe = core.operator_entanglement_q(n, dg, (0, 1))
        occ, prod = core.spacetime_cut_rank_bound_q(dg, mask)
        dense_growth.append({
            "depth": depth,
            "dense_state_schmidt_rank": se["rank"],
            "dense_state_flat": se["flat_spectrum"],
            "dense_state_entropy_bits_int": se["exact_entropy_bits_int"],
            "dense_operator_schmidt_rank": oe["rank"],
            "dense_operator_flat": oe["flat_spectrum"],
            "dense_operator_entropy_bits_int": oe["exact_entropy_bits_int"],
            "crossing_occurrences": occ,
            "cut_rank_bound_bits": prod.bit_length() - 1,
        })

    return {
        "two_qubit_gate_table": gate_table,
        "pauli_string_checks": {
            "pauli_strings_rank_one_tested": pauli_strings_tested,
            "evolved_paulis_rank_one_tested": evolved_tested,
            "linearity_checks": linearity_checks,
            "symplectic_checks": symplectic_checks,
            "failures": len(pauli_checks["failures"]),
            "failure_details": pauli_checks["failures"],
        },
        "clifford_vs_dense_growth_open_n4": {
            "clifford": growth_rows,
            "dense_rational": dense_growth,
        },
        "checks": checks,
    }


# ---------------------------------------------------------------------------
# Section E: counterexamples and tightness/slack witnesses
# ---------------------------------------------------------------------------


def counterexamples_section():
    checks = _new_checks()
    n = 4
    mask = 0b0011
    chain_edges = [(i, i + 1) for i in range(n - 1)]
    crossing_nn = [
        e for e in chain_edges
        if ((mask >> e[0]) & 1) != ((mask >> e[1]) & 1)
    ]
    naive_nn_bound_bits = len(crossing_nn)  # one qubit wire per NN cut edge
    _add(checks, naive_nn_bound_bits == 1,
         "expected one nearest-neighbour cut edge on open n=4")

    # 1) Nonlocal gate witness: exact Clifford and exact rational versions.
    clifford_gates = [
        ("H", 0), ("H", 1), ("CNOT", 0, 2), ("CNOT", 1, 3)
    ]
    clifford_state = core.clifford_state_entropy(n, clifford_gates, mask)
    _add(checks, clifford_state["entropy_bits"] > naive_nn_bound_bits,
         "Clifford nonlocal witness did not violate NN bound")
    rational_gates = [
        ((0,), core.R1_MATRIX), ((1,), core.R1_MATRIX),
        ((0, 2), core.CNOT_MATRIX), ((1, 3), core.CNOT_MATRIX),
    ]
    rational_state = core.state_entanglement_q(n, rational_gates, mask)
    purity = Fraction(rational_state["purity"])
    _add(checks, rational_state["rank"] == 4 and purity < Fraction(1, 2),
         "rational nonlocal witness did not certify S>1 via purity")
    _add(checks, rational_state["rank"] > (1 << naive_nn_bound_bits),
         "rational nonlocal witness rank does not exceed naive rank bound")

    # 2) Single 4-qubit gate counterexample to naive gate-count / node-cut.
    composite_gates = [((0, 2), core.CNOT_MATRIX), ((1, 3), core.CNOT_MATRIX)]
    U4 = core.unitary_matrix_from_gates_q(n, composite_gates)
    op_data = core.operator_entanglement_matrix_q(U4, 4, 4)
    naive_gate_cut_capacity_bits = 1  # one gate node * log2(local d=2)
    corrected_bond_rank = op_data["rank"]
    _add(checks,
         op_data["rank"] == 4 and op_data["flat_spectrum"]
         and op_data["exact_entropy_bits_int"] == 2,
         "composite 4-qubit gate operator data unexpected")
    _add(checks, op_data["exact_entropy_bits_int"] > naive_gate_cut_capacity_bits,
         "composite gate did not violate naive gate-count bound")

    # 3) Equality / tightness and positive-control witnesses.
    positive_rows = []
    # Tight nearest-neighbour localized CNOT (with rational X? state prep).
    # Use Clifford Bell pair on (0,1) and a product state on (2,3): cut 2|2
    # does not cross the Bell pair; instead use open n=4 depth2 CZ brickwork.
    edges = core.brickwork_edges_open(n)
    cg = core.clifford_brickwork_circuit(n, edges, 2)
    se = core.clifford_state_entropy(n, cg, mask)
    oe = core.clifford_choi_operator_entropy(n, cg, (0, 1))
    occ, prod = core.spacetime_cut_rank_bound_clifford(cg, mask)
    positive_rows.append({
        "witness": "nearest_neighbour_brickwork_open_n4_depth2",
        "geometry": "open",
        "n": n,
        "depth": 2,
        "cut_mask": mask,
        "state_entropy_bits": se["entropy_bits"],
        "operator_entropy_bits": oe["operator_entropy_bits"],
        "crossing_occurrences": occ,
        "cut_rank_bound_bits": prod.bit_length() - 1,
        "state_tight": se["entropy_bits"] == prod.bit_length() - 1,
        "operator_tight": oe["operator_entropy_bits"] == prod.bit_length() - 1,
    })
    _add(checks,
         se["entropy_bits"] <= prod.bit_length() - 1
         and oe["operator_entropy_bits"] <= prod.bit_length() - 1,
         "nearest-neighbour positive control violated bound")

    # Additive-CA structural vs exact: rule 90 tight vs rule 170 slack.
    rule_tightness = []
    for rule, w, T in ((90, 8, 1), (170, 8, 1), (90, 8, 2), (170, 8, 2)):
        (a, b, c), _ = core.affine_parts(rule)
        r = core.observability_rank_exact(a, b, c, w, T)
        width = core.structural_cone_width(w, T)
        _add(checks, r <= width, f"exact rank exceeds structural width rule={rule}")
        rule_tightness.append({
            "rule": rule, "w": w, "T": T,
            "exact_entropy_bits": r,
            "structural_cone_width": width,
            "tight": r == width,
        })

    return {
        "nonlocal_gate_counterexample": {
            "geometry": "open_chain_n4",
            "n": n,
            "cut_mask": mask,
            "nearest_neighbour_chain_edges": chain_edges,
            "nearest_neighbour_crossing_edges": crossing_nn,
            "naive_nn_bound_bits": naive_nn_bound_bits,
            "clifford_witness": {
                "gates": ["H_0", "H_1", "CNOT_0_to_2", "CNOT_1_to_3"],
                "state_entropy_bits": clifford_state["entropy_bits"],
                "schmidt_rank": clifford_state["schmidt_rank"],
                "flat_spectrum": clifford_state["flat_spectrum"],
                "strictly_exceeds_naive_bound": clifford_state["entropy_bits"] > naive_nn_bound_bits,
            },
            "rational_witness": {
                "gates": ["R1_0", "R1_1", "CNOT_0_to_2", "CNOT_1_to_3"],
                "schmidt_rank": rational_state["rank"],
                "flat_spectrum": rational_state["flat_spectrum"],
                "purity": rational_state["purity"],
                "purity_lt_1_over_2": purity < Fraction(1, 2),
                "entropy_lower_renyi2_bits_num": rational_state.get("entropy_lower_renyi2_bits_num"),
                "strictly_exceeds_naive_bound": rational_state["rank"] > (1 << naive_nn_bound_bits),
            },
        },
        "single_multiqubit_gate_counterexample": {
            "n": 4,
            "cut": "A={0,1}|B={2,3}",
            "declared_single_gate": "G = CNOT(0->2) tensor CNOT(1->3), arity 4",
            "operator_schmidt_rank": op_data["rank"],
            "operator_flat_spectrum": op_data["flat_spectrum"],
            "operator_entropy_bits": op_data["exact_entropy_bits_int"],
            "naive_gate_count_capacity_bits": naive_gate_cut_capacity_bits,
            "corrected_cut_bond_rank": corrected_bond_rank,
            "corrected_bound_bits": op_data["exact_entropy_bits_int"],
            "tight_for_corrected_bound": True,
            "strictly_exceeds_naive_gate_count_bound": op_data["exact_entropy_bits_int"] > naive_gate_cut_capacity_bits,
        },
        "positive_and_tightness_witnesses": {
            "nearest_neighbour_circuit": positive_rows,
            "additive_rule_tightness": rule_tightness,
        },
        "checks": checks,
    }


# ---------------------------------------------------------------------------
# Aggregate and manifest
# ---------------------------------------------------------------------------


def run_all():
    sections = {
        "area_law": area_law_section(),
        "boundary_bridge": boundary_bridge_section(),
        "finite_experiments": finite_experiments_section(),
        "operator_entanglement": operator_entanglement_section(),
        "counterexamples": counterexamples_section(),
    }
    totals = _new_checks()
    for name, sec in sections.items():
        chk = sec.pop("checks")
        totals["total"] += chk["total"]
        totals["failures"].extend([f"{name}: {x}" for x in chk["failures"]])

    return {
        "lane": "round10_qca_entanglement_geometry",
        "scope": {
            "arithmetic": "exact Q for dense amplitudes (Fraction + gcd-normalised integer elimination), exact GF(2) for linear/stabilizer subspaces; exact integer certificates for flat spectra; numeric purity-entropy bounds only as rounded supporting values",
            "n_qubits": [4, 5, 6, 7, 8],
            "geometries": [
                "open_chain",
                "even_ring",
                "patch_2x2",
                "patch_2x3",
                "patch_2x4",
            ],
            "clifford_gate_set": ["H", "CZ", "CNOT", "SWAP", "S", "X", "Z"],
            "dense_rational_gate_set": ["R1(3/5,4/5)", "R2(5/13,12/13)", "DENSE2", "CNOT", "CZ", "SWAP", "X"],
            "depth_scan": [1, 2, 3],
            "bounded_claims": "all finite scans are bounded and exact; no continuum or asymptotic claim is made",
        },
        "sections": sections,
        "totals": {
            "checks": totals["total"],
            "failures": len(totals["failures"]),
            "failure_details": totals["failures"],
        },
    }


def main():
    results = run_all()
    data_dir = BASE / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    results_path = data_dir / "results.json"
    text = json.dumps(results, indent=2, sort_keys=True) + "\n"
    results_path.write_text(text, encoding="utf-8")

    source_hashes = {}
    for rel in SOURCE_FILES:
        p = ROOT / rel
        if not p.exists():
            raise FileNotFoundError(f"required source file missing: {rel}")
        source_hashes[rel] = _sha256_file(p)

    manifest = {
        "lane": "round10_qca_entanglement_geometry",
        "owner": "round10-qca-entanglement-geometry",
        "round": 10,
        "command": "python3 -m experiments.round10_qca_entanglement_geometry.run_all",
        "test_command": "python3 -m pytest -q tests/test_round10_qca_entanglement_geometry.py",
        "results_file": "data/results.json",
        "results_sha256": _sha256_file(results_path),
        "results_bytes": len(text.encode("utf-8")),
        "source_sha256": source_hashes,
        "parameters": results["scope"],
    }
    (BASE / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(
        "round10_qca_entanglement_geometry",
        "checks=", results["totals"]["checks"],
        "failures=", results["totals"]["failures"],
        "results_sha256=", manifest["results_sha256"],
    )


if __name__ == "__main__":
    main()
