"""Static provenance, verdict ledgers and narrative sections for
``round18_heterodox3``.

Owned paths: ``experiments/round18_heterodox3/**`` and
``tests/test_round18_heterodox3.py``.  No floating point, randomness, wall
clock, third-party library or sibling-lane import enters this module.
Committed sibling lanes and root documents are hashed as read-only text
artifacts by ``run_all.py`` and are never imported or executed.
"""

from __future__ import annotations

import hashlib

LANE = "round18_heterodox3"
OWNER = "round18-heterodox3"
PREFIX = "R18HET3-"
ROUND = 18
AUDITED_BASE = "c1ff9c7"
AUDITED_HEAD = "c1ff9c7"
COMMAND = "python3 -m experiments.round18_heterodox3.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round18_heterodox3.py"

RESULTS_FILE = "experiments/round18_heterodox3/data/results.json"
MANIFEST_FILE = "experiments/round18_heterodox3/manifest.json"

STARTUP_WEB_SEARCH = {
    "web_search_response_ids": [
        "my0ttk8ynsbqno",
        "my0ttk9ekltjbo",
        "my0ttk9jmcmagx",
    ],
    "fetch_content_response_ids": [
        "my0tuwm6v0km1p",
        "my0ttnzj35v27s",
        "my0ttncltgyt19",
    ],
    "queries": [
        "exact subrank of matrix multiplication Q(M_2) quadratic upper bound "
        "Kopparty Moshkovitz Zuiddam",
        "moment polytope of matrix multiplication is not maximal "
        "2503.22633 Theorem 1.4 p_4",
        "Christandl Vrana Zuiddam universal points asymptotic spectrum of "
        "tensors Proposition 1.6 quantum functionals",
    ],
    "urls_fetched": [
        "https://ar5iv.labs.arxiv.org/html/1709.07851",
        "https://arxiv.org/html/2002.09472v3",
        "https://arxiv.org/html/2503.22633v1",
    ],
}

PRIMARY_SOURCES = [
    {
        "id": "CVZ17",
        "citation": "M. Christandl, P. Vrana, J. Zuiddam, Universal points "
                    "in the asymptotic spectrum of tensors",
        "version": "arXiv:1709.07851v3 (26 May 2018)",
        "journal": "J. Amer. Math. Soc. 36(1) (2023) 31-79",
        "doi": "10.1090/jams/996",
        "url": "https://arxiv.org/abs/1709.07851",
        "fetched_response_id": "my0tuwm6v0km1p",
        "status": "fetched_verified",
        "labels_used": [
            "Section 1.1 (a)-(d) spectral points",
            "Example 1.4 gauge points",
            "Proposition 1.6 Q~=min, R~=max",
            "Section 3 quantum functionals / entanglement polytope identity",
            "Theorem 3.30 and Corollary 3.31 (singleton equality)",
        ],
        "quotes": [
            "Example 1.4 (Gauge points). The maps zeta_(i): T -> R_{>=0}: "
            "f |-> dim V_i are universal spectral points and are named "
            "gauge points.",
            "Proposition 1.6. Q~(a) = min_{xi in Delta} phi(a)(xi) and "
            "R~(a) = max_{xi in Delta} phi(a)(xi).",
            "Then E_theta(t) equals the following optimisation over the "
            "entanglement polytope, E_theta(t) = sup{ sum_i theta(i) "
            "H(lambda^(i)) | (lambda^(1),...,lambda^(k)) in Delta_t }, "
            "which is a convex optimisation problem.",
        ],
    },
    {
        "id": "KMZ20",
        "citation": "S. Kopparty, G. Moshkovitz, J. Zuiddam, Geometric rank "
                    "of tensors and subrank of matrix multiplication",
        "version": "arXiv:2002.09472v3 (26 Apr 2023)",
        "journal": "Discrete Analysis 2023:1",
        "doi": "10.19086/da.73322",
        "extra_version": "CCC 2020, LIPIcs 169, Article 35, DOI "
                         "10.4230/LIPIcs.CCC.2020.35",
        "url": "https://arxiv.org/abs/2002.09472",
        "fetched_response_id": "my0ttnzj35v27s",
        "status": "fetched_verified",
        "labels_used": [
            "Theorem 1: Q(T) <= GR(T) <= SR(T)",
            "Theorem 2: Q_bar(T) <= GR(T)",
            "Theorem 3: Q_bar(<e,h,l>) = GR(<e,h,l>) formula",
            "Introduction: prior CLVW bound Q(<m,m,m>) <= m^2 - m in the "
            "published v3 text (a CCC PDF search snippet showed m^2-m+1; "
            "version difference recorded)",
        ],
        "quotes": [
            "Theorem 1. For any tensor T, Q(T) <= GR(T) <= SR(T).",
            "Theorem 3. For any positive integers e <= h <= l, "
            "Q_bar(<e,h,l>) = GR(<e,h,l>) = eh - floor((e+h-l)^2/4) if "
            "e+h >= l, and eh otherwise.",
            "Our result improves the previously best known upper bound on "
            "the subrank of matrix multiplication of Christandl, Lucia, "
            "Vrana and Werner, which was Q(<m,m,m>) <= m^2 - m.",
        ],
    },
    {
        "id": "VBCLNWZ25",
        "citation": "M. van den Berg, M. Christandl, V. Lysikov, "
                    "H. Nieuwboer, M. Walter, J. Zuiddam, The moment "
                    "polytope of matrix multiplication is not maximal",
        "version": "arXiv:2503.22633v1 (28 Mar 2025)",
        "journal": "preprint, no journal reference shown",
        "doi": "10.48550/arXiv.2503.22633",
        "url": "https://arxiv.org/abs/2503.22633",
        "fetched_response_id": "my0ttncltgyt19",
        "status": "fetched_unrefereed_v1",
        "labels_used": [
            "Theorem 1.4: p_c in Delta(U_c) minus Delta(M_n) for "
            "n^2-n+1 < c <= n^2",
            "Theorem 1.9: asymptotic restriction does not imply moment "
            "polytope inclusion",
            "Proposition 2.7: degeneration implies moment polytope inclusion",
            "Section 1: Delta(U_4) equals the full Kronecker polytope, "
            "stated via tensor scaling and VW17 vertices",
        ],
        "quotes": [
            "Theorem 1.4. For every n in N, Delta(U_{n^2}) is not a subset "
            "of Delta(M_n). More generally, if n^2 - n + 1 < c <= n^2, "
            "then p_c = (u_2 | u_{c-1} | u_c) satisfies p_c in Delta(U_c) "
            "and p_c notin Delta(M_n).",
            "We found computationally that p_4 = (1/2,1/2,0,0 | "
            "1/3,1/3,1/3,0 | 1/4,1/4,1/4,1/4), which is an element of "
            "Delta(C^4 tensor C^4 tensor C^4), is not an element of "
            "Delta(M_2).",
            "We show that asymptotic restriction does not imply moment "
            "polytope inclusion: Theorem 1.9. There exist tensors S, T "
            "such that S lesssim T and Delta(S) is not a subset of Delta(T).",
        ],
    },
    {
        "id": "HEXAGON26",
        "citation": "G. Vengrovski (AI-generated work), A quadratic bound "
                    "for the exact subrank of matrix multiplication",
        "version": "hexagon:2612.04515v1 (20 Dec 2026)",
        "journal": "unrefereed, no human verification reported",
        "doi": "none",
        "url": "https://hexagonmath.org/2612.04515v1",
        "fetched_response_id": "not_fetched",
        "status": "unfetched_provenance_pointer_only",
        "labels_used": [
            "Statement of the quadratic bound only; this lane re-proves the "
            "bound self-containedly and relies on no source archive",
        ],
        "quotes": [],
    },
    {
        "id": "CARRIED_OTHERS",
        "citation": "Kleinberg arXiv:1605.08416v1; Zuiddam VZ26 "
                    "arXiv:2611.34664v1; BCFLN26 arXiv:2604.18283v2; "
                    "Strassen Crelle 1988/1991 via CVZ17",
        "version": "carried from committed text / not re-fetched here",
        "journal": "mixed / preprints",
        "doi": "see sibling lanes",
        "url": "",
        "fetched_response_id": "not_fetched",
        "status": "carried_unverified",
        "labels_used": [
            "monomial lower bound c=9/2^{4/3} (Kleinberg, carried)",
            "interval theorem [Q~(T), R~(T)] (VZ26, carried/unrefereed)",
            "non-laminar upper quantum functionals context (BCFLN26)",
            "Strassen Q~(M_2)=4, R~(M_2)=2^omega via CVZ17",
        ],
        "quotes": [],
    },
]


def _norm(s):
    return " ".join(s.split())


def primary_sources_with_hashes():
    out = []
    for src in PRIMARY_SOURCES:
        item = dict(src)
        item["normalized_quote_sha256"] = [
            hashlib.sha256(_norm(q).encode("utf-8")).hexdigest()
            for q in src["quotes"]
        ]
        out.append(item)
    return out


# ---------------------------------------------------------------------------
# verdict ledger over committed target claims
# ---------------------------------------------------------------------------

VERDICT_LEDGER = [
    {"id": "V01", "target_claim": "R18GEOM-02",
     "lane": "round18_geometry_monotones",
     "verdict": "refuted",
     "summary": "OA_plus/OA_minus slice-algebra entries are artifacts of a "
                "wrong GF(4) multiplication. True OA_plus and OA_minus both "
                "have slicing (0,1|2,3) dim L=16, dim A=16, centre 1, "
                "generation degree 1 (Mat_4), not C^4 vs Mat_4 with degree 3.",
     "evidence": "core.oa_bug_report; geometry core._gf4_mul gives "
                 "_gf4_mul(i,2)=i; true OA profiles [4,16,16,4,16,4,4]."},
    {"id": "V02", "target_claim": "R18GEOM-03",
     "lane": "round18_geometry_monotones",
     "verdict": "refuted",
     "summary": "Five-tensor isospectral blindness is false for the standard "
                "OA tensors: geometry OA_plus literally equals T_trivial, "
                "while true OA_plus/OA_minus have profile "
                "[4,16,16,4,16,4,4], not [4,4,16,4,16,4,4].",
     "evidence": "core.oa_bug_report geometry_OA_plus_equals_T_trivial=True; "
                 "profile mismatch at canonical mask 3."},
    {"id": "V03", "target_claim": "R18GEOM-07",
     "lane": "round18_geometry_monotones",
     "verdict": "confirmed_with_qualification",
     "summary": "GL non-invariance of dim A and PT rank and the conditional "
                "type no-go logic are unaffected; OA rows in the action "
                "table are computed on buggy tensors and are not evidence.",
     "evidence": "core.operator_algebra_report type_nogo_witness: "
                 "dim A(U2.<4>_4)=16, dim A(T_pauli)=16, dim A(<4>_4)=4."},
    {"id": "V04", "target_claim": "R18GEOM-08",
     "lane": "round18_geometry_monotones",
     "verdict": "confirmed",
     "summary": "Conditional type-functional no-go is valid: spectral points "
                "are GL-invariant; U2.<4>_4 has Mat_4 type like T_pauli and "
                "both <4>_4 and T_trivial have C^4 type, forcing value 4.",
     "evidence": "core.operator_algebra_report; GL-invariance argument from "
                 "mutual restriction."},
    {"id": "V05", "target_claim": "R18GEOM-10",
     "lane": "round18_geometry_monotones",
     "verdict": "refuted",
     "summary": "N3 (five isospectral tensors) and OA-pair separation via "
                "the slice algebra depend on the GF(4) bug; N1/N2/N4 survive "
                "as no-go statements.",
     "evidence": "core.oa_bug_report refutes the OA profile and slice "
                 "algebra premises."},
    {"id": "V06", "target_claim": "R18GEOM-11",
     "lane": "round18_geometry_monotones",
     "verdict": "confirmed_with_qualification",
     "summary": "Open questions remain open; the premise 'five isospectral "
                "tensors' must be corrected to two matched pairs "
                "(T_trivial/T_pauli and OA_plus/OA_minus separately).",
     "evidence": "core.oa_bug_report; true OA profiles match each other."},
    {"id": "V07", "target_claim": "R18CALG-03",
     "lane": "round18_coherent_algebra",
     "verdict": "confirmed_with_qualification",
     "summary": "Quadratic exact-subrank bound proof audited line by line: "
                "sound modulo the standard Zariski-density generic-basis "
                "lemma over F(T); unrefereed source caveat retained. The "
                "bound is not cyclic-symmetric in rectangular format and can "
                "be sharpened by taking the minimum over cyclic rotations.",
     "evidence": "core.quadratic_bound_report refinement/matching checks; "
                 "cyclic_asymmetry (2,100,2): fixed 101 vs cyclic 100/17."},
    {"id": "V08", "target_claim": "R18CALG-04",
     "lane": "round18_coherent_algebra",
     "verdict": "confirmed",
     "summary": "Exact Q(M_2)=2, Q(M_3)=6, Q(M_4)=9 certified: matching "
                "witnesses have pairwise distinct matrix units in every leg "
                "and zero extra support terms inside the selected subsets.",
     "evidence": "core.quadratic_bound_report matchings all valid; "
                 "mm_table exact for r=2,3,4."},
    {"id": "V09", "target_claim": "R18CALG-05",
     "lane": "round18_coherent_algebra",
     "verdict": "confirmed",
     "summary": "Contraction inequality and Pauli algebra isomorphism "
                "S_pauli -> M_2 are exact over Q/C (char != 2); all 16 "
                "products and 64 trace identities verified.",
     "evidence": "core.q2_route_report pauli_products_all_16, "
                 "trace_identity_all_64, contraction identities."},
    {"id": "V10", "target_claim": "R18CALG-06",
     "lane": "round18_coherent_algebra",
     "verdict": "confirmed",
     "summary": "Pauli target obstructions n=1..5 are exact: upper bounds "
                "2,9,35,135,527 are strictly below targets 4,13,46,163,582; "
                "at n=6 the upper 2079 exceeds target 2076 by 3.",
     "evidence": "core.quadratic_bound_report target_obstructions."},
    {"id": "V11", "target_claim": "R18CALG-07",
     "lane": "round18_coherent_algebra",
     "verdict": "confirmed",
     "summary": "Q(T_pauli)=2 follows by contraction plus Q(M_2)=2 and the "
                "box lower bound; trivial D-1 upper bound is valid.",
     "evidence": "core.q2_route_report boxes, rank squeeze, contraction; "
                 "Q(M_2)=2 from quadratic_bound_report."},
    {"id": "V12", "target_claim": "R18CALG-12",
     "lane": "round18_coherent_algebra",
     "verdict": "confirmed_with_qualification",
     "summary": "Comparison with GR/CLVW bounds correct in substance; the "
                "fetched published KMZ v3 text states CLVW bound m^2-m "
                "(CCC PDF snippet showed m^2-m+1), a version difference; "
                "quadratic bound remains stronger for even m>=4.",
     "evidence": "primary_sources KMZ20 quote; core.quadratic_bound_report."},
    {"id": "V13", "target_claim": "R18CABA-07",
     "lane": "round18_ca_bridge_audit",
     "verdict": "confirmed",
     "summary": "Sparse-read-offset counterexamples to X_A=2R(R+1) and "
                "V*X_A>=2N rho(rho+1) recomputed exactly: N=8 examples give "
                "X_A=2 vs 4 (V*X_A=16<32) and 20 vs 24 (160<192).",
     "evidence": "core.ca_bridge_counterexample_report."},
    {"id": "V14", "target_claim": "R18CABA-10",
     "lane": "round18_ca_bridge_audit",
     "verdict": "confirmed",
     "summary": "Reversible-linear no-separation claim refuted: invertible "
                "circulant GF(2) maps are reversible linear CA; Rule-150 "
                "masks are invertible, non-permutation, with D_1 1 vs 3 at "
                "N=8 and 1 vs 2 at N=5.",
     "evidence": "core.ca_bridge_counterexample_report reversible_linear."},
    {"id": "V15", "target_claim": "R18COHAUD-07",
     "lane": "round18_coherent_audit",
     "verdict": "confirmed",
     "summary": "Theorem 1 forward proof lemma span{u_c}=D_r is refuted by "
                "an exact Mat_2 tensor counterexample: sum equals "
                "E11xE11+E22xE22 while dim span{u_c}=3>2 and u_1 is not "
                "diagonal.",
     "evidence": "core.q2_route_report theorem1_forward_lemma_counterexample."},
    {"id": "V16", "target_claim": "R18COHAUD-08",
     "lane": "round18_coherent_audit",
     "verdict": "confirmed",
     "summary": "Proposed Theorem 2 Q(T_omega)<=N/2 is OPEN: both cases "
                "depend on the refuted forward lemma; additionally the new "
                "quadratic bound leaves Q(T_pauli^{x2})<=9>8=N/2, so the "
                "open theorem is endangered at N=16.",
     "evidence": "core.q2_route_report theorem2_tension_n2; "
                 "quadratic_bound_report targets n=2."},
    {"id": "V17", "target_claim": "R18COHAUD-09",
     "lane": "round18_coherent_audit",
     "verdict": "confirmed_with_qualification",
     "summary": "Conditional arithmetic correct; after coherent_algebra the "
                "unconditional Pauli n=2 bracket is [6,9] (was [6,12]) and "
                "targets n<=5 are unconditionally excluded; residual "
                "unconditional status updated.",
     "evidence": "core.quadratic_bound_report; core.q2_route_report."},
    {"id": "V18", "target_claim": "R18HET2-07",
     "lane": "round18_heterodox2",
     "verdict": "confirmed_with_reframing",
     "summary": "Unit decimation/support-ball theorem exact for all 38 "
                "declared n; the 'layout-invariant minimum' must be read as "
                "cyclic-generator minimum (not arbitrary cell layouts), and "
                "it is a static support-radius invariant, not an operational "
                "causal cost.",
     "evidence": "core.ca_layout_report; core.ca_cost_tie_report."},
    {"id": "V19", "target_claim": "R18HET2-08",
     "lane": "round18_heterodox2",
     "verdict": "confirmed",
     "summary": "All-n Rule-150 inverse/residue support/rho formulas "
                "recomputed for the 38 declared n in [4,60], 3 not dividing "
                "n, with zero failures.",
     "evidence": "core.ca_inverse_report."},
    {"id": "V20", "target_claim": "R18HET2-09",
     "lane": "round18_heterodox2",
     "verdict": "confirmed",
     "summary": "Unweighted cost ties persist: V_min=n, unconstrained depth "
                "1 and depth-1 peak memory 0 for both tensors; only "
                "range-weighted coordinates separate.",
     "evidence": "core.ca_cost_tie_report."},
    {"id": "V21", "target_claim": "R18HET2-11",
     "lane": "round18_heterodox2",
     "verdict": "confirmed_with_reframing",
     "summary": "Coherent target equivalence is Fekete/definitional; updated "
                "with new finite content Q(M_2)=2, Q(M_3)=6, Q(M_4)=9 and "
                "Pauli obstructions through n=5; Q~ itself remains open.",
     "evidence": "core.coherent_targets_report; core.quadratic_bound_report."},
    {"id": "V22", "target_claim": "R18GAUGE-02",
     "lane": "round18_gauge_reformulation",
     "verdict": "confirmed_with_reframing",
     "summary": "Gauge/orbit-supremum determination is definitional plus the "
                "CVZ identity E_theta(t)=sup_{Delta_t} sum theta H(lambda); "
                "CVZ itself states this entanglement-polytope optimisation.",
     "evidence": "primary_source CVZ17 quote; core.flat_cvz_pair_report."},
    {"id": "V23", "target_claim": "R18GAUGE-05",
     "lane": "round18_gauge_reformulation",
     "verdict": "confirmed_with_qualification",
     "summary": "Output-gap theorem conditional on the unrefereed v1 "
                "preprint arXiv:2503.22633 Theorem 1.4; p4 belongs to "
                "Delta(U_4)=full conditional on the same source; p4 exact "
                "certificate verified in-lane.",
     "evidence": "core.p4_certificate_report; primary_sources VBCLNWZ25."},
    {"id": "V24", "target_claim": "R18GAUGE-06",
     "lane": "round18_gauge_reformulation",
     "verdict": "confirmed",
     "summary": "Exact p4 six-term rational squared-weight certificate: "
                "weights sum 1, rest-fibres unique and diagonal marginals "
                "match ((1/2,1/2,0,0),(1/3,1/3,1/3,0),(1/4,1/4,1/4,1/4)).",
     "evidence": "core.p4_certificate_report."},
    {"id": "V25", "target_claim": "R18GAUGE-11",
     "lane": "round18_gauge_reformulation",
     "verdict": "confirmed",
     "summary": "OA_plus/OA_minus profile [4,16,16,4,16,4,4] is correct "
                "and directly contradicts R18GEOM-03; T_trivial/T_pauli "
                "profile [4,4,16,4,16,4,4] confirmed.",
     "evidence": "core.oa_bug_report profiles."},
    {"id": "V26", "target_claim": "R18SPF-02",
     "lane": "round18_spectral_frontier",
     "verdict": "confirmed",
     "summary": "Catalogue profiles/class-K data are consistent with the "
                "correct OA tensors; the OA profile is [4,16,16,4,16,4,4] "
                "with uniform rank product 2^20.",
     "evidence": "core.oa_bug_report; gauge cross-check."},
    {"id": "V27", "target_claim": "R18SPF-07",
     "lane": "round18_spectral_frontier",
     "verdict": "confirmed_with_qualification",
     "summary": "M_2 rectangular factorization and Q~/R~ nonmultiplicativity "
                "certified exactly; notes typo dims (1,1,2) must read "
                "(1,2,2) as in claims.tsv; correct grouped dims (4,4,4).",
     "evidence": "core.m2_factorization_report."},
    {"id": "V28", "target_claim": "R18SPF-08",
     "lane": "round18_spectral_frontier",
     "verdict": "confirmed",
     "summary": "Slice-space commutator span and slice algebra values "
                "reproduced exactly with leg-0 slicing; invertible filter "
                "I x [[1,1],[1,2]] x I changes <2>_3 from (comm,alg)=(0,2) "
                "to (1,4), so neither is a monotone or spectral point.",
     "evidence": "core.operator_algebra_report."},
    {"id": "V29", "target_claim": "R18SPF-09",
     "lane": "round18_spectral_frontier",
     "verdict": "confirmed",
     "summary": "111-algebra dimensions reproduced: Delta_4 4, M_2 1, "
                "<2>_3 2, W_3 2, U_3 1; dimension separates Delta_4 from "
                "M_2 but fails monotonicity (<2>_3 <= M_2 yet 2>1).",
     "evidence": "core.operator_algebra_report."},
    {"id": "V30", "target_claim": "R18SPF-13",
     "lane": "round18_spectral_frontier",
     "verdict": "confirmed_with_qualification",
     "summary": "Interval separation criterion is valid only conditional on "
                "the unrefetched/unrefereed VZ26 interval theorem; the "
                "omega>2 equivalence is inherited from Round-17.",
     "evidence": "primary_sources CARRIED_OTHERS; directed ledger notes."},
    {"id": "V31", "target_claim": "R18CCOH-03",
     "lane": "round18_coherent_construction",
     "verdict": "confirmed",
     "summary": "Post-audit status retained: Theorem 1 converse proved and "
                "certified exactly; forward statement open after the "
                "refuted span lemma; n=2 boxes verified for both twists.",
     "evidence": "core.q2_route_report box_n2, theorem1 counterexample."},
    {"id": "V32", "target_claim": "R18CCOH-04",
     "lane": "round18_coherent_construction",
     "verdict": "confirmed",
     "summary": "Post-audit open status of Theorem 2 is correct; update: the "
                "quadratic bound gives Q(T_pauli^{x2})<=9, so attaining 9 "
                "would refute Theorem 2 at N=16; lower remains 6.",
     "evidence": "core.q2_route_report theorem2_tension_n2."},
    {"id": "V33", "target_claim": "R18HET2-12",
     "lane": "round18_heterodox2",
     "verdict": "confirmed_with_reframing",
     "summary": "Cross-lane reconciliation mostly stands but must add the "
                "GF(4)/OA bug refutations, the exact Q(M_3)=6/Q(M_4)=9 "
                "values, and the surviving stale root R17K4-08 open entry.",
     "evidence": "discrepancy_register D1-D4; verdict counts."},
]

DISCREPANCY_REGISTER = [
    {"id": "D1", "severity": "major", "lane": "round18_geometry_monotones",
     "summary": "core._gf4_mul is not field multiplication (e.g. 1*1=3, "
                "2*2=2, and i*2=i for all i), so tensor_OA(False) is exactly "
                "T_trivial (16 terms (i,j,i^j,i^j)). True OA_plus/OA_minus "
                "have profile [4,16,16,4,16,4,4]; slice algebra of both is "
                "Mat_4 (dim 16, centre 1, generation degree 1); PT rank of "
                "both is 16. This refutes R18GEOM-02, R18GEOM-03, R18GEOM-10 "
                "and infects the OA entries of the slice/GL/separation "
                "tables (R18GEOM-07, R18GEOM-11, R18GEOM-12).",
     "evidence": "core.oa_bug_report; contradiction with root claims "
                 "R18MM-13, R18GAUGE-11, R18SPF-02/03."},
    {"id": "D2", "severity": "moderate",
     "lane": "round18_coherent_algebra / KMZ20",
     "summary": "Prior CLVW bound is recorded as Q(M_m)<=m^2-m in the "
                "fetched published KMZ ar5iv v3 text, while a CCC 2020 PDF "
                "search snippet shows m^2-m+1; version difference, not a "
                "material error. Quadratic bound is strictly stronger for "
                "even m>=4 either way.",
     "evidence": "primary_sources KMZ20 quote; search snippet my0ttk8ynsbqno."},
    {"id": "D3", "severity": "minor", "lane": "round18_spectral_frontier",
     "summary": "R18SPF-07 notes say factor dims (1,1,2) for the third "
                "rectangular factor; the correct dims are (1,2,2) (as in "
                "claims.tsv). Grouped dims are (4,4,4) and the "
                "factorization holds after party-2 transpose.",
     "evidence": "core.m2_factorization_report."},
    {"id": "D4", "severity": "moderate", "lane": "root claims.tsv",
     "summary": "Root claims.tsv still contains R17K4-08 recording "
                "Q(T_pauli) in [2,3] and R18COBS-12/13 open, while "
                "R18Q2P-07, R18Q2A, R18GEOM compression and R18CALG-07 give "
                "Q(T_pauli)=2. Later claims supersede; root table stale.",
     "evidence": "root claims.tsv lines for R17K4-08, R18Q2P-07; verdict "
                 "V07/V11."},
    {"id": "D5", "severity": "moderate", "lane": "round18_geometry_monotones",
     "summary": "Claimed 'new exact PT rank 10 for OA_minus' is a bug "
                "artifact: true OA_minus PT rank is 16 (same as OA_plus and "
                "T_pauli); the buggy geometry OA_minus gives 10.",
     "evidence": "core.oa_bug_report pt_rank_leg0."},
    {"id": "D6", "severity": "moderate", "lane": "round18_geometry_monotones",
     "summary": "Separation table claims OA_plus vs OA_minus separated by "
                "slice algebra and gives stabilizer dimensions 9/6; both "
                "claims rest on buggy OA tensors. True OA_plus and OA_minus "
                "both have Mat_4 type, so slice algebra does not separate "
                "them.",
     "evidence": "core.oa_bug_report slice_algebra_invariants."},
    {"id": "D7", "severity": "moderate", "lane": "coherent_algebra / open "
                                            "Theorem 2",
     "summary": "Proposed Theorem 2 (Q(T_omega)<=N/2) is not only unproved "
                "after the refuted forward lemma: at G=F_2^4 the quadratic "
                "bound gives Q(T_pauli^{x2})<=9 > 8=N/2. Finding a <9>_4 "
                "restriction would refute the theorem; the current lower is "
                "6, so the theorem is endangered and falsifiable at n=2.",
     "evidence": "core.quadratic_bound_report target_obstructions n=2; "
                 "core.q2_route_report."},
    {"id": "D8", "severity": "minor", "lane": "round18_ca_spacetime",
     "summary": "Identity edge case Omega=0<n and n=4 self-inverse "
                "degeneracy confirmed from prior audit; our CA report shows "
                "P4=Q4 and P_neq_Q iff n>=5; named cost ties preserved.",
     "evidence": "core.ca_inverse_report rows; core.ca_cost_tie_report."},
    {"id": "D9", "severity": "minor", "lane": "round18_coherent_audit",
     "summary": "Coherent_audit still lists Q(T_pauli) in {2,3} open and n=2 "
                "Pauli bracket [6,12]; superseded by coherent_algebra "
                "Q(T_pauli)=2 and [6,9]. Conditional Theorem 2 statements "
                "remain conditional.",
     "evidence": "root claims R18COHAUD-09/14; core.quadratic_bound_report."},
]

HIDDEN_ASSUMPTIONS = [
    {"id": "H1", "assumption": "Boundary bipartite spectra B(T) are treated "
     "as complete information, but B is only LU-invariant; matched B does "
     "not force matched tensor or matched process."},
    {"id": "H2", "assumption": "CA causal costs (rho, depth-under-cap, V, "
     "Omega, W_R, X_A, D_1) are measured in a declared ring generator and "
     "range weighting. Unit decimation changes constants, ties and even "
     "ordering; only layout-minimised quantities are invariant."},
    {"id": "H3", "assumption": "Exact field/group arithmetic must be "
     "checked by axioms, not by naming. The geometry_monotones GF(4) bug "
     "silently replaced OA_plus by T_trivial in an entire no-go claim."},
    {"id": "H4", "assumption": "Load-bearing external premisses include "
     "unrefereed or unfetched preprints (arXiv:2503.22633v1, VZ26, "
     "BCFLN26, Hexagon 2612.04515v1); conditional status must propagate to "
     "any promoted claim."},
    {"id": "H5", "assumption": "The quadratic subrank bound relies on a "
     "standard but unformalised Zariski-density generic-basis lemma; it is "
     "not cyclic-symmetric in rectangular format and is not tight for "
     "general r."},
    {"id": "H6", "assumption": "Q~(T)>c iff target_n attained is Fekete "
     "definition plus integrality given the external monomial lower bound; "
     "Q~ is not multiplicative, so it is not a spectral point."},
    {"id": "H7", "assumption": "Slice-algebra/commutator/111/PT invariants "
     "are representative-dependent or non-monotone; the type-functional "
     "argument is a conditional no-go and constructs no spectral point."},
    {"id": "H8", "assumption": "Pauli contraction needs characteristic not "
     "2 (the four Pauli matrices have rank 4 there); finite boxes certify "
     "only finite restrictions."},
    {"id": "H9", "assumption": "Open problems (omega>2, Q~ in [c,4], exact "
     "Q(M_m) m>=5, R~(U_3)>3, Theorem 2) remain open; no finite scan or "
     "numerical search is an impossibility proof."},
    {"id": "H10", "assumption": "Any downstream prose citing the "
     "'five isospectral tensors' from geometry_monotones must be corrected "
     "before promotion, since the OA profile is wrong."},
]

CONFLATION_REGISTER = [
    {"id": "C1", "conflation": "ORBIT INEQUIVALENCE vs MONOTONE VALUE GAP",
     "detail": "PT rank / slice algebra separation is not a restriction-"
               "monotone or spectral-point gap."},
    {"id": "C2", "conflation": "PRESENTATION RADIUS vs CAUSAL COMPLEXITY",
     "detail": "rho in a fixed generator is a static boundary support "
               "coordinate; layout-minimised support radius is a graph "
               "bandwidth invariant, not an operational depth/memory cost."},
    {"id": "C3", "conflation": "BOUNDARY SPECTRA vs PROCESS",
     "detail": "B(T_P)=B(T_Q) is a duality identity for a linear map and its "
               "inverse; it does not identify CA processes or costs."},
    {"id": "C4", "conflation": "DEFINITIONAL ORBIT SUPREMUM vs THEOREM",
     "detail": "E_theta(t)=sup over GL of entropy equals the CVZ momentum-"
               "polytope optimisation by definition/identity."},
    {"id": "C5", "conflation": "UNREFEREED PREPRINT vs ESTABLISHED THEOREM",
     "detail": "p4 notin Delta(M_2) and interval attainment rely on "
               "unrefereed/unfetched preprints."},
    {"id": "C6", "conflation": "MONOMIAL/BOX vs COHERENT SUBRANK",
     "detail": "Q_M is basis-dependent and not restriction-monotone; the "
               "exact rate c belongs to monomial/tri-coloured combinatorics."},
    {"id": "C7", "conflation": "EXACT vs BORDER SUBRANK/RANK",
     "detail": "KMZ gives Q_bar=GR=ceil(3m^2/4), only an upper bound on Q; "
               "new exact values Q(M_2)=2, Q(M_3)=6, Q(M_4)=9 refine Q."},
    {"id": "C8", "conflation": "SELF-DECLARED SOLVER CORRECTNESS vs EXACT "
                              "CERTIFICATE",
     "detail": "The geometry_monotones OA bug shows a wrong arithmetic "
               "helper can manufacture a convincing exact-looking no-go."},
]

DEFINITIONAL_AUDIT = [
    {"item": "Q~(T)>c iff some n has Q(T^{x n})>=target_n",
     "verdict": "definitional/Fekete given Q~(T)>=c",
     "reason": "Q~=lim Q(T^{x n})^{1/n}=sup due to supermultiplicativity; "
               "target_n is the least integer above c^n. It adds no "
               "spectral-point construction; lower bound c is external "
               "(Kleinberg, carried)."},
    {"item": "E_theta (and orbit-supremum F_psi) determined by M(T)/Delta_T",
     "verdict": "definitional/CVZ identity",
     "reason": "CVZ defines E_theta(t)=sup_{g in GL} sum theta H(Tr_i g.t) "
               "and states it equals the optimisation over Delta_t; "
               "orbit-supremum is the same definition."},
    {"item": "Class-K blindness on all-cuts-flat balanced tensors",
     "verdict": "structural/definitional",
     "reason": "identity filter attains maximal entropy log D and entropy "
               "<= log D on rank-D marginals; every lower/upper singleton "
               "functional is log D."},
    {"item": "Q~=c iff a universal spectral point attains c",
     "verdict": "conditional logical equivalence",
     "reason": "uses CVZ Prop 1.6 (Q~=min_phi) and compactness/attainment "
               "plus known lower bound Q~>=c; constructs no point."},
    {"item": "M/Delta strict hierarchy B < CVZ vector < M/Delta",
     "verdict": "conceptual only conditional",
     "reason": "first separation is classical GHZ/W; second separation "
               "p4 notin Delta(M_2) is an unrefereed external theorem "
               "(2503.22633v1 Thm 1.4). The CVZ-vector blindness on "
               "flat pairs is definitional."},
    {"item": "Operator-algebra invariants (dim A, commutator, 111, PT, "
             "minrank)",
     "verdict": "descriptive/no-go, not spectral content",
     "reason": "exact diagnostic separations, but non-GL-invariant and/or "
               "non-monotone; type-functional spectral points forced to "
               "value 4 on the catalogue; 4-party exact ranks both 16."},
    {"item": "Quadratic bound Q(M_m) and exact Q(M_2/3/4)",
     "verdict": "substantive finite mathematics",
     "reason": "self-contained elementary proof plus exact matching "
               "certificates creates new exact small values and improved "
               "Pauli obstructions n<=5; not definitional."},
]

CAMPAIGN_ASSESSMENT = [
    {"focus": "(a) Q(T_pauli)=2 and Q(M_2)=2 robustness",
     "verdict": "robust; contraction/two-cover route has minimal gaps",
     "detail": "Five routes converge. Q(M_2)=2 two-cover proof is purely "
               "linear algebra over any field. Q(T_pauli)=2 via contraction "
               "to M_2 plus exact Pauli algebra/box has no diagonal-"
               "compression case split and is the minimal-gap route. The "
               "quadratic-bound route is independent and sound modulo the "
               "standard Zariski generic-basis lemma."},
    {"focus": "(b) CA spacetime separations meaningful or artifacts",
     "verdict": "presentation/coordinate and static-support statements, "
                "not intrinsic causal complexity",
     "detail": "Boundary spectra matched; standard radius 1 vs "
               "floor((n-1)/2) is generator-dependent (n=5 conjugacy, n=11 "
               "flip, N=2^m shared-coordinate gap 0/1). Separate "
               "layout-minimised support radius 1 vs floor((n-1)/3) grows "
               "with slope 1/3, but is a static graph-range invariant with "
               "no operational bridge; V_min/depth/memory tie."},
    {"focus": "(c) Q~/moment polytope/operator algebra content",
     "verdict": "mixed: finite subrank results substantive; asymptotic/"
               "gauge/type claims definitional or conditional",
     "detail": "Exact Q(M_2/3/4) and Pauli obstructions n<=5 are genuine; "
               "Q~ target equivalence and E_theta/M determination are "
               "definitional; M/Delta strictness conditional on unrefereed "
               "Theorem 1.4; operator invariants diagnostic/no-go only."},
    {"focus": "(d) hidden errors in promoted claims",
     "verdict": "one major error cluster found and refuted",
     "detail": "GF(4) multiplication bug in geometry_monotones makes "
               "OA_plus equal T_trivial and refutes R18GEOM-02/03/10; true "
               "OA profile [4,16,16,4,16,4,4] agrees with other lanes. "
               "Theorem 2 is open and endangered at N=16 by quadratic bound "
               "9>8. Root claims retain stale open Q(T_pauli) entry."},
]

REDIRECTED_QUESTIONS = [
    {"id": "Q1", "priority": "highest",
     "question": "Decide Q(T_pauli^{x2}) and Q(T_trivial^{x2}) around 8/9. "
                 "The quadratic bound gives Q(T_pauli^{x2})<=9, N/2=8 for "
                 "G=F_2^4; constructing <9>_4 would REFUTE the open "
                 "Q(T_omega)<=N/2, while a proof of Q<=8 repairs the "
                 "boundary. Lower is 6.",
     "why": "Sharp falsifiable test of the central open duplicate-output "
            "theorem using the newest exact upper bound."},
    {"id": "Q2", "priority": "high",
     "question": "Re-audit all OA-dependent geometry_monotones claims with "
                 "correct GF(4) tensors: compute stabilizer dimensions, "
                 "invariants and whether any GL-invariant monotone separates "
                 "true OA_plus/OA_minus (both Mat_4, profile identical, PT "
                 "rank 16).",
     "why": "One arithmetic helper bug invalidated several promoted claims; "
            "corrected catalogue is needed before any OA separation claim."},
    {"id": "Q3", "priority": "high",
     "question": "Self-contained proof or refutation of p4 notin Delta(M_2) "
                 "and Delta(U_4)=full without relying on unrefereed "
                 "arXiv:2503.22633v1; ideally an exact rational separating "
                 "functional/minrank certificate.",
     "why": "The entire M/Delta strict hierarchy and its omega>2 connection "
            "currently depend on an unrefereed external theorem."},
    {"id": "Q4", "priority": "high",
     "question": "Define a fully layout-invariant operational causal cost "
                 "(minimum depth over all local bases/presentations, or "
                 "bandwidth of the dependency hypergraph) and prove or "
                 "refute an extensive separation for P_n vs Q_n; determine "
                 "whether support-radius lower bound floor((n-1)/3) is "
                 "attained as graph bandwidth.",
     "why": "Needed to convert the CA presentation benchmark into an "
            "intrinsic causal-complexity theorem."},
    {"id": "Q5", "priority": "high",
     "question": "Find exact Q(M_5) between 12 and 15, and general optimal "
                 "exact subrank Q(M_m); test whether the quadratic bound "
                 "r(r+1)/2 (strict even) is tight beyond r=2,3,4.",
     "why": "New exact finite values and a check on the quadratic bound; "
            "currently gap between matching 3(r-1) and upper r(r+1)/2."},
    {"id": "Q6", "priority": "high",
     "question": "Formalize (or formally audit) the minimal-gap route: "
                 "two-cover proof of Q(M_2)=2, contraction/Pauli algebra "
                 "equivalence, and Q(T_pauli)=2; and eliminate/formalize the "
                 "Zariski generic-basis lemma in the quadratic bound.",
     "why": "Turns the robust numerical consensus into proof-assistant-grade "
            "certificates."},
    {"id": "Q7", "priority": "medium",
     "question": "Characteristic-2 and general-cocycle compression "
                 "obstructions: Q(T_pauli)=2 proof fails in char 2 (Pauli "
                 "matrices dependent); extend Q(M_2)=2 two-cover argument "
                 "or find a char-2 counterexample; test general 2-cocycles.",
     "why": "Field-robustness and scope of the commutativity obstruction."},
    {"id": "Q8", "priority": "medium",
     "question": "Decide Q~(T_trivial) vs Q~(T_pauli) in [c,4]; Pauli "
                 "obstruction now starts at n=6 with window [2076,2079]; "
                 "trivial targets open at n=2..5; seek coherent "
                 "non-monomial restrictions or sharper upper bounds.",
     "why": "Only remaining route to a coherent-vs-monomial separation; "
            "currently no construction and no asymptotic no-go."},
    {"id": "Q9", "priority": "medium",
     "question": "Does any GL-invariant orbit-closure refinement of slice "
                 "algebra/111/minrank yield a normalized restriction-monotone "
                 "or spectral point? Or prove a no-go for the whole class.",
     "why": "Resolves whether operator-algebra geometry can ever contribute "
            "to the asymptotic spectrum rather than diagnostics."},
    {"id": "Q10", "priority": "medium",
     "question": "Bridge or refute the static-to-causal bridge outside the "
                 "additive/cut-determined class (nonlinear or partitioned CA "
                 "with matched boundary spectra and genuinely different "
                 "operational cost under a layout-invariant metric).",
     "why": "Campaign 4 needs a model where matched B does not already force "
            "equal costs and where cost is not a coordinate artifact."},
]

RESIDUAL_RISKS = [
    "Quadratic bound proof is audited in text, not formalized; generic "
    "basis lemma uses Zariski density over F(T); source note is unrefereed "
    "AI-generated (hexagon 2612.04515v1, unfetched).",
    "2503.22633v1 is an unrefereed 2025 preprint; p4 notin Delta(M_2) and "
    "Delta(U_4)=full are conditional on it (v1 fetched).",
    "VZ26, BCFLN26 and Kleinberg are carried from committed text, not "
    "fetched here; interval separation criterion inherits this risk.",
    "CA analysis covers one-dimensional additive ring CA under cyclic "
    "generator relabeling and support radius; arbitrary graph layouts, "
    "nonlinear layers and operational depth/memory separations are not "
    "covered.",
    "Layout-minimised radius floor((n-1)/3) is a static support bound; no "
    "proof it equals graph bandwidth or any physical interaction range.",
    "The geometry_monotones OA bug is refuted for the standard OA tensors; "
    "any other lane using its buggy tensors or downstream prose must be "
    "reconciled by the coordinator.",
    "No proof-assistant check of Q(T_pauli)=2, Q(M_2)=2, Q(M_3)=6, "
    "Q(M_4)=9 or the quadratic bound; finite caps certify finite facts.",
    "Open problems remain open: omega>2, Q~ in [c,4], exact Q(M_m) m>=5, "
    "R~(U_3)>3, proposed Theorem 2 truth, exotic spectral points, layout-"
    "invariant causal cost.",
    "No priority or novelty over CVZ, KMZ, Strassen, Landsberg, "
    "VBCLNWZ25 or committed sibling lanes is claimed.",
    "All verdicts are judgments on committed text/JSON/TSV at base c1ff9c7; "
    "later coordinator edits are outside this lane's scope.",
]

NARRATIVE_SECTIONS = [
    "Section 0: short verdict and top findings (GF(4) OA refutation; "
    "minimal-gap Q(T_pauli)=2 route; CA layout/decimation strongest honest "
    "statement; definitional vs substantive assessment; Theorem 2 tension).",
    "Section 1: scope, exact arithmetic, startup provenance ids and fetched "
    "primary source quotes.",
    "Section 2: robustness audit of Q(T_pauli)=2 and Q(M_2)=2 proof routes "
    "and minimal-gap ranking.",
    "Section 3: quadratic exact-subrank bound and Q(M_r) audit.",
    "Section 4: geometry_monotones GF(4) bug refutation and corrected OA "
    "catalogue.",
    "Section 5: CA spacetime layout, unit decimation, conjugacy and honest "
    "scope.",
    "Section 6: Q~, moment polytope and operator-algebra substantive vs "
    "definitional ledger.",
    "Section 7: verdict ledger, discrepancy register, hidden assumptions, "
    "redirected questions and residual risks.",
    "Section 8: deterministic reproduction and owned files.",
]
