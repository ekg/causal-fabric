"""Static ledgers and source provenance for round18_heterodox4."""

from __future__ import annotations

import hashlib
from typing import Any, Dict, List

LANE = "round18_heterodox4"
OWNER = "round18-heterodox4"
PREFIX = "R18HET4-"
ROUND = 18
AUDITED_BASE = "d34c40d"
AUDITED_HEAD = "d34c40d"
COMMAND = "python3 -m experiments.round18_heterodox4.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round18_heterodox4.py"

STARTUP_WEB_SEARCH = {
    "web_search_response_ids": ["my0y2tonkpd0if"],
    "queries": [
        "Christandl Lucia Vrana Werner tensor network representations "
        "geometry entangled states Proposition 15 MaMu_n(3) GHZ",
        "Kopparty Moshkovitz Zuiddam matrix multiplication subrank border "
        "subrank Theorem 3 discrete analysis",
        "Christandl Vrana Zuiddam universal points asymptotic spectrum "
        "tensors quantum functionals entanglement polytope",
    ],
    "fetch_content_response_ids": [
        "my0y2tocfx5qvh",   # arXiv:1809.08185 abs (CLVW20)
        "my0y2ulsmjtkcz",   # ar5iv arXiv:2002.09472 (KMZ20)
        "my0y2yi9mieccx",   # arXiv:1809.08185v3 HTML (CLVW20)
        "my0y32d6njdtwp",   # arXiv:1709.07851 HTML (CVZ17)
    ],
    "fetched_urls": [
        "https://arxiv.org/abs/1809.08185",
        "https://ar5iv.labs.arxiv.org/html/2002.09472",
        "https://arxiv.org/html/1809.08185v3",
        "https://arxiv.org/html/1709.07851",
    ],
}

PRIMARY_SOURCES = [
    {
        "id": "CLVW20",
        "authors": "Matthias Christandl, Angelo Lucia, Peter Vrana, Albert H. Werner",
        "title": "Tensor network representations from the geometry of entangled states",
        "venue": "SciPost Phys. 9, 042 (2020), published 30 September 2020",
        "doi": "10.21468/SciPostPhys.9.3.042",
        "arxiv": "arXiv:1809.08185v3 (3 Sep 2020; v1 21 Sep 2018)",
        "url": "https://arxiv.org/html/1809.08185v3",
        "response_id": "my0y2yi9mieccx",
        "statement": "Proposition 15: "
                     "(1/2)(1+sqrt(4k-3)) < bond(GHZ_k(3)) <= O(k^{1/2+c/sqrt(log k)}); "
                     "in other words MaMu_n(3) not restrict to GHZ_{n^2-n+1}(3).",
        "quote": "Proposition 15. ... In other words, MaMu_n(3) not >= "
                 "GHZ_{n^2-n+1}(3) and MaMu_n(3) >= GHZ_{f(n)}(3)",
        "n=2_corollary": "At n=2, MaMu_2(3) = M_2 and n^2-n+1 = 3, so "
                         "M_2 does not restrict to <3>_3; hence Q(M_2) <= 2.",
        "caveat": "The exact sentence 'Setting n=2 ... 2 2 2 not >= 3' quoted "
                  "in round18_mm_audit came from a v2 PDF; the fetched v3 HTML "
                  "has the equivalent Proposition 15 statement with k=n^2-n+1. "
                  "We rely only on the fetched v3 statement.",
    },
    {
        "id": "KMZ20",
        "authors": "Swastik Kopparty, Guy Moshkovitz, Jeroen Zuiddam",
        "title": "Geometric Rank of Tensors and Subrank of Matrix Multiplication",
        "venue": "Discrete Analysis 2023:1 (27 April 2023), 25 pages",
        "doi": "10.19086/da.73322",
        "arxiv": "arXiv:2002.09472v3 (26 April 2023)",
        "url": "https://ar5iv.labs.arxiv.org/html/2002.09472",
        "response_id": "my0y2ulsmjtkcz",
        "statement": "Theorem 1: Q(T) <= GR(T) <= SR(T). Theorem 2: "
                     "Qbar(T) <= GR(T). Theorem 3 (body 6.1): for e<=h<=l, "
                     "Qbar(<e,h,l>) = GR(<e,h,l>) = eh - floor((e+h-l)^2/4) "
                     "if e+h>=l else eh.",
        "quote": "In particular, we have Q(<m,m,m>) <= Qbar(<m,m,m>) = "
                 "GR(<m,m,m>) = ceil(3/4 m^2) for any m in N.",
        "caveat": "Geometric rank is defined over an algebraically closed "
                  "field (e.g. C); Qbar(M_2)=3 is a C-statement, over Q only "
                  "2 <= Qbar_Q(M_2) <= 3. KMZ text also records that it "
                  "improves Christandl-Lucia-Vrana-Werner Q(<m,m,m>) <= m^2-m.",
    },
    {
        "id": "CVZ17",
        "authors": "Matthias Christandl, Peter Vrana, Jeroen Zuiddam",
        "title": "Universal points in the asymptotic spectrum of tensors",
        "venue": "J. Amer. Math. Soc. 36(1) (2023) 31-79",
        "doi": "10.1090/jams/996",
        "arxiv": "arXiv:1709.07851v3 (26 May 2018)",
        "url": "https://arxiv.org/html/1709.07851",
        "response_id": "my0y32d6njdtwp",
        "statement": "Theorem 1.1 asymptotic spectrum; Example 1.4 gauge "
                     "points zeta_(i)(f)=dim V_i; Proposition 1.6 Q~=min xi, "
                     "R~=max xi; Theorem 3.30/Corollary 3.31 quantum "
                     "functionals; E_theta(t) = sup over entanglement "
                     "polytope Delta_t of sum theta_i H(lambda^(i)).",
        "quote": "Given a multilinear map f... let V_1={v in F^{n_1} | "
                 "f(v,F^{n_2},...,F^{n_k}) != {0}}... Define "
                 "zeta_(i): T -> R_{>=0}: f -> dim V_i. The maps zeta_(i) "
                 "are universal spectral points and are named gauge points.",
        "caveat": "CVZ defines E_theta as sup over GL filters and explicitly "
                  "identifies it with the entanglement-polytope optimisation; "
                  "this supports the definitional critique of orbit-suprema "
                  "passing through Delta_T.",
    },
    {
        "id": "CARRIED_UNVERIFIED",
        "authors": "various",
        "title": "Carried / not re-fetched in this lane",
        "venue": "recorded honestly as residual provenance risk",
        "doi": "n/a",
        "arxiv": "HSMR2019 (AMC 357, 2019, DOI 10.1016/j.amc.2019.03.060); "
                 "Strassen 1987/1988/1991; Landsberg JAMS 2006; 2025/2026 "
                 "preprints arXiv:2503.22633v1, 2611.34664v1, 2604.18283v2, "
                 "Hexagon 2612.04515v1",
        "url": "n/a",
        "response_id": "n/a",
        "statement": "Not re-fetched here; values used only through committed "
                     "sibling lanes and flagged as carried.",
        "quote": "unverified carry",
        "caveat": "Unrefereed/preprint status; no priority claim.",
    },
]

VERDICT_LEDGER: List[Dict[str, Any]] = [
    {"id": "V01", "target": "round18 lane manifests (27 lanes)",
     "verdict": "confirmed",
     "basis": "all results_sha256/results_bytes and owned source hashes match "
              "current committed files (manifest_integrity_report)"},
    {"id": "V02", "target": "R18CCOH-03/04 Theorem 1 converse/forward and "
                            "Theorem 2 status (post-rejection remediation)",
     "verdict": "confirmed_with_qualification",
     "basis": "claims/notes/results/manifest all mark forward Lemma refuted "
              "and Theorem 2 OPEN; no promoted 2^{2n-1} bound; residual old "
              "check/key labels remain"},
    {"id": "V03", "target": "coherent_construction n=2 boxes and Theorem-1 "
                            "lemma counterexample",
     "verdict": "confirmed",
     "basis": "exact Mat2 counterexample dim span 3>2 and both 6-term boxes "
              "recomputed (coeffs trivial all +1, Pauli [1,1,-1,1,-1,-1])"},
    {"id": "V04", "target": "geometry_monotones results.json OA entries",
     "verdict": "confirmed",
     "basis": "post-fix results have OA dim_span=dim_algebra=16, centre1, "
              "word spans [16,16,16], m*=1; profile [4,16,16,4,16,4,4]"},
    {"id": "V05", "target": "R18GEOM-06 / root R18GEOM-06 OA_minus m*=3",
     "verdict": "refuted",
     "basis": "claims/results give OA_minus generation degree 1 and word "
              "spans [16,16,16]; m*=3 is stale residual text"},
    {"id": "V06", "target": "geometry_monotones notes.md OA prose body",
     "verdict": "refuted",
     "basis": "six stale passages retain dim L=4 for OA, five-tensor "
              "isospectrality, PT rank 10, C^4 type, dim A=4 at id"},
    {"id": "V07", "target": "R18OPMAT-04 operator_matroids OA remediation",
     "verdict": "confirmed",
     "basis": "core GF(4) fixed, results dim_W=16, claims/notes correction "
              "paragraph present; maxrank=ncrank=4 unaffected"},
    {"id": "V08", "target": "R18OPMAT-06 T_sk/S_prime matched-spectrum "
                            "maxrank separation theorem",
     "verdict": "confirmed",
     "basis": "independently recomputed identical full Gram charpolys on all "
              "7 masks, all cuts flat, norm^2 6, maxrank 2 vs 3, ncrank 3"},
    {"id": "V09", "target": "R18OPMAT-02/03 operator invariant axioms",
     "verdict": "confirmed",
     "basis": "dim W multiplicative; maxrank/ncrank normalized, additive, "
              "monotone, fail multiplicativity by (1,1)->2 witness"},
    {"id": "V10", "target": "true GF(4) OA tensors (both conventions)",
     "verdict": "confirmed",
     "basis": "profile [4,16,16,4,16,4,4] flat, PT rank 16 both, slice "
              "algebra Mat_4 dim16 centre1 word spans [16,16,16]"},
    {"id": "V11", "target": "historical buggy GF(4) OA artifact",
     "verdict": "confirmed",
     "basis": "non-field table reproduces OA_plus=T_trivial and PT pair 4/10"},
    {"id": "V12", "target": "R18CAB-03 corrected full-window caveat claim",
     "verdict": "confirmed_with_qualification",
     "basis": "claims/root/results R18CAB-03 include sparse-offset caveat; "
              "two exact sparse counterexamples recomputed"},
    {"id": "V13", "target": "results.json R18CAB-04 unqualified V*X_A bound",
     "verdict": "refuted",
     "basis": "results statement still asserts V*X_A>=4N vs N^2(N/2-1) "
              "without full-window scope; N=8 Q=109 sparse gives 160<192"},
    {"id": "V14", "target": "ca_bridge notes.md reversible zero-gap prose",
     "verdict": "refuted",
     "basis": "notes §0 item 7 and §7.3 still claim zero gap in reversible "
              "linear class, contradicted by refuted R18CAB-08 and results"},
    {"id": "V15", "target": "ca_bridge notes.md semigroup max-word-length table",
     "verdict": "refuted",
     "basis": "independent BFS mismatches at N=2,3,4,6,9,12 (2,2,3,4,11,9) "
              "while sizes/unreachable units match"},
    {"id": "V16", "target": "ca_bridge semigroup sizes/unreachable/closure",
     "verdict": "confirmed",
     "basis": "BFS N=2..13 reproduces sizes, unreachable units, rev/inv "
              "closure and 0 mixed duality pairs"},
    {"id": "V17", "target": "CA inverse closed form, n=5 conjugacy, unit "
                            "decimation layout",
     "verdict": "confirmed",
     "basis": "38 n inverse/structure exact; n=5 Pi P5 Pi^-1=Q5; decimation "
              "maps supp(Q_n) to radius floor((n-1)/3) ball incl N=64"},
    {"id": "V18", "target": "sparse-offset X_A and V*X_A counterexamples",
     "verdict": "confirmed",
     "basis": "N=8 P=S^-1 X_A=2 vs4 V*X_A=16<32; N=8 Q=P150^-1 X_A=20 vs "
              "24 V*X_A=160<192; full-window X_A=24"},
    {"id": "V19", "target": "R18CA-04/05 corrected identity and n>=5 statements",
     "verdict": "confirmed",
     "basis": "claims/root/results/manifest carry identity Omega=0 caveat "
              "and n>=5 distinctness; n=4 P4=Q4 degenerate"},
    {"id": "V20", "target": "ca_spacetime notes.md identity arithmetic slip",
     "verdict": "refuted",
     "basis": "line 272 says both sides 0 at rho=0,tau=0 though n(2*0+1)=n; "
              "part A/v displays still unqualified"},
    {"id": "V21", "target": "R18CAN-02/07 identity/tau caveat remediation",
     "verdict": "confirmed",
     "basis": "claims/root/results/notes all restrict Omega bounds to "
              "non-identity f or tau>=1"},
    {"id": "V22", "target": "moment_spectral results.json D2_W3 certificate",
     "verdict": "confirmed",
     "basis": "exact_results label D_2=|000>+sqrt(2)|111> and profile "
              "(2/3,1/3) are correct"},
    {"id": "V23", "target": "R18MOM-02 claims/notes/root D_2 tensor formula",
     "verdict": "refuted",
     "basis": "(diag(1,sqrt2))^{x3} GHZ_3 has squared weights 1:8 "
              "(profile 1/9,8/9), not 1:2 (1/3,2/3)"},
    {"id": "V24", "target": "R18GEOM-03 corrected OA profile/blindness claim",
     "verdict": "confirmed_with_qualification",
     "basis": "claim text correct, but notes body and claim06 still stale"},
    {"id": "V25", "target": "Theorem 2 Q(T_omega)<=N/2 (coherent_construction)",
     "verdict": "open",
     "basis": "not refuted; quadratic upper 9>8 at N=16 and 35>32 at N=64, "
              "current lower 6/12; explicit <9>_4 witness would refute"},
    {"id": "V26", "target": "Q(T_pauli)=2 robustness (contraction/Pauli route)",
     "verdict": "confirmed",
     "basis": "Pauli products/traces/rank, contraction identity, box <2>_4, "
              "exact rank/border rank 16, proof-gap read of two-cover"},
    {"id": "V27", "target": "Q(M_2)=2 robustness (two-cover + quadratic)",
     "verdict": "confirmed",
     "basis": "box <2>_3, 81-tuple slice rank formula, exact Q/K "
              "intersection dims, proof-gap analysis no gap found"},
    {"id": "V28", "target": "Q(M_2)=2 novelty claim",
     "verdict": "refuted",
     "basis": "CLVW20 v3 Proposition 15 at n=2 gives M_2 not>= <3>_3; "
              "Qbar(M_2)=3 over C by KMZ20"},
    {"id": "V29", "target": "quadratic exact-subrank bound consequences",
     "verdict": "confirmed_with_qualification",
     "basis": "integer refinement yields 2,6,9,15,35,...; generic-basis "
              "lemma not formalized and Hexagon source unrefereed"},
    {"id": "V30", "target": "geometry_compression A_pauli balanced correction",
     "verdict": "confirmed",
     "basis": "claims/results/notes agree A_triv and A_pauli both balanced "
              "with 4I_4 singleton Grams"},
    {"id": "V31", "target": "root claims remediation of major historical "
                            "refutations (R18CAB-08, R18GEOM-02/03, "
                            "R18COMP-18, R18CA-04/05, R18CAN-02/07)",
     "verdict": "confirmed",
     "basis": "all checked entries carry corrected status/wording in root "
              "claims.tsv"},
    {"id": "V32", "target": "root-vs-lane status taxonomy",
     "verdict": "confirmed_with_qualification",
     "basis": "all 152 ids present; 10 status labels normalized (moment "
              "conditional statuses collapsed to proved, open->conjectural)"},
    {"id": "V33", "target": "primary provenance CLVW20/KMZ20/CVZ17",
     "verdict": "confirmed",
     "basis": "fetched versions/theorems/DOIs recorded; CLVW20 v3 vs v2 "
              "quote caveat explicit"},
    {"id": "V34", "target": "heterodox program-question assessment",
     "verdict": "confirmed_with_reframing",
     "basis": "remediation is a text/artifact synchronization problem; the "
              "load-bearing open frontier remains omega>2, Theorem 2 N=16, "
              "exact Q(M_m), layout-invariant causal cost"},
]

DISCREPANCY_REGISTER: List[Dict[str, Any]] = [
    {"id": "D01", "severity": "moderate",
     "where": "experiments/round18_ca_bridge/data/results.json R18CAB-04",
     "summary": "results statement asserts V*X_A >= 4N vs N^2(N/2-1) without "
                "the full-window restriction now present in claims/root and "
                "R18CAB-03 results; sparse N=8 Q=109 gives 160<192"},
    {"id": "D02", "severity": "moderate",
     "where": "experiments/round18_ca_bridge/notes.md sec.0/4/5",
     "summary": "notes retain unqualified X_A=sum 2R_s(R_s+1) and "
                "V*X_A lower bound 4N vs N^2(N/2-1) despite sparse-offset "
                "counterexamples"},
    {"id": "D03", "severity": "moderate",
     "where": "experiments/round18_ca_bridge/notes.md sec.0/7.3",
     "summary": "notes still assert reversible linear class exact bridge "
                "with zero gap; R18CAB-08 status is refuted and results "
                "record non-permutation invertible Rule-150 counterexamples"},
    {"id": "D04", "severity": "minor",
     "where": "experiments/round18_ca_bridge/notes.md semigroup table",
     "summary": "max word length entries wrong at N=2,3,4,6,9,12 "
                "(notes 1,1,1,5,7,7 vs BFS 2,2,3,4,11,9); sizes and "
                "unreachable units correct"},
    {"id": "D05", "severity": "minor",
     "where": "experiments/round18_ca_spacetime/notes.md sec.4/5",
     "summary": "identity proof parenthetical says both sides 0 at rho=0, "
                "tau=0 though n(2*0+1)=n; part A and (v) displays still "
                "unqualified although results/claims are corrected"},
    {"id": "D06", "severity": "moderate",
     "where": "experiments/round18_geometry_monotones/notes.md sec.3/4/5/6/7/9",
     "summary": "six or more stale OA passages: dim L=4, five-tensor "
                "isospectral group, PT rank 10, C^4 type, dim A=4 at id, "
                "OA_minus word span [4,10,16]"},
    {"id": "D07", "severity": "moderate",
     "where": "R18GEOM-06 claim + root claims.tsv",
     "summary": "claims OA_minus m*=3 while R18GEOM-02 and results give "
                "m*=1 with word spans [16,16,16]"},
    {"id": "D08", "severity": "moderate",
     "where": "R18MOM-02 claims.tsv, notes.md line 132, root claims.tsv",
     "summary": "states D_2=(diag(1,sqrt2))^{x3} GHZ_3 with profile "
                "{1/3,2/3}; all-legs filter gives squared weights 1:8 "
                "(profile 1/9,8/9), results label correctly |000>+sqrt2|111>"},
    {"id": "D09", "severity": "minor",
     "where": "root claims.tsv vs lane statuses",
     "summary": "152 ids present, 10 status taxonomy diffs: moment_spectral "
                "extended conditional statuses collapse to proved in root; "
                "open mapped to conjectural for GEOM/OPMAT/CALG"},
    {"id": "D10", "severity": "minor",
     "where": "experiments/round18_coherent_construction results.json",
     "summary": "residual old check name coherent_N8_certificate_Q_equals_4 "
                "and threshold_table key theorem_bound_2pow2n_1 remain, but "
                "check detail/statement explicitly say conditional/not "
                "promoted; no overclaim in status fields"},
]

HIDDEN_ASSUMPTIONS: List[str] = [
    "H1: manifest hash synchronization implies claims/notes/results are "
    "semantically consistent. False: all 27 manifests match, yet stale "
    "text remains in ca_bridge notes, geometry_monotones notes/claim06, "
    "moment claims/notes, and ca_bridge results R18CAB-04.",
    "H2: a refuted theorem status propagated to claims.tsv is automatically "
    "propagated to notes.md, results.json and root claims. False for "
    "R18CAB-08 (ca_bridge notes), R18GEOM-02/06 (geometry notes/claim06) "
    "and R18MOM-02 (claims/notes/root).",
    "H3: the GF(4) OA correction fixed all artifacts. Results and "
    "operator_matroids are fixed, but geometry_monotones notes body and "
    "claim06/root06 still contain historical OA values.",
    "H4: Theorem 2 Q(T_omega)<=N/2 could be refuted by the quadratic upper "
    "bound 9>8 at N=16. False direction: an upper bound above 8 does not "
    "refute; only an exact lower witness <9>_4 <= T_pauli^{x2} would.",
    "H5: Q(M_2)=2 is new. False: CLVW20 v3 Proposition 15 at n=2 already "
    "implies M_2 not>= <3>_3; only the self-contained proof is new.",
    "H6: quadratic bound Q(b,a,c)<=(a+1)bc/(b+c) is fully self-contained. "
    "Its generic-basis step uses Zariski density over F(T) and the source "
    "note (Hexagon 2612.04515v1) is unrefereed/AI-generated; no formal proof.",
    "H7: sparse read-offset layers can be ignored in CA X_A formulas. "
    "Model K allows arbitrary nonempty O_s; the X_A formula and V*X_A "
    "bounds hold only in the full-window subclass W.",
    "H8: standard ring coordinate is layout-invariant. Unit decimation "
    "i->m i mod n changes radii and reverses orderings; only layout-min "
    "support radii (1 vs floor((n-1)/3)) and weighted/capped costs survive.",
    "H9: maxrank/ncrank monotone separations are spectral-point/price "
    "separations. False: both fail multiplicativity, so they are monotone "
    "invariants but not universal spectral points.",
    "H10: finite exact checks certify universal statements. False: they "
    "certify finite facts only; universal claims rest on written proofs "
    "audited line-by-line, not proof-assistant formalized.",
]

CONFLATION_REGISTER: List[str] = [
    "C1: artifact remediation status vs semantic remediation (claims fixed "
    "but notes/results/root not).",
    "C2: manifest source hash match vs claim-text consistency.",
    "C3: upper bound > N/2 vs theorem refutation (Theorem 2).",
    "C4: self-contained proof vs novelty (Q(M_2)=2).",
    "C5: full-window X_A formula vs general class-K/U presentations.",
    "C6: permutation-shift reversible subclass vs general invertible "
    "circulant reversible linear CA.",
    "C7: local-GL invariant (PT rank) vs LU invariant vs restriction "
    "monotone/spectral point.",
    "C8: monotone invariant (maxrank/ncrank) vs multiplicative universal "
    "spectral point.",
]

REDIRECTED_QUESTIONS: List[str] = [
    "Q1: Mechanically regenerate results notes/root claim text from the "
    "canonical claims fields for ca_bridge, geometry_monotones and "
    "moment_spectral, and add a CI consistency test checking refuted/open "
    "markers in notes.json results.json against claims.tsv.",
    "Q2: Decide Q(T_pauli^{x2}) in [6,9] against N/2=8 (falsifiable test of "
    "Theorem 2): either construct <9>_4 <= T_pauli^{x2} (refutes Theorem 2) "
    "or repair/replace the forward Theorem-1 reduction lemma.",
    "Q3: Determine exact Q(M_m) for m>=3 separating ordinary vs border "
    "subrank: quadratic gives <=6 (m=3), <=9 (m=4) while CLVW20 gives "
    "m^2-m; matching lower boxes/witnesses are needed.",
    "Q4: Replace the broken sparse-offset V*X_A bound by a read-set sparse "
    "penalty (e.g. X_A in terms of |O_s|/span) or restrict the cost model "
    "to class W explicitly; determine a layout-invariant operational cost.",
    "Q5: Is the asymptotic rate lim_n maxrank(W_A(T^{xn}))^{1/n} a new "
    "monotone or forced to a known endpoint? Does maxrank separate any "
    "4-party matched-spectrum pair?",
    "Q6: Can the 3-party exact rank gap R(A_triv)=4 vs R(A_pauli)=7 or the "
    "operator maxrank gap be promoted to a 4-party restriction monotone, or "
    "does every 4-party boundary tensor retain Q~=R~=16?",
    "Q7: Make p_4 notin Delta(M_2) and Delta_4/M_2 strictness self-contained "
    "or replace the unrefereed 2503.22633v1 dependency; test whether "
    "M(T)/Delta_T determines asymptotic restriction on balanced tensors.",
    "Q8: Complete the Q(T_omega)<=N/2 theorem search for all even N; the "
    "N=16 tension and unrefuted status are the sharpest current test.",
]

RESIDUAL_RISKS: List[str] = [
    "No target lane edited; this lane reports residual stale text and "
    "subclaim refutations only; coordinator must reconcile targets.",
    "Theorem 2 status open; Theorem-1 forward lemma refuted; N=16 tension "
    "(quadratic upper 9 vs N/2 8) unresolved.",
    "Quadratic exact-subrank bound generic-basis lemma not formalized; "
    "Hexagon 2612.04515v1 unrefereed and not directly reachable (DNS).",
    "Unrefereed 2025/2026 preprints (2503.22633v1, 2611.34664v1, "
    "2604.18283v2) and carried HSMR2019/Strassen/Landsberg only partially "
    "fetched; CLVW20 v3 quote differs from mm_audit v2 quote.",
    "All finite checks are bounded exact certificates; all-n CA/coherent "
    "claims rest on written proofs read as text, not proof-assistant checks.",
    "CA layout analysis restricted to one-dimensional additive ring CA and "
    "cyclic-generator relabeling; no layout-invariant operational cost "
    "theorem proved.",
    "Open problems preserved: omega>2, exact Q~ in [c,4], exact Q(M_m) "
    "m>=5, R~(U_3)>3, exotic spectral points, range-free causal separation.",
    "Root-vs-lane status taxonomy diffs (10) are convention-level but can "
    "hide conditionality if root consumers read status only.",
]

NARRATIVE_SECTIONS: List[str] = [
    "0. Post-rejection remediation audit: all 27 round18 manifests match "
    "current files; coherent construction Theorem 1/2 honest open status in "
    "claims/notes/results/manifest; ca_nonlinear identity/tau caveats fixed; "
    "operator_matroids and geometry_compression fixes consistent; but "
    "several target notes/claims/results retain stale refuted text.",
    "1. Geometry OA GF(4): independent exact recomputation confirms true "
    "OA_plus/OA_minus profile [4,16,16,4,16,4,4] flat, PT rank 16 both, "
    "slice algebra Mat_4 (dim16, centre1, word spans [16,16,16], m*=1). "
    "geometry_monotones results.json is corrected, yet notes body retains "
    "six stale OA passages and claim06/root06 still say OA_minus m*=3.",
    "2. CA notes and claims: target remediation fixed claims/root/results "
    "for R18CAB-03/08, R18CA-04/05 and R18CAN-02/07; however ca_bridge "
    "results R18CAB-04 still asserts the unqualified V*X_A bound refuted by "
    "sparse offsets (N=8 Q=109: 160<192), ca_bridge notes still claim "
    "reversible-linear zero gap and wrong semigroup max word lengths at six "
    "N, and ca_spacetime notes retain an identity arithmetic slip.",
    "3. Coherent construction Theorem 1/2: the forward Tendermark lemma "
    "counterexample is exact (dim span 3>2); both n=2 boxes are exact "
    "6-term matchings; Theorem 2 remains open and is endangered at N=16 "
    "(quadratic upper 9>8=N/2 while lower is 6) and N=64 (35>32, lower 12). "
    "No Theorem-2-dependent bound is promoted; only residual check/key "
    "names are stale labels, not claims.",
    "4. Q(T_pauli)=2 and Q(M_2)=2 robustness: exact boxes, Pauli algebra "
    "and contraction, slice-block rank formula on 81 tuples, exact Q/K "
    "intersection dims 0/2, rank squeeze 16, and proof-gap reading find no "
    "gap in the two-cover proof; Q(M_2)=2 novelty is refuted by CLVW20 "
    "Proposition 15 (n=2) and KMZ20 only gives border subrank 3 over C.",
    "5. Operator/matroids promoted theorem: T_sk/S_prime matched full Gram "
    "charpolys on all 7 masks and flat norm^2 6, but differing Gram matrices "
    "on pair cuts; maxrank 2 vs 3 with explicit det -2 witness; ncrank 3 "
    "both (blow-up rank 6); maxrank/ncrank nonmultiplicativity witness "
    "(1,1)->2 with rank-2 matrix block minor det -2. Not a spectral point.",
    "6. CA layout and sparse offsets: 38 n inverse/support/radii exact; "
    "n=5 conjugacy Pi P5 Pi^-1=Q5 makes the matched pair the same abstract "
    "tensor under relabeling; unit decimation maps supp(Q_n) to radius-k "
    "ball (k=floor((n-1)/3)); N=8/16/32/64 shared gaps 1,0,1,0 and separate "
    "gaps 1,4,9,20; sparse X_A counterexamples recomputed; identity Omega "
    "edge 0<n; semigroup BFS N=2..13 matches sizes/unreachable units but "
    "refutes notes max word lengths at N=2,3,4,6,9,12.",
    "7. Moment/spectral notation: results.json D2_W3 is correct "
    "|000>+sqrt(2)|111>, but R18MOM-02 claims/notes/root use "
    "(diag(1,sqrt2))^{x3} GHZ_3 with claimed profile {1/3,2/3}; exact "
    "squared weights are 1:8 -> {1/9,8/9}. Root claims status taxonomy "
    "collapses moment conditional statuses to proved (10 diffs).",
    "8. Program question: remediation is now mostly synchronization; the "
    "substantive frontier remains omega>2, Theorem 2 N=16, exact Q(M_m), "
    "and layout-invariant causal cost. No priority or completed-theory "
    "claim is made.",
]


def primary_sources_with_hashes() -> List[Dict[str, Any]]:
    out = []
    for s in PRIMARY_SOURCES:
        t = s["quote"]
        h = hashlib.sha256(t.encode("utf-8")).hexdigest()
        e = dict(s)
        e["normalized_quote_sha256"] = h
        out.append(e)
    return out
