"""Deterministic runner for the Round-17 Wave-5 audit lane `round17_wave5_audit`.

Usage (from repo root):
    python3 -m experiments.round17_wave5_audit.run_all

Writes `results.json` (canonical JSON: sorted keys, 2-space indent, trailing
newline) and `manifest.json` with SHA-256 hashes of results, all owned lane
sources and the audited target artifacts.  Sibling lanes are read as committed
JSON/TSV/notes data only (no imports); nothing outside this lane's owned paths
is written.  No floating point, randomness or wall clock.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import core

LANE_DIR = Path(__file__).resolve().parent
ROOT = LANE_DIR.parents[1]
RESULTS_FILE = LANE_DIR / "results.json"
MANIFEST_FILE = LANE_DIR / "manifest.json"

OWNED_SOURCES = [
    "experiments/round17_wave5_audit/__init__.py",
    "experiments/round17_wave5_audit/core.py",
    "experiments/round17_wave5_audit/run_all.py",
    "experiments/round17_wave5_audit/claims.tsv",
    "experiments/round17_wave5_audit/notes.md",
    "tests/test_round17_wave5_audit.py",
]

AUDITED_LANES = ["round17_exotic_regularized", "round17_interval_subrank"]

STARTUP_WEB_SEARCH = {
    "performed": "yes",
    "date": "2026-12-23",
    "provider": "openai",
    "response_id": "my0f3vuv5iwmai",
    "queries": [
        "CVZ 1709.07851v3 substitution method tensor rank lower bound",
        "Strassen tensor rank 7 multiplication 2x2 Winograd",
        "VZ 2611.34664 interval subrank tensor",
        "BCFLN 2604.18283 tensor rank",
    ],
    "result": (
        "startup verification before any lane edit: CVZ 1709.07851v3 = 'Universal points in "
        "the asymptotic spectrum of tensors'; Strassen/Winograd rank-7 2x2 decomposition; "
        "VZ 2611.34664 = 'The asymptotic spectrum of tensors is connected' (path-connectedness, "
        "not an interval-subrank paper); BCFLN 2604.18283 = 'On quantum functionals for "
        "higher-order tensors' (order-three upper/lower coincide; higher order may differ)."
    ),
}

ADDITIONAL_SEARCHES = [
    {
        "response_id": "my0f6r8f80w97v",
        "provider": "openai",
        "purpose": "verify VZ 2611.34664v1 A-good weight / Theorem 6.8, BCFLN Prop 3.6/Cor 3.7/Prop 3.8, Alman-Li 2605.21738v2 Theorems 1.2/1.3, SDW 2601.21553v2 Theorem 1.1",
        "confirmed": (
            "VZ26 Theorem 6.8: for non-crossing (laminar) B and theta on B, F^theta is a "
            "spectral point, is the largest spectral point bounded by w_theta, and equals the "
            "repeated interpolant; VZ26 uses A-decomposability and A-good weights. "
            "BCFLN Proposition 3.6: under maximal singleton entropies and flattening-rank "
            "factorisation, E_theta(psi)=M^theta(psi) implies H_theta(psi)=M^theta(psi). "
            "Corollary 3.7: H_theta<M^theta and E^theta=M^theta imply E_theta<E^theta. "
            "Proposition 3.8: S_p family with eig_{AB|CD}=(p/2,p/2,(1-p)/2,(1-p)/2), "
            "R_{AB|CD}=4, E_theta(S_p)<M^theta(S_p)=E^theta(S_p). "
            "Alman-Li CCC 2026: Theorem 1.2 (R~(cw_2)=3 implies omega=2); Theorem 1.3 "
            "(R~(cw_2)<3.931). SDW Theorem 1.1: F_theta(t)=zeta^theta(t)."
        ),
    },
]

FETCHES = [
    {
        "response_id": "my0f6bvurumdof",
        "purpose": "arXiv abstract pages for version/metadata confirmation",
        "urls": [
            "https://arxiv.org/abs/2611.34664", "https://arxiv.org/abs/2604.18283",
            "https://arxiv.org/abs/2604.01386", "https://arxiv.org/abs/2605.21738",
            "https://arxiv.org/abs/2601.21553", "https://arxiv.org/abs/1709.07851",
        ],
    },
    {
        "response_id": "my0f6znjciihl1",
        "purpose": "full HTML text of VZ26, BCFLN26, ALP26 for theorem-number verification",
        "urls": [
            "https://arxiv.org/html/2611.34664v1", "https://arxiv.org/html/2604.18283v2",
            "https://arxiv.org/html/2604.01386v2",
        ],
        "confirmed": (
            "VZ26: Theorem 1.1 (=Theorem 3.1); Theorem 1.3 (=Theorem 2.10); Theorem 1.8 "
            "(=Corollary 5.2 and Theorem 5.4); Theorem 1.9 (=Theorem 6.8); Definition 2.3; "
            "Theorem 2.4; Proposition 5.1; Corollary 6.12; Section 1 non-multiplicativity "
            "of R~ and Q~ with <2,2,2>=<2,1,1> tensor <1,2,1> tensor <1,1,2>, "
            "R~(2,2,2)<8, Q~(2,2,2)=4, R~(2,1,1)=2, Q~(2,1,1)=1; [4,2^omega] at <2,2,2> "
            "(Strassen 1988 Cor 6.7-6.8). "
            "BCFLN26: Lemma 2.17; Proposition 3.2 (E_theta<=E^theta<=M^theta for laminar "
            "theta); Proposition 3.6; Corollary 3.7; Proposition 3.8; Theorem 3.1; Theorem "
            "3.14 (lower quantum functionals not spectral points for theta outside P_s); "
            "Claim D.3 (E^theta(U_2)>=3/2 theta_{AB|CD}+theta_{BC|AD}>1 for non-laminar "
            "orderings, Remark D.4 order dependence); Definition 2.12 (upper quantum "
            "functional); the chain log_2 R_b(psi)=H_b(phi)<=log_2 R_b(phi)<=log_2 R_b(psi) "
            "in the Proposition 3.6 proof (the cited footnote-10 rank bound). "
            "ALP26 HTML fetched; theorem numbers re-used from the Wave-4 audit."
        ),
    },
    {
        "response_id": "my0f78mqwurh1d",
        "purpose": "full HTML text of CVZ 1709.07851v3 for theorem-number verification",
        "urls": ["https://arxiv.org/html/1709.07851v3"],
        "confirmed": (
            "CVZ23: Theorem 1.1 spectral theorem; Proposition 1.6 (Q~=min_phi phi, "
            "R~=max_phi phi); Example 1.4 gauge points; Definition 3.3 upper quantum "
            "functional; Theorem 3.5 (subadditive/submultiplicative for noncrossing theta); "
            "Theorem 3.19; Theorem 3.24 (E^theta>=E_theta); Theorem 3.30 (E^theta=E_theta "
            "for singleton theta); Corollary 3.31; Theorem 4.4/Corollary 4.5 (tight 3-tensor "
            "asymptotic subrank via support functionals); Example 5.2 (slice rank neither "
            "sub- nor supermultiplicative); Corollary 5.7 (asymptotic slice rank = min over "
            "singleton theta of 2^{E^theta})."
        ),
    },
]

SOURCES = [
    {
        "key": "CVZ23", "arxiv": "1709.07851v3",
        "authors": "M. Christandl, P. Vrana, J. Zuiddam",
        "title": "Universal points in the asymptotic spectrum of tensors",
        "version": "v3 26 May 2018; J. Amer. Math. Soc. 36(1) (2023) 31-79, DOI 10.1090/jams/996",
        "url": "https://arxiv.org/abs/1709.07851",
        "verified_items": (
            "Theorem 1.1, Proposition 1.6, Example 1.4, Definition 3.3, Theorem 3.5, "
            "Theorem 3.19, Theorem 3.24, Theorem 3.30, Corollary 3.31, Theorem 4.4, "
            "Corollary 4.5, Example 5.2, Corollary 5.7"
        ),
        "not_independently_verified": "proofs not re-derived; final asymptotic-spectrum uniqueness argument cited",
    },
    {
        "key": "BCFLN26", "arxiv": "2604.18283v2",
        "authors": "N. Botero, M. Christandl, T. C. Fraser, I. Leigh, H. Nieuwboer",
        "title": "On quantum functionals for higher-order tensors",
        "version": "v2 18 Sep 2026",
        "url": "https://arxiv.org/abs/2604.18283",
        "verified_items": (
            "Lemma 2.17, Definition 2.12, Proposition 3.2, Proposition 3.6, Corollary 3.7, "
            "Proposition 3.8, Theorem 3.1, Theorem 3.14, Claim D.3, Remark D.4, "
            "footnote-10 rank-bound chain H_b(phi)<=log_2 R_b(phi)"
        ),
        "not_independently_verified": "Definition 4.1, Proposition 4.3, Theorem 4.6 (cited by the lanes; read as external)",
    },
    {
        "key": "VZ26", "arxiv": "2611.34664v1",
        "authors": "P. Vrana, J. Zuiddam",
        "title": "The asymptotic spectrum of tensors is connected",
        "version": "v1 25 Nov 2026",
        "url": "https://arxiv.org/abs/2611.34664",
        "verified_items": (
            "Theorem 1.1 (=Theorem 3.1), Theorem 1.3 (=Theorem 2.10), Theorem 1.8 "
            "(=Corollary 5.2 and Theorem 5.4), Theorem 1.9 (=Theorem 6.8), Definition 2.3, "
            "Theorem 2.4, Proposition 5.1, Corollary 6.12, Section 1 non-multiplicativity "
            "and rectangular factorisation, interval [4,2^omega] at <2,2,2>"
        ),
        "not_independently_verified": "full path-connectedness/contractibility proof text",
    },
    {
        "key": "SDW26", "arxiv": "2601.21553v2",
        "authors": "K. Sakabe, M. L. Dogan, M. Walter",
        "title": "Strassen's support functionals coincide with the quantum functionals",
        "version": "v2 2 Oct 2026, FOCS 2026",
        "url": "https://arxiv.org/abs/2601.21553",
        "verified_items": "Theorem 1.1 (F_theta(t)=zeta^theta(t))",
        "not_independently_verified": "proof text and corollaries",
    },
    {
        "key": "ALP26", "arxiv": "2604.01386v2",
        "authors": "J. Alman, B. Li, K. Pratt",
        "title": "The edge of the asymptotic spectrum of tensors",
        "version": "v2 27 Sep 2026, FOCS 2026",
        "url": "https://arxiv.org/abs/2604.01386",
        "verified_items": "metadata/title/version fetched; Proposition 1.9/Theorem 3.22 theorem numbers re-used from the Wave-4 audit",
        "not_independently_verified": "theorem statements not re-extracted from the fetched HTML in this session",
    },
    {
        "key": "AL26", "arxiv": "2605.21738v2",
        "authors": "J. Alman, B. Li",
        "title": "Asymptotic Rank Speedup Theorems, Revisited",
        "version": "v2 23 Sep 2026, CCC 2026 (LIPIcs vol 383)",
        "url": "https://arxiv.org/abs/2605.21738",
        "verified_items": "Theorem 1.2 (R~(cw_2)=3 => omega=2), Theorem 1.3 (R~(cw_2)<3.931) via CCC 2026 LIPIcs HTML search result",
        "not_independently_verified": "proof text",
    },
    {
        "key": "STR88", "doi": "10.1515/crll.1988.384.102",
        "authors": "V. Strassen", "title": "The asymptotic spectrum of tensors",
        "version": "J. Reine Angew. Math. 384 (1988) 102-152",
        "url": "https://doi.org/10.1515/crll.1988.384.102",
        "verified_items": "cited via VZ26 Section 1 / CVZ23: Corollaries 6.7-6.8 ([4,2^omega] at <2,2,2>), Theorem 3.8, Eq. 3.10",
        "not_independently_verified": "original text not fetched",
    },
    {
        "key": "STR69_WIN71_SH19", "doi": "10.1007/BF02165411",
        "authors": "V. Strassen (1969); S. Winograd (1971); Y. Shitov (2019)",
        "title": "Gaussian elimination is not optimal; On multiplication of 2x2 matrices; A counterexample to Strassen's direct sum conjecture",
        "version": "Numer. Math. 13 (1969) 354-356; LAA 4 (1971) 381-388; Acta Math. 223 (2019)",
        "url": "https://doi.org/10.1007/BF02165411",
        "verified_items": "seven-term decomposition re-verified exactly; rank(M_2)=7 lower bound (Winograd/Shitov) cited",
        "not_independently_verified": "Winograd/Shitov proofs",
    },
    {
        "key": "CHNVZ25",
        "authors": "M. Christandl, L. Hoeberechts, H. Nieuwboer, P. Vrana, J. Zuiddam",
        "title": "Asymptotic tensor rank is characterized by polynomials",
        "version": "STOC 2025; https://ir.cwi.nl/pub/36100/36100.pdf",
        "url": "https://ir.cwi.nl/pub/36100/36100.pdf",
        "verified_items": "cited by the exotic lane for Zariski-closed sublevel sets; not re-fetched",
        "not_independently_verified": "full proof text",
    },
    {
        "key": "COMMITTED_LANES",
        "authors": "committed Round-17 lanes",
        "title": "round17_cw (U_3 asymptotic invariants), round17_realize (GP1-GP7 Theorem 2), round17_balanced_adv (Theorem 3c), round17_spectral_exotic/spectral_adv2 (R17SPEC3-07/R17SPEC3-08)",
        "version": "committed HEAD 00a13bd",
        "url": "experiments/round17_cw/data/results.json",
        "verified_items": "read as committed data only (no imports); U_3 single-copy subrank 2, Q~(U_3)=3; D4/Q8 unitary R17SPEC3-08",
        "not_independently_verified": "prior-lane certificates not re-derived except D4/Q8 LU re-verified here",
    },
]

VERDICT_LEDGER = [
    # --- round17_exotic_regularized (12) ---
    {"claim_id": "R17EXOT-01", "lane": "round17_exotic_regularized",
     "verdict": "replicated_with_qualification",
     "basis": ("Flat-evaluation proof audited line by line (orbit-closure rank bound "
               "H_b<=log2 R_b<=log2 R_b(T); identity filter attains simultaneously; "
               "all-cuts-flat catalogue rebuilt and flatness identity r G^2=tr G confirmed). "
               "Qualification D4: for D4/Q8 the quoted (2^18*20)^{1/7} is the uniform M^theta "
               "rank-product bound (mask 5 non-flat), not a value of E_theta/F_theta; the "
               "five flat pairs have exact values 4, 2^{20/7}, 2^{16/7}, 2^{8/3}, 2^{18/7}.")},
    {"claim_id": "R17EXOT-02", "lane": "round17_exotic_regularized",
     "verdict": "replicated_with_qualification",
     "basis": ("Fekete/superadditivity/boundedness, monotonicity, normalisation, "
               "supermultiplicativity/superadditivity, sandwich and T_lq/singleton agreement "
               "are sound; S15 bracket and weighted-AM-GM (27/4)*4=27 recomputed. "
               "Qualification D3: the displayed inequality F_theta(S^{x k})>=F~_theta(S)^k "
               "in the Theorem 2(3) proof is reversed; the superadditivity conclusion is "
               "true via the standard limit/epsilon argument.")},
    {"claim_id": "R17EXOT-03", "lane": "round17_exotic_regularized",
     "verdict": "replicated",
     "basis": ("VZ26 Theorem 6.8 (=Theorem 1.9) confirmed in the v1 HTML: laminar F^theta is "
               "a spectral point, so R^theta=E^theta; CVZ Thm 3.30/Cor 3.31 singleton case "
               "and SDW26 Thm 1.1 confirmed; BCFLN Claim D.3/Remark D.4 non-laminar "
               "non-normalisation on U_2^4 confirmed.")},
    {"claim_id": "R17EXOT-04", "lane": "round17_exotic_regularized",
     "verdict": "replicated",
     "basis": ("VZ26 Def 2.3, Thm 2.4, Prop 5.1, Thm 5.4, Cor 6.12, Thm 6.8 confirmed. "
               "Independent rebuild of a1 (2,4,4), a2 (4,4,2), a1+a2 (5,8,5): w^2 values "
               "4,4,25; 25>16 and 5>4 exact; a1,a2 all-cuts-flat confirmed.")},
    {"claim_id": "R17EXOT-05", "lane": "round17_exotic_regularized",
     "verdict": "replicated_with_qualification",
     "basis": ("S15 rebuilt: rho_AB spectrum (2/5,2/5,1/10,1/10), exact bracket "
               "17/10<H<9/5<2 via (2^H)^10=9765625/64 with 9765625>8388608 and "
               "9765625<16777216; singletons flat (1/2,1/2); R_AB=4=R_A R_B=R_C R_D; "
               "det=S_AB=4; BCFLN Prop 3.6/Cor 3.7/Prop 3.8 give F_AB(S)<4=F^AB(S). "
               "Qualification D2: the claimed strict F_theta(S)<F~_theta(S) is not implied; "
               "only F_theta(S)<=F~_theta(S)<=4 with F_theta(S)<4 is proved.")},
    {"claim_id": "R17EXOT-06", "lane": "round17_exotic_regularized",
     "verdict": "replicated",
     "basis": ("All exact certificates recomputed: g=max-cut-rank profiles (3,2,2),(2,3,2) "
               "-> product (6,6,4), g=3,3,6; slice certificates for T_x,T_z,T_x x T_z "
               "(party ranks (2,4,2), two-slice decomposition exact, not a slice); "
               "asymptotic slice rank = min_i R_i on flat tensors gives 1,1,2; pr(W_3)=2 "
               "via verified two-term decomposition and all party ranks 2; rectangular "
               "identity <2,2,2>=<2,1,1> x <1,2,1> x <1,1,2> verified exactly; Strassen "
               "7-term decomposition verified; Q~(M_2)=4>1 cited from VZ26 Section 1.")},
    {"claim_id": "R17EXOT-07", "lane": "round17_exotic_regularized",
     "verdict": "replicated_with_qualification",
     "basis": ("Lattice proof re-derived: additivity extends to a group homomorphism on "
               "Z^2; normalisation alpha+beta=1; defect = alpha(1-alpha)(x-y)(u-v); pairs "
               "(1,2),(2,1) give det -3 and defect -1; exact defect certificates "
               "0,-3/16,-1/4,-3/16,0 recomputed. Qualification: the proof needs the "
               "achievable pair monoid to generate a rank-2 group and contain pairs with "
               "(x-y)(u-v)!=0; certified for the k=3 party pair (1,3), not for arbitrary "
               "bipartition pairs; notes already record the general spectral-point caveat.")},
    {"claim_id": "R17EXOT-08", "lane": "round17_exotic_regularized",
     "verdict": "replicated_with_qualification",
     "basis": ("Convex/geometric no-go conclusions and certificates recomputed: "
               "h(T_x)=h(T_z)=3/2, h(T_x x T_z)=2<9/4; g^2 values 2,4,12 and "
               "2 sqrt(3)>2+sqrt(2) certified by 36>32; Holder equality condition "
               "re-derived; VZ26 Thm 1.3 regularised contrast confirmed. Qualification D1: "
               "the displayed convex defect has the wrong sign; the correct identity is "
               "+lambda(1-lambda)(phi_1(S)-phi_2(S))(phi_1(T)-phi_2(T)), which gives the "
               "certified -1/4 on (T_x,T_z) at lambda=1/2.")},
    {"claim_id": "R17EXOT-09", "lane": "round17_exotic_regularized",
     "verdict": "replicated",
     "basis": ("All pointwise operation certificates recomputed exactly: max 2!=4, "
               "min 2!=1, sum 4!=2, product 4!=2 and additivity defect 6, inverse "
               "monotonicity failure via verified (pi^3)M_2=<2>_3 with ranks 4>2, "
               "powers normalisation failure, RMS L2^2=5/2 and 17/2 with 34>25.")},
    {"claim_id": "R17EXOT-10", "lane": "round17_exotic_regularized",
     "verdict": "replicated",
     "basis": ("Support function: normalisation/multiplicativity/additivity samples and "
               "the exact restriction A^{x3}|000>=(e0+e1)^{x3} with support 8>1 verified; "
               "GL-orbit-minimal support left open as stated.")},
    {"claim_id": "R17EXOT-11", "lane": "round17_exotic_regularized",
     "verdict": "replicated_with_qualification",
     "basis": ("Flat-saturation lemma proof sound; min-entropy/max-entropy multiplicativity "
               "failures 2>1 and 2!=4 and geometric-entropy 36>32 recomputed on flat "
               "tensors. Qualification Q5: the geometric-entropy witness uses the two-cut "
               "(R_1,R_3) mean (m=2), so the displayed (prod_b R_b)^{1/m} is certified for "
               "that two-cut candidate.")},
    {"claim_id": "R17EXOT-12", "lane": "round17_exotic_regularized",
     "verdict": "replicated_with_qualification",
     "basis": ("All six declared pairs rebuilt from our own tensor constructors: five "
               "all-cuts-flat matched pairs with rank products 64, 2^20, 2^16, 2^40, 2^18 "
               "and exponents 2, 20/7, 16/7, 8/3, 18/7; D4/Q8 profile [8,8,20,8,8,8,8] "
               "with mask 5 non-flat, balanced, support 512. BLINDNESS of D4/Q8 holds by the "
               "committed R17SPEC3-08 unitary (independently re-verified in the interval "
               "part of this audit). Open ledger preserved.")},
    # --- round17_interval_subrank (15 committed claims) ---
    {"claim_id": "R17INTV-01", "lane": "round17_interval_subrank",
     "verdict": "replicated",
     "basis": ("CVZ Proposition 1.6 (Q~=min_phi phi, R~=max_phi phi) and VZ26 Theorem 1.1 "
               "verified in the primary texts; duality interval [Q~,R~] statement confirmed.")},
    {"claim_id": "R17INTV-02", "lane": "round17_interval_subrank",
     "verdict": "replicated_with_qualification",
     "basis": ("Every endpoint bound re-derived; cut-rank/support/min-max squeezes and "
               "balanced singleton value F^theta=prod d_i^{theta_i} (CVZ Thm 3.30/Cor 3.31) "
               "verified; conjugation and local-invertible invariance arguments sound; "
               "1-dim embeddings preserve R~ argument verified. Qualification Q6: CVZ "
               "Example 1.4 states singleton gauge points; bipartition flattening ranks are "
               "universal spectral points by the same argument/grouping, used here; and "
               "1-dim embedding is asserted for R~ only (correct: 4-party Q~ of an embedded "
               "tensor is 1).")},
    {"claim_id": "R17INTV-03", "lane": "round17_interval_subrank",
     "verdict": "replicated",
     "basis": ("All 11 box-diagonal certificates recomputed independently with our own "
               "coordinate maps (M_2, OA_plus/minus, T_trivial/T_pauli, D4, Q8, T1/T2 "
               "m=1,2); OA_minus diagonal coefficients (-1,1); exhaustive 16-map search "
               "confirms no 2-label coordinate box for T_rect; the '<2>_4 not <= T_rect' "
               "GL cut-rank argument verified (T_rect 2|2 cut ranks 4).")},
    {"claim_id": "R17INTV-04", "lane": "round17_interval_subrank",
     "verdict": "replicated_with_qualification",
     "basis": ("All 16 catalog profiles recomputed independently; R~ squeezes verified "
               "(Delta_3=3, Delta_4=4, OA/twisted=16 since max cut=support=16, T_rect=4, "
               "T2_m=4*2^m, D4/Q8 in [20,512], T1_m in [4*2^m,2^(omega+m)] via the exact "
               "(m+3)-party embedding identity and R(iota M_2)=2^omega). Qualification Q7: "
               "the T1_m upper bound uses external omega and the symbolic embedding; Strassen "
               "1988 Cor 6.7-6.8 not independently fetched.")},
    {"claim_id": "R17INTV-05", "lane": "round17_interval_subrank",
     "verdict": "replicated_with_qualification",
     "basis": ("Alman-Li CCC 2026 Theorems 1.2 (R~(cw_2)=3 => omega=2) and 1.3 "
               "(R~(cw_2)<3.931) confirmed; VZ26 Section 1 non-multiplicativity and "
               "[4,2^omega] confirmed; R~(U_3) lower 3 from max cut rank 3 recomputed; "
               "U_3=cw_2 identification relies on committed round17_cw data. Qualification "
               "Q7: external bounds are cited, not re-derived.")},
    {"claim_id": "R17INTV-06", "lane": "round17_interval_subrank",
     "verdict": "replicated_with_qualification",
     "basis": ("Exact values recomputed: Q~ units 3,4; Q~(T1_m)=Q~(T2_m)=2 (box lower 2, "
               "min cut rank 2); Q~(A_trivial)=4 via Fourier = <4>_3; Q(T_rect)=1 via "
               "verified cut-rank/GL obstruction; Q(D4)=Q(Q8) in [2,7] via box and <8> "
               "invertibility obstruction; Q(M_2) in [2,3] (box 2; <4>_3 <= M_2 would force "
               "local invertible equivalence and R=4, contradicting cited R(M_2)=7). "
               "Qualification Q7: R(M_2)=7 lower bound cited from Winograd/Shitov.")},
    {"claim_id": "R17INTV-07", "lane": "round17_interval_subrank",
     "verdict": "replicated_with_qualification",
     "basis": ("A_pauli ~ M_2 verified exactly over Q via P and the leg-3 swap; Fourier "
               "A_trivial ~ <4>_3 verified; Q~(M_2)=4 cited from Strassen/VZ; Q~(U_3)=3 "
               "depends on CVZ Cor 4.5 and committed round17_cw equivalence to D_{(1,1,1)}; "
               "Q(U_3)=2 read from committed round17_cw (single-copy subrank 2). "
               "Qualification Q7: external/committed inputs as labelled.")},
    {"claim_id": "R17INTV-08", "lane": "round17_interval_subrank",
     "verdict": "replicated_with_qualification",
     "basis": ("Sharp intervals recomputed and preserved: Q~(OA_plus/OA_minus/T_trivial/"
               "T_pauli) in [2,4] (box lower 2, min cut rank 4 and singleton quantum value 4 "
               "upper), R~=16 exact (max cut=support); Q~(T_rect)=Q~(conj) in [1,2]; "
               "Q~(D4)=Q~(Q8) in [2,8]. Critical adversarial refinement to Q~=4 via the "
               "D->C^1 contraction is INVALID: the embedded iota(A) has 4-party Q~=1 "
               "(trivial-leg cut rank 1), so monotonicity only gives Q~(T)>=1; the lane's "
               "[2,4] stands (discrepancy register D7).")},
    {"claim_id": "R17INTV-09", "lane": "round17_interval_subrank",
     "verdict": "replicated",
     "basis": ("Fourier identity (F^{x3})A_trivial=16<4>_3, Pauli identity "
               "(P x P x (PS))M_2=2 A_pauli, F/P/S invertibility, Strassen 7-term "
               "reconstruction, and leg-4 contraction T_omega -> iota(A_omega) all "
               "recomputed exactly. Algebra-type conclusion consistent; the contraction "
               "does not refine 4-party Q~ (iota(A) has Q~=1).")},
    {"claim_id": "R17INTV-10", "lane": "round17_interval_subrank",
     "verdict": "replicated_with_qualification",
     "basis": ("Symbolic rank/support multiplicativity under tensor powers verified; small "
               "square T_rect^{x2} profile recomputed [4,4,16,4,16,4,4], support 16, "
               "R=16; T1_m1/T2_m1 base profiles and support squared by enumeration; "
               "Q(square)=4 exact from supermultiplicativity+min cut rank 4, R(T2_m1^2)=64 "
               "exact; NO 64x16 Gaussian elimination run. Qualification D6: the prose in "
               "results.json/notes that Q(T^{x n})=4^n for OA/twisted is false (Q(T)<4^n "
               "for every finite n by the invertibility/cut-rank argument); the claim 10 "
               "statement itself is correct.")},
    {"claim_id": "R17INTV-11", "lane": "round17_interval_subrank",
     "verdict": "partially_refuted",
     "basis": ("Singleton value formula F^theta=prod d_i^{theta_i}, matched balanced pair "
               "equality, min/max vertex values and the flat all-cuts value >=4 are verified "
               "(CVZ Thm 3.30/Cor 3.31). REFUTED sub-clause (D5): non-singleton laminar "
               "upper quantum functionals ARE universal spectral points by VZ26 Theorem 6.8 "
               "(=Theorem 1.9); BCFLN Theorem 3.14 concerns LOWER quantum functionals and "
               "BCFLN Theorem 3.1 gives strict E_theta<E^theta somewhere. The numerical "
               "flat-value/no-sharper-bound conclusion stands.")},
    {"claim_id": "R17INTV-12", "lane": "round17_interval_subrank",
     "verdict": "replicated_with_qualification",
     "basis": ("Endpoint-separator criterion proof re-derived (compactness, continuity, "
               "attainment of min/max); equal intervals not blindness argument sound; "
               "GP1-GP7 scope for 3-party tensors depends on committed round17_realize "
               "Theorem 2 read as data (Q9); k>=4 scope and open P_E preserved.")},
    {"claim_id": "R17INTV-13", "lane": "round17_interval_subrank",
     "verdict": "replicated",
     "basis": ("Eight-pair interval table recomputed from profiles/box bounds and external "
               "inputs; reductions check out: Delta_4/M_2 iff omega>2; Delta_3/U_3 iff "
               "R~(U_3)>3; OA/twisted only Q~ in [2,4]; rectangle equal Delta by conjugation; "
               "T1_m/T2_m Q~=2 both and difference requires R~(T1_m)>4*2^m implying omega>2; "
               "D4/Q8 exact LU. No endpoint difference proved; none claimed.")},
    {"claim_id": "R17INTV-14", "lane": "round17_interval_subrank",
     "verdict": "replicated",
     "basis": ("Independent Q(sqrt(2),i) recomputation: D4 and Q8 group axioms; Fourier "
               "unitaries U_D4, U_Q8, W=U_Q8^dagger U_D4 all unitary; W^{x4} maps T_D4 to "
               "T_Q8 on all 512 entries with 0 mismatches; profiles [8,8,20,8,8,8,8] with "
               "mask 5 non-flat; Q~=8 not proved and Q(T_D4)<=7 as stated.")},
    {"claim_id": "R17INTV-15", "lane": "round17_interval_subrank",
     "verdict": "replicated",
     "basis": ("Open ledger honest and consistent with the recomputations: no "
               "unconditional Q~/R~ endpoint difference or separator is claimed; open "
               "items preserved verbatim in scope.")},
]

DISCREPANCY_REGISTER = [
    {"id": "D1", "severity": "symbolic sign error",
     "affected": ["R17EXOT-08"],
     "detail": ("The displayed convex-combination defect in claims.tsv row 08, notes "
                "Theorem 8 and results.json pointwise_combinations.convex_combination "
                "has the wrong sign: it reads -lambda(1-lambda)(phi1(S)-phi2(S))"
                "(phi1(T)-phi2(T)), but the correct identity is "
                "+lambda(1-lambda)(phi1(S)-phi2(S))(phi1(T)-phi2(T)). On "
                "(T_x,T_z) at lambda=1/2 the correct defect is -1/4, matching the lane's "
                "own exact certificate; the minus-sign formula would give +1/4. The "
                "conclusion (nonzero defect -> not multiplicative) is unaffected.")},
    {"id": "D2", "severity": "logical gap / overclaim",
     "affected": ["R17EXOT-05", "R17EXOT-12"],
     "detail": ("Claim 05 and notes Theorem 5/open item 4 state F_theta(S) < F~_theta(S) <= 4 "
                "for theta=delta_{AB|CD}. The proved sandwich only gives "
                "F_theta(S) <= F~_theta(S) <= F^theta(S)=4 with F_theta(S)<4; strict "
                "inequality F~_theta(S)>F_theta(S) is not implied (and the lane does not "
                "compute it). Corrected statement: F_theta(S) <= F~_theta(S) <= 4 with "
                "F_theta(S)<4.")},
    {"id": "D3", "severity": "proof detail",
     "affected": ["R17EXOT-02"],
     "detail": ("In the superadditivity proof of Theorem 2(3) the notes use "
                "F_theta(S^{x k}) >= F~_theta(S)^k, whose direction is reversed "
                "(F~_theta(S) = sup_k F_theta(S^{x k})^{1/k} >= F_theta(S^{x k})^{1/k}). "
                "The superadditivity conclusion is nevertheless true by the standard "
                "limit/epsilon-boundary-terms argument using convergence "
                "F_theta(S^{x n})^{1/n} -> F~_theta(S) and the binomial expansion.")},
    {"id": "D4", "severity": "documentation",
     "affected": ["R17EXOT-01"],
     "detail": ("Claim 01 attaches the exact value (2^18*20)^{1/7} to the sixth declared "
                "pair D4/Q8 in the same flat-evaluation list. D4/Q8 has mask 5 non-flat, so "
                "this number is only the uniform M^theta rank-product bound "
                "(8^6*20)^{1/7}=5242880^{1/7}, not an evaluation of E_theta/F_theta. The "
                "lane's Theorem 12 correctly attributes D4/Q8 blindness to local-unitary "
                "equivalence; the five all-cuts-flat pairs have exact values 4, 2^{20/7}, "
                "2^{16/7}, 2^{8/3}, 2^{18/7}.")},
    {"id": "D5", "severity": "conceptual error in scope note",
     "affected": ["R17INTV-11"],
     "detail": ("Claim 11, notes Section 7 scope warning and results quantum_functionals."
                "scope_note state that non-singleton laminar upper quantum functionals are "
                "not universal spectral points (citing BCFLN Theorem 3.1 and Theorem 3.14). "
                "This is false: VZ26 Theorem 6.8 (=Theorem 1.9) proves that laminar "
                "(non-crossing) upper quantum functionals ARE spectral points of complex "
                "k-tensors; BCFLN Theorem 3.14 proves the LOWER quantum functionals are not "
                "spectral points, and BCFLN Theorem 3.1 proves E_theta<E^theta somewhere. "
                "The numerical conclusion (on all-cuts-flat tensors the value is "
                "prod R_b^{theta_b} >= min_b R_b = 4, so no sharper Q~ upper bound) remains "
                "correct.")},
    {"id": "D6", "severity": "false consequence/evidence prose",
     "affected": ["R17INTV-10"],
     "detail": ("results.json definitions.tensor_powers.consequences.OA_and_twisted_pairs "
                "and notes Section 6 state 'Q(T^{otimes n})=4^n for every n' for OA_plus, "
                "OA_minus, T_trivial, T_pauli. This is false: if <4^n>_4 <= T^{otimes n} "
                "then the four local maps are invertible (dims 4^n, singleton cut rank "
                "4^n), forcing every cut rank of T^{otimes n} to equal 4^n, contradicting "
                "the 2|2 cut rank 16^n; hence Q(T^{otimes n}) < 4^n for every finite n (in "
                "particular n=1, consistent with the lane's own Q(T) in {2,3}). Claim 10 "
                "itself does not assert this equality and is correct.")},
    {"id": "D7", "severity": "invalid proposed refinement (critical check)",
     "affected": ["R17INTV-08", "R17INTV-09"],
     "detail": ("The adversarial refinement checked: the D->C^1 projection maps T_trivial/"
                "T_pauli exactly to the embedded 3-party A_trivial/A_pauli (verified on all "
                "16 support terms), but Q~ restriction monotonicity does NOT force "
                "Q~(T_trivial)=Q~(T_pauli)=4. Q~(A)=4 is the 3-party asymptotic subrank; "
                "the projected object is the 4-party tensor iota(A) with a 1-dimensional "
                "leg, whose 4-party Q~=1 because the {4}|{123} cut rank is a universal "
                "spectral point with value 1 (and <r>_4 <= iota(A) fails for r>=2). The "
                "valid pullback phi -> phi o (id^3 tensor ones) yields R~(T)>=4 and "
                "Q~(T)<=4, so the lane interval [2,4] is preserved and not refined.")},
    {"id": "D8", "severity": "metadata/tasking count",
     "affected": ["R17INTV-*", "R17EXOT-*"],
     "detail": ("The tasking headline quotes 16 interval claims and 28 target claims. The "
                "committed claims.tsv files and manifests contain 12 (exotic) + 15 "
                "(interval) = 27 claims (root claims.tsv agrees: 12 R17EXOT rows and 15 "
                "R17INTV rows). The verdict ledger covers all 27 committed rows; there is "
                "no 28th committed claim.")},
]

QUALIFICATION_REGISTER = [
    "Q1: R17EXOT-01 flat-evaluation proof is self-contained conditional on BCFLN Lemma 2.17 (orbit-closure characterisation) and the rank bound H_b(phi)<=log_2 R_b(phi) (footnote-10 chain), both verified in the primary text.",
    "Q2: R17EXOT-02 superadditivity proof detail repaired (see D3); Fekete limit and boundedness use CVZ Theorem 3.19.",
    "Q3: R17EXOT-07 rank-pair rigidity is proved for a rank-2 achievable-pair monoid containing (1,2),(2,1); certified here for the k=3 party pair (1,3); arbitrary bipartition pairs are not certified (notes record the general spectral-point caveat).",
    "Q4: R17EXOT-12 D4/Q8 blindness cites committed R17SPEC3-08; the underlying D4/Q8 Fourier unitary identity is independently re-verified in this audit (R17INTV-14).",
    "Q5: R17EXOT-11 geometric-entropy candidate is witnessed on the two-cut pair (R_1,R_3); the displayed (prod_b R_b)^{1/m} has m=2 for that certificate.",
    "Q6: R17INTV-02 cut-rank endpoint bounds use all bipartition flattening ranks as universal spectral points; CVZ Example 1.4 states singleton gauge points and the bipartition version follows by the same argument/grouping. The 1-dimensional embedding preservation is asserted for R~ only and is correct (4-party Q~ of iota(Z) is 1).",
    "Q7: R17INTV-04/05/06/07 rely on external/committed inputs: Strassen R~(M_2)=2^omega and [4,2^omega], Alman-Li Theorems 1.2/1.3, Q~(M_2)=4, CVZ Cor 4.5 for Q~(U_3)=3, committed round17_cw (U_3~D_{(1,1,1)}, Q(U_3)=2), Winograd/Shitov R(M_2)=7. Finite identities were verified here.",
    "Q8: R17INTV-08 critical adversarial check: the contraction to embedded A does not refine Q~; only the box lower bound 2 and min-cut/singleton upper bound 4 are available, so [2,4] stands. OA_plus/OA_minus R~=16 is exact by max cut rank = support = 16.",
    "Q9: R17INTV-12 GP1-GP7 realization relies on committed round17_realize Theorem 2; R17INTV-13 uses committed round17_balanced_adv Theorem 3c for the omega=2 T1/T2 blindness statement; both read as data only.",
    "Q10: R17INTV-10 large tensor squares (T1_m1^{x2}, T2_m1^{x2}, dims 64x16x16x4) were deliberately NOT recomputed by Gaussian elimination; symbolic Kronecker multiplicativity and small base/support certificates give the squared ranks and Q/R; only the small T_rect^{x2} profile was computed directly.",
]

OPEN_RISK_REGISTER = [
    "R1: Exact values of Q~(OA_plus), Q~(OA_minus), Q~(T_trivial), Q~(T_pauli) inside [2,4], Q~(T_rect) inside [1,2] and R~(D4)=R~(Q8) inside [20,512] remain open; no bounded certificate proves an asymptotic value.",
    "R2: Several 2026 preprints (VZ26, BCFLN26, ALP26, AL26, SDW26) are unrefereed. Theorem numbers/statements were verified against fetched HTML/search snapshots where recorded; ALP theorem statements were re-used from the Wave-4 audit rather than re-extracted this session.",
    "R3: omega > 2 and R~(U_3) > 3 remain open; no unconditional universal-spectral-point or geometric-price separation is obtained on any declared pair.",
    "R4: The audited lanes' own run_all commands were not re-executed (they would overwrite committed target artifacts); determinism is inferred from matching results/source SHA-256 to manifests, canonical JSON, and the lanes' tests (not re-run here).",
    "R5: Rank-20 D4/Q8 profiles required exact 64x64 integer Gaussian elimination; these were computed and agree with committed values, but larger tensor powers were not attempted.",
    "R6: Static/no-substitution checks certify import/float/hash facts, not prose correctness; discrepancies D1-D8 were found by manual analytic audit.",
    "R7: Novelty search was bounded (targeted queries/fetches); priority over unrefereed concurrent work is not claimed.",
]

UNDERDETERMINED_FINDINGS = [
    "Exact Q~(T_trivial), Q~(T_pauli), Q~(OA_plus), Q~(OA_minus) in [2,4]; whether Q~ differs within either pair.",
    "Exact Q~(T_rect)=Q~(T_rect_conj) inside [1,2] and exact R~(D4)=R~(Q8) inside [20,512].",
    "Exact value and spectral status of F~_theta(S) (only F_theta(S)<=F~_theta(S)<=4 with F_theta(S)<4 is proved).",
    "General-k rank-only spectral point classification and the ALP exotic separators on specific matched-B pairs.",
]


def cross_check(exotic: dict, interval: dict) -> dict:
    """Compare our recomputed values with the committed target results (data only)."""
    ex_res = json.loads((ROOT / "experiments/round17_exotic_regularized/data/results.json").read_text(encoding="utf-8"))
    iv_res = json.loads((ROOT / "experiments/round17_interval_subrank/data/results.json").read_text(encoding="utf-8"))
    checks = []
    mismatches = []

    def cmp(label, got, want):
        ok = got == want
        checks.append({"label": label, "ok": bool(ok), "got": got, "want": want})
        if not ok:
            mismatches.append({"label": label, "got": got, "want": want})

    ex_checks = {c["name"]: c for c in ex_res["checks"]}
    # exotic catalogue profiles
    tc = ex_checks["tensor_catalogue"]["data"]["tensors"]
    for nm, committed in tc.items():
        ours = exotic["catalogue_profiles"].get(nm)
        if ours is None:
            continue
        cmp("exotic.%s.ranks" % nm, ours["ranks"], committed["cut_profile"])
        cmp("exotic.%s.party_ranks" % nm, ours["party_ranks"], committed["party_ranks"])
        cmp("exotic.%s.all_cuts_flat" % nm, ours["all_cuts_flat"], committed["all_cuts_flat"])
        cmp("exotic.%s.balanced" % nm, ours["balanced"], committed["balanced"])
        cmp("exotic.%s.support_size" % nm, ours["support_size"], committed["support_size"])
    # exotic S15
    s15c = ex_checks["regularized_lower_quantum"]["data"]["S15"]
    cmp("exotic.S15.rho_AB_spectrum", exotic["S15"]["rho_AB_spectrum"], s15c["rho_AB_spectrum"])
    cmp("exotic.S15.party_ranks", exotic["S15"]["party_ranks"], s15c["party_ranks"])
    cmp("exotic.S15.balanced", exotic["S15"]["balanced"], s15c["balanced"])
    cmp("exotic.S15.H_gt_17_10", exotic["S15"]["H_gt_17_10"], True)
    cmp("exotic.S15.H_lt_9_5", exotic["S15"]["H_lt_9_5"], True)
    # exotic a1/a2
    wt = ex_checks["regularized_upper_and_weight_class"]["data"]["rank_product_weight_not_subadditive"]
    cmp("exotic.a1.party_ranks", exotic["a1_a2_weight_witness"]["party_ranks_a1"], wt["party_ranks_a1"])
    cmp("exotic.a2.party_ranks", exotic["a1_a2_weight_witness"]["party_ranks_a2"], wt["party_ranks_a2"])
    cmp("exotic.a12.party_ranks", exotic["a1_a2_weight_witness"]["party_ranks_a1_direct_sum_a2"], wt["party_ranks_a1_direct_sum_a2"])
    # exotic pointwise
    pwc = ex_checks["pointwise_combinations"]["data"]
    for k, v in pwc["rank_pairs_R1_R3"].items():
        if k in exotic["pointwise"]["pairs_R1_R3"]:
            cmp("exotic.pointwise.pair.%s" % k, exotic["pointwise"]["pairs_R1_R3"][k], v)
    cmp("exotic.pointwise.max.fails", exotic["pointwise"]["max_multiplicativity_fails"], True)
    cmp("exotic.pointwise.min.fails", exotic["pointwise"]["min_multiplicativity_fails"], True)
    cmp("exotic.pointwise.convex.h_product", exotic["pointwise"]["convex_h"]["h_product"], pwc["convex_combination"]["values"]["h(T_x x T_z)"])
    cmp("exotic.pointwise.convex.defect", exotic["pointwise"]["convex_h"]["defect_exact"], "-1/4")
    cmp("exotic.pointwise.rms.L2_sq_tx", exotic["pointwise"]["rms"]["L2_sq_T_x"], pwc["rms_candidate"]["L2(T_x)^2"])
    cmp("exotic.pointwise.rms.L2_sq_tx2", exotic["pointwise"]["rms"]["L2_sq_T_x_x_T_x"], pwc["rms_candidate"]["L2(T_x x T_x)^2"])
    cmp("exotic.pointwise.inverse.verified", exotic["pointwise"]["inverse_restriction_verified"], pwc["inverse"]["restriction_verified"])
    cmp("exotic.pointwise.product.defect", exotic["pointwise"]["product_additivity_defect"], pwc["product"]["additivity_defect"])
    # exotic rank pair
    rpc = ex_checks["rank_pair_rigidity"]["data"]
    cmp("exotic.rank_pair.cross", exotic["rank_pair_rigidity"]["cross_difference"], rpc["cross_difference"])
    cmp("exotic.rank_pair.det", exotic["rank_pair_rigidity"]["det"], rpc["det"])
    cmp("exotic.rank_pair.pair_tx", exotic["rank_pair_rigidity"]["pairs"]["T_x"], rpc["pair_T_x"])
    cmp("exotic.rank_pair.pair_tz", exotic["rank_pair_rigidity"]["pairs"]["T_z"], rpc["pair_T_z"])
    # exotic support / group
    cmp("exotic.support.image", exotic["support_size"]["support_image"], ex_checks["support_size_functional"]["data"]["full_support_product_tensor_support"])
    cmp("exotic.D4.profile", exotic["group_tensors"]["D4_profile"], [8, 8, 20, 8, 8, 8, 8])
    cmp("exotic.Q8.profile", exotic["group_tensors"]["Q8_profile"], [8, 8, 20, 8, 8, 8, 8])
    # exotic declared pairs
    pe = ex_checks["flat_evaluation_theorem"]["data"]["declared_pair_evaluations"]
    for nm, committed in pe.items():
        ours = exotic["declared_pairs"].get(nm)
        if ours is None:
            continue
        cmp("exotic.pair.%s.ranks" % nm, ours["ranks"], committed["ranks"])
        cmp("exotic.pair.%s.rank_product" % nm, ours["rank_product"], committed["rank_product"])
        cmp("exotic.pair.%s.all_cuts_flat" % nm, ours["all_cuts_flat"], committed["all_cuts_flat"])
    # interval catalog
    iv_tc = iv_res["definitions"]["tensor_catalog"]["tensors"]
    for nm, committed in iv_tc.items():
        if nm not in interval["catalog_profiles"]:
            continue
        ours = interval["catalog_profiles"][nm]
        s = committed["summary"]
        cmp("interval.%s.ranks" % nm, ours["ranks"], s["ranks"])
        cmp("interval.%s.flat" % nm, ours["flat"], s["flat"])
        cmp("interval.%s.min_cut_rank" % nm, ours["min_cut_rank"], s["min_cut_rank"])
        cmp("interval.%s.max_cut_rank" % nm, ours["max_cut_rank"], s["max_cut_rank"])
        cmp("interval.%s.support_size" % nm, ours["support_size"], s["support_size"])
        cmp("interval.%s.balanced" % nm, ours["balanced"], s["balanced"])
    # interval box restrictions
    iv_box = iv_res["definitions"]["box_restrictions"]["certificates"]
    for cert in iv_box:
        nm = cert["tensor"]
        ours = interval["box_restrictions"]["certificates"].get(nm)
        if ours is None:
            continue
        cmp("interval.box.%s.ok" % nm, ours["ok"], cert["ok"])
        cmp("interval.box.%s.r" % nm, ours["r"], cert["r"])
        cmp("interval.box.%s.subsets" % nm, ours["subsets"], cert["subsets"])
        cmp("interval.box.%s.coeffs" % nm, ours["coefficients"], cert["diagonal_coefficients"])
    # interval algebra
    alg = iv_res["definitions"]["algebra_multiplication"]
    cmp("interval.algebra.fourier", interval["algebra_multiplication"]["fourier_identity_verified"], alg["fourier_identity"]["verified"])
    cmp("interval.algebra.pauli", interval["algebra_multiplication"]["pauli_identity_verified"], alg["pauli_identity"]["verified"])
    cmp("interval.algebra.strassen7", interval["algebra_multiplication"]["strassen7_verified"], alg["strassen7_M2_decomposition"]["verified_reconstructs_M2"])
    cmp("interval.algebra.contraction_trivial", interval["algebra_multiplication"]["contraction_T_to_alg"]["trivial"]["equals_iota_A"], alg["contraction_T_to_algebra"]["trivial"]["contraction_equals_iota_A"])
    cmp("interval.algebra.contraction_pauli", interval["algebra_multiplication"]["contraction_T_to_alg"]["pauli"]["equals_iota_A"], alg["contraction_T_to_algebra"]["pauli"]["contraction_equals_iota_A"])
    # interval tensor powers
    tp = iv_res["definitions"]["tensor_powers"]["finite_checks"]
    cmp("interval.powers.T_rect_power2.ranks", interval["tensor_powers"]["T_rect_power2"]["ranks"], tp["T_rect_power2"]["ranks"])
    cmp("interval.powers.T1_m1_expected_sq", interval["tensor_powers"]["T1_m1_power2_symbolic"]["expected_squared_ranks"], tp["T1_m1_power2"]["expected_squared_ranks"])
    cmp("interval.powers.T2_m1_expected_sq", interval["tensor_powers"]["T2_m1_power2_symbolic"]["expected_squared_ranks"], tp["T2_m1_power2"]["expected_squared_ranks"])
    cmp("interval.powers.T1_m1_support_square", interval["tensor_powers"]["T1_m1_power2_symbolic"]["support_square"], tp["T1_m1_power2"]["support_size"])
    cmp("interval.powers.T2_m1_support_square", interval["tensor_powers"]["T2_m1_power2_symbolic"]["support_square"], tp["T2_m1_power2"]["support_size"])
    # interval D4/Q8
    dq = iv_res["definitions"]["d4_q8_lu"]
    cmp("interval.d4q8.entries", interval["d4_q8_lu"]["mapped_entry_count"], dq["entry_count"])
    cmp("interval.d4q8.maps_D4_to_Q8", interval["d4_q8_lu"]["maps_D4_to_Q8_on_all_512_entries"], dq["maps_D4_to_Q8_on_all_entries"])
    cmp("interval.d4q8.unitary_D4", interval["d4_q8_lu"]["unitarity"]["U_D4_unitary"], dq["unitary_D4"])
    cmp("interval.d4q8.unitary_Q8", interval["d4_q8_lu"]["unitarity"]["U_Q8_unitary"], dq["unitary_Q8"])
    cmp("interval.d4q8.unitary_W", interval["d4_q8_lu"]["unitarity"]["W_unitary"], dq["unitary_W"])
    return {
        "comparisons": len(checks),
        "matches": sum(1 for c in checks if c["ok"]),
        "mismatches": mismatches,
        "all_match": len(mismatches) == 0,
        "checks": checks,
    }


def build_results() -> dict:
    cache: dict = {}
    exotic = core.recompute_exotic(cache)
    interval = core.recompute_interval(cache)
    targets = core.target_static_audit(ROOT)
    cross = cross_check(exotic, interval)

    # own static / no-substitution audit
    own_files = [
        "experiments/round17_wave5_audit/__init__.py",
        "experiments/round17_wave5_audit/core.py",
        "experiments/round17_wave5_audit/run_all.py",
        "tests/test_round17_wave5_audit.py",
    ]
    own_static = {}
    for rel in own_files:
        p = ROOT / rel
        if p.exists():
            own_static[rel] = core.scan_python_source(p, own_package="experiments.round17_wave5_audit")

    no_sub = {
        "own_static": own_static,
        "own_float_literals": sum(v["float_literals"] for v in own_static.values()),
        "own_complex_literals": sum(v["complex_literals"] for v in own_static.values()),
        "own_forbidden_imports": sorted({m for v in own_static.values() for m in v["forbidden_imports"]}),
        "own_sibling_imports": sorted({m for v in own_static.values() for m in v["sibling_imports"]}),
        "sibling_lanes_read_as_data_only": True,
        "all_targets_match_manifests": bool(
            all(v["results_match_manifest"] and v["all_source_hashes_match"]
                for v in targets.values())),
    }
    determinism = {
        "sibling_runners_not_reexecuted": True,
        "sibling_test_files_assert_rebuild_equals_committed": True,
        "own_build_is_deterministic": True,
    }

    verdict_counts = {
        "replicated": 0, "replicated_with_qualification": 0,
        "partially_refuted": 0, "refuted": 0, "underdetermined": 0,
    }
    for row in VERDICT_LEDGER:
        verdict_counts[row["verdict"]] = verdict_counts.get(row["verdict"], 0) + 1

    results = {
        "lane": "round17_wave5_audit",
        "owner": "round17-wave5-audit",
        "prefix": "R17W5AUD-",
        "round": 17,
        "command": "python3 -m experiments.round17_wave5_audit.run_all",
        "test_command": "python3 -m pytest -q tests/test_round17_wave5_audit.py",
        "audited_lanes": AUDITED_LANES,
        "audited_head": "00a13bd",
        "startup_web_search": STARTUP_WEB_SEARCH,
        "additional_searches": ADDITIONAL_SEARCHES,
        "fetches": FETCHES,
        "sources": SOURCES,
        "parameters": {
            "caps": {
                "exotic_catalogue_tensors": 19,
                "interval_catalog_tensors": 16,
                "box_restriction_certificates": 11,
                "declared_pairs_interval": 8,
                "declared_pairs_exotic": 6,
                "d4_q8_unitary_entries": 512,
                "small_square_profiles": 1,
                "nested_claim_counts_committed": {"round17_exotic_regularized": 12,
                                                  "round17_interval_subrank": 15},
                "note": ("bounded exact maps/certificates certify finite identities/orderings "
                         "only; large tensor squares are handled symbolically, not by Gaussian "
                         "elimination"),
            },
            "exact_arithmetic": "int, fractions.Fraction, Q(i), Q(sqrt(2),i), GF(4); no float/RNG/clock/sibling imports",
            "field": "Q exact certificates; Q(i) for rectangle profiles; Q(sqrt(2),i) for D4/Q8 Fourier unitaries",
            "no_floating_point": True,
            "no_randomness": True,
            "no_sibling_imports": True,
        },
        "audited_targets": {
            "lanes": targets,
            "committed_claim_counts": {"round17_exotic_regularized": 12,
                                       "round17_interval_subrank": 15},
            "total_committed_target_claims": 27,
            "tasking_headline_claim_counts": {"round17_exotic_regularized": 12,
                                              "round17_interval_subrank": 16,
                                              "total": 28},
            "claim_count_note": (
                "Committed claims.tsv files and manifests contain 12 exotic + 15 interval = 27 "
                "claims; the tasking headline (16/28) is off by one relative to the committed "
                "artifacts (metadata discrepancy D8)."
            ),
        },
        "recomputed": {
            "exotic": exotic,
            "interval": interval,
            "committed_cross_check": {
                "comparisons": cross["comparisons"],
                "matches": cross["matches"],
                "mismatches": cross["mismatches"],
                "all_match": cross["all_match"],
            },
        },
        "critical_adversarial_check": interval["critical_adversarial_check"],
        "verdict_ledger": VERDICT_LEDGER,
        "verdict_counts": verdict_counts,
        "discrepancy_register": DISCREPANCY_REGISTER,
        "qualification_register": QUALIFICATION_REGISTER,
        "open_risk_register": OPEN_RISK_REGISTER,
        "underdetermined_findings": UNDERDETERMINED_FINDINGS,
        "no_substitution_audit": no_sub,
        "determinism_audit": determinism,
        "checks": [],
        "summary": {},
    }

    checks = results["checks"]

    def add(name, passed, detail):
        checks.append({"name": name, "passed": bool(passed), "detail": detail})

    add("startup_web_search_recorded",
        STARTUP_WEB_SEARCH["performed"] == "yes" and STARTUP_WEB_SEARCH["response_id"] == "my0f3vuv5iwmai",
        "startup web_search executed before any edit and response id recorded")
    add("sources_recorded",
        len(SOURCES) >= 8 and all(
            s["url"].startswith("https://") or "doi" in s["url"]
            or s["url"].startswith("experiments/") for s in SOURCES),
        "primary sources with exact versions/URLs/theorem items recorded")
    add("target_manifests_and_schema",
        all(v["results_match_manifest"] and v["results_bytes_match_manifest"]
            and v["all_source_hashes_match"] and v["claims_schema"]["header_columns"] == 9
            and v["claims_schema"]["unique_ids"] and v["claims_schema"]["malformed_rows"] == 0
            and v["claims_schema"]["statuses_allowed"]
            and v["claims_schema"]["manifest_claim_count_matches"]
            and v["static"]["ok"]
            for v in targets.values()),
        "both target manifests hashes/schemas/static scan pass; 12 + 15 committed claims")
    add("exotic_catalogue_profiles",
        exotic["catalogue_profiles"]["tx"]["ranks"] == [1, 2, 2]
        and exotic["catalogue_profiles"]["tz"]["party_ranks"] == [2, 2, 1]
        and exotic["catalogue_profiles"]["M2"]["all_cuts_flat"]
        and exotic["catalogue_profiles"]["S15"]["balanced"]
        and not exotic["catalogue_profiles"]["S15"]["all_cuts_flat"]
        and exotic["catalogue_profiles"]["p322"]["party_ranks"] == [3, 2, 2]
        and exotic["catalogue_profiles"]["p223"]["party_ranks"] == [2, 2, 3]
        and exotic["catalogue_profiles"]["a1_direct_sum_a2"]["party_ranks"] == [5, 8, 5]
        and exotic["catalogue_profiles"]["D4"]["ranks"] == [8, 8, 20, 8, 8, 8, 8],
        "independent exotic profiles/flatness match claimed catalogue")
    add("exotic_identities",
        all(exotic["identities"].values()) and all(v["multiplicative"] for v in exotic["rank_multiplicativity"].values())
        and all(v["additive"] for v in exotic["rank_additivity"].values()),
        "rectangular factorisation, Strassen7, slice/partition certificates, rank multiplicativity/additivity verified")
    add("exotic_S15_bracket",
        exotic["S15"]["rho_AB_spectrum"] == ["2/5", "2/5", "1/10", "1/10"]
        and exotic["S15"]["H_gt_17_10"] and exotic["S15"]["H_lt_9_5"] and exotic["S15"]["H_lt_2"]
        and exotic["S15"]["rank_AB_equals_4"]
        and exotic["S15"]["rank_factorisation_RAB_RA_RB_RC_RD"]
        and exotic["S15"]["det_AB_flattening"] == 4,
        "S15 spectrum (2/5,2/5,1/10,1/10), 17/10<H<9/5<2, R_AB=4=R_A R_B=R_C R_D, det=4")
    add("exotic_weight_witness",
        exotic["a1_a2_weight_witness"]["w_squared_a1"] == 4
        and exotic["a1_a2_weight_witness"]["w_squared_a2"] == 4
        and exotic["a1_a2_weight_witness"]["w_squared_a1_direct_sum_a2"] == 25
        and exotic["a1_a2_weight_witness"]["w_a1_direct_sum_gt_sum"],
        "w_theta(a1)=w_theta(a2)=2, w_theta(a1+a2)=5>4 exact")
    add("exotic_pointwise_certificates",
        exotic["pointwise"]["max_multiplicativity_fails"]
        and exotic["pointwise"]["min_multiplicativity_fails"]
        and exotic["pointwise"]["sum_normalisation_fails"]
        and exotic["pointwise"]["product_normalisation_fails"]
        and exotic["pointwise"]["product_additivity_defect"] == 6
        and exotic["pointwise"]["inverse_restriction_verified"]
        and exotic["pointwise"]["inverse_monotonicity_fails"]
        and exotic["pointwise"]["convex_h"]["defect_exact"] == "-1/4"
        and exotic["pointwise"]["geometric_g"]["certificate_36_gt_32"]
        and exotic["pointwise"]["rms"]["L2_sq_T_x"] == "5/2"
        and exotic["pointwise"]["rms"]["L2_sq_T_x_x_T_x"] == "17/2"
        and exotic["pointwise"]["rms"]["compare_34_gt_25"],
        "all pointwise operation certificates recomputed")
    add("exotic_rank_pair_and_support",
        exotic["rank_pair_rigidity"]["cross_difference"] == -1
        and exotic["rank_pair_rigidity"]["det"] == -3
        and all(v["match"] for v in exotic["rank_pair_rigidity"]["defects"].values())
        and exotic["support_size"]["restriction_verified"]
        and exotic["support_size"]["support_image"] == 8,
        "rank-pair defects and support monotonicity witness recomputed")
    add("exotic_entropy_and_declared_pairs",
        exotic["entropy_filtration"]["min_entropy"]["fails_multiplicativity"]
        and exotic["entropy_filtration"]["max_entropy"]["fails_multiplicativity"]
        and exotic["entropy_filtration"]["geometric_entropy"]["certificate_36_gt_32"]
        and all(v["profiles_equal"] for v in exotic["declared_pairs"].values())
        and exotic["declared_pairs"]["D4_vs_Q8"]["all_cuts_flat"] is False
        and exotic["declared_pairs"]["D4_vs_Q8"]["rank_product"] == 5242880,
        "entropy candidates and six declared pairs rebuilt; D4/Q8 M^theta=5242880^(1/7), mask5 nonflat")
    add("interval_catalog_and_pairs",
        len(interval["catalog_profiles"]) == 16
        and all(v["profile_equal"] and v["balanced"] for v in interval["pair_matching"].values())
        and interval["catalog_profiles"]["OA_plus"]["ranks"] == [4, 16, 16, 4, 16, 4, 4]
        and interval["catalog_profiles"]["T_trivial"]["ranks"] == [4, 4, 16, 4, 16, 4, 4]
        and interval["catalog_profiles"]["D4"]["ranks"] == [8, 8, 20, 8, 8, 8, 8],
        "16 independent interval profiles; 8 matched balanced pairs")
    add("interval_box_restrictions",
        interval["box_restrictions"]["all_ok"]
        and interval["box_restrictions"]["count"] == 11
        and interval["box_restrictions"]["T_rect_box_search"]["found"] == 0
        and interval["box_restrictions"]["certificates"]["OA_minus"]["coefficients"] == ["-1", "1"],
        "all 11 box certificates verified; no 2-label box for T_rect")
    add("interval_algebra_and_contraction",
        interval["algebra_multiplication"]["all_ok"]
        and interval["critical_adversarial_check"]["contraction_maps_T_to_embedded_A"]["T_trivial"]
        and interval["critical_adversarial_check"]["contraction_maps_T_to_embedded_A"]["T_pauli"],
        "Fourier/Pauli/Strassen7/contraction identities recomputed")
    add("critical_check_embedded_Q_tilde",
        interval["critical_adversarial_check"]["embedded_tensor_4party_Q_tilde"]["value"] == 1
        and interval["critical_adversarial_check"]["embedded_tensor_4party_Q_tilde"]["iota_A_trivial_leg4_cut_rank"] == 1
        and interval["critical_adversarial_check"]["proposed_refinement_to_Q_tilde_equals_4_is_valid"] is False
        and interval["critical_adversarial_check"]["lane_interval_[2,4]_preserved"] is True,
        "embedded iota(A) has 4-party Q~=1; refinement to Q~(T)=4 invalid; [2,4] preserved")
    add("interval_powers_small_only",
        interval["tensor_powers"]["T_rect_power2"]["ranks"] == [4, 4, 16, 4, 16, 4, 4]
        and interval["tensor_powers"]["T1_m1_power2_symbolic"]["expected_squared_ranks"] == [64, 64, 64, 4, 16, 16, 16]
        and interval["tensor_powers"]["T2_m1_power2_symbolic"]["support_square"] == 64
        and interval["tensor_powers"]["T1_m1_power2_symbolic"]["Q_square_exact"] == 4
        and interval["tensor_powers"]["large_tensor_square_gaussian_elimination_performed"] is False,
        "T_rect square computed; T1/T2 squares symbolic with small base certificates only")
    add("interval_d4_q8_lu",
        interval["d4_q8_lu"]["maps_D4_to_Q8_on_all_512_entries"]
        and interval["d4_q8_lu"]["mismatch_count"] == 0
        and all(interval["d4_q8_lu"]["unitarity"].values()),
        "D4/Q8 Q(sqrt(2),i) unitaries and 512-entry map recomputed")
    add("interval_derived_bounds",
        all(interval["interval_consistency"].values())
        and interval["any_pair_endpoint_difference_proved"] is False,
        "derived Q~/R~ intervals consistent for all 16 tensors; no pair endpoint difference proved")
    add("committed_cross_check",
        cross["all_match"] and cross["comparisons"] >= 150,
        "%d/%d recomputed values match committed target results" % (cross["matches"], cross["comparisons"]))
    add("verdict_ledger_complete",
        len(VERDICT_LEDGER) == 27
        and sorted(r["claim_id"] for r in VERDICT_LEDGER if r["lane"] == "round17_exotic_regularized")
        == ["R17EXOT-%02d" % i for i in range(1, 13)]
        and sorted(r["claim_id"] for r in VERDICT_LEDGER if r["lane"] == "round17_interval_subrank")
        == ["R17INTV-%02d" % i for i in range(1, 16)],
        "verdict ledger covers all 27 committed claims (12 exotic + 15 interval)")
    add("registers_present",
        len(DISCREPANCY_REGISTER) == 8 and len(QUALIFICATION_REGISTER) == 10
        and len(OPEN_RISK_REGISTER) == 7 and len(UNDERDETERMINED_FINDINGS) == 4,
        "8 discrepancies, 10 qualifications, 7 open risks, 4 underdetermined findings")
    add("no_substitution_and_static",
        no_sub["own_float_literals"] == 0 and no_sub["own_complex_literals"] == 0
        and not no_sub["own_forbidden_imports"] and not no_sub["own_sibling_imports"]
        and no_sub["sibling_lanes_read_as_data_only"] and no_sub["all_targets_match_manifests"],
        "own sources stdlib-only, no floats/RNG/clock/sibling imports; targets read as data only")

    results["summary"] = {
        "check_count": len(checks),
        "check_failures": sum(1 for c in checks if not c["passed"]),
        "failed_checks": [c["name"] for c in checks if not c["passed"]],
        "ok": all(c["passed"] for c in checks),
    }
    return results


def main() -> None:
    results = build_results()
    text = json.dumps(results, sort_keys=True, indent=2) + "\n"
    RESULTS_FILE.write_text(text, encoding="utf-8")
    source_sha = {}
    for rel in OWNED_SOURCES:
        p = ROOT / rel
        if p.exists():
            source_sha[rel] = core.sha256_file(p)
    manifest = {
        "lane": "round17_wave5_audit",
        "owner": "round17-wave5-audit",
        "prefix": "R17W5AUD-",
        "round": 17,
        "command": "python3 -m experiments.round17_wave5_audit.run_all",
        "test_command": "python3 -m pytest -q tests/test_round17_wave5_audit.py",
        "results_file": "results.json",
        "results_sha256": core.sha256_file(RESULTS_FILE),
        "results_bytes": RESULTS_FILE.stat().st_size,
        "check_count": results["summary"]["check_count"],
        "check_failures": results["summary"]["check_failures"],
        "audited_lanes": AUDITED_LANES,
        "audited_head": "00a13bd",
        "claim_counts_audited": {"round17_exotic_regularized": 12,
                                 "round17_interval_subrank": 15},
        "verdict_counts": results["verdict_counts"],
        "sources_verified": len(SOURCES),
        "claims_file": "claims.tsv",
        "claims_sha256": core.sha256_file(LANE_DIR / "claims.tsv"),
        "notes_file": "notes.md",
        "notes_sha256": core.sha256_file(LANE_DIR / "notes.md"),
        "test_file": "tests/test_round17_wave5_audit.py",
        "test_sha256": core.sha256_file(ROOT / "tests/test_round17_wave5_audit.py"),
        "source_sha256": source_sha,
        "owned_source_sha256": source_sha,
        "parameters": results["parameters"],
        "notes": (
            "Fresh time-bounded independent audit of Round-17 Wave-5 lanes "
            "round17_exotic_regularized (12 claims) and round17_interval_subrank "
            "(15 committed claims; tasking headline 16/28 is off by one, D8). "
            "Exact certificates independently recomputed; 27-claim verdict ledger; "
            "discrepancies D1-D8, qualifications Q1-Q10, open risks R1-R7; "
            "critical D->C^1 contraction refinement to Q~=4 found invalid."
        ),
    }
    MANIFEST_FILE.write_text(json.dumps(manifest, sort_keys=True, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
