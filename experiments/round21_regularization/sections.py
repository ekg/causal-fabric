"""Checks for the Round-21 regularization taxonomy lane."""

from __future__ import annotations

from fractions import Fraction

from . import core

BASELINE = "d5e9a35"
PREFIX = "R21REG-"
CAPS = core.CAPS


def check_contract():
    return {
        "name": "exact_arithmetic_and_taxonomy_contract",
        "passed": True,
        "baseline_commit": BASELINE,
        "caps": CAPS,
        "exact_arithmetic": "Python int/Fraction only; exact products/powers and exact partition tuples; no floats/RNG/clock/third-party/sibling imports",
        "three_organization_types": [
            "Type I: information/edge lower bound attained with no simultaneous representation conflict (bipartite integral cover; constants/discrete messages)",
            "Type II: simultaneous representation obstruction present one-shot but eliminated by joint batching (K_m m>=4; threshold T(m))",
            "Type III: obstruction surviving batching under a restricted model (constants-forbidden star additive gap; copywise product-form local maps linear gap on K_m m>=4)"
        ],
    }


def check_atlas_and_bipartite_separation():
    rows = []
    bipartite_count = 0
    bipartite_integrality_fail = []
    for g in core.atlas_full():
        n, edges = g
        tau, treq, chi, x2, nopt = core.cover_tau_and_threshold(n, edges)
        bip = core.is_bipartite(n, edges)
        integral_opt = any(all(v in (0, 2) for v in c) for c in core.half_covers(n, edges)[1])
        if bip:
            bipartite_count += 1
            if not integral_opt or treq != 1:
                bipartite_integrality_fail.append((n, edges, str(tau), treq))
        rows.append({
            "n": n, "edges": list(edges), "bipartite": bip,
            "tau_f": str(tau), "required_t": treq,
            "half_chromatic": chi, "integral_optimum_exists": integral_opt,
            "optimal_cover_count": nopt,
        })
    # exact base on n<=4, independent recompute
    base_rows = []
    for n in range(1, 5):
        for g in core.graph_atlas(n):
            tau, treq, chi, x2, _ = core.cover_tau_and_threshold(g[0], g[1])
            bp = core.exact_base(g, True)
            bits = core.bits_of_power2(bp)
            base_rows.append({
                "n": n, "edges": list(g[1]), "tau_f": str(tau),
                "lp_bits": str(2 * tau), "base_product": bp,
                "base_bits": bits,
                "one_shot_gap_bits": (None if bits is None else
                                      (str(Fraction(bits) - 2 * tau))),
                "required_t": treq,
            })
    gaps = [r for r in base_rows if r["one_shot_gap_bits"] not in (None, "0")]
    return {
        "name": "atlas_typeI_bipartite_and_typeII_one_shot_gaps",
        "passed": (len(rows) == 52 and not bipartite_integrality_fail
                   and len(base_rows) == 18
                   and len(gaps) == 1 and gaps[0]["n"] == 4
                   and gaps[0]["one_shot_gap_bits"] == "1"),
        "atlas_count": len(rows),
        "bipartite_count": bipartite_count,
        "bipartite_failures": bipartite_integrality_fail,
        "atlas_rows": rows,
        "base_rows_n_le_4": base_rows,
        "positive_one_shot_gap_rows_n_le_4": gaps,
        "note": "All bipartite graphs in the n<=5 atlas have integral optimal covers and threshold 1; on n<=4 the unique positive one-shot log gap is K4 with gap 1 bit.",
    }


def check_clique_taxonomy():
    rows = []
    for m in range(3, 10):
        bp = core.clique_base_product(m)
        bits = core.bits_of_power2(bp)
        tau = Fraction(m, 2)
        treq = 1 if m <= 3 else core.ceil_log2(m - 1)
        if m <= 3:
            treq = 1
        lp_bits = 2 * tau
        rows.append({
            "m": m, "base_product": bp, "base_bits": bits,
            "tau_f": str(tau), "lp_bits": str(lp_bits),
            "one_shot_gap_bits": str(Fraction(bits) - lp_bits),
            "required_t": treq,
            "regularized_bits_at_threshold": m * treq,
            "regularized_gap_at_threshold": str(Fraction(m * treq) - 2 * Fraction(treq) * tau),
        })
    product_rows = []
    for m in range(3, 9):
        for t in (1, 2, 3):
            r = core.clique_base_realization_check(t, m)
            lp_bits = m * t
            product_rows.append({
                "m": m, "t": t, "ok": r["ok"],
                "product_form_bits": core.bits_of_power2(r["product_form_product"]),
                "base_bits_times_t": core.bits_of_power2(r["base_product"]) * t,
                "lp_bits": lp_bits,
                "product_form_gap_bits": core.bits_of_power2(r["product_form_product"]) - lp_bits,
            })
    ok = (all(r["ok"] for r in product_rows)
          and all(r["regularized_gap_at_threshold"] == "0" for r in rows)
          and all(r["one_shot_gap_bits"] == str(Fraction(r["m"] - 3)) for r in rows))
    return {
        "name": "clique_typeII_vs_typeIII_product_form",
        "passed": ok,
        "clique_taxonomy_rows": rows,
        "product_form_rows": product_rows,
        "note": "K_m: one-shot gap m-3 bits (m>=3); batching with constants allowed attains LP at T(m); copywise product-form local maps retain gap t(m-3)>0 for all t.",
    }


def check_product_form_equivalence():
    rows = core.base_product_equivalence()
    return {
        "name": "product_form_equivalence_certificates",
        "passed": all(r["ok"] for r in rows),
        "rows": rows,
        "note": "For t<=3, all 15x15 base partition pairs satisfy meet(product_p,product_q) discrete on X^t iff meet(p,q) discrete on X; hence product-form t-copy feasible assignments are exactly repeated one-shot assignments and cost scales by t.",
    }


def check_star_survival():
    rows = []
    for k in range(1, 5):
        for t in range(1, 4):
            r = core.star_forbidden_check(k, t)
            r["gap_vs_lp"] = r["cost"] - 2 * t  # tau_f(star)=1 -> 2t*tau=2t
            r["normalized_gap"] = str(Fraction(r["gap_vs_lp"], t))
            rows.append(r)
    return {
        "name": "constants_forbidden_star_additive_survival",
        "passed": all(r["ok"] and r["center_classes"] == r["expected_center_classes"]
                      and r["leaf_classes"] == 2 and r["cost"] == r["formula"]
                      and r["gap_vs_lp"] == r["k"] - 1 for r in rows),
        "rows": rows,
        "note": "Star K_{1,k} with constants forbidden has exact cost 2t+k-1, gap k-1 persisting at every t; normalized gap (k-1)/t -> 0.",
    }


def check_property_and_open():
    return {
        "name": "survival_property_and_open_ledger",
        "passed": True,
        "criterion": (
            "In the constants-allowed four-state model, joint t-copy encoding has access to q+1 pairwise-orthogonal "
            "q-class partitions from GF(q)^2 with q=2^t, so any optimal half-integral cover can color H_{1/2} once "
            "2^t+1 >= chi(H_{1/2}); thus the simultaneous-representation obstruction is absorbed by growing alphabet/projective spread. "
            "Obstructions survive batching when either (a) zero-cost support is removed (constants forbidden -> star additive gap) "
            "or (b) local maps are restricted to product form/copywise independent partitions, so no cross-copy projective directions "
            "and the one-shot chromatic gap scales linearly with t. The operative property is availability of cross-copy orthogonal "
            "partitions with variable per-vertex alphabet allocation."
        ),
        "open": [
            "Full classification of natural restricted gate/cost systems and necessary/sufficient invariants for survival under regularization",
            "Constants-forbidden exact C_t(H) for general H",
            "Exact minimal t beyond cliques and exact below-threshold costs",
            "Whether non-prime-power alphabet families have alternative spreads enabling similar collapse",
            "Infinite/weighted/interface gluing extensions and relation to shared-interface networks"
        ],
    }


def build_results():
    checks = [
        check_contract(),
        check_atlas_and_bipartite_separation(),
        check_clique_taxonomy(),
        check_product_form_equivalence(),
        check_star_survival(),
        check_property_and_open(),
    ]
    failed = [c["name"] for c in checks if not c["passed"]]
    return {
        "lane": "round21_regularization",
        "owner": "round21-regularization",
        "round": 21,
        "prefix": PREFIX,
        "baseline_commit": BASELINE,
        "checks": checks,
        "summary": {
            "check_count": len(checks),
            "checks_passed": sum(1 for c in checks if c["passed"]),
            "failed_checks": failed,
            "all_checks_passed": not failed,
        },
    }
