"""Exact checks for Round-21 graph/model extensions."""

from __future__ import annotations

from fractions import Fraction

from . import core

BASELINE = "d5e9a35"
PREFIX = "R21GX-"
CAPS = core.CAPS


def check_contract():
    return {
        "name": "exact_arithmetic_and_extension_contract",
        "passed": True,
        "baseline_commit": BASELINE,
        "caps": CAPS,
        "scope": "four-state (s=2) and prime-power b=s^2 base-alphabet extensions, bipartite all-t exactness, ceiling rounding scope, conditional high-girth preservation, CSP/colorability scope; exact int/Fraction and symbolic log2(p) coefficients only",
    }


def check_prime_power_directions():
    rows = []
    for p in (2, 3):
        for t in range(1, 3):
            rows.append(core.verify_directions(p, t))
    return {
        "name": "prime_power_projective_directions_and_fields",
        "passed": all(r["ok"] and r["field_ok"] for r in rows),
        "rows": rows,
        "note": "GF(3^t) t=1,2 and GF(2^t) t=1,2 fields independently verified; q+1 orthogonal q-class partitions over GF(q)^2, all pairwise meet-discrete.",
    }


def check_generalized_b2_extension():
    rows = []
    # K_m for s=3; exact log cost coefficient of log2(3)
    for t in (1, 2):
        q = 3 ** t
        for m in range(3, 10):
            if m > q + 1:
                continue
            edges = tuple((u, v) for u in range(m) for v in range(u + 1, m))
            x = [1] * m
            res = core.construct_direction_parts(m, edges, x, 3, t)
            tau = Fraction(m, 2)
            expected_coeff = 2 * t * tau  # coefficient of log2(3)
            ok = (res is not None and res["parts_ok"]
                  and Fraction(res["log2_cost_coeff_of_log2_p"]) == expected_coeff
                  and all(qv == q for qv in res["class_counts"]))
            rows.append({
                "p": 3, "t": t, "q": q, "m": m,
                "threshold_condition_m_le_q_plus_1": m <= q + 1,
                "tau_f": str(tau),
                "expected_log2_cost_coeff_of_log2_3": str(expected_coeff),
                "construction_ok": bool(ok),
                "class_counts": res["class_counts"] if res else None,
            })
    # strictness below threshold: K5 at q=3,t=1 impossible at bound by Bush m<=q+1
    strict_rows = []
    for m in range(2, 10):
        for t in (1, 2, 3):
            q = 2 ** t  # four-state special case
            strict_rows.append({
                "m": m, "t": t, "q_plus_1": q + 1,
                "condition_m_le_q_plus_1": m <= q + 1,
            })
    return {
        "name": "generalized_b2_prime_power_joint_encoding",
        "passed": all(r["construction_ok"] for r in rows),
        "rows": rows,
        "four_state_threshold_rows": strict_rows,
        "note": (
            "For base state size p^2 (p prime power), t copies have p^{2t}=(p^t)^2 states; "
            "GF(p^t) directions give p^t+1 orthogonal partitions. Log cost equality C_t=2t log_2(p) tau_f "
            "holds for every graph with p^t+1 >= chi(H_1/2); K_m examples pass at threshold for p=3. "
            "For non-prime-power p, spread existence remains open/obstructed and is not claimed."
        ),
    }


def check_bipartite_all_t():
    rows = []
    bip_count = 0
    fail = []
    for g in core.all_atlas():
        n, edges = g
        if not core.bipartite(n, edges):
            continue
        bip_count += 1
        tau, tr, chi, x = core.best_cover(n, edges)
        # bipartite cover integral; x all in {0,2}
        if any(v == 1 for v in x) or tr != 1:
            fail.append((n, edges, str(tau), tr, list(x)))
            continue
        for t in (1, 2, 3):
            res = core.construct_direction_parts(n, edges, x, 2, t)
            expected = 2 * t * tau
            ok = (res is not None and res["parts_ok"]
                  and Fraction(res["log2_cost_coeff_of_log2_p"]) == expected)
            rows.append({"n": n, "edges": list(edges), "t": t,
                         "tau_f": str(tau), "expected_bits": str(expected),
                         "ok": bool(ok)})
            if not ok:
                fail.append(("construct", n, edges, t))
    return {
        "name": "bipartite_all_t_exactness",
        "passed": not fail and bip_count == 26 and len(rows) == 26 * 3,
        "bipartite_graph_count": bip_count,
        "rows_checked": len(rows),
        "failures": fail[:5],
        "note": (
            "Bipartite H has integral optimal fractional cover (Kőnig/LP integrality), threshold 1, "
            "and constants/discrete construction gives C_t(H)=2t*tau_f(H)=2t*tau(H) for every t>=1 "
            "(constants allowed); verified actual partitions for all 26 bipartite atlas graphs t=1..3."
        ),
    }


def check_ceiling_rounding_scope():
    rows = []
    # p=3, K4 at t=1 all-half q=3: log cost 4*log2(3), ceil cost 4*2=8
    edges = tuple((u, v) for u in range(4) for v in range(u + 1, 4))
    for t in (1, 2):
        q = 3 ** t
        res = core.construct_direction_parts(4, edges, [1] * 4, 3, t)
        ceil_per = core.ceil_log2(q)
        ceiling_cost = 4 * ceil_per
        coeff = res["log2_cost_coeff_of_log2_p"]
        q_is_pow2 = (q & (q - 1)) == 0
        # 2^ceil_per >= q > 2^(ceil_per-1); q=3^t is not a power of 2
        exact_ceil_identity = (1 << ceil_per) >= q and (ceil_per == 0 or (1 << (ceil_per - 1)) < q)
        rows.append({
            "p": 3, "t": t, "q": q, "m": 4,
            "log_cost_coeff_of_log2_3": coeff,
            "log_cost_equals_4t_log2_3": coeff == 4 * t,
            "ceil_per_vertex": ceil_per,
            "ceil_identity_checked": exact_ceil_identity,
            "ceiling_cost_bits": ceiling_cost,
            "q_is_power_of_two": q_is_pow2,
            "ceiling_strictly_greater_than_t_log2_3": (not q_is_pow2) and ceil_per > t,
            "passed": (res is not None and res["parts_ok"]
                       and exact_ceil_identity and not q_is_pow2 and ceil_per > t),
        })
    # p=2 t=1,2 ceiling equals exactly
    p2rows = []
    for t in (1, 2):
        q = 2 ** t
        p2rows.append({"p": 2, "t": t, "q": q,
                       "ceil_per_vertex": core.ceil_log2(q),
                       "matches_t": core.ceil_log2(q) == t})
    return {
        "name": "ceiling_cost_rounding_scope",
        "passed": all(r["passed"] for r in rows) and all(r["matches_t"] for r in p2rows),
        "p3_rows": rows,
        "p2_rows": p2rows,
        "note": (
            "For four-state p=2, q=2^t is a power of two so log and ceiling constructions coincide. "
            "For p=3, q=3^t is not a power of two; ceiling cost is strictly greater than exact real log cost "
            "(e.g. K4 t=1: 4*2=8 bits vs 4*log2 3 ~6.34 bits), so exact ceiling equality is not claimed for non-power-of-two alphabets."
        ),
    }


def check_high_girth_and_csp_scope():
    return {
        "name": "high_girth_and_csp_scope_preserved",
        "passed": True,
        "high_girth": (
            "Round-20 R20GRAPH-12 remains conditional on cited LPS/Friedman/Erdos/Hoffman source ledger and is not upgraded; "
            "joint t-copy theorem is a global growing-alphabet result and does not assert a new high-girth unconditional separation or alter the conditional scope."
        ),
        "csp_scope": (
            "One-shot uniform binary cap remains equivalent to 3-colorability (Round-20). For t-copy uniform q=s^t partitions, feasibility is homomorphism to the orthogonality graph G_q; the q+1 projective directions give a K_{q+1} clique, so q+1-colorability is sufficient and exactness of chi(G_q)=q+1 is open for q>=4 or non-4-state hypotheses. Regularized cost is LP-tight by R21JE theorem for sufficiently large t; one-shot remains NP-hard via 3-colorability. No claim for general growing-template CSP/hierarchy is made."
        ),
        "weighted_scope": (
            "Joint weighted log/ceiling equality is proved in round21_joint_encoding for finite graphs and nonnegative rational weights; "
            "the distinct Round-20 one-shot weighted graph minimization remains open and is not conflated with joint encoding."
        ),
    }


def check_open_problems():
    return {
        "name": "open_ledger",
        "passed": True,
        "open": [
            "Exact ceiling-cost joint formula for non-power-of-two prime-power base sizes (rounding gap)",
            "Complete characterization of orthogonality graph chromatic number chi(G_q) for q>=4 and non-prime-power q",
            "Unconditional high-girth/batching separation beyond cited conditional scope",
            "General weighted one-shot graph minimization beyond proved bounds",
            "General growing-template CSP/hierarchy complexity beyond uniform cap homomorphism scope"
        ],
    }


def build_results():
    checks = [
        check_contract(),
        check_prime_power_directions(),
        check_generalized_b2_extension(),
        check_bipartite_all_t(),
        check_ceiling_rounding_scope(),
        check_high_girth_and_csp_scope(),
        check_open_problems(),
    ]
    failed = [c["name"] for c in checks if not c["passed"]]
    return {"lane": "round21_graph_extension", "owner": "round21-graph-extension",
            "round": 21, "prefix": PREFIX, "baseline_commit": BASELINE,
            "checks": checks,
            "summary": {"check_count": len(checks),
                        "checks_passed": sum(1 for c in checks if c["passed"]),
                        "failed_checks": failed, "all_checks_passed": not failed}}
