"""Tests for lane 2: packed GF(2) elimination, matroid flattening ranks,
tripartite stabilizer normal forms, and exact linear-CA families.

All matrix ranks over complex amplitudes are computed with exact rational
arithmetic; support ranks over GF(2) are computed by packed elimination.  The
two fields are deliberately kept distinct.
"""

from __future__ import annotations

import math
from pathlib import Path
from itertools import product
import random
import sys

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
MATROID_DIR = REPO_ROOT / "experiments" / "matroids"
if str(MATROID_DIR) not in sys.path:
    sys.path.insert(0, str(MATROID_DIR))

import ca_families
import enumeration
import gf2
import linear_codes
import matroids
import stabilizer


# ---------------------------------------------------------------------------
# 1. Packed GF(2) algebra
# ---------------------------------------------------------------------------


def _brute_rank(rows, ncols):
    # Independent check over all vectors for tiny dimensions.
    span = {0}
    for r in rows:
        span |= {v ^ r for v in span}
    return len(span).bit_length() - 1


def test_packed_gf2_algebra_matches_bruteforce():
    rng = random.Random(2024)
    for ncols in range(1, 8):
        for _ in range(20):
            rows = [rng.randrange(1 << ncols) for _ in range(rng.randrange(0, 6))]
            assert gf2.rank(rows) == _brute_rank(rows, ncols)
            basis = gf2.rref_basis(rows)
            assert gf2.rank(basis) == gf2.rank(rows)
            ns = gf2.nullspace(rows, ncols)
            assert len(ns) == ncols - gf2.rank(rows)
            for x in ns:
                for r in rows:
                    assert ((r & x).bit_count() & 1) == 0
            # kernel_on_coords against brute force on the rowspace
            mask = rng.randrange(1 << ncols)
            kernel = gf2.kernel_on_coords(gf2.echelon_basis(rows), mask)
            rowspace = [0]
            for b in gf2.echelon_basis(rows):
                rowspace += [v ^ b for v in rowspace]
            expected = sum(1 for v in rowspace if (v & mask) == 0)
            assert len(kernel) == expected.bit_length() - 1
            # Intersection dimension formula
            if ncols <= 5:
                rows2 = [rng.randrange(1 << ncols) for _ in range(rng.randrange(1, 4))]
                b1 = gf2.echelon_basis(rows)
                b2 = gf2.echelon_basis(rows2)
                inter = gf2.subspace_intersection_basis(b1, b2)
                expected_dim = len(b1) + len(b2) - gf2.rank(list(b1) + list(b2))
                assert len(inter) == expected_dim
                # intersection vectors indeed in both rowspaces
                span1 = {0}
                for b in b1:
                    span1 |= {v ^ b for v in span1}
                span2 = {0}
                for b in b2:
                    span2 |= {v ^ b for v in span2}
                for v in inter:
                    assert v in span1 and v in span2


def test_rank_oracle_reconstruction_roundtrip():
    rng = random.Random(31)
    for ncols in range(2, 7):
        for _ in range(10):
            basis = gf2.echelon_basis(
                [rng.randrange(1 << ncols) for _ in range(rng.randrange(1, 5))]
            )
            oracle = gf2.rank_oracle_from_basis(basis, ncols)
            recon = gf2.reconstruct_from_rank_oracle(oracle, ncols)
            assert recon == gf2.rref_basis(basis)


# ---------------------------------------------------------------------------
# 2. Linear graph-tensor flattening identity, coset grouping, flat spectra
# ---------------------------------------------------------------------------


def test_flattening_identity_all_subspaces_n3_n4():
    for n in (3, 4):
        subspaces = enumeration.enumerate_all_subspaces(n)
        for basis in subspaces:
            k = gf2.rank(basis)
            for mask in range(1, (1 << n) - 1):
                a = gf2.projection_dim(basis, mask)
                b = gf2.projection_dim(basis, ((1 << n) - 1) ^ mask)
                lam = a + b - k
                assert lam == linear_codes.connectivity(basis, mask, n)
                assert lam >= 0
                fl = linear_codes.flattening_support_matrix(basis, mask, n)
                eta = 1 << lam
                assert fl["distinct_rows"] == eta
                assert gf2.rank(fl["packed_rows"]) == eta
                assert linear_codes.rational_rank_int_rows(
                    fl["packed_rows"], fl["num_cols"]
                ) == eta
                assert linear_codes.flat_spectrum_check(fl)
                details = linear_codes.coset_grouping_check(fl)
                assert _is_permutation(details["reduced_permutation_matrix"])


def _is_permutation(mat):
    n = len(mat)
    return (
        all(sum(row) == 1 for row in mat)
        and all(sum(mat[i][j] for i in range(n)) == 1 for j in range(n))
        and all(x in (0, 1) for row in mat for x in row)
    )


def test_connectivity_function_properties_n4():
    subs = enumeration.enumerate_all_subspaces(4)
    for basis in subs:
        n = 4
        vals = {}
        for mask in range(1 << n):
            vals[mask] = linear_codes.connectivity(basis, mask, n)
        assert vals[0] == vals[(1 << n) - 1] == 0
        for mask in range(1 << n):
            assert vals[mask] == vals[((1 << n) - 1) ^ mask]
            assert vals[mask] >= 0
        # Submodularity of the matroid connectivity function.
        for s in range(1 << n):
            for t in range(1 << n):
                lhs = vals[s] + vals[t]
                rhs = vals[s | t] + vals[s & t]
                assert lhs >= rhs


def test_graph_observation_rows_identify_projection_ranks():
    # For graph tensors the observation rows are [I; F].
    for f in range(512):
        N = 3
        F_rows = []
        for i in range(N):
            row = 0
            for j in range(N):
                if (f >> (3 * i + j)) & 1:
                    row |= 1 << j
            F_rows.append(row)
        C = linear_codes.graph_code_basis(F_rows, N)
        obs = linear_codes.graph_observation_rows(F_rows, N)
        oracle_code = gf2.rank_oracle_from_basis(C, 2 * N)
        for mask in range(1 << (2 * N)):
            restricted_obs = [r for i, r in enumerate(obs) if (mask >> i) & 1]
            assert gf2.rank(restricted_obs) == oracle_code(mask)


def test_field_separation_explicit_matrix_and_map_rank():
    # The same 0/1 support matrix has GF(2) rank 2 but complex/rational rank 3.
    rows = [0b011, 0b101, 0b110]
    assert gf2.rank(rows) == 2
    assert linear_codes.rational_rank_int_rows(rows, 3) == 3
    # For linear subspace supports the two ranks happen to agree (2^lambda),
    # but the GF(2) rank of the linear map F is a different object.
    F170 = ca_families.periodic_map_rows(3, 170, 1)
    assert ca_families.map_rank(F170, 3) == 3  # permutation map
    C = linear_codes.graph_code_basis(F170, 3)
    party_mask = ((1 << 1) - 1) | (((1 << 1) - 1) << 3)  # cell 0: x0,y0
    lam = linear_codes.connectivity(C, party_mask, 6)
    assert lam == 2
    assert 1 << lam == 4  # complex flattening rank, log2 = 2, not map rank 3
    # Entropy functions need not be integer matroid ranks: a uniform
    # three-outcome distribution has H = log2 3, not an integer.
    h = math.log2(3)
    assert abs(h - round(h)) > 1e-6


# ---------------------------------------------------------------------------
# 3. Tripartite stabilizer normal-form counts and reconstruction
# ---------------------------------------------------------------------------


def test_tripartite_counts_exhaustive_lagrangians_n3_n4():
    parties_by_n = {3: ((0,), (1,), (2,)), 4: ((0, 1), (2,), (3,))}
    expected_classes = {3: 5, 4: 6}
    for n in (3, 4):
        parties = parties_by_n[n]
        bases = stabilizer.enumerate_lagrangian_subspaces(n)
        classes = set()
        for L in bases:
            assert stabilizer.is_lagrangian(L, n)
            c = stabilizer.tripartite_counts(L, parties, n)
            assert c.g >= 0 and min(c.e_tuple) >= 0 and min(c.l_tuple) >= 0
            assert c.s_tuple == (
                c.g + c.e_AB + c.e_AC,
                c.g + c.e_AB + c.e_BC,
                c.g + c.e_AC + c.e_BC,
            )
            assert c.dim_L == 3 * c.g + 2 * sum(c.e_tuple) + sum(c.l_tuple)
            classes.add((c.g,) + c.e_tuple + c.s_tuple + c.l_tuple)
            # Cheap intersection formula and naive inclusion-exclusion.
            assert matroids.intersection_formula_g(L, parties, n) == c.g
            ie = matroids.naive_inclusion_exclusion(L, parties, n)
            assert ie["triple_intersection"] == 0
            assert ie["inclusion_exclusion"] == ie["dim_L"] == n
        assert len(classes) == expected_classes[n]


def test_stabilizer_matroid_recovery_exhaustive_n3_n4():
    parties_by_n = {3: ((0,), (1,), (2,)), 4: ((0, 1), (2,), (3,))}
    for n in (3, 4):
        parties = parties_by_n[n]
        for L in stabilizer.enumerate_lagrangian_subspaces(n):
            recon, c_recon = matroids.recover_g_from_pauli_matroid(L, parties, n)
            c = stabilizer.tripartite_counts(L, parties, n)
            assert recon == L
            assert c_recon.g == c.g and c_recon.e_tuple == c.e_tuple


def test_support_code_matroid_recovery_all_small_subspaces():
    parties_by_n = {3: ((0,), (1,), (2,)), 4: ((0, 1), (2,), (3,))}
    for n in (3, 4):
        for C in enumeration.enumerate_all_subspaces(n):
            L = matroids.support_code_stabilizer_basis(C, n)
            assert stabilizer.is_lagrangian(L, n)
            c = stabilizer.tripartite_counts(L, parties_by_n[n], n)
            C2, L2, c2 = matroids.recover_g_from_support_matroid(
                C, parties_by_n[n], n
            )
            assert C2 == C and L2 == L
            assert c2.g == c.g and c2.e_tuple == c.e_tuple


def test_stabilizer_reconstruction_explicit_states_and_phases():
    # Reconstruct canonical normal forms for all count classes appearing for
    # n=3 (parties 1,1,1) and n=4 (parties 2,1,1).
    cases = []
    for n, parties, sizes in (
        (3, ((0,), (1,), (2,)), (1, 1, 1)),
        (4, ((0, 1), (2,), (3,)), (2, 1, 1)),
    ):
        seen = set()
        for L in stabilizer.enumerate_lagrangian_subspaces(n):
            c = stabilizer.tripartite_counts(L, parties, n)
            key = (c.g, c.e_AB, c.e_AC, c.e_BC)
            if key in seen:
                continue
            seen.add(key)
            cases.append((n, sizes, key, c))
    for n, sizes, key, c in cases:
        g, e_AB, e_AC, e_BC = key
        rec = stabilizer.reconstruct_normal_form(*sizes, g, e_AB, e_AC, e_BC)
        assert rec["basis"] == gf2.rref_basis(rec["basis"])
        assert stabilizer.is_lagrangian(rec["basis"], rec["n_qubits"])
        assert tuple(len(p) for p in rec["party_qubits"]) == sizes
        c2 = stabilizer.tripartite_counts(
            rec["basis"], rec["party_qubits"], rec["n_qubits"]
        )
        assert (c2.g,) + c2.e_tuple == key
        assert c2.s_tuple == c.s_tuple and c2.l_tuple == c.l_tuple
        # Support-size and exact Schmidt ranks from the actual state support.
        support = set(rec["support"])
        assert len(support) == 1 << (g + e_AB + e_AC + e_BC)
        for party_idx, qs in enumerate(rec["party_qubits"]):
            rr = stabilizer.support_flattening_rational_rank(
                rec["support"], qs, rec["n_qubits"]
            )
            assert rr == 1 << c2.s_tuple[party_idx]
        # Check phase convention: each canonical stabilizer generator fixes
        # every support word with phase +1.
        n_qubits = rec["n_qubits"]
        x_mask = (1 << n_qubits) - 1
        for row in rec["basis"]:
            x = row & x_mask
            z = row >> n_qubits
            for w in support:
                assert (w ^ x) in support
                assert ((z & w).bit_count() & 1) == 0


def test_local_clifford_invariance_and_n3_orbits():
    rng = random.Random(7)
    parties3 = ((0,), (1,), (2,))
    bases3 = stabilizer.enumerate_lagrangian_subspaces(3)
    # Full orbit reconstruction for all 135 three-qubit stabilizer spaces.
    by_counts = {}
    for L in bases3:
        c = stabilizer.tripartite_counts(L, parties3, 3)
        key = (c.g,) + c.e_tuple
        by_counts.setdefault(key, set()).add(L)
        L2 = stabilizer.random_local_clifford(L, parties3, 3, rng, rounds=4)
        c2 = stabilizer.tripartite_counts(L2, parties3, 3)
        assert (c2.g,) + c2.e_tuple + c2.s_tuple + c2.l_tuple == (
            (c.g,) + c.e_tuple + c.s_tuple + c.l_tuple
        )
    covered = set()
    for key, states in by_counts.items():
        g, e_AB, e_AC, e_BC = key
        rec = stabilizer.reconstruct_normal_form(1, 1, 1, g, e_AB, e_AC, e_BC)
        orb = stabilizer.local_clifford_orbit(rec["basis"], (1, 1, 1))
        assert orb == frozenset(states)
        assert covered.isdisjoint(orb)
        covered |= set(orb)
    assert len(covered) == len(bases3) == 135

    # Random local Clifford invariance on a sample at n=4.
    parties4 = ((0, 1), (2,), (3,))
    bases4 = stabilizer.enumerate_lagrangian_subspaces(4)
    for L in bases4[::37]:
        c = stabilizer.tripartite_counts(L, parties4, 4)
        L2 = stabilizer.random_local_clifford(L, parties4, 4, rng, rounds=6)
        c2 = stabilizer.tripartite_counts(L2, parties4, 4)
        assert (c2.g,) + c2.e_tuple + c2.s_tuple + c2.l_tuple == (
            (c.g,) + c.e_tuple + c.s_tuple + c.l_tuple
        )
    assert len(stabilizer.enumerate_local_symplectic_group(1)) == 6
    assert len(stabilizer.enumerate_local_symplectic_group(2)) == 720


def test_block_ranks_do_not_determine_g_counterexample():
    # GHZ^2 vs triangle of three EPR pairs, n_A=n_B=n_C=2.
    n = 6
    ghz_rows = []
    for c in range(2):
        a, b, cc = c, 2 + c, 4 + c
        ghz_rows.append((1 << a) | (1 << b) | (1 << cc))
        ghz_rows.append(((1 << a) | (1 << b)) << n)
        ghz_rows.append(((1 << b) | (1 << cc)) << n)
    L_ghz = gf2.rref_basis(ghz_rows)
    bell_rows = []
    for u, v in ((0, 2), (1, 4), (3, 5)):
        bell_rows.append((1 << u) | (1 << v))
        bell_rows.append(((1 << u) | (1 << v)) << n)
    L_bell = gf2.rref_basis(bell_rows)
    parties = ((0, 1), (2, 3), (4, 5))
    c_ghz = stabilizer.tripartite_counts(L_ghz, parties, n)
    c_bell = stabilizer.tripartite_counts(L_bell, parties, n)
    assert (c_ghz.g, c_ghz.e_tuple, c_ghz.s_tuple, c_ghz.l_tuple) == (
        2, (0, 0, 0), (2, 2, 2), (0, 0, 0)
    )
    assert (c_bell.g, c_bell.e_tuple, c_bell.s_tuple, c_bell.l_tuple) == (
        0, (1, 1, 1), (2, 2, 2), (0, 0, 0)
    )
    rank_ghz = matroids.pauli_block_rank_profile(L_ghz, parties, n)
    rank_bell = matroids.pauli_block_rank_profile(L_bell, parties, n)
    assert rank_ghz == rank_bell == {
        "A": 4, "B": 4, "C": 4, "AB": 6, "BC": 6, "CA": 6, "ABC": 6
    }
    # The full labeled matroid distinguishes them using a mixed X/Z subset.
    x_mask = (1 << n) - 1
    assert gf2.projection_dim(L_ghz, x_mask) == 2
    assert gf2.projection_dim(L_bell, x_mask) == 3


def test_naive_inclusion_exclusion_has_no_g_information():
    parties = ((0,), (1,), (2,))
    for L in stabilizer.enumerate_lagrangian_subspaces(3):
        c = stabilizer.tripartite_counts(L, parties, 3)
        ie = matroids.naive_inclusion_exclusion(L, parties, 3)
        # Inclusion-exclusion over U=L_hatA, V=L_hatB, W=L_hatC equals dim L
        # identically; g is the three-way defect dim L - dim(U+V+W).
        assert ie["inclusion_exclusion"] == 3
        assert matroids.intersection_formula_g(L, parties, 3) == c.g


# ---------------------------------------------------------------------------
# 4. Symbolic linear CA families: periodic ring, ordinary times, open interval
# ---------------------------------------------------------------------------


def test_periodic_gcd_rank_formula_and_power_of_two_family():
    for rule in (90, 102, 170):
        for t in range(1, 9):
            N = 3 * t
            map_rank = ca_families.map_rank(
                ca_families.periodic_map_rows(N, rule, t), N
            )
            assert map_rank == ca_families.periodic_rank_via_gcd(N, rule, t)
            assert map_rank == ca_families.periodic_rank_closed_N3t(rule, t)
        for t in (1, 2, 4, 8):
            c = ca_families.periodic_graph_counts(3 * t, t, rule)
            assert c.s_tuple == (2 * t, 2 * t, 2 * t)
            assert c.l_tuple == (0, 0, 0)
            if rule == 90:
                assert c.g == 2 * t and c.e_tuple == (0, 0, 0)
                assert ca_families.periodic_rank_closed_N3t(rule, t) == 2 * t
            else:
                assert c.g == 0 and c.e_tuple == (t, t, t)
                if rule == 102:
                    assert ca_families.periodic_rank_closed_N3t(rule, t) == 2 * t
                else:
                    assert ca_families.periodic_rank_closed_N3t(rule, t) == 3 * t


def test_periodic_gcd_formula_arbitrary_N_and_t():
    for rule in (90, 102, 170):
        for N in range(2, 11):
            for t in range(1, 5):
                map_rank = ca_families.map_rank(
                    ca_families.periodic_map_rows(N, rule, t), N
                )
                assert map_rank == ca_families.periodic_rank_via_gcd(N, rule, t)


def test_periodic_ordinary_times_counterexample_to_g_equals_2t():
    # Exact tables t=1..16: party cuts remain 2t for all three rules, but
    # Rule 90 g is not 2t for non-powers of two.
    expected_rule90_g = {
        1: 2, 2: 4, 3: 6, 4: 8, 5: 6, 6: 12, 7: 2, 8: 16,
        9: 6, 10: 12, 11: 6, 12: 24, 13: 6, 14: 4, 15: 6, 16: 32,
    }
    for t in range(1, 17):
        N = 3 * t
        c90 = ca_families.periodic_graph_counts(N, t, 90)
        c102 = ca_families.periodic_graph_counts(N, t, 102)
        c170 = ca_families.periodic_graph_counts(N, t, 170)
        assert c90.s_tuple == (2 * t, 2 * t, 2 * t)
        assert c102.s_tuple == (2 * t, 2 * t, 2 * t)
        assert c170.s_tuple == (2 * t, 2 * t, 2 * t)
        assert c90.g == expected_rule90_g[t]
        assert c90.e_tuple == (t - c90.g // 2,) * 3
        assert c102.g == 0 and c102.e_tuple == (t, t, t)
        assert c170.g == 0 and c170.e_tuple == (t, t, t)
        assert ca_families.periodic_rank_closed_N3t(90, t) == 3 * t - (
            1 << ca_families.v2(t)
        )
        assert ca_families.periodic_rank_closed_N3t(102, t) == 3 * t - (
            1 << ca_families.v2(t)
        )
    # Smallest counterexamples to g=2t for Rule 90 at ordinary times.
    assert ca_families.periodic_graph_counts(15, 5, 90).g == 6  # 2t=10
    assert ca_families.periodic_graph_counts(21, 7, 90).g == 2  # 2t=14


def test_open_interval_path_formula_and_counts():
    for N in range(1, 31):
        p = ca_families.path_charpoly(N)
        vx = 0
        while p and (p & 1) == 0:
            vx += 1
            p >>= 1
        assert vx == ca_families.path_charpoly_x_valuation(N)
    for t in range(1, 17):
        N = 3 * t
        for rule in (90, 102, 170):
            map_rank = ca_families.map_rank(
                ca_families.open_map_rows_rule(N, rule, t), N
            )
            assert map_rank == ca_families.open_rank_closed(N, rule, t)
        c90 = ca_families.open_graph_counts(N, t, 90)
        c102 = ca_families.open_graph_counts(N, t, 102)
        c170 = ca_families.open_graph_counts(N, t, 170)
        assert c90.s_tuple == (2 * t, 2 * t, 2 * t)
        assert c90.g == 2 * t and c90.e_tuple == (0, 0, 0)
        for c in (c102, c170):
            assert c.s_tuple == (t, 2 * t, t)
            assert c.g == 0 and c.e_tuple == (t, 0, t)
            assert c.l_tuple == (t, 0, t)
        assert ca_families.open_rank_closed(N, 90, t) == N - min(
            t, ca_families.path_charpoly_x_valuation(N)
        )
        assert ca_families.open_rank_closed(N, 102, t) == N
        assert ca_families.open_rank_closed(N, 170, t) == 2 * t


def test_all_linear_maps_on_three_cells_enumeration():
    classes = {}
    for f in range(512):
        rows = []
        for i in range(3):
            r = 0
            for j in range(3):
                if (f >> (3 * i + j)) & 1:
                    r |= 1 << j
            rows.append(r)
        c = ca_families.graph_state_counts(rows, 3)
        key = (c.s_tuple, c.g, c.e_tuple, c.l_tuple)
        classes[key] = classes.get(key, 0) + 1
    assert len(classes) == 16
    assert classes[((2, 2, 2), 2, (0, 0, 0), (0, 0, 0))] == 32
    assert classes[((2, 2, 2), 0, (1, 1, 1), (0, 0, 0))] == 112
