#!/usr/bin/env python3
"""Exact verification tests for the H2 CSM foundation toy artifacts.

Run from this directory:  python3 -m pytest -q test_csm_foundation.py
(or plain `python3 test_csm_foundation.py` for a stdlib-only run).
"""

import json
import os
import sys
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import csm_foundation as C  # noqa: E402

RAWPATH = os.path.join(HERE, "data", "raw.json")


# --------------------------------------------------------------------------
# exact helpers
# --------------------------------------------------------------------------
def rat_pow(r, e):
    r = F(r)
    if e >= 0:
        return F(r.numerator ** e, r.denominator ** e)
    return F(r.denominator ** (-e), r.numerator ** (-e))


def log_identity_holds(terms, q, R):
    """Exact test of sum_i c_i ln(r_i) == q ln(R) via clearing denominators.

    terms: iterable of (coeff Fraction, ratio Fraction); q, R Fractions.
    Raise both sides to a common integer denominator and compare rational products.
    """
    terms = list(terms)
    den = F(q).denominator
    for c, _ in terms:
        d = F(c).denominator
        den = den * d // _gcd(den, d)
    lhs = F(1)
    for c, r in terms:
        e = int(F(c) * den)
        assert F(c) * den == e
        lhs *= rat_pow(r, e)
    e2 = int(F(q) * den)
    assert F(q) * den == e2
    rhs = rat_pow(R, e2)
    return lhs == rhs


def _gcd(a, b):
    while b:
        a, b = b, a % b
    return abs(a)


def parse_terms(raw_terms):
    return [(F(t["coeff"]), F(t["ratio"])) for t in raw_terms]


def to_fracs(rows):
    if isinstance(rows[0], list):
        return [[F(x) for x in r] for r in rows]
    return [F(x) for x in rows]


# --------------------------------------------------------------------------
# worlds (identical to csm_foundation.main)
# --------------------------------------------------------------------------
D = {
    (0, 1): F(4), (1, 0): F(1),
    (1, 2): F(1), (2, 1): F(9),
    (2, 0): F(1), (0, 2): F(9),
}
R1 = {
    (0, 1): F(2), (1, 0): F(2),
    (1, 2): F(3), (2, 1): F(3),
    (2, 0): F(3), (0, 2): F(3),
}
R2 = {
    (0, 1): F(4), (1, 0): F(1),
    (1, 2): F(1), (2, 1): F(9),
    (2, 0): F(9, 2), (0, 2): F(2),
}
R2b = {
    (0, 1): F(18), (1, 0): F(2, 9),
    (1, 2): F(1), (2, 1): F(9),
    (2, 0): F(1), (0, 2): F(9),
}
N = {
    (0, 1): F(4), (1, 0): F(1),
    (1, 2): F(4), (2, 1): F(1),
    (2, 0): F(4), (0, 2): F(1),
}
E = {(i, j): F({0: 1, 1: 9, 2: 4}[j]) for i in range(3) for j in range(3) if i != j}
S2 = {(0, 1): F(4), (1, 0): F(1)}


def stats(rates, n):
    W = C.rate_matrix(rates, n)
    pj = C.stationary(W, "jump")
    pc = C.stationary(W, "ctmc")
    return W, pj, pc


# --------------------------------------------------------------------------
# exact model checks
# --------------------------------------------------------------------------
def test_D_stationary_currents_and_affinity():
    W, pj, pc = stats(D, 3)
    assert pj == [F(13, 55), F(2, 5), F(4, 11)]
    assert pc == [F(1, 14), F(11, 14), F(1, 7)]
    assert sum(pj) == 1 and sum(pc) == 1
    assert C.cycle_ratio(W, [0, 1, 2]) == F(4, 81)
    for measure, pi, expected in (
        ("jump", pj, F(7, 55)),
        ("ctmc", pc, F(1, 2)),
    ):
        J = C.currents(W, pi, measure)
        # one directed 3-cycle: J_01 = J_12 = J_20 = -m, J_10 = J_21 = J_02 = m
        m = expected
        assert J[0][1] == -m and J[1][2] == -m and J[2][0] == -1 * m
        assert J[1][0] == m and J[2][1] == m and J[0][2] == m
        # divergence-free at every state (Kirchhoff)
        for i in range(3):
            assert sum(J[i][j] for j in range(3)) == 0


def test_D_epr_exact_identities():
    W, pj, pc = stats(D, 3)
    for measure, pi, q in (("jump", pj, F(7, 55)), ("ctmc", pc, F(1, 2))):
        terms = C.epr_terms(W, pi, measure)
        assert terms, measure
        # sigma = q * ln(81/4) exactly
        assert log_identity_holds(terms, q, F(81, 4))
        # and the cycle certificate agrees exactly
        J = C.currents(W, pi, measure)
        cert_terms = [(J[0][1], C.cycle_ratio(W, [0, 1, 2]))]
        assert log_identity_holds(cert_terms, q, F(81, 4))
        # all coefficients are nonzero rational; ratio > 1 so sigma > 0 exactly
        assert all(c != 0 for c, _ in terms)


def test_N_homogeneous_circulation_exact():
    W, pj, pc = stats(N, 3)
    assert pj == [F(1, 3)] * 3 and pc == [F(1, 3)] * 3
    assert C.cycle_ratio(W, [0, 1, 2]) == F(64)
    # EPR: jump = (6/5) ln 2 ; ctmc = 6 ln 2
    assert log_identity_holds(C.epr_terms(W, pj, "jump"), F(6, 5), F(2))
    assert log_identity_holds(C.epr_terms(W, pc, "ctmc"), F(6), F(2))
    aut = C.automorphisms(W)
    assert len(aut) == 3
    assert {p[0] for p in aut} == {0, 1, 2}  # transitive


def test_equilibrium_and_quench_references():
    for rates in (R1, R2, R2b, E, S2):
        n = 2 if rates is S2 else 3
        W, pj, pc = stats(rates, n)
        for measure, pi in (("jump", pj), ("ctmc", pc)):
            J = C.currents(W, pi, measure)
            assert all(J[i][j] == 0 for i in range(n) for j in range(n))
            assert C.epr_terms(W, pi, measure) == []
        if n == 3:
            assert C.cycle_ratio(W, [0, 1, 2]) == F(1)
    # exact reference distributions
    assert stats(R1, 3)[1] == [F(5, 16), F(5, 16), F(3, 8)]
    assert stats(R1, 3)[2] == [F(1, 3)] * 3
    assert stats(R2, 3)[1] == [F(3, 10), F(2, 5), F(3, 10)]
    assert stats(R2, 3)[2] == [F(9, 49), F(36, 49), F(4, 49)]
    assert stats(R2b, 3)[1] == [F(1, 8), F(11, 24), F(5, 12)]
    assert stats(R2b, 3)[2] == [F(1, 91), F(81, 91), F(9, 91)]
    assert stats(E, 3)[2] == [F(1, 14), F(9, 14), F(2, 7)]
    assert stats(S2, 2)[2] == [F(1, 5), F(4, 5)]


def test_committor_exact():
    WD = C.rate_matrix(D, 3)
    WR2 = C.rate_matrix(R2, 3)
    WR2b = C.rate_matrix(R2b, 3)
    assert C.committor_target_before(WD, {1}, {0}) == [F(0), F(1), F(9, 10)]
    assert C.committor_target_before(WR2, {1}, {0}) == [F(0), F(1), F(2, 3)]
    assert C.committor_target_before(WR2b, {1}, {0}) == [F(0), F(1), F(9, 10)]


def test_measure_and_reference_dependence():
    _, pjD, pcD = stats(D, 3)
    _, pjR2, pcR2 = stats(R2, 3)
    # jump-measure state-1 occupancy identical under D and R2; time measure differs
    assert pjD[1] == pjR2[1] == F(2, 5)
    assert pcD[1] == F(11, 14)
    assert pcR2[1] == F(36, 49)
    assert pcD[1] != pcR2[1]
    # tree-preserving quench is tree dependent
    _, _, pcR2b = stats(R2b, 3)
    assert pcR2b[1] == F(81, 91)
    # all-pair geometric reference has uniform time measure for every graph
    assert stats(R1, 3)[2] == [F(1, 3)] * 3


def test_static_crystal_beats_driven_occupancy():
    _, pjS, pcS = stats(S2, 2)
    _, pjD, pcD = stats(D, 3)
    assert pcS[1] == F(4, 5) > pcD[1] == F(11, 14)
    assert pjS[1] == F(1, 2) > pjD[1] == F(2, 5)
    # and the crystal has zero EPR/current (frozen potential state)
    WS = C.rate_matrix(S2, 2)
    for measure, pi in (("jump", pjS), ("ctmc", pcS)):
        assert C.currents(WS, pi, measure)[0][1] == 0
        assert C.epr_terms(WS, pi, measure) == []


def test_positive_epr_but_transitive_aut_control():
    _, _, pcN = stats(N, 3)
    WN = C.rate_matrix(N, 3)
    assert pcN == [F(1, 3)] * 3
    assert C.epr_terms(WN, pcN, "ctmc")
    assert len(C.automorphisms(WN)) == 3
    WD = C.rate_matrix(D, 3)
    assert len(C.automorphisms(WD)) == 1  # D is fully differentiated


def test_time_reversal_stationary_snapshot():
    Ws, piD = C.time_reverse_ctmc(D, 3)
    pj_orig = C.stationary(C.rate_matrix(D, 3), "jump")
    pj_star = C.stationary(Ws, "jump")
    pc_star = C.stationary(Ws, "ctmc")
    assert piD == [F(1, 14), F(11, 14), F(1, 7)]
    assert pc_star == piD
    assert pj_star == pj_orig
    # affinity inverted, currents reversed
    assert C.cycle_ratio(C.rate_matrix(D, 3), [0, 1, 2]) == F(4, 81)
    assert C.cycle_ratio(Ws, [0, 1, 2]) == F(81, 4)
    for measure, pi in (("jump", pj_orig), ("ctmc", piD)):
        Jo = C.currents(C.rate_matrix(D, 3), pi, measure)
        Js = C.currents(Ws, pi, measure)
        for i in range(3):
            for j in range(3):
                assert Jo[i][j] == -Js[i][j]


def test_mfpt_and_absorption_exact():
    W = C.rate_matrix(D, 3)
    assert C.mfpt_jump(W, 0) == [F(0), F(30, 11), F(38, 11)]
    assert C.mfpt_jump(W, 1) == [F(20, 11), F(0), F(13, 11)]
    assert C.mfpt_jump(W, 2) == [F(17, 11), F(39, 22), F(0)]
    for eps in (F(1, 100), F(1, 10), F(1), F(10)):
        # death from raw state 0: D longer than R2 for every tested eps
        d0 = C.absorbing_mfpt(D, 3, 0, eps)[1]
        r0 = C.absorbing_mfpt(R2, 3, 0, eps)[1]
        assert d0 == F(41, 11) + F(55) / eps
        assert r0 == F(13, 4) + F(20) / eps
        assert d0 > r0
        # death from damaged state 2: D shorter than R2 for every tested eps
        d2 = C.absorbing_mfpt(D, 3, 2, eps)[1]
        r2 = C.absorbing_mfpt(R2, 3, 2, eps)[1]
        assert d2 == F(61, 22) + F(55, 2) / eps
        assert r2 == F(13, 4) + F(45) / eps
        assert d2 < r2


def test_two_state_grid_all_reversible():
    grid = [1, 2, 3, 4, 5, 6, 8, 9, 12, 16]
    total = 0
    for a in grid:
        for b in grid:
            total += 1
            W = C.rate_matrix({(0, 1): a, (1, 0): b}, 2)
            for measure in ("jump", "ctmc"):
                pi = C.stationary(W, measure)
                J = C.currents(W, pi, measure)
                assert J[0][1] == 0 and J[1][0] == 0
                assert C.epr_terms(W, pi, measure) == []
    assert total == 100


def test_three_state_enumeration_counts():
    grid = [1, 2, 4, 9]
    total = 0
    nonzero = 0
    zero_current = 0
    zero_aff = 0
    zero_aff_nonzero_current = 0
    transitive = 0
    nontransitive = 0
    for a, ap, b, bp, c, cp in C.product(grid, repeat=6):
        total += 1
        rates = {(0, 1): a, (1, 0): ap, (1, 2): b, (2, 1): bp,
                 (2, 0): c, (0, 2): cp}
        W = C.rate_matrix(rates, 3)
        pi = C.stationary(W, "jump")
        J = C.currents(W, pi, "jump")
        if C.cycle_ratio(W, [0, 1, 2]) == 1:
            zero_aff += 1
            if any(J[i][j] != 0 for i in range(3) for j in range(3)):
                zero_aff_nonzero_current += 1
            continue
        nonzero += 1
        if all(J[i][j] == 0 for i in range(3) for j in range(3)):
            zero_current += 1
        aut = C.automorphisms(W)
        if len({perm[0] for perm in aut}) == 3:
            transitive += 1
        else:
            nontransitive += 1
    assert total == 4096
    assert nonzero == 3756
    assert zero_aff == 340
    assert zero_current == 0
    assert zero_aff_nonzero_current == 0
    assert transitive == 12
    assert nontransitive == 3744


def test_lumpability_witness_and_raw_manifest():
    WD = C.rate_matrix(D, 3)
    PD = C.jump_matrix(WD)
    # class {0,2} -> class {1}: outflows differ (4/13 vs 9/10)
    assert PD[0][1] == F(4, 13)
    assert PD[2][1] == F(9, 10)
    assert PD[0][1] != PD[2][1]
    # class {0,2} -> class {0,2}: outflows differ (9/13 vs 1/10)
    assert PD[0][2] == F(9, 13)
    assert PD[2][0] == F(1, 10)
    lw = C.lumpability_witness(PD, [[0, 2], [1]])
    assert lw["lumpable"] is False
    # committed raw.json agrees with recomputation on key entries
    if os.path.exists(RAWPATH):
        raw = json.load(open(RAWPATH))
        assert raw["worlds"]["D_driven"]["pi_jump"] == ["13/55", "2/5", "4/11"]
        assert raw["worlds"]["D_driven"]["pi_ctmc"] == ["1/14", "11/14", "1/7"]
        assert raw["worlds"]["R2_tree_quench"]["pi_ctmc"] == ["9/49", "36/49", "4/49"]
        assert raw["worlds"]["N_homogeneous_driven"]["pi_ctmc"] == ["1/3", "1/3", "1/3"]
        assert raw["worlds"]["S_crystal2"]["pi_ctmc"] == ["1/5", "4/5"]
        assert raw["comparisons"]["committor_hit1_before0"]["D"] == ["0", "1", "9/10"]
        assert raw["minimality"]["two_state_grid"]["all_zero_stationary_current"] == 100
        assert raw["minimality"]["three_state_single_cycle_grid"]["nonzero_affinity"] == 3756
        # exact EPR identity from committed terms
        terms = parse_terms(raw["worlds"]["D_driven"]["epr_terms_jump"])
        assert log_identity_holds(terms, F(7, 55), F(81, 4))
        terms_c = parse_terms(raw["worlds"]["D_driven"]["epr_terms_ctmc"])
        assert log_identity_holds(terms_c, F(1, 2), F(81, 4))
        terms_n = parse_terms(raw["worlds"]["N_homogeneous_driven"]["epr_terms_jump"])
        assert log_identity_holds(terms_n, F(6, 5), F(2))


if __name__ == "__main__":
    names = [n for n in sorted(globals()) if n.startswith("test_")]
    for nm in names:
        globals()[nm]()
        print("ok", nm)
    print(f"{len(names)} tests passed (stdlib runner)")
