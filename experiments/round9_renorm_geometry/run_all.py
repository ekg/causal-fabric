"""Run all Round-9 `renorm-geometry` experiments and write data/results.json.

Command: python3 -m experiments.round9_renorm_geometry.run_all
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Dict, List, Sequence, Tuple

from experiments.round9_renorm_geometry import core

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]

AFFINE = core.affine_rules()
AFFINE_SET = {r for r, *_ in AFFINE}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


# ---------------------------------------------------------------------------
# 1. Rule sensitivity and structural cones
# ---------------------------------------------------------------------------


def section_rule_sensitivity() -> Dict[str, object]:
    counts: Dict[str, int] = {}
    for r in range(256):
        D = core.dependency_offsets(r)
        key = ",".join(str(d) for d in D) if D else "empty"
        counts[key] = counts.get(key, 0) + 1
    return {
        "dependency_offset_counts": counts,
        "affine_rules": [
            {
                "rule": r,
                "coeffs_abce": [a, b, c, e],
                "dependency_offsets": list(core.dependency_offsets(r)),
            }
            for r, a, b, c, e in AFFINE
        ],
    }


def section_structural_cones() -> Dict[str, object]:
    checks = 0
    failures = 0
    tables: Dict[str, List[Dict[str, object]]] = {}
    for r in range(256):
        D = core.dependency_offsets(r)
        key = ",".join(str(d) for d in D) if D else "empty"
        if key not in tables:
            rows = []
            for T in range(0, 7):
                offs = core.structural_cone_offsets(r, T)
                rows.append(
                    {
                        "T": T,
                        "size": len(offs),
                        "span": core.span_of_offsets(offs),
                        "min": min(offs) if offs else None,
                        "max": max(offs) if offs else None,
                    }
                )
            tables[key] = rows
        for T in range(0, 7):
            offs = core.structural_cone_offsets(r, T)
            checks += 1
            if D:
                if T == 0:
                    ok = offs == {0}
                else:
                    ok = (
                        core.span_of_offsets(offs) == T * (max(D) - min(D))
                        and min(offs) == T * min(D)
                        and max(offs) == T * max(D)
                    )
            else:
                ok = offs == ({0} if T == 0 else set())
            if not ok:
                failures += 1
    return {
        "representative_D_tables": tables,
        "span_formula_checks": checks,
        "span_formula_failures": failures,
    }


def section_additive_cones() -> Dict[str, object]:
    total = 0
    holes_pairs = 0
    max_holes = 0
    width_failures = 0
    frobenius_failures = 0
    direct_failures = 0
    subset_failures = 0
    examples: Dict[str, Dict[str, object]] = {}
    for r, a, b, c, e in AFFINE:
        co = (a, b, c, e)
        for T in range(0, 17):
            exact = core.additive_support(co, T)
            direct = core.additive_support_direct(co, T)
            struct = core.structural_cone_offsets(r, T)
            total += 1
            if exact != direct:
                direct_failures += 1
            if not exact.issubset(struct):
                subset_failures += 1
            h = len(struct) - len(exact)
            if h > 0:
                holes_pairs += 1
                max_holes = max(max_holes, h)
            if core.span_of_offsets(exact) != core.span_of_offsets(struct):
                width_failures += 1
        basis = core.additive_support(co, 1)
        for k in range(0, 5):
            T = 1 << k
            if T > 16:
                break
            got = core.additive_support(co, T)
            exp = {d << k for d in basis}
            if got != exp:
                frobenius_failures += 1
        if r in (90, 150, 102, 170, 60, 204):
            ex: Dict[str, object] = {}
            for T in (1, 2, 3, 4, 5, 8, 16):
                ex[str(T)] = {
                    "exact": sorted(core.additive_support(co, T)),
                    "structural": sorted(core.structural_cone_offsets(r, T)),
                }
            examples[str(r)] = ex
    return {
        "rule_T_pairs": total,
        "pairs_with_cancellation_holes": holes_pairs,
        "max_holes": max_holes,
        "span_equals_structural_failures": width_failures,
        "frobenius_doubling_failures": frobenius_failures,
        "frobenius_vs_direct_failures": direct_failures,
        "exact_subset_of_structural_failures": subset_failures,
        "examples": examples,
    }


# ---------------------------------------------------------------------------
# 2. Boundary influence
# ---------------------------------------------------------------------------


def section_boundary_influence() -> Dict[str, object]:
    # (a) structural boundary depths across all 256 rules (representative table)
    depth_witness: Dict[str, Dict[str, int]] = {}
    for r in (0, 30, 60, 90, 102, 150, 170, 204, 240):
        rows = {}
        for T in (1, 2, 3, 4):
            rows[str(T)] = {
                "L": core.boundary_to_site_depth(r, 8, T, "L"),
                "R": core.boundary_to_site_depth(r, 8, T, "R"),
            }
        depth_witness[str(r)] = rows

    # (b) exact linear vs structural boundary source sets for affine rules
    checks = 0
    subset_fail = 0
    strict_site_losses = 0
    depth_diffs = 0
    witnesses: List[Dict[str, object]] = []
    for r, a, b, c, e in AFFINE:
        co = (a, b, c, e)
        for w in (6, 8):
            for T in range(0, 7):
                st = core.structural_source_map(r, w, T)
                li = core.linear_source_map(co, w, T)
                for i in range(w):
                    checks += 1
                    if not set(li[i]).issubset(st[i]):
                        subset_fail += 1
                    if set(li[i]) != set(st[i]):
                        strict_site_losses += 1
                        if r in (90, 150, 102) and T <= 4 and len(witnesses) < 8:
                            witnesses.append(
                                {
                                    "rule": r,
                                    "w": w,
                                    "T": T,
                                    "site": i,
                                    "structural": sorted(map(list, st[i])),
                                    "exact": sorted(map(list, li[i].keys())),
                                }
                            )
                for side, key in (("L", "bL"), ("R", "bR")):
                    sd = core.boundary_to_site_depth(r, w, T, side)
                    ex_depth = -1
                    for j in range(w):
                        if any(src[0] == key for src in li[j]):
                            d = j if side == "L" else (w - 1 - j)
                            ex_depth = max(ex_depth, d)
                    if sd != ex_depth:
                        depth_diffs += 1

    # (c) exact Boolean influence for all 256 rules at bounded configs
    configs = [(4, 2), (5, 3), (6, 3)]
    summary: Dict[str, object] = {}
    ex_witnesses: List[Dict[str, object]] = []
    for w, T in configs:
        site_checks = 0
        strict = 0
        not_subset = 0
        rules_with_loss = 0
        for rule in range(256):
            res = core.exact_influence_small(rule, w, T)
            st = core.structural_source_map(rule, w, T)
            rule_loss = False
            for i in range(w):
                sv = set()
                for src in st[i]:
                    if src[0] == "init":
                        sv.add(src[1])
                    elif src[0] == "bL":
                        sv.add(w + 2 * src[1])
                    else:
                        sv.add(w + 2 * src[1] + 1)
                ev = set(res["per_site_vars"][i])
                site_checks += 1
                if not ev.issubset(sv):
                    not_subset += 1
                if ev != sv:
                    strict += 1
                    rule_loss = True
                    if rule in (90, 150, 102) and len(ex_witnesses) < 10:
                        ex_witnesses.append(
                            {
                                "rule": rule,
                                "w": w,
                                "T": T,
                                "site": i,
                                "structural_vars": sorted(sv),
                                "exact_vars": sorted(ev),
                            }
                        )
            if rule_loss:
                rules_with_loss += 1
        summary[f"w{w}_T{T}"] = {
            "site_checks": site_checks,
            "strict_subsets": strict,
            "not_subset_of_structural": not_subset,
            "rules_with_any_strict_loss": rules_with_loss,
        }

    # (d) independent cross-check: exact Boolean derivative of affine maps
    # equals the GF(2) linear coefficient support
    ex_lin_checks = 0
    ex_lin_failures = 0
    for r, a, b, c, e in AFFINE:
        co = (a, b, c, e)
        for w, T in ((4, 2), (5, 2), (4, 3)):
            ex = core.exact_influence_small(r, w, T)
            li = core.linear_source_map(co, w, T)
            for i in range(w):
                sv = set()
                for src in li[i]:
                    if src[0] == "init":
                        sv.add(src[1])
                    elif src[0] == "bL":
                        sv.add(w + 2 * src[1])
                    else:
                        sv.add(w + 2 * src[1] + 1)
                ex_lin_checks += 1
                if sv != set(ex["per_site_vars"][i]):
                    ex_lin_failures += 1

    return {
        "structural_depth_examples_w8": depth_witness,
        "exact_boolean_vs_linear_affine": {
            "checks": ex_lin_checks,
            "failures": ex_lin_failures,
        },
        "linear_vs_structural": {
            "source_set_checks": checks,
            "subset_failures": subset_fail,
            "strict_site_losses": strict_site_losses,
            "depth_differences": depth_diffs,
            "witnesses": witnesses,
        },
        "exact_boolean_influence": {"configs": summary, "witnesses": ex_witnesses},
    }


# ---------------------------------------------------------------------------
# 3. Coarse-graining vs minimization on finite block transducers
# ---------------------------------------------------------------------------


def _empty_cg_stats() -> Dict[str, int]:
    return {
        "cases_checked": 0,
        "descends": 0,
        "not_descends": 0,
        "reflecting": 0,
        "commutes": 0,
        "strict_reduction_when_descends": 0,
        "noninjective_not_descends": 0,
        "state_count_violations": 0,
        "commute_count_mismatches": 0,
    }


def _cg_scan_for_rules(
    rule_partitions: Sequence[Tuple[int, int, Sequence[int]]]
) -> Dict[str, object]:
    """``rule_partitions`` entries: (rule, w, pi).  Machines are cached per (rule,w)."""
    stats = _empty_cg_stats()
    machines: Dict[Tuple[int, int], Dict[str, object]] = {}
    cand_nd: List[Tuple[Tuple[int, ...], Dict[str, object]]] = []
    cand_strict: List[Tuple[Tuple[int, ...], Dict[str, object]]] = []
    cand_comm: List[Tuple[Tuple[int, ...], Dict[str, object]]] = []
    degenerate = {0, 51, 204, 255}
    for rule, w, pi in rule_partitions:
        key = (rule, w)
        if key not in machines:
            machines[key] = core.block_transducer(rule, w)
        out = core.coarsening_comparison(machines[key], pi)
        if out is None:
            continue
        stats["cases_checked"] += 1
        pi_list = list(pi)
        noninjective = len(set(pi_list)) < len(pi_list)
        if out["m_cgmin"] > out["m_min"]:
            stats["state_count_violations"] += 1
        if out["descends"]:
            stats["descends"] += 1
        else:
            stats["not_descends"] += 1
            if noninjective:
                stats["noninjective_not_descends"] += 1
        if out["reflecting"]:
            stats["reflecting"] += 1
        if out["commutes"]:
            stats["commutes"] += 1
            if not (
                out["descends"]
                and out["reflecting"]
                and out["m_cgmin"] == out["m_min"] == out["coarse_states"]
            ):
                stats["commute_count_mismatches"] += 1
        if out["descends"] and out["m_cgmin"] < out["m_min"]:
            stats["strict_reduction_when_descends"] += 1
        rec = {
            "rule": rule,
            "w": w,
            "pi": pi_list,
            "m_min": out["m_min"],
            "m_cgmin": out["m_cgmin"],
            "coarse_states": out["coarse_states"],
            "coarse_outputs": out["coarse"]["outputs"],
            "coarse_output_merge": {str(k): v for k, v in out["coarse"]["output_merge"].items()},
            "descends": out["descends"],
            "reflecting": out["reflecting"],
        }
        pref = (0 if rule not in degenerate else 1, rule, w, tuple(pi_list))
        if (not out["descends"]) and noninjective and out["m_cgmin"] >= 2:
            cand_nd.append((pref, rec))
        if out["descends"] and out["m_cgmin"] < out["m_min"]:
            rich = 0 if (noninjective and out["m_cgmin"] >= 2) else 1
            cand_strict.append(((rich,) + pref, rec))
        if out["commutes"] and out["m_min"] > 1 and noninjective and out["coarse_states"] == out["m_min"]:
            cand_comm.append((pref, rec))

    def pick(cands: List[Tuple[Tuple[int, ...], Dict[str, object]]]) -> Dict[str, object] | None:
        if not cands:
            return None
        cands_sorted = sorted(cands, key=lambda kv: kv[0])
        return cands_sorted[0][1]

    return {
        "stats": stats,
        "witness_lumpable_not_descends": pick(cand_nd),
        "witness_descends_strict_reduction": pick(cand_strict),
        "witness_commutes_nontrivial": pick(cand_comm),
    }


def section_min_coarsening() -> Dict[str, object]:
    # (a) cross-check persistent minimization of affine block transducers
    # against exact GF(2) observability rank
    cross_checks = 0
    cross_failures = 0
    min_states_affine: Dict[str, Dict[str, int]] = {}
    for r, a, b, c, e in AFFINE:
        for w in (2, 3, 4, 5):
            m = core.block_transducer(r, w)
            _cls, mmin = core.minimize_moore(m)
            rlin = len(core.observable_rowspace(core.linear_A(r, w), core.linear_output_rows(w), w))
            cross_checks += 1
            if mmin != (1 << rlin):
                cross_failures += 1
            min_states_affine.setdefault(str(r), {})[str(w)] = mmin

    # (b) w=2, all 256 rules, all 15 partitions of the 4-state space
    pairs_w2 = []
    for rule in range(256):
        for pi in core.all_partitions(4):
            pairs_w2.append((rule, 2, pi))
    scan_w2 = _cg_scan_for_rules(pairs_w2)
    scan_w2["partitions_per_rule"] = len(core.all_partitions(4))

    # (c) w=3, all 256 rules, natural partition family
    nat3 = core.natural_partitions(3)
    pairs_w3_nat = []
    for rule in range(256):
        for pi in nat3:
            pairs_w3_nat.append((rule, 3, pi))
    scan_w3_nat = _cg_scan_for_rules(pairs_w3_nat)
    scan_w3_nat["partitions_per_rule"] = len(nat3)

    # (d) w=3, all 4140 partitions, for rules whose persistent quotient at w=3
    # is non-discrete (m_min < 8), where non-commutation can occur
    merged_rules = []
    for rule in range(256):
        _cls, mmin = core.minimize_moore(core.block_transducer(rule, 3))
        if mmin < 8:
            merged_rules.append(rule)
    parts8 = core.all_partitions(8)
    pairs_w3_all = []
    for rule in merged_rules:
        for pi in parts8:
            pairs_w3_all.append((rule, 3, pi))
    scan_w3_all = _cg_scan_for_rules(pairs_w3_all)
    scan_w3_all["partitions_per_rule"] = len(parts8)
    scan_w3_all["rules_scanned"] = len(merged_rules)
    scan_w3_all["rules_scanned_note"] = "all 256 rules with persistent quotient m_min < 8 at w=3"

    # (e) w=4, all 256 rules, natural partitions
    nat4 = core.natural_partitions(4)
    pairs_w4_nat = []
    for rule in range(256):
        for pi in nat4:
            pairs_w4_nat.append((rule, 4, pi))
    scan_w4_nat = _cg_scan_for_rules(pairs_w4_nat)
    scan_w4_nat["partitions_per_rule"] = len(nat4)

    # (f) w=4 blockwise coarse-graining from all 15 local partitions of 2-bit blocks
    prods: List[Tuple[int, ...]] = []
    seen = set()
    for lp in core.all_partitions(4):
        mapping: Dict[Tuple[int, int], int] = {}
        out = []
        for s in range(16):
            b0 = s & 3
            b1 = (s >> 2) & 3
            k = (lp[b0], lp[b1])
            if k not in mapping:
                mapping[k] = len(mapping)
            out.append(mapping[k])
        t = tuple(out)
        if t not in seen:
            seen.add(t)
            prods.append(t)
    pairs_w4_block = []
    for rule in range(256):
        for pi in prods:
            pairs_w4_block.append((rule, 4, pi))
    scan_w4_block = _cg_scan_for_rules(pairs_w4_block)
    scan_w4_block["partitions_per_rule"] = len(prods)
    scan_w4_block["note"] = "product of local partitions of 2-bit blocks over w=4"

    named = {}
    named_specs = [
        ("rule3_w3_reads_x0", 3, 3, (0, 1, 0, 1, 0, 1, 0, 1)),
        ("rule60_w3_ignores_x2", 60, 3, (0, 1, 2, 3, 0, 1, 2, 3)),
        ("rule0_w4_output_partition", 0, 4, (0, 1, 0, 1, 0, 1, 0, 1, 2, 3, 2, 3, 2, 3, 2, 3)),
        ("rule1_w3_pi_collapse", 1, 3, (0, 1, 2, 3, 4, 5, 6, 5)),
        ("rule12_w4_blockwise", 12, 4, (0, 0, 1, 2, 0, 0, 1, 2, 3, 3, 4, 5, 6, 6, 7, 8)),
    ]
    for label, rule, w, pi in named_specs:
        out = core.coarsening_comparison(core.block_transducer(rule, w), pi)
        assert out is not None
        named[label] = {
            "rule": rule,
            "w": w,
            "pi": list(pi),
            "m_min": out["m_min"],
            "m_cgmin": out["m_cgmin"],
            "coarse_states": out["coarse_states"],
            "coarse_outputs": out["coarse"]["outputs"],
            "coarse_output_merge": {str(k): v for k, v in out["coarse"]["output_merge"].items()},
            "descends": out["descends"],
            "reflecting": out["reflecting"],
            "commutes": out["commutes"],
        }

    return {
        "model_notes": "block transducer T_R(w), persistent Moore minimization, state coarse-graining pi:X->A with finest compatible coarse output",
        "named_witnesses": named,
        "min_state_crosscheck_linear": {
            "checks": cross_checks,
            "failures": cross_failures,
            "affine_min_states": min_states_affine,
        },
        "scan_w2_all_partitions_all_rules": scan_w2,
        "scan_w3_natural_all_rules": scan_w3_nat,
        "scan_w3_all_partitions_merged_rules": scan_w3_all,
        "scan_w4_natural_all_rules": scan_w4_nat,
        "scan_w4_blockwise_2x2_all_rules": scan_w4_block,
    }


# ---------------------------------------------------------------------------
# 4. Linear coarse-graining algebra over GF(2)
# ---------------------------------------------------------------------------


def section_linear_coarsening() -> Dict[str, object]:
    stats = {
        "cases": 0,
        "lumpable": 0,
        "descends": 0,
        "not_descends": 0,
        "not_descends_nontrivial_kernel": 0,
        "reflecting": 0,
        "commutes": 0,
        "strict_reduction": 0,
        "state_dim_violations": 0,
        "commutes_with_nontrivial_kernel": 0,
        "rules_with_full_rank": [],
        "rules_with_rank_deficiency": [],
    }
    witnesses: Dict[str, Dict[str, object]] = {}
    per_rule_counts: Dict[str, Dict[str, int]] = {}
    widths = (3, 4, 5)
    subspaces = {w: core.all_subspaces(w) for w in widths}

    def record_witness(kind: str, score: Tuple[int, ...], rec: Dict[str, object]) -> None:
        cur = witnesses.get(kind)
        if cur is None or score < cur["_score"]:  # type: ignore[operator]
            rec2 = dict(rec)
            rec2["_score"] = score
            witnesses[kind] = rec2

    for r, a, b, c, e in AFFINE:
        lin_stats = {
            "lumpable": 0,
            "descends": 0,
            "reflecting": 0,
            "commutes": 0,
            "strict_reduction": 0,
        }
        for w in widths:
            for K in subspaces[w]:
                res = core.linear_coarsening_rowspace(r, w, K)
                stats["cases"] += 1
                if not res["lumpable"]:
                    continue
                stats["lumpable"] += 1
                lin_stats["lumpable"] += 1
                kd = int(res["kernel_dim"])
                cb = int(res["coarse_bits"])
                rm = int(res["r_micro"])
                rc = int(res["r_coarse"])
                if rc > rm:
                    stats["state_dim_violations"] += 1
                if res["descends"]:
                    stats["descends"] += 1
                    lin_stats["descends"] += 1
                else:
                    stats["not_descends"] += 1
                    if 0 < kd < w:
                        stats["not_descends_nontrivial_kernel"] += 1
                if res["reflecting"]:
                    stats["reflecting"] += 1
                    lin_stats["reflecting"] += 1
                if res["commutes"]:
                    stats["commutes"] += 1
                    lin_stats["commutes"] += 1
                    if kd > 0:
                        stats["commutes_with_nontrivial_kernel"] += 1
                if res["strict_reduction"]:
                    stats["strict_reduction"] += 1
                    lin_stats["strict_reduction"] += 1
                rec = {
                    "rule": r,
                    "w": w,
                    "kernel": sorted(K),
                    "kernel_dim": kd,
                    "coarse_bits": cb,
                    "r_micro": rm,
                    "r_coarse": rc,
                    "descends": res["descends"],
                    "reflecting": res["reflecting"],
                    "commutes": res["commutes"],
                    "coarse_transition": res.get("coarse_transition", []),
                }
                pref = (
                    0 if r == 90 else (1 if r not in (0, 51, 204, 255) else 2),
                    r,
                    w,
                    sorted(K),
                )
                if res["commutes"] and rm > 1 and kd > 0:
                    record_witness("commutes_nontrivial_kernel", pref, rec)
                if res["strict_reduction"] and not res["commutes"] and 0 < kd < w:
                    cb_rank = 0 if cb >= 2 else 1
                    record_witness(
                        "strict_reduction_not_commutes",
                        (cb_rank,) + pref,
                        rec,
                    )
                if (not res["descends"]) and 0 < kd < w:
                    record_witness("not_descends_nontrivial_kernel", pref, rec)
        per_rule_counts[str(r)] = lin_stats
        ranks = {
            w: len(
                core.observable_rowspace(
                    core.linear_A(r, w), core.linear_output_rows(w), w
                )
            )
            for w in widths
        }
        if all(ranks[w] == w for w in widths):
            stats["rules_with_full_rank"].append(r)
        else:
            stats["rules_with_rank_deficiency"].append(r)

    for kind in list(witnesses):
        witnesses[kind].pop("_score", None)
    return {
        "scan": stats,
        "widths": list(widths),
        "per_rule_counts": per_rule_counts,
        "witnesses": witnesses,
    }


# ---------------------------------------------------------------------------
# 5. Frobenius / decimation geometry
# ---------------------------------------------------------------------------


def section_frobenius() -> Dict[str, object]:
    checks = []
    failures = 0
    for r, a, b, c, e in AFFINE:
        for k in range(0, 5):
            chk = core.frobenius_check(r, 17, k)
            failures += int(chk["failures"])
            checks.append(chk)
    # wrap/collision witness on a small ring N=8 at T=8
    wrap = {}
    for r in (90, 150, 204):
        co = core.affine_coeffs(r)
        a, b, c, e = co
        N = 8
        T = 8
        stencil = sorted({(-T) % N, 0, T % N})
        effective_coeff = (a + b + c) & 1
        wrap[str(r)] = {
            "N": N,
            "k": 3,
            "T": T,
            "distinct_offsets_mod_N": stencil,
            "all_linear_terms_collide_to_site0": len(stencil) == 1,
            "effective_single_site_coefficient": effective_coeff,
            "identity_holds_on_ring": core.frobenius_check(r, N, 3)["failures"] == 0,
        }
    return {
        "operator_identity": {
            "rule_k_checks": len(checks),
            "N": 17,
            "failures": failures,
            "statement": "L^{2^k} = a S^{-2^k} + b I + c S^{2^k} for all 16 affine rules, k=0..4, N=17",
        },
        "ring_wrap_stencil_collision_witness": wrap,
    }


# ---------------------------------------------------------------------------
# 6. Distance distortion and coarse cone radius
# ---------------------------------------------------------------------------


def section_distance_speed() -> Dict[str, object]:
    dist = [core.distance_distortion(8, b) for b in (1, 2, 4)]
    radii = []
    formula_failures = 0
    for b in (1, 2, 4, 8):
        for tau in (1, 2, 4, 8):
            rad = core.coarse_cone_radius(b, tau, span_blocks=max(4, tau // b + 2))
            pred = -(-tau // b)  # ceil(tau / b)
            radii.append({"b": b, "tau": tau, "radius_blocks": rad, "ceil_tau_over_b": pred})
            if rad != pred:
                formula_failures += 1
    return {
        "block_metric_distortion": dist,
        "coarse_cone_radius": {
            "table": radii,
            "ceil_formula_failures": formula_failures,
        },
    }


# ---------------------------------------------------------------------------
# 7. Natural subsystem boundaries (interior cuts)
# ---------------------------------------------------------------------------


def section_natural_cuts() -> Dict[str, object]:
    # primary: local horizon-T induced boundary behavior of interior cuts
    primary: Dict[str, object] = {}
    local_summary: Dict[str, Dict[str, int]] = {}
    local_witnesses: Dict[str, object] = {}
    for w in (4, 5):
        for T in (1, 2):
            key = f"w{w}_T{T}"
            n_all_equal = 0
            n_all_distinct = 0
            n_with_bulk = 0
            bulk_single_class_failures = 0
            trans_hist: Dict[str, int] = {}
            dih_diff_count = 0
            exact_vs_struct_diff = 0
            for r in range(256):
                res = core.cut_local_patterns(r, w, T)
                tc = res["translation_classes"]
                dc = res["dihedral_classes"]
                ntc = res["num_translation_classes"]
                trans_hist[str(ntc)] = trans_hist.get(str(ntc), 0) + 1
                if ntc == 1:
                    n_all_equal += 1
                if ntc == w - 1:
                    n_all_distinct += 1
                bulk = res["bulk_cuts"]
                if bulk:
                    n_with_bulk += 1
                    # bulk cuts must form exactly one translation class
                    classes_with_bulk = [g for g in tc if set(g) & set(bulk)]
                    if len(classes_with_bulk) != 1 or set(classes_with_bulk[0]) != set(bulk):
                        bulk_single_class_failures += 1
                if tc != dc:
                    dih_diff_count += 1
                if r in AFFINE_SET:
                    ex = core.cut_local_patterns(r, w, T, exact_additive=True)
                    if ex["translation_classes"] != tc:
                        exact_vs_struct_diff += 1
                if r in (0, 90, 102, 150, 170, 204, 255):
                    local_witnesses.setdefault(f"{r}_{key}", {
                        "translation_classes": tc,
                        "dihedral_classes": dc,
                        "bulk_cuts": bulk,
                    })
            local_summary[key] = {
                "rules": 256,
                "rules_all_cuts_translation_equivalent": n_all_equal,
                "rules_all_cuts_distinct": n_all_distinct,
                "rules_with_bulk_cuts": n_with_bulk,
                "bulk_single_class_failures": bulk_single_class_failures,
                "rules_translation_vs_dihedral_differ": dih_diff_count,
                "affine_rules_exact_vs_structural_differ": exact_vs_struct_diff,
                "num_translation_class_histogram": trans_hist,
            }
    primary["summary"] = local_summary
    primary["witnesses"] = local_witnesses

    # secondary: persistent sub-block minimal transducer isomorphism classes
    sub_summary: Dict[str, object] = {}
    sub_witnesses: Dict[str, object] = {}
    for w in (4, 5):
        rules_with_equivalence = []
        eq_pairs = 0
        for r in range(256):
            res = core.cut_subblock_isomorphism_classes(r, w)
            if res["num_classes"] < w - 1:
                rules_with_equivalence.append({"rule": r, "classes": res["equivalence_classes"]})
                eq_pairs += 1
            if r in (0, 51, 204, 255, 90, 102):
                sub_witnesses[f"{r}_w{w}"] = {
                    "subblock_min_states": res["subblock_min_states"],
                    "equivalence_classes": res["equivalence_classes"],
                }
        sub_summary[f"w{w}"] = {
            "rules_with_equivalent_cuts": eq_pairs,
            "rule_list": rules_with_equivalence,
        }

    # boundary exposure of cuts at horizon T (structural, representative rules)
    exposure = {}
    for r in (90, 102, 150, 170, 204):
        for w in (5,):
            for T in (1, 2):
                exp = core.cut_boundary_exposure(r, w, T)
                exposure[f"{r}_w{w}_T{T}"] = {str(k): v for k, v in exp.items()}

    return {
        "local_horizon_T": primary,
        "subblock_isomorphism": {"summary": sub_summary, "witnesses": sub_witnesses},
        "cut_boundary_exposure": exposure,
    }


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

PARAMETERS = {
    "rules_scanned": 256,
    "affine_rules": 16,
    "cone_T_max": 16,
    "frobenius_k_max": 4,
    "frobenius_N": 17,
    "exact_influence_configs": [[4, 2], [5, 3], [6, 3]],
    "cg_w2_all_partitions": True,
    "cg_w3_natural_all_rules": True,
    "cg_w3_all_partitions_rule_selection": "all rules with persistent m_min<8 at w=3",
    "cg_w4_natural_all_rules": True,
    "cg_w4_blockwise_local_partitions_all_rules": True,
    "linear_cg_widths": [3, 4, 5],
    "distance_N": 8,
    "cut_local_widths": [4, 5],
    "cut_local_T": [1, 2],
    "cut_subblock_isomorphism_widths": [4, 5],
}


def build_results() -> Dict[str, object]:
    return {
        "lane": "round9_renorm_geometry",
        "model": (
            "ECA f_R(l,c,h)=(R>>(4*l+2*c+h))&1; open block transducer width w, "
            "boundary input u=(u_L,u_R), Moore output current edge pair, "
            "persistent Myhill-Nerode minimization; exact GF(2)/integer arithmetic."
        ),
        "parameters": PARAMETERS,
        "section_rule_sensitivity": section_rule_sensitivity(),
        "section_structural_cones": section_structural_cones(),
        "section_additive_cones": section_additive_cones(),
        "section_boundary_influence": section_boundary_influence(),
        "section_min_coarsening": section_min_coarsening(),
        "section_linear_coarsening": section_linear_coarsening(),
        "section_frobenius": section_frobenius(),
        "section_distance_speed": section_distance_speed(),
        "section_natural_cuts": section_natural_cuts(),
    }


def main() -> None:
    res = build_results()
    data = BASE / "data"
    data.mkdir(exist_ok=True)
    rp = data / "results.json"
    rp.write_text(json.dumps(res, indent=2, sort_keys=True) + "\n")
    sources = [
        "experiments/round9_renorm_geometry/core.py",
        "experiments/round9_renorm_geometry/run_all.py",
        "experiments/round9_renorm_geometry/notes.md",
        "experiments/round9_renorm_geometry/claims.tsv",
        "tests/test_round9_renorm_geometry.py",
    ]
    source_sha = {}
    for rel in sources:
        p = ROOT / rel
        if not p.exists():
            raise FileNotFoundError(f"required source file missing for manifest: {rel}")
        source_sha[rel] = sha256(p)
    manifest = {
        "lane": "round9_renorm_geometry",
        "command": "python3 -m experiments.round9_renorm_geometry.run_all",
        "results_file": "data/results.json",
        "results_sha256": sha256(rp),
        "source_sha256": source_sha,
        "parameters": PARAMETERS,
    }
    (BASE / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    print("round9_renorm_geometry results written:", rp)
    print("results_sha256:", manifest["results_sha256"])


if __name__ == "__main__":
    main()
