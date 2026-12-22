"""Tests for the Round-10 QCA entanglement-geometry lane."""
from __future__ import annotations

import csv
import hashlib
import json
from fractions import Fraction
from pathlib import Path

from experiments.round10_qca_entanglement_geometry import core

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "experiments/round10_qca_entanglement_geometry"
CLAIMS_HEADER = [
    "id", "claim", "status", "evidence", "source", "assumptions",
    "strongest_objection", "owner", "round",
]
SOURCE_FILES = [
    "experiments/round10_qca_entanglement_geometry/__init__.py",
    "experiments/round10_qca_entanglement_geometry/core.py",
    "experiments/round10_qca_entanglement_geometry/run_all.py",
    "experiments/round10_qca_entanglement_geometry/notes.md",
    "experiments/round10_qca_entanglement_geometry/claims.tsv",
    "tests/test_round10_qca_entanglement_geometry.py",
]


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _results() -> dict:
    return json.loads((BASE / "data/results.json").read_text(encoding="utf-8"))


def _manifest() -> dict:
    return json.loads((BASE / "manifest.json").read_text(encoding="utf-8"))


def test_manifest_hashes_and_source_files():
    manifest = _manifest()
    results_path = BASE / "data/results.json"
    assert manifest["lane"] == "round10_qca_entanglement_geometry"
    assert manifest["owner"] == "round10-qca-entanglement-geometry"
    assert manifest["round"] == 10
    assert manifest["results_file"] == "data/results.json"
    assert manifest["results_sha256"] == _sha256(results_path)
    assert manifest["results_bytes"] == len(results_path.read_bytes())
    assert manifest["command"] == (
        "python3 -m experiments.round10_qca_entanglement_geometry.run_all"
    )
    assert set(manifest["source_sha256"].keys()) == set(SOURCE_FILES)
    for rel, want in manifest["source_sha256"].items():
        assert _sha256(ROOT / rel) == want, rel
    assert manifest["parameters"]["n_qubits"] == [4, 5, 6, 7, 8]


def test_claims_tsv_schema_and_ownership():
    rows = list(
        csv.reader(
            (BASE / "claims.tsv").open(encoding="utf-8", newline=""),
            delimiter="\t",
        )
    )
    assert rows[0] == CLAIMS_HEADER
    assert len(rows) == 10
    ids = set()
    allowed_status = {
        "proved", "independently reproduced", "numerically supported",
        "conjectural", "refuted",
    }
    for row in rows[1:]:
        assert len(row) == 9
        cid, _claim, status, evidence, source, assumptions, objection, owner, rnd = row
        assert cid not in ids
        ids.add(cid)
        assert not cid.startswith("round10-")
        assert not cid.startswith("R10-")
        assert status in allowed_status
        assert evidence and source and assumptions and objection
        assert owner == "round10-qca-entanglement-geometry"
        assert rnd == "10"


def test_area_law_and_equality_witnesses():
    # m Bell pairs across a cut, chi=2, exact rank 2^m and flat entropy m.
    for m in (1, 2, 3):
        vec = [Fraction(0)] * (1 << (2 * m))
        for bits in range(1 << m):
            x = 0
            for i in range(m):
                if (bits >> i) & 1:
                    x |= (1 << (2 * i)) | (1 << (2 * i + 1))
            vec[x] = Fraction(1)
        mask = sum(1 << (2 * i) for i in range(m))
        data = core.state_entropy_data(vec, 2 * m, mask)
        assert data["rank"] == (1 << m)
        assert data["flat_spectrum"] is True
        assert data["exact_entropy_bits_int"] == m
        assert Fraction(data["purity"]) == Fraction(1, 1 << m)
    # Qudit chi=3 equality.
    vec3 = [Fraction(0)] * 9
    for i in range(3):
        vec3[i * 3 + i] = Fraction(1)
    d3 = core.schmidt_data(vec3, 3, 3)
    assert d3["rank"] == 3 and d3["flat_spectrum"] is True
    assert d3["exact_entropy_log2_arg"] == 3
    assert d3["exact_entropy_bits_int"] is None
    assert Fraction(d3["purity"]) == Fraction(1, 3)
    # Product state slack.
    prod = core.state_entanglement_q(4, [], 0b0011)
    assert prod["rank"] == 1 and prod["flat_spectrum"] is True
    assert prod["exact_entropy_bits_int"] == 0
    # GHZ stabilizer tightness.
    gates = [("H", 0), ("CNOT", 0, 1), ("CNOT", 1, 2)]
    ghz = core.clifford_state_entropy(3, gates, 1)
    assert ghz["entropy_bits"] == 1 and ghz["schmidt_rank"] == 2
    ghz2 = core.clifford_state_entropy(3, gates, 0b011)
    assert ghz2["entropy_bits"] == 1
    # Rational MPS bond bound on a small declared instance.
    n = 4
    bond_dims = [1, 2, 2, 2, 1]
    vals = [Fraction(3, 5), Fraction(4, 5), Fraction(1, 3), Fraction(2, 3)]
    tensors = []
    pos = 0
    for i in range(n):
        T = []
        for _a in range(bond_dims[i]):
            row = []
            for _bit in range(2):
                col = []
                for _b in range(bond_dims[i + 1]):
                    col.append(vals[pos % len(vals)])
                    pos += 1
                row.append(col)
            T.append(row)
        tensors.append(T)
    vec = core.mps_state_vector(bond_dims, tensors)
    for k in range(1, n):
        data = core.state_entropy_data(vec, n, (1 << k) - 1)
        assert data["rank"] <= bond_dims[k]
    sec = _results()["sections"]["area_law"]
    assert len(sec["equality_witnesses"]) == 10
    for cfg in sec["mps_bond_checks"]["configs"]:
        for cut in cfg["cuts"]:
            assert cut["rank_le_chi"] is True
    assert all(x["match"] for x in sec["clifford_rational_crosschecks"])


def test_boundary_bridge():
    rules = core.affine_rules()
    assert len(rules) == 16
    expected_parts = {
        90: (1, 0, 1), 102: (0, 1, 1), 170: (0, 0, 1),
        150: (1, 1, 1), 60: (1, 1, 0), 204: (0, 1, 0),
    }
    for rule, abc in expected_parts.items():
        got, _e = core.affine_parts(rule)
        assert got == abc
    # Exact rank formula on a bounded exhaustive slice.
    for rule, (a, b, c), _e in rules:
        for w in range(1, 7):
            for T in range(0, 5):
                assert core.observability_rank_exact(a, b, c, w, T) == core.formula_rank(a, b, c, w, T)
    # Boundary graph entropy identity.
    for rule, (a, b, c), _e in rules:
        for w in (1, 2, 3, 6, 8):
            for T in (0, 1, 2):
                bg = core.boundary_graph_entropy(a, b, c, w, T)
                assert bg["entropy_bits"] == core.formula_rank(a, b, c, w, T)
                assert bg["map_rank"] == bg["entropy_bits"]
                assert bg["flat_spectrum"] is True
                assert bg["entropy_equals_map_rank"] is True
    sec = _results()["sections"]["boundary_bridge"]
    assert sec["rank_formula_scan"]["checks"] == 1440
    assert sec["rank_formula_scan"]["failures"] == 0
    assert sec["boundary_graph_entropy_scan"]["checks"] == 384
    assert sec["boundary_graph_entropy_scan"]["failures"] == 0
    assert sec["support_flattening_checks"]["checks"] == 96
    assert sec["support_flattening_checks"]["failures"] == 0
    scaled = sec["scaled_three_party_cut"]
    assert len(scaled) == 6
    for row in scaled:
        assert row["all_maximal"] is True
        assert row["party_entropies"] == [row["party_qubit_bound"]] * 3


def test_structural_vs_exact_cone():
    assert core.affine_parts(90)[0] == (1, 0, 1)
    r90 = core.observability_rank_exact(1, 0, 1, 8, 1)
    assert r90 == 4 == core.structural_cone_width(8, 1)
    assert core.exact_influence_columns(1, 0, 1, 8, 1) == [0, 1, 6, 7]
    r170 = core.observability_rank_exact(0, 0, 1, 8, 1)
    assert r170 == 3 < core.structural_cone_width(8, 1)
    assert core.exact_influence_columns(0, 0, 1, 8, 1) == [0, 1, 7]
    r204 = core.observability_rank_exact(0, 1, 0, 8, 1)
    assert r204 == 2
    assert core.exact_influence_columns(0, 1, 0, 8, 1) == [0, 7]
    sec = _results()["sections"]["boundary_bridge"]["structural_vs_exact_cone"]
    assert sec["scan_rows"] == 384
    assert sec["strictly_below_structural_cone_rows"] == 104
    assert sec["equal_to_structural_cone_rows"] == 280
    assert sec["failures"] == 0
    examples = {(e["rule"], e["w"], e["T"]): e for e in sec["examples"]}
    assert examples[(90, 8, 1)]["strictly_below_structural_cone"] is False
    assert examples[(170, 8, 1)]["strictly_below_structural_cone"] is True
    assert examples[(90, 8, 2)]["exact_entropy_bits"] == 6
    assert examples[(170, 8, 2)]["exact_entropy_bits"] == 4


def test_clifford_circuit_bounds_and_mpo():
    n = 4
    edges = core.brickwork_edges_open(n)
    gates = core.clifford_brickwork_circuit(n, edges, 2)
    se = core.clifford_state_entropy(n, gates, 0b0011)
    oe = core.clifford_choi_operator_entropy(n, gates, (0, 1))
    assert se["entropy_bits"] == 1 and se["schmidt_rank"] == 2
    assert oe["operator_entropy_bits"] == 1 and oe["operator_schmidt_rank"] == 2
    occ, prod = core.spacetime_cut_rank_bound_clifford(gates, 0b0011)
    assert occ == 1 and prod == 2
    # Ring n=6 depth2 exact values.
    edges6 = core.brickwork_edges_ring_even(6)
    gates6 = core.clifford_brickwork_circuit(6, edges6, 2)
    assert core.clifford_state_entropy(6, gates6, 0b000111)["entropy_bits"] == 2
    assert core.clifford_choi_operator_entropy(6, gates6, (0, 1, 2))["operator_entropy_bits"] == 2
    # Patch 2x2 exact value.
    p_edges = core.brickwork_edges_patch(2, 2)
    p_gates = core.clifford_brickwork_circuit(4, p_edges, 1)
    p_mask = (1 << 0) | (1 << 2)
    assert core.clifford_state_entropy(4, p_gates, p_mask)["entropy_bits"] == 2
    sec = _results()["sections"]["finite_experiments"]
    cc = sec["clifford_circuits"]
    assert len(cc) == 33
    for row in cc:
        assert row["state_entropy_bits"] <= row["cut_rank_bound_bits"]
        assert row["state_entropy_bits"] <= row["wire_bound_bits"]
        assert row["operator_entropy_bits"] <= row["cut_rank_bound_bits"]
        assert row["operator_entropy_bits"] <= row["operator_wire_bound_bits"]
    assert all(row["state_tight"] for row in cc)
    assert all(row["operator_tight"] for row in cc)
    mpo = sec["clifford_mpo_bond_dims"]
    assert len(mpo) == 4
    for row in mpo:
        for cut in row["state_mps_bond_dims"]:
            assert cut["entropy_bits"] <= cut["wire_bound_bits"]
        for cut in row["operator_mpo_bond_dims"]:
            assert cut["operator_entropy_bits"] <= cut["cut_rank_bound_bits"]
            assert cut["operator_entropy_bits"] <= cut["operator_wire_bound_bits"]


def test_dense_circuit_bounds():
    edges = core.brickwork_edges_open(4)
    gates = core.dense_brickwork_circuit(4, edges, 2)
    se = core.state_entanglement_q(4, gates, 0b0011)
    assert se["rank"] == 4 and se["flat_spectrum"] is False
    occ, prod = core.spacetime_cut_rank_bound_q(gates, 0b0011)
    assert occ == 1 and prod == 4 and se["rank"] <= prod
    oe = core.operator_entanglement_q(4, gates, (0, 1))
    assert oe["rank"] == 4 and oe["flat_spectrum"] is False
    # Open n=6 depth1 state rank 2 is slack against gate-op-rank bound 4.
    edges6 = core.brickwork_edges_open(6)
    g6 = core.dense_brickwork_circuit(6, edges6, 1)
    s6 = core.state_entanglement_q(6, g6, 0b000111)
    occ6, prod6 = core.spacetime_cut_rank_bound_q(g6, 0b000111)
    assert s6["rank"] == 2 and prod6 == 4 and occ6 == 1
    # Ring n=4 depth2 exact operator rank 16 tight.
    r_edges = core.brickwork_edges_ring_even(4)
    rg = core.dense_brickwork_circuit(4, r_edges, 2)
    roe = core.operator_entanglement_q(4, rg, (0, 1))
    occ_r, prod_r = core.spacetime_cut_rank_bound_q(rg, 0b0011)
    assert roe["rank"] == 16 and prod_r == 16 and occ_r == 2
    sec = _results()["sections"]["finite_experiments"]
    ds = sec["dense_circuits_state"]
    do = sec["dense_circuits_operator"]
    assert len(ds) == 22 and len(do) == 9
    assert sum(1 for x in ds if x["rank_tight_with_cut_rank_bound"]) == 11
    assert sum(1 for x in do if x["rank_tight_with_cut_rank_bound"]) == 9
    for row in ds:
        assert row["schmidt_rank"] <= row["cut_rank_bound"]
        assert row["schmidt_rank"] <= (1 << row["wire_bound_bits"])
        if row["flat_spectrum"]:
            assert row["exact_entropy_bits_int"] is not None
    for row in do:
        assert row["operator_schmidt_rank"] <= row["cut_rank_bound"]
        assert row["operator_schmidt_rank"] <= (1 << row["operator_wire_bound_bits"])
    # Exact purity witness for open n=4 depth2 dense state is rational.
    assert "/" in ds[1]["purity"]


def test_operator_entanglement_gates_and_paulis():
    table = {row["gate"]: row for row in _results()["sections"]["operator_entanglement"]["two_qubit_gate_table"]}
    assert table["CNOT"]["operator_schmidt_rank"] == 2
    assert table["CNOT"]["flat_spectrum"] is True
    assert table["CNOT"]["exact_entropy_bits_int"] == 1
    assert table["CZ"]["operator_schmidt_rank"] == 2
    assert table["SWAP"]["operator_schmidt_rank"] == 4
    assert table["SWAP"]["exact_entropy_bits_int"] == 2
    assert table["DENSE2"]["operator_schmidt_rank"] == 4
    assert table["DENSE2"]["flat_spectrum"] is False
    assert table["DENSE2"]["purity"] == "2915932952323458161/9100814500969140625"
    assert table["DENSE2"]["entropy_lower_renyi2_bits_num"] == "1.642038"
    assert table["DENSE2"]["entropy_upper_rank_bits_num"] == "2.000000"
    # A single Pauli string has operator rank 1.
    p = core.pauli_pack(4, 1 << 0, 0)
    d = core.pauli_string_operator_entanglement(p, 4, (0, 1))
    assert d["rank"] == 1 and d["flat_spectrum"] is True
    assert d["exact_entropy_bits_int"] == 0
    # Non-Clifford dense 2-qubit gate reshuffle rank.
    d2 = core.operator_entanglement_matrix_q(core.DENSE2_MATRIX, 2, 2)
    assert d2["rank"] == 4 and d2["flat_spectrum"] is False
    # Evolved Pauli string remains a single Pauli string.
    edges = core.brickwork_edges_open(4)
    gates = core.clifford_brickwork_circuit(4, edges, 2)
    evolved = core.conjugate_pauli_string(4, gates, p)
    de = core.pauli_string_operator_entanglement(evolved, 4, (0, 1))
    assert de["rank"] == 1 and de["flat_spectrum"] is True
    # Linear conjugation and symplectic preservation on a small pair.
    p2 = core.pauli_pack(4, 0, 1 << 1)
    a = core.conjugate_pauli_string(4, gates, p)
    b = core.conjugate_pauli_string(4, gates, p2)
    ab = core.conjugate_pauli_string(4, gates, p ^ p2)
    assert ab == (a ^ b)
    assert core.symplectic_inner(a, b, 4) == core.symplectic_inner(p, p2, 4)
    pc = _results()["sections"]["operator_entanglement"]["pauli_string_checks"]
    assert pc["pauli_strings_rank_one_tested"] == 67
    assert pc["evolved_paulis_rank_one_tested"] == 120
    assert pc["linearity_checks"] == 160
    assert pc["symplectic_checks"] == 160
    assert pc["failures"] == 0


def test_counterexamples_and_tightness():
    n = 4
    mask = 0b0011
    cliff_gates = [("H", 0), ("H", 1), ("CNOT", 0, 2), ("CNOT", 1, 3)]
    cstate = core.clifford_state_entropy(n, cliff_gates, mask)
    assert cstate["entropy_bits"] == 2 > 1
    assert cstate["schmidt_rank"] == 4
    rat_gates = [
        ((0,), core.R1_MATRIX), ((1,), core.R1_MATRIX),
        ((0, 2), core.CNOT_MATRIX), ((1, 3), core.CNOT_MATRIX),
    ]
    rstate = core.state_entanglement_q(n, rat_gates, mask)
    assert rstate["rank"] == 4
    assert Fraction(rstate["purity"]) == Fraction(113569, 390625)
    assert Fraction(rstate["purity"]) < Fraction(1, 2)
    # Single arity-4 gate operator Schmidt rank.
    comp = [((0, 2), core.CNOT_MATRIX), ((1, 3), core.CNOT_MATRIX)]
    U = core.unitary_matrix_from_gates_q(4, comp)
    od = core.operator_entanglement_matrix_q(U, 4, 4)
    assert od["rank"] == 4 and od["flat_spectrum"] is True
    assert od["exact_entropy_bits_int"] == 2
    ce = _results()["sections"]["counterexamples"]
    nl = ce["nonlocal_gate_counterexample"]
    assert nl["naive_nn_bound_bits"] == 1
    assert nl["clifford_witness"]["state_entropy_bits"] == 2
    assert nl["clifford_witness"]["strictly_exceeds_naive_bound"] is True
    assert nl["rational_witness"]["purity"] == "113569/390625"
    assert nl["rational_witness"]["purity_lt_1_over_2"] is True
    sg = ce["single_multiqubit_gate_counterexample"]
    assert sg["operator_schmidt_rank"] == 4
    assert sg["operator_entropy_bits"] == 2
    assert sg["naive_gate_count_capacity_bits"] == 1
    assert sg["strictly_exceeds_naive_gate_count_bound"] is True
    assert sg["tight_for_corrected_bound"] is True
    pos = ce["positive_and_tightness_witnesses"]
    nn = pos["nearest_neighbour_circuit"][0]
    assert nn["state_entropy_bits"] == 1 and nn["state_tight"] is True
    rt = {(r["rule"], r["w"], r["T"]): r for r in pos["additive_rule_tightness"]}
    assert rt[(90, 8, 1)]["tight"] is True
    assert rt[(170, 8, 1)]["tight"] is False
    assert rt[(90, 8, 2)]["exact_entropy_bits"] == 6
    assert rt[(170, 8, 2)]["exact_entropy_bits"] == 4


def test_clifford_lightcone_support():
    n = 6
    edges = core.brickwork_edges_open(n)
    depth = 3
    gates = core.clifford_brickwork_circuit(n, edges, depth)
    for q in range(n):
        struct = set(core.structural_support_from_layers(n, [q], edges, depth))
        for xb, zb in ((1, 0), (0, 1), (1, 1)):
            p = core.pauli_pack(n, (1 << q) if xb else 0, (1 << q) if zb else 0)
            evolved = core.conjugate_pauli_string(n, gates, p)
            supp = set(core.pauli_support(evolved, n))
            assert supp <= struct
            assert len(supp) > 0
    lc = _results()["sections"]["finite_experiments"]["clifford_lightcone"]
    assert lc["total_single_site_pauli_tests"] == 594
    assert lc["support_saturated_structural_cone"] == 230
    assert lc["support_strictly_inside_structural_cone"] == 364
    assert lc["containment_failures"] == 0
    assert lc["max_exact_support_size"] == 6
    assert lc["max_structural_support_size"] == 6
    assert len(lc["geometry_depth_configs"]) == 33


def test_graph_states_and_results_integrity():
    r = _results()
    assert r["lane"] == "round10_qca_entanglement_geometry"
    assert r["totals"]["failures"] == 0
    assert r["totals"]["checks"] == 3678
    assert r["totals"]["failure_details"] == []
    sec = r["sections"]
    assert len(sec["finite_experiments"]["graph_states"]) == 70
    for row in sec["finite_experiments"]["graph_states"]:
        assert row["flat_spectrum"] is True
        assert row["entropy_bits"] <= row["cell_cut_wire_bound_bits"]
        assert row["schmidt_rank"] == (1 << row["entropy_bits"])
    # Additive rule 204 identity graph state has zero cell-cut entropy.
    row204 = next(
        x for x in sec["finite_experiments"]["graph_states"]
        if x["rule"] == 204 and x["n"] == 6 and not x["ring"]
    )
    assert row204["entropy_bits"] == 0
    growth = sec["operator_entanglement"]["clifford_vs_dense_growth_open_n4"]
    assert len(growth["clifford"]) == 3 and len(growth["dense_rational"]) == 3
    assert growth["clifford"][1]["clifford_state_entropy_bits"] == 1
    assert growth["dense_rational"][1]["dense_operator_schmidt_rank"] == 4
    assert growth["dense_rational"][1]["cut_rank_bound_bits"] == 2
