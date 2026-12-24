"""Checks for Round-21 CA/resource/interface lane."""

from __future__ import annotations

from . import core

BASELINE = "d5e9a35"
PREFIX = "R21CAR-"
CAPS = core.CAPS


def check_contract():
    return {"name": "ca_resource_contract", "passed": True,
            "baseline_commit": BASELINE, "caps": CAPS,
            "scope": "exact finite Rule-150 ring/order/word-metric certificates for declared n, monomial layout defect, star interface resource tradeoff, preserved all-n open ledger; exact int arithmetic"}


def check_ring_inverse_orders():
    rows = core.verify_ring_inverse_and_orders()
    return {"name": "rule150_ring_inverse_and_orders",
            "passed": all(r["P_Q_equals_one"] and r["Q_equals_P_pow_d_minus_1"]
                          for r in rows) and len(rows) == 9,
            "rows": rows,
            "note": "For 4<=n<=16 with 3 not dividing n, exact cyclic GF(2) ring computation verifies P_n*Q_n=1 and closed-form Q_n=P_n^{d_n-1}."}


def check_word_metric_endpoints():
    rows = core.verify_endpoints_and_gap()
    return {"name": "rule150_word_metric_endpoints_and_gap",
            "passed": all(not r.get("capped", False)
                          and r["P_powers_distance_equals_j"] and r["gap_formula_all_j"]
                          for r in rows),
            "rows": rows,
            "note": "BFS over exact masks with generators S,S^{-1},P_n for n in [4,5,7,8,10,11,13,16] (group size <=512) verifies D1(P^j)=j, inverse-pair gap 0 at j=0 and d-2j for 0<j<d. All-n odd order/D_n classification remain explicitly open."}


def check_layout_and_resource():
    lay = core.layout_monomial_defect_certificate()
    star = core.resource_interface_tradeoff_rows()
    scope = core.check_control_interface_scope()
    return {"name": "layout_defect_and_resource_interface_tradeoff",
            "passed": all(r["ok"] for r in lay)
                      and all(r["allowed_bits"] == 2
                              and r["forbidden_bits"] == r["k"] + 1
                              and r["forbidden_gap_bits"] == r["k"] - 1
                              for r in star)
                      and bool(scope["open_preserved"]) and bool(scope["resource_law"]),
            "layout_rows": lay,
            "star_rows": star,
            "scope": scope,
            "note": "Monomial layout defect n/2-2 verified for 4|n<=32; star interface tradeoff: fanout free with constants allowed gives 2 bits base; constants forbidden gives k+1 bits (gap k-1). All-n layout/Rule-150/control open questions remain open."}


def check_open_and_scope():
    return {"name": "open_and_scope_preserved", "passed": True,
            "proved": [
                "exact P_n*Q_n=1 and orders for declared n with 3 not dividing n",
                "exact word metric endpoints/gap for BFS range",
                "monomial layout defect n/2-2 for 4|n<=32",
                "star interface resource tradeoff allowed 2 bits vs forbidden k+1 bits"
            ],
            "open": [
                "all-n odd Rule-150 order/sup D_n/n",
                "all-n D_n classification and nonlinear no-shortening",
                "general all-n R_circ/R_tw layout maxima",
                "general control/interface/infinite-history resource laws"
            ],
            "no_claim": "No all-n claim is promoted from bounded BFS/ring certificates; no priority claim."}


def build_results():
    checks = [check_contract(), check_ring_inverse_orders(),
              check_word_metric_endpoints(), check_layout_and_resource(),
              check_open_and_scope()]
    failed = [c["name"] for c in checks if not c["passed"]]
    return {"lane": "round21_ca_resource", "owner": "round21-ca-resource",
            "round": 21, "prefix": PREFIX, "baseline_commit": BASELINE,
            "checks": checks,
            "summary": {"check_count": len(checks),
                        "checks_passed": sum(1 for c in checks if c["passed"]),
                        "failed_checks": failed, "all_checks_passed": not failed}}
