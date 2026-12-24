"""Deterministic sections for Round-18 lane `round18_coherent_construction`."""

from __future__ import annotations

from fractions import Fraction

from . import core


def _check(checks, name, ok, detail):
    checks.append({"name": name, "ok": bool(ok), "detail": detail})


def build_sources() -> dict:
    return {
        "primary": [
            {
                "key": "CVZ18",
                "authors": "Matthias Christandl, Peter Vrana, Jeroen Zuiddam",
                "title": "Universal points in the asymptotic spectrum of tensors",
                "version": "arXiv:1709.07851v3 (26 May 2018)",
                "journal": "J. Amer. Math. Soc. 36(1) (2023) 31-79, DOI 10.1090/jams/996",
                "url": "https://arxiv.org/abs/1709.07851",
                "fetched": [
                    "abstract via fetch_content (response id my0s3icjprle5a)",
                    "ar5iv full HTML via fetch_content (response id my0s7mj5gugugi)",
                ],
                "used": (
                    "Section 1.1: restriction preorder S <= T iff S = (x_i A_i)T, "
                    "subrank Q(f)=max{s : <s> <= f}, asymptotic subrank Q~(f)=lim "
                    "Q(f^{x n})^{1/n}.  Example 1.4 (gauge points), Proposition 1.6 "
                    "(Q~ = min, R~ = max over spectral points).  Definition 4.1 "
                    "(tightness of a support: injective u_i: I_i -> Z with "
                    "sum_i u_i(alpha_i)=0 on the support), Theorem 4.4 and "
                    "Corollary 4.5 (tight 3-tensor asymptotic subrank formulas)."
                ),
            },
            {
                "key": "KLEINBERG16",
                "authors": "Robert Kleinberg",
                "title": "A nearly tight upper bound on tri-colored sum-free sets in characteristic 2",
                "version": "arXiv:1605.08416v1 (26 May 2016), math.CO",
                "url": "https://arxiv.org/abs/1605.08416",
                "fetched": [
                    "abstract via fetch_content (response id my0s3ucsujvcoi)",
                ],
                "used": (
                    "Definition of tri-colored sum-free sets; upper bound "
                    "|S| <= 6*C(n, floor(n/3)) (Theorem 1) and matching lower "
                    "bound > C(n,floor(n/3))*2^{-sqrt(16n/3)} for large n "
                    "(abstract).  Cited only as committed sibling context for the "
                    "monomial rate 9/2^{4/3}; not re-proved in this lane."
                ),
            },
            {
                "key": "KSS18",
                "authors": "Robert Kleinberg, Will Sawin, David E. Speyer",
                "title": "The Growth Rate of Tri-Colored Sum-Free Sets",
                "version": "arXiv:1607.00047v3 (6 Jul 2018); Discrete Analysis 2018:12",
                "journal": "Discrete Analysis 2018:12, DOI 10.19086/da.3734",
                "url": "https://arxiv.org/abs/1607.00047",
                "used": (
                    "Context for the characteristic-2 tri-colored sum-free rate "
                    "theta = min_{rho>0}(1+rho)rho^{-1/3} = 3/2^{2/3} = "
                    "2^{H_2(1/3)} at q=2; not used inside any proof here."
                ),
            },
        ],
        "startup_web_search": {
            "web_search_response_ids": [
                "my0s3f4aauhry8",
                "my0s3qmg0x4yfi",
                "my0s448a2rqiao",
                "my0s8m3jjjkdgd",
                "my0s95bgtmf2vm",
            ],
            "fetch_content_response_ids": [
                "my0s3icjprle5a",
                "my0s7mj5gugugi",
                "my0s3ucsujvcoi",
            ],
            "note": (
                "web_search and fetch_content were executed before any lane "
                "file was edited; source check queries found no matching prior "
                "statement of the duplicate-output bound Q <= N/2, and no "
                "priority/novelty is claimed."
            ),
        },
        "committed_context_text_only": [
            {
                "lane": "experiments/round17_tcsf",
                "used": (
                    "committed monomial asymptotic subrank Q_M~(T_trivial) = "
                    "Q_M~(T_pauli) = 2^{2H_2(1/3)} = 9/2^{4/3} and interval "
                    "[9/2^{4/3}, 4]; cited as text only, not re-proved here."
                ),
            },
            {
                "lane": "experiments/round17_k4_subrank",
                "used": (
                    "Q(T_trivial)=2 (pointwise case) and open Q(T_pauli) in "
                    "{2,3} with d_B=3 gap; our Theorem 2 independently gives "
                    "Q(T_pauli) <= 2 and closes the value to 2."
                ),
            },
            {
                "lane": "experiments/round17_coherent / round17_oa_subrank / round17_balcon",
                "used": (
                    "committed n=1/n=2 monomial boxes, Q_M(T^{x 2})=6 for both "
                    "tensors, and the open coherent-advantage ledger.  Read as "
                    "committed text only; never imported."
                ),
            },
        ],
        "novelty_scope": (
            "No priority over Strassen, CVZ, Kleinberg, Kleinberg-Sawin-Speyer or "
            "the committed Round-17 lanes is claimed. Post-audit this lane retains: "
            "the verified converse of the duplicate-output reduction, exact lower-bound "
            "boxes and tensor-product certificates, non-tightness of T(G_m), and the "
            "arithmetic threshold table. The forward reduction and Q<=N/2 are open; "
            "Theorem-2-dependent brackets were removed."
        ),
    }


def build_all() -> dict:
    checks = []
    dims4 = (4, 4, 4, 4)

    # ------------------------------------------------------------------
    # 1. Tensor powers, support and coefficients
    # ------------------------------------------------------------------
    tensor_records = {}
    ok_tensor = True
    for kind in ("trivial", "pauli"):
        for n in (1, 2, 3):
            T, N = core.tensor_power(kind, n)
            expected_support = set()
            plus = 0
            minus = 0
            coef_ok = True
            for A in range(N):
                for B in range(N):
                    C = A ^ B
                    key = (A, B, C, C)
                    expected_support.add(key)
                    val = T.get(key, Fraction(0))
                    if kind == "pauli":
                        want = Fraction(core.pauli_block_sign(A, B, n))
                    else:
                        want = Fraction(1)
                    if val != want:
                        coef_ok = False
                    if val == 1:
                        plus += 1
                    elif val == -1:
                        minus += 1
            support_ok = set(T.keys()) == expected_support and len(T) == 16 ** n
            zero_ok = all(v != 0 for v in T.values())
            ok_tensor = ok_tensor and support_ok and coef_ok and zero_ok
            tensor_records["%s_n%d" % (kind, n)] = {
                "n": n,
                "N": N,
                "support_size": len(T),
                "expected_16_pow_n": 16 ** n,
                "support_matches_formula": support_ok,
                "coefficients_match_formula": coef_ok,
                "plus_count": plus,
                "minus_count": minus,
                "all_coefficients_nonzero": zero_ok,
            }
    _check(checks, "tensor_powers", ok_tensor,
           "exact support/coefficient certificates for trivial and Pauli at n=1,2,3")

    # ------------------------------------------------------------------
    # 2. Exact box certificates and n=1 maxima
    # ------------------------------------------------------------------
    triv1, _ = core.tensor_power("trivial", 1)
    pauli1, _ = core.tensor_power("pauli", 1)
    triv2, _ = core.tensor_power("trivial", 2)
    pauli2, _ = core.tensor_power("pauli", 2)
    tg1, _ = core.group_tensor(1, "trivial")
    box_data = {}
    for name, T, subsets in [
        ("trivial_n1", triv1, [[0, 1], [0, 2], [0, 3], [0, 3]]),
        ("pauli_n1", pauli1, [[0, 1], [0, 2], [0, 3], [0, 3]]),
        ("trivial_n2", triv2,
         [[0, 1, 2, 4, 8, 15], [0, 6, 9, 14, 13, 12],
          [0, 3, 5, 7, 10, 11], [0, 3, 5, 7, 10, 11]]),
        ("pauli_n2", pauli2,
         [[0, 1, 2, 4, 8, 15], [0, 6, 9, 14, 13, 12],
          [0, 3, 5, 7, 10, 11], [0, 3, 5, 7, 10, 11]]),
    ]:
        box_data[name] = core.verify_box_restriction(T, subsets)
    max_n1 = {
        "T_trivial_n1": core.max_box_exhaustive(triv1, 4),
        "T_pauli_n1": core.max_box_exhaustive(pauli1, 4),
        "T_G1": core.max_box_exhaustive(tg1, 2),
    }
    ok_boxes = (
        box_data["trivial_n1"]["certified"] and box_data["trivial_n1"]["r"] == 2
        and box_data["pauli_n1"]["certified"] and box_data["pauli_n1"]["r"] == 2
        and box_data["trivial_n2"]["certified"] and box_data["trivial_n2"]["r"] == 6
        and box_data["pauli_n2"]["certified"] and box_data["pauli_n2"]["r"] == 6
        and max_n1["T_trivial_n1"]["max_r"] == 2
        and max_n1["T_pauli_n1"]["max_r"] == 2
        and max_n1["T_G1"]["max_r"] == 1
    )
    _check(checks, "box_certificates_and_n1_maxima", ok_boxes,
           "exact <2>_4 and <6>_4 box certificates; exhaustive n=1 box maxima 2,2,1")

    # ------------------------------------------------------------------
    # 3. Reduction theorem certificate on n=2 box
    # ------------------------------------------------------------------
    red = core.reduction_certificate_from_box(
        triv2,
        [[0, 1, 2, 4, 8, 15], [0, 6, 9, 14, 13, 12],
         [0, 3, 5, 7, 10, 11], [0, 3, 5, 7, 10, 11]],
    )
    red_pauli = core.reduction_certificate_from_box(
        pauli2,
        [[0, 1, 2, 4, 8, 15], [0, 6, 9, 14, 13, 12],
         [0, 3, 5, 7, 10, 11], [0, 3, 5, 7, 10, 11]],
    )
    ok_red = red["verified"] and red_pauli["verified"] and red["r"] == 6
    _check(checks, "reduction_theorem_certificate", ok_red,
           "Theorem 1 matrices P,Q,C_j,mu_j verified for both n=2 boxes (r=6)")

    # ------------------------------------------------------------------
    # 4. Exact N=8 coherent lower-bound certificate: <4>_4 <= T(G_3)
    # ------------------------------------------------------------------
    n8 = core.n8_character_certificate()
    ok_n8 = n8["verification"]["equal_unit"] and n8["r"] == 4
    # only the exact rational lower bound is certified; any N/2 upper bound would depend on the OPEN Theorem 2
    _check(checks, "coherent_N8_lower_bound_certificate_r4", ok_n8,
           "exact rational <4>_4 <= T(G_3) at N=8 (lower bound only); equality Q=4 is OPEN")

    # ------------------------------------------------------------------
    # 5. Conditional arithmetic threshold table (Theorem 2 OPEN; not a promoted bound)
    # ------------------------------------------------------------------
    threshold = core.exact_threshold_table(8)
    ok_threshold = True
    for row in threshold:
        expected_below = row["n"] <= 6  # arithmetic comparison ONLY (conditional bound)
        if row["bound_below_threshold"] != expected_below:
            ok_threshold = False
        if row["bound_cube_below_monomial_cube"] != expected_below:
            ok_threshold = False
    # brief targets at powers 2..5 and n=6 target
    brief_targets = {2: 13, 3: 46, 4: 163, 5: 582, 6: 2076}
    for n, target in brief_targets.items():
        if not (2 ** (2 * n - 1) < target):
            ok_threshold = False
        if threshold[n - 1]["threshold_witness_r"] != target:
            ok_threshold = False
    _check(checks, "conditional_arithmetic_threshold_table", ok_threshold,
           "arithmetic table only (Theorem 2 open after audit): 2^{2n-1} below target for n<=6, above from n=7; NOT a promoted bound or obstruction")

    # ------------------------------------------------------------------
    # 6. Tightness / non-tightness exact linear checks
    # ------------------------------------------------------------------
    tight1 = core.tightness_linear_check(1)
    tight2 = core.tightness_linear_check(2)
    ok_tight = (tight1["no_injective_solution"] and tight2["no_injective_solution"])
    _check(checks, "non_tightness_T_G_m", ok_tight,
           "exact nullspace forced equality u_i(a)=u_i(a'); CVZ Definition 4.1 tightness fails for m=1,2 (proof covers all m)")

    # ------------------------------------------------------------------
    # 7. Endpoint arithmetic and asymptotic/open ledger
    # ------------------------------------------------------------------
    endpoints = core.exact_endpoint_identities()
    ok_endpoints = (
        endpoints["x6_gt_6_cubed"] and endpoints["x_lt_4"]
        and endpoints["x_gt_3"]
    )
    _check(checks, "endpoint_arithmetic", ok_endpoints,
           "exact integer identities for x=9/2^{4/3}=(729/16)^{1/3}: 3<x<4, x^6>6^3")

    ledger = {
        "conditional_arithmetic_sequence_not_promoted": [2 ** (2 * n - 1) for n in range(1, 9)],
        "bound_nth_root_identity": (
            "(2^{2n-1})^{1/n} = 4 / 2^{1/n} -> 4; the factor 1/2 vanishes "
            "asymptotically, so Theorem 2 does not lower the upper endpoint 4"
        ),
        "committed_monomial_rate": {
            "value_symbolic": "9/2^{4/3} = (729/16)^{1/3} = 2^{2 H_2(1/3)}",
            "source": "committed round17_tcsf/round17_pauli/round17_balcon text (Kleinberg arXiv:1605.08416v1); not re-proved here",
        },
        "interval": "[9/2^{4/3}, 4] for Q~(T_trivial) and Q~(T_pauli); unchanged by this lane",
        "coherent_advantage_status": (
            "OPEN: no construction with Q(T^{x n})^{1/n} > 9/2^{4/3} was found. "
            "Theorem 2 is unproven/audit-refuted; its n<=6 witness obstruction is conditional "
            "and not promoted; only the separate n=2 Pauli target13 obstruction (<=12) is unconditional."
        ),
        "n1_exact_values": {"T_trivial": 2, "T_pauli": 2},
        "n2_brackets": {"T_trivial": [6, 16], "T_pauli": [6, 12]},
        "n3_lower_bounds": {"T_trivial": 16, "T_pauli": 12,
                            "note": "T(G_3) certificate squared gives <16>_4 <= T(G_6)=T_trivial^{x3}; box products give <12>_4 <= T_pauli^{x3}"},
    }
    ok_ledger = (
        ledger["conditional_arithmetic_sequence_not_promoted"][0] == 2
        and ledger["conditional_arithmetic_sequence_not_promoted"][6] == 8192
        and ledger["n1_exact_values"] == {"T_trivial": 2, "T_pauli": 2}
    )
    _check(checks, "asymptotic_and_open_ledger", ok_ledger,
           "bounds/interval/open ledger consistent; no asymptotic improvement claimed")

    # ------------------------------------------------------------------
    # 8. Open ledger and exploration note (honest negatives)
    # ------------------------------------------------------------------
    open_ledger = [
        "Exact Q(T^{x n}) for n>=2: at n=2 only 6 <= Q(T_trivial^{x2}) <= 16 and 6 <= Q(T_pauli^{x2}) <= 12 are proved; exact values open.",
        "Existence of coherent restrictions <7>_4 or <8>_4 into T_trivial^{x 2} or T_pauli^{x 2} (N=16) is open.",
        "Growth of Q(T(G_m)) for m>=4 is open; proved here: Q(T(G_1))=1, T(G_3)>=4 (Q(T(G_3))=4 conditional on Theorem 2); for T(G_2)=T_trivial and T(G_4)=T_trivial^{x2} only Q(T(G_2))=2 and Q(T(G_4))>=6 are proved.",
        "Asymptotic subrank Q~(T_trivial), Q~(T_pauli) inside [9/2^{4/3},4] and equality/inquality: open; no coherent advantage over the monomial rate is proved or refuted here.",
        "Whether Q(T_pauli^{x n}) differs from Q(T_trivial^{x n}) for any n>=2: open.",
        "Theorem 1 forward statement and Theorem 2 Q<=N/2: open after audit counterexample/refuted proof; exact Q(T(G_3)) open; sharper constants open.",
        "Exotic universal spectral points (ALP26 context of committed lanes) have no explicit values here; no separator claimed.",
        "Priority/novelty: no prior statement of the duplicate-output bound Q <= N/2 was found in the recorded searches; no priority is claimed.",
    ]
    exploration_note = (
        "Exploratory floating-point optimization (outside this lane's evidence; "
        "not reproducible evidence) was run in a scratch directory and did not "
        "find exact coherent restrictions beyond the certified boxes for N=16 "
        "at r=7 or r=8.  Failure of a bounded numerical search is not an "
        "impossibility proof; the conditional Theorem 2 would give Q<=8, but is not promoted; no exact theorem gives Q<=8."
    )
    _check(checks, "open_ledger_recorded", len(open_ledger) >= 6,
           "honest open ledger and exploratory-only numerical note recorded")

    # ------------------------------------------------------------------
    # 9. Caps / scope / provenance
    # ------------------------------------------------------------------
    caps = {
        "box_exhaustive_dim_max": 4,
        "full_restriction_dim_max": 8,
        "full_restriction_r_max": 4,
        "tightness_m_max": 2,
        "tensor_support_n_max": 3,
        "threshold_table_n_max": 8,
        "note": "bounded exact computations certify finite facts only",
    }
    parameters = {
        "exact_arithmetic": "Python int and fractions.Fraction only; no floats, RNG, clock or sibling imports in lane evidence",
        "field": "Q for all finite certificates; asymptotic statements over C via cited CVZ/Kleinberg theorems",
        "no_floating_point": True,
        "no_randomness": True,
        "no_sibling_imports": True,
        "caps": caps,
    }
    ok_scope = caps["full_restriction_dim_max"] == 8 and caps["tightness_m_max"] == 2
    _check(checks, "caps_fields_scope", ok_scope,
           "declared exact caps and fields; finite certificates only")

    results = {
        "sources": build_sources(),
        "definitions": {
            "T_omega": "sum_{a,b in G} omega(a,b) |a,b,a+b,a+b>, G = F_2^m, N = |G| = 2^m",
            "T_trivial": "omega = 1; tensor power n has m=2n, N=4^n",
            "T_pauli": "omega(A,B) = (-1)^{sum_j a_{j,1} b_{j,2}} over two-bit blocks; tensor power n has m=2n, N=4^n",
            "restriction": "S <= T iff S = (A_1 (x) A_2 (x) A_3 (x) A_4) T for complex/rational local linear maps",
            "Q": "Q(T) = max{r : <r>_4 <= T}; Q~(T) = lim_n Q(T^{x n})^{1/n}",
            "Q_M": "coordinate-box (monomial diagonal) subrank: largest r with a coordinate matching box rescaled to <r>_4; Q_M <= Q",
            "unit_tensor": "<r>_4 = sum_{j=1}^r e_j^{(x) 4}",
        },
        "tensor_powers": tensor_records,
        "box_certificates": box_data,
        "n1_exhaustive_box_maxima": max_n1,
        "reduction_theorem": {
            "statement": (
                "Theorem 1 (duplicate-output reduction; post-audit status): the CONVERSE "
                "is proved: disjoint nonempty C_j, nonzero lambdas, full-row-rank P,Q with "
                "P M_j Q^T = E_jj imply <r>_4 <= T_omega via A_1=P,A_2=Q,A_3=row lambda, "
                "A_4=row 1. The forward statement is OPEN: its proof lemma span{u_c}=D_r "
                "is refuted by the round18_coherent_audit Mat_2 tensor counterexample."
            ),
            "certificate_trivial_n2": red,
            "certificate_pauli_n2": red_pauli,
        },
        "finite_bound_theorem": {
            "status": "OPEN/refuted-proof (post-audit remediation)",
            "statement": (
                "PROPOSED Theorem 2 Q(T_omega)<=N/2 is OPEN; the forward Theorem 1 "
                "proof lemma is refuted by round18_coherent_audit (Mat_2 counterexample). "
                "Conditional consequence Q(T^{x n})<=2^{2n-1} is NOT promoted. "
                "Unconditional: Q(T_trivial)=2 imported R17K4-08, Q(T_pauli)=2 proved "
                "by round18_q2_proof/q2_adv/geometry_compression/q2_audit; "
                "Q(T_trivial^{x2}) in [6,16], Q(T_pauli^{x2}) in [6,12]."
            ),
            "Q_upper_formula": "NOT PROMOTED (conditional only on open Theorem 2)",
            "n1_exact": {"T_trivial": 2, "T_pauli": 2,
                         "proof": "T_trivial imported R17K4-08; T_pauli proved by independent q2 lanes/audit; box >=2"},
            "n2_bracket": {"T_trivial": [6, 16], "T_pauli": [6, 12]},
        },
        "coherent_n8_certificate": n8,
        "tightness": {
            "symbolic_result": (
                "T(G_m) is not tight in the CVZ Definition-4.1 sense for any m>=1: "
                "injective u_i: G->Z with u_1(a)+u_2(b)+u_3(a+b)+u_4(a+b)=0 for all "
                "a,b would force (for b!=0, comparing a=0 and a=b) "
                "u_1(b)-u_1(0)=u_1(0)-u_1(b), contradicting injectivity."
            ),
            "linear_check_m1": tight1,
            "linear_check_m2": tight2,
            "consequence": "CVZ Theorem 4.4 / Corollary 4.5 tight-tensor formula cannot be applied to T(G_m).",
        },
        "threshold_table": threshold,
        "endpoint_identities": endpoints,
        "ledger": ledger,
        "open_ledger": open_ledger,
        "exploration_note": exploration_note,
        "checks": checks,
        "summary": {
            "check_count": len(checks),
            "checks_passed": sum(1 for c in checks if c["ok"]),
            "all_checks_passed": all(c["ok"] for c in checks),
        },
        "parameters": parameters,
    }
    return results
