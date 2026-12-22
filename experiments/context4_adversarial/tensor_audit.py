"""Independent adversarial checks for constrained contextual tensor/linear rank."""

from __future__ import annotations

from collections import Counter, defaultdict
from fractions import Fraction
from itertools import product
from typing import Any, Dict, List, Sequence, Tuple

from .core import apply_rows_gf2, rank_gf2_rows, rank_q, solve_affine_gf2


def parity(x: int) -> int:
    return x.bit_count() & 1


def target_rows_gf2(T_rows, U_basis, W_rows):
    """A = W T|_U represented as rows of dim(U) bits."""
    out = []
    for w in W_rows:
        row = 0
        for c, u in enumerate(U_basis):
            tu = apply_rows_gf2(T_rows, u)
            if parity(w & tu):
                row |= 1 << c
        out.append(row)
    return out


def verify_constraint_gf2(S_rows, T_rows, U_basis, W_rows) -> bool:
    return target_rows_gf2(S_rows, U_basis, W_rows) == target_rows_gf2(T_rows, U_basis, W_rows)


def support_min_rank_gf2(T_rows, U_basis, W_rows, p, support_rows, max_enum=1 << 16):
    """Exact min matrix rank over GF(2) support class via affine enumeration."""
    allowed = [(i, j) for i in range(len(support_rows)) for j in range(p) if (support_rows[i] >> j) & 1]
    nvars = len(allowed)
    target = target_rows_gf2(T_rows, U_basis, W_rows)
    equations = []
    # For each observed row r and each U basis vector c (column index c):
    for r, w in enumerate(W_rows):
        for c, u in enumerate(U_basis):
            mask = 0
            for idx, (i, j) in enumerate(allowed):
                bit = ((W_rows[r] >> i) & 1) & ((u >> j) & 1)
                if bit:
                    mask |= 1 << idx
            rhs = (target[r] >> c) & 1
            equations.append(mask | (rhs << nvars))
    sol = solve_affine_gf2(equations, nvars)
    if sol is None:
        return {"feasible": False, "min_rank": None, "nullity": None, "feasible_count": 0}
    part, null, _ = sol
    nullity = len(null)
    if 2 ** nullity > max_enum:
        raise RuntimeError("enumeration bound exceeded")
    min_rank = None
    feasible = 0
    ranks = Counter()
    for coeffs in range(1 << nullity):
        vec = part
        for k, nv in enumerate(null):
            if (coeffs >> k) & 1:
                vec ^= nv
        rows = [0] * len(support_rows)
        for idx, (i, j) in enumerate(allowed):
            if (vec >> idx) & 1:
                rows[i] |= 1 << j
        rk = rank_gf2_rows(rows)
        feasible += 1
        ranks[rk] += 1
        if min_rank is None or rk < min_rank:
            min_rank = rk
    return {
        "feasible": True,
        "min_rank": min_rank,
        "nullity": nullity,
        "feasible_count": feasible,
        "rank_histogram": dict(ranks),
        "witness_rows": None,
    }


def subspaces_dim2():
    return [[], [1], [2], [3], [1, 2]]


def unrestricted_exhaustive_2x2() -> dict:
    mismatches = []
    cases = 0
    for tcode in range(16):
        T = [tcode & 3, (tcode >> 2) & 3]
        for wcode in range(16):
            W = [wcode & 3, (wcode >> 2) & 3]
            for U in subspaces_dim2():
                cases += 1
                formula = rank_gf2_rows(target_rows_gf2(T, U, W))
                solver = support_min_rank_gf2(T, U, W, 2, [3, 3])
                if not solver["feasible"] or solver["min_rank"] != formula:
                    mismatches.append((T, W, U, formula, solver))
    return {"cases": cases, "mismatches": mismatches[:3], "mismatch_count": len(mismatches)}


def support_scan_2x2() -> dict:
    contexts = 0
    cases = 0
    infeasible = 0
    strict_gaps = 0
    nullity_hist = Counter()
    free_entry_gaps = 0
    # track target duplicates to inspect collapse for fixed support class
    classes_seen = defaultdict(set)
    for tcode in range(16):
        T = [tcode & 3, (tcode >> 2) & 3]
        for wcode in range(16):
            W = [wcode & 3, (wcode >> 2) & 3]
            for U in subspaces_dim2():
                contexts += 1
                target_rank = rank_gf2_rows(target_rows_gf2(T, U, W))
                target = tuple(target_rows_gf2(T, U, W))
                for scode in range(16):
                    support = [scode & 3, (scode >> 2) & 3]
                    cases += 1
                    solver = support_min_rank_gf2(T, U, W, 2, support)
                    if not solver["feasible"]:
                        infeasible += 1
                        continue
                    if solver["min_rank"] > target_rank:
                        strict_gaps += 1
                        nullity_hist[solver["nullity"]] += 1
                        if solver["nullity"] > 0:
                            free_entry_gaps += 1
                    classes_seen[(tuple(W), tuple(U), target, tuple(support))].add(solver["min_rank"])
    return {
        "contexts": contexts,
        "support_patterns": 16,
        "cases": cases,
        "infeasible_cases": infeasible,
        "strict_gap_cases": strict_gaps,
        "gap_nullity_histogram": dict(nullity_hist),
        "free_entry_gap_count": free_entry_gaps,
        "all_gaps_nullity_zero": free_entry_gaps == 0,
        "same_target_same_constrained_min": all(
            len(v) == 1 for v in classes_seen.values()
        ),
    }


def diagonal_witness() -> dict:
    # GF(2)
    T = [1, 2]
    U = [1, 2]
    W = [3]
    target_rank = rank_gf2_rows(target_rows_gf2(T, U, W))
    lift = [3, 0]
    solver = support_min_rank_gf2(T, U, W, 2, [1, 2])
    # Q
    Tq = [[1, 0], [0, 1]]
    Uq = [[1, 0], [0, 1]]
    Wq = [[1, 1]]
    # W T|U has rank 1
    rank_formula_q = 1
    diag_forced = [1, 1]
    diag_rank_q = rank_q([[diag_forced[0], 0], [0, diag_forced[1]]])
    # attacks: smaller U / coarser W / bundled port (unrestricted class)
    attacks = {}
    for name, Ub, Wr in [
        ("U=span(e0)", [1], [3]),
        ("W=[1,0]", [1, 2], [1]),
    ]:
        t = rank_gf2_rows(target_rows_gf2(T, Ub, Wr))
        s = support_min_rank_gf2(T, Ub, Wr, 2, [1, 2])
        attacks[name] = {
            "target_rank": t,
            "diagonal_min_rank": s["min_rank"],
            "gap": s["min_rank"] - t,
        }
    # bundled coordinates: support full matrix, same U/W
    full = support_min_rank_gf2(T, U, W, 2, [3, 3])
    attacks["bundle_two_coordinates_into_one_party"] = {
        "target_rank": target_rank,
        "constrained_min_rank": full["min_rank"],
        "gap": full["min_rank"] - target_rank,
    }
    return {
        "gf2_target_rank": target_rank,
        "gf2_lift_valid": verify_constraint_gf2(lift, T, U, W),
        "gf2_lift_rank": rank_gf2_rows(lift),
        "gf2_diagonal_min_rank": solver["min_rank"],
        "gf2_forced_diagonal": [1, 1],
        "q_formula_rank": rank_formula_q,
        "q_diag_forced": diag_forced,
        "q_diag_rank": diag_rank_q,
        "attacks_collapsing_gap": attacks,
    }


def support_free_entry_3x3() -> dict:
    T = [6, 5, 4]
    U = [7, 1]
    W = [3]
    support = [1, 4, 4]  # entries (0,0),(1,2),(2,2)
    target = target_rows_gf2(T, U, W)
    solver = support_min_rank_gf2(T, U, W, 3, support)
    lift = [3, 0, 0]
    # enumerate feasible matrices explicitly
    feas = []
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                S = [a, b << 2, c << 2]
                if verify_constraint_gf2(S, T, U, W):
                    feas.append((S, rank_gf2_rows(S)))
    return {
        "target_rows": target,
        "target_rank": rank_gf2_rows(target),
        "lift_valid": verify_constraint_gf2(lift, T, U, W),
        "lift_rank": rank_gf2_rows(lift),
        "constrained_min_rank": solver["min_rank"],
        "nullity": solver["nullity"],
        "feasible": [(S, r) for S, r in feas],
        "strict_gap": solver["min_rank"] > rank_gf2_rows(target),
    }


def hankel_witness() -> dict:
    T = [2, 0]
    U = [1, 2]
    W = [1]
    target = target_rows_gf2(T, U, W)
    feasible = []
    for hcode in range(8):
        h = [(hcode >> k) & 1 for k in range(3)]
        S = [h[0] | (h[1] << 1), h[1] | (h[2] << 1)]
        if verify_constraint_gf2(S, T, U, W):
            feasible.append((S, rank_gf2_rows(S)))
    q_mats = [[[0, 1], [1, 0]], [[0, 1], [1, 0]]]
    return {
        "target_rows": target,
        "target_rank": rank_gf2_rows(target),
        "feasible_hankel": feasible,
        "hankel_min_rank": min(r for _, r in feasible),
        "strict_gap": min(r for _, r in feasible) > rank_gf2_rows(target),
    }


def bell_witness() -> dict:
    T = [1, 2, 4, 8]
    U = [0b1001]
    W = [1, 2, 4, 8]

    def kron2(A, B):
        out = []
        for i in range(2):
            for j in range(2):
                mask = 0
                for k in range(2):
                    for l in range(2):
                        if ((A[i] >> k) & 1) and ((B[j] >> l) & 1):
                            mask |= 1 << (2 * k + l)
                out.append(mask)
        return out

    ranks = Counter()
    count = 0
    for ac in range(16):
        A = [ac & 3, (ac >> 2) & 3]
        for bc in range(16):
            B = [bc & 3, (bc >> 2) & 3]
            S = kron2(A, B)
            if apply_rows_gf2(S, U[0]) == U[0]:
                count += 1
                ranks[rank_gf2_rows(S)] += 1
    # attacks: product initial vector U=e00
    ranks_prod = Counter()
    count_prod = 0
    for ac in range(16):
        A = [ac & 3, (ac >> 2) & 3]
        for bc in range(16):
            B = [bc & 3, (bc >> 2) & 3]
            S = kron2(A, B)
            if apply_rows_gf2(S, 0b0001) == 0b0001:
                count_prod += 1
                ranks_prod[rank_gf2_rows(S)] += 1
    # attack: vector U product (1,0,0,0) is index0? Our convention bit0=|00>;
    # use 0b0001 as above.  Also check W observes only row0, U=Bell: local min rank.
    ranks_obs = Counter()
    for ac in range(16):
        A = [ac & 3, (ac >> 2) & 3]
        for bc in range(16):
            B = [bc & 3, (bc >> 2) & 3]
            S = kron2(A, B)
            sv = apply_rows_gf2(S, 0b1001)
            if (sv & 1) == 1:  # observed row0 component of S v equals 1
                ranks_obs[rank_gf2_rows(S)] += 1
    return {
        "unrestricted_target_rank": rank_gf2_rows(target_rows_gf2(T, U, W)),
        "local_exact_count": count,
        "local_rank_histogram": dict(ranks),
        "local_min_rank": min(ranks),
        "product_vector_U_local_min_rank": min(ranks_prod),
        "product_vector_U_count": count_prod,
        "row0_observation_U_Bell_local_min_rank": min(ranks_obs),
        "attacks_collapsing_gap": {
            "U_product_vector": min(ranks_prod),
            "observe_single_output_coordinate": min(ranks_obs),
            "bundle_two_parties": rank_gf2_rows(target_rows_gf2(T, U, W)),
        },
    }


def w_state_cp_witness() -> dict:
    # tensor entries index (a<<2)|(b<<1)|c
    entries = [0] * 8
    entries[4] = entries[2] = entries[1] = 1
    # flattening ranks GF(2) and Q
    gf2_r = {}
    q_r = {}
    for party in range(3):
        rows = []
        for p in range(2):
            mask = 0
            for idx in range(8):
                a = (idx >> 2) & 1
                b = (idx >> 1) & 1
                c = idx & 1
                vals = (a, b, c)
                if vals[party] != p:
                    continue
                rest = tuple(vals[q] for q in range(3) if q != party)
                ridx = (rest[0] << 1) | rest[1]
                if entries[idx]:
                    mask |= 1 << ridx
            rows.append(mask)
        gf2_r[str(party)] = rank_gf2_rows(rows)
        # exact Q flatten matrix 2x4
        mat = [[0] * 4 for _ in range(2)]
        for idx, amp in enumerate(entries):
            if not amp:
                continue
            vals = ((idx >> 2) & 1, (idx >> 1) & 1, idx & 1)
            p = vals[party]
            rest = tuple(vals[q] for q in range(3) if q != party)
            ridx = (rest[0] << 1) | rest[1]
            mat[p][ridx] += amp
        q_r[str(party)] = rank_q(mat)

    def bvec(u, a):
        return (u >> a) & 1

    def rank1(u, v, w):
        return [bvec(u, a) & bvec(v, b) & bvec(w, c) for a in (0, 1) for b in (0, 1) for c in (0, 1)]

    nz = [1, 2, 3]
    r1 = [rank1(u, v, w) for u in nz for v in nz for w in nz]
    found1 = entries in r1
    found2 = False
    pairs = 0
    for i in range(len(r1)):
        for j in range(i, len(r1)):
            pairs += 1
            if [x ^ y for x, y in zip(r1[i], r1[j])] == entries:
                found2 = True
                break
        if found2:
            break
    decomp = [
        rank1(2, 1, 1),
        rank1(1, 2, 1),
        rank1(1, 1, 2),
    ]
    sum3 = [0] * 8
    for term in decomp:
        sum3 = [x ^ y for x, y in zip(sum3, term)]
    # MPS chain bond 2: explicit contraction of matrices A0,A1 for each site
    # (2x2 bond matrices) reproducing entries; standard W MPS with A0=[[0,1],[0,0]], A1=[[1,0],[0,1]]?
    # Use direct constructive matrices:
    # Explicit 3-site chain MPS of bond dimension 2 for the W state.
    A0 = [[1, 0], [0, 1]]
    A1 = [
        [[1, 0], [0, 1]],
        [[0, 1], [0, 0]],
    ]
    A2 = [[0, 1], [1, 0]]
    contraction = [0] * 8
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                val = 0
                for alpha in (0, 1):
                    for beta in (0, 1):
                        val ^= A0[a][alpha] & A1[alpha][b][beta] & A2[beta][c]
                contraction[(a << 2) | (b << 1) | c] = val
    mps_ok = contraction == entries
    # chain cut flattening ranks (A|BC and AB|C):
    # reuse flattening ranks computed above
    cut_ranks = {"A_BC": q_r["0"], "AB_C": q_r["2"]}
    return {
        "entries": entries,
        "flattening_rank_gf2": gf2_r,
        "flattening_rank_q": q_r,
        "max_flattening_rank": max(q_r.values()),
        "cp_rank_gf2": 3 if (not found1 and not found2 and sum3 == entries) else None,
        "rank1_count": len(r1),
        "rank2_pairs_checked": pairs,
        "decomposition_matches": sum3 == entries,
        "mps_chain_bond2": {
            "contraction_matches": mps_ok,
            "max_bond_dimension": 2,
            "cut_flattening_ranks": cut_ranks,
            "min_max_bond_equals_max_cut_rank": 2 == max(cut_ranks.values()),
        },
        "attack_port_rebundle_all_parties_unrestricted": max(q_r.values()),
    }


def nonlinear_or_audit() -> dict:
    T = [1, 2]
    U_full = [1, 2]
    feasible = []
    for code in range(16):
        S = [code & 3, (code >> 2) & 3]
        ok = all((apply_rows_gf2(S, x) != 0) == (x != 0) for x in range(4))
        if ok:
            feasible.append((S, rank_gf2_rows(S)))
    # restricted U=span(e0) -> only x in {0,1}
    feas_restricted = []
    for code in range(16):
        S = [code & 3, (code >> 2) & 3]
        ok = all((apply_rows_gf2(S, x) != 0) == (x != 0) for x in (0, 1))
        if ok:
            feas_restricted.append((S, rank_gf2_rows(S)))
    # AND observation: E_and(y)=y0&y1; T=I2, U full
    feas_and = []
    for code in range(16):
        S = [code & 3, (code >> 2) & 3]
        ok = True
        for x in range(4):
            sx = apply_rows_gf2(S, x)
            if ((sx & 1) & ((sx >> 1) & 1)) != ((x & 1) & ((x >> 1) & 1)):
                ok = False
                break
        if ok:
            feas_and.append((S, rank_gf2_rows(S)))
    return {
        "linear_obs_min_rank": rank_gf2_rows(target_rows_gf2(T, U_full, [1])),
        "or_full_U_feasible_count": len(feasible),
        "or_full_U_ranks": sorted(r for _, r in feasible),
        "or_restricted_U_e0_min_rank": min(r for _, r in feas_restricted),
        "or_restricted_U_e0_feasible_count": len(feas_restricted),
        "and_full_U_feasible_count": len(feas_and),
        "and_full_U_ranks": sorted(r for _, r in feas_and),
    }


def run() -> dict:
    return {
        "unrestricted_exhaustive_2x2": unrestricted_exhaustive_2x2(),
        "support_scan_2x2": support_scan_2x2(),
        "diagonal_witness": diagonal_witness(),
        "support_free_entry_3x3": support_free_entry_3x3(),
        "hankel_witness": hankel_witness(),
        "bell_witness": bell_witness(),
        "w_state_cp_witness": w_state_cp_witness(),
        "nonlinear_or": nonlinear_or_audit(),
    }


if __name__ == "__main__":
    import json

    print(json.dumps(run(), indent=1, default=str))
