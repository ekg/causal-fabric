#!/usr/bin/env python3
"""Exact toy artifacts for Round 2 Program H, H2 competing foundation.

Foundation: Current-Supported Maintenance (CSM), a thermodynamic / steady-current
operational foundation for sustained organization.  Everything below is exact
rational arithmetic (fractions.Fraction).  Floats appear only in *_display
fields and are never used to establish a claim.

No physical, quantum or gravitational lift is claimed.  The finite worlds are
calibration / counterexample witnesses, not empirical models.

Run:  python3 csm_foundation.py            (writes data/raw.json)
"""

from fractions import Fraction as F
from itertools import permutations, product
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "data", "raw.json")


# --------------------------------------------------------------------------
# exact rational linear algebra
# --------------------------------------------------------------------------
def solve(A, b):
    """Solve A x = b over Q by Gauss-Jordan.  A is n x m (m <= n), full column rank."""
    n = len(A)
    m = len(A[0])
    aug = [list(A[i]) + [F(b[i])] for i in range(n)]
    row = 0
    piv = []
    for col in range(m):
        p = None
        for r in range(row, n):
            if aug[r][col] != 0:
                p = r
                break
        if p is None:
            continue
        aug[row], aug[p] = aug[p], aug[row]
        pv = aug[row][col]
        aug[row] = [x / pv for x in aug[row]]
        for r in range(n):
            if r != row and aug[r][col] != 0:
                fac = aug[r][col]
                aug[r] = [x - fac * y for x, y in zip(aug[r], aug[row])]
        piv.append(col)
        row += 1
        if row == n:
            break
    for r in range(row, n):
        if all(aug[r][c] == 0 for c in range(m)) and aug[r][m] != 0:
            raise ValueError("inconsistent linear system")
    if len(piv) != m:
        raise ValueError("underdetermined linear system")
    x = [F(0)] * m
    for r, c in enumerate(piv):
        x[c] = aug[r][m]
    return x


# --------------------------------------------------------------------------
# world construction and exact observables
# --------------------------------------------------------------------------
def rate_matrix(rates, n):
    W = [[F(0)] * n for _ in range(n)]
    for (i, j), w in rates.items():
        W[i][j] += F(w)
    return W


def exit_rates(W):
    n = len(W)
    return [sum(W[i][j] for j in range(n) if j != i) for i in range(n)]


def jump_matrix(W):
    n = len(W)
    k = exit_rates(W)
    P = [[F(0)] * n for _ in range(n)]
    for i in range(n):
        if k[i] == 0:
            continue  # absorbing state: no jumps out
        for j in range(n):
            if i != j:
                P[i][j] = W[i][j] / k[i]
    return P


def stationary(W, measure):
    """Stationary law under the declared measure: 'ctmc' (time occupancy) or 'jump' (event counts)."""
    n = len(W)
    if measure not in ("ctmc", "jump"):
        raise ValueError(measure)
    if measure == "ctmc":
        k = exit_rates(W)
        A = [[F(0)] * n for _ in range(n)]
        for r in range(n):
            for c in range(n):
                if r == c:
                    A[r][c] = -k[c]
                else:
                    A[r][c] = W[c][r]
    else:
        P = jump_matrix(W)
        A = [[P[c][r] - (F(1) if r == c else F(0)) for c in range(n)] for r in range(n)]
    # replace last balance equation by normalisation
    A[-1] = [F(1)] * n
    b = [F(0)] * (n - 1) + [F(1)]
    pi = solve(A, b)
    # exact verification: zero balance for all rows
    if measure == "ctmc":
        k = exit_rates(W)
        for i in range(n):
            lhs = -k[i] * pi[i] + sum(pi[j] * W[j][i] for j in range(n) if j != i)
            assert lhs == 0, ("stationary ctmc check", i, lhs)
    else:
        P = jump_matrix(W)
        for i in range(n):
            lhs = pi[i] - sum(pi[j] * P[j][i] for j in range(n))
            assert lhs == 0, ("stationary jump check", i, lhs)
    return pi


def dynamics(W, pi, measure):
    """Return (M, J) where M is the transition matrix under the measure and J_ij = pi_i M_ij - pi_j M_ji."""
    n = len(W)
    M = W if measure == "ctmc" else jump_matrix(W)
    J = [[F(0)] * n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            if i != j:
                J[i][j] = pi[i] * M[i][j] - pi[j] * M[j][i]
    return M, J


def epr_terms(W, pi, measure):
    """Exact edge entropy-production decomposition sigma = sum_{i<j} J_ij ln(ratio_ij).

    Returns list of [coeff (Fraction), ratio (Fraction)] plus exact sign data.
    Valid for ctmc and jump measures (cycle affinities identical; ratios differ by pi).
    """
    n = len(W)
    M, J = dynamics(W, pi, measure)
    terms = []
    for i in range(n):
        for j in range(i + 1, n):
            if M[i][j] > 0 and M[j][i] > 0:
                ratio = pi[i] * M[i][j] / (pi[j] * M[j][i])
                if ratio != 1:
                    terms.append([J[i][j], ratio])
    return terms


def cycle_ratio(W, cycle):
    """Product of forward rates / product of reverse rates along a simple directed cycle."""
    num = F(1)
    den = F(1)
    L = len(cycle)
    for t in range(L):
        a = cycle[t]
        b = cycle[(t + 1) % L]
        num *= W[a][b]
        den *= W[b][a]
    return num / den


def currents(W, pi, measure):
    _, J = dynamics(W, pi, measure)
    return J


def mfpt_jump(W, target):
    """Expected number of events (jumps) to hit `target` from each state."""
    n = len(W)
    P = jump_matrix(W)
    idx = [i for i in range(n) if i != target]
    A = [[F(0)] * len(idx) for _ in range(len(idx))]
    b = [F(1)] * len(idx)
    for r, i in enumerate(idx):
        A[r][r] += F(1)
        for c, j in enumerate(idx):
            A[r][c] -= P[i][j]
    sol = solve(A, b)
    out = [F(0)] * n
    for r, i in enumerate(idx):
        out[i] = sol[r]
    return out


def committor_target_before(W, target, rival):
    """P(hit `target` before `rival`), starting from each state.  target/rival disjoint nonempty."""
    n = len(W)
    P = jump_matrix(W)
    free = [i for i in range(n) if i not in target and i not in rival]
    A = [[F(0)] * len(free) for _ in range(len(free))]
    b = [F(0)] * len(free)
    for r, i in enumerate(free):
        A[r][r] += F(1)
        for c, j in enumerate(free):
            A[r][c] -= P[i][j]
        for j in range(n):
            if j in target:
                b[r] += P[i][j]
    sol = solve(A, b) if free else []
    out = [None] * n
    for i in target:
        out[i] = F(1)
    for i in rival:
        out[i] = F(0)
    for r, i in enumerate(free):
        out[i] = sol[r]
    return out


def absorbing_mfpt(rates, n, dead_from, eps):
    """Add absorbing state n, reached from dead_from at rate eps.  Return expected jumps to absorption."""
    W = rate_matrix(rates, n + 1)
    W[dead_from][n] += F(eps)
    m = mfpt_jump(W, n)
    return m[:n]


def automorphisms(W):
    n = len(W)
    out = []
    for perm in permutations(range(n)):
        ok = True
        for i in range(n):
            for j in range(n):
                if W[perm[i]][perm[j]] != W[i][j]:
                    ok = False
                    break
            if not ok:
                break
        if ok:
            out.append(list(perm))
    return out


def time_reverse_ctmc(rates, n):
    """Time-reversed CTMC rates w*_ij = pi_j w_ji / pi_i using the ctmc stationary law."""
    W = rate_matrix(rates, n)
    pi = stationary(W, "ctmc")
    Ws = [[F(0)] * n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            if i != j:
                Ws[i][j] = pi[j] * W[j][i] / pi[i]
    return Ws, pi


def lumpability_witness(P, classes):
    """Strong-lumpability check for a jump matrix P: within a class, class-level outflow must be constant.

    Returns dict with witness when not lumpable.
    """
    n = len(P)
    out = {"lumpable": True, "witness": None, "class_outflows": {}}
    for ci, C in enumerate(classes):
        for cj, D in enumerate(classes):
            vals = []
            for x in C:
                vals.append(sum(P[x][y] for y in D if y != x))
            out["class_outflows"][f"{ci}->{cj}"] = [str(v) for v in vals]
            if len(set(vals)) > 1 and out["witness"] is None:
                out["lumpable"] = False
                x0 = C[0]
                x1 = C[1]
                out["witness"] = {
                    "from_class": ci,
                    "to_class": cj,
                    "states": [x0, x1],
                    "outflow": [str(vals[0]), str(vals[1])],
                }
    return out


# --------------------------------------------------------------------------
# formatting
# --------------------------------------------------------------------------
def S(x):
    """Exact rational to string; integers without denominator."""
    x = F(x)
    return str(x.numerator) if x.denominator == 1 else f"{x.numerator}/{x.denominator}"


def SL(xs):
    return [S(x) for x in xs]


def fl(x):
    return float(F(x))


def rate_dict(rates, n):
    out = {}
    for i in range(n):
        for j in range(n):
            if (i, j) in rates:
                out[f"{i}->{j}"] = S(rates[(i, j)])
    return out


def analyze_world(name, rates, n, cycles=None, dead_from=None, eps=1):
    W = rate_matrix(rates, n)
    P = jump_matrix(W)
    k = exit_rates(W)
    pj = stationary(W, "jump")
    pc = stationary(W, "ctmc")
    res = {
        "name": name,
        "n": n,
        "rates": rate_dict(rates, n),
        "exit_rates": SL(k),
        "pi_jump": SL(pj),
        "pi_ctmc": SL(pc),
        "pi_jump_display": [round(fl(x), 12) for x in pj],
        "pi_ctmc_display": [round(fl(x), 12) for x in pc],
    }
    for measure, pi in (("jump", pj), ("ctmc", pc)):
        M, J = dynamics(W, pi, measure)
        res[f"J_{measure}"] = [[S(J[i][j]) for j in range(n)] for i in range(n)]
        terms = epr_terms(W, pi, measure)
        res[f"epr_terms_{measure}"] = [
            {"coeff": S(c), "ratio": S(r)} for c, r in terms
        ]
        # display value only
        val = sum(fl(c) * math.log(fl(r)) for c, r in terms)
        res[f"epr_display_{measure}"] = round(val, 12)
        # single-cycle exact certificate sigma = J_cycle * ln(cycle ratio)
        if cycles and len(cycles) == 1:
            cyc = cycles[0]
            a, b = cyc[0], cyc[1]
            res[f"epr_cycle_certificate_{measure}"] = {
                "current_on_first_edge": S(J[a][b]),
                "cycle_forward_over_reverse": S(cycle_ratio(W, cyc)),
            }
    # cycles
    if cycles:
        res["cycle_ratios"] = {}
        for cyc in cycles:
            r = cycle_ratio(W, cyc)
            res["cycle_ratios"]["-".join(map(str, cyc))] = {
                "forward_over_reverse": S(r),
                "nonzero_affinity": r != 1,
                "affinity_display": round(math.log(fl(r)), 12),
            }
    res["automorphisms"] = automorphisms(W)
    res["aut_size"] = len(res["automorphisms"])
    res["aut_transitive"] = (
        len({perm[0] for perm in res["automorphisms"]}) == n
    )
    # MFPT (jump measure, clock-free)
    res["mfpt_jump_to"] = {}
    for t in range(n):
        res["mfpt_jump_to"][str(t)] = SL(mfpt_jump(W, t))
    if dead_from is not None and n == 3:
        res["absorption_mfpt_from_state1"] = S(
            absorbing_mfpt(rates, n, dead_from, eps)[1]
        )
    return res, W, P, pj, pc


def main():
    out = {
        "meta": {
            "program": "Round 2 Program H (H2 competing foundation)",
            "foundation": "Current-Supported Maintenance (CSM) -- thermodynamic / steady-current",
            "arithmetic": "exact rationals (fractions.Fraction); floats only in *_display",
            "date": "2026-12-31",
            "no_physical_claim": True,
        },
        "worlds": {},
        "minimality": {},
        "comparisons": {},
        "counterexamples": {},
    }

    # ------------------------------------------------------------------
    # worlds (state labels: 0=raw, 1=organized, 2=damaged for 3-state D/R2)
    # ------------------------------------------------------------------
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
    # alternative tree-preserving chord quench: tree edges (0,2),(1,2); chord (0,1)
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
    # equilibrium 3-state control: rows have values (1,9,4) at targets (0,1,2); detailed balance
    E = {(i, j): F({0: 1, 1: 9, 2: 4}[j]) for i in range(3) for j in range(3) if i != j}
    S2 = {(0, 1): F(4), (1, 0): F(1)}

    cyc3 = [[0, 1, 2]]
    for nm, r in (("D_driven", D), ("R1_allpair_geom", R1), ("R2_tree_quench",
                                                               R2), ("R2b_tree_quench",
                                                                     R2b),
                  ("N_homogeneous_driven", N), ("E_equilibrium3", E)):
        res, W, P, pj, pc = analyze_world(nm, r, 3, cycles=cyc3)
        out["worlds"][nm] = res

    # 2-state static crystal
    res2, W2, P2, pj2, pc2 = analyze_world("S_crystal2", S2, 2)
    out["worlds"]["S_crystal2"] = res2

    # time reversal of D under ctmc stationary law
    Ws, piD = time_reverse_ctmc(D, 3)
    Dstar_rates = {(i, j): Ws[i][j] for i in range(3) for j in range(3) if i != j}
    resds, Wds, Pds, pjds, pcds = analyze_world("D_star_time_reversed", Dstar_rates, 3,
                                                cycles=cyc3)
    out["worlds"]["D_star_time_reversed"] = resds

    # committors for damage -> organized before raw
    WD = rate_matrix(D, 3)
    WR2 = rate_matrix(R2, 3)
    WR2b = rate_matrix(R2b, 3)
    qD = committor_target_before(WD, {1}, {0})
    qR2 = committor_target_before(WR2, {1}, {0})
    qR2b = committor_target_before(WR2b, {1}, {0})
    out["comparisons"]["committor_hit1_before0"] = {
        "D": SL(qD),
        "R2": SL(qR2),
        "R2b": SL(qR2b),
        "reading": "from damaged state 2, P(hit organized state 1 before raw state 0)",
    }

    # clock-free expected jumps to absorption (eps = 1) for vulnerable role 0 or 2
    out["comparisons"]["absorption_eps1"] = {}
    for dead_from in (0, 2):
        out["comparisons"]["absorption_eps1"][f"dead_from_{dead_from}"] = {
            "D": SL(absorbing_mfpt(D, 3, dead_from, 1)),
            "R2": SL(absorbing_mfpt(R2, 3, dead_from, 1)),
            "R1": SL(absorbing_mfpt(R1, 3, dead_from, 1)),
        }
    # symbolic-in-eps coefficient check at eps=1/100 and eps=10 (all exact)
    out["comparisons"]["absorption_eps_grid"] = {}
    for eps in (F(1, 100), F(1, 10), F(1), F(10)):
        row = {}
        for dead_from in (0, 2):
            row[f"dead_from_{dead_from}"] = {
                "D_from_state1": S(absorbing_mfpt(D, 3, dead_from, eps)[1]),
                "R2_from_state1": S(absorbing_mfpt(R2, 3, dead_from, eps)[1]),
            }
        out["comparisons"]["absorption_eps_grid"][S(eps)] = row

    # strong lumpability of the binary observer o(x)=1{x==1} on D
    PD = jump_matrix(WD)
    out["comparisons"]["binary_observer_lumpability_D"] = lumpability_witness(
        PD, [[0, 2], [1]]
    )
    pjD = stationary(WD, "jump")
    pcD = stationary(WD, "ctmc")
    out["comparisons"]["binary_observer_stationary"] = {
        "pi_jump_class1": S(sum(pjD[x] for x in (1,))),
        "pi_ctmc_class1": S(sum(pcD[x] for x in (1,))),
        "pi_jump_class1_display": round(fl(sum(pjD[x] for x in (1,))), 12),
        "pi_ctmc_class1_display": round(fl(sum(pcD[x] for x in (1,))), 12),
    }

    # ------------------------------------------------------------------
    # minimality: exhaustive 2-state grid and 3-state single-cycle grid
    # ------------------------------------------------------------------
    grid2 = [1, 2, 3, 4, 5, 6, 8, 9, 12, 16]
    n2_total = 0
    n2_zero_current = 0
    n2_zero_epr = 0
    for a, b in product(grid2, repeat=2):
        n2_total += 1
        W = rate_matrix({(0, 1): a, (1, 0): b}, 2)
        pi = stationary(W, "jump")
        J = currents(W, pi, "jump")
        terms = epr_terms(W, pi, "jump")
        if J[0][1] == 0 and J[1][0] == 0:
            n2_zero_current += 1
        if all(c == 0 or r == 1 for c, r in terms):
            n2_zero_epr += 1
    out["minimality"]["two_state_grid"] = {
        "rate_grid": grid2,
        "total": n2_total,
        "all_zero_stationary_current": n2_zero_current,
        "all_zero_epr": n2_zero_epr,
    }

    grid3 = [1, 2, 4, 9]
    n3_total = 0
    n3_nonzero_aff = 0
    n3_nonzero_aff_zero_current = 0
    n3_zero_aff = 0
    n3_zero_aff_nonzero_current = 0
    n3_nonzero_aff_transitive_aut = 0
    n3_nonzero_aff_nontransitive_aut = 0
    for a, ap, b, bp, c, cp in product(grid3, repeat=6):
        n3_total += 1
        rates = {(0, 1): a, (1, 0): ap, (1, 2): b, (2, 1): bp,
                 (2, 0): c, (0, 2): cp}
        W = rate_matrix(rates, 3)
        r = cycle_ratio(W, [0, 1, 2])
        if r == 1:
            n3_zero_aff += 1
            pi = stationary(W, "jump")
            J = currents(W, pi, "jump")
            if any(J[i][j] != 0 for i in range(3) for j in range(3)):
                n3_zero_aff_nonzero_current += 1
            continue
        n3_nonzero_aff += 1
        pi = stationary(W, "jump")
        J = currents(W, pi, "jump")
        if all(J[i][j] == 0 for i in range(3) for j in range(3)):
            n3_nonzero_aff_zero_current += 1
        aut = automorphisms(W)
        trans = len({perm[0] for perm in aut}) == 3
        if trans:
            n3_nonzero_aff_transitive_aut += 1
        else:
            n3_nonzero_aff_nontransitive_aut += 1
    out["minimality"]["three_state_single_cycle_grid"] = {
        "rate_grid": grid3,
        "total": n3_total,
        "nonzero_affinity": n3_nonzero_aff,
        "zero_affinity": n3_zero_aff,
        "nonzero_affinity_but_zero_current": n3_nonzero_aff_zero_current,
        "zero_affinity_but_nonzero_current": n3_zero_aff_nonzero_current,
        "nonzero_affinity_transitive_automorphism": n3_nonzero_aff_transitive_aut,
        "nonzero_affinity_nontransitive_automorphism": n3_nonzero_aff_nontransitive_aut,
    }

    # ------------------------------------------------------------------
    # explicit cost comparisons / counterexample summaries (exact strings)
    # ------------------------------------------------------------------
    out["counterexamples"] = {
        "C1_static_beats_driven_occupancy": {
            "S_crystal2_pi_ctmc_state1": out["worlds"]["S_crystal2"]["pi_ctmc"][1],
            "D_driven_pi_ctmc_state1": out["worlds"]["D_driven"]["pi_ctmc"][1],
            "S_crystal2_pi_jump_state1": out["worlds"]["S_crystal2"]["pi_jump"][1],
            "D_driven_pi_jump_state1": out["worlds"]["D_driven"]["pi_jump"][1],
            "S_crystal2_EPR": out["worlds"]["S_crystal2"]["epr_display_ctmc"],
            "D_driven_EPR_display": out["worlds"]["D_driven"]["epr_display_ctmc"],
        },
        "C2_positive_EPR_without_differentiation": {
            "N_homogeneous_aut_size": out["worlds"]["N_homogeneous_driven"]["aut_size"],
            "N_homogeneous_aut_transitive": out["worlds"]["N_homogeneous_driven"]["aut_transitive"],
            "N_homogeneous_pi_ctmc": out["worlds"]["N_homogeneous_driven"]["pi_ctmc"],
            "N_homogeneous_EPR_display": out["worlds"]["N_homogeneous_driven"]["epr_display_ctmc"],
            "D_aut_transitive": out["worlds"]["D_driven"]["aut_transitive"],
        },
        "C3_reference_dependence": {
            "R1_pi_ctmc": out["worlds"]["R1_allpair_geom"]["pi_ctmc"],
            "R2_pi_ctmc": out["worlds"]["R2_tree_quench"]["pi_ctmc"],
            "R2b_pi_ctmc": out["worlds"]["R2b_tree_quench"]["pi_ctmc"],
            "D_pi_ctmc": out["worlds"]["D_driven"]["pi_ctmc"],
            "S_pi_ctmc": out["worlds"]["S_crystal2"]["pi_ctmc"],
        },
        "C4_measure_dependence": {
            "D_pi_jump_state1": out["worlds"]["D_driven"]["pi_jump"][1],
            "R2_pi_jump_state1": out["worlds"]["R2_tree_quench"]["pi_jump"][1],
            "D_pi_ctmc_state1": out["worlds"]["D_driven"]["pi_ctmc"][1],
            "R2_pi_ctmc_state1": out["worlds"]["R2_tree_quench"]["pi_ctmc"][1],
        },
        "C5_drive_removal_preserves_occupancy": {
            "R2_pi_ctmc_state1": out["worlds"]["R2_tree_quench"]["pi_ctmc"][1],
            "R2_currents_are_zero": all(
                x == "0" for row in out["worlds"]["R2_tree_quench"]["J_ctmc"] for x in row
            ),
            "R2_affinity": out["worlds"]["R2_tree_quench"]["cycle_ratios"],
        },
        "C6_extinction_role_dependence": out["comparisons"]["absorption_eps_grid"],
        "C7_stationary_snapshot_cannot_orient_current": {
            "D_pi_ctmc": out["worlds"]["D_driven"]["pi_ctmc"],
            "Dstar_pi_ctmc": out["worlds"]["D_star_time_reversed"]["pi_ctmc"],
            "D_pi_jump": out["worlds"]["D_driven"]["pi_jump"],
            "Dstar_pi_jump": out["worlds"]["D_star_time_reversed"]["pi_jump"],
            "D_affinity": out["worlds"]["D_driven"]["cycle_ratios"],
            "Dstar_affinity": out["worlds"]["D_star_time_reversed"]["cycle_ratios"],
        },
    }

    # exact algebraic EPR expressions for the record (single cycle)
    out["claims"] = {
        "D_affinity_forward_012": "ln(4/81) = -ln(81/4)",
        "D_epr_jump": "(7/55)*ln(81/4)",
        "D_epr_ctmc": "(1/2)*ln(81/4) = ln(9/2)",
        "N_epr_jump": "(6/5)*ln(2)",
        "N_epr_ctmc": "6*ln(2) = ln(64)",
        "D_committor_from_2": "9/10",
        "R2_committor_from_2": "2/3",
        "D_absorption_from_1_dead_from_raw": "41/11 + 55/eps",
        "R2_absorption_from_1_dead_from_raw": "13/4 + 20/eps",
        "D_absorption_from_1_dead_from_damaged": "61/22 + 55/(2*eps)",
        "R2_absorption_from_1_dead_from_damaged": "13/4 + 45/eps",
    }

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(out, f, indent=2, sort_keys=True)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
