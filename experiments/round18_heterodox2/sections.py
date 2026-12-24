"""Static provenance, verdict ledgers and narrative sections for
``round18_heterodox2``.

Owned paths: ``experiments/round18_heterodox2/**`` and
``tests/test_round18_heterodox2.py``.  No floating point, randomness, wall
clock, third-party library or sibling-lane import enters this module.
Committed sibling lanes and root documents are hashed as read-only text
artifacts by ``run_all.py`` and are never imported or executed.
"""

from __future__ import annotations

import hashlib

LANE = "round18_heterodox2"
OWNER = "round18-heterodox2"
PREFIX = "R18HET2-"
ROUND = 18
AUDITED_BASE = "a4a3a61"
AUDITED_HEAD = "a4a3a61"
COMMAND = "python3 -m experiments.round18_heterodox2.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round18_heterodox2.py"

RESULTS_FILE = "experiments/round18_heterodox2/data/results.json"
MANIFEST_FILE = "experiments/round18_heterodox2/manifest.json"

STARTUP_WEB_SEARCH = {
    "web_search_response_ids": ["my0stxai302q9a", "my0swcgufm2ni6"],
    "fetch_content_response_ids": ["my0sx7une7613p"],
    "queries": [
        "subrank of 2x2 matrix multiplication tensor Q(M_2) exact value",
        "Kopparty Moshkovitz Zuiddam geometric rank subrank matrix "
        "multiplication M_2 = 2",
        "exact subrank matrix multiplication tensor 2x2 equals 2 proof",
        "\"exact subrank\" \"matrix multiplication\" 2x2 open problem",
        "arxiv quadratic bound exact subrank matrix multiplication 2612.07631",
    ],
    "fetched_urls": [
        "https://ar5iv.labs.arxiv.org/html/1709.07851",
        "https://ar5iv.labs.arxiv.org/html/2002.09472",
    ],
    "failed_fetches": [
        {
            "url": "https://hexagonmath.org/2612.04515v1",
            "error": "DNS failure getaddrinfo EAI_AGAIN hexagonmath.org",
            "used": False,
            "note": "2026 Hexagon entry 'A quadratic bound for the exact "
                    "subrank of matrix multiplication' (Vengrovski, 20 Dec "
                    "2026) could not be fetched; not used as evidence.",
        }
    ],
}

PRIMARY_SOURCES = [
    {
        "id": "CVZ17",
        "citation": "M. Christandl, P. Vrana, J. Zuiddam, Universal points "
                    "in the asymptotic spectrum of tensors, arXiv:1709.07851v3 "
                    "(26 May 2018), J. Amer. Math. Soc. 36(1) (2023) 31-79",
        "url": "https://arxiv.org/abs/1709.07851",
        "fetched_url": "https://ar5iv.labs.arxiv.org/html/1709.07851",
        "doi": "10.1090/jams/996; arXiv 10.48550/arXiv.1709.07851",
        "response_id": "my0sx7une7613p",
        "verified_labels": [
            "Example 1.4 (gauge points zeta_(i)(f)=dim V_i; k universal "
            "spectral points)",
            "Definition 1.5 (asymptotic spectrum Delta(X))",
            "Proposition 1.6 (Q~(a)=min_xi xi(a); R~(a)=max_xi xi(a))",
            "Theorem 1.1 (spectral theorem)",
        ],
        "normalized_quote": (
            "Example 1.4 (Gauge points). In [Str88, Equation 3.10] k "
            "universal spectral points are given. Namely, given a multilinear "
            "map f: F^n1 x ... x F^nk -> F, let V_1 = {v in F^n1 | "
            "f(v, F^n2, ..., F^nk) != {0}} and similarly define V_i for "
            "i >= 2. Define zeta_(i): T -> R_>=0 : f |-> dim V_i. The maps "
            "zeta_(i) are universal spectral points and are named gauge points."
        ),
        "verification_note": "Verified from fetched ar5iv HTML: exactly k "
                             "gauge points; on a concise k-party tensor "
                             "zeta_(i)(T)=dim V_i, hence 4 on both 4-party "
                             "T_trivial and T_pauli at n=1 and 4^n on powers.",
    },
    {
        "id": "KMZ20",
        "citation": "S. Kopparty, G. Moshkovitz, J. Zuiddam, Geometric Rank "
                    "of Tensors and Subrank of Matrix Multiplication, "
                    "arXiv:2002.09472v3 (26 Apr 2023), Discrete Analysis "
                    "2023:1, DOI 10.19086/da.73322; earlier CCC 2020 version "
                    "LIPIcs 169 Article 35, DOI 10.4230/LIPIcs.CCC.2020.35",
        "url": "https://arxiv.org/abs/2002.09472",
        "fetched_url": "https://ar5iv.labs.arxiv.org/html/2002.09472",
        "doi": "10.19086/da.73322",
        "response_id": "fetched_direct (response id not surfaced); metadata "
                       "also located via web_search my0stxai302q9a and "
                       "my0swcgufm2ni6",
        "verified_labels": [
            "Theorem 1 (Q(T) <= GR(T) <= SR(T))",
            "Theorem 2 (border subrank Q_bar(T) <= GR(T))",
            "Theorem 3 (journal numbering; CCC Theorem 17): border subrank "
            "equality Q_bar(<e,h,l>) = GR(<e,h,l>) = eh - floor((e+h-l)^2/4) "
            "when e+h >= l; in particular Q(<m,m,m>) <= Q_bar(<m,m,m>) = "
            "GR(<m,m,m>) = ceil(3m^2/4)",
        ],
        "normalized_quote": (
            "Theorem 3. For any positive integers e <= h <= l, "
            "Q_bar(<e,h,l>) = GR(<e,h,l>) = eh - floor((e+h-l)^2/4) if "
            "e+h >= l, and eh otherwise. In particular, we have "
            "Q(<m,m,m>) <= Q_bar(<m,m,m>) = GR(<m,m,m>) = ceil(3m^2/4) for "
            "any m in N."
        ),
        "verification_note": "The statement is an equality for the BORDER "
                             "subrank and only an inequality Q <= Q_bar for "
                             "ordinary subrank. Neither Theorem 1/2/3 gives "
                             "Q(M_2)=3. Journal Theorem 3 corresponds to CCC "
                             "2020 Theorem 17; underline over Q lost in some "
                             "PDF text extractions, resolved from the explicit "
                             "Q <= Q_bar <= GR chain and Theorem 1/2.",
    },
    {
        "id": "HEX2612_04515",
        "citation": "G. Vengrovski, A quadratic bound for the exact subrank "
                    "of matrix multiplication, Hexagon 2612.04515v1 "
                    "(20 Dec 2026)",
        "url": "https://hexagonmath.org/2612.04515v1",
        "fetched_url": "FAILED_DNS",
        "doi": "unverified",
        "response_id": "n/a (DNS failure)",
        "verified_labels": [],
        "normalized_quote": "",
        "verification_note": "Search snippet claims a product bound "
                             "(a+1)bc/(b+c), which at square side r gives "
                             "r(r+1)/2 = 3 at r=2; consistent with the "
                             "KMZ upper bound Q(M_2)<=3 but not with a "
                             "claim Q(M_2)=3 as exact value. Unrefereed and "
                             "unfetched; not used.",
    },
]

COMMITTED_TEXT_EXCERPTS = [
    {
        "file": "experiments/round17_k4_subrank/notes.md",
        "excerpt": "Compare `M_2`: `Q = 3 < Q~ = 4`; `U_3`: `Q = 2 < Q~ = 3` "
                   "(section 'Corollaries / significance').",
        "finding": "Unsupported committed Round-17 note overstatement: "
                   "Q(M_2)=3 conflates border subrank Q_bar(M_2)=3 with "
                   "ordinary subrank Q(M_2). Refuted by Q(M_2)=2.",
    },
    {
        "file": "experiments/round17_k4_subrank/notes.md",
        "excerpt": "Section 0 item 4 still says Q(T_pauli)=2 via the "
                   "product-pairing theorem, while the same file's audit "
                   "remediation D5 records a d_B=3 gap and claims.tsv "
                   "R17K4-08 gives Q(T_pauli) in [2,3].",
        "finding": "Stale notes-level claim; claims.tsv is authoritative. "
                   "The value 2 is now proved by the Round-18 q2 lanes.",
    },
    {
        "file": "experiments/round18_geometry_compression/notes.md and claims.tsv",
        "excerpt": "R18COMP-18 (proved): 'A_triv/A_pauli are not a balanced "
                   "matched pair (A_pauli is not balanced)'.",
        "finding": "REFUTED subclaim: exact computation gives singleton "
                   "marginals 4I_4 for all three parties of both A_triv and "
                   "A_pauli; the complete labeled cut profile is [4,4,4] all "
                   "flat for both. A_triv/A_pauli IS a balanced matched-B "
                   "pair. Their no-spectral-separator conclusion is unaffected "
                   "because minrank is not spectral and both have Q~=4.",
    },
    {
        "file": "experiments/round18_coherent_obstruction/claims.tsv",
        "excerpt": "R18COBS-12/13: Q(T_pauli) <= 3; open ledger lists exact "
                   "Q(T_pauli) in {2,3}.",
        "finding": "Outdated within the same wave: R18Q2P-07, R18Q2A-08 and "
                   "R18COMP-03/09 all prove Q(T_pauli)=2; R18COBS-04 bound "
                   "<=3 remains true but non-sharp.",
    },
]

RECONCILIATION_LEDGER = [
    {
        "id": "REC-01",
        "topic": "Q(T_pauli)=2 across q2_proof, q2_adv, geometry_compression",
        "verdict": "consistent and confirmed",
        "detail": "All three lanes prove Q(T_pauli)=2 over characteristic != 2 "
                  "with the same key obstruction (no rank-3 rank-one "
                  "diagonal compression of W_std ~ M_2 tensor I_2 to D_3). "
                  "Their three slice normal forms were recomputed and agree: "
                  "Q0^T S_c Q1s = 2(X_c tensor I_2) (dets 4,-4); "
                  "P^{-1} M_a P = I_2 tensor rho_a (det P=-4); "
                  "K W_i = T_i K (det K=4). The slice spaces V=span{S_c} and "
                  "W=span{M_a}=span{S_c CZ} are distinct but both left-right "
                  "equivalent to M_2 tensor I_2; literal equality across "
                  "conventions is false.",
        "residual": "No gap found in the repaired q2_proof Case A/B proof or "
                    "in q2_adv's 72-case coset proof; GF(3) exhaustive "
                    "classification reproduced.",
    },
    {
        "id": "REC-02",
        "topic": "Q(M_2)=2 versus committed Round-17 'Q(M_2)=3' and search "
                 "summary 'Q(M_2)=4'",
        "verdict": "new proof confirmed; prior statements refuted as "
                   "conflations",
        "detail": "Committed round17_k4_subrank notes state 'M_2: Q = 3' and "
                  "one secondary search summary claimed Q(M_2)=4. Neither is "
                  "supported by primary literature: KMZ20 (Discrete Analysis "
                  "2023) Theorem 3 proves border subrank Q_bar(M_2)=3 and "
                  "ordinary Q(M_2) <= Q_bar(M_2)=3; Theorem 1 gives Q <= GR "
                  "=3, ruling out 4. The Round-18 mm_connection proof gives "
                  "Q(M_2)=2; our independent audit of its slice block form, "
                  "two-cover branch argument, certified box and exhaustive "
                  "monomial box search (3375 boxes, max 2, count 16) found "
                  "no gap. Round17 claims.tsv R17K4-08 ([2,3]) is consistent "
                  "and now sharpened.",
        "residual": "The exact subrank of M_m for m>=3 remains open in this "
                    "lane; no priority claim over any unrefetched 2026 work.",
    },
    {
        "id": "REC-03",
        "topic": "A_pauli balance and balanced matched-B pairs",
        "verdict": "R18COMP-18 balance subclaim refuted; main no-separator "
                   "conclusion preserved",
        "detail": "Exact singleton marginals of A_triv and A_pauli are 4I_4 "
                  "(normalised I_4/4) on every party; canonical profile "
                  "[4,4,4] all flat and balanced; Fourier transform maps "
                  "A_triv to 16<4>_3. Thus A_triv/A_pauli is a balanced "
                  "matched-B pair with slice minrank 1 vs 2 and (cited) exact "
                  "rank 4 vs 7. The programme's conclusion 'no spectral/GP "
                  "separator exists here' is unaffected: minrank fails "
                  "normalisation/monotonicity, rank is not a spectral point, "
                  "and Q~(A_triv)=4=Q~(A_pauli) so endpoint intervals "
                  "[4,4] and [4,2^omega] intersect at 4.",
        "residual": "Exact R(A_pauli)=7 is cited from committed sibling "
                    "certificates (Strassen 7-term); not recomputed here.",
    },
    {
        "id": "REC-04",
        "topic": "CA spacetime extensive separation and ring layout",
        "verdict": "fixed-coordinate theorem confirmed; layout invariance "
                   "qualification and n=5 counterexample",
        "detail": "Closed forms for P_n=1+S+S^{-1}, Q_n=P_n^{-1} were verified "
                  "for all 38 declared n in [4,60] with 3 not dividing n. "
                  "However the cost A_min=rho is layout-relative: under the "
                  "ring automorphism (cell relabeling) i -> m i mod n with "
                  "m=k for n=3k+1 and m=k+1 for n=3k+2, the support of Q_n "
                  "maps exactly onto the ball of radius floor((n-1)/3). "
                  "Layout-invariant minimum radius of T_{Q_n} is therefore "
                  "floor((n-1)/3), not floor((n-1)/2). At n=5 the cell "
                  "permutation i->2i swaps P_5 and Q_5 (exact conjugacy), so "
                  "the matched pair is the same abstract boundary tensor "
                  "under relabeling and both layout-minimal radii are 1 "
                  "(standard 1 vs 2 is a coordinate artifact). At n=11 the "
                  "decimated coordinate gives rho(Q)=3 < rho(P)=4, reversing "
                  "the standard ordering 1 vs 5. On N=2^m in the Q-optimal "
                  "coordinate the two radii are equal for N=16,64 and differ "
                  "by 1 for N=8,32 (standard gaps 6,30,2,14). The qualitative "
                  "divergence survives if one minimizes each tensor over "
                  "layouts separately (1 vs floor((n-1)/3)), but the exact "
                  "constants N/2-1, N^2 vs 4N are coordinate-specific.",
        "residual": "Layout-invariant cost for arbitrary non-cyclic graph "
                    "layouts / non-circulant local rules not computed.",
    },
    {
        "id": "REC-05",
        "topic": "CA resource coordinates and triviality",
        "verdict": "range-weighted separation confirmed; unweighted depth/"
                   "gate count ties",
        "detail": "For every declared n, both T_{P_n} and T_{Q_n} have "
                  "unconstrained minimum depth 1 (radii 1 and rho(Q)) and "
                  "minimum cell-update volume V_min=n. Peak interlayer "
                  "memory at depth 1 is 0 for both. Every separating "
                  "coordinate (causal area, radius, range-capped depth, Omega, "
                  "W_R) is linear in the declared range radius. The two "
                  "sibling lanes use different cost formulas for the same "
                  "pair: Omega_spacetime=n(2 sum R_s + tau) and "
                  "W_R_bridge=N sum(2R_s+2). The no-go R18CA-06 "
                  "(any function of B agrees on a B-matched pair) is "
                  "tautological once B-equality is established and reduces to "
                  "the gauge-mismatch fact that B does not determine the "
                  "tensor/support.",
        "residual": "No model with range-free gate pricing separates the "
                    "pair; no intrinsic resource separation established.",
    },
    {
        "id": "REC-06",
        "topic": "Heterodox gauge-mismatch critique response",
        "verdict": "partially absorbed and sharpened",
        "detail": "The new lanes do not escape the gauge-mismatch critique "
                  "but do sharpen two points: (i) algebraic_sep pairs are "
                  "balanced and concise with PT-rank differences 4 vs 16 "
                  "(and 4 vs 20/32/64/81/256); PT differences give non-LU, but the "
                  "balanced 1-uniform-rigidity upgrade is REFUTED by R18AR-04 (GHZ "
                  "nonunitary stabilizers); non-GL/incomparability uses R18AR-06/08 "
                  "determinant and full-rank singleton rigidity; (ii) geometry_compression constructs "
                  "local-GL-invariant slice-space minrank (1 vs 2 on "
                  "A_triv/A_pauli). Neither yields a restriction-monotone "
                  "universal spectral point or a price: PT rank is not GL "
                  "invariant in general (spectator filter diag(1,2,1,1) "
                  "changes 4 to 16), minrank fails normalisation and "
                  "monotonicity, and class-K points remain blind on flat "
                  "profiles.",
        "residual": "Existence of an exotic spectral point outside class K "
                    "remains open; Q~=c equivalent to such a point existing.",
    },
    {
        "id": "REC-07",
        "topic": "Coherent/operator-algebra campaign substantiveness",
        "verdict": "definitional reformulation plus one obstruction and one "
                   "3-party rank gap; no new spectral point",
        "detail": "R18COBS-01 target equivalence is Fekete/sup definitional "
                  "given the monomial lower bound c; targets 4,13,46,163,582 "
                  "and the n=2 Pauli obstruction (<=12<13) were recomputed. "
                  "R18COBS-11 spectral equivalence holds given Q~>=c and "
                  "compactness of Delta; it converts Q~ questions into "
                  "existence of a new universal spectral point outside K, "
                  "which is not constructed. Twisted group algebra "
                  "C^{omega}[F_2^2]=M_2 versus C[F_2^2]=C^4 is exact; the "
                  "single-copy rank gap R(A_triv)=4 vs R(A_pauli)=7 is a "
                  "genuine monotone (physical rank) at the 3-party algebra "
                  "level, but the 4-party boundary tensors T_trivial and "
                  "T_pauli have identical complete spectra, exact rank 16 "
                  "and asymptotic rank 16, so noncommutativity gives no "
                  "4-party monotone or spectral cost on this pair.",
        "residual": "Q~ in [c,4] open; targets n>=3 open; Q(M_4) etc. open.",
    },
    {
        "id": "REC-08",
        "topic": "Cross-lane notation collisions",
        "verdict": "confirmed and separated",
        "detail": "Two different 'D_4' tensors appear in the wave: "
                  "algebraic_sep T_{D4,1} (support 64, profile "
                  "[8,8,64,8,64,8,8]) and the Round-17 trace tensor "
                  "sum_{abcd=e}|a,b,c,d> (support 512, profile "
                  "[8,8,20,8,8,8,8], mask 5 non-flat). Both were recomputed "
                  "or separated; they are not the same tensor. Similarly "
                  "A_pauli (3-party, dims 4) differs from T_pauli (4-party, "
                  "dims 4) and from T_alt.",
        "residual": "Notation standardization recommended for the manuscript.",
    },
]

VERDICT_LEDGER = [
    {"id": "V01", "target": "R18Q2P-07 (Q(T_pauli)=2)", "verdict": "confirmed",
     "evidence": "Proof audited line by line; slice identities, Case-A "
                 "patterns and Lemma 3 obstruction reproduced exactly; no "
                 "gap found."},
    {"id": "V02", "target": "R18Q2A-08 (independent Q(T_pauli)=2) and "
                              "R18Q2A-07 (72-case coset)", "verdict":
     "confirmed", "evidence": "Independent Q(i) enumeration: 72 "
     "configurations, 0 bad, exactly 2 all-invertible cosets at singleton "
     "blocks in all 72; support partitions 60=24+36."},
    {"id": "V03", "target": "R18Q2A-09/C13 and reconciliation with q2_proof",
     "verdict": "confirmed_with_reframing", "evidence": "Sibling text now "
     "committed; both proofs agree; C13 open item resolved."},
    {"id": "V04", "target": "R18COMP-06 (Theorem 2) and GF(3) classification",
     "verdict": "confirmed", "evidence": "1600 classes, dim hist {3:64,4:1536}, "
     "batch hist {0:576,1:768,2:256}, 0 D3-type; negative control dim 4 with "
     "three independent rank-one matrices of factor ranks 2,2."},
    {"id": "V05", "target": "R18MM-03 (Q(M_2)=2)", "verdict": "confirmed",
     "evidence": "Slice block identity verified on 81 coefficient tuples; "
     "ranks 2/4 only; box <2>; exhaustive 3375 monomial boxes max 2 count 16; "
     "two-cover argument steps verified symbolically."},
    {"id": "V06", "target": "secondary summary Q(M_2)=4 and committed note "
                              "Q(M_2)=3", "verdict": "refuted",
     "evidence": "KMZ20 Theorem 1 gives Q(M_2)<=GR(M_2)=3 (rules out 4); "
     "Theorem 3 gives only Q_bar(M_2)=3; Q(M_2)=2 proof rules out 3."},
    {"id": "V07", "target": "R18COMP-18 subclaim 'A_pauli is not balanced'",
     "verdict": "refuted", "evidence": "Exact singleton marginals 4I_4 for "
     "all three parties of A_pauli (and A_triv); balanced matched-B pair."},
    {"id": "V08", "target": "R18COBS-12/13 Q(T_pauli) in {2,3} / <=3",
     "verdict": "outdated", "evidence": "R18Q2P-07/R18Q2A-08/R18COMP-09 prove "
     "Q(T_pauli)=2; R18COBS-04 <=3 remains true but non-sharp."},
    {"id": "V09", "target": "R18CA-02/03 Rule-150 inverse and duality "
                              "spectrum", "verdict": "confirmed",
     "evidence": "All 38 n in [4,60], 3 not dividing n: inverse identity, "
     "support residue formula, rho formulas and distinctness verified."},
    {"id": "V10", "target": "R18CA-05 'intrinsic' causal costs A_min=rho",
     "verdict": "confirmed_with_counterexample", "evidence": "Exact in fixed "
     "Model G coordinate; layout-dependent under ring automorphism: n=5 "
     "conjugacy swaps P5/Q5 (both layout-min costs 1), n=7/8 decimation "
     "reduces rho(Q) to floor((n-1)/3), n=11 flips ordering."},
    {"id": "V11", "target": "R18CAB-04 all-m N=2^m separation N^2 vs 4N",
     "verdict": "confirmed_with_qualification", "evidence": "Standard-coordinate "
     "constants verified m=3..6; Q-optimal decimated coordinate gives tie "
     "(N=16,64) or gap 1 (N=8,32); layout-invariant separate-min costs are "
     "1 vs floor((N-1)/3)."},
    {"id": "V12", "target": "R18CAB-02 universal W_R_min and depth triviality",
     "verdict": "confirmed", "evidence": "Proof audited; V_min=n and "
     "unbounded depth=1 tie for both members, all separating coordinates are "
     "range-weighted."},
    {"id": "V13", "target": "R18CAB-06 cut-determined no-go",
     "verdict": "confirmed_with_reframing", "evidence": "True for "
     "B-factorizable functionals; quantitative worst-case error bound is "
     "tautological from matched B; interpretation is gauge mismatch."},
    {"id": "V14", "target": "R18CA-06 spectral-blindness no-go",
     "verdict": "confirmed_with_reframing", "evidence": "Any function of B "
     "agrees on matched pair; no new obstruction beyond B-incompleteness."},
    {"id": "V15", "target": "R18ALSEP Theorem A/D PT-rank pairs",
     "verdict": "confirmed", "evidence": "Profiles/PT ranks reproduced for "
     "C4 4, F2^2 4 vs 16, D4 cocycle 20; spectator filter shows PT rank not "
     "GL invariant in general; balanced rigidity gives "
     "restriction-incomparability on balanced concise pairs."},
    {"id": "V16", "target": "R18ALSEP 'noncommutativity cost'",
     "verdict": "confirmed_with_qualification", "evidence": "Genuine single-"
     "copy rank gap 4 vs 7 for 3-party A tensors; 4-party T_{G,alpha} have "
     "equal exact/asymptotic rank 16 and spectra; not a 4-party monotone cost."},
    {"id": "V17", "target": "R18COBS-01/02/04/11 targets and equivalences",
     "verdict": "confirmed_with_reframing", "evidence": "Targets "
     "4,13,46,163,582 exact; n=2 Pauli <=12<13; equivalence definitional "
     "(Fekete) and spectral equivalence valid given Q~>=c and compactness."},
    {"id": "V18", "target": "R18COBS-06 gauge points value 4^n",
     "verdict": "confirmed", "evidence": "CVZ Example 1.4 verified: k=4 "
     "gauge points zeta_(i)(T)=dim V_i=4 at n=1, hence 4^n on powers."},
    {"id": "V19", "target": "R18COBS-10 polystability/no degeneration",
     "verdict": "confirmed_with_qualification", "evidence": "Balanced "
     "tensors polystable (cited GIT); rank=border=16^n exact by support and "
     "crossing flattening squeeze; no strict degeneration."},
    {"id": "V20", "target": "R18MM-06 spectral separator iff omega>2",
     "verdict": "confirmed_with_qualification", "evidence": "Conditional on "
     "Q~(M_2)=4, R~(M_2)=2^omega and 3-party GP realization; no omega>2 "
     "claim; single-copy Q/R separate unconditionally."},
    {"id": "V21", "target": "R18MM-09 D4 trace vs algebraic_sep D4 cocycle",
     "verdict": "confirmed", "evidence": "Different tensors: support 512 "
     "profile [8,8,20,8,8,8,8] vs support 64 profile [8,8,64,8,64,8,8]; "
     "algebraic_sep profile recomputed."},
    {"id": "V22", "target": "R18COMP-13 evaluation matroid GL non-invariance",
     "verdict": "confirmed", "evidence": "Self-flagged coordinate dependence; "
     "not a local-GL invariant."},
]

CAMPAIGN_ASSESSMENT = [
    {"campaign": "1. Coherent extraction / Q(T_pauli)=2 / Q~ targets",
     "verdict": "partially substantive; mostly finite-threshold bookkeeping",
     "reason": "Q(T_pauli)=2 and Q(M_2)=2 are now proved and verified; Q~ "
               "remains in [c,4], and targets n>=3 are open. Target "
               "equivalence is Fekete-definitional; the coherent campaign "
               "has not produced a coherent construction beyond monomial."},
    {"campaign": "2. Algebraic separation / twisted group algebras",
     "verdict": "substantive at single-copy rank/algebra level; no spectral "
                "or 4-party cost",
     "reason": "Exact PT-rank formula and 11 non-LU/non-GL/"
               "restriction-incomparable balanced pairs; 3-party algebra "
               "rank gap 4 vs 7; 4-party T_{G,alpha} blind in rank and "
               "asymptotic rank (all d^2)."},
    {"campaign": "3. New tensor geometry / monotones / slice spaces",
     "verdict": "substantive only as finite classification and no-go",
     "reason": "minrank/nu fail normalisation and monotonicity; evaluation "
               "matroids coordinate-dependent; mean-width rigidity; no new "
               "universal spectral point. A_triv/A_pauli is a balanced "
               "matched-B pair but endpoints intersect at Q~=4."},
    {"campaign": "4. Cellular spacetime matched-spectra different costs",
     "verdict": "presentation/layout complexity only; not intrinsic",
     "reason": "Exact all-n inverse radius and convexity lower bounds valid "
               "in fixed Model G; cost is range-weighted and not invariant "
               "under ring-automorphism cell relabeling; n=5 pair is same "
               "abstract tensor; unweighted depth/volume tie."},
    {"campaign": "5. Matrix multiplication connection / omega>2",
     "verdict": "load-bearing open problem; unchanged",
     "reason": "Q(M_2)=2 exact; Q~(M_2)=4; R~(M_2)=2^omega; spectral/GP "
               "separator for Delta_4/M_2 iff omega>2; Q(M_m), m>=3 open."},
    {"campaign": "6. Independent heterodox audit",
     "verdict": "substantive at meta level; one refuted subclaim and layout "
                "counterexamples",
     "reason": "Independent reproduction of core certificates, exact "
               "refutation of R18COMP-18 balance subclaim, resolution of "
               "Q(M_2)=2 literature contradiction, layout-invariant CA cost "
               "analysis."},
]

HIDDEN_ASSUMPTIONS = [
    {"id": "H1", "assumption": "Party leg labels are identified with ring cells "
     "and locality is measured with the standard generator +-1.",
     "risk": "Dihedral invariance (K8/G7) does not cover ring automorphisms "
             "i -> m i; costs change under unit decimation, n=5 pair is "
             "isomorphic to itself."},
    {"id": "H2", "assumption": "Causal cost separates only in range-weighted "
     "coordinates (Omega, W_R, range-capped depth).",
     "risk": "Unweighted depth=1 and V_min=n tie for both members; a "
             "range-free gate model shows no separation."},
    {"id": "H3", "assumption": "A_pauli is not balanced (R18COMP-18).",
     "risk": "False; exact singleton marginals are 4I_4 for both A_triv and "
             "A_pauli."},
    {"id": "H4", "assumption": "B(T) is complete bipartite information for "
     "GL-invariant costs.",
     "risk": "Gauge mismatch: B is LU-invariant only; matched B pairs can be "
             "non-GL and have different support/rank/cost."},
    {"id": "H5", "assumption": "Border subrank/border rank statements transfer "
     "to exact subrank/rank.",
     "risk": "KMZ gives Q_bar(M_2)=3, not Q(M_2)=3; Landsberg border rank 7 "
             "equals rank 7 only via separate rank lower bound."},
    {"id": "H6", "assumption": "Monomial box subrank Q_M is a coherent tensor "
     "invariant.",
     "risk": "Q_M not GL-invariant; monomial lower bound only."},
    {"id": "H7", "assumption": "Orbit inequivalence / restriction-"
     "incomparability equals a monotone or price separation.",
     "risk": "Order incomparability does not produce a spectral-point value "
             "gap; PT rank/minrank are not monotone spectral points."},
    {"id": "H8", "assumption": "Finite field certificates (GF(3), GF(5)) or "
     "grid scans certify all-field or all-n statements.",
     "risk": "Only finite facts; symbolic proofs over C used separately."},
    {"id": "H9", "assumption": "Named tensor families with the same D_4/Q_8 "
     "labels coincide.",
     "risk": "Support-64 cocycle tensor and support-512 trace tensor are "
             "different; profiles differ."},
    {"id": "H10", "assumption": "Q**~(T)=c iff a spectral point of exact value "
     "c exists (without using lower bound).",
     "risk": "Needs Q~>=c (known conditionally via Kleinberg) and "
             "compactness; stated conditionally in the lane."},
]

REDIRECTED_QUESTIONS = [
    {"id": "Q1", "question": "Define a layout-invariant causal cost (minimum "
     "over ring generators/cyclic orderings, or over all graph layouts) and "
     "recompute the Rule-150 separation. Is floor((n-1)/3) the invariant "
     "radius, and what is the general graph-bandwidth/cycle-bandwidth "
     "formula for circulant support sets?"},
    {"id": "Q2", "question": "Is there any range-free operational cost "
     "(gate count, depth, exact streaming state) that separates a "
     "B-matched CA pair in a nonlinear/partitioned class, or is every such "
     "separation an artifact of range-weighted pricing?"},
    {"id": "Q3", "question": "Determine exact Q(M_m) for m>=3 (Q(M_3) is in "
     "[2, ceil(27/4)=7] from this lane's methods plus KMZ; is Q(M_3)=?); "
     "extend the two-cover / rank-one obstruction to general m."},
    {"id": "Q4", "question": "Extend the Q(T_pauli)=2 compression "
     "obstruction to arbitrary cocycles/twisted group algebras, other "
     "4-party copied-output tensors, and characteristic 2 (where the "
     "normal forms degenerate)."},
    {"id": "Q5", "question": "A_triv/A_pauli is a balanced matched-B pair "
     "separated by exact rank 4 vs 7 and slice minrank 1 vs 2 while "
     "Q~=4=Q~ and endpoints intersect. Does any balanced matched-B pair have "
     "a normalized restriction-monotone separation not equivalent to "
     "constructing an exotic spectral point or omega>2?"},
    {"id": "Q6", "question": "Can Q(T_pauli)=2 or Q(M_2)=2 sharpen the "
     "finite targets n>=2 beyond the contraction bound Q(T_pauli^{x n}) <= "
     "Q(M_{2^n}) <= 3*4^{n-1} (e.g. is Q(T_pauli^{x2}) <= 12 sharp, or "
     "does a two-step contraction give a smaller bound)?"},
    {"id": "Q7", "question": "Can the 3-party algebra rank gap R(A_triv)=4 "
     "vs R(A_pauli)=7 be promoted to a monotone on 4-party tensors (e.g. a "
     "grouped/slice-rank monotone verified under 4-party restriction), or is "
     "grouping fundamentally non-monotone?"},
    {"id": "Q8", "question": "Do the Wedderburn invariants (centre dimension, "
     "Brauer class, representation dimension) yield any normalized "
     "restriction-monotone universal spectral point, or only single-copy "
     "orbit/algebra invariants?"},
]

RESIDUAL_RISKS = [
    "Q(M_2)=2 proof audited via exact slice/box certificates and line-by-line "
    "symbolic case arguments, but not machine-formalized; GF(3) exhaustive "
    "verification covers only GF(3) (1600 classes), not all fields "
    "symbolically.",
    "Q(T_pauli)=2 proof verified by re-deriving all lemmas and reproducing "
    "exact certificates; no independent formal proof assistant check.",
    "Layout-invariant CA cost analysis is restricted to cyclic one-dimensional "
    "linear additive CA and ring-automorphism relabeling; general graph "
    "layouts and nonlinear/partitioned classes are not covered.",
    "R(A_pauli)=7 cited from committed sibling Strassen 7-term certificate; "
    "not recomputed in this lane.",
    "2026 preprints (Hexagon 2612.04515v1; VZ26 etc.) are unrefetched/"
    "unrefereed; Hexagon fetch failed DNS; no priority or novelty claim.",
    "Geometric rank and asymptotic endpoints of M_2 rely on cited external "
    "theorems (KMZ20, Strassen 1987/1988, Landsberg 2006); Strassen originals "
    "not fetched.",
    "The T_D4 trace tensor profile [8,8,20,8,8,8,8] is cited from committed "
    "Round-17 text (not recomputed; support 512); the support-64 cocycle "
    "profile [8,8,64,8,64,8,8] is recomputed here.",
    "Exact R(M_2)=7 and R~(M_2)=2^omega remain cited; Q~ in [c,4], omega>2, "
    "R~(U_3)>3 and Q(M_m) for m>=3 remain open.",
    "Bounded searches certify finite facts only; no finite scan is promoted "
    "to an asymptotic theorem.",
]


def _sha256_text(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def primary_sources_with_hashes():
    out = []
    for src in PRIMARY_SOURCES:
        entry = dict(src)
        entry["normalized_quote_sha256"] = (
            _sha256_text(src["normalized_quote"])
            if src["normalized_quote"] else ""
        )
        out.append(entry)
    return out


def committed_excerpt_hashes():
    out = []
    for item in COMMITTED_TEXT_EXCERPTS:
        entry = dict(item)
        entry["excerpt_sha256"] = _sha256_text(item["excerpt"])
        out.append(entry)
    return out


NARRATIVE_SECTIONS = {
    "0": "Executive verdict: the wave's strongest new exact theorems "
         "(Q(T_pauli)=2, Q(M_2)=2, all-n Rule-150 inverse) survive independent "
         "audit, but the programme still answers an orbit/complexity question "
         "rather than the intrinsic spectral-price question. One committed "
         "subclaim is refuted (A_pauli not balanced), one cross-lane stale "
         "open item is resolved (Q(T_pauli) in {2,3}), and the CA 'extensive' "
         "separation is shown to be coordinate/layout-relative (n=5 pair is "
         "isomorphic under cell relabeling).",
    "1": "Q(T_pauli)=2: three independent normal forms and two independent "
         "obstruction proofs were audited; exact arithmetic and the GF(3) "
         "1600-class enumeration plus the 72-case Q(i) coset enumeration "
         "reproduce the sibling certificates with 0 discrepancies.",
    "2": "Q(M_2)=2: slice block identity, two-cover branch counting and the "
         "monomial box maximum 2 (3375 boxes, 16 maximisers) verified; the "
         "committed Round-17 note 'M_2: Q=3' and the secondary summary "
         "'Q(M_2)=4' are refuted as border-subrank/upper-bound conflations; "
         "KMZ20 Theorem 3 only gives Q(M_2)<=Qbar(M_2)=3.",
    "3": "CA spacetime: the all-n inverse radius theorem is correct in the "
         "fixed ring coordinates, but unit decimation i->m i maps supp(Q_n) "
         "to the radius floor((n-1)/3) ball for all 38 declared n; n=5 "
         "conjugacy swaps P5 and Q5; n=11 ordering reverses; on N=2^m the "
         "Q-optimal coordinate gives tie or gap 1. The separation is a "
         "range-weighted presentation artifact, not an intrinsic boundary "
         "spectrum cost.",
    "4": "Gauge-mismatch response: algebraic_sep strengthens non-LU to "
         "non-GL/restriction-incomparability on balanced concise pairs via "
         "PT rank; geometry_compression constructs GL-invariant slice "
         "minrank (and falsely calls A_pauli unbalanced). Neither gives a "
         "restriction-monotone universal spectral point; class-K remains "
         "blind.",
    "5": "Coherent/operator-algebra campaigns: Fekete target equivalence and "
         "the target table are definitional bookkeeping; the n=2 Pauli "
         "obstruction and the 3-party rank gap 4 vs 7 are real; the 4-party "
         "T pair has equal exact/asymptotic rank 16 and identical spectra, "
         "so no 4-party cost is produced.",
    "6": "Redirected questions Q1-Q8 prioritise layout-invariant causal cost, "
         "range-free operational resources, Q(M_m) for m>=3, char-2/general "
         "cocycle obstructions, and whether grouping/Wedderburn invariants "
         "can ever yield a normalized monotone.",
}
