"""Tests for the Round-10 `qca-bench` lane.

Two layers:

* unit tests of the exact algebra and measurement primitives (no committed data
  needed), including the two convention bugs the lane's own cross-checks found;
* committed-artifact tests: results.json / CSV tables / manifest hashes match
  the committed files and the panel invariants hold with 0 failures.
"""

from __future__ import annotations

import csv
import hashlib
import json
from fractions import Fraction
from pathlib import Path

import pytest

from experiments.round10_qca_bench import (
    algebras as Al,
    checks,
    dispersion as D,
    fields as Fd,
    observables as Ob,
    panel,
    primitives as Pr,
)

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments" / "round10_qca_bench"
DATA = LANE / "data"


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


# ---------------------------------------------------------------------------
# exact field arithmetic
# ---------------------------------------------------------------------------
def test_cyclotomic_field_arithmetic_is_exact():
    f4 = Fd.field(4)
    i_el = f4.zeta(1)
    assert f4.mul(i_el, i_el) == f4.from_int(-1)
    assert f4.pow(i_el, 4) == f4.one()
    f8 = Fd.field(8)
    z8 = f8.zeta(1)
    sqrt2 = f8.add(z8, f8.conj(z8))
    assert f8.mul(sqrt2, sqrt2) == f8.from_int(2)
    inv_sqrt2 = f8.inv(sqrt2)
    assert f8.mul(inv_sqrt2, inv_sqrt2) == f8.from_fraction(Fraction(1, 2))
    assert Fd.cyclotomic_polynomial(8) == (1, 0, 0, 0, 1)
    assert Fd.cyclotomic_polynomial(4) == (1, 0, 1)
    assert Fd.cyclotomic_polynomial(24) == (1, 0, 0, 0, -1, 0, 0, 0, 1)
    # field elements are guarded against degree mixing
    with pytest.raises(ValueError):
        f8.mul(sqrt2, i_el)


def test_embedding_and_exact_real_sign():
    f8 = Fd.field(8)
    f24 = Fd.field(24)
    # zeta_8 maps to zeta_24^3
    assert Fd.embed_element(f8.zeta(1), f8, f24) == f24.zeta(3)
    sqrt2 = f24.add(f24.zeta(3), f24.conj(f24.zeta(3)))
    assert f24.mul(sqrt2, sqrt2) == f24.from_int(2)
    assert Fd.real_sign(f24.sub(sqrt2, f24.one()), 24) == 1
    assert Fd.real_sign(f24.sub(f24.one(), sqrt2), 24) == -1
    assert Fd.real_sign(f24.zero(), 24) == 0
    assert Fd.real_sign(f24.from_fraction(Fraction(-3, 7)), 24) == -1
    with pytest.raises(ValueError):
        Fd.real_sign(f24.zeta(1), 24)  # not real


def test_exact_square_roots_in_q_zeta24():
    f24 = Fd.field(24)
    for v in (0, 1, 2, 3, 4, 6, 9, 12, -1, -4):
        root = Fd.sqrt_element(f24.from_int(v), 24)
        assert root is not None, v
        assert f24.mul(root, root) == f24.from_int(v)
    half = f24.from_fraction(Fraction(1, 2))
    root = Fd.sqrt_element(half, 24)
    assert root is not None and f24.mul(root, root) == half
    # (1 + i) and 5 are not squares in Q(zeta_24)
    assert Fd.sqrt_element(f24.add(f24.one(), f24.zeta(6)), 24) is None
    assert Fd.sqrt_element(f24.from_int(5), 24) is None


# ---------------------------------------------------------------------------
# symbols, unitarity, gap closings
# ---------------------------------------------------------------------------
def test_symbol_catalogue_and_unit_and_exact_dispersion():
    prims = {p["id"]: p for p in panel.panel()}
    assert len(prims) == 14
    walks = [p for p in prims.values() if p["implementation"] == "walk"]
    circuits = [p for p in prims.values() if p["implementation"] == "circuit"]
    assert len(walks) == 10 and len(circuits) == 4
    F24 = Fd.field(24)
    for prim in walks:
        Ff = Fd.field(prim["field_index"])
        sym = Pr.step_symbol(Ff, prim)
        sym24 = D.ms_embed(sym, prim["field_index"])
        assert D.symbol_is_unitary(sym24, prim["dim"]), prim["id"]
    # rational coin walk: det = -1, tr = (3/5)(z - z^-1)
    prim = prims["rational_coin_walk_d2"]
    sym24 = D.ms_embed(Pr.step_symbol(Fd.field(1), prim), 1)
    cp = D.symbol_charpoly(sym24, 1)
    assert cp[0] == {(0,): F24.from_int(-1)}
    assert cp[2] == {(0,): F24.one()}
    assert D.ms_to_str(cp[1]) == "(-3/5)*z^(-1,) + (3/5)*z^(1,)"
    # momentum z = 1: eigenvalues +-1 and group velocities +-3/5 exactly
    point = D.dispersion_at_momentum(cp, 1, [F24.zeta(0)])
    assert point["eigenvalues_exact"] == ["1", "-1"] or point["eigenvalues_exact"] == ["-1", "1"]
    assert sorted(point["group_velocities_exact"]) == ["-3/5", "3/5"]
    # d = 4 phase walk has the closed-form eigenvalue set {z, iz, -z^-1, -iz^-1}
    prim4 = prims["d4_dirac_phase_walk"]
    sym4 = D.ms_embed(Pr.step_symbol(Fd.field(4), prim4), 4)
    cp4 = D.symbol_charpoly(sym4, 1)
    assert len(cp4) == 5
    assert cp4[0] == {(0,): F24.from_int(-1)}
    # circuit primitives have no symbol
    with pytest.raises(ValueError):
        Pr.step_symbol(Fd.field(1), prims["brickwork_cnot_d2"])


def test_gap_closing_counts_and_doublers():
    F24 = Fd.field(24)
    prims = {p["id"]: p for p in panel.panel()}
    # shift_d2: charpoly (lambda - z)^2 -> gap closing at every unit target with
    # one distinct momentum of multiplicity 2
    prim = prims["shift_d2"]
    sym24 = D.ms_embed(Pr.step_symbol(Fd.field(1), prim), 1)
    cp = D.symbol_charpoly(sym24, 1)
    for name in ("1", "-1", "i", "-i"):
        row = D.gap_closing_row(D.eval_charpoly_1d(cp, D.target_lambda(name)))
        assert row["grid_distinct_momenta"] == 1
        assert row["grid_multiplicity_sum"] == 2
        assert row["certified_exact"] is True
    # naive finite-difference doublers: certified in 1D, 4 corners in 2D
    naive = {e["id"]: e for e in panel.naive_schemes()}
    expected = {
        "naive_fd_derivative_1d": (2, 1),
        "naive_fd_dirac_1d": (2, 1),
        "naive_fd_laplacian_1d": (1, 0),
    }
    for pid, (distinct, doublers) in expected.items():
        entry = naive[pid]
        sym = D.ms_embed(entry["symbol"], entry["field_index"])
        cp = D.symbol_charpoly(sym, entry["dim"])
        row = D.gap_closing_row(cp[0])
        assert row["grid_distinct_momenta"] == distinct
        assert row["certified_exact"] is True
        assert distinct - 1 == doublers
    entry = naive["naive_fd_dirac_2d"]
    sym = D.ms_embed(entry["symbol"], entry["field_index"])
    cp = D.symbol_charpoly(sym, entry["dim"])
    row = D.gap_closing_report_dim2(cp[0])
    assert row["grid_distinct_momenta"] == 4
    assert row["grid_multiplicity_sum"] == 8
    assert row["certified_exact"] is False  # 2D zero set is a curve: exact bounds


def test_schur_certifier_never_claims_clean_on_unit_circle_roots():
    F24 = Fd.field(24)
    # p(z) = (z - 1)(z - 2) has a unit-circle root -> must not certify "clean"
    p = Al.poly_mul_dense(
        F24,
        [F24.from_int(-1), F24.one()],
        [F24.from_int(-2), F24.one()],
    )
    ms = {(i,): c for i, c in enumerate(p) if not F24.is_zero(c)}
    assert D.schur_no_unit_circle_roots(ms) is not True
    # p(z) = (z - 2)(z - 1/2): reciprocal pair off the circle, no unit-circle root
    q = Al.poly_mul_dense(
        F24,
        [F24.from_int(-2), F24.one()],
        [F24.from_fraction(Fraction(-1, 2)), F24.one()],
    )
    msq = {(i,): c for i, c in enumerate(q) if not F24.is_zero(c)}
    row = D.gap_closing_row(msq)
    assert row["grid_multiplicity_sum"] == 0
    assert row["unit_circle_bound_deg_gcd"] == 2
    assert row["certified_exact"] is False


# ---------------------------------------------------------------------------
# ring/torus realisation, Heisenberg support, stabilizers
# ---------------------------------------------------------------------------
def test_walk_ring_unitary_and_fourier_identity():
    prims = {p["id"]: p for p in panel.panel()}
    F24 = Fd.field(24)
    prim = prims["hadamard_walk_d2"]
    shape = (5,)
    F24b, U = checks.walk_ring_unitary_embedded(prim, shape)
    assert Al.mat_is_unitary(F24b, U)
    sym24 = D.ms_embed(Pr.step_symbol(Fd.field(8), prim), 8)
    U_sym = checks.walk_ring_from_symbol(F24, sym24, prim, shape)
    assert Al.mat_eq(F24, U, U_sym)
    out = checks.fourier_diagonalisation_check(F24, prim, shape, sym24, U)
    assert out is None  # 5 does not divide 24: declared ineligible
    shape = (4,)
    F24b, U4 = checks.walk_ring_unitary_embedded(prim, shape)
    out = checks.fourier_diagonalisation_check(F24, prim, shape, sym24, U4)
    checks_n, failures_n, _ = out
    assert checks_n > 0 and failures_n == 0


def test_heisenberg_support_and_nonlocal_violation():
    Fop = Fd.field(4)
    prim = {"local_dim": 2, "field_index": 4, "cell": (1,), "dim": 1}
    swap = [[Fop.one(), Fop.zero(), Fop.zero(), Fop.zero()],
            [Fop.zero(), Fop.zero(), Fop.one(), Fop.zero()],
            [Fop.zero(), Fop.one(), Fop.zero(), Fop.zero()],
            [Fop.zero(), Fop.zero(), Fop.zero(), Fop.one()]]
    op = Ob.start_operator(Fop, prim, (5,), 0, 3)  # Z on site 0
    res, exceeded = Ob.conjugate_gate(Fop, prim, op, [0, 2], swap, "pauli", 100)
    assert not exceeded
    assert Ob.op_support(Fop, prim, (5,), res) == [2]


def test_gate_local_index_convention_matches_kron():
    """The 2-site gate index treats the first listed site as most significant."""
    Q = Fd.field(1)
    M = Pr.cnot_mat(Q)  # control = first listed site
    for a in range(2):
        for b in range(2):
            vec = Pr.circuit_basis_state(Q, {"local_dim": 2}, (2,), [a, b])
            out = Pr._apply_local_matrix(Q, vec, 2, [0, 1], M)
            nz = [i for i, v in enumerate(out) if not Q.is_zero(v)]
            assert nz == [a + 2 * (b ^ a)]
    # reversing the site order makes site 1 the control, so |10> is unchanged
    vec = Pr.circuit_basis_state(Q, {"local_dim": 2}, (2,), [1, 0])
    out = Pr._apply_local_matrix(Q, vec, 2, [1, 0], M)
    nz = [i for i, v in enumerate(out) if not Q.is_zero(v)]
    assert nz == [1]  # control (site 1) is 0 -> no flip


def test_heisenberg_and_forward_conjugation_directions_differ():
    """U^dag O U reverses the gate sequence; U O U^dag does not."""
    Fop = Fd.field(4)
    prim = {"local_dim": 2, "field_index": 4, "cell": (1,), "dim": 1}
    # two-site gate sequence g1 = CNOT(0->1), g2 = CNOT(1->0)
    cnot = Pr.cnot_mat(Fop)
    op = Ob.start_operator(Fop, prim, (3,), 0, 1)  # X on site 0
    seq = [([0, 1], cnot), ([1, 0], cnot)]
    cur = dict(op)
    for sites, M in reversed(seq):
        cur, _ = Ob.conjugate_gate(Fop, prim, cur, sites, M, "pauli", 100)
    back = sorted(cur.keys())
    cur = dict(op)
    for sites, M in seq:
        cur, _ = Ob.conjugate_gate(Fop, prim, cur, sites, M, "pauli", 100)
    fwd = sorted(cur.keys())
    assert len(back) == 1 and len(fwd) == 1
    assert back == [(1, 1, 0)]  # U^dag X_0 U = X_0 X_1
    assert fwd == [(0, 1, 0)]  # U X_0 U^dag = X_1


def test_clifford_stabilizer_matches_state_schmidt_rank():
    prims = {p["id"]: p for p in panel.panel()}
    prim = prims["clifford_hadamard_cnot_d2"]
    F8 = Fd.field(8)
    Fop = Fd.field(Ob.op_field_index(prim))
    shape = (4,)
    vec = checks.initial_state_of(F8, prim, shape)
    vec = Pr.circuit_apply_step(F8, prim, shape, vec)
    vec_op = [Fd.embed_element(x, F8, Fop) for x in vec]
    gens, single, exceeded = Ob.stabilizer_generators(Fop, prim, shape, 1)
    assert single and not exceeded
    for sites_a in ([0, 1], [0]):
        rank = Ob.schmidt_rank_across(Fop, vec_op, 2, sites_a)
        log2_rank = Ob.stabilizer_schmidt_log2(gens, sites_a, 4)
        assert 2 ** log2_rank == rank
        rho = Ob.reduced_density_matrix(Fop, vec_op, 2, sites_a)
        assert Fop.eq(Ob.purity(Fop, rho), Fop.inv(Fop.from_int(rank)))
        assert Fop.eq(Ob.mat_trace(Fop, rho), Fop.one())


def test_walk_operator_schmidt_rank_is_exact():
    prims = {p["id"]: p for p in panel.panel()}
    F24 = Fd.field(24)
    prim = prims["shift_d2"]
    sym24 = D.ms_embed(Pr.step_symbol(Fd.field(1), prim), 1)
    rank, cut = checks._walk_operator_schmidt(F24, prim, (6,), sym24)
    assert rank == 2 and cut == "cell_cut_3_of_6"


# ---------------------------------------------------------------------------
# committed artifacts
# ---------------------------------------------------------------------------
def test_committed_manifest_and_hashes():
    manifest = json.loads((LANE / "manifest.json").read_text())
    assert manifest["lane"] == "round10_qca_bench"
    assert manifest["results_file"] == "data/results.json"
    assert manifest["command"] == "python3 -m experiments.round10_qca_bench.run_all"
    assert manifest["timing_free"] is True
    results_path = LANE / manifest["results_file"]
    assert _sha256(results_path) == manifest["results_sha256"]
    for rel, meta in manifest["files"].items():
        assert _sha256(LANE / rel) == meta["sha256"], rel
    for rel, want in manifest["source_sha256"].items():
        assert _sha256(ROOT / rel) == want, rel
    # test file and claims/notes must be in the source hash map
    assert "tests/test_round10_qca_bench.py" in manifest["source_sha256"]
    assert "experiments/round10_qca_bench/notes.md" in manifest["source_sha256"]
    assert "experiments/round10_qca_bench/claims.tsv" in manifest["source_sha256"]


def test_committed_results_invariants_and_counts():
    results = json.loads((DATA / "results.json").read_text())
    counts = results["counts"]
    assert counts["primitive_count"] == 14
    assert counts["walk_primitive_count"] == 10
    assert counts["circuit_primitive_count"] == 4
    assert counts["cost_vector_rows"] == 64
    assert counts["invariant_failures_total"] == 0
    assert counts["invariant_checks_total"] > 1000
    for name, entry in results["invariants"].items():
        assert entry["failures"] == 0, name
    # Dense caps recorded
    assert results["model"]["caps"]["dense_ring_max_dim"] == 64
    assert results["model"]["caps"]["momentum_grid_orders"] == [12, 24]
    assert results["model"]["caps"]["dispersion_composite_field"] == "Q(zeta_24)"
    # failure cases present and flagged
    fc = results["failure_cases"]
    assert fc["nonlocal_gate_distance2"]["naive_radius1_cone_violated"] is True
    assert fc["periodic_wrap_aliasing_small_ring"]["ring_shift_equals_inverse"] is True
    assert fc["periodic_wrap_aliasing_radius2_walk"]["hull_exceeds_ring"] is True
    assert fc["anisotropic_x_only_2d"]["isotropic_cone_claim_refuted"] is True
    assert fc["anisotropic_rates_2d"]["isotropic_radius2_cone_not_saturated"] is True
    assert fc["one_sided_cone_split_step"]["symmetric_cone_claim_refuted"] is True
    assert fc["naive_fd_doublers"]["naive_fd_dirac_2d"]["doublers"] == 3
    assert fc["naive_fd_doublers"]["naive_fd_dirac_1d"]["doublers"] == 1
    assert fc["naive_fd_doublers"]["naive_fd_laplacian_1d"]["doublers"] == 0
    # anomaly shapes flagged
    anomalies = results["anomaly_shapes"]
    assert len(anomalies) == 3
    assert all(a["wrap_aliasing_exact"] for a in anomalies)


def test_committed_csv_tables_match_json():
    results = json.loads((DATA / "results.json").read_text())
    with (DATA / "cost_vectors.csv").open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    assert len(rows) == results["counts"]["cost_vector_rows"]
    assert list(rows[0].keys()) == list(checks.COST_VECTOR_COLUMNS)
    # every row has its own failure count and it is zero
    assert all(int(r["failures"]) == 0 for r in rows)
    with (DATA / "gap_closings.csv").open(newline="", encoding="utf-8") as handle:
        gap_rows = list(csv.DictReader(handle))
    assert len(gap_rows) == 10 * 5  # 10 walk primitives x 5 targets
    certified = [r for r in gap_rows if r["certified_exact"] == "true"]
    assert len(certified) > 0
    uncertified = [r for r in gap_rows if r["certified_exact"] == "false"]
    assert len(uncertified) > 0  # honest reporting of undecided cases
    with (DATA / "lightcones.csv").open(newline="", encoding="utf-8") as handle:
        lc_rows = list(csv.DictReader(handle))
    assert len(lc_rows) > 0
    assert all(r["inside_cone"] == "true" for r in lc_rows)
    assert all(r["term_cap_exceeded"] == "false" for r in lc_rows)
    with (DATA / "dispersion.csv").open(newline="", encoding="utf-8") as handle:
        disp_rows = list(csv.DictReader(handle))
    # 7 one-dimensional walks (the 2D symbols have no 1D momentum grid) x 12
    assert len(disp_rows) == 7 * 12


def test_claims_tsv_shape_and_ownership():
    lines = (LANE / "claims.tsv").read_text().strip().split("\n")
    header = lines[0].split("\t")
    assert header == [
        "id",
        "claim",
        "status",
        "evidence",
        "source",
        "assumptions",
        "strongest_objection",
        "owner",
        "round",
    ]
    allowed = {"proved", "independently reproduced", "numerically supported", "conjectural", "refuted"}
    for line in lines[1:]:
        cols = line.split("\t")
        assert len(cols) == 9, line[:80]
        assert cols[2] in allowed, cols[2]
        assert cols[7] == "round10-qca-bench"
        assert cols[8] == "10"
        assert cols[0].startswith("QB-")
    ids = [line.split("\t")[0] for line in lines[1:]]
    assert len(ids) == len(set(ids))


def test_committed_results_reproduce():
    """Recompute the panel and compare the machine-readable invariant counts."""
    results, cost_rows = checks.run_benchmark()
    committed = json.loads((DATA / "results.json").read_text())
    assert results["counts"] == committed["counts"]
    assert len(cost_rows) == committed["counts"]["cost_vector_rows"]
    assert results["invariants"] == committed["invariants"]
