"""Tests for the Round-17 Wave-1 lane `stabilizer`."""

from __future__ import annotations

import hashlib
import json
from fractions import Fraction
from pathlib import Path

import pytest

from experiments.round17_stabilizer import core
from experiments.round17_stabilizer import run_all

F = Fraction
ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments/round17_stabilizer"


def _results():
    return json.loads((LANE / "data" / "results.json").read_text())


# ---------------------------------------------------------------------------
# definitions / manifest
# ---------------------------------------------------------------------------


def test_definitions_and_parameters():
    res = _results()
    assert res["lane"] == "stabilizer"
    assert res["owner"] == "round17-stabilizer"
    assert res["claim_prefix"] == "R17STAB-"
    assert res["parameters"]["round"] == 17
    assert res["check_failures"] == 0
    assert res["definitions"]["labels"]["B(T)"].startswith("complete labeled bipartition")
    # caps declared
    caps = res["parameters"]["caps"]
    assert caps["graph_enumeration_n_max"] == 6
    assert caps["binary_code_canonical_cut_verification_n_max"] == 5
    # every recorded cut certificate is flat
    for n, block in res["linear_code_cut_spectra"].items():
        if not n.startswith("n="):
            continue
        assert block["rank_mismatches"] == 0
        assert block["flat_failures"] == 0


def test_manifest_hashes_match_committed_files():
    manifest = json.loads((LANE / "manifest.json").read_text())
    data = (LANE / manifest["results_file"]).read_bytes()
    assert hashlib.sha256(data).hexdigest() == manifest["results_sha256"]
    assert len(data) == manifest["results_bytes"]
    for rel, digest in manifest["source_sha256"].items():
        path = ROOT / rel
        assert path.exists(), rel
        assert hashlib.sha256(path.read_bytes()).hexdigest() == digest, rel
    assert manifest["test_command"] == "python3 -m pytest -q tests/test_round17_stabilizer.py"
    assert manifest["lane"] == "stabilizer"


# ---------------------------------------------------------------------------
# Theorem 1: flat spectra, rank = 2^lambda
# ---------------------------------------------------------------------------


def test_flat_spectrum_theorem_exhaustive_small():
    for n in (2, 3):
        subs = core.all_subspaces_f2(n)
        assert len(subs) == {2: 5, 3: 16}[n]
        for k, rows in subs:
            conn = core.connectivity_profile(rows, n)
            arr = core.code_tensor(rows, n)
            for A in range(1, (1 << n) - 1):
                cert = core.spectrum_certificate(arr, n, A)
                assert cert["rank"] == 2 ** conn[A]
                assert cert["flat"] is True
                assert cert["eigenvalue"] == F(1, 2 ** conn[A])
                # lambda = k - s(A) - s(A^c)
                s = core.support_subcode_dims(rows, n)
                assert conn[A] == k - s[A] - s[((1 << n) - 1) ^ A]


def test_flat_spectrum_theorem_spot_check_n4_n5():
    subs4 = core.all_subspaces_f2(4)
    assert len(subs4) == 67
    profiles = set()
    for k, rows in subs4:
        conn = core.connectivity_profile(rows, 4)
        profiles.add(tuple(conn[A] for A in range(1, 15)))
        arr = core.code_tensor(rows, 4)
        for A in (1, 2, 3, 5, 6, 7):
            cert = core.spectrum_certificate(arr, 4, A)
            assert cert["rank"] == 2 ** conn[A] and cert["flat"]
    assert len(profiles) == 18
    # n = 5: reproduction of the Round-16 count of distinct labeled lambda profiles
    subs5 = core.all_subspaces_f2(5)
    assert len(subs5) == 374
    profiles5 = set()
    for k, rows in subs5:
        conn = core.connectivity_profile(rows, 5)
        profiles5.add(tuple(conn[A] for A in range(1, 31)))
    assert len(profiles5) == 92
    # one full exact certificate for a random-looking n=5 code
    k, rows = subs5[len(subs5) // 2]
    arr = core.code_tensor(rows, 5)
    conn = core.connectivity_profile(rows, 5)
    for A in range(1, 31):
        cert = core.spectrum_certificate(arr, 5, A)
        assert cert["rank"] == 2 ** conn[A] and cert["flat"]


def test_linear_code_tensors_are_stabilizer():
    for n in (2, 3, 4):
        for k, rows in core.all_subspaces_f2(n):
            assert core.is_stabilizer_code_tensor(rows, n)


# ---------------------------------------------------------------------------
# Theorem 3 / 4: graph cut-rank profiles and LC orbits
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("n,graphs,profiles,orbits", [(2, 2, 2, 2), (3, 8, 5, 5), (4, 64, 18, 18)])
def test_graph_profile_orbit_bijection_small_n(n, graphs, profiles, orbits):
    gs = core.all_graphs(n)
    assert len(gs) == graphs
    prof_of = {g: core.cutrank_profile_graph(n, g) for g in gs}
    assert len(set(prof_of.values())) == profiles
    orbs = core.lc_orbits(n, gs)
    assert len(orbs) == orbits
    orbit_index = {g: i for i, o in enumerate(orbs) for g in o}
    by_profile = {}
    for g in gs:
        by_profile.setdefault(prof_of[g], set()).add(orbit_index[g])
    assert all(len(v) == 1 for v in by_profile.values())
    assert len(by_profile) == len(orbs)


def test_graph_profile_orbit_bijection_n5():
    n = 5
    graphs = core.all_graphs(n)
    assert len(graphs) == 1024
    prof_of = {g: core.cutrank_profile_graph(n, g) for g in graphs}
    assert len(set(prof_of.values())) == 93
    orbs = core.lc_orbits(n, graphs)
    assert len(orbs) == 93
    orbit_index = {g: i for i, o in enumerate(orbs) for g in o}
    by_profile = {}
    for g in graphs:
        by_profile.setdefault(prof_of[g], set()).add(orbit_index[g])
    assert all(len(v) == 1 for v in by_profile.values())
    # connected LC classes up to isomorphism reproduce the published count 4
    iso = core.lc_isomorphism_orbits(n, graphs)
    connected = [o for o in iso if core.is_connected(n, o[0])]
    assert len(connected) == 4


def test_graph_state_direct_rational_ranks_n4():
    n = 4
    for g in core.all_graphs(n):
        arr = core.graph_state_vector(n, g)
        prof = core.cutrank_profile_graph(n, g)
        for t, A in enumerate(range(1, 15)):
            cert = core.spectrum_certificate(arr, n, A)
            assert cert["rank"] == 2 ** prof[t]
            assert cert["flat"] is True
            assert cert["eigenvalue"] == F(1, 2 ** prof[t])


def test_cut_collapse_theorem_consequences():
    """Two LC-equivalent graphs have equal B and explicit local-unitary equivalence."""
    res = _results()
    for n in ("n=2", "n=3", "n=4", "n=5", "n=6"):
        block = res["graphs_cutrank_lc"][n]
        assert block["profile_class_equals_lc_orbit"] is True
        assert block["distinct_labeled_cutrank_profiles"] == block["labeled_lc_orbits"]
    # the recorded B-class counts for n-qubit stabilizer tensors
    assert res["graphs_cutrank_lc"]["n=4"]["distinct_labeled_cutrank_profiles"] == 18
    assert res["graphs_cutrank_lc"]["n=5"]["distinct_labeled_cutrank_profiles"] == 93
    assert res["graphs_cutrank_lc"]["n=6"]["distinct_labeled_cutrank_profiles"] == 760
    # sanity: non-stabilizer W_3 is separated by B (it is not in the flat class)
    ghz = core.tensor_array({0: 1, 7: 1}, 3)
    w = core.tensor_array({1: 1, 2: 1, 4: 1}, 3)
    assert core.B_signature(ghz, 3) != core.B_signature(w, 3)
    sig = {A: core.spectrum_certificate(ghz, 3, A) for A in range(1, 7)}
    assert all(v["flat"] and v["rank"] == 2 for v in sig.values())
    sigw = core.spectrum_certificate(w, 3, 1)
    assert sigw["flat"] is False  # W spectrum (2/3, 1/3) on the singleton cut
    assert sigw["rank"] == 2


def test_symplectic_profile_cross_check():
    for n in (3, 4):
        for g in core.all_graphs(n):
            gens = [(1, 1 << v, g[v]) for v in range(n)]
            prof = core.stabilizer_profile(gens, n)
            cut = core.cutrank_profile_graph(n, g)
            for t, A in enumerate(range(1, (1 << n) - 1)):
                assert prof[A] == cut[t]


def test_code_level_nonidentifiability_but_state_equivalence():
    H = [[1, 1], [1, -1]]
    cases = [(3, (7,), (5, 6), 4), (4, (15,), (3, 5, 9), 8), (5, (31,), (3, 5, 9, 17), 16)]
    for n, rep, even, multiplier in cases:
        a_rep = core.code_tensor(rep, n)
        a_even = core.code_tensor(even, n)
        assert len(rep) != len(even)  # different code dimensions
        assert core.B_signature(a_rep, n) == core.B_signature(a_even, n)
        conn_rep = core.connectivity_profile(rep, n)
        conn_even = core.connectivity_profile(even, n)
        assert all(conn_rep[A] == 1 for A in range(1, (1 << n) - 1))
        assert conn_rep == conn_even
        # different labeled matroid rank functions
        assert core.matroid_ranks(rep, n) != core.matroid_ranks(even, n)
        mapped = run_all._apply_local_qubit(a_even, n, [H] * n)
        assert mapped == [multiplier * v for v in a_rep]
        assert multiplier == 2 ** (n - 1)


# ---------------------------------------------------------------------------
# perfect / AME tensors
# ---------------------------------------------------------------------------


def test_perfect_ame_constant_B():
    n = 5
    sigs = set()
    for c in (F(0), F(1), F(2), F(3), F(1, 2), F(-1)):
        T = core.ame5_family(c)
        B = core.complete_labeled_B(T, n)
        sigs.add(core.B_signature(T, n))
        for A in range(1, 31):
            expected_lambda = min(bin(A).count("1"), n - bin(A).count("1"))
            assert B[A]["flat"] is True
            assert B[A]["rank"] == 2 ** expected_lambda
            assert B[A]["nonzero_eigenvalue"] == str(F(1, 2 ** expected_lambda))
    assert len(sigs) == 1  # identical complete labeled B for the whole rational family
    cycle = core.graph_state_vector(5, core.FIVE_CYCLE_ADJ)
    assert core.B_signature(cycle, n) == next(iter(sigs))
    # 5-qubit code states are orthogonal, equal norm, disjoint support
    a0, a1 = core.five_qubit_code_states()
    assert sum(v * v for v in a0) == sum(v * v for v in a1)
    assert sum(a0[i] * a1[i] for i in range(32)) == 0
    assert all(a0[i] == 0 or a1[i] == 0 for i in range(32))


def test_ame43_flattening_ranks_and_rank_certificate():
    T = core.ame43_state()
    ranks = {A: core.rank_Q(core.flatten_mod(T, 4, A, 3)) for A in range(1, 15)}
    for A in range(1, 15):
        assert ranks[A] == 3 ** min(bin(A).count("1"), 4 - bin(A).count("1"))
    assert ranks[3] == 9 and ranks[1] == 3  # A=3 -> {0,1} pair cut; A=1 -> singleton
    assert sum(T[i][j][k][l] for i in range(3) for j in range(3) for k in range(3) for l in range(3)) == 9


def test_perfect_restriction_lemma_and_rank_bounds():
    """Any restriction between two perfect tensors must use invertible maps."""
    # exact instance: GHZ_4 (perfect? no) -> use AME(5,2): restrict with a rank-1 map
    n = 5
    T = core.ame5_family(F(0))
    # singleton flattening has rank 2 = full local dimension (perfectness)
    for i in range(n):
        cert = core.spectrum_certificate(T, n, 1 << i)
        assert cert["rank"] == 2
    # a rank-1 local map on party 0 lowers the singleton cut rank to 1
    proj = [[1, 0], [0, 0]]
    restricted = run_all._apply_local_qubit(T, n, [proj] + [[[1, 0], [0, 1]]] * (n - 1))
    cert = core.spectrum_certificate(restricted, n, 1)
    assert cert["rank"] == 1  # profile strictly lower: no equal-B restriction via singular maps
    res = _results()
    lemmas = res["perfect_ame"]["perfect_tensor_lemmas"]
    assert "invertible" in lemmas["restriction_forces_invertible"]
    assert res["perfect_ame"]["ame43"]["tensor_rank"] == 9
    assert res["perfect_ame"]["ame43"]["explicit_product_term_count"] == 9


def test_slocc_invariants_constant_negative_result():
    values = {"L": set(), "LS": set(), "LU": set()}
    for c in (F(0), F(1), F(2)):
        T = core.ame5_family(c)
        values["L"].add(core.dim_local_annihilator(T, 5, 2))
        dLS, proj = core.dim_local_line_stabilizer(T, 5, 2)
        values["LS"].add(dLS)
        values["LU"].add(core.dim_lu_stabilizer_real(T, 5, 2)["total"])
        assert all(v == 1 for k, v in proj.items() if len(k) == 1)
        assert all(v == 2 for k, v in proj.items() if len(k) == 2)
    assert values == {"L": {4}, "LS": {5}, "LU": {4}}
    res = _results()
    assert res["slocc_invariants"]["invariants_constant_along_family"] is True
    assert "not used as evidence" in res["slocc_invariants"]["interpretation"]


# ---------------------------------------------------------------------------
# GF(3) bounded extension
# ---------------------------------------------------------------------------


def test_qutrit_profile_orbit_table():
    for n, graphs, profiles in ((2, 3, 2), (3, 27, 5)):
        count, table = core.qutrit_profile_orbit_table(n, 3)
        assert count == graphs
        assert len(table) == profiles
        assert all(len(v) == 1 for v in table.values())
    res = _results()
    assert res["qutrit_weighted_graphs"]["n=4"]["status"] == "not computed"
