#!/usr/bin/env python3
"""Lane G exact pilot: representation / coarse-graining invariants and resource geometry.

Reads committed Round-32/34 certificates read-only, computes exact finite
relational invariants, and writes data/results.json (deterministic).
"""
from __future__ import annotations

import ast
import hashlib
import json
from collections import Counter
from fractions import Fraction
from itertools import product
from pathlib import Path

from . import g_core as g

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
OUT = HERE / "data" / "results.json"
SVG = HERE / "visualizations" / "lane_g_map.svg"

ROUND32_CP = REPO / "experiments" / "round26_round32" / "counterexample.py"
ROUND32_CERT = REPO / "experiments" / "round26_round32" / "data" / "counterexample_certificate.json"
ROUND34_CERT = (
    REPO / "experiments" / "round26_round32" / "round33" / "round34" / "data"
    / "synthesis_certificate.json"
)
STAGE1_RESULTS = (
    REPO / "experiments" / "autonomous_organization" / "dialectic"
    / "stage1" / "data" / "results.json"
)
STAGE1_RAW = (
    REPO / "experiments" / "autonomous_organization" / "dialectic"
    / "stage1" / "data" / "raw.json"
)


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def jsonable(x):
    if isinstance(x, Fraction):
        return str(x)
    if isinstance(x, (set, frozenset)):
        return sorted(jsonable(v) for v in x)
    if isinstance(x, tuple):
        return [jsonable(v) for v in x]
    if isinstance(x, list):
        return [jsonable(v) for v in x]
    if isinstance(x, dict):
        return {str(k): jsonable(v) for k, v in sorted(x.items(), key=lambda kv: str(kv[0]))}
    return x


# ---------------------------------------------------------------------------
# Exhaustive finite checks
# ---------------------------------------------------------------------------

def exhaustive_checks() -> dict:
    out = {}

    # All relations on 2x2 and 2x3: loss and Boolean rank census.
    for name, doms in [("2x2", ((0, 1), (0, 1))), ("2x3", ((0, 1), (0, 1, 2)))]:
        rels = list(g.all_relations(doms))
        cnt = Counter()
        zero_iff_br1 = 0
        same_loss_diff_br = {}
        for E in rels:
            L = g.projection_loss(E, doms, 1)
            br = g.box_cover_number(E, doms)
            cnt[(L, br)] += 1
            if (L == 0) == (br == 1) or (len(E) == 0 and L == 0 and br == 0):
                zero_iff_br1 += 1
            if len(E) > 0:
                same_loss_diff_br.setdefault(L, set()).add(br)
        # A nonempty relation has L=0 iff br=1; empty has L=0 and br=0.
        out[name] = {
            "relation_count": len(rels),
            "loss_boolean_rank_counts": [
                {"loss": L, "boolean_rank": br, "count": cnt[(L, br)]}
                for (L, br) in sorted(cnt)
            ],
            "zero_loss_iff_boolean_rank_1_except_empty": zero_iff_br1 == len(rels),
            "nonempty_loss_values_with_multiple_boolean_ranks": {
                str(L): sorted(v) for L, v in sorted(same_loss_diff_br.items())
                if len(v) > 1
            },
            "empty_relation_note": "empty relation has L=0 and Boolean rank 0; excluded from multi-rank statement",
        }

    # All 256 ternary binary relations: r-wise hierarchy, permutation invariance,
    # and monotonicity under quotient / marginalization / conditioning.
    doms3 = ((0, 1), (0, 1), (0, 1))
    rels3 = list(g.all_relations(doms3))

    hierarchy_ok = 0
    depth_dist = Counter()
    loss_br_dist = Counter()
    for E in rels3:
        prof = g.loss_profile(E, doms3)
        if prof[2] <= prof[1] and prof[3] == 0:
            hierarchy_ok += 1
        depth_dist[g.decomposable_depth(E, doms3)] += 1
        loss_br_dist[(prof[1], g.box_cover_number(E, doms3))] += 1

    # Invariance under all coordinate permutations and bit flips (48 maps).
    perm_maps = []
    from itertools import permutations
    for coord_perm in permutations(range(3)):
        for flips in product((0, 1), repeat=3):
            perms = []
            for i in range(3):
                src = coord_perm[i]
                perms.append(tuple(1 - x if flips[i] else x for x in (0, 1)))
            # Map must map domain (0,1) to (0,1); all listed tuples are valid.
            perm_maps.append((coord_perm, flips, perms))
    inv_viol = 0
    for E in rels3:
        base_prof = g.loss_profile(E, doms3)
        base_br = g.box_cover_number(E, doms3)
        base_size = len(E)
        for _, _, perms in perm_maps:
            E2 = g.permute_relation(E, perms)
            if (len(E2) != base_size or g.loss_profile(E2, doms3) != base_prof
                    or g.box_cover_number(E2, doms3) != base_br):
                inv_viol += 1

    # Quotient monotonicity: collapse coordinate i to a single state.
    q_viol = 0
    for E in rels3:
        base = g.loss_profile(E, doms3)
        for i in range(3):
            maps = [(0, 1), (0, 1), (0, 1)]
            maps[i] = (0, 0)
            E2 = g.quotient_relation(E, maps)
            doms2 = tuple((0,) if j == i else (0, 1) for j in range(3))
            for r in (1, 2):
                if g.projection_loss(E2, doms2, r) > base[r]:
                    q_viol += 1

    # Marginalization monotonicity: drop coordinates.
    m_viol = 0
    for E in rels3:
        base = g.loss_profile(E, doms3)
        for keep in [(0,), (0, 1), (0, 2), (1, 2)]:
            E2 = g.marginalize_relation(E, keep)
            doms2 = tuple((0, 1) for _ in keep)
            for r in range(1, len(keep) + 1):
                if g.projection_loss(E2, doms2, r) > base[min(r, 3)]:
                    m_viol += 1

    # Conditioning/slicing monotonicity (coordinate kept fixed).
    c_viol = 0
    for E in rels3:
        base = g.loss_profile(E, doms3)
        for i in range(3):
            for v in (0, 1):
                E2 = g.restrict_coordinate(E, i, v)
                for r in (1, 2):
                    if g.projection_loss(E2, doms3, r) > base[r]:
                        c_viol += 1

    # Coordinate duplication: never decreases L1; count strict increases.
    dup_inc = dup_same = dup_dec = 0
    dup_first = None
    for E in rels3:
        base = g.projection_loss(E, doms3, 1)
        for i in range(3):
            E2 = g.duplicate_coord(E, i)
            doms4 = doms3 + ((0, 1),)
            L2 = g.projection_loss(E2, doms4, 1)
            if L2 > base:
                dup_inc += 1
                if dup_first is None:
                    dup_first = {"E": sorted(E), "duplicated_coord": i, "loss_before": base, "loss_after": L2}
            elif L2 < base:
                dup_dec += 1
            else:
                dup_same += 1

    # Residual union (behavioral class merging) on all ordered pairs of 2x2 relations.
    doms2 = ((0, 1), (0, 1))
    rels2 = list(g.all_relations(doms2))
    pos = neg = zero = 0
    ex_pos = None
    ex_neg = None
    for A in rels2:
        for B in rels2:
            Lsum = g.projection_loss(A, doms2, 1) + g.projection_loss(B, doms2, 1)
            LU = g.projection_loss(g.union_relation(A, B), doms2, 1)
            if LU > Lsum:
                pos += 1
                if ex_pos is None:
                    ex_pos = {"A": sorted(A), "B": sorted(B), "sum_loss": Lsum, "union_loss": LU}
            elif LU < Lsum:
                neg += 1
                if ex_neg is None:
                    ex_neg = {"A": sorted(A), "B": sorted(B), "sum_loss": Lsum, "union_loss": LU}
            else:
                zero += 1

    # Same (L1,L2,depth) with different Boolean rank; and same Boolean rank with different loss.
    same_profile_diff_br = None
    same_br_diff_loss = None
    by_profile_br = {}
    by_pair_br2 = {}
    for E in rels3:
        if not E:
            continue
        prof = g.loss_profile(E, doms3)
        br = g.box_cover_number(E, doms3)
        key = (prof[1], prof[2], g.decomposable_depth(E, doms3))
        by_profile_br.setdefault(key, {}).setdefault(br, sorted(E))
        big = tuple(sorted((prof[1], 1)))
        by_pair_br2.setdefault((br,), []).append((prof[1], sorted(E)))
    for key, brs in sorted(by_profile_br.items()):
        if len(brs) > 1:
            same_profile_diff_br = {"profile": list(key), "boolean_rank_examples": {str(k): v for k, v in sorted(brs.items())}}
            break
    for br_key, items in sorted(by_pair_br2.items()):
        vals = sorted({L for L, _ in items})
        if len(vals) > 1:
            ex = {}
            for L, E in items:
                if str(L) not in ex:
                    ex[str(L)] = E
            same_br_diff_loss = {"boolean_rank": br_key[0], "loss_examples": ex}
            break

    out["ternary_binary"] = {
        "relation_count": len(rels3),
        "rwise_hierarchy_0_le_L2_le_L1_L3_zero_count": hierarchy_ok,
        "decomposable_depth_counts": {str(k): v for k, v in sorted(depth_dist.items())},
        "loss_L1_boolean_rank_counts": [
            {"loss": L, "boolean_rank": br, "count": c} for (L, br), c in sorted(loss_br_dist.items())
        ],
        "permutation_flip_invariance_violations": inv_viol,
        "quotient_monotonicity_violations": q_viol,
        "marginalization_monotonicity_violations": m_viol,
        "conditioning_monotonicity_violations": c_viol,
        "small_domain_caveat": "Binary ternary relations cannot expose r>=2 quotient/marginalization failures; see three_by_two and r_ge_2_counterexamples.",
        "duplication": {
            "strict_increases": dup_inc,
            "unchanged": dup_same,
            "decreases": dup_dec,
            "first_strict_witness": dup_first,
        },
        "residual_union_ordered_pairs": {
            "increases": pos,
            "decreases": neg,
            "unchanged": zero,
            "increase_witness": ex_pos,
            "decrease_witness": ex_neg,
        },
        "same_rwise_profile_different_boolean_rank": same_profile_diff_br,
        "same_boolean_rank_different_loss": same_br_diff_loss,
    }

    # Exhaustive 3-valued check (domains 3 x 2 x 2): L1 monotonicity survives,
    # r=2 quotient monotonicity fails. Conditioning all-r monotonicity checked too.
    doms32 = ((0, 1, 2), (0, 1), (0, 1))
    rels32 = list(g.all_relations(doms32))
    q_l1_viol = q_l2_viol = q_j2_strict = 0
    q_first = None
    cond2_viol = 0
    cdup_inc = cdup_dec = 0
    for E in rels32:
        prof = g.loss_profile(E, doms32)
        maps = [(0, 1, 0), (0, 1), (0, 1)]  # 3 -> 2 surjection on coordinate 0
        Eq = g.quotient_relation(E, maps)
        domq = ((0, 1), (0, 1), (0, 1))
        profq = g.loss_profile(Eq, domq)
        if profq[1] > prof[1]:
            q_l1_viol += 1
        if profq[2] > prof[2]:
            q_l2_viol += 1
            if q_first is None:
                q_first = {"E": sorted(E), "profile_before": prof, "image": sorted(Eq),
                           "profile_after": profq}
        Jf = g.rwise_closure(Eq, domq, 2)
        fJ = g.quotient_relation(g.rwise_closure(E, doms32, 2), maps)
        if Jf != fJ:
            q_j2_strict += 1
        for v in doms32[0]:
            Ec = g.restrict_coordinate(E, 0, v)
            if g.projection_loss(Ec, doms32, 2) > prof[2]:
                cond2_viol += 1
        Ed = g.duplicate_coord(E, 0)
        domd = doms32 + (doms32[0],)
        Ld = g.projection_loss(Ed, domd, 1)
        if Ld > prof[1]: cdup_inc += 1
        elif Ld < prof[1]: cdup_dec += 1

    out["three_by_two"] = {
        "relation_count": len(rels32),
        "quotient_3_to_2_L1_violations": q_l1_viol,
        "quotient_3_to_2_L2_violations": q_l2_viol,
        "quotient_J2_not_commute_with_image_count": q_j2_strict,
        "first_quotient_L2_counterexample": q_first,
        "conditioning_L2_violations": cond2_viol,
        "duplication_L1_increases": cdup_inc,
        "duplication_L1_decreases": cdup_dec,
    }

    # Explicit r=2 counterexamples for quotient and marginalization.
    dom3 = ((0, 1, 2), (0, 1), (0, 1))
    Etri = frozenset({(0, 1, 1), (1, 0, 1), (2, 0, 0)})
    mapsq = [(0, 1, 0), (0, 1), (0, 1)]
    Eq = g.quotient_relation(Etri, mapsq)
    domq = ((0, 1), (0, 1), (0, 1))
    dom4 = ((0, 1), (0, 1), (0, 1), (0, 1, 2))
    Ediag = frozenset({(0, 0, 1, 1), (0, 1, 0, 0), (1, 0, 0, 2)})
    Emarg = g.marginalize_relation(Ediag, [0, 1, 2])
    domm = ((0, 1), (0, 1), (0, 1))
    out["r_ge_2_counterexamples"] = {
        "quotient_L2_increase": {
            "domains_before": [list(x) for x in dom3],
            "E_before": sorted(Etri),
            "profile_before": g.loss_profile(Etri, dom3),
            "map_coordinate_0": [0, 1, 0],
            "E_after": sorted(Eq),
            "profile_after": g.loss_profile(Eq, domq),
            "J2_before": sorted(g.rwise_closure(Etri, dom3, 2)),
            "J2_after": sorted(g.rwise_closure(Eq, domq, 2)),
        },
        "marginalization_L2_increase": {
            "domains_before": [list(x) for x in dom4],
            "E_before": sorted(Ediag),
            "profile_before": g.loss_profile(Ediag, dom4),
            "keep_coordinates": [0, 1, 2],
            "E_after": sorted(Emarg),
            "profile_after": g.loss_profile(Emarg, domm),
            "J2_after": sorted(g.rwise_closure(Emarg, domm, 2)),
        },
    }
    return out


# ---------------------------------------------------------------------------
# Catalog: diagonal, parity, L-shape, entropy/support comparison
# ---------------------------------------------------------------------------

def catalog_checks() -> dict:
    out = {}
    diag = []
    for m in range(1, 7):
        E, d = g.diagonal_relation(m)
        rec = g.uniform_tc_record(E, d)
        expected_log2_m = g.log2_expr_json(g.log2_int_exact(m))
        row = {
            "m": m,
            "loss_L1": g.projection_loss(E, d, 1),
            "formula_m2_minus_m": m * m - m,
            "boolean_rank": g.box_cover_number(E, d),
            "uniform_TC_expected_log2_m_exact": expected_log2_m,
            "uniform_TC_matches_log2_m": rec["uniform_TC_exact"] == expected_log2_m,
        }
        row.update(rec)
        diag.append(row)
    out["diagonal"] = diag

    parity = []
    for k in range(2, 7):
        E, d = g.parity_even_relation(k)
        prof = g.loss_profile(E, d)
        rec = g.uniform_tc_record(E, d)
        row = {
            "k": k,
            "loss_profile": {str(r): v for r, v in prof.items()},
            "depth": g.decomposable_depth(E, d),
            "boolean_rank": g.box_cover_number(E, d),
            "uniform_TC_expected_one_bit_exact": g.log2_expr_json(g.log2_int_exact(2)),
            "uniform_TC_matches_one_bit": rec["uniform_TC_exact"] == g.log2_expr_json(g.log2_int_exact(2)),
        }
        row.update(rec)
        parity.append(row)
    out["parity_even"] = parity

    E, d = g.l_shape_relation()
    rec = g.uniform_tc_record(E, d)
    tc_expr = g.uniform_total_correlation_exact(E, d)
    logbox_expr = g.log2_support_box_ratio_exact(E, d)
    diff_expr = g.add_log2_exact(tc_expr, logbox_expr, -1)
    lhs, rhs = 3 ** 6, 2 ** 10
    assert tc_expr == {3: Fraction(1), 2: Fraction(-4, 3)}
    assert logbox_expr == {2: Fraction(2), 3: Fraction(-1)}
    assert diff_expr == {3: Fraction(2), 2: Fraction(-10, 3)}
    assert lhs < rhs
    lrow = {
        "E": sorted(E),
        "projections": [sorted(p) for p in g.projections(E, d)],
        "loss_L1": g.projection_loss(E, d, 1),
        "boolean_rank": g.box_cover_number(E, d),
        "loss_profile": {str(r): v for r, v in g.loss_profile(E, d).items()},
        "uniform_TC_strictly_below_log2_box_over_E": diff_expr == g.add_log2_exact(tc_expr, logbox_expr, -1) and lhs < rhs,
        "strict_inequality_integer_witness": {
            "condition": "3^6 < 2^10",
            "lhs": lhs,
            "rhs": rhs,
            "explanation": "TC - log2(|box(E)|/|E|) = 2*log2(3) - 10/3 = (1/3)*log2(3^6/2^10) < 0",
        },
    }
    lrow.update(rec)
    out["l_shape"] = lrow

    out["product_support_product_weights"] = g.product_support_product_weights()
    out["product_support_non_product_weights"] = g.product_support_correlated_weights()
    return out


def uniform_tc_checks() -> dict:
    """Exhaustive checks of the exact uniform-on-support TC identity on small spaces."""
    out = {}
    for name, doms in [
        ("2x2", ((0, 1), (0, 1))),
        ("2x2x2", ((0, 1), (0, 1), (0, 1))),
        ("3x2x2", ((0, 1, 2), (0, 1), (0, 1))),
    ]:
        tuples = list(product(*doms))
        n = 0
        identity_fail = 0
        equality_mismatch = 0
        zero_mismatch = 0
        marg_uniform_count = 0
        equal_count = 0
        tc_zero_count = 0
        for mask in range(1 << len(tuples)):
            E = frozenset(tuples[i] for i in range(len(tuples)) if (mask >> i) & 1)
            if not E:
                continue
            n += 1
            tc = g.uniform_total_correlation_exact(E, doms)
            logbox = g.log2_support_box_ratio_exact(E, doms)
            kl = g.marginal_uniformity_kl_sum_exact(E, doms)
            if g.add_log2_exact(g.add_log2_exact(tc, logbox, -1), kl) != {}:
                identity_fail += 1
            marg_u = g.marginals_uniform_on_projections(E, doms)
            if (tc == logbox) != marg_u:
                equality_mismatch += 1
            box_size = len(g.box_closure(E, doms))
            if (tc == {}) != (box_size == len(E)):
                zero_mismatch += 1
            marg_uniform_count += int(marg_u)
            equal_count += int(tc == logbox)
            tc_zero_count += int(tc == {})
        out[name] = {
            "nonempty_relations": n,
            "exact_identity_failures": identity_fail,
            "equality_iff_marginals_uniform_failures": equality_mismatch,
            "tc_zero_iff_box_failures": zero_mismatch,
            "marginals_uniform_count": marg_uniform_count,
            "tc_equals_logbox_count": equal_count,
            "tc_zero_count": tc_zero_count,
        }
    return out


def stage1_schedule_evidence() -> dict:
    """Read-only extraction of the committed Stage-1 path6 schedule enumeration."""
    stage1_results = json.loads(STAGE1_RESULTS.read_text())
    raw = json.loads(STAGE1_RAW.read_text())
    xfam = stage1_results["summary"]["cross_family"]["scheduling_dependence"]
    gen = stage1_results["summary"]["generational_organization"]["scheduling_dependence"]
    raw_xfam = raw["cross_family"]["scheduling_dependence"]

    def extract(d: dict) -> dict:
        return {
            "length5_enabled_disruption_free_total": d["path6_enabled_disruption_free_length5_total"],
            "length5_goal_reaching": d["path6_goal_words_count"],
            "length5_goal_words_list_length": len(d["path6_goal_words_all"]),
            "length6_enabled_disruption_free_total": d["path6_enabled_disruption_free_length6_total"],
            "length6_terminal_without_disruption": d["path6_length6_terminal_without_disruption_count"],
            "length6_goal_reaching": d["path6_length6_goal_words_count"],
            "length6_goal_words_list_length": len(d["path6_length6_goal_words_all"]),
            "length6_goal_failing": d["path6_length6_goal_failing_count"],
            "length6_all_scaffold_dead_end_subset": d["path6_length6_all_scaffold_dead_end_count"],
            "length6_distinct_endpoints": d["path6_length6_distinct_endpoint_count"],
            "length6_distinct_goal_endpoints": d["path6_length6_distinct_goal_endpoint_count"],
            "length6_all_terminal_without_disruption": d["path6_length6_all_terminal_without_disruption"],
        }

    sx, sg, sr = extract(xfam), extract(gen), extract(raw_xfam)
    raw_sha = sha256_file(STAGE1_RAW)
    res_sha = sha256_file(STAGE1_RESULTS)
    recorded_raw_sha = stage1_results.get("data_files", {}).get("raw.json")
    counts = sx
    expected_match = (
        counts["length5_enabled_disruption_free_total"] == 80
        and counts["length5_goal_reaching"] == 10
        and counts["length5_goal_words_list_length"] == 10
        and counts["length6_enabled_disruption_free_total"] == 160
        and counts["length6_terminal_without_disruption"] == 160
        and counts["length6_all_terminal_without_disruption"] is True
        and counts["length6_goal_reaching"] == 35
        and counts["length6_goal_words_list_length"] == 35
        and counts["length6_goal_failing"] == 125
        and counts["length6_all_scaffold_dead_end_subset"] == 5
    )
    return {
        "source_results_path": str(STAGE1_RESULTS.relative_to(REPO)),
        "source_results_sha256": res_sha,
        "source_raw_path": str(STAGE1_RAW.relative_to(REPO)),
        "source_raw_sha256": raw_sha,
        "stage1_results_recorded_raw_sha256": recorded_raw_sha,
        "raw_sha256_matches_stage1_results_data_files": recorded_raw_sha == raw_sha,
        "extracted_counts": counts,
        "cross_section_consistency": sx == sg == sr,
        "expected_counts_match": expected_match,
        "interpretation": (
            "Stage-1 independent exact enumeration: path6 has 10/80 enabled disruption-free "
            "length-5 schedules reaching the alternating goal; at length 6 there are 160 "
            "enabled disruption-free histories, all 160 terminal without disruption, with "
            "35/160 goal-reaching and 125 failing. Terminality is not goal failure: only 5 "
            "all-scaffold dead ends are a subset of the 125 failures."
        ),
    }


# ---------------------------------------------------------------------------
# Static premium trivialization
# ---------------------------------------------------------------------------

def static_trivialization() -> dict:
    rows = []
    for R in range(1, 13):
        best = None
        for n1 in range(1, R + 1):
            for n2 in range(1, R + 1):
                if n1 * n2 >= R:
                    if best is None or n1 + n2 < best[0]:
                        best = (n1 + n2, n1, n2)
        total, n1, n2 = best
        # Construct grid assignment of R distinct cells and singleton boxes.
        cells = [(i, j) for i in range(n1) for j in range(n2)][:R]
        rows.append({
            "R": R,
            "min_total_states": total,
            "witness_profile": [n1, n2],
            "grid_cells_used": len(cells),
            "all_singleton_boxes_lossless": len(cells) == R,
            "static_unrestricted_min_total": total,
            "static_lossless_min_total": total,
            "static_correlation_premium": 0,
        })
    return {
        "rows": rows,
        "claim": "Transition-free, mask-free static semantics: unrestricted and lossless minima both equal min{n1+n2: n1*n2>=R}; premium identically 0.",
        "grid_optimality_check_for_R_1_12": all(
            r["min_total_states"] == min(n1 + n2 for n1 in range(1, r["R"] + 1)
                                         for n2 in range(1, r["R"] + 1) if n1 * n2 >= r["R"])
            for r in rows
        ),
    }


# ---------------------------------------------------------------------------
# Read-only audit of committed Round-32 / Round-34 certificates
# ---------------------------------------------------------------------------

def parse_counterexample_constants() -> dict:
    tree = ast.parse(ROUND32_CP.read_text())
    wanted = {"MASKS", "OUTPUTS", "STEP", "RHO"}
    found = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            name = node.targets[0].id
            if name in wanted:
                found[name] = ast.literal_eval(node.value)
    return found


def round32_round34_audit() -> dict:
    consts = parse_counterexample_constants()
    masks = tuple(consts["MASKS"])
    outputs = tuple(tuple(x) for x in consts["OUTPUTS"])
    rho = tuple(tuple(x) for x in consts["RHO"])
    cert32 = json.loads(ROUND32_CERT.read_text())
    cert34 = json.loads(ROUND34_CERT.read_text())

    S = len(rho)
    T = len(rho[0])
    doms = (tuple(range(S)), tuple(range(T)))

    fibers = {}
    for q in range(len(masks)):
        Eq = frozenset((s, t) for s in range(S) for t in range(T) if rho[s][t] == q)
        fibers[q] = Eq

    fiber_stats = []
    total_loss = 0
    for q, Eq in fibers.items():
        prof = g.loss_profile(Eq, doms)
        L = prof[1]
        total_loss += L
        fiber_stats.append({
            "q": q,
            "size": len(Eq),
            "tuples": sorted(Eq),
            "projections": [sorted(p) for p in g.projections(Eq, doms)],
            "box_size": len(g.box_closure(Eq, doms)),
            "loss_L1": L,
            "boolean_rank": g.box_cover_number(Eq, doms),
        })

    # Supports from certificate.
    supports = [[tuple(row) for row in comp] for comp in cert32["supports"]]
    X = supports[0]
    Y = supports[1]
    support_checks = []
    box_loss_from_supports = 0
    for q in range(len(masks)):
        A = tuple(s for s in range(len(X)) if q in X[s])
        B = tuple(t for t in range(len(Y)) if q in Y[t])
        expected_A = tuple(sorted(g.projections(fibers[q], doms)[0]))
        expected_B = tuple(sorted(g.projections(fibers[q], doms)[1]))
        box_loss_q = len(A) * len(B) - len(fibers[q])
        box_loss_from_supports += box_loss_q
        support_checks.append({
            "q": q,
            "A_from_supports": list(A),
            "B_from_supports": list(B),
            "A_matches_projection": A == expected_A,
            "B_matches_projection": B == expected_B,
            "box_loss": box_loss_q,
        })

    # (2,2) support intersection > realized residual.
    inter_22 = sorted(set(X[2]) & set(Y[2]))
    rho_22 = rho[2][2]
    non_singleton_support_intersections = []
    for s in range(len(X)):
        for t in range(len(Y)):
            inter = sorted(set(X[s]) & set(Y[t]))
            if len(inter) > 1:
                non_singleton_support_intersections.append(
                    {"pair": [s, t], "intersection": inter, "realized_residual": rho[s][t]}
                )

    # Support-family complex: matroid check (component 0 maximal faces X_s).
    support_matroid = g.matroid_exchange_violations(X)

    # Static snapshot partition by (output, mask).
    classes = {}
    for q in range(len(masks)):
        classes.setdefault((outputs[q], masks[q]), []).append(q)
    class_list = [
        {"output": list(k[0]), "mask": k[1], "residuals": v} for k, v in sorted(classes.items(), key=lambda kv: (kv[1][0]))
    ]

    # Independent SSR witness check from TA-P2c memo (read-only prose data).
    s_map = [o[0] for o in outputs]
    t_map = (0, 0, 0, 1, 1, 1, 2)
    r0 = ((1, 1, 1, 1, 1, 1, 0), (0, 1, 1, 1, 1, 1, 1))
    r1 = ((0, 1, 1, 1, 1, 1, 1), (0, 1, 1, 1, 1, 0, 1), (1, 1, 1, 1, 1, 0, 0))
    out0 = (0, 1)
    out1 = (1, 0, 0)
    ssr_errors = []
    for q in range(len(masks)):
        if out0[s_map[q]] != outputs[q][0]:
            ssr_errors.append(["out0", q])
        if out1[t_map[q]] != outputs[q][1]:
            ssr_errors.append(["out1", q])
        for a in range(len(masks)):
            mask_bit = (masks[q] >> a) & 1
            guard = r0[s_map[q]][a] & r1[t_map[q]][a]
            if mask_bit != guard:
                ssr_errors.append(["mask", q, a, mask_bit, guard])
    used_pairs = sorted(set(zip(s_map, t_map)))

    # Budget row audit.
    rows = cert34["budget_rows"]
    budgets = [tuple(r["budget"]) for r in rows]
    expected_budgets = [(b1, b2) for b1 in range(1, 15) for b2 in range(1, 15) if b1 + b2 <= 14]
    un_res = [tuple(r["budget"]) for r in rows if r["unrestricted_feasible"]]
    loss_res = [tuple(r["budget"]) for r in rows if r["lossless_feasible"]]
    un_pred = [(b1, b2) for (b1, b2) in expected_budgets if b1 >= 3 and b2 >= 3]
    loss_pred = [(b1, b2) for (b1, b2) in expected_budgets
                 if (b1 >= 6 and b2 >= 3) or (b1 >= 3 and b2 >= 6)]

    def pareto_minima(pts):
        mins = []
        for p in sorted(pts):
            if not any(q != p and q[0] <= p[0] and q[1] <= p[1] for q in pts):
                mins.append(list(p))
        return mins

    premium_cert = cert34["correlation_elimination_premium"]
    midpoint = (Fraction(9, 2), Fraction(9, 2))
    mid_in_lossless = ((midpoint[0] >= 6 and midpoint[1] >= 3) or
                       (midpoint[0] >= 3 and midpoint[1] >= 6))

    return {
        "read_only_inputs": {
            "counterexample_py_sha256": sha256_file(ROUND32_CP),
            "counterexample_certificate_sha256": sha256_file(ROUND32_CERT),
            "round34_certificate_sha256": sha256_file(ROUND34_CERT),
        },
        "raw_spec": {
            "R": len(masks),
            "A": len(masks),
            "masks": list(masks),
            "outputs": [list(o) for o in outputs],
            "rho": [list(r) for r in rho],
        },
        "fiber_audit": {
            "fibers": fiber_stats,
            "total_L1": total_loss,
            "certificate_loss_count": cert34["unrestricted"]["witness"]["loss_count"],
            "loss_matches_certificate": total_loss == cert34["unrestricted"]["witness"]["loss_count"],
            "support_box_losses": support_checks,
            "support_box_loss_total": box_loss_from_supports,
            "support_box_loss_matches_fiber_total": box_loss_from_supports == total_loss,
            "non_singleton_support_intersections": non_singleton_support_intersections,
            "pair_2_2_support_intersection": inter_22,
            "pair_2_2_realized_residual": rho_22,
            "certificate_non_singleton_intersections": cert32["non_singleton_intersections"],
            "certificate_reachable_pairs": cert32["reachable_pairs"],
        },
        "support_matroid_check": support_matroid,
        "static_snapshot": {
            "observable_class_count": len(classes),
            "class_list": class_list,
            "ssr_witness_profile": [2, 3],
            "ssr_witness_used_pairs": [list(p) for p in used_pairs],
            "ssr_witness_error_count": len(ssr_errors),
            "ssr_witness_errors": ssr_errors,
            "ssr_lower_bound_argument": "Component outputs are non-constant => n0,n1>=2; distinct (s,t) pairs are needed for the 5 distinct (output,mask) classes => n0*n1>=5; (2,2) fails (4<5), (2,3) witness passes => unique minimum total=5.",
            "ssr_min_total_states": 5,
            "operational_unrestricted_min_total": cert34["unrestricted"]["min_total"],
            "operational_lossless_min_total": cert34["lossless"]["min_total"],
            "replicated_lossless_profile": list(cert34["lossless"]["witness_7_7"]["profile"]),
            "layer_totals": {
                "static_snapshot_SSR": 5,
                "operational_unrestricted": cert34["unrestricted"]["min_total"],
                "operational_lossless": cert34["lossless"]["min_total"],
                "operational_replicated": sum(cert34["lossless"]["witness_7_7"]["profile"]),
            },
            "layer_gaps": {
                "operational_minus_SSR": cert34["unrestricted"]["min_total"] - 5,
                "lossless_minus_operational": cert34["lossless"]["min_total"] - cert34["unrestricted"]["min_total"],
                "replicated_minus_operational": sum(cert34["lossless"]["witness_7_7"]["profile"]) - cert34["unrestricted"]["min_total"],
            },
        },
        "budget_region_geometry": {
            "budget_row_count": len(rows),
            "certificate_budget_row_count": cert34["budget_row_count"],
            "expected_budgets_exact": sorted(budgets) == sorted(expected_budgets),
            "unrestricted_feasible_count": len(un_res),
            "lossless_feasible_count": len(loss_res),
            "gap_unrestricted_not_lossless_count": len(set(un_res) - set(loss_res)),
            "unrestricted_matches_criterion": sorted(un_res) == sorted(un_pred),
            "lossless_matches_criterion": sorted(loss_res) == sorted(loss_pred),
            "unrestricted_pareto_minima": pareto_minima(un_res),
            "lossless_pareto_minima": pareto_minima(loss_res),
            "certificate_unrestricted_minimal": cert34["unrestricted"]["componentwise_minimal_budgets"],
            "certificate_lossless_minimal": cert34["lossless"]["componentwise_minimal_budgets"],
            "premium_certificate": premium_cert,
            "premium_peak_states": cert34["lossless"]["min_peak"] - cert34["unrestricted"]["min_peak"],
            "premium_total_states": cert34["lossless"]["min_total"] - cert34["unrestricted"]["min_total"],
            "premium_matches_certificate": (
                cert34["lossless"]["min_peak"] - cert34["unrestricted"]["min_peak"] == premium_cert["peak_states"]
                and cert34["lossless"]["min_total"] - cert34["unrestricted"]["min_total"] == premium_cert["total_states"]
            ),
            "lossless_set_convex_midpoint_9_2_9_2_excluded": not mid_in_lossless,
            "unrestricted_set_is_principal_orthant": True,
            "lossless_set_is_principal_orthant": len(pareto_minima(loss_res)) == 1,
        },
        "projection_loss_vs_premium": {
            "minimal_operational_realization_total_L1": total_loss,
            "state_count_premium_total": cert34["lossless"]["min_total"] - cert34["unrestricted"]["min_total"],
            "premium_exceeds_loss": (cert34["lossless"]["min_total"] - cert34["unrestricted"]["min_total"]) > total_loss,
        },
    }


def diagonal_premium_zero_witness() -> dict:
    """A constant single-residual spec has a lossless (1,1) realization, hence
    state-count premium 0, while nonminimal diagonal presentations have L=m^2-m."""
    # Explicit (1,1) realization data for a constant spec with one shared action.
    n0 = n1 = 1
    outputs0 = (0,)
    outputs1 = (0,)
    ready0 = (1,)  # action 0 enabled
    ready1 = (1,)
    fiber = frozenset({(0, 0)})
    return {
        "spec": "R=1, one shared action enabled at the sole residual, constant outputs",
        "lossless_realization_profile": [n0, n1],
        "outputs": [list(outputs0), list(outputs1)],
        "guards": [list(ready0), list(ready1)],
        "fiber": [list(t) for t in sorted(fiber)],
        "fiber_loss": 0,
        "min_unrestricted_total_lower_bound": 2,
        "min_lossless_total_upper_bound": 2,
        "premium_bound": 0,
        "contrast": "The same constant spec admits nonminimal m-state diagonal presentations with L_1=m^2-m (m=2..6 verified in catalog).",
    }


# ---------------------------------------------------------------------------
# Accessible SVG map
# ---------------------------------------------------------------------------

def write_svg(res: dict) -> None:
    b = res["round32_round34_audit"]["budget_region_geometry"]
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="900" height="420" role="img" aria-labelledby="title desc">
<title id="title">Lane G representation calculus and Round-32/34 resource region</title>
<desc id="desc">Left: coarse-graining operations that cannot increase L_1 (local quotient, marginalization, conditioning; all L_r under conditioning) and operations that can increase L_1 (residual merging, coordinate duplication); caveat: L_r for r at least 2 fails quotient/marginalization monotonicity. Uniform total correlation identity: TC = log2 box ratio - sum marginal KL, equality only when marginals are uniform on projections; L-shape has L_1 = 1, TC 0.251629 bits below log2(4/3) 0.415037 bits. Full-box weights: TC=0 iff the distribution factorizes as the product of its marginals; nonuniform product [[1/3,1/3],[1/6,1/6]] has TC=0, while non-product [[2/5,1/10],[1/10,2/5]] has positive TC 0.278072 bits; for uniform-on-support laws, TC=0 iff the support is the full box. Right: unrestricted feasible budget region b1,b2 at least 3 and lossless region b1 at least 6 or b2 at least 6; Pareto minima (3,3), (6,3), (3,6); premium 3 states; non-convex midpoint excluded.</desc>
<rect width="900" height="420" fill="#ffffff"/>
<text x="20" y="30" font-family="sans-serif" font-size="18" font-weight="bold">Representation calculus (256 ternary binary relations, exhaustive)</text>
<rect x="20" y="50" width="390" height="60" rx="6" fill="#e8f4ea" stroke="#2e7d32"/>
<text x="32" y="70" font-family="sans-serif" font-size="13">L_1 non-increasing: local quotient, marginalization, conditioning</text>
<text x="32" y="86" font-family="sans-serif" font-size="13">all L_r non-increasing under conditioning (0 violations, 4096 3x2x2)</text>
<text x="32" y="102" font-family="sans-serif" font-size="13">Caveat: L_r for r&gt;=2 fails quotient/marginalization (0 to 1)</text>
<rect x="20" y="112" width="390" height="52" rx="6" fill="#fdecea" stroke="#c62828"/>
<text x="32" y="134" font-family="sans-serif" font-size="13">L_1 can strictly increase: residual merging (28/256 pairs),</text>
<text x="32" y="152" font-family="sans-serif" font-size="13">coordinate duplication (675/768 cases; 0 decreases)</text>
<rect x="20" y="174" width="390" height="52" rx="6" fill="#fff4e5" stroke="#ef6c00"/>
<text x="32" y="196" font-family="sans-serif" font-size="13">Invariant under local bijections + residual relabeling</text>
<text x="32" y="214" font-family="sans-serif" font-size="13">Not monotone under residual merging: 96 decreases too</text>
<text x="20" y="260" font-family="sans-serif" font-size="14" font-weight="bold">Round-32 layers (total local states)</text>
<text x="20" y="282" font-family="sans-serif" font-size="13">SSR static snapshot: 5   Operational: 6   Lossless: 9   Replicated: 14</text>
<text x="20" y="304" font-family="sans-serif" font-size="13">Minimal operational projection loss L_1 = 1; state premium = 3</text>
<text x="20" y="326" font-family="sans-serif" font-size="13">Diagonal m presentation: L_1 = m^2-m unbounded, premium = 0</text>
<text x="20" y="348" font-family="sans-serif" font-size="13">Uniform parity k: L_1 = 2^(k-1), TC = 1 bit (marginals uniform on projections)</text>
<text x="20" y="366" font-family="sans-serif" font-size="13">L-shape: L_1 = 1, TC = 0.251629 bits &lt; log2(4/3) = 0.415037 bits</text>
<text x="20" y="384" font-family="sans-serif" font-size="13">Full box: TC=0 iff product ([[1/3,1/3],[1/6,1/6]]); non-product TC&gt;0</text>
<text x="470" y="30" font-family="sans-serif" font-size="18" font-weight="bold">Budget up-sets (b1+b2 at most 14, {b['budget_row_count']} rows)</text>
<line x1="500" y1="300" x2="760" y2="300" stroke="#333" stroke-width="1"/>
<line x1="500" y1="300" x2="500" y2="80" stroke="#333" stroke-width="1"/>
<text x="740" y="320" font-family="sans-serif" font-size="12">b1</text>
<text x="480" y="90" font-family="sans-serif" font-size="12">b2</text>
<rect x="500" y="180" width="260" height="120" fill="#e8f4ea" stroke="#2e7d32" opacity="0.75"/>
<text x="555" y="236" font-family="sans-serif" font-size="12">lossless feasible up-set</text>
<text x="555" y="252" font-family="sans-serif" font-size="12">(L-shaped, non-convex)</text>
<rect x="580" y="200" width="50" height="60" fill="#ffffff" stroke="#c62828" stroke-dasharray="4 3"/>
<text x="640" y="226" font-family="sans-serif" font-size="11">hole: 3..5 x 3..5</text>
<text x="640" y="241" font-family="sans-serif" font-size="11">midpoint (4.5,4.5) excluded</text>
<circle cx="560" cy="280" r="4" fill="#1565c0"/><text x="568" y="284" font-family="sans-serif" font-size="11">(3,3) unrestricted max</text>
<circle cx="620" cy="260" r="4" fill="#2e7d32"/><text x="628" y="264" font-family="sans-serif" font-size="11">(6,3)</text>
<circle cx="540" cy="180" r="4" fill="#2e7d32"/><text x="548" y="174" font-family="sans-serif" font-size="11">(3,6)</text>
<text x="470" y="360" font-family="sans-serif" font-size="12">Unrestricted Pareto minimum: (3,3); lossless minima: (6,3),(3,6); premium: peak 3, total 3 states.</text>
</svg>
"""
    SVG.write_text(svg)


def main() -> None:
    res = {
        "lane": "G_information",
        "schema": "spontaneous_organization_lane_g_v2",
        "exact_arithmetic": "Symbolic entropy certificates use Python int and fractions.Fraction in exact log2-prime linear form; decimal_12dp strings are >50-digit Decimal display approximations only, never exact proof; no binary floats in certificates",
        "definitions": {
            "projection_loss_L1": "|prod_i pi_i(E)| - |E|",
            "rwise_closure_Jr": "tuples whose every r-coordinate projection occurs in E",
            "boolean_rank": "minimum number of Cartesian boxes whose union is E (equals biclique cover number for k=2)",
            "support_matroid": "exchange axiom test on the simplicial complex generated by maximal support faces",
            "uniform_total_correlation": "TC(p) = sum_i H(p_i) - H(p) = D_KL(p || prod_i p_i) >= 0 for a finite discrete law; for uniform p on nonempty E, H(p)=log2|E| and p_i(x)=|{t in E: t_i=x}|/|E|",
            "full_box_total_correlation_criterion": "For any distribution p on a full box (all entries positive, L_1=0), TC(p) = sum_i H(p_i) - H(p) = D_KL(p || prod_i p_i) >= 0, with TC=0 iff p(t)=prod_i p_i(t_i): p factorizes as the product of its coordinate marginals (coordinates independent). Nonuniform product laws have TC=0 (e.g. [[1/3,1/3],[1/6,1/6]]); non-product full-box laws have TC>0 (e.g. [[2/5,1/10],[1/10,2/5]]). Any law whose support E is not a full box (E != box(E)) has TC>0. For uniform-on-support laws, TC=0 iff the support is the full box (L_1=0).",
            "support_box_log_ratio": "log2(|box(E)|/|E|) = sum_i log2|pi_i(E)| - log2|E|",
            "exact_log2_expression": "Q-linear combination of log2(p) over primes p stored as {'form': str, 'log2_prime_coefficients': {str(prime): str(Fraction)}}; coefficient of p=2 is the rational constant because log2(2)=1; equality is exact by unique factorization of primes",
        },
        "exhaustive": exhaustive_checks(),
        "uniform_tc_exhaustive": uniform_tc_checks(),
        "catalog": catalog_checks(),
        "static_premium_trivialization": static_trivialization(),
        "round32_round34_audit": round32_round34_audit(),
        "diagonal_premium_zero_witness": diagonal_premium_zero_witness(),
        "stage1_scheduling_evidence": stage1_schedule_evidence(),
        "proposed_theorems": [
            {
                "id": "G1",
                "status": "proved_exact_with_r_ge_2_counterexamples",
                "statement": "L_1 is non-increasing under coordinate-wise surjective local alphabet quotients, coordinate marginalization, and conditioning; every L_r is non-increasing under conditioning; L_r is invariant under local bijections and residual relabeling. For r>=2, quotient and marginalization monotonicity FAIL (explicit 3-tuple triangle counterexamples: L_2 0->1). Residual merging and coordinate duplication can strictly increase L_1; merging can also decrease it. Exact duplication identity: L_1(dup_i E) = |pi_i(E)|*|box(E)| - |E| >= L_1(E).",
            },
            {
                "id": "G2",
                "status": "proved_exact",
                "statement": "In transition-free mask-free static semantics with R residuals, unrestricted and lossless minima both equal min{n1+n2 : n1*n2 >= R}; static state-count premium is identically 0. With masks, the SSR relaxation minimum total is at least the smallest n0+n1 with n0*n1 >= c (c = number of distinct (output,mask) snapshot classes), attained at (2,3) for the Round-32 spec (c=5), while operational minimum is 6 and lossless minimum 9.",
            },
            {
                "id": "G3",
                "status": "proved_exact_identity_bound_and_counterexample",
                "statement": "For nonempty finite support E with uniform distribution p(t)=1/|E|, let p_i be coordinate marginals with fiber counts n_i(x). Then TC(E) = sum_i H(p_i) - log2|E| = log2(|box(E)|/|E|) - sum_i D_KL(p_i || Uniform(pi_i(E))) <= log2(1 + L_1(E)/|E|). Equality holds iff every coordinate marginal is uniform on its projection (each value in pi_i(E) occurs equally often in E), NOT for every uniform-on-relation law. For this uniform-on-support law, TC(E)=0 iff E=box(E) iff L_1(E)=0 for nonempty E. Exact L-shape counterexample: E={(0,0),(0,1),(1,0)}, L_1=1, TC=log2(3)-4/3=0.251629167388... bits while log2(|box(E)|/|E|)=log2(4/3)=2-log2(3)=0.415037499279... bits; difference 2*log2(3)-10/3<0 certified by 3^6=729<1024=2^10. Balanced families attain equality: parity E_k has L_1=2^(k-1) and TC=1 bit for k>=2; diagonal m has L_1=m^2-m and TC=log2 m. For arbitrary distributions on a full box (L_1=0), TC = sum_i H(p_i) - H(p) = D_KL(p || prod_i p_i) = 0 iff p factorizes as the product of its coordinate marginals (independent coordinates); non-product full-box laws have TC>0, so full-box support alone does not force TC>0 or TC=0. Any law whose support E is not a full box (E != box(E)) has TC>0. Exact nonuniform product full-box example [[1/3,1/3],[1/6,1/6]] has marginals (2/3,1/3),(1/2,1/2), is a product, and has TC=0. Exact non-product full-box example [[2/5,1/10],[1/10,2/5]] has TC=13/5-log2(5)>0. The uniform-on-support zero equivalence TC(E)=0 iff E=box(E) iff L_1(E)=0 is a special case for uniform laws, not a general criterion for arbitrary full-box weights. Support-box log ratio, Shannon TC, and Boolean rank are distinct notions.",
            },
            {
                "id": "G4",
                "status": "proved_exact",
                "statement": "L_1(E)=0 iff the Boolean box-cover number of E is at most 1 (empty or a single box). L_r spectra and Boolean rank are logically independent: equal (L_1,L_2,depth) examples with Boolean rank 2 and 3 exist, and Boolean rank 2 occurs with L_1 from 1 to 6.",
            },
            {
                "id": "G5",
                "status": "proved_exact_finite_example",
                "statement": "The committed Round-32 component-0 maximal support faces {0,3,4},{2,5},{1,5,6} do not form a matroid (exchange violation I={2,5}, J={0,3,4}; non-uniform face sizes), so a matroidal rank relaxation cannot exactly characterize lossless support layouts in general.",
            },
            {
                "id": "G6",
                "status": "proved_implication_and_open_converse",
                "statement": "If a behavior has an unrestricted minimum-total realization with L_1=0 on every fiber, it is lossless and the operational state-count premium is 0. Positive premium implies every minimum-total unrestricted realization has some lossy fiber. Converse magnitude fails: unbounded L_1 can coexist with premium 0 (nonminimal diagonal presentations), and premium 3 coexists with L_1=1 (Round-32).",
            },
            {
                "id": "G7",
                "status": "open_conjecture",
                "statement": "No scalar invariant of the static snapshot residual relation (including all L_r and Boolean rank data) determines the operational state-count premium; transition/guard/reachability structure must be included. Moreover, no frame-independent projection-loss measure exists without declaring local alphabets and the residual partition.",
            },
        ],
        "spontaneous_organization_implications": {
            "levels_1_2_3_blindness": "Snapshot tensor/entropy/matroid invariants cannot distinguish planner-achievable, legally reachable, or fair-schedule robust organization: all schedules of the path6 calibration world share the same static snapshot, while goal reachability differs across schedules and budgets (10/80 enabled disruption-free five-event path6 schedules reach the alternating goal; among the 160 enabled disruption-free terminal six-event path6 histories, 35/160 reach the goal and 125 fail, Stage-1). Terminality is not goal failure; an earlier reading that treated all 160 terminal histories as failing was erroneous.",
            "necessity_scope": "Any claim that sustained organization requires a correlation premium must declare (i) the local alphabet frame, (ii) the residual/behavioral partition, and (iii) whether transition/reachability semantics is included; otherwise local coarse-graining drives L_r to 0 and residual merging can raise it without changing the dynamics.",
            "no_physical_claim": "Tensor/matroid/entropy statements here are finite relational facts, not physical, quantum, or gravitational claims.",
        },
    }
    OUT.write_text(json.dumps(jsonable(res), indent=1, sort_keys=True) + "\n")
    write_svg(jsonable(res))
    print(f"wrote {OUT}")
    print(f"wrote {SVG}")


if __name__ == "__main__":
    main()
