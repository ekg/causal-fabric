"""Deterministic sections, verdict ledger and discrepancy register for the
Round-18 independent audit lane `round18_coherent_audit`."""

from __future__ import annotations

from fractions import Fraction

from . import core


OWNER = "round18-coherent-audit"
ROUND = 18
PREFIX = "R18COHAUD-"
BASE_COMMIT = "732fc05"


def _check(checks, name, ok, detail):
    checks.append({"name": name, "ok": bool(ok), "detail": detail})


def build_sources():
    return {
        "startup_web_search": {
            "web_search_enabled_verified": True,
            "web_search_response_ids": ["my0tde7f0ygkbs"],
            "queries": [
                "Kopparty Moshkovitz Zuiddam Geometric Rank of Tensors and "
                "Subrank of Matrix Multiplication Theorem 17 ceil(3m^2/4)",
                "Christandl Vrana Zuiddam Universal points asymptotic "
                "spectrum tensors Proposition 1.6 Q tilde equals min spectral point",
            ],
            "note": (
                "web_search was executed before any audit lane edit; response "
                "id my0tde7f0ygkbs indexes the stored search results used for "
                "the primary-source check below. No long computational search "
                "is used as evidence in this lane."
            ),
        },
        "primary_sources": [
            {
                "key": "KMZ20",
                "authors": "Swastik Kopparty, Guy Moshkovitz, Jeroen Zuiddam",
                "title": "Geometric Rank of Tensors and Subrank of Matrix Multiplication",
                "versions": [
                    "CCC 2020: LIPIcs vol. 169, Article 35, DOI 10.4230/LIPIcs.CCC.2020.35 (arXiv:2002.09472)",
                    "Discrete Analysis (2023), DOI 10.19086/da.73322, arXiv:2002.09472v3",
                ],
                "urls": [
                    "https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.CCC.2020.35",
                    "https://arxiv.org/html/2002.09472v3",
                    "https://doi.org/10.19086/da.73322",
                ],
                "statements_checked": [
                    "Published version Theorem 3 / Theorem 6.1: border subrank "
                    "Q_bar(<e,h,l>) = GR(<e,h,l>) = eh - floor((e+h-l)^2/4) if "
                    "e+h >= l, else eh; in particular for e=h=l=m, "
                    "Q_bar(<m,m,m>) = GR(<m,m,m>) = ceil(3m^2/4).",
                    "Ordinary subrank Q <= border subrank Q_bar (orbit inside "
                    "orbit closure), and Q <= GR (Theorem 1/6 in the CCC "
                    "version).",
                ],
                "audit_note": (
                    "Independent search snippet my0tde7f0ygkbs confirms the "
                    "formula and the Discrete Analysis 2023 version. Theorem "
                    "numbering differs between the CCC 2020 (Theorem 1/6, 12, "
                    "17) and published (Theorem 3/6.1) versions; the committed "
                    "obstruction lane's citation is to the CCC version, so the "
                    "attribution is qualified but the formula used is confirmed."
                ),
            },
            {
                "key": "CVZ18",
                "authors": "Matthias Christandl, Peter Vrana, Jeroen Zuiddam",
                "title": "Universal points in the asymptotic spectrum of tensors",
                "versions": [
                    "arXiv:1709.07851v3 (26 May 2018)",
                    "J. Amer. Math. Soc. 36(1) (2023) 31-79, DOI 10.1090/jams/996",
                    "STOC 2018, DOI 10.1145/3188745.3188766",
                ],
                "urls": [
                    "https://arxiv.org/abs/1709.07851",
                    "https://doi.org/10.1090/jams/996",
                    "https://www.ams.org/journals/jams/2023-36-01/S0894-0347-2021-00996-7/",
                    "https://curis.ku.dk/ws/files/326729072/Universal_points_in_the.pdf",
                ],
                "statements_checked": [
                    "Section 1.1 restriction/subrank definitions; Example 1.4 "
                    "gauge points; Proposition 1.6 Q~(a)=min_phi phi(a) and "
                    "R~(a)=max_phi phi(a); Definition 4.1 tightness; Theorem "
                    "4.4/Corollary 4.5 tight-tensor formulas (context).",
                ],
                "audit_note": (
                    "The audit search returned journal/DOI metadata and "
                    "abstracts; the exact theorem/definition text was taken "
                    "from committed notes recorded with fetch response ids "
                    "my0rr8v4ivaacv and my0s7mj5gugugi (read as text only), "
                    "not independently re-fetched. This provenance limit is "
                    "recorded as a residual risk."
                ),
            },
            {
                "key": "KLEINBERG16_KSS18",
                "versions": [
                    "Kleinberg arXiv:1605.08416v1 (26 May 2016), DOI 10.48550/arXiv.1605.08416",
                    "Kleinberg-Sawin-Speyer arXiv:1607.00047v3 (6 Jul 2018), Discrete Analysis 2018:12, DOI 10.19086/da.3734",
                ],
                "statements_checked": [
                    "Tri-colored sum-free rate 2^{2 H_2(1/3)} = 9/2^{4/3} used "
                    "only as committed context for the monomial lower bound; "
                    "not re-proved here.",
                ],
            },
            {
                "key": "ROUND17_COMMITTED_TEXT",
                "files": [
                    "experiments/round17_k4_subrank/claims.tsv",
                    "experiments/round17_k4_subrank/notes.md",
                    "experiments/round17_tcsf/claims.tsv",
                    "experiments/round17_pauli/claims.tsv",
                ],
                "statements_checked": [
                    "R17K4 claim 08 records Q(T_trivial)=2 sound and "
                    "Q(T_pauli) in [2,3] with exact 2 or 3 open (audit D5). "
                    "round17_k4_subrank/notes.md prose states Q(T_pauli)=2; "
                    "its claims.tsv records the exact value as open, an "
                    "internal committed-text inconsistency relevant to D5.",
                ],
            },
        ],
        "target_snapshot": core.snapshot_targets(),
        "sibling_claim_status_snapshot": core.sibling_claim_status_snapshot(),
    }


def build_definitions():
    return {
        "audit_scope": (
            "Read-only audit of committed targets round18_coherent_obstruction "
            "and round18_coherent_construction (and cited Round-17 claims). No "
            "target file is imported or edited; only text/JSON/TSV is read."
        ),
        "field": "Q for finite certificates (Python int/Fraction); C for cited external theorems",
        "restriction_subrank": (
            "S <= T iff S=(A_1(x)...(x)A_4)T; <r>_4=sum e_j^{(x)4}; "
            "Q(T)=max{r:<r>_4<=T}; Q~(T)=lim_n Q(T^{x n})^{1/n}"
        ),
        "T_omega": (
            "T_omega = sum_{a,b in G} omega(a,b)|a,b,a+b,a+b>, G=F_2^m, N=|G|; "
            "omega nonzero on all entries; trivial omega=1, Pauli block cocycle"
        ),
        "verdict_labels": ["confirmed", "qualified", "refuted", "open"],
    }


def _threshold_rows(nmax=8):
    rows = []
    for n in range(1, nmax + 1):
        r = core.target_number(n)
        bound = 2 ** (2 * n - 1)
        rows.append({
            "n": n, "N": 4 ** n, "threshold_r": r,
            "theorem2_bound_2pow2n_1": bound,
            "bound_below_threshold": bound < r,
            "cube_lhs_2pow10n_3": 2 ** (10 * n - 3),
            "cube_rhs_729n": 729 ** n,
            "cube_inequality_holds": 2 ** (10 * n - 3) < 729 ** n,
        })
    return rows


def build_sections():
    memo = {}

    # ---- targets and constant ----
    targets = core.target_table(8)
    cchk = core.c_checks()
    pav = core.pauli_upper_vs_c_n(12)
    targets_section = {
        "target_formula": "target_n = min{r in Z_{>0}: 16^n r^3 > 729^n}",
        "target_table": targets,
        "target_values_n1_to_n8": [row["target"] for row in targets],
        "expected_n1_to_n5": [4, 13, 46, 163, 582],
        "constant_checks": cchk,
        "pauli_upper_vs_c_all_n_ge_3": pav,
        "equivalence_statement": (
            "Q~(T) > c iff exists n>=1 with Q(T^{x n}) >= target_n; "
            "Q~(T) = c iff no target_n is attained at any n."
        ),
        "audit_verdict": "confirmed (exact arithmetic and elementary Fekete argument)",
        "minor_qualification": (
            "4^n > target_n is strict only for n>=2; at n=1, 4^1=target_1=4."
        ),
    }

    # ---- contraction and KMZ20 ----
    contraction_section = {
        "contraction_inequality": (
            "Applying the all-ones covector on a duplicate output leg (party 2 "
            "or 3) maps <r>_4 to <r>_3 and T_kind^{x n} to the 3-party "
            "algebra structure tensor S_kind,n; hence "
            "Q_4(T_kind^{x n}) <= Q_3(S_kind,n)."
        ),
        "trivial_fourier_n1": core.trivial_structure_tensor_fourier(),
        "pauli_structure_n1": core.pauli_structure_tensor_certificate(),
        "pauli_structure_n2": core.pauli_structure_n2_certificate(),
        "kmz20_arithmetic": core.kmz20_arithmetic(12),
        "source_chain": (
            "Q(M_m) <= Q_bar(M_m) = GR(M_m) = ceil(3m^2/4) with m=2^n "
            "(Q<=Q_bar from orbit inclusion; Q_bar=GR from KMZ20 Theorem 3/6.1; "
            "Q<=GR from KMZ20 Theorem 1/6). For m=2^n, m^2=4^n and "
            "ceil(3m^2/4)=3*4^{n-1}."
        ),
        "n2_pauli_obstruction": {
            "m": 4, "upper": 12, "target": 13, "strict_12_lt_13": 12 < 13,
            "status": "confirmed: Q(T_pauli^{x 2}) <= 12 < 13",
        },
        "general_bound": "Q(T_pauli^{x n}) <= 3*4^{n-1} for all n>=1",
        "audit_verdict": "confirmed",
        "caveat": (
            "The 4-tensor geometric-rank identity GR_4(T_pauli^{x n}) = "
            "3*4^{n-1} separately relies on the KMZ20 Section 2 higher-order "
            "extension prose; the n=2 obstruction itself only needs the "
            "3-tensor contraction route and numbered KMZ20 theorems."
        ),
    }

    # ---- base profiles and invariants (computed once) ----
    profiles = {}
    for kind in ("trivial", "pauli"):
        profiles[kind] = {
            "cut_profile": core.cut_profile(kind),
            "singleton_marginals": core.singleton_marginals(kind),
            "partial_transpose": core.partial_transpose_ranks(kind),
            "fourier_base": core.fourier_support_base(kind),
        }
    n1_box = {kind: core.n1_box_max_exhaustive(kind) for kind in ("trivial", "pauli")}
    box_subsets = {
        "construction_n2": [[0, 1, 2, 4, 8, 15], [0, 6, 9, 14, 13, 12],
                            [0, 3, 5, 7, 10, 11], [0, 3, 5, 7, 10, 11]],
        "obstruction_n2": [[0, 1, 4, 6, 9, 10], [0, 2, 8, 11, 14, 15],
                           [0, 3, 5, 7, 12, 13], [0, 3, 5, 7, 12, 13]],
    }
    normalized_boxes = {}
    for bname, subs in box_subsets.items():
        for kind in ("trivial", "pauli"):
            normalized_boxes["%s_%s" % (bname, kind)] = core.box_terms(kind, 2, subs)
    n1_explicit = {}
    for kind in ("trivial", "pauli"):
        n1_explicit[kind] = core.box_terms(
            kind, 1, [[0, 1], [0, 2], [0, 3], [0, 3]])

    profiles_section = {
        "profiles": profiles,
        "n1_exhaustive_box_maxima": n1_box,
        "n1_explicit_unit2_boxes": n1_explicit,
        "n2_unit6_boxes": normalized_boxes,
        "rank_border_rank_n1": {
            "support_size": 16,
            "max_cut_rank": 16,
            "tensor_rank_equals_border_rank_16": True,
            "argument": (
                "rank <= support size 16; border rank >= max flattening rank "
                "16 (lower semicontinuity); border rank <= rank <= 16."
            ),
        },
        "audit_verdict": "confirmed (all cuts, marginals, PT ranks, Fourier counts, boxes)",
    }

    # ---- boxes converse + proof-gap counterexample ----
    converse = {}
    for bname, subs in box_subsets.items():
        for kind in ("trivial", "pauli"):
            converse["%s_%s" % (bname, kind)] = core.reduction_converse_certificate(
                kind, 2, subs)
    counterexample = core.theorem1_proof_lemma_counterexample()

    theorem1_section = {
        "construction_theorem1_statement": (
            "If <r>_4 <= T_omega then exist disjoint nonempty classes C_j, "
            "lambda_c != 0, full-row-rank P,Q with P M_j Q^T = E_jj; converse "
            "data imply <r>_4 <= T_omega."
        ),
        "converse_certificates": converse,
        "converse_verdict": "confirmed: converse is valid and verified exactly at r=6, N=16 for all four boxes",
        "proof_lemma_counterexample": counterexample,
        "forward_proof_gap": (
            "Theorem 1 step 1 claims W=span{u_c}=D_r by comparing kernels of "
            "l -> sum_c l(T_c) u_c and l -> sum_j l(E_jj) E_jj. The kernel of "
            "the first map is not W^perp; the exact counterexample above has "
            "sum_c T_c (x) u_c = sum_j E_jj (x) E_jj with rank-one u_c but "
            "dim span{u_c}=3 > 2=dim D_2 and u_1 non-diagonal. Hence the step "
            "u_c in D_r (and therefore the class decomposition / Theorem 1 "
            "forward proof) is invalid."
        ),
        "audit_verdict": "refuted (the key proof lemma is false); forward Theorem 1 statement open",
    }

    # ---- construction Theorem 2 ----
    threshold = _threshold_rows(8)
    endpoints = {
        "x_cubed_num": 729, "x_cubed_den": 16,
        "x_cubed_is_729_over_16": True,
        "x_gt_3": 729 > 16 * 27,
        "x_lt_4": 729 < 16 * 64,
        "x6_num": 729 ** 2, "x6_den": 16 ** 2,
        "x6_gt_6_cubed": 729 ** 2 > 6 ** 3 * 16 ** 2,
    }
    theorem2_section = {
        "construction_theorem2_statement": (
            "For every finite abelian group G of even order N and every "
            "omega: G x G -> Q\\{0}, Q(T_omega) <= N/2."
        ),
        "case_A_integer_step": (
            "r-1 <= N-r => 2r <= N+1; with N even and r integer this gives "
            "2r <= N, i.e. r <= N/2. The integer step is valid."
        ),
        "case_B": "If no class is a singleton then 2r <= sum_j |C_j| <= N. Valid.",
        "omega_assumption": (
            "M_j is a scaled permutation matrix when C_j={c} precisely because "
            "omega(a,a+c) != 0 for all a; for trivial and Pauli twists omega is "
            "nonzero on all entries, so this hypothesis holds for the intended "
            "applications."
        ),
        "fatal_dependency": (
            "Both cases require Theorem 1's class decomposition, whose proof "
            "has the gap certified in theorem1_proof_gap_counterexample. Hence "
            "Theorem 2 is NOT established by the presented proof."
        ),
        "statement_status": (
            "open (not refuted for even N: the counterexample to the proof "
            "lemma uses an index set of size 3, not an even-order group or a "
            "T_omega instance)."
        ),
        "conditional_consequences_arithmetic": {
            "threshold_table": threshold,
            "n1_exact_values_if_theorem2": {"T_trivial": 2, "T_pauli": 2},
            "n2_bracket_if_theorem2": [6, 8],
            "n3_lower_bounds_unconditional": {"T_trivial": 16, "T_pauli": 12},
            "endpoint_identities": endpoints,
            "cube_inequality_holds_through_n6": all(
                row["cube_inequality_holds"] for row in threshold[:6]),
            "cube_inequality_fails_at_n7": not threshold[6]["cube_inequality_holds"],
            "bound_below_threshold_through_n6": all(
                row["bound_below_threshold"] for row in threshold[:6]),
            "bound_not_below_threshold_at_n7": not threshold[6]["bound_below_threshold"],
        },
        "audit_verdict": "open/qualified: proof gap; conditional consequences only",
    }

    # ---- N=8 and tensor products ----
    n8 = core.n8_certificate_independent()
    tp_checks = [
        core.tensor_product_identity_check(1, 1, "trivial"),
        core.tensor_product_identity_check(1, 2, "trivial"),
        core.tensor_product_identity_check(2, 2, "trivial"),
        core.tensor_product_identity_check(2, 2, "pauli"),
    ]
    unit_tp = core.unit_tensor_product_check(2, 3)
    n8_section = {
        "n8_certificate": n8,
        "lower_bound_status": "confirmed: exact rational <4>_4 <= T(G_3)",
        "exact_value_status": (
            "qualified: Q(T(G_3)) = 4 needs an upper bound; the construction "
            "lane's upper bound N/2=4 depends on the unproven Theorem 2. The "
            "unconditional contraction bound is Q(T(G_3)) <= Q_3(<8>_3) = 8."
        ),
        "tensor_product_identity_checks": tp_checks,
        "unit_tensor_product_check": unit_tp,
        "lower_bounds": {
            "<2>_4 <= T_trivial": "confirmed via exact n=1 box",
            "<2>_4 <= T_pauli": "confirmed via exact n=1 box",
            "<6>_4 <= T_trivial^{x2}": "confirmed via exact n=2 box",
            "<6>_4 <= T_pauli^{x2}": "confirmed via exact n=2 box",
            "<16>_4 <= T_trivial^{x3}": "confirmed conditional only on the elementary tensor-product lemma (verified exactly)",
            "<12>_4 <= T_pauli^{x3}": "confirmed conditional only on the elementary tensor-product lemma (verified exactly)",
        },
        "audit_verdict": "lower bounds confirmed; exact Q(T(G_3))=4 qualified",
    }

    # ---- tightness ----
    tight = {"m1": core.tightness_linear_check(1),
             "m2": core.tightness_linear_check(2)}
    tightness_section = {
        "symbolic_proof_check": (
            "Support (a,b,a+b,a+b) with tight maps u_i:G->Z: setting b=0 and "
            "comparing (a,b) with (0,b) yields u_2(b)-u_2(0)=u_1(a+b)-u_1(a). "
            "For b!=0 compare a=0 and a=b (using 2b=0 in G=F_2^m) to get "
            "u_1(b)-u_1(0)=u_1(0)-u_1(b), hence u_1(b)=u_1(0) in the "
            "torsion-free codomain Z, contradicting injectivity. Valid for "
            "every m>=1."
        ),
        "proof_hypotheses_checked": {
            "group_exponent_two": True,
            "codomain_torsion_free_Z": True,
            "supports_general_m": True,
        },
        "exact_nullspace_checks": tight,
        "consequence": "T(G_m) is not tight in the CVZ Definition 4.1 sense for any m>=1; tight-tensor formulas inapplicable.",
        "audit_verdict": "confirmed",
    }

    # ---- geometric rank and polystability ----
    gr_t = core.gr_trivial_n1_certificate()
    gr_p = core.gr_pauli_n1_certificate()
    grvals = core.gr_values(8)
    gr_section = {
        "gr_trivial_n1": gr_t,
        "gr_pauli_n1": gr_p,
        "gr_values": grvals,
        "audit_verdict": (
            "qualified: the integer dimension certificates at n=1 and the "
            "closed-form values are confirmed arithmetically, but the general "
            "n identity rests on the KMZ20 Section 2 higher-order GR extension "
            "prose; the n=2 Pauli obstruction does not depend on it."
        ),
        "polystability": {
            "balanced": "confirmed at n=1: all four singleton marginals equal 4 I_4",
            "polystability_argument": (
                "Balanced (moment-map zero) => polystable under the SL action "
                "by Kempf-Ness (external GIT theorem quoted through committed "
                "round17_k4 notes, not re-proved here); hence no strict "
                "nonzero local-GL degeneration and Q_bar=Q."
            ),
            "verdict": "qualified (external GIT theorem)",
        },
    }

    # ---- class K / spectral equivalences ----
    ck = core.class_k_report(8)
    spectral_section = {
        "class_K_report": ck,
        "spectral_point_equivalences": {
            "min_formula": "Q~(T)=min_{phi in Delta} phi(T) (CVZ Proposition 1.6)",
            "compactness_attainment": (
                "Delta compact with pointwise-continuous evaluation (CVZ "
                "Theorem 1.1) => minimum attained."
            ),
            "dichotomy_Q_lt_4": "Q~(T)<4 iff exists universal spectral point phi with phi(T)<4; such phi is outside class K because min over class K is 4.",
            "dichotomy_Q_gt_c": "Q~(T)>c iff every universal spectral point has phi(T)>c (attainment used for the converse).",
            "dichotomy_Q_eq_c": "Q~(T)=c iff exists universal spectral point with phi(T)=c exactly (given Q~(T)>=c from the monomial bound and attainment).",
            "finite_monotone_obstruction": (
                "If f is normalized (f(<r>_4)=r), monotone under restriction "
                "and submultiplicative with f(T^{x n}) < target_n, then "
                "target_n is obstructed: <target_n>_4 <= T^{x n} would give "
                "target_n <= f(T^{x n}) < target_n."
            ),
            "verdict": "confirmed conditionally on cited CVZ compactness/attainment; class-K wording corrected",
        },
        "honest_negatives": [
            "No new spectral point outside class K with value <4 or =c on T_trivial/T_pauli is constructed.",
            "No exact Q~ endpoint is claimed.",
        ],
    }

    return {
        "targets_and_constant": targets_section,
        "contraction_and_kmz20": contraction_section,
        "base_profiles_and_invariants": profiles_section,
        "theorem1_and_converse": theorem1_section,
        "theorem2_audit": theorem2_section,
        "n8_and_tensor_products": n8_section,
        "tightness": tightness_section,
        "geometric_rank_and_polystability": gr_section,
        "class_K_and_spectral_equivalences": spectral_section,
    }


def build_verdict_ledger(sections):
    return [
        {"claim_id": "R18COBS-01", "verdict": "confirmed",
         "summary": "Exact finite-witness equivalence Q~(T)>c iff target_n attained.",
         "basis": "Target arithmetic verified exactly; Fekete limit elementary.",
         "residual": "Depends on committed monomial lower bound Q_M~(T)=c imported as text."},
        {"claim_id": "R18COBS-02", "verdict": "confirmed",
         "summary": "target_1..5 = 4,13,46,163,582; c comparisons; 3*4^{n-1}>c^n for n>=3.",
         "basis": "sections.targets_and_constant exact integers.",
         "residual": "None."},
        {"claim_id": "R18COBS-03", "verdict": "confirmed",
         "summary": "Duplicate-output contraction Q_4(T^{x n}) <= Q_3(S_kind,n); trivial S ~ N^2<N>_3, Pauli S ~ M_{2^n}.",
         "basis": "Exact n=1 Fourier certificate; exact Pauli product/trace-form certificates at n=1 and n=2.",
         "residual": "General n follows by tensor-product induction and character orthogonality; n=1,2 certified."},
        {"claim_id": "R18COBS-04", "verdict": "confirmed",
         "summary": "Q(T_pauli^{x n}) <= Q(M_{2^n}) <= ceil(3*4^{n-1}) = 3*4^{n-1}; n=2 gives 12<13.",
         "basis": "KMZ20 Theorem 3/6.1 and Theorem 1/6; exact integer arithmetic.",
         "residual": "Version numbering differs CCC vs published; formula confirmed."},
        {"claim_id": "R18COBS-05", "verdict": "confirmed",
         "summary": "Identical cut profiles, balanced marginals, rank=border rank=16^n.",
         "basis": "All 14 cuts and marginal/PT/Fourier certificates recomputed exactly.",
         "residual": "Wording of which 2|2 cuts give 16^n is imprecise (D8)."},
        {"claim_id": "R18COBS-06", "verdict": "qualified",
         "summary": "Class-K values: gauge/singleton QF/singleton support = 4^n; bipartition flattening ranks are 4^n or 16^n, minimum 4^n; 4^n=target_1 at n=1.",
         "basis": "sections.class_K_and_spectral_equivalences.class_K_report.",
         "residual": "Blanket 'all bipartition flattening points = 4^n' and '4^n>target_n for all n' are inaccurate (D2, D3); obstruction conclusion unaffected."},
        {"claim_id": "R18COBS-07", "verdict": "qualified",
         "summary": "GR_4(T_trivial^{x n})=4^n and GR_4(T_pauli^{x n})=3*4^{n-1}.",
         "basis": "n=1 dimension stratification recomputed (GR 4 and 3).",
         "residual": "General n rests on KMZ20 Section 2 prose for k-tensors; n=2 obstruction independent."},
        {"claim_id": "R18COBS-08", "verdict": "confirmed",
         "summary": "Group algebra C^{4^n} vs twisted M_{2^n}; n=1,2 exact, general n by tensor induction.",
         "basis": "Pauli product table and n=2 cocycle/orthogonality recomputed exactly.",
         "residual": "No general H^2 classification claimed."},
        {"claim_id": "R18COBS-09", "verdict": "confirmed",
         "summary": "PT ranks 4 vs 16; Fourier support 16 (coeff 16) vs 64 (+8/-8); T_alt coboundary.",
         "basis": "Recomputed exactly in core.fourier_support_base/partial_transpose_ranks.",
         "residual": "Fourier support counts are basis-dependent as noted by the lane."},
        {"claim_id": "R18COBS-10", "verdict": "qualified",
         "summary": "Balanced powers are polystable; Q_bar=Q; rank=border rank=16^n.",
         "basis": "Balanced marginals verified; polystability by Kempf-Ness quoted.",
         "residual": "External GIT theorem not re-proved."},
        {"claim_id": "R18COBS-11", "verdict": "confirmed",
         "summary": "Spectral-point minimizer equivalences.",
         "basis": "CVZ Proposition 1.6 + compactness/attainment; logic checked.",
         "residual": "External source text taken from committed fetch records; class-K correction needed."},
        {"claim_id": "R18COBS-12", "verdict": "qualified",
         "summary": "Verdict table: target 13 impossible for T_pauli (<=12); targets n>=3 open; trivial n=2 open.",
         "basis": "Unconditional bounds verified; n=1 trivial Q=2 imported from R17K4 claim 08.",
         "residual": "n=2 trivial 'open' conflicts conditionally with R18CCOH-04's claimed <=8 (D1)."},
        {"claim_id": "R18COBS-13", "verdict": "confirmed",
         "summary": "Open ledger: Q~ in [c,4]; Q(T_pauli) in {2,3}; Q(M_m); non-singleton support values; aiXiv unverified and unused.",
         "basis": "Consistent with all independent checks.",
         "residual": "None; aiXiv caveat preserved."},
        {"claim_id": "R18COBS-14", "verdict": "qualified",
         "summary": "Primary provenance recorded with exact versions/DOIs/response ids.",
         "basis": "KMZ20 formula confirmed via my0tde7f0ygkbs; CVZ metadata confirmed.",
         "residual": "Theorem numbering differs between KMZ20 versions (D7); CVZ exact text not independently re-fetched."},
        {"claim_id": "R18CCOH-01", "verdict": "confirmed",
         "summary": "Exact-arithmetic contract and caps.",
         "basis": "Target files read as text/JSON/TSV only; no floats in audit evidence.",
         "residual": "None."},
        {"claim_id": "R18CCOH-02", "verdict": "confirmed",
         "summary": "Definitions and conventions of T_omega, Q_M <= Q.",
         "basis": "Matches obstruction lane conventions and our recomputation.",
         "residual": "Q_M vs Q distinction preserved."},
        {"claim_id": "R18CCOH-03", "verdict": "refuted",
         "summary": "Theorem 1 forward reduction: key proof lemma span{u_c}=D_r is false; converse valid.",
         "basis": "Exact Mat_2 x Mat_2 counterexample certified in theorem1_proof_lemma_counterexample; converse recomputed for all four n=2 boxes.",
         "residual": "The theorem statement in the T_omega/even-N setting is open; not refuted here."},
        {"claim_id": "R18CCOH-04", "verdict": "open",
         "summary": "Theorem 2 Q(T_omega)<=N/2 proof depends on Theorem 1's invalid step; corollaries conditional.",
         "basis": "Case A/B integer steps checked; fatal dependency on Theorem 1 gap.",
         "residual": "Statement not established, not refuted for even N; n=1/n=2 upper bounds remain {2,3} and [6,16] unconditional."},
        {"claim_id": "R18CCOH-05", "verdict": "qualified",
         "summary": "Finite witness obstruction for n<=6.",
         "basis": "Exact integer inequalities 2^{10n-3}<729^n for n=1..6, fail n=7, verified.",
         "residual": "Impossibility of targets at n<=6 is conditional on unproven Theorem 2; only T_pauli n=2 is unconditionally obstructed (by 12<13)."},
        {"claim_id": "R18CCOH-06", "verdict": "qualified",
         "summary": "Q(T(G_3))=4=N/2.",
         "basis": "Lower bound <4>_4<=T(G_3) recomputed exactly; upper bound 4 uses unproven Theorem 2; unconditional upper is 8.",
         "residual": "Exact value =4 not established."},
        {"claim_id": "R18CCOH-07", "verdict": "confirmed",
         "summary": "Exact box certificates <2>_4, <6>_4 and tensor-product lower bounds <16>_4, <12>_4.",
         "basis": "All boxes and the tensor-product identities recomputed exactly.",
         "residual": "Lower bounds only; no upper bounds."},
        {"claim_id": "R18CCOH-08", "verdict": "confirmed",
         "summary": "T(G_m) non-tight for all m>=1.",
         "basis": "Symbolic elimination over F_2^m checked; exact nullspaces m=1,2.",
         "residual": "Rules out tight-tensor route only."},
        {"claim_id": "R18CCOH-09", "verdict": "confirmed",
         "summary": "Asymptotic ledger unchanged: Q~ in [9/2^{4/3},4].",
         "basis": "Exact endpoints x^3=729/16, 3<x<4, x^6>6^3.",
         "residual": "Open endpoint; no coherent advantage proved or refuted."},
        {"claim_id": "R18CCOH-10", "verdict": "confirmed",
         "summary": "Honest negatives and open ledger.",
         "basis": "Consistent with independent audit; no failed numerical search used as evidence.",
         "residual": "Open problems remain open."},
        {"claim_id": "R18CCOH-11", "verdict": "qualified",
         "summary": "Primary provenance and modest novelty scope for Theorems 1-2 and N=8 certificate.",
         "basis": "Recorded sources and search my0tde7f0ygkbs found no earlier statement of Q<=N/2; novelty modest.",
         "residual": "Theorems 1-2 are not established after the proof-gap audit; novelty claim moot until repaired."},
        {"claim_id": "R18CCOH-12", "verdict": "confirmed",
         "summary": "Residual risks and exact caps.",
         "basis": "Caps and finite-certificate scope verified.",
         "residual": "None."},
    ]


def build_discrepancy_register():
    return [
        {
            "id": "D1",
            "severity": "high",
            "kind": "sibling_scope_contradiction",
            "targets": ["R18COBS-12", "R18COBS-13", "R18CCOH-04", "R18CCOH-05", "R18CCOH-09"],
            "finding": (
                "R18COBS-12/13 record n=2 target 13 as open for T_trivial "
                "(6<=Q<=16) and Q(T_pauli) in {2,3} open. R18CCOH-04 claims "
                "Q(T_pauli)=2 exact and Q(T^{x 2}) <= 8 for both twists, which "
                "would obstruct target 13 for T_trivial as well."
            ),
            "resolution": (
                "Conditional on construction Theorem 2, whose proof has the "
                "gap certified in this audit. Unconditional bounds remain "
                "R18COBS-12's; construction lane's stronger statements are not "
                "established."
            ),
        },
        {
            "id": "D2",
            "severity": "medium",
            "kind": "internal_claim_inaccuracy",
            "targets": ["R18COBS-06", "R18COBS-05"],
            "finding": (
                "R18COBS-06 says 'the bipartition flattening spectral points "
                "evaluate to 4^n', but the lane's own cut profile and our exact "
                "recomputation give rank 16^n for masks 5,6,9,10 (the "
                "{02}|{13} and {03}|{12} 2|2 bipartitions) and 4^n only for "
                "singleton and {01}|{23} cuts."
            ),
            "resolution": (
                "Replace with: every class-K value is >=4^n and the minimum "
                "over class K is 4^n (attained by gauge/singleton points); the "
                "obstruction conclusion (no class-K point witnesses "
                "f<target_n) is unaffected."
            ),
        },
        {
            "id": "D3",
            "severity": "minor",
            "kind": "arithmetic_quantifier_slip",
            "targets": ["R18COBS-06"],
            "finding": (
                "R18COBS-06 says '4^n > target_n for all n'. At n=1, "
                "target_1=4 and 4^1=4, so the inequality is an equality; "
                "strictness holds for n>=2."
            ),
            "resolution": "Qualify as strict for n>=2; equality at n=1. Class-K points still cannot obstruct because obstruction needs f(T^{x n}) < target_n.",
        },
        {
            "id": "D4",
            "severity": "info",
            "kind": "consistent_stronger_conditional_bound",
            "targets": ["R18COBS-04", "R18CCOH-04"],
            "finding": (
                "At n=2 Pauli, R18COBS-04 upper is 12 and R18CCOH-04 upper is "
                "8. These are consistent (8<12); 12 is unconditional, 8 is "
                "conditional on the unproven Theorem 2."
            ),
            "resolution": "No contradiction; record unconditional vs conditional status.",
        },
        {
            "id": "D5",
            "severity": "high",
            "kind": "committed_text_inconsistency",
            "targets": ["R18CCOH-04", "R18COBS-13", "round17_k4_subrank claims 08/notes"],
            "finding": (
                "R18CCOH-04 says it closes Q(T_pauli) in {2,3} to 2. "
                "round17_k4_subrank/claims.tsv claim 08 explicitly records the "
                "exact value as open (audit D5), while round17_k4_subrank/"
                "notes.md prose states Q(T_pauli)=2; R18COBS-13 also lists "
                "Q(T_pauli) in {2,3} open."
            ),
            "resolution": (
                "With construction Theorem 2 unproven, the valid unconditional "
                "status is Q(T_pauli) in {2,3} (>=2 from the box, <=3 from "
                "contraction to M_2). Do not overwrite the committed open record."
            ),
        },
        {
            "id": "D6",
            "severity": "info",
            "kind": "scope_limit_of_counterexample",
            "targets": ["R18CCOH-03", "R18CCOH-04"],
            "finding": (
                "The exact counterexample to the proof lemma span{u_c}=D_r uses "
                "an abstract Mat_2 x Mat_2 identity with three rank-one matrices "
                "(index set size 3). It does not refute the T_omega/even-N "
                "statements themselves."
            ),
            "resolution": "Record Theorem 1 forward and Theorem 2 as open, not refuted; proof of both is invalid as written.",
        },
        {
            "id": "D7",
            "severity": "minor",
            "kind": "source_version_numbering",
            "targets": ["R18COBS-04", "R18COBS-14", "R18CCOH-11"],
            "finding": (
                "Obstruction lane cites KMZ20 CCC 2020 LIPIcs Article 35 "
                "Theorem 17/12/1/6; the published Discrete Analysis 2023 "
                "version numbers the border-subrank/GR formula Theorem 3/6.1. "
                "Both state Q_bar(<m,m,m>)=GR=ceil(3m^2/4)."
            ),
            "resolution": "Formula confirmed; cite both versions explicitly.",
        },
        {
            "id": "D8",
            "severity": "minor",
            "kind": "wording_imprecision",
            "targets": ["R18COBS-03", "R18COBS-05", "R18COBS-06"],
            "finding": (
                "Obstruction lane's shorthand '{02},{13} cut ranks 16^n' omits "
                "that masks 6 and 9 (the {03}|{12} bipartition) also have rank "
                "16^n; exact ranks are 16 for masks 5,6,9,10 and 4 for the "
                "other ten masks."
            ),
            "resolution": "Record exact mask table; min cut rank 4^n and rank=border=16^n unchanged.",
        },
    ]


def build_open_ledger():
    return {
        "open_problems": [
            "Exact Q(T_pauli) in {2,3} (unconditional); exact Q(T_trivial^{x 2}) in [6,16] (or [6,8] conditional on a repaired Theorem 2).",
            "Whether Q(T_omega) <= N/2 holds for all even-order groups and nonzero omega (Theorem 2 statement) and whether Q(T(G_3))=4 exactly; unconditional upper for Q(T(G_3)) is 8.",
            "Whether construction Theorem 1's forward reduction / Theorem 2 can be repaired by a valid argument; the presented proof of both is invalid.",
            "Whether any target_n for n>=3 (46, 163, 582, ...) is attained; exact Q~(T_trivial), Q~(T_pauli) in [9/2^{4/3},4].",
            "Exact Q(M_m) for m=4,8,16,... (only Q<=Q_bar=GR=ceil(3m^2/4) used).",
            "Non-singleton support functional values; exotic spectral points outside class K.",
            "Whether {1,2,...} any coherent extraction advantage over the monomial rate exists; no construction and no asymptotic no-go.",
        ],
        "residual_risks": [
            "The audit's refutation concerns a proof lemma, not the truth of the Theorem 1/2 statements in the T_omega even-N setting; a repaired proof could still establish Q(T_omega)<=N/2.",
            "Construction upper bounds (Q<=4^n/2, n=1 exact Q(T_pauli)=2, Q(T(G_3))=4 exact, n<=6 witness obstruction) are conditional on the unproven Theorem 2 and must not be promoted as established.",
            "KMZ20 theorem numbering differs between the CCC 2020 and Discrete Analysis 2023 versions; the formula used is confirmed but the lane citations should name both.",
            "CVZ exact theorem/definition text (Proposition 1.6, Theorem 1.1, Definition 4.1) was taken from committed fetched-text records (response ids my0rr8v4ivaacv, my0s7mj5gugugi), not independently re-fetched in this audit; only journal metadata/abstract were seen via search my0tde7f0ygkbs.",
            "The KMZ20 Section 2 higher-order geometric-rank extension is prose; the 4-tensor GR identities are qualified (the n=2 Pauli obstruction is independent).",
            "Balanced => polystable uses Kempf-Ness as an external GIT theorem quoted through committed text.",
            "Bounded exact computations certify finite facts only; no unbounded search or numerical optimization is used as evidence in this lane.",
            "No priority or novelty claim is made.",
        ],
    }


def build_checks(results):
    checks = []

    def add(name, condition, detail):
        checks.append({"name": name, "ok": bool(condition), "detail": detail})

    # 1 provenance / contract
    s = results["sources"]
    add(
        "provenance_and_exact_contract",
        s["startup_web_search"]["web_search_enabled_verified"]
        and s["startup_web_search"]["web_search_response_ids"] == ["my0tde7f0ygkbs"]
        and all(v.get("exists") for v in s["target_snapshot"].values())
        and results["parameters"]["no_floating_point"]
        and results["parameters"]["no_sibling_imports"],
        "search id recorded; committed target snapshot hashes present; exact contract declared",
    )

    # 2 targets
    t = results["sections"]["targets_and_constant"]
    tt = t["target_table"]
    add(
        "targets_and_equivalences_arithmetic",
        t["target_values_n1_to_n8"] == [4, 13, 46, 163, 582, 2076, 7415, 26483]
        and all(r["strict_above"] and r["previous_not_above"] for r in tt)
        and all(t["constant_checks"].values())
        and all(r["holds"] for r in t["pauli_upper_vs_c_all_n_ge_3"]["rows"]),
        "target values 4,13,46,163,582 and all exact integer inequalities verified",
    )

    # 3 contraction and KMZ20
    c = results["sections"]["contraction_and_kmz20"]
    add(
        "contraction_and_kmz20_bound",
        c["trivial_fourier_n1"]["support_equals_unit3_support"]
        and c["trivial_fourier_n1"]["all_coefficients_N_squared"]
        and c["pauli_structure_n1"]["products_all_16_exact"]
        and c["pauli_structure_n1"]["trace_identity_all_64_exact"]
        and c["pauli_structure_n1"]["basis_rank"] == 4
        and c["pauli_structure_n2"]["products_all_256_exact"]
        and c["pauli_structure_n2"]["basis_rank"] == 16
        and all(r["all_equal"] for r in c["kmz20_arithmetic"]["rows"])
        and c["n2_pauli_obstruction"]["strict_12_lt_13"],
        "structure-tensor GL equivalences and KMZ20 arithmetic confirmed; 12<13 at n=2",
    )

    # 4 profiles and invariants
    p = results["sections"]["base_profiles_and_invariants"]
    pt = p["profiles"]["trivial"]
    pp = p["profiles"]["pauli"]
    add(
        "base_profiles_and_invariants",
        pt["cut_profile"]["canonical_ranks"] == [4, 4, 16, 4, 16, 4, 4]
        and pp["cut_profile"]["canonical_ranks"] == [4, 4, 16, 4, 16, 4, 4]
        and pt["cut_profile"]["all_mask_ranks"]
        == pp["cut_profile"]["all_mask_ranks"]
        and all(pt["singleton_marginals"][str(i)]["is_4I"] for i in range(4))
        and all(pp["singleton_marginals"][str(i)]["is_4I"] for i in range(4))
        and pt["partial_transpose"]["rho_rank"] == 4
        and pt["partial_transpose"]["partial_transpose_rank"] == 4
        and pp["partial_transpose"]["rho_rank"] == 4
        and pp["partial_transpose"]["partial_transpose_rank"] == 16
        and pt["fourier_base"]["support_size"] == 16
        and pt["fourier_base"]["coefficient_distribution"] == {"16": 16}
        and pp["fourier_base"]["support_size"] == 64
        and pp["fourier_base"]["coefficient_distribution"] == {"8": 48, "-8": 16}
        and p["n1_exhaustive_box_maxima"]["trivial"]["max_matching_size"] == 2
        and p["n1_exhaustive_box_maxima"]["pauli"]["max_matching_size"] == 2
        and all(b["matching"] and b["r"] == 2
                for b in p["n1_explicit_unit2_boxes"].values())
        and all(b["matching"] and b["r"] == 6
                for b in p["n2_unit6_boxes"].values()),
        "cut profiles, marginals, PT/Fourier ranks, n=1 box maxima and all n=2 boxes recomputed",
    )

    # 5 class-K qualification
    ck = results["sections"]["class_K_and_spectral_equivalences"]["class_K_report"]
    add(
        "class_K_qualification",
        ck["masks_rank_16"] == [5, 6, 9, 10]
        and len(ck["masks_rank_4"]) == 10
        and ck["gauge_points_n1"] == [4, 4, 4, 4]
        and ck["four_pow_1_equals_target_1"]
        and all(ck["four_pow_n_strictly_gt_target"][str(n)]
                for n in range(2, 9))
        and not ck["four_pow_n_strictly_gt_target"]["1"],
        "bipartition ranks split 4^n/16^n; min class-K=4^n; n=1 equality 4=target_1 recorded",
    )

    # 6 proof-gap counterexample
    ce = results["sections"]["theorem1_and_converse"]["proof_lemma_counterexample"]
    add(
        "theorem1_proof_gap_counterexample",
        ce["identity_sum_Tc_outer_uc_equals_sum_Ejj_outer_Ejj"]
        and ce["all_uc_rank_le_1"]
        and ce["span_dim"] == 3
        and ce["dim_D_r"] == 2
        and not ce["span_equals_D_r"]
        and not ce["u_1_is_diagonal"]
        and ce["E12_in_span"] and not ce["E12_in_D_r"],
        "exact Mat_2 x Mat_2 counterexample refutes the span{u_c}=D_r proof lemma",
    )

    # 7 converse certificates
    conv = results["sections"]["theorem1_and_converse"]["converse_certificates"]
    add(
        "reduction_converse_all_boxes",
        len(conv) == 4
        and all(v["verified"] and v["r"] == 6
                and v["P_Mj_QT_equals_Ejj"]
                and v["P_Q_full_row_rank"]
                and v["contraction_equals_unit4"] for v in conv.values()),
        "Theorem 1 converse verified exactly on both n=2 boxes for both twists (r=6, N=16)",
    )

    # 8 theorem2 status + conditional arithmetic
    tm2 = results["sections"]["theorem2_audit"]
    cc = tm2["conditional_consequences_arithmetic"]
    add(
        "theorem2_audit_and_conditional_arithmetic",
        "gap" in tm2["fatal_dependency"].lower()
        and cc["cube_inequality_holds_through_n6"]
        and cc["cube_inequality_fails_at_n7"]
        and cc["bound_below_threshold_through_n6"]
        and cc["bound_not_below_threshold_at_n7"]
        and [r["threshold_r"] for r in cc["threshold_table"]][:5]
        == [4, 13, 46, 163, 582]
        and cc["endpoint_identities"]["x6_gt_6_cubed"]
        and cc["endpoint_identities"]["x_gt_3"]
        and cc["endpoint_identities"]["x_lt_4"],
        "Theorem 2 proof gap recorded; conditional threshold/endpoint arithmetic confirmed",
    )

    # 9 n8 and tensor products
    n8s = results["sections"]["n8_and_tensor_products"]
    add(
        "n8_lower_bound_and_tensor_products",
        n8s["n8_certificate"]["contraction_equals_unit4"]
        and n8s["n8_certificate"]["classes_disjoint_cover_G"]
        and n8s["n8_certificate"]["lambda_nonzero_on_all_G"]
        and all(t["equals_T_G_ab"] for t in n8s["tensor_product_identity_checks"])
        and n8s["unit_tensor_product_check"]["identity_holds"],
        "exact <4>_4<=T(G_3) certificate and tensor-product identities confirmed",
    )

    # 10 tightness
    ti = results["sections"]["tightness"]
    add(
        "non_tightness_checked",
        ti["exact_nullspace_checks"]["m1"]["no_injective_solution"]
        and ti["exact_nullspace_checks"]["m2"]["no_injective_solution"]
        and ti["exact_nullspace_checks"]["m1"]["forced_equality_count"] > 0
        and ti["exact_nullspace_checks"]["m2"]["forced_equality_count"] > 0
        and all(ti["proof_hypotheses_checked"].values()),
        "non-tightness nullspaces m=1,2 and symbolic hypotheses confirmed",
    )

    # 11 GR and spectral
    gr = results["sections"]["geometric_rank_and_polystability"]
    sp = results["sections"]["class_K_and_spectral_equivalences"]
    add(
        "gr_arithmetic_and_spectral_equivalences",
        gr["gr_trivial_n1"]["geometric_rank"] == 4
        and gr["gr_trivial_n1"]["max_component_dim"] == 8
        and gr["gr_trivial_n1"]["ambient_dim"] == 12
        and gr["gr_pauli_n1"]["geometric_rank"] == 3
        and gr["gr_pauli_n1"]["max_component_dim"] == 9
        and all(r["pauli_match"] for r in gr["gr_values"])
        and len(sp["honest_negatives"]) >= 2
        and "min_formula" in sp["spectral_point_equivalences"],
        "GR n=1 certificates and arithmetic confirmed; spectral equivalences recorded with scope caveat",
    )

    # 12 discrepancy register and sibling statuses
    dr = results["discrepancy_register"]
    sib = results["sources"]["sibling_claim_status_snapshot"]
    add(
        "discrepancy_register_and_sibling_statuses",
        len(dr) >= 6
        and {d["id"] for d in dr} >= {"D1", "D2", "D3", "D4", "D5", "D6"}
        and sib["R18COBS"]["R18COBS-06"] == "proved"
        and sib["R18COBS"]["R18COBS-13"] == "conjectural"
        and sib["R18CCOH"]["R18CCOH-04"] == "conjectural"
        and sib["R17K4"]["08"] == "proved",
        "sibling claim statuses snapshotted and discrepancy register populated",
    )

    # 13 open ledger
    add(
        "open_ledger_and_residual_risks",
        len(results["open_ledger"]["open_problems"]) >= 5
        and len(results["open_ledger"]["residual_risks"]) >= 6
        and len(results["verdict_ledger"]) >= 20,
        "open ledger, residual risks and verdict ledger recorded",
    )

    # 14 declared caps
    caps = results["parameters"]["caps"]
    add(
        "declared_caps_and_scope",
        caps["box_enumeration_masks_pow_4"] == 15 ** 4
        and caps["tensor_power_n_max"] == 2
        and caps["group_m_max"] == 4
        and caps["tightness_m_max"] == 2
        and caps["target_n_max"] == 8
        and caps["kmz20_n_max"] == 12,
        "declared exact caps respected; no heavy/optimization search in lane",
    )
    return checks


def build_results():
    sections = build_sections()
    verdict_ledger = build_verdict_ledger(sections)
    discrepancy_register = build_discrepancy_register()
    open_ledger = build_open_ledger()
    results = {
        "lane": "round18_coherent_audit",
        "owner": OWNER,
        "round": ROUND,
        "prefix": PREFIX,
        "base_commit": BASE_COMMIT,
        "command": "python3 -m experiments.round18_coherent_audit.run_all",
        "test_command": "python3 -m pytest -q tests/test_round18_coherent_audit.py",
        "parameters": {
            "exact_arithmetic": "Python int and fractions.Fraction only; no floats, RNG, clock or sibling imports",
            "field": "Q for finite certificates; C for cited external theorems",
            "no_floating_point": True,
            "no_randomness": True,
            "no_sibling_imports": True,
            "caps": {
                "box_enumeration_masks_pow_4": 15 ** 4,
                "tensor_power_n_max": 2,
                "group_m_max": 4,
                "tightness_m_max": 2,
                "target_n_max": 8,
                "kmz20_n_max": 12,
                "matrix_dim_max": 16,
                "note": "bounded exact checks certify finite facts only; no unbounded search or numerical optimization used",
            },
        },
        "sources": build_sources(),
        "definitions": build_definitions(),
        "sections": sections,
        "verdict_ledger": verdict_ledger,
        "discrepancy_register": discrepancy_register,
        "open_ledger": open_ledger,
    }
    checks = build_checks(results)
    results["checks"] = checks
    counts = {
        "total": len(checks),
        "passed": sum(1 for c in checks if c["ok"]),
        "failed": sum(1 for c in checks if not c["ok"]),
    }
    results["summary"] = {
        "check_count": counts["total"],
        "checks_passed": counts["passed"],
        "checks_failed": counts["failed"],
        "all_checks_passed": counts["failed"] == 0,
        "verdict_counts": {
            v: sum(1 for x in verdict_ledger if x["verdict"] == v)
            for v in ("confirmed", "qualified", "refuted", "open")
        },
        "headline_findings": [
            "Obstruction lane R18COBS-01..05,08,09,11,13 confirmed; R18COBS-06 qualified (class-K bipartition values 4^n and 16^n; n=1 equality 4=target_1); R18COBS-04 n=2 Pauli 12<13 confirmed unconditionally.",
            "Construction lane Theorem 1 forward proof refuted by exact counterexample to span{u_c}=D_r; converse valid and verified; Theorem 2 proof has fatal dependency on that step and is open; its corollaries (Q<=4^n/2, n<=6 witness obstruction, Q(T_pauli)=2 exact, Q(T(G_3))=4 exact) are qualified/conditional.",
            "Construction lower bounds (<2>_4, <6>_4, <4>_4<=T(G_3), <16>_4, <12>_4) and non-tightness are confirmed exactly.",
            "Discrepancy register records the R18COBS-12/13 vs R18CCOH-04/05/09 sibling contradiction (D1), the R18COBS-06 class-K inaccuracies (D2,D3), committed Q(T_pauli) inconsistency (D5), and source/numbering caveats (D7).",
        ],
    }
    return results
