"""Static audit ledger and source record for the Round-17 Wave-9 audit lane.

All entries are manual audit judgments backed by the exact recomputations in
:mod:`core` and by primary-source fetches recorded below.  No target claim is
refuted; scope/wording/evidence defects are recorded as qualifications.
"""

from __future__ import annotations

LANE = "round17_wave9_audit"
OWNER = "round17-wave9-audit"
PREFIX = "R17W9AUD-"
ROUND = 17
AUDITED_HEAD = "cc7c8c0"
COMMAND = "python3 -m experiments.round17_wave9_audit.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round17_wave9_audit.py"

TARGET_LANES = [
    "round17_tcsf",
    "round17_tcsf_audit",
    "round17_coherent",
    "round17_pauli",
    "round17_balcon",
]

# Committed claim counts (from claims.tsv and manifest.json at cc7c8c0).
# NOTE: the dispatch brief quoted 14/13/20 for the first, second and fourth
# lanes; the committed files have 13/12/19 (total 72, not 75).  Recorded as
# discrepancy D1.
TARGET_EXPECT = {
    "round17_tcsf": {"claims": 13, "checks": 14, "prefix": "R17TCSF-"},
    "round17_tcsf_audit": {"claims": 12, "checks": 7, "prefix": "R17TCSFA-"},
    "round17_coherent": {"claims": 13, "checks": 10, "prefix": "R17COHER-"},
    "round17_pauli": {"claims": 19, "checks": 10, "prefix": "R17PAULI-"},
    "round17_balcon": {"claims": 15, "checks": 15, "prefix": "R17BALCON-"},
}

OWNED_SOURCES = [
    "experiments/round17_wave9_audit/__init__.py",
    "experiments/round17_wave9_audit/core.py",
    "experiments/round17_wave9_audit/sections.py",
    "experiments/round17_wave9_audit/run_all.py",
    "experiments/round17_wave9_audit/claims.tsv",
    "experiments/round17_wave9_audit/notes.md",
    "tests/test_round17_wave9_audit.py",
]

STARTUP_WEB_SEARCH = {
    "performed_before_any_lane_edit": True,
    "tool": "fetch_content (web_search not required; primary arXiv URLs fetched directly)",
    "fetch_content_ids": [
        "my0p7ipq03ahs9",   # arXiv:1605.08416 abstract (Kleinberg)
        "my0p7iwq65sk19",   # arXiv:1607.00047 abstract (KSS)
        "my0p7ittcbkqdh",   # arXiv:1605.06702 abstract (BCCGNU)
        "my0p7j1fqlqp6w",   # arXiv:1608.05740 abstract (Pebody)
        "my0p7m1spiz6rp",   # arXiv:1605.08416v1 PDF text
        "my0p7le7o8eecx",   # arXiv:1605.08416v1 HTML
        "my0p7m7r9besk4",   # arXiv:1607.00047v3 PDF text
        "my0p7mkum6s2ti",   # arXiv:1605.06702v4 PDF text
        "my0p7y9klaujb6",   # arXiv:1608.05740v3 PDF text
        "my0p7xhsb52m4u",   # arXiv:1709.07851 abstract (CVZ)
        "my0p7xduz559av",   # arXiv:1609.07476 abstract (CVZ_GRAPH)
        "my0p7xnio9ebps",   # arXiv:2611.34664v1 abstract (VZ26)
        "my0pdo210hmudj",   # arXiv:1709.07851v3 PDF text (CVZ)
        "my0pdiyrgc2jxh",   # arXiv:1609.07476v2 PDF text (CVZ_GRAPH)
        "my0pdhn75v7xni",   # arXiv:1603.03964 abstract (VC17)
        "my0pdvgy5ofon7",   # arXiv:1607.00047v3 HTML (KSS)
    ],
    "urls_fetched": [
        "https://arxiv.org/abs/1605.08416",
        "https://arxiv.org/pdf/1605.08416v1",
        "https://arxiv.org/html/1605.08416v1",
        "https://arxiv.org/abs/1607.00047",
        "https://arxiv.org/pdf/1607.00047v3",
        "https://arxiv.org/html/1607.00047v3",
        "https://arxiv.org/abs/1605.06702",
        "https://arxiv.org/pdf/1605.06702v4",
        "https://arxiv.org/abs/1608.05740",
        "https://arxiv.org/pdf/1608.05740v3",
        "https://arxiv.org/abs/1709.07851",
        "https://arxiv.org/pdf/1709.07851v3",
        "https://arxiv.org/abs/1609.07476",
        "https://arxiv.org/pdf/1609.07476v2",
        "https://arxiv.org/abs/1603.03964",
        "https://arxiv.org/abs/2611.34664",
    ],
    "result": (
        "Primary sources fetched before lane files were written.  Kleinberg "
        "arXiv:1605.08416v1: single v1, submitted Thu 26 May 2016, no journal "
        "reference, DOI 10.48550/arXiv.1605.08416; PDF title page internally "
        "prints 'September 10, 2018' (date oddity confirmed); Definition 1, "
        "Definition 2, Theorem 1, Theorem 2 (Elkin 2011), Section 3 and the "
        "abstract constants 6*C(n,floor(n/3)) and C(n,floor(n/3))*"
        "2^{-sqrt(16n/3)} verified.  KSS arXiv:1607.00047v3 / Discrete "
        "Analysis 2018:12, DOI 10.19086/da.3734: theta = min_{rho>0} "
        "(1+rho+...+rho^{q-1}) rho^{-(q-1)/3}, Theorem 1 ([BCCGNU Thm 4.14]), "
        "Theorem 2, Theorem 4 ([Pebody Thm 4]), Theorem 13 verified; n is under "
        "the square root in Theorem 2 (HTML).  BCCGNU arXiv:1605.06702v4 / "
        "Discrete Analysis 2017:3, DOI 10.19086/da.1245: Definition 3.1, "
        "Theorem 4.14, Eq. (4.10) J(s) verified; J(2)=3/2^{5/3}, 2J(2)=theta.  "
        "Pebody arXiv:1608.05740v3 / Discrete Analysis 2018:13, DOI "
        "10.19086/da.3733: Theorem 4, Theorem 2 verified.  CVZ "
        "arXiv:1709.07851v3: Example 1.4, Proposition 1.6, Remark 1.2, "
        "Theorem 3.30, Corollary 3.31, Corollary 5.7 verified.  CVZ_GRAPH "
        "arXiv:1609.07476v2: Definition 1.1.5/1.1.12/1.1.15, Proposition "
        "1.1.16/1.1.20 verified.  VC17 arXiv:1603.03964v2 metadata verified.  "
        "VZ26 arXiv:2611.34664v1 metadata verified (2026 preprint, unrefereed); "
        "its Theorem 1.1/6.8 numbers are relied on from committed Wave-8 audit.  "
        "STR88/STR91 full texts were not fetched."
    ),
}

SOURCES = [
    {
        "key": "KLEINBERG16",
        "citation": (
            "Robert Kleinberg, 'A nearly tight upper bound on tri-colored "
            "sum-free sets in characteristic 2', arXiv:1605.08416v1 [math.CO], "
            "submitted 26 May 2016; only v1; arXiv DOI "
            "10.48550/arXiv.1605.08416; unrefereed preprint"
        ),
        "url": "https://arxiv.org/abs/1605.08416",
        "version": "arXiv:1605.08416v1 (26 May 2016)",
        "verified": (
            "Definition 1, Definition 2, Theorem 1, Theorem 2 (Elkin 2011), "
            "Section 3, abstract constants; PDF internal date 'September 10, "
            "2018'"
        ),
        "quotes": [
            "A tri-colored sum-free set in an abelian group H is a collection of ordered triples in H^3, {(a_i,b_i,c_i)}_{i=1}^m, such that the equation a_i+b_j+c_k=0 holds if and only if i=j=k.",
            "A perfectly matched sequence in an abelian group H is a sequence of ordered pairs {(a_i,b_i)}_{i=1}^m in H^2 such that the equation a_i+b_i=a_j+b_k has no solutions with j != k.",
            "The target set of any perfectly matched sequence in F_p^n has at most 3 dim L_{n,d} elements, where d = floor(1/3 (p-1) n).",
            "When p=2, we have dim L_{n,d} = sum_{k=0}^{floor(n/3)} C(n,k) < 2 C(n, floor(n/3)).",
            "we prove that the size of any tri-colored sum-free set in F_2^n is bounded above by 6 C(n, floor(n/3))",
            "there exist tri-colored sum-free sets in F_2^n of size greater than C(n, floor(n/3)) * 2^{-sqrt(16n/3)} for all sufficiently large n",
            "Robert Kleinberg September 10, 2018",
            "arXiv:1605.08416v1 [math.CO] 26 May 2016",
        ],
    },
    {
        "key": "KSS18",
        "citation": (
            "Robert Kleinberg, Will Sawin, David E Speyer, 'The growth rate of "
            "tri-colored sum-free sets', arXiv:1607.00047v3 [math.CO] "
            "(6 Jul 2018), Discrete Analysis 2018:12, 10 pp, DOI "
            "10.19086/da.3734"
        ),
        "url": "https://arxiv.org/abs/1607.00047",
        "version": "arXiv:1607.00047v3; Discrete Analysis 2018:12",
        "verified": (
            "theta definition, Theorem 1 ([BCCGNU Thm 4.14]), Theorem 2, "
            "Theorem 4 ([Pebody Thm 4]), Theorem 13; author order differs "
            "between arXiv metadata and published PDF"
        ),
        "quotes": [
            "Fix a prime q and let C_q be the cyclic group of order q. Let theta = min_{rho>0} (1+rho+...+rho^{q-1}) rho^{-(q-1)/3}.",
            "Theorem 1 ([5, Theorem 4.14]). If q is a prime power, then sum-free sets in C_q^n have size at most 3 theta^n.",
            "Theorem 2. Fix an integer q >= 2. Define theta as above. For n sufficiently large, there are sum-free sets in C_q^n with size >= theta^n e^{-2 sqrt((2 log 2 log theta) n) - O_q(log n)}.",
            "What we denote theta is called qJ(q) in [5].",
            "Theorem 4 ([20, Theorem 4]). There is an S_3-symmetric probability distribution pi on T with f_*(pi) = psi.",
            "In [20], Pebody will verify Theorem 4, completing the proof of Theorem 2.",
        ],
    },
    {
        "key": "BCCGNU",
        "citation": (
            "Jonah Blasiak, Thomas Church, Henry Cohn, Joshua A. Grochow, Eric "
            "Naslund, William F. Sawin, Chris Umans, 'On Cap Sets and the "
            "Group-theoretic Approach to Matrix Multiplication', "
            "arXiv:1605.06702v4 (14 Jan 2017), Discrete Analysis 2017:3, 27 pp, "
            "DOI 10.19086/da.1245"
        ),
        "url": "https://arxiv.org/abs/1605.06702",
        "version": "arXiv:1605.06702v4; Discrete Analysis 2017:3",
        "verified": "Definition 3.1, Theorem 4.14, Eq. (4.10) J(s)",
        "quotes": [
            "Definition 3.1. A tricolored sum-free set in an abelian group H is a 3-dimensional perfect matching M subseteq S x T x U on a triple of sets S,T,U subseteq H, such that s+t+u=0 for all (s,t,u) in M and s+t+u != 0 for all (s,t,u) in (S x T x U)\\M.",
            "Theorem 4.14. If H is an abelian group H = (Z/qZ)^n x G where q is a prime power, then every tricolored sum-free set in H has cardinality at most 3 |H| J(q)^n.",
            "J(s) := e^{-I(s-1,1/3)} = (1/s) inf_{0<x<1} (1-x^s)/(1-x) x^{-(s-1)/3}.",
        ],
    },
    {
        "key": "PEBODY18",
        "citation": (
            "Luke Pebody, 'Proof of a Conjecture of Kleinberg-Sawin-Speyer', "
            "arXiv:1608.05740v3 (5 Jul 2018), Discrete Analysis 2018:13, 7 pp, "
            "DOI 10.19086/da.3733"
        ),
        "url": "https://arxiv.org/abs/1608.05740",
        "version": "arXiv:1608.05740v3; Discrete Analysis 2018:13",
        "verified": "Theorem 4, Theorem 2",
        "quotes": [
            "Theorem 4. If three discrete non-negative integer-valued probability distributions are decreasing, only take values in [p] = {0,1,...,p-1} and have expected values summing to p-1 then they are compatible.",
        ],
    },
    {
        "key": "CVZ18",
        "citation": (
            "Matthias Christandl, Peter Vrana, Jeroen Zuiddam, 'Universal "
            "points in the asymptotic spectrum of tensors', "
            "arXiv:1709.07851v3 (26 May 2018), J. Amer. Math. Soc. 36(1) (2023) "
            "31-79, DOI 10.1090/jams/996"
        ),
        "url": "https://arxiv.org/abs/1709.07851",
        "version": "arXiv:1709.07851v3; JAMS 36(1) 2023",
        "verified": (
            "Example 1.4 (gauge points from STR88 Eq. 3.10), Proposition 1.6, "
            "Remark 1.2, Theorem 3.30, Corollary 3.31, Corollary 5.7"
        ),
        "quotes": [
            "Example 1.4 (Gauge points). In [Str88, Equation 3.10] k universal spectral points are given.",
            "Proposition 1.6. Let a in X. Then Q~(a) = min_{xi in Delta} phi(a)(xi), R~(a) = max_{xi in Delta} phi(a)(xi).",
            "Corollary 3.31. Let theta in P_s(B). Then F_theta = F^theta is a point in the asymptotic spectrum Delta(T), a universal spectral point.",
            "Corollary 5.7. For complex tensors, asymptotic slice rank exists and equals the minimum value of the support functionals over theta in P([k]), SR~(t) := lim_n slicerank(t^{otimes n})^{1/n} = min_theta 2^{E_theta(t)}.",
        ],
    },
    {
        "key": "CVZ_GRAPH",
        "citation": (
            "Matthias Christandl, Peter Vrana, Jeroen Zuiddam, 'Asymptotic "
            "tensor rank of graph tensors: beyond matrix multiplication', "
            "arXiv:1609.07476v2 (10 Sep 2019), J. comput. complex. 28 (2019) "
            "57-111, DOI 10.1007/s00037-018-0172-8"
        ),
        "url": "https://arxiv.org/abs/1609.07476",
        "version": "arXiv:1609.07476v2",
        "verified": (
            "Definition 1.1.5, Definition 1.1.12, Definition 1.1.15, "
            "Proposition 1.1.16, Proposition 1.1.20"
        ),
        "quotes": [
            "Definition 1.1.12. The subrank of phi, denoted Q(phi), is the largest number s such that T_s <= phi. The monomial subrank of phi, denoted Q_M(phi), is the largest number s such that T_s <=_M phi.",
            "Proposition 1.1.20. Let phi be a k-tensor and let A phi be any flattening of phi. Then R(A phi) <= R(phi) and Q(phi) <= Q(A phi).",
        ],
    },
    {
        "key": "VC17",
        "citation": (
            "Peter Vrana, Matthias Christandl, 'Entanglement distillation from "
            "Greenberger-Horne-Zeilinger shares', arXiv:1603.03964v2 "
            "(revised 30 Mar 2016), Commun. Math. Phys. 352(2) (2017) 621-627, "
            "DOI 10.1007/s00220-017-2861-6"
        ),
        "url": "https://arxiv.org/abs/1603.03964",
        "version": "arXiv:1603.03964v2",
        "verified": "metadata; Theorem 1 cited via CVZ_GRAPH",
    },
    {
        "key": "VZ26",
        "citation": "Jeroen Zuiddam, arXiv:2611.34664v1 (25 Nov 2026), unrefereed preprint",
        "url": "https://arxiv.org/abs/2611.34664",
        "version": "arXiv:2611.34664v1",
        "verified": (
            "metadata only in this audit; Theorem 1.1/6.8 numbers taken from "
            "committed Wave-8 audit"
        ),
    },
    {
        "key": "STR88",
        "citation": (
            "Volker Strassen, J. Reine Angew. Math. 384 (1988) 102-152; "
            "STR69 Numer. Math. 13 (1969) 354-356; STR91 J. Reine Angew. Math. "
            "413 (1991) 127-180"
        ),
        "url": "https://doi.org/10.1515/crll.1988.384.102",
        "version": "journal metadata; full text not fetched",
        "verified": "cited via CVZ Example 1.4 / CVZ_GRAPH; 7-term M_2 decomposition re-certified in core",
    },
]

# ---------------------------------------------------------------------------
# Independent verdict ledger over all 72 committed target claims
# ---------------------------------------------------------------------------
# verdict in {confirmed, qualified, refuted, open}

VERDICTS = {
    # round17_tcsf (13)
    "R17TCSF-01": ("confirmed", "static/hygiene claims checked; primary sources fetched."),
    "R17TCSF-02": ("confirmed", "support sizes and sign conventions recomputed for n=0..3."),
    "R17TCSF-03": ("confirmed", "box/TCS equivalence independently recomputed for m=1,2: 10/346 triples, 0 mismatches."),
    "R17TCSF-04": ("confirmed", "last-leg monomial rescaling and coefficient counts verified; r=6 witness coefficients match."),
    "R17TCSF-05": ("confirmed", "Kleinberg v1 Def 1/2, Thm 1/2, Sec 3 and abstract constants verified from primary PDF/HTML; m' padding correctly stated."),
    "R17TCSF-06": ("confirmed", "exact rate and endpoint arithmetic verified by exact integers; brackets match."),
    "R17TCSF-07": ("confirmed", "flattening rank 4^n and comparisons verified exactly; interval [9/2^{4/3},4] valid."),
    "R17TCSF-08": ("confirmed", "DFS counts and node counts independently reproduced (0/3, 8/13, 0/13, 10752/247537, 0/247537)."),
    "R17TCSF-09": ("open", "honest open ledger; verified as accurate open statement."),
    "R17TCSF-10": ("confirmed", "C4 graph tensor profile [4,4,16,4,4,4,4] recomputed; scope exclusion valid."),
    "R17TCSF-11": ("confirmed", "arXiv/DOI metadata independently checked for Kleinberg, KSS, CVZ, CVZ_GRAPH, VC17."),
    "R17TCSF-12": ("confirmed", "PT rank 4 vs 16 and non-LU/GL separation independently recomputed."),
    "R17TCSF-13": ("open", "honest open ledger and residual risks; verified as open."),
    # round17_tcsf_audit (12)
    "R17TCSFA-01": ("confirmed", "exact-arithmetic/hygiene contract checked."),
    "R17TCSFA-02": ("confirmed", "all primary statements and the PDF date oddity confirmed from fetched versions."),
    "R17TCSFA-03": ("confirmed", "m=2n normalization verified; m=n refuted by exact inequality sqrt(6)>2^{H_2(1/3)}."),
    "R17TCSFA-04": ("confirmed", "TCS definition equivalence and extra-term counterexample verified."),
    "R17TCSFA-05": ("qualified", "D-leg gauge claims correct, but distinct c labels are not necessary for the party-0 gauge of R17PAULI-03; repeated-label witness is not a matching."),
    "R17TCSFA-06": ("confirmed", "Kleinberg/BCCGNU 4.14/KSS theta and 3321-pair binomial squeeze verified; padding caveat already recorded."),
    "R17TCSFA-07": ("confirmed", "asymptotic monomial endpoint and finite consistency verified."),
    "R17TCSFA-08": ("confirmed", "Q~<=4 attribution to flattening rank/spectral point correct, not Kleinberg; verified via CVZ_GRAPH Prop 1.1.20."),
    "R17TCSFA-09": ("confirmed", "exact integer cubes and identities recomputed."),
    "R17TCSFA-10": ("confirmed", "n=0,1,2 supports, signs, profiles, boxes and DFS counts recomputed."),
    "R17TCSFA-11": ("confirmed", "internal verdict/discrepancy/risk counts are consistent with the committed JSON (8/3/1, 11 D, 9 Q, 8 R)."),
    "R17TCSFA-12": ("open", "honest open ledger; verified as open."),
    # round17_coherent (13)
    "R17COHER-01": ("confirmed", "provenance/exact-arithmetic contract checked."),
    "R17COHER-02": ("qualified", "tensor conventions/profiles/ranks verified; 'geometric rank=4' uses a non-standard singleton-slice-kernel definition and is not independently certified."),
    "R17COHER-03": ("qualified", "theorem Q(T)=max_B Q_M((x B_i)T) is correct; proof wording 'extend M_i to an invertible B_i' should read M_i=P_i B_i (rank r factorisation)."),
    "R17COHER-04": ("confirmed", "counterexample T=(A^{x3})<2>_3: entries 2,3,3,5,3,5,5,9, Q_M(T)=1, (A^{-1})^{x3}T=<2>_3, Q=2."),
    "R17COHER-05": ("confirmed", "Q_M maxima and Q(OA)=3, Q(T(G_1))=1 verified by exact profile/rank rigidity."),
    "R17COHER-06": ("confirmed", "box-TCS correspondence and s(1)=1,s(2)=2, size-6 witness verified."),
    "R17COHER-07": ("confirmed", "Kleinberg/KSS theta=3/2^{2/3} and cube brackets verified from primary sources."),
    "R17COHER-08": ("qualified", "interval and comparisons correct; displayed inequality '3571/2>2500' is false as written (code check 3571*2>5000 is true)."),
    "R17COHER-09": ("confirmed", "Fourier supports/coefficients (16; 64 with +8*48,-8*16) and PT rank 4 vs 16 recomputed."),
    "R17COHER-10": ("qualified", "obstruction audit core correct; geometric rank=4 sub-claim inherits the qualification of R17COHER-02."),
    "R17COHER-11": ("open", "honest open ledger; verified as open."),
    "R17COHER-12": ("qualified", "primary provenance mostly independently verified; STR88 Theorem 3.8/Eq (3.10) full text not fetched (secondary via CVZ/VZ26)."),
    "R17COHER-13": ("confirmed", "bounded caps/scope/residual risks accurate."),
    # round17_pauli (19)
    "R17PAULI-01": ("confirmed", "caps and exact-arithmetic contract checked."),
    "R17PAULI-02": ("confirmed", "supports 16/256, sign counts 12/4 and 160/96, 64/4096 cocycle checks and q_alt coboundary verified."),
    "R17PAULI-03": ("qualified", "gauge lemma correct for injective first-party projection; 'invertible diagonal over Q' needs extension on complement and the party-0 gauge does not need distinct c labels."),
    "R17PAULI-04": ("confirmed", "full-support gauge ranks 8/42, non-membership of q_pauli, membership of q_alt, and the 9-rectangle table recomputed (1 non-gaugeable: d=d'=3)."),
    "R17PAULI-05": ("qualified", "asymptotic rate exact; displayed lower bound for all large n is as in Kleinberg's abstract, while the body proves the padded m'=3floor(m/3) version."),
    "R17PAULI-06": ("confirmed", "identities, rational bracket and binomial diagnostics recomputed."),
    "R17PAULI-07": ("confirmed", "identical box obstruction and flattening-rank upper bound 4 verified."),
    "R17PAULI-08": ("confirmed", "16^4 boxes, 64 matching sets (16 size 1, 48 size 2), max 2 and explicit boxes verified."),
    "R17PAULI-09": ("qualified", "672 solutions and witness verified; node count 15470 differs from independent call-count 15472 by counting convention; normalization differs from tcsf/balcon 10752 by factor 16."),
    "R17PAULI-10": ("confirmed", "complete 14-cut profiles, flatness, balanced, rank/border rank 16 recomputed."),
    "R17PAULI-11": ("confirmed", "rho_01 rank 4 and PT ranks 4/16 with integral charpolys recomputed; trivial/alt charpoly x^12(x-4)^4."),
    "R17PAULI-12": ("confirmed", "96 affine support-preserving permutations, 0/96 pauli-gaugeable, 96/96 alternating; rigidity argument valid."),
    "R17PAULI-13": ("confirmed", "q_alt algebra commutative C^4 with four characters; q_pauli centre 1, M_2 via I,X,Z,XZ; matrix basis rank 4."),
    "R17PAULI-14": ("confirmed", "16 cocycles, rank 4, gauge rank 8, intersection dim 1, 8 classes of size 2, PT 8/8 recomputed."),
    "R17PAULI-15": ("confirmed", "H_4^2=4I, Fourier supports 16/64 and coefficients recomputed."),
    "R17PAULI-16": ("qualified", "blind invariants and gap verified; committed Q(T_trivial)=2 and d_B=3 product-pairing gap are cited, not re-proved."),
    "R17PAULI-17": ("confirmed", "R~=16 and class-K interval blindness verified; no separator claimed."),
    "R17PAULI-18": ("open", "honest open ledger; verified as open."),
    "R17PAULI-19": ("confirmed", "source/version audit correct; secondary auto-summaries correctly recorded as unused."),
    # round17_balcon (15)
    "R17BALCON-01": ("confirmed", "provenance/exact-arithmetic contract checked."),
    "R17BALCON-02": ("qualified", "all 22 master-table profiles/flags independently recomputed and match; 'balanced_gram_scalars' reports norm2/d for non-balanced W_3/W_4, not actual Gram scalars."),
    "R17BALCON-03": ("confirmed", "combinatorial equivalence Q_M(T^{xn})=tcsf(F_2^{2n}) verified."),
    "R17BALCON-04": ("qualified", "counts/witnesses verified; the r=6 subsets require the unique ordered pairing (recorded) since the naive sorted zip is not a TCSF."),
    "R17BALCON-05": ("qualified", "primary Kleinberg recital accurate; abstract lower bound for all large m vs body 3|m padding needs the caveat already recorded in tcsf_audit."),
    "R17BALCON-06": ("confirmed", "conditional monomial theorem and exact binomial checks verified."),
    "R17BALCON-07": ("confirmed", "endpoint, comparisons and rational bracket verified exactly."),
    "R17BALCON-08": ("qualified", "power identity, T(G_1)^2=T_trivial, alternating coboundary and brackets verified; H_1 H_3 P4=4T(G_1) holds with 0-indexed parties 1,3 (state the convention)."),
    "R17BALCON-09": ("confirmed", "rectangular factorisation entrywise, Strassen 7-term certificate, and multiplicativity refutation verified."),
    "R17BALCON-10": ("confirmed", "Fourier A_trivial=16 Delta_4, Q_M values and K_4^2 r=5 box recomputed."),
    "R17BALCON-11": ("confirmed", "class-K exact log-rank averages 18/7,10/3,2,20/7,4 recomputed."),
    "R17BALCON-12": ("confirmed", "endpoint ledger intersections and cross-pair threshold verified; no disjoint interval."),
    "R17BALCON-13": ("confirmed", "scope/limitations/residual risks accurate."),
    "R17BALCON-14": ("open", "honest open ledger; verified as open."),
    "R17BALCON-15": ("confirmed", "source/no-conflation audit verified; no conflation found among the declared families."),
}

# ---------------------------------------------------------------------------
# Discrepancy register (audit findings; no target file modified)
# ---------------------------------------------------------------------------

DISCREPANCIES = [
    {
        "id": "D1", "severity": "task-metadata",
        "finding": (
            "Dispatch brief states claim counts 14/13/20 for round17_tcsf, "
            "round17_tcsf_audit and round17_pauli, but committed claims.tsv and "
            "manifest.json at cc7c8c0 contain 13/12/19 (totals 72, not 75). "
            "All five lanes are internally consistent; the audit verdict ledger "
            "covers the committed 72 claims."
        ),
        "target": "dispatch brief vs committed lanes",
        "recommendation": "Correct the Wave-9 audit dispatch count metadata; no lane file change needed.",
    },
    {
        "id": "D2", "severity": "wording-typo",
        "finding": (
            "R17COHER-08 lists exact integer inequalities '(729/16>27, "
            "3571/2>2500, 6<25/4)'. '3571/2>2500' is false as written "
            "(1785.5 < 2500); the actual code check is 3571*2>5000 (true), "
            "which proves 3571/1000 > 5/2. Brackets and all other checks are "
            "correct."
        ),
        "target": "round17_coherent R17COHER-08 / core.entropy_bound_certificates",
        "recommendation": "Replace '3571/2>2500' by '3571*2>5000' (or '3571>2500').",
    },
    {
        "id": "D3", "severity": "scope-invariant",
        "finding": (
            "R17COHER-02/R17COHER-10 assert 'geometric rank = 4'. Geometric "
            "rank is standardly defined for 3-tensors (Kopparty-Moshkovitz-"
            "Zuiddam); for the 4-party tensors the target's justification "
            "'codimension of the singleton slice kernel; T concise' is a "
            "non-standard definition and conciseness alone does not give the "
            "standard value. No independent certificate is provided. The "
            "obstruction role only needs an upper bound 4, already supplied by "
            "flattening ranks and quantum functionals."
        ),
        "target": "round17_coherent R17COHER-02, R17COHER-10",
        "recommendation": "State the definition explicitly or drop the exact value; retain the certified rank/border-rank 16 and cut/flattening bounds.",
    },
    {
        "id": "D4", "severity": "notation-overload",
        "finding": (
            "Committed round17_oa_subrank overloads T(G_m): R17OASUB-02 uses "
            "G_n=(F_2^2)^n (local dimension 4^n, T_trivial=T(G_1)^{x2}) while "
            "R17OASUB-04 reports T(G_m) maxima 1,2,2,6 for G=F_2^m (local "
            "dimension 2^m). Independently confirmed from the committed claims; "
            "tcsf/pauli correctly resolve the convention m=2n."
        ),
        "target": "round17_oa_subrank R17OASUB-02/04 (cited only)",
        "recommendation": "Rename one of the two families (e.g. T(G_m) vs T(G^{(2n)})) in future edits; do not edit from this audit.",
    },
    {
        "id": "D5", "severity": "normalization-reconciliation",
        "finding": (
            "round17_tcsf / round17_tcsf_audit / round17_balcon report 10752 "
            "normalized r=6 solutions (247537 DFS nodes); round17_pauli reports "
            "672 (15470 nodes). Independent DFS reproduces both exactly and "
            "shows the factor is 16 = |F_2^4| from the independent b-translation "
            "b_1=0: 16*672=10752; at m=2, 4*2=8. My call-count node total is "
            "15472 vs target 15470 (node-counting convention)."
        ),
        "target": "cross-lane tcsf/pauli/balcon",
        "recommendation": "Record the b-translation normalization factor 16 in both lane notes (tcsf already implies it; pauli states b1=0).",
    },
    {
        "id": "D6", "severity": "wording-scope",
        "finding": (
            "Two different gauges remove Pauli signs: tcsf/tcsf_audit/balcon "
            "rescale the D-leg (needs distinct c=a+b labels); pauli R17PAULI-03 "
            "rescales party 0 (needs only distinct a labels, broader than "
            "matchings). The repeated-label counterexample (2,1,3) sign -1 and "
            "(0,3,3) sign +1 shares c=3 and cannot be D-leg gauged, but the pair "
            "is not a matching and party-0 scaling would remove both signs. "
            "Also 'invertible diagonal over Q' must be extended arbitrarily on "
            "unselected coordinates."
        ),
        "target": "round17_tcsf R17TCSF-04; round17_tcsf_audit R17TCSFA-05; round17_pauli R17PAULI-03",
        "recommendation": "State the leg and the distinctness hypothesis in each gauge statement.",
    },
    {
        "id": "D7", "severity": "witness-notation",
        "finding": (
            "R17BALCON-04 gives the r=6 witness only as unordered subsets "
            "A=[0,1,2,4,8,15], B=[0,6,9,12,13,14], C=D=[0,3,5,7,10,11]. The "
            "naive sorted zip (A_i,B_i) is not a TCSF and does not produce the "
            "stated C. The unique ordered matching recovering C is "
            "[(0,0,0),(1,6,7),(2,9,11),(4,14,10),(8,13,5),(15,12,3)] and it is "
            "a valid TCSF with Pauli coefficients [1,1,-1,1,-1,-1]."
        ),
        "target": "round17_balcon R17BALCON-04",
        "recommendation": "Record the ordered triples, not only the three projections.",
    },
    {
        "id": "D8", "severity": "field-semantics",
        "finding": (
            "R17BALCON-02's master-table field balanced_gram_scalars for the "
            "non-balanced rows W_3 and W_4 reports norm_sq/d (e.g. W_4 "
            "['2','2','2','2']) although the actual singleton Grams are not "
            "scalar (W_4 Gram diag(3,1)); the same field is exact for balanced "
            "rows. The separate balanced flag is correct."
        ),
        "target": "round17_balcon R17BALCON-02 / core.balanced_report",
        "recommendation": "Rename the field norm_sq_over_dim, or populate gram scalars only when balanced.",
    },
    {
        "id": "D9", "severity": "source-qualification",
        "finding": (
            "Kleinberg arXiv:1605.08416v1 is preprint-only (only v1, 26 May "
            "2016, no journal ref) and its PDF title page prints 'September 10, "
            "2018'; confirmed from primary PDF. The abstract states the lower "
            "bound C(m,floor(m/3))2^{-sqrt(16m/3)} for all sufficiently large "
            "m; the body proves it for 3|m and pads otherwise (constant-factor "
            "loss, rate unaffected). Threshold unspecified. KSS title/author "
            "order differs between arXiv metadata and published PDF."
        ),
        "target": "primary sources (KLEINBERG16, KSS18/BCCGNU/PEBODY18)",
        "recommendation": "Keep the preprint/date/padding caveats explicit wherever the conditional lower endpoint is quoted (balcon R17BALCON-05 should inherit the tcsf_audit padding caveat).",
    },
    {
        "id": "D10", "severity": "index-convention",
        "finding": (
            "R17BALCON-08 states H_1 H_3 P4 = 4 T(G_1) without saying whether "
            "qubits are 1- or 0-indexed. Verified exactly only with 0-indexed "
            "parties 1 and 3; applying H to parties 0 and 2 yields a party-"
            "permuted 4 T(G_1), still a local GL equivalence."
        ),
        "target": "round17_balcon R17BALCON-08",
        "recommendation": "Record the 0-indexed party convention explicitly.",
    },
    {
        "id": "D11", "severity": "conditional-attribution",
        "finding": (
            "R17BALCON-12's cross_pair_threshold statement uses the threshold "
            "(729/16)^{1/3} without repeating that the lower bound is "
            "conditional on the Kleinberg premiss; pair_ledger does mark the "
            "twisted row 'conditional'. Q~<=4 is correctly attributed to "
            "flattening/gauge spectral points in all audited lanes, not to "
            "Kleinberg."
        ),
        "target": "round17_balcon R17BALCON-12",
        "recommendation": "Add 'conditional on Kleinberg' to the cross_pair_threshold statement string.",
    },
    {
        "id": "D12", "severity": "cited-not-reproved",
        "finding": (
            "Several target sub-values are quoted from committed lanes and were "
            "not independently re-proved here: Q~(M_2)=4 (Strassen), Q(T_trivial)=2 "
            "and d_B=3 product-pairing gap, D_4/Q_8 exact LU-equivalence, "
            "Q~(W_4)=4/3^{3/4} (CGZ), R~(U_3) bounds (Alman-Li), VZ26 "
            "Theorem 1.1/6.8 and STR88 Theorem 3.8/Eq (3.10) full texts, and "
            "external endpoints in the balcon master table. They are honestly "
            "flagged by the targets."
        ),
        "target": "all lanes (cited data)",
        "recommendation": "Preserve the cited-only status; do not promote these to independently audited values.",
    },
]

QUALIFICATIONS = [
    {"id": "Q1", "text": "All finite searches/certificates (n<=2, m<=4, caps 2e6/1e6/300000) certify finite facts only."},
    {"id": "Q2", "text": "The exact endpoint (729/16)^{1/3}=2^{2H_2(1/3)} is established for standard-basis asymptotic monomial subrank Q_M~; Q~ remains in [2^{2H_2(1/3)},4] open."},
    {"id": "Q3", "text": "Monomial upper bounds do NOT upper-bound Q~; only Q~ >= Q_M~ transfers. Upper bound 4 comes from singleton flattening/gauge/quantum spectral points."},
    {"id": "Q4", "text": "All lower-bound endpoints depending on Kleinberg/KSS remain conditional on the external theorem; the KSS lower proof uses Pebody Theorem 4."},
    {"id": "Q5", "text": "Pauli gauge statements are per-box/monomial; they do not decide coherent Q~ or global GL equivalence."},
    {"id": "Q6", "text": "Class-K blindness (cut ranks, gauge, lower quantum functionals, groupings, support, laminar upper) is constructive; exotic universal spectral points could in principle separate."},
    {"id": "Q7", "text": "Geometric rank=4 in round17_coherent uses a non-standard 4-party definition (D3)."},
    {"id": "Q8", "text": "The r=6 witness in R17BALCON-04 requires its recovered ordered triples (D7)."},
    {"id": "Q9", "text": "Decimal approximations (3.571652..., 1.8899, ~[3.5716,4]) are illustrative only; exact integer/rational certificates are used for all inequalities."},
    {"id": "Q10", "text": "Gauge wording: D-leg rescaling requires distinct c labels; party-0 rescaling requires distinct a labels; both hold on matching boxes (D6)."},
    {"id": "Q11", "text": "The Kleinberg lower bound for m not divisible by 3 follows the abstract; the body pads from m'=3floor(m/3) and loses a constant factor (rate unaffected)."},
    {"id": "Q12", "text": "Several 2026 sources (VZ26, ALP26, BCFLN26, SDW26) are unrefereed preprints; STR88/STR91 full texts were not fetched."},
]

OPEN_RISKS = [
    {"id": "R1", "text": "Exact coherent Q~(T_trivial), Q~(T_pauli) in [2^{2H_2(1/3)},4] and equality/separation remain open."},
    {"id": "R2", "text": "Whether coherent non-monomial maps exceed the monomial rate or attain 4 at any power remains open; no upper bound below 4 is proved."},
    {"id": "R3", "text": "Exotic universal spectral points (ALP26) have no explicit values on the declared pairs; class-K blindness is not a no-go theorem."},
    {"id": "R4", "text": "omega>2, R~(U_3)>3, R~(T1_m)>4*2^m and GP1-GP7 price criteria remain open; no unconditional spectral-point/geometric-price separator is produced."},
    {"id": "R5", "text": "Kleinberg source is an unrefereed v1 preprint with an internal date oddity; the lower-bound threshold is not explicit; KSS lower bound depends on Pebody Theorem 4."},
    {"id": "R6", "text": "Q~<=4 and class-K values rely on cited spectral-point theory (CVZ/STR88/VZ26) not re-proved here."},
    {"id": "R7", "text": "Single-copy Q(T_trivial)=2 and Q(T_pauli) in [2,3] are cited from committed data; d_B=3 product-pairing gap not re-proved."},
    {"id": "R8", "text": "Discrepancies D1-D12 include no refutation of any core target claim; evidence/wording issues should be repaired before reuse (especially D2, D3, D7, D8)."},
]

CROSS_LANE_RECONCILIATION = [
    {
        "issue": "tcsf 10752 vs pauli 672 normalized r=6 solution counts",
        "verdict": "reconciled exactly",
        "detail": "Factor 16 = |F_2^4| from the independent b-translation b_1=0; independent DFS: tcsf normalization 10752 (247537 nodes), pauli normalization 672 (15472 call-count nodes vs 15470 target convention); m=2 case 8 vs 2 factor 4; 16*672=10752, 4*2=8.",
    },
    {
        "issue": "T(G_m) notation overload",
        "verdict": "confirmed overload in round17_oa_subrank (D4)",
        "detail": "R17OASUB-02 uses G_n=(F_2^2)^n (local dim 4^n); R17OASUB-04 uses G=F_2^m (local dim 2^m). tcsf/pauli resolve to m=2n with local dim 4^n.",
    },
    {
        "issue": "source status/date oddity",
        "verdict": "confirmed from primary PDF",
        "detail": "Kleinberg v1 only, 26 May 2016; PDF title page prints 'September 10, 2018'; unrefereed; abstract lower bound vs body 3|m padding (D9).",
    },
    {
        "issue": "Q~<=4 attribution",
        "verdict": "consistent across lanes",
        "detail": "Attributed to singleton flattening rank 4^n / gauge spectral point (CVZ Ex 1.4/Prop 1.6/Thm 3.30/Cor 3.31; CVZ_GRAPH Prop 1.1.20), not Kleinberg. CVZ_GRAPH Prop 1.1.20 gives q <= log_2 Q(A phi) = log_2 4 = 2, hence Q~ = 2^q <= 4.",
    },
    {
        "issue": "monomial vs coherent upper-bound transfer",
        "verdict": "consistent; no overclaim",
        "detail": "All lanes state monomial Q_M~ does not upper-bound Q~; only Q~ >= Q_M~ transfers. Upper bound 4 is independent.",
    },
    {
        "issue": "Pauli gauge wording",
        "verdict": "two valid gauges with different hypotheses (D6)",
        "detail": "D-leg gauge (tcsf/balcon) needs distinct c labels; party-0 gauge (pauli) needs only distinct a labels. Both work on matching boxes; repeated-label counterexample is D-leg-specific and not a matching.",
    },
    {
        "issue": "exact decimal vs rational evidence",
        "verdict": "exact evidence present; decimals illustrative",
        "detail": "No floats in any target results.json; exact brackets 3571652/10^6 < c < 3571653/10^6 and 1889881/10^6 < theta < 1889882/10^6 verified; decimals 3.571652..., 1.8899 are truncated illustrations.",
    },
    {
        "issue": "coherent single-copy wording",
        "verdict": "verified exact after rank-rigidity audit",
        "detail": "Q(OA_plus)=Q(OA_minus)=3 and Q(T(G_1))=1 are exact: <4>_4 and <2>_4 would force invertible local maps, contradicting the 2|2 cut ranks 16 and 4. Q(T_trivial),Q(T_pauli) in {2,3}.",
    },
]

NOVELTY = (
    "This audit contributes independent exact recomputations of support, TCS, "
    "gauge, partial-transpose, Fourier, coherent-counterexample, cluster/P4, "
    "monomial-subrank and 22-row master-table certificates; primary-source "
    "verification of Kleinberg/KSS/BCCGNU/Pebody/CVZ/CVZ_GRAPH/VC17; the "
    "72-claim verdict ledger; and the D1-D12/Q1-Q12/R1-R8 registers.  No "
    "priority over Kleinberg, KSS, BCCGNU, Pebody, Strassen, CVZ, VZ26 or "
    "committed Round-17 lanes is claimed."
)
