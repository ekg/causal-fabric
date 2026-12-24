"""Check assembly for lane ``round18_group_restriction3``."""

from __future__ import annotations

import math
from fractions import Fraction

from . import core as C

STARTUP_WEB_SEARCH_IDS = ["my145z6m0w1qo6"]
FETCH_RESPONSE_IDS = ["my1461iefhiyen"]

MOD = C.MOD
MU = C.MU

CAPS = {
    "records": 27,
    "orders": [4, 6, 8, 9, 12, 16],
    "max_group_order": 16,
    "max_support_size": 256,
    "modular_prime": MOD,
    "modular_prime_congruence": "1 mod 24",
    "coefficient_bound": "|c_top| <= d! < MOD/2 for d <= 16 (2*16! < MOD)",
    "inclusion_exclusion_subsets_max": 65536,
    "projective_rep_pairs_max": 256,
    "lp_pairs_max": 120,
    "alt_contraction_m_values": [2, 3],
    "alt_contraction_m3_max_d": 9,
    "alt_contraction_supp_term_cap": 400000,
    "pt_matrix_max": 256,
    "note": "bounded exact computations certify finite facts only; no finite cap is promoted to an unbounded or asymptotic theorem",
}

SPECS = [
    {"name": "C4_triv", "group": ("abelian", (4,)), "cocycle": ("trivial",), "twisted": True},
    {"name": "F2_2_triv", "group": ("abelian", (2, 2)), "cocycle": ("trivial",), "twisted": True},
    {"name": "F2_2_pauli", "group": ("abelian", (2, 2)),
     "cocycle": ("bicharacter", [[0, 1], [0, 0]], 2), "twisted": True},
    {"name": "C6_triv", "group": ("abelian", (6,)), "cocycle": ("trivial",), "twisted": True},
    {"name": "S3_triv", "group": ("s3",), "cocycle": ("trivial",), "twisted": False},
    {"name": "C8_triv", "group": ("abelian", (8,)), "cocycle": ("trivial",), "twisted": True},
    {"name": "C2_3_triv", "group": ("abelian", (2, 2, 2)), "cocycle": ("trivial",), "twisted": True},
    {"name": "C2_3_k1", "group": ("abelian", (2, 2, 2)),
     "cocycle": ("bicharacter", [[0, 1, 0], [0, 0, 0], [0, 0, 0]], 2), "twisted": True},
    {"name": "Z2Z4_triv", "group": ("abelian", (2, 4)), "cocycle": ("trivial",), "twisted": True},
    {"name": "Z2Z4_nontriv", "group": ("abelian", (2, 4)),
     "cocycle": ("bicharacter", [[0, 0], [1, 0]], 2), "twisted": True},
    {"name": "D4_triv", "group": ("dihedral", 4), "cocycle": ("trivial",), "twisted": False},
    {"name": "D4_nontriv", "group": ("dihedral", 4), "cocycle": ("d4_spin",), "twisted": False},
    {"name": "Q8_triv", "group": ("dicyclic", 2), "cocycle": ("trivial",), "twisted": False},
    {"name": "Z3_2_triv", "group": ("abelian", (3, 3)), "cocycle": ("trivial",), "twisted": True},
    {"name": "Z3_2_nondeg", "group": ("abelian", (3, 3)),
     "cocycle": ("bicharacter", [[0, 1], [-1, 0]], 3), "twisted": True},
    {"name": "C12_triv", "group": ("abelian", (12,)), "cocycle": ("trivial",), "twisted": True},
    {"name": "D6_triv", "group": ("dihedral", 6), "cocycle": ("trivial",), "twisted": False},
    {"name": "Z2Z6_triv", "group": ("abelian", (2, 6)), "cocycle": ("trivial",), "twisted": True},
    {"name": "Z2Z6_nontriv", "group": ("abelian", (2, 6)),
     "cocycle": ("bicharacter", [[0, 1], [0, 0]], 2), "twisted": True},
    {"name": "C4Z4_triv", "group": ("abelian", (4, 4)), "cocycle": ("trivial",), "twisted": True},
    {"name": "C4Z4_wm1", "group": ("abelian", (4, 4)),
     "cocycle": ("bicharacter", [[0, 1], [0, 0]], 2), "twisted": True},
    {"name": "C4Z4_wi", "group": ("abelian", (4, 4)),
     "cocycle": ("bicharacter", [[0, 0], [1, 0]], 4), "twisted": True},
    {"name": "C2_4_triv", "group": ("abelian", (2, 2, 2, 2)), "cocycle": ("trivial",), "twisted": True},
    {"name": "C2_4_rank2", "group": ("abelian", (2, 2, 2, 2)),
     "cocycle": ("bicharacter", [[0, 1, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0]], 2),
     "twisted": True},
    {"name": "C2_4_rank4", "group": ("abelian", (2, 2, 2, 2)),
     "cocycle": ("bicharacter", [[0, 1, 0, 0], [0, 0, 0, 0], [0, 0, 0, 1], [0, 0, 0, 0]], 2),
     "twisted": True},
    {"name": "D8_triv", "group": ("dihedral", 8), "cocycle": ("trivial",), "twisted": False},
    {"name": "Q16_triv", "group": ("dicyclic", 4), "cocycle": ("trivial",), "twisted": False},
]

# sibling published I_d values used as independent cross-checks (committed text)
SIBLING_I_D = {
    "C4_triv": 0, "F2_2_triv": 192, "F2_2_pauli": 0, "C6_triv": 0, "S3_triv": 0,
    "Z2Z4_triv": -5160960, "Z2Z4_nontriv": -5160960, "D4_triv": 5160960,
    "D4_nontriv": 0, "Q8_triv": -15482880, "Z3_2_triv": 734832000,
    "Z3_2_nondeg": -235146240, "Z2Z6_triv": 19865154355200, "Z2Z6_nontriv": 0,
}


def _prime_factor_str(n):
    if n == 0:
        return "0"
    n = abs(n)
    out = []
    d = 2
    while d * d <= n:
        e = 0
        while n % d == 0:
            n //= d
            e += 1
        if e:
            out.append("%d^%d" % (d, e))
        d += 1 if d == 2 else 2
    if n > 1:
        out.append(str(n))
    return "*".join(out) if out else "1"


def build_records():
    om = C.primitive_root_of_unity(MU)
    recs = []
    for sp in SPECS:
        rec = C.build_record(sp, om)
        recs.append(rec)
    return recs, om


def analyse_records():
    recs, om = build_records()
    out = []
    for rec in recs:
        d = rec["order"]
        probes = C.explain_top_coefficient(rec, om)
        tc = C.exact_top_coefficient(rec, om, om)
        c_top = tc["c_top"]
        inv = C.inversion_sign(rec)
        I_d = None
        if tc["rational"] and c_top is not None:
            I_d = math.factorial(d) * inv * c_top
        detx = C.det_X02(rec)
        R = None
        if I_d:
            R = {"num": str(detx), "den": _prime_factor_str(I_d) + "^%d" % d if False else None}
            num = Fraction(detx, 1) / Fraction(I_d, 1) ** d
            R = {"numerator": str(num.numerator), "denominator": str(num.denominator)}
        lp = C.lp_invariants(rec)
        rs = C.rank_spectrum_checks(rec, om)
        mw = C.minrank_witness(rec, om)
        a2 = C.alternating_contraction(rec, 2, om)
        a3 = C.alternating_contraction(rec, 3, om) if d <= CAPS["alt_contraction_m3_max_d"] else {
            "status": "cap_d_gt_%d" % CAPS["alt_contraction_m3_max_d"]}
        out.append({
            "name": rec["name"],
            "order": d,
            "cocycle_kind": rec["cocycle"]["kind"],
            "cocycle_modulus": tc["cocycle_modulus"],
            "cocycle_triples": rec["cocycle_check"]["triples_checked"],
            "cocycle_violations": rec["cocycle_check"]["violations"],
            "support_size": rec["support_size"],
            "concise": rec["concise"],
            "block_degrees": rec["block_check"]["block_degrees"],
            "block_num": rec["block_check"]["num_blocks"],
            "block_sum_deg2": rec["block_check"]["sum_deg2"],
            "regular_character_ok": rec["block_check"]["regular_character_ok"],
            "block_meta": rec["block_meta"],
            "frobenius_probe_agree": probes["all_agree"],
            "frobenius_probe_values": probes["probe_checks"],
            "top_coefficient": c_top,
            "top_coefficient_rational": tc["rational"],
            "conjugates_checked": tc["conjugates_checked"],
            "bound_ok": tc["bound_ok"],
            "d_factorial": tc["d_factorial"],
            "inversion_sign": inv,
            "I_d": I_d,
            "I_d_abs_factorization": _prime_factor_str(I_d) if I_d else None,
            "det_X02": detx,
            "R_d": R,
            "lp": lp,
            "rank_spectrum": rs,
            "minrank_witness": {"rank_M": mw["rank_M"], "target": mw["target"],
                                "equals": mw.get("equals_min_block_degree", False)},
            "A_2": a2,
            "A_3": a3,
            "pt_rank_formula_sum_deg4": sum(x ** 4 for x in rec["block_check"]["block_degrees"]),
            "element_order_distribution": _order_dist(rec),
        })
    return recs, out


def _compress(degs):
    out = {}
    for d in degs:
        out[d] = out.get(d, 0) + 1
    return sorted([[k, v] for k, v in out.items()])


def _pair_key(r):
    return (r["order"], r["name"])


def separation_ledger(rows):
    pairs = []
    by_order = {}
    for r in rows:
        by_order.setdefault(r["order"], []).append(r)
    for order in sorted(by_order):
        group = by_order[order]
        for i in range(len(group)):
            for j in range(i + 1, len(group)):
                a, b = group[i], group[j]
                sep = []
                if a["block_degrees"] != b["block_degrees"]:
                    sep.append("determinant_factor_pattern")
                if a["I_d"] != b["I_d"]:
                    sep.append("I_d")
                if a["det_X02"] != b["det_X02"]:
                    sep.append("det_X02")
                if a["lp"]["cycle_length_histogram"] != b["lp"]["cycle_length_histogram"]:
                    sep.append("LP_histogram")
                if a["lp"]["cycle_products"] != b["lp"]["cycle_products"]:
                    sep.append("LP_cycle_products")
                if a["A_2"].get("status") == "ok" and b["A_2"].get("status") == "ok":
                    if a["A_2"]["cut_flattening_ranks"] != b["A_2"]["cut_flattening_ranks"]:
                        sep.append("A_2_cut_ranks")
                pairs.append({
                    "a": a["name"], "b": b["name"], "order": order,
                    "separators": sep, "separated": bool(sep),
                })
    return {
        "num_pairs": len(pairs),
        "num_separated": sum(1 for p in pairs if p["separated"]),
        "unseparated_pairs": [[p["a"], p["b"]] for p in pairs if not p["separated"]],
        "separator_usage": {
            k: sum(1 for p in pairs if k in p["separators"])
            for k in ["determinant_factor_pattern", "I_d", "det_X02", "LP_histogram",
                      "LP_cycle_products", "A_2_cut_ranks"]
        },
        "pairs": pairs,
    }


def all_n_block_multiset(blocks, n):
    """n-fold product multiset of block degrees, compressed to [[deg, count], ...]."""
    cur = {1: 1}
    for _ in range(n):
        nxt = {}
        for x, cx in cur.items():
            for y in blocks:
                nxt[x * y] = nxt.get(x * y, 0) + cx
        cur = nxt
    return sorted([[k, v] for k, v in cur.items()])


def _order_dist(rec):
    dist = {}
    for o in rec["group"]["orders"]:
        dist[o] = dist.get(o, 0) + 1
    return {str(k): v for k, v in sorted(dist.items())}


def order_distribution_power(rec, n):
    """Exact element-order distribution of G^n (lcm convolution)."""
    dist = {int(k): v for k, v in rec["element_order_distribution"].items()}
    cur = {1: 1}
    for _ in range(n):
        nxt = {}
        for a, ca in cur.items():
            for b, cb in dist.items():
                l = a * b // math.gcd(a, b)
                nxt[l] = nxt.get(l, 0) + ca * cb
        cur = nxt
    return cur


def all_n_separation(rows):
    out = []
    by_order = {}
    for r in rows:
        by_order.setdefault(r["order"], []).append(r)
    for order in sorted(by_order):
        group = by_order[order]
        for i in range(len(group)):
            for j in range(i + 1, len(group)):
                a, b = group[i], group[j]
                blocks_differ = a["block_degrees"] != b["block_degrees"]
                dist_a = order_distribution_power(a, 1)
                dist_b = order_distribution_power(b, 1)
                # primes dividing group orders
                primes = [q for q in (2, 3, 5, 7, 11, 13) if order % q == 0]
                torsion = {}
                torsion_diff = []
                for q in primes:
                    # |G[q]| = # elements whose order divides q
                    ca = sum(c for o, c in dist_a.items() if q % o == 0)
                    cb = sum(c for o, c in dist_b.items() if q % o == 0)
                    torsion[str(q)] = [ca, cb]
                    if ca != cb:
                        torsion_diff.append(q)
                hist_diff_1 = a["lp"]["cycle_length_histogram"] != b["lp"]["cycle_length_histogram"]
                # all-n LP count formula: count_L(n) = d^n * #(g in G^n : ord g = L) / 2
                counts = {}
                for n in (1, 2):
                    da = order_distribution_power(a, n)
                    db = order_distribution_power(b, n)
                    la = sorted([[L, (order ** n) * c // 2] for L, c in da.items() if L > 1])
                    lb = sorted([[L, (order ** n) * c // 2] for L, c in db.items() if L > 1])
                    counts[str(n)] = {"a": la, "b": lb, "differ": la != lb}
                all_n = blocks_differ or bool(torsion_diff)
                out.append({
                    "a": a["name"], "b": b["name"], "order": order,
                    "block_multisets": {"n1": [_compress(a["block_degrees"]), _compress(b["block_degrees"])],
                                        "n2": [all_n_block_multiset(a["block_degrees"], 2),
                                               all_n_block_multiset(b["block_degrees"], 2)],
                                        "n3": [all_n_block_multiset(a["block_degrees"], 3),
                                               all_n_block_multiset(b["block_degrees"], 3)]},
                    "blocks_differ_at_n1": blocks_differ,
                    "order_distributions_n1": {"a": {str(k): v for k, v in sorted(dist_a.items())},
                                               "b": {str(k): v for k, v in sorted(dist_b.items())}},
                    "torsion_counts": torsion,
                    "torsion_primes_differing": torsion_diff,
                    "lp_counts_by_n": counts,
                    "torsion_count_formula_all_n": "count_L(n) = d^n * #(g in G^n : ord g = L) / 2; torsion counts |G[q]|^n differ strictly for all n >= 1 whenever |G[q]| differs",
                    "lp_histogram_differs_n1": hist_diff_1,
                    "all_n_equal_copy_separated": all_n,
                    "criterion": ("determinant_factor_pattern_all_n" if blocks_differ else
                                  ("LP_torsion_all_n" if torsion_diff else "none")),
                })
    return {
        "pairs": out,
        "num_pairs": len(out),
        "num_all_n_separated": sum(1 for p in out if p["all_n_equal_copy_separated"]),
        "unseparated_all_n": [[p["a"], p["b"]] for p in out if not p["all_n_equal_copy_separated"]],
    }


def build_all():
    recs, rows = analyse_records()
    by_name = {r["name"]: r for r in rows}
    sep = separation_ledger(rows)
    alln = all_n_separation(rows)
    prime_cert = C.prime_certificate()
    omega = C.primitive_root_of_unity(MU)

    checks = {}

    checks["C01_provenance_and_contract"] = {
        "result": {
            "startup_web_search_ids": list(STARTUP_WEB_SEARCH_IDS),
            "fetch_response_ids": list(FETCH_RESPONSE_IDS),
            "primary_sources": [
                {"label": "CVZ17", "authors": "M. Christandl, P. Vrana, J. Zuiddam",
                 "title": "Universal points in the asymptotic spectrum of tensors",
                 "identifier": "arXiv:1709.07851v3", "url": "https://arxiv.org/abs/1709.07851",
                 "used": "Section 1.1 restriction/asymptotic restriction; Theorem 1.1 spectral theorem; Example 1.4 gauge points; Proposition 1.6 Q~=min xi, R~=max xi",
                 "fetched": True},
                {"label": "BRAY19", "authors": "J. N. Bray, Q. Cai, P. J. Cameron, P. Spiga, H. Zhang",
                 "title": "The Hall-Paige conjecture, and synchronization for affine and diagonal groups",
                 "identifier": "arXiv:1811.12671v2", "url": "https://arxiv.org/abs/1811.12671",
                 "used": "Hall-Paige theorem statement (finite group has a complete mapping iff Sylow 2-subgroups are not cyclic); context only, not a criterion for the signed sum",
                 "fetched": True},
            ],
            "sibling_lanes_read_as_committed_text_only": [
                "round18_group_restriction", "round18_group_cocycle2", "round18_operatorsystems",
                "round18_operator_dual4", "round18_algebraic_restriction",
                "round18_algebraic_asymptotic_sep",
            ],
            "exact_arithmetic": "Python int/Fraction; universal root modulus MU=24; fixed modular prime MOD = 1 mod 24 with 2*16! < MOD (deterministic Miller-Rabin, n < 3.317e24); inclusion-exclusion over 2^d subsets",
            "prime_certificate": prime_cert,
            "modular_omega": omega,
            "no_floating_point": True, "no_randomness": True, "no_sibling_imports": True,
            "caps": CAPS,
        }
    }

    checks["C02_catalogue"] = {
        "result": {
            "num_records": len(rows),
            "records": [{
                "name": r["name"], "order": r["order"], "cocycle_kind": r["cocycle_kind"],
                "cocycle_modulus": r["cocycle_modulus"],
                "cocycle_triples_checked": r["cocycle_triples"],
                "cocycle_violations": r["cocycle_violations"],
                "support_size": r["support_size"], "concise": r["concise"],
                "block_degrees": r["block_degrees"], "block_sum_deg2": r["block_sum_deg2"],
                "regular_character_ok": r["regular_character_ok"],
                "block_meta": r["block_meta"],
                "det_X02": r["det_X02"],
                "pt_rank_formula_sum_deg4": r["pt_rank_formula_sum_deg4"],
            } for r in rows],
            "all_cocycle_violations_zero": all(r["cocycle_violations"] == 0 for r in rows),
            "all_support_equals_d_squared": all(r["support_size"] == r["order"] ** 2 for r in rows),
            "all_concise": all(r["concise"] for r in rows),
            "all_block_sum_deg2_equals_d": all(r["block_sum_deg2"] == r["order"] for r in rows),
            "all_regular_character_ok": all(r["regular_character_ok"] for r in rows),
        }
    }

    checks["C03_projective_rep_and_frobenius_formula"] = {
        "result": {
            "statement": "For every record, explicit projective irreps rho_i with rho_i(g)rho_i(h)=alpha(g,h)rho_i(gh) on all d^2 pairs, sum deg^2 = d, regular character sum_i deg_i tr rho_i(g) = d delta_{g,0}, and D_T(lambda) = sgn(inv) * prod_b alpha(b,b^{-1}) * prod_i det(rho_i(z_lambda))^{deg_i} verified against direct det(M_lambda) on 3 deterministic probes",
            "all_pairs_cocycle_identity": all(r["regular_character_ok"] for r in rows),
            "all_probe_checks_agree": all(r["frobenius_probe_agree"] for r in rows),
            "probe_table": {r["name"]: r["frobenius_probe_values"] for r in rows},
        }
    }

    checks["C04_exact_I_d_table"] = {
        "result": {
            "statement": "I_d(T_{G,alpha}) = d! * sgn(g->g^{-1}) * c_top with c_top = sum_{S subset G} (-1)^{d-|S|} D_T(1_S) (inclusion-exclusion on the homogeneous degree-d polynomial D_T), reconstructed exactly under 2*16! < MOD = 1 mod 24",
            "table": [{
                "name": r["name"], "order": r["order"], "top_coefficient": r["top_coefficient"],
                "rational": r["top_coefficient_rational"], "conjugates_checked": r["conjugates_checked"],
                "bound_ok": r["bound_ok"], "inversion_sign": r["inversion_sign"],
                "I_d": r["I_d"], "I_d_abs_factorization": r["I_d_abs_factorization"],
            } for r in rows],
            "sibling_cross_check": {
                "published": SIBLING_I_D,
                "recomputed": {k: by_name[k]["I_d"] for k in SIBLING_I_D if k in by_name},
                "all_match": all(by_name[k]["I_d"] == v for k, v in SIBLING_I_D.items() if k in by_name),
                "source": "committed sibling text round18_group_restriction notes.md table and data/results.json (read as text only)",
            },
            "new_order16_values": {r["name"]: r["I_d"] for r in rows if r["order"] == 16},
            "all_bound_ok": all(r["bound_ok"] for r in rows),
            "all_rational": all(r["top_coefficient_rational"] for r in rows),
        }
    }

    checks["C05_R_d_and_separations"] = {
        "result": {
            "statement": "R_d(T) = det(X_{02|13}) / I_d^d is an absolute GL^4 invariant whenever I_d != 0; exact Fraction values recorded; exact ratios recorded",
            "table": [{"name": r["name"], "order": r["order"], "I_d": r["I_d"],
                       "det_X02": r["det_X02"], "R_d": r["R_d"]} for r in rows],
            "R_defined_records": [r["name"] for r in rows if r["R_d"] is not None],
            "R_undefined_records": [r["name"] for r in rows if r["R_d"] is None],
            "zero_locus_records": [r["name"] for r in rows if r["I_d"] == 0],
            "nonzero_records": [r["name"] for r in rows if r["I_d"] not in (0, None)],
            "R8_D4_over_Q8_is_3_pow_8": (
                by_name["D4_triv"]["I_d"] is not None and by_name["Q8_triv"]["I_d"] is not None and
                Fraction(by_name["Q8_triv"]["I_d"], by_name["D4_triv"]["I_d"]) ** 8 == 6561),
        }
    }

    checks["C06_LP_structure"] = {
        "result": {
            "statement": "LP cycle-length histogram satisfies count_L = (d/2)*#{g in G : ord(g)=L} (pairs counted unordered), hence depends only on the element-order distribution of G and not on the cocycle; weighted cycle products and their ratios are all 1 on every record; the abelian bicharacter case is proved symbolically in notes.md",
            "table": [{"name": r["name"], "order": r["order"],
                       "histogram": r["lp"]["cycle_length_histogram"],
                       "matches_formula": r["lp"]["histogram_matches_formula"],
                       "cycle_products": r["lp"]["cycle_products"],
                       "products_all_one": r["lp"]["cycle_products_all_one"],
                       "ratios_all_one": r["lp"]["cycle_product_ratios_all_one"]} for r in rows],
            "all_histograms_match_formula": all(r["lp"]["histogram_matches_formula"] for r in rows),
            "all_ratios_one": all(r["lp"]["cycle_product_ratios_all_one"] for r in rows),
            "all_cycle_product_formula_ok": all(r["lp"]["cycle_product_formula_ok"] for r in rows),
            "cycle_product_value_sets": sorted({tuple(r["lp"]["cycle_products"]) for r in rows}),
        }
    }

    checks["C07_rank_spectrum_and_multiplier"] = {
        "result": {
            "statement": "For the slice space W = L(T_{G,alpha}) = span{M_g}, rank(M_lambda) = sum_i deg_i * rank(rho_i(z_lambda)); the rank spectrum is {sum_i deg_i r_i : 0 <= r_i <= deg_i}; minrank(W) = min_i deg_i and maxrank(W) = d; an explicit lambda attaining rank = min_i deg_i is constructed and verified",
            "rank_spectrum_probe_table": {r["name"]: r["rank_spectrum"]["probes"] for r in rows},
            "all_rank_spectrum_probes_agree": all(r["rank_spectrum"]["all_agree"] for r in rows),
            "minrank_table": [{"name": r["name"], "order": r["order"],
                               "min_block_degree": r["rank_spectrum"]["min_block_degree"],
                               "minrank_witness_rank": r["minrank_witness"]["rank_M"],
                               "witness_equals": r["minrank_witness"]["equals"]} for r in rows],
            "all_minrank_witnesses_ok": all(r["minrank_witness"]["equals"] for r in rows),
            "multiplier_algebra_note": "the left-multiplier algebra {X : X W subset W} is conjugate to the twisted group algebra C^{alpha'}[G]; its dimension equals d for all records and its Wedderburn type equals the determinant factor pattern (derivation in notes.md; blind beyond the block multiset, recorded as honest negative)",
        }
    }

    checks["C08_alt_contraction_family"] = {
        "result": {
            "statement": "A_m(T) = (Lambda^m)^{tensor 4} T^{tensor m} is a GL^4-covariant family; its vanishing locus, its cut flattening ranks and its support are GL^4 invariants. m = d recovers the sibling I_d; m = 2,3 give genuinely new invariants",
            "m2_table": [{"name": r["name"], "order": r["order"],
                          "nonzero_coefficients": r["A_2"].get("nonzero_coefficients"),
                          "is_zero": r["A_2"].get("is_zero"),
                          "cut_flattening_ranks": r["A_2"].get("cut_flattening_ranks")} for r in rows],
            "m3_table": [{"name": r["name"], "order": r["order"],
                          "status": r["A_3"].get("status"),
                          "nonzero_coefficients": r["A_3"].get("nonzero_coefficients"),
                          "is_zero": r["A_3"].get("is_zero"),
                          "cut_flattening_ranks": r["A_3"].get("cut_flattening_ranks")} for r in rows],
            "all_A2_computed": all(r["A_2"].get("status") == "ok" for r in rows),
            "A2_zero_records": [r["name"] for r in rows if r["A_2"].get("is_zero")],
            "A2_cut_rank_separations": [
                [p["a"], p["b"]] for p in sep["pairs"] if "A_2_cut_ranks" in p["separators"]
            ],
        }
    }

    checks["C09_separation_ledger_and_all_n"] = {
        "result": {
            "ledger": sep,
            "all_n": alln,
            "pt_formula_statement": "PT rank = sum_i deg_i^4 (sibling Theorem PT); it is a local-unitary invariant only",
            "pt_only_certificate": C.pt_rank_filter_certificate(recs[1]),
            "spectral_no_go": {
                "class_K_blind": "every record of order d is concise with singleton ranks d and canonical cut ranks [d,d,d^2,d,d^2,d,d]; all gauge points evaluate to d, R~ = d^2 exactly, Q~ in [1,d] is only bracketed",
                "fixed_format_only": "I_d, R_d, A_m, LP are fixed-format GL^4 invariants; no restriction monotonicity for singular/rectangular local maps is claimed",
                "asymptotic_restriction": "open in both directions for all matched pairs; no spectral point is constructed",
            },
        }
    }

    checks["C10_negatives_open_and_risks"] = {
        "result": {
            "honest_negatives": [
                "LP is cocycle-blind: the cycle-length histogram depends only on the element-order distribution of G, so LP can never separate two cocycles on the same group",
                "weighted LP (cycle products and ratios) is trivial (all 1) on every record and provably so for abelian bicharacter cocycles",
                "the left-multiplier algebra dimension of the slice space is d for every record (constant, hence no separation power)",
                "minrank of the slice space equals min_i deg_i, i.e. it is determined by the Wedderburn block multiset and adds no separation beyond the determinant factor pattern",
                "I_d vanishes on 12 of the 27 records (including large classes), so R_d is undefined there; the I_d zero locus is a coarse invariant",
                "A_2 is nonzero on every record of this catalogue, so its vanishing locus separates nothing here; only the cut flattening ranks can separate",
                "standard asymptotic restriction (n+o(n) copies) is open in both directions for every matched pair; exact Q~ is open",
                "no priority or novelty over cited authors or committed sibling lanes is claimed for the alternating contraction family (it is the natural Lambda^m-covariant family); the new content is the exact d=16 computations and the structural theorems",
            ],
            "open_problems": [
                "exact Q~ for the four-party group/cocycle tensors",
                "existence of a universal spectral point separating a matched pair",
                "whether A_m cut ranks can be turned into a monotone/asymptotic invariant",
                "all-n equal-copy separation for pairs with identical block multisets and identical torsion counts (none occurs in this catalogue)",
                "exact I_d for orders > 16 (requires a larger modular prime since 2*d! grows beyond any fixed prime)",
            ],
            "residual_risks": [
                "finite exact certificates cover only the 27 declared records; modular reconstruction relies on the certified bound |c_top| <= d! and 2*16! < MOD = 1 mod 24 (primality certified by deterministic Miller-Rabin for n < 3.317e24 plus trial division up to 199999)",
                "the Frobenius product formula is a cited/derived theorem (sibling R18GC2 Theorem TD); in-lane it is verified on 3 deterministic probes per record and by explicit regular-character certificates for the constructed projective irreps",
                "the A_3 computations run only for d <= 9 (declared cap); A_2 runs for all records",
                "the symbolic proof that LP cycle products are 1 covers abelian bicharacter cocycles; nonabelian twisted cases (D4_nontriv) are verified exactly but not proved symbolically",
                "external theorems are cited, not reproved; no omega > 2, physics, priority or completed-classification claim",
            ],
        }
    }

    summary = {
        "check_count": len(checks),
        "claim_count": 0,
        "failures": [],
        "records": len(rows),
        "pairs": sep["num_pairs"],
        "pairs_separated": sep["num_separated"],
        "pairs_all_n_separated": alln["num_all_n_separated"],
    }
    for name, chk in checks.items():
        res = chk["result"]
        for key, val in res.items():
            if isinstance(val, bool) and key.startswith("all_") and val is False:
                summary["failures"].append("%s.%s" % (name, key))
    return {
        "definitions": {
            "T_{G,alpha}": "sum_{a,b in G} alpha(a,b) |a,b,ab,(ab)^{-1}> (inverse-output convention, support d^2)",
            "alpha": "normalised unit-modulus 2-cocycle, stored as exponents mod MU=24 of a primitive 24th root",
            "blocks": "explicit irreducible projective representations rho_i with rho_i(g)rho_i(h)=alpha(g,h)rho_i(gh), sum deg_i^2 = d",
            "I_d": "degree-d alternating contraction: I_d(T) = d! * sgn(g->g^{-1}) * [prod_g lambda_g] D_T(lambda); scales by prod_p det(A_p)",
            "R_d": "det(X_{02|13}) / I_d^d (absolute GL^4 invariant when I_d != 0)",
            "LP": "rank-1 line-pencil multiset: cycle-length histogram and weighted cycle products of the projective classes of M_g^{-1}M_h",
            "A_m": "(Lambda^m)^{tensor 4} T^{tensor m}; cut flattening ranks are GL^4 invariants; m = d gives I_d",
            "rank_spectrum": "achievable ranks of nonzero elements of the slice space W = span{M_g}",
            "PT": "rank of rho_{01}^{T_1}; local-unitary invariant only",
        },
        "checks": checks,
        "summary": summary,
        "caps": CAPS,
    }
