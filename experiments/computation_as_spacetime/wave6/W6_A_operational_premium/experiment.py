"""Wave-6 W6-A -- Operational factorization premium at large R.

Deterministic stdlib-only experiment.  Run from the repository root:

    python3 experiments/computation_as_spacetime/wave6/W6_A_operational_premium/experiment.py

Writes results.json next to this file.

Sections
--------
1. r34_block      exact enumeration of Round-34 support families and lossless
                  filter pairs; strict verification of the three Round-34
                  witnesses; exact R34 optima.
2. composite      the parametric family S_m (m connector-linked R34 blocks):
                  explicit unrestricted and lossless witnesses for m=1..10,
                  exact closed-form optima and integer lower-bound check.
3. tensor_route   verified lifting of R34 witnesses into the tensor square.
4. star_route     literal star-of-corners operational lift: exact zero premium
                  and grid optimum == ceil(sqrt R); constant-map class.
5. corrections    explicit counterexamples to T11 Lemma 1 / Theorem A and to
                  the R12 verifier's missing functional-chart condition.
"""
from __future__ import annotations

from collections import defaultdict
from itertools import combinations
from pathlib import Path
import hashlib
import json
import math

import w6a_lib as L

HERE = Path(__file__).resolve().parent
SCHEMA = "computation_as_spacetime_wave6_W6A_operational_premium_v1"


def ceil_sqrt(n):
    """Exact integer ceil(sqrt(n)) for n >= 1."""
    r = math.isqrt(n)
    return r if r * r == n else r + 1


def ceil_2sqrt(n):
    """Exact integer ceil(2*sqrt(n)) = ceil(sqrt(4n)) for n >= 1."""
    s = math.isqrt(4 * n)
    return s if s * s == 4 * n else s + 1


def optimal_grid_dims(R):
    """Peak/total-optimal grid dims: p=ceil(sqrt R), q=ceil(R/p).

    Then p*q >= R, p = ceil(sqrt R), and p+q = ceil(2*sqrt R): the minimum
    of n0+n1 over positive integers with n0*n1 >= R.
    """
    p = ceil_sqrt(R)
    q = (R + p - 1) // p
    return p, q


# ---------------------------------------------------------------------------
def candidate_supports(spec, comp):
    return [X for X in range(1, 1 << spec.R) if L.output_constant(spec, comp, X)]


def family_valid(spec, F):
    allm = (1 << spec.R) - 1
    u = 0
    for X in F:
        u |= X
    if u != allm:
        return False
    if not any((X >> spec.q0) & 1 for X in F):
        return False
    for X in F:
        for a in range(spec.A):
            Y = L.sigma(spec, X, a)
            if Y and not any((Y & ~Z) == 0 for Z in F):
                return False
    return True


def r34_block_analysis():
    spec = L.r34_spec()
    R = spec.R
    C = [candidate_supports(spec, i) for i in range(2)]
    valid = [[], []]
    valid_counts = []
    for i in range(2):
        counts = []
        for n in range(1, R + 1):
            fams = [F for F in combinations(C[i], n) if family_valid(spec, F)]
            valid[i].append(fams)
            counts.append(len(fams))
        valid_counts.append(counts)

    # pairwise lossless-filter compatibility (L1 + all-pair old guard)
    compat_bits = {}
    for X in C[0]:
        b = 0
        RX = L.ready_mask(spec, X)
        for j, Y in enumerate(C[1]):
            I = X & Y
            if I == 0:
                ok = True
            elif I.bit_count() > 1:
                ok = False
            else:
                q = (I & -I).bit_length() - 1
                ok = (RX & L.ready_mask(spec, Y)) == spec.masks[q]
            if ok:
                b |= 1 << j
        compat_bits[X] = b
    idx1 = {Y: i for i, Y in enumerate(C[1])}
    V1mask = {}
    for n1 in range(1, R + 1):
        rows = []
        for F in valid[1][n1 - 1]:
            b = 0
            for Y in F:
                b |= 1 << idx1[Y]
            rows.append(b)
        V1mask[n1] = rows
    allmask = (1 << len(C[1])) - 1
    profile_counts = defaultdict(int)
    for n0 in range(1, R + 1):
        for F0 in valid[0][n0 - 1]:
            allowed = allmask
            for X in F0:
                allowed &= compat_bits[X]
            ab = allowed.bit_count()
            for n1 in range(1, R + 1):
                if ab < n1:
                    continue
                c = sum(1 for msk in V1mask[n1] if (msk & ~allowed) == 0)
                if c:
                    profile_counts[(n0, n1)] += c
    passing = {f"{a},{b}": c for (a, b), c in sorted(profile_counts.items())}
    profile_list = sorted(profile_counts)
    criterion_matches = all(
        ((n0 >= 6 and n1 >= 3) or (n0 >= 3 and n1 >= 6))
        == ((n0, n1) in profile_counts)
        for n0 in range(1, R + 1) for n1 in range(1, R + 1)
    )
    min_lossless_peak = min(max(p) for p in profile_list)
    min_lossless_total = min(sum(p) for p in profile_list)

    # strict verification of the three Round-34 witnesses
    witnesses = {}
    for name, (supps, trans, lossless) in L.r34_witnesses().items():
        ver = L.verify_realization(spec, supps, trans, lossless)
        witnesses[name] = {
            "profile": [len(supps[0]), len(supps[1])],
            "lossless_mode": lossless,
            "ok": ver["ok"],
            "errors": ver["errors"][:5],
            "pairs": ver["pairs"],
            "triples": ver["triples"],
            "join_loss": ver["join_loss"],
            "per_q_loss": ver["per_q_loss"],
        }

    # exact R34 optima from the enumerations + witnesses:
    #  - no valid target-closed cover of size <=2 on either side => n_i >= 3
    #  - no lossless-filter pair with max <= 5 => max(n0,n1) >= 6
    #  - witnesses (3,3) and (6,3)/(3,6)
    exact = {
        "unrestricted_min_peak": 3,
        "unrestricted_min_total": 6,
        "lossless_min_peak": min_lossless_peak,
        "lossless_min_total": min_lossless_total,
        "peak_premium": min_lossless_peak - 3,
        "total_premium": min_lossless_total - 6,
        "lower_proof": {
            "no_valid_family_size_le_2": {
                "comp0": valid_counts[0][0] == 0 and valid_counts[0][1] == 0,
                "comp1": valid_counts[1][0] == 0 and valid_counts[1][1] == 0,
            },
            "no_lossless_filter_pair_with_both_le_5":
                all(max(p) > 5 for p in profile_list),
            "min_lossless_peak_from_filter": min_lossless_peak,
            "min_lossless_total_from_filter": min_lossless_total,
        },
    }
    return {
        "declared_r34_spec": {
            "R": 7, "A": 7, "masks": list(L.R34_MASKS),
            "step": [list(r) for r in L.R34_STEP],
            "outputs": [list(o) for o in L.R34_OUT],
            "q0": 0,
        },
        "candidate_support_counts": [len(C[0]), len(C[1])],
        "valid_family_counts_by_size": {
            "comp0": valid_counts[0], "comp1": valid_counts[1],
        },
        "lossless_filter_profile_counts": passing,
        "lossless_filter_total_pairs": sum(profile_counts.values()),
        "lossless_filter_observed_criterion_matches":
            "((n0>=6 and n1>=3) or (n0>=3 and n1>=6)) for n0,n1 in 1..7: "
            + str(criterion_matches),
        "witnesses": witnesses,
        "exact_optima": exact,
    }


# ---------------------------------------------------------------------------
def block_local_enumeration_m2():
    """m=2 composite check: every output-constant support is contained in one
    block, and the number of candidate supports equals 2 * 22 per component."""
    spec = L.build_composite(2)
    R = spec.R
    res = {}
    for comp in range(2):
        cands = []
        local = 0
        block_local_all = True
        for X in range(1, 1 << R):
            if L.output_constant(spec, comp, X):
                cands.append(X)
                if (X & ~((1 << 7) - 1)) and (X & ((1 << 7) - 1)):
                    block_local_all = False
        res[f"comp{comp}"] = {
            "n_output_constant_supports": len(cands),
            "block_local_all": block_local_all,
            "expected_2_times_22": 44,
        }
    return res


def composite_family_analysis(M=10):
    rows = []
    for m in range(1, M + 1):
        spec, supps_u, trans_u = L.composite_unrestricted_witness(m)
        ver_u = L.verify_realization(spec, supps_u, trans_u, False)
        spec_l, supps_l, trans_l = L.composite_lossless_witness(m)
        ver_l = L.verify_realization(spec_l, supps_l, trans_l, True)
        prof = L.composite_profiles(m)
        reach = L.residual_reachable(spec)
        ip = L.integer_lower_bound_optimum(m)
        row = {
            "m": m,
            "R": spec.R,
            "A": spec.A,
            "residuals_reachable": len(reach),
            "unrestricted_witness": {
                "ok": ver_u["ok"],
                "errors": ver_u["errors"][:3],
                "profile": [len(supps_u[0]), len(supps_u[1])],
                "peak": max(len(supps_u[0]), len(supps_u[1])),
                "total": len(supps_u[0]) + len(supps_u[1]),
                "pairs": ver_u["pairs"],
                "join_loss": ver_u["join_loss"],
            },
            "lossless_witness": {
                "ok": ver_l["ok"],
                "errors": ver_l["errors"][:3],
                "profile": [len(supps_l[0]), len(supps_l[1])],
                "peak": max(len(supps_l[0]), len(supps_l[1])),
                "total": len(supps_l[0]) + len(supps_l[1]),
                "pairs": ver_l["pairs"],
                "join_loss": ver_l["join_loss"],
            },
            "exact_claim": prof,
            "integer_lower_bound_ip_peak": ip,
            "matches_claim": (
                ver_u["ok"] and ver_l["ok"]
                and len(reach) == spec.R
                and max(len(supps_u[0]), len(supps_u[1])) == prof["unrestricted_min_peak"]
                and len(supps_u[0]) + len(supps_u[1]) == prof["unrestricted_min_total"]
                and max(len(supps_l[0]), len(supps_l[1])) == prof["lossless_min_peak"]
                and len(supps_l[0]) + len(supps_l[1]) == prof["lossless_min_total"]
                and ip == prof["lossless_min_peak"]
            ),
        }
        rows.append(row)
    return {
        "family_definition": (
            "S_m = m disjoint Round-34 blocks with outputs (block, R34 output), "
            "actions A = (7 internal actions per block) + (m-1 one-way connector "
            "actions c_b enabled only at local residual 0 of block b and stepping "
            "to local residual 0 of block b+1); q0 = block 0 local 0; "
            "R=7m, A=8m-1, all actions shared."
        ),
        "closed_form_optima": {
            "unrestricted_min_peak": "3m",
            "unrestricted_min_total": "6m",
            "lossless_min_peak": "3m + 3*ceil(m/2)",
            "lossless_min_total": "9m",
            "peak_premium": "3*ceil(m/2)",
            "total_premium": "3m",
        },
        "rows": rows,
        "all_rows_match": all(r["matches_claim"] for r in rows),
        "m2_block_local_enumeration": block_local_enumeration_m2(),
    }


# ---------------------------------------------------------------------------
def tensor_route():
    r34 = L.r34_spec()
    SP = L.tensor_spec(r34, r34)
    reach = L.residual_reachable(SP)
    # naive product of unrestricted (3,3) witnesses
    (s0u, s1u), tu = L.tensor_witness(
        r34, r34, L.U_F0, L.U_F1, (L.U_T0, L.U_T1),
        L.U_F0, L.U_F1, (L.U_T0, L.U_T1))
    ver_u = L.verify_realization(SP, (s0u, s1u), tu, False)
    # mixed lossless (6,3) x (3,6)
    (s0ml, s1ml), tml = L.tensor_witness(
        r34, r34, L.L63_F0, L.L63_F1, (L.L63_T0, L.L63_T1),
        L.L36_F0, L.L36_F1, (L.L36_T0, L.L36_T1))
    ver_ml = L.verify_realization(SP, (s0ml, s1ml), tml, True)
    # (6,3) x (6,3)
    (s0ll, s1ll), tll = L.tensor_witness(
        r34, r34, L.L63_F0, L.L63_F1, (L.L63_T0, L.L63_T1),
        L.L63_F0, L.L63_F1, (L.L63_T0, L.L63_T1))
    ver_ll = L.verify_realization(SP, (s0ll, s1ll), tll, True)
    return {
        "spec": {"R": SP.R, "A": SP.A, "residuals_reachable": len(reach)},
        "naive_unrestricted_product_witness": {
            "profile": [len(s0u), len(s1u)], "ok": ver_u["ok"],
            "errors": ver_u["errors"][:3], "pairs": ver_u["pairs"],
            "join_loss": ver_u["join_loss"],
        },
        "mixed_lossless_product_witness": {
            "profile": [len(s0ml), len(s1ml)], "ok": ver_ml["ok"],
            "errors": ver_ml["errors"][:3], "pairs": ver_ml["pairs"],
        },
        "both_63_lossless_product_witness": {
            "profile": [len(s0ll), len(s1ll)], "ok": ver_ll["ok"],
            "errors": ver_ll["errors"][:3], "pairs": ver_ll["pairs"],
        },
        "scope_note": (
            "Witnesses lift through the synchronized tensor product; this gives "
            "upper bounds only.  No multiplicativity lower bound P_l(S tensor T) "
            ">= P_l(S) P_l(T) is claimed here."
        ),
    }


# ---------------------------------------------------------------------------
def star_route():
    rows = []
    for m in range(2, 7):
        spec = L.star_lift_spec(m)
        p, q = optimal_grid_dims(m)
        supps, trans = L.grid_witness(spec, p, q)
        ver = L.verify_realization(spec, supps, trans, True)
        rows.append({
            "m": m,
            "spec": {"R": m, "A": m, "full_masks": True,
                     "outputs_constant": True,
                     "step": "step(q,a_j)=j for all q (constant maps)"},
            "grid_lossless_profile": [len(supps[0]), len(supps[1])],
            "grid_lossless_peak": max(len(supps[0]), len(supps[1])),
            "grid_lossless_total": len(supps[0]) + len(supps[1]),
            "ceil_sqrt_m": ceil_sqrt(m),
            "ceil_2sqrt_m": ceil_2sqrt(m),
            "ok": ver["ok"],
            "errors": ver["errors"][:3],
            "pairs": ver["pairs"],
        })
    star_layouts = {}
    for m in (2, 3):
        spec = L.star_lift_spec(m)
        Q = (1 << m) - 1
        F = tuple([Q] + [1 << i for i in range(m)])
        found = L.search_layout(spec, (F, F), lossless=False, cap=50000)
        star_layouts[str(m)] = {
            "found": found is not None,
            "pairs": found[1]["pairs"] if found else None,
            "join_loss": found[1]["join_loss"] if found else None,
            "profile": [m + 1, m + 1],
            "transitions": (
                [[i, s, a, t] for (i, s, a), t in sorted(found[0].items())]
                if found else None
            ),
        }
    # constant-map class grid optimality for R=1..10 (peak and total)
    class_rows = []
    for R in range(1, 11):
        spec = L.constant_map_class_spec(R)
        p, q = optimal_grid_dims(R)
        supps, trans = L.grid_witness(spec, p, q)
        ver = L.verify_realization(spec, supps, trans, True)
        class_rows.append({
            "R": R,
            "profile": [len(supps[0]), len(supps[1])],
            "peak": max(len(supps[0]), len(supps[1])),
            "total": len(supps[0]) + len(supps[1]),
            "ceil_sqrt_R": ceil_sqrt(R),
            "ceil_2sqrt_R": ceil_2sqrt(R),
            "ok": ver["ok"],
            "errors": ver["errors"][:3],
        })
    return {
        "star_lift_spec_definition": (
            "Q=A={0,...,m-1}; full masks; constant outputs; step(q,a_j)=j "
            "(constant action maps).  Its reachable relation can represent the "
            "T8 star-of-corners E_m using supports Q and singletons (verified "
            "m=2,3), but it belongs to the constant-map zero-premium class."
        ),
        "star_relation_layouts": star_layouts,
        "star_grid_rows": rows,
        "constant_map_class_rows": class_rows,
        "theorem": (
            "For the constant-map full-mask constant-output spec on R residuals "
            "(actions a_j constant maps to j), P_u = P_l = ceil(sqrt R), "
            "T_u = T_l = ceil(2*sqrt R), hence peak and total premium are 0; "
            "the same holds for the literal star lift spec S_m^star with R=m. "
            "The unequal grid p=ceil(sqrt R), q=ceil(R/p) has p*q >= R, "
            "p+q = ceil(2*sqrt R), and witnesses both optima simultaneously."
        ),
        "all_grids_ok": (
            all(r["ok"] for r in rows) and all(r["ok"] for r in class_rows)
            and all(r["grid_lossless_peak"] == r["ceil_sqrt_m"]
                    and r["grid_lossless_total"] == r["ceil_2sqrt_m"] for r in rows)
            and all(r["peak"] == r["ceil_sqrt_R"] and r["total"] == r["ceil_2sqrt_R"]
                    for r in class_rows)
        ),
    }


# ---------------------------------------------------------------------------
def corrections():
    r34 = L.r34_spec()
    # T11 Lemma 1 counterexample: sigma_a(X) strictly contained in target support
    X0 = L.U_F0[0]  # {0,3,4} = 25
    sig = L.sigma(r34, X0, 3)
    target = L.U_F0[L.U_T0[3][0]]  # table target state 0 -> support 25
    # also lossless (6,3) support {2,5}=36 under a=3
    X25 = L.L63_F0[5]  # 36
    sig25 = L.sigma(r34, X25, 3)
    target25 = L.L63_F0[L.L63_T0[3][5]]

    # T11 Theorem A counterexample: trivial step full mask R=3 infeasible
    trivial = L.Spec(3, 1, [1, 1, 1], [[0], [1], [2]], [(0, 0), (0, 0), (0, 0)], 0)
    trivial_reach = L.residual_reachable(trivial)

    # R12 verifier missing functional-chart condition
    swap = L.Spec(2, 1, [1, 1], [[1], [0]], [(0, 0), (0, 0)], 0)
    supp11 = ((3,), (3,))
    trans11 = {(0, 0, 0): 0, (1, 0, 0): 0}
    permissive_seen = permissive_verify(swap, supp11, trans11)
    strict_res = L.verify_realization(swap, supp11, trans11, False)
    # strict optimum (1,2): supports Q and singletons
    supp12 = ((3,), (1, 2))
    trans12 = {(0, 0, 0): 0, (1, 0, 0): 1, (1, 1, 0): 0}
    strict12 = L.verify_realization(swap, supp12, trans12, True)

    return {
        "T11_lemma1_counterexample": {
            "statement": "X_{delta_i(s,a)} = sigma_a(X_s) is false; only containment holds.",
            "r34_unrestricted_X0": X0,
            "sigma3_X0": sig,
            "target_support_bitmask": target,
            "strict_containment_unrestricted": sig != target and (sig & ~target) == 0,
            "r34_lossless_X25": X25,
            "sigma3_X25": sig25,
            "target_support_bitmask_lossless": target25,
            "strict_containment_lossless": sig25 != target25 and (sig25 & ~target25) == 0,
        },
        "T11_theoremA_counterexample": {
            "statement": (
                "trivial step + full mask is infeasible for R>1 (residual "
                "reachability), so the claimed optimum min{p+q:pq>=R} fails; "
                "the formula also computes total, not peak."
            ),
            "R": 3, "A": 1, "step_identity": True, "full_mask": True,
            "residuals_reachable": len(trivial_reach),
            "infeasible": len(trivial_reach) < 3,
        },
        "R12_verifier_functionality_gap": {
            "spec": "R=2, A=1, full mask, swap step, constant outputs",
            "permissive_accepts_(1,1)": permissive_seen is not None,
            "permissive_triples": sorted(permissive_seen) if permissive_seen else None,
            "strict_rejects_(1,1)": not strict_res["ok"],
            "strict_rejection_reasons": strict_res["errors"][:5],
            "strict_lossless_witness_(1,2)_ok": strict12["ok"],
            "strict_pairs": strict12["pairs"],
            "scope_note": (
                "R12 experiment.py verify omits rho functionality on state pairs; "
                "R34 core.py enforces it.  R12's two exhaustive premium-zero "
                "boxes were re-run under the strict verifier and are unchanged "
                "(see note); general R12 profile claims are not inherited here."
            ),
        },
    }


def permissive_verify(spec, supps, trans):
    """Local reproduction of the R12 experiment.py verify loop (no pair-level
    functionality check) for the correction record."""
    from collections import deque
    seen = {(spec.q0, 0, 0)}
    dq = deque(seen)
    while dq:
        q, s0, s1 = dq.popleft()
        X0, X1 = supps[0][s0], supps[1][s1]
        if not ((X0 >> q) & 1 and (X1 >> q) & 1):
            return None
        for a in range(spec.A):
            r0 = bool(L.ready_mask(spec, X0) >> a & 1)
            r1 = bool(L.ready_mask(spec, X1) >> a & 1)
            if (r0 and r1) != bool((spec.masks[q] >> a) & 1):
                return None
            if (spec.masks[q] >> a) & 1:
                k0, k1 = (0, s0, a), (1, s1, a)
                if k0 not in trans or k1 not in trans:
                    return None
                n0, n1 = trans[k0], trans[k1]
                nq = spec.step[q][a]
                if not ((supps[0][n0] >> nq) & 1 and (supps[1][n1] >> nq) & 1):
                    return None
                st = (nq, n0, n1)
                if st not in seen:
                    seen.add(st)
                    dq.append(st)
    for q in range(spec.R):
        Aq = {st for st, X in enumerate(supps[0]) if (X >> q) & 1}
        Bq = {st for st, Y in enumerate(supps[1]) if (Y >> q) & 1}
        Eq = {(a, b) for (qq, a, b) in seen if qq == q}
        if {a for a, b in Eq} != Aq or {b for a, b in Eq} != Bq:
            return None
    return seen


# ---------------------------------------------------------------------------
def main():
    results = {
        "schema": SCHEMA,
        "scope": (
            "Two-component all-shared-action deterministic transition/mask specs "
            "(Wave-5 T11 / Round-34 strict functional-chart semantics).  Exact "
            "finite arithmetic; bounded exhaustive verification only.  No "
            "physical, geometric or generativity claims."
        ),
        "universal_bounds": {
            "n0_n1_ge_R": "every realization has n0*n1 >= R (functional chart on pairs)",
            "peak_lower": "max(n0,n1) >= ceil(sqrt R)",
            "total_lower": "T_u >= ceil(2*sqrt R)",
            "lossless_upper": "P_l_peak <= R and T_l <= 2R via singleton supports",
            "peak_premium_upper": "P_l_peak - P_u_peak <= R - ceil(sqrt R)",
            "total_premium_upper": "T_l - T_u <= 2R - ceil(2*sqrt R)",
            "integer_min_sum": (
                "min_{n0,n1>=1, n0*n1>=R} (n0+n1) = ceil(2*sqrt R) "
                "(max product at fixed sum s is floor(s^2/4)); "
                "the naive doubled-ceiling bound fails first at R=2 (true minimum 3 vs 4)"
            ),
        },
        "r34_block": r34_block_analysis(),
        "composite_family": composite_family_analysis(10),
        "tensor_route": tensor_route(),
        "star_lift_route": star_route(),
        "corrections": corrections(),
    }
    text = json.dumps(results, indent=2, sort_keys=True) + "\n"
    (HERE / "results.json").write_text(text)
    print(json.dumps({
        "schema": SCHEMA,
        "wrote": str(HERE / "results.json"),
        "sha256_16": hashlib.sha256(text.encode()).hexdigest()[:16],
        "r34_exact": results["r34_block"]["exact_optima"],
        "r34_filter_criterion": results["r34_block"][
            "lossless_filter_observed_criterion_matches"],
        "composite_all_match": results["composite_family"]["all_rows_match"],
        "composite_m10": results["composite_family"]["rows"][-1]["exact_claim"],
        "tensor_u_ok": results["tensor_route"]["naive_unrestricted_product_witness"]["ok"],
        "tensor_l18_ok": results["tensor_route"]["mixed_lossless_product_witness"]["ok"],
        "star_all_grids_ok": results["star_lift_route"]["all_grids_ok"],
        "corrections": {
            "lemma1_unrestricted": results["corrections"]["T11_lemma1_counterexample"][
                "strict_containment_unrestricted"],
            "lemma1_lossless": results["corrections"]["T11_lemma1_counterexample"][
                "strict_containment_lossless"],
            "theoremA_infeasible": results["corrections"]["T11_theoremA_counterexample"][
                "infeasible"],
            "r12_permissive_accepts_11": results["corrections"][
                "R12_verifier_functionality_gap"]["permissive_accepts_(1,1)"],
            "r12_strict_rejects_11": results["corrections"][
                "R12_verifier_functionality_gap"]["strict_rejects_(1,1)"],
        },
    }, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
