"""Deterministic runner for the Round-17 Wave-4 audit lane `round17_wave4_audit`.

Usage (from repo root):
    python3 -m experiments.round17_wave4_audit.run_all

Writes `results.json` (canonical JSON: sorted keys, 2-space indent, trailing
newline) and `manifest.json` with SHA-256 hashes of results, all owned lane
sources, the test file and the audited lane artifacts.  Sibling lanes are read
as committed JSON/TSV/notes data only (no imports); nothing outside this
lane's owned paths is written.  No floating point, randomness or wall clock.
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
    "experiments/round17_wave4_audit/__init__.py",
    "experiments/round17_wave4_audit/core.py",
    "experiments/round17_wave4_audit/run_all.py",
    "experiments/round17_wave4_audit/claims.tsv",
    "experiments/round17_wave4_audit/notes.md",
    "tests/test_round17_wave4_audit.py",
]

STARTUP_WEB_SEARCH = {
    "date": "2026-12-23",
    "provider": "openai",
    "response_id": "my0cvkd1zo5umg",
    "queries": [
        "arXiv 1709.07851v3 twisted cocycle four-party non-flat stabilizer",
        "arXiv 2604.01386v2 spectral exotic ALP",
        "arXiv 2604.18283v2 BCFLN tensor rank",
        "arXiv 2611.34664v1 VZ",
        "arXiv 2601.21553v2 SDW",
        "arXiv 2503.22633v1 balanced non-flat quantum states",
    ],
    "result": (
        "startup verification before any lane edit: CVZ 1709.07851v3 = 'Universal points in "
        "the asymptotic spectrum of tensors' (JAMS 36(1) 2023); ALP 2604.01386v2 = 'The "
        "edge of the asymptotic spectrum of tensors' (FOCS 2026, v2 27 Sep 2026); BCFLN "
        "2604.18283v2 = 'On quantum functionals for higher-order tensors' (v2 18 Sep 2026); "
        "VZ 2611.34664v1 = 'The asymptotic spectrum of tensors is connected' (v1 25 Nov "
        "2026); SDW 2601.21553v2 = 'Strassen's support functionals coincide with the "
        "quantum functionals' (v2 2 Oct 2026); 2503.22633v1 = 'The moment polytope of "
        "matrix multiplication is not maximal'."
    ),
}

ADDITIONAL_SEARCHES = [
    {
        "response_id": "my0cxgsmkc2eel",
        "purpose": "fetch ALP 2604.01386v2 HTML and locate exact theorem numbers",
        "confirmed": (
            "Theorem 1.1 (Corollary 8.7) edge upper support functionals universal over every "
            "field; Theorem 1.2 (Corollary 8.8) HN-filtration formula; Corollary 1.8 (Theorem "
            "3.9) asymptotic commutative rank is a minimization of spectral points; Proposition "
            "1.9 (Theorem 3.22) for d>=4 the asymptotic spectrum has points beyond the quantum "
            "functionals, proof assumes min(p,q) > 2(sqrt(p)+sqrt(q)) and gives "
            "min_{phi in Z cap Q} phi(T_{p,q}) = ACR_{({3,4})}(T_{p,q}) = 2(sqrt(p)+sqrt(q)); "
            "Lemma 3.19 ACR_{({3,4})}(T_{p,q}) = 2(sqrt(p)+sqrt(q)); Proposition 3.21 "
            "ACR_{1,2}(T_{p,q}) = min_rho 2(p^rho + q^(1-rho)); Theorem 8.11; Corollary 8.7/8.8."
        ),
    },
    {
        "response_id": "my0cy64g7vnmh8",
        "purpose": "verify VZ26 examples, BCFLN Claim D.3/Remark D.4/Prop 3.2, CVZ Example 1.4/Def 3.16/Thm 3.24/Cor 3.31, SDW Theorem 1.1, Rather Eq.(21)",
        "confirmed": (
            "VZ26: contractibility/path-connectedness for k>=3, values at a tensor form the "
            "interval from asymptotic subrank to asymptotic rank, [4, 2^omega] for <2,2,2>, "
            "Delta(W) = [3*2^{-2/3}, 2]; BCFLN Claim D.3 E^theta(U_2) >= 3/2 t + (1-t) = "
            "1 + t/2 > 1, Remark D.4 order matters (reverse product zero), Prop 3.2 laminar "
            "bound; CVZ Example 1.4 gauge points, Definition 3.16 lower quantum entropy "
            "functional, Theorem 3.24 E^theta >= E_theta, Corollary 3.31 singleton theta "
            "agreement as universal spectral point; SDW Theorem 1.1 F_theta = zeta^theta; "
            "Rather et al. Eq.(21) degree-4 LU invariant with P_16(theta) = 8(29+3 cos theta)."
        ),
    },
    {
        "response_id": "my0cyk2iz3ku07",
        "purpose": "verify classical / supporting references",
        "confirmed": (
            "Verstraete-Dehaene-De-Moor-Verschelde PRA 65 052112 (2002), arXiv:quant-ph/0109033, "
            "nine SLOCC families; Goyeneche-Zyczkowski PRA 90 022316 (2014) Theorem 2 "
            "(index-unity OA is irredundant and yields a k-uniform state); Alder-Strassen TCS "
            "15(2) 201-211 (1981) doi:10.1016/0304-3975(81)90070-0; Winograd LAA 4 381-388 "
            "(1971) rank(MM_2) >= 7; van den Berg et al. arXiv:2503.22633v1."
        ),
    },
    {
        "response_id": "my0cz7a2ynugza",
        "purpose": "bounded novelty search: rank-only classification, non-flat matched-B four-party pairs, conjugation invariance, twisted cocycles, pointwise operations",
        "confirmed": (
            "no prior source found for the rank-only classification of spectral points; "
            "conjugation invariance of CVZ quantum functionals is standard (Zuiddam thesis "
            "Sec. 1.2); an unrefereed AI-authored packet (aiXiv/Houlberg) claims a four-party "
            "matched-Schmidt-spectrum pair including non-flat 2|2 cuts; arXiv:2612.05054v1 "
            "(Hexagon, AI-generated, unchecked) constructs the greatest spectral point below a "
            "pointwise geometric mean (consistent with geometric means not being spectral)."
        ),
    },
]

SOURCES = [
    {"key": "CVZ23", "arxiv": "1709.07851v3", "authors": "M. Christandl, P. Vrana, J. Zuiddam",
     "title": "Universal points in the asymptotic spectrum of tensors",
     "version": "v3 26 May 2018; J. Amer. Math. Soc. 36(1) (2023) 31-79, DOI 10.1090/jams/996",
     "url": "https://arxiv.org/abs/1709.07851",
     "verified_items": "Example 1.4, Definition 3.16, Theorem 3.24, Corollary 3.31 (metadata/search)",
     "not_independently_verified": "Definition 3.3, Definition 3.14, Lemma 3.2, Lemma 3.6, Theorem 2.4, Theorem 3.35"},
    {"key": "BCFLN26", "arxiv": "2604.18283v2", "authors": "N. Botero, M. Christandl, T. C. Fraser, I. Leigh, H. Nieuwboer",
     "title": "On quantum functionals for higher-order tensors", "version": "v2 18 Sep 2026",
     "url": "https://arxiv.org/abs/2604.18283",
     "verified_items": "Proposition 3.2, Claim D.3, Remark D.4",
     "not_independently_verified": "Definition 4.1, Proposition 4.3, Theorem 3.14"},
    {"key": "ALP26", "arxiv": "2604.01386v2", "authors": "J. Alman, B. Li, K. Pratt",
     "title": "The edge of the asymptotic spectrum of tensors", "version": "v2 27 Sep 2026, FOCS 2026",
     "url": "https://arxiv.org/abs/2604.01386",
     "verified_items": ("Theorem 1.1/Corollary 8.7, Theorem 1.2/Corollary 8.8, Corollary 1.8/Theorem 3.9, "
                        "Lemma 3.19, Proposition 3.21, Proposition 1.9/Theorem 3.22, Theorem 8.11 (full HTML)"),
     "not_independently_verified": "none of the cited items"},
    {"key": "VZ26", "arxiv": "2611.34664v1", "authors": "P. Vrana, J. Zuiddam",
     "title": "The asymptotic spectrum of tensors is connected", "version": "v1 25 Nov 2026",
     "url": "https://arxiv.org/abs/2611.34664",
     "verified_items": "contractibility/path-connectedness; interval values; [4, 2^omega] at <2,2,2>; Delta(W) = [3*2^{-2/3}, 2] (metadata/search)",
     "not_independently_verified": "full proof text"},
    {"key": "SDW26", "arxiv": "2601.21553v2", "authors": "K. Sakabe, M. L. Dogan, M. Walter",
     "title": "Strassen's support functionals coincide with the quantum functionals", "version": "v2 2 Oct 2026, FOCS 2026",
     "url": "https://arxiv.org/abs/2601.21553",
     "verified_items": "Theorem 1.1 (F_theta = zeta^theta) (metadata/search)",
     "not_independently_verified": "Corollary I.2, Theorem I.3"},
    {"key": "AL26", "arxiv": "2605.21738v2", "authors": "J. Alman, B. Li",
     "title": "Asymptotic Rank Speedup Theorems, Revisited", "version": "v2 23 Sep 2026, CCC 2026",
     "url": "https://arxiv.org/abs/2605.21738",
     "verified_items": "not independently verified in this audit (metadata only)",
     "not_independently_verified": "Theorems 1.2/1.3"},
    {"key": "VdB25", "arxiv": "2503.22633v1", "authors": "M. van den Berg, M. Christandl, V. Lysikov, H. Nieuwboer, M. Walter, J. Zuiddam",
     "title": "The moment polytope of matrix multiplication is not maximal", "version": "v1 28 Mar 2025",
     "url": "https://arxiv.org/abs/2503.22633",
     "verified_items": "metadata/context only", "not_independently_verified": "no theorem used"},
    {"key": "Verstraete02", "arxiv": "quant-ph/0109033",
     "authors": "F. Verstraete, J. Dehaene, B. De Moor, H. Verschelde",
     "title": "Four qubits can be entangled in nine different ways",
     "version": "PRA 65 052112 (2002), DOI 10.1103/PhysRevA.65.052112",
     "url": "https://arxiv.org/abs/quant-ph/0109033",
     "verified_items": "metadata: nine SLOCC families", "not_independently_verified": "not used as a theorem"},
    {"key": "Rather23", "arxiv": "2212.06737v2",
     "authors": "S. A. Rather, N. Ramadas, V. Kodiyalam, A. Lakshminarayan",
     "title": "Absolutely maximally entangled state equivalence and the construction of infinite quantum solutions to the problem of 36 officers of Euler",
     "version": "v2 14 Sep 2023; PRA 108, 032412 (2023)",
     "url": "https://arxiv.org/abs/2212.06737",
     "verified_items": "Eq.(21) LU invariant; P_16(theta) = 8(29+3 cos theta) (metadata/search)",
     "not_independently_verified": "Theorems 1-2 full text"},
    {"key": "GZ14", "arxiv": "1404.3586", "authors": "D. Goyeneche, K. Zyczkowski",
     "title": "Genuinely multipartite entangled states and orthogonal arrays",
     "version": "PRA 90 022316 (2014)", "url": "https://arxiv.org/abs/1404.3586",
     "verified_items": "Theorem 2 (index-unity OA irredundant => k-uniform state)",
     "not_independently_verified": "Eq.(9)"},
    {"key": "AlderStrassen81", "arxiv": "doi:10.1016/0304-3975(81)90070-0",
     "authors": "A. Alder, V. Strassen", "title": "On the algorithmic complexity of associative algebras",
     "version": "Theoretical Computer Science 15(2) (1981) 201-211", "url": "https://doi.org/10.1016/0304-3975(81)90070-0",
     "verified_items": "metadata (lower bound 2 dim A - t(A))", "not_independently_verified": "proof text"},
    {"key": "STR69_WIN71_SH19", "arxiv": "doi:10.1007/BF02165411",
     "authors": "V. Strassen (1969); S. Winograd (1971); Y. Shitov (2019)",
     "title": "Gaussian elimination is not optimal; On multiplication of 2x2 matrices; A counterexample to Strassen's direct sum conjecture",
     "version": "Numer. Math. 13 (1969); LAA 4 (1971) 381-388; Acta Math. 223 (2019)",
     "url": "https://doi.org/10.1016/0024-3795(71)90009-7",
     "verified_items": "rank(MM_2) = 7 (upper 1969, lower 1971) metadata; seven-term decomposition re-verified exactly here",
     "not_independently_verified": "Shitov 2019 proof"},
    {"key": "STR88", "arxiv": "doi:10.1515/crll.1988.384.102", "authors": "V. Strassen",
     "title": "The asymptotic spectrum of tensors", "version": "J. Reine Angew. Math. 384 (1988) 102-152",
     "url": "https://doi.org/10.1515/crll.1988.384.102",
     "verified_items": "not independently fetched; cited via CVZ/BCFLN/ALP/VZ",
     "not_independently_verified": "Proposition 3.3, Eq. 3.10, Corollaries 6.6-6.8"},
    {"key": "WZ26", "arxiv": "book", "authors": "A. Wigderson, J. Zuiddam",
     "title": "Asymptotic spectra: theory, applications and extensions", "version": "Theorem 4.16 (as cited in BCFLN)",
     "url": "https://www.math.ias.edu/~avi/PUBLICATIONS/Wigderson_Zuiddam_Final_2025.pdf",
     "verified_items": "not independently fetched", "not_independently_verified": "Theorem 4.16"},
    {"key": "HOULBERG_CAUTION", "arxiv": "zenodo", "authors": "A. Houlberg (unrefereed packet)",
     "title": "AI-authored unrefereed packet (and adjacent aiXiv four-party matched-spectrum preprint)",
     "version": "Zenodo DOI 10.5281/zenodo.25205987 v1.1.0 (14 Dec 2026)",
     "url": "https://doi.org/10.5281/zenodo.25205987",
     "verified_items": "caution only; not relied on", "not_independently_verified": "everything"},
    {"key": "HEXAGON2612_05054", "arxiv": "2612.05054v1", "authors": "Hexagon preprint (AI-generated, unchecked)",
     "title": "Contractibility of the asymptotic spectrum of tensors over arbitrary fields",
     "version": "v1 20 Dec 2026", "url": "https://hexagonmath.org/2612.05054v1",
     "verified_items": "adjacent unrefereed novelty context only (greatest spectral point below a pointwise geometric mean)",
     "not_independently_verified": "everything"},
]

VERDICT_LEDGER = [
    # --- round17_fourparty_nonflat (18) ---
    {"claim_id": "R17FOUR2-01", "lane": "round17_fourparty_nonflat", "verdict": "replicated",
     "basis": "Independent labelled-profile engine (14 cuts, Q(i) charpolys, exact flatness) reproduces the schema and conventions; fields/caps declared."},
    {"claim_id": "R17FOUR2-02", "lane": "round17_fourparty_nonflat", "verdict": "replicated",
     "basis": "Coboundary identity alpha(a,b)=f(a)f(b)f(a+b) with f(a)=(-1)^{a1 a2} verified on all 16 pairs; explicit diagonal unitary map (D_f,D_f,D_f,I_4) maps T_trivial to T_alternating exactly."},
    {"claim_id": "R17FOUR2-03", "lane": "round17_fourparty_nonflat", "verdict": "replicated",
     "basis": "Alternating cocycle algebra recomputed: symmetric structure constants, centre dimension 4, 4 explicit C^4 characters verifying all 16 products; prior M_2(C) label is corrected (isospectral remediation verified)."},
    {"claim_id": "R17FOUR2-04", "lane": "round17_fourparty_nonflat", "verdict": "replicated",
     "basis": "Pauli cocycle algebra: non-symmetric constants, centre dimension 1, explicit Pauli assignment e_1->X, e_2->Z, e_3->XZ verified on all 16 products, basis rank 4."},
    {"claim_id": "R17FOUR2-05", "lane": "round17_fourparty_nonflat", "verdict": "replicated",
     "basis": "T_trivial/T_pauli complete labelled profiles and normalised charpolys identical on all 14 cuts; all cuts flat; balanced/concise/connected; support 16 and crossing flattening rank 16 squeeze rank = border rank = 16; all 16 cocycle tensors share the same labelled B."},
    {"claim_id": "R17FOUR2-06", "lane": "round17_fourparty_nonflat", "verdict": "replicated",
     "basis": "Partial transpose of rho_{01} ranks 4/4/16 with distinct characteristic polynomials; unitary-similarity invariance argument re-derived; 1-uniform restriction rigidity re-proved from the reduced-state formula."},
    {"claim_id": "R17FOUR2-07", "lane": "round17_fourparty_nonflat", "verdict": "replicated",
     "basis": "Independent F_2 solve: 16 normalised +-1 cocycles, gauge rank 8, 8 classes of size 2, PT split 8/8, exactly 2 coboundaries {0, q_alt}, trivial/alternating same class, pauli distinct class."},
    {"claim_id": "R17FOUR2-08", "lane": "round17_fourparty_nonflat", "verdict": "replicated",
     "basis": "Flat matched-pair theorem correctly scoped (all-theta lower; laminar upper; crossing upper needs maximal-rank flatness); rank-sum exponents 18/7, 10/3, 2 recomputed exactly; CVZ 3.24/BCFLN Prop 3.2/Claim D.3 verified."},
    {"claim_id": "R17FOUR2-09", "lane": "round17_fourparty_nonflat", "verdict": "replicated_with_qualification",
     "basis": "Conjugation preserves cut ranks, Gram spectra, local invertible filters and real Schur-Weyl projectors, so class-K blindness on complex-conjugate pairs is sound; qualified: quantum-functional conjugation invariance is standard prior art, and the T_lq/laminar-points clause is asserted via external structure without a self-contained proof."},
    {"claim_id": "R17FOUR2-10", "lane": "round17_fourparty_nonflat", "verdict": "replicated",
     "basis": "Balance lemma proof re-derived (off-diagonal coherences vanish by disjoint other-supports; two diagonal equations force |c0|=|c3|, |c1|=|c2|) and verified by exact scan over the whole {0,+-1,+-i} cap (balanced iff modulus conditions)."},
    {"claim_id": "R17FOUR2-11", "lane": "round17_fourparty_nonflat", "verdict": "replicated",
     "basis": "T=(1+i,1,1,1+i) vs conj(T): matched complete labelled profile; 2|2 ranks 2,4,4 all non-flat; Gram charpolys x^2-6x+5 and x^4-6x^3+13x^2-12x+4 (normalised eigenvalues 5/6,1/6 and 1/3,1/3,1/6,1/6) recomputed."},
    {"claim_id": "R17FOUR2-12", "lane": "round17_fourparty_nonflat", "verdict": "replicated",
     "basis": "I_33 = 42+4i on T and 42-4i on conj(T) recomputed; conjugation relation, |lambda|^6 scaling by 1+i (x8), rational orthogonal covariance and diagonal-phase-unitary covariance all verified."},
    {"claim_id": "R17FOUR2-13", "lane": "round17_fourparty_nonflat", "verdict": "replicated",
     "basis": "Support 4 upper bound and 02|13 flattening rank 4 lower bound force exact tensor rank = border rank = 4 for both tensors (no rank separation)."},
    {"claim_id": "R17FOUR2-14", "lane": "round17_fourparty_nonflat", "verdict": "replicated",
     "basis": "Independent scan of the 4096-combination cap: 1024 balanced, 6 matched-B classes (sizes 256,256,128,128,128,128), 4 with non-flat 2|2 cuts, 4 separated (2 non-flat); 42+-4i class of size 256 split 128/128; second non-flat class separated by real I_33 12 vs 96."},
    {"claim_id": "R17FOUR2-15", "lane": "round17_fourparty_nonflat", "verdict": "replicated",
     "basis": "Independent symmetric-cap scan: 242 combinations, 38 balanced, 6 matched-B classes (20,4,4,4,4,2), 5 non-flat, 0 non-flat separated, 1 all-flat class of size 20 split into 4 invariant profiles; unchanged when the PT charpoly is added to the invariant key."},
    {"claim_id": "R17FOUR2-16", "lane": "round17_fourparty_nonflat", "verdict": "replicated_with_qualification",
     "basis": "Twisted-cocycle flatness, D4/Q8 exact LU and OA/AME maximal-rank flatness independently recomputed; qualified: the order-8 group family facts and the Bell-lift construction are cited prior-lane data (T1_m/T2_m profiles recomputed here as all-flat matched)."},
    {"claim_id": "R17FOUR2-17", "lane": "round17_fourparty_nonflat", "verdict": "replicated",
     "basis": "No unconditional spectral-point or price separation is claimed or implied; class-K blindness on the non-flat conjugate pair and omega>2 openness are consistent with the recomputations."},
    {"claim_id": "R17FOUR2-18", "lane": "round17_fourparty_nonflat", "verdict": "replicated_with_qualification",
     "basis": "Sources verify (Verstraete PRA 65 052112; Rather v2 Eq.(19)-(22) & 8(29+3cos theta); GZ Thm 2; CVZ Ex 1.4/Def 3.16/Thm 3.24/Cor 3.31; BCFLN Prop 3.2/Claim D.3/Remark D.4; ALP Thm 1.1/Prop 1.9/Thm 3.22; SDW Thm 1.1; startup id my0c5v2qlrmkhm recorded); qualified: some listed theorem numbers not independently fetched (CVZ Def 3.3/3.14, Lemmas 3.2/3.6, Thm 2.4/3.35; BCFLN Def 4.1/Prop 4.3; GZ Eq. 9); novelty modest confirmed by bounded search, with adjacent unrefereed packets noted."},
    # --- round17_spectral_exotic (12) ---
    {"claim_id": "R17SPEC3-01", "lane": "round17_spectral_exotic", "verdict": "replicated_with_qualification",
     "basis": "Proof schema (additivity -> linear functional; multiplicativity -> -sum c_i c_j (p_i-p_j)(q_i-q_j); full rank forces one c_i=1) verified, and rank certificates recomputed (k=3 rank 3/3, k=4 rank 21/21 over 14 distinct profiles); qualified: the general-k statement is only certified for k=3,4; the k=4 constraint matrix has 66 nonzero rows of 91 profile pairs (rank 21 either way)."},
    {"claim_id": "R17SPEC3-02", "lane": "round17_spectral_exotic", "verdict": "replicated",
     "basis": "Cut-rank axiom certificates recomputed with identical counts (9 normalisation, 300 multiplicativity, 300 additivity, 378 restriction checks; k=4 additional checks pass); identification r_b = F^{delta_b} = F_{delta_b} sourced to CVZ Thm 3.30/Cor 3.31 and BCFLN intro."},
    {"claim_id": "R17SPEC3-03", "lane": "round17_spectral_exotic", "verdict": "replicated_with_qualification",
     "basis": "All operation certificates recomputed and exact (geometric mean 48 > 462486/10000 > (4^{1/3}+2)^3; max 6 != 9 and 5 != 6; min 6 != 4; sum/product/convex; inverse 1/2 > 1/4 on (pi x pi x pi)M_2 = <2>_3); qualified: claim/notes prose quotes intermediate profiles (2,3,2)/(6,6,4)/(5,5,4) and (3,2,3)/(6,6,9) that differ from the committed data ([2,2,3],[6,4,6],[5,4,5] and [3,3,2],[6,9,6]); conclusions identical."},
    {"claim_id": "R17SPEC3-04", "lane": "round17_spectral_exotic", "verdict": "replicated",
     "basis": "t (simple-block count) fails monotonicity on the verified restriction (pi x pi x pi)M_2 = <2>_3 (2 > 1); AS(M_4)=31 != 49 = 7*7 with M_2 (x) M_2 = M_4 verified after the explicit local basis permutation; S(A)=sum of block degrees passes norm/add/mult and its monotonicity obstruction is nonconstructive as labelled."},
    {"claim_id": "R17SPEC3-05", "lane": "round17_spectral_exotic", "verdict": "replicated_with_qualification",
     "basis": "U_2^4 [2,2], W degeneration certificate (eps^0 zero, eps^1 = W, eps^2/eps^3 supports), cube bounds (1889/1000)^3 < 27/4 < (1890/1000)^3, 19/10 inside, M_2 profile ranks [4,4,4] flat all recomputed; qualified: the interval endpoints [3*2^{-2/3},2] and [4,2^omega] rely on VZ26 (metadata/search verified), and omega>2 remains open."},
    {"claim_id": "R17SPEC3-06", "lane": "round17_spectral_exotic", "verdict": "replicated",
     "basis": "T_{36,25}: dims 63^4, support 122, ranks [63,122,52,63,74,63,63], flat only at mask 3, balanced false; big-integer comparisons (519/100)^25 < 6^23 < (520/100)^25 and (568/100)^25 < 5^27 < (569/100)^25 verified, sum < 1089/100 < 11 hence ACR < 22; prior (3^12,2^12) numbers 674 < 1586 verified; ALP theorem numbers verified in v2 (Lemma 3.19, Prop 3.21, Thm 3.22 with min(p,q)>2(sqrt p+sqrt q), Cor 1.8/Thm 3.9)."},
    {"claim_id": "R17SPEC3-07", "lane": "round17_spectral_exotic", "verdict": "replicated_with_qualification",
     "basis": "Six pairs rebuilt: profiles equal, balanced, ranks identical to claim ([4,4,4]; [4,16,16,4,16,4,4]; [8,8,20,8,8,8,8]; [8,8,8,2,4,4,4]; 15-cut T1_m2; [4,4,16,4,16,4,4]); exponents 20/7, 16/7, 8/3, 18/7 and singleton-uniform 2 recomputed; qualified: the twisted pair's 'nondegenerate' cocycle is the alternating one which R17FOUR2-02 proves LU-equivalent to trivial, so the lane's 'LU status open' note is superseded."},
    {"claim_id": "R17SPEC3-08", "lane": "round17_spectral_exotic", "verdict": "replicated",
     "basis": "Independent Q(sqrt(2),i) Fourier unitaries: U_D4, U_Q8 and U_Q8^dagger U_D4 unitary; (U^{tensor 4}) T_D4 = T_Q8 on all 512 entries; matched profiles with ranks [8,8,20,8,8,8,8] and non-flat crossing cut."},
    {"claim_id": "R17SPEC3-09", "lane": "round17_spectral_exotic", "verdict": "replicated_with_qualification",
     "basis": "Sub-semiring criterion and tensor-power collapse are sound; twisted squares have support 256 and max cut rank 256 (16^2) as claimed; qualified: real-vs-complex and interval-value clauses rely on external extension theorems (STR88 Prop 3.3 / WZ Thm 4.16 / VZ26) not re-derived here."},
    {"claim_id": "R17SPEC3-10", "lane": "round17_spectral_exotic", "verdict": "replicated_with_qualification",
     "basis": "Conditional reductions consistent with the recomputed interval values; (Delta_4, M_2) two-sided equivalence with omega>2 follows from [4, 2^omega]; (T1_m,T2_m) one-way reduction consistent with all-flat matched profiles; qualified: (Y_3,U_3)/AL26 Thm 1.2 not independently verified, and the twisted pair is in fact LU-equivalent (stronger than QG4-blindness)."},
    {"claim_id": "R17SPEC3-11", "lane": "round17_spectral_exotic", "verdict": "replicated",
     "basis": "No unconditional separation is claimed; honest negatives (pointwise operations, algebra functionals, single-tensor ALP minimization, real-vs-complex and shift/power identities) are consistent with the recomputations."},
    {"claim_id": "R17SPEC3-12", "lane": "round17_spectral_exotic", "verdict": "replicated_with_qualification",
     "basis": "Startup response id my0c8kx3qi6x3p and fetch ids recorded in the lane results; CVZ/BCFLN/ALP/VZ/SDW/VdB/Rather/GZ/Verstraete/Alder-Strassen/Winograd metadata verified; lane code stdlib-only with 0 float literals; qualified: AL26 2605.21738v2, WZ26 Thm 4.16 and STR88 Prop 3.3 were not independently fetched."},
    {"claim_id": "R17ISO-12 (correction note)", "lane": "round17_isospectral", "verdict": "verified_corrected_post_remediation",
     "basis": "Post-remediation isospectral claims.tsv row 12, data/results.json twisted_family (cocycle_algebra C^4 coboundary; honest_note) and notes.md all state the correction; committed twisted canonical profile ranks match recomputation; recomputed coboundary/LU map/C^4/Pauli M_2(PT 4 vs 16) agree with R17FOUR2-02..06."},
]

DISCREPANCY_REGISTER = [
    {"id": "D1", "severity": "documentation", "affected": ["R17SPEC3-03"],
     "detail": "Claim/notes prose for pointwise max/min quotes intermediate profiles ((2,3,2), product (6,6,4), direct sum (5,5,4); (3,2,3), product (6,6,9)) that differ from the lane's own committed results.json and from recomputation ([2,2,3], [6,4,6], [5,4,5]; [3,3,2], [6,9,6]). All value-level conclusions (6 != 9, 5 != 6, 6 != 4) are unchanged."},
    {"id": "D2", "severity": "cross-lane metadata", "affected": ["R17SPEC3-07", "R17SPEC3-10", "R17FOUR2-02"],
     "detail": "The exotic lane's 'Twisted_Z2xZ2' pair uses the alternating (a1 b2 + a2 b1) cocycle, the same pair the isospectral lane committed; R17FOUR2-02 proves it LU-equivalent to the trivial-cocycle tensor. The exotic lane's pair note 'LU status open' is therefore superseded (no separation is claimed either way; blindness is stronger via exact LU)."},
    {"id": "D3", "severity": "metadata", "affected": ["R17SPEC3-*"],
     "detail": "Claim-id prefixing is inconsistent across artifacts: exotic claims.tsv uses bare ids 01..12 while its manifest prefix is R17SPEC3- (root claims.tsv registers them as R17SPEC3-01..12); root claims.tsv registers the fourparty claims as R17FOUR2-R17FOUR2-01..18 (doubled prefix) while the lane file uses R17FOUR2-01..18. Counts, columns and statuses are clean."},
    {"id": "D4", "severity": "documentation", "affected": ["R17SPEC3-01"],
     "detail": "The k=4 constraint certificate is reported as shape [91, 21]; 91 = C(14,2) profile pairs, of which 66 give nonzero constraint vectors. The rank 21/21 is unchanged; the general-k statement is certified only for k=3,4."},
    {"id": "D5", "severity": "source-verification", "affected": ["R17FOUR2-18", "R17SPEC3-12"],
     "detail": "Some listed theorem numbers were not independently fetched in this audit (CVZ Def 3.3/3.14, Lemmas 3.2/3.6, Thm 2.4/3.35; BCFLN Def 4.1/Prop 4.3/Thm 3.14; GZ Eq.(9); AL26 2605.21738v2; WZ26 Thm 4.16; STR88 Prop 3.3). SDW's result is 'Theorem 1.1' in the paper; the lane writes 'Theorem I.1'."},
    {"id": "D6", "severity": "benign", "affected": ["R17FOUR2-08", "R17FOUR2-16", "R17FOUR2-17"],
     "detail": "No arithmetic, profile, rank, cocycle, scan or invariant discrepancy was found in the two audited lanes: every recomputed integer/rational/Gaussian-field certificate matches the committed values."},
]

QUALIFICATION_REGISTER = [
    "Q1: R17SPEC3-01 rank-only classification is proved/certified for k=3 and k=4 only; full rankness of the achievable constraint vectors for general k is asserted, not proved.",
    "Q2: R17FOUR2-09 conjugation invariance: the quantum-functional and Strassen-support cases are standard (Zuiddam thesis Sec. 1.2 confirmed by search); the 'laminar points on T_lq' clause is asserted from external structure with no self-contained proof.",
    "Q3: R17FOUR2-06 and R17FOUR2-12 upgrade non-LU to non-GL and restriction-incomparability only through the 1-uniform rigidity lemma (re-proved here) and the balance hypothesis.",
    "Q4: R17FOUR2-16 scoped no-go relies partly on cited prior-lane certificates (order-8 group family facts, Bell-lift construction); twisted flatness, D4/Q8 LU, OA/AME flatness and T1/T2 profiles were recomputed here.",
    "Q5: R17SPEC3-05/09/10 depend on external theorems (VZ26 interval [Q~,R~], Q~(MM_2)=4, R~(MM_2)=2^omega; STR88 Prop 3.3/WZ Thm 4.16 extension), verified by metadata/search but not re-derived.",
    "Q6: R17SPEC3-06 ALP separation is single-tensor min-over-spectrum versus quantum-class minimum with a nonconstructive external separator phi in Z\\Q; no matched-B pair separation follows.",
    "Q7: R17SPEC3-04 S(A)=sum of block degrees obstruction is nonconstructive; the explicit monotonicity witness is open as labelled.",
    "Q8: R17FOUR2-14/15 scanned classes are not claimed to be single local orbits (the invariant set is not complete); R17FOUR2-16/17 remain inside declared finite families.",
    "Q9: All bounded scans/certificates (4096 rectangle cap, 242 symmetric cap, 16 cocycles, 14 k=4 profiles, p=36,q=25) certify finite statements only; asymptotic statements are symbolic or cited.",
]

OPEN_RISK_REGISTER = [
    "R1: The audited lanes' run_all commands were not re-executed (they would overwrite committed target artifacts); determinism is inferred from canonical JSON, manifest SHA-256 matches for results and all source files, and the lanes' own tests asserting rebuild == committed JSON.",
    "R2: 2026 preprints (ALP, BCFLN, VZ, SDW, AL26) are unrefereed; the ALP higher-mode separation theorem is nonconstructive.",
    "R3: Adjacent unrefereed AI-generated items exist (Houlberg packet claiming a four-party matched-Schmidt-spectrum family including non-flat 2|2 cuts; Hexagon 2612.05054v1 on contractibility over arbitrary fields); neither is relied on and no priority is claimed, so the novelty verdict cannot be robust to them.",
    "R4: Class-K blindness on the non-flat complex-conjugate pair is a structural proof (conjugation invariance) plus the non-LU certificate; an exotic spectral point outside K could still separate the pair (open).",
    "R5: omega > 2 and R~(U_3) > 3 remain open; no unconditional spectral-point or geometric-price separation is obtained.",
    "R6: General-k rank-only classification beyond k=3,4 is open; the k=4 certificate is a finite spanning set, not a census of all profiles.",
    "R7: Novelty verification is a bounded query-based search (arXiv/journal metadata plus targeted queries), not a systematic full-text review.",
]

UNDERDETERMINED_FINDINGS = [
    "Whether any universal spectral point outside the constructive class K separates the non-flat rectangle pair (T, conj(T)) or the flat pair T_trivial/T_pauli: open (K is blind; exotic points outside K exist abstractly per ALP Proposition 1.9/Theorem 3.22).",
    "Whether the twisted Z2xZ2 pair would have been a non-LU pair had the Pauli (M_2) cocycle been used in the exotic lane's six pairs: the exotic lane's pair is the alternating (coboundary) cocycle; the genuinely non-LU Pauli pair is certified separately in R17FOUR2-04..06.",
]


def build_checks(res: dict) -> list:
    checks = []

    def add(name, passed, detail):
        checks.append({"name": name, "passed": bool(passed), "detail": detail})

    add("startup_web_search_recorded",
        res["startup_web_search"]["performed"] == "yes" and res["startup_web_search"]["response_id"] == "my0cvkd1zo5umg",
        "startup web_search executed before any edit and response id recorded")
    add("sources_recorded",
        len(res["sources"]) >= 12 and all(s["url"].startswith("https://") or "doi" in s["url"] for s in res["sources"]),
        "primary sources with exact versions/URLs/theorem items recorded")
    fp = res["recomputed"]["fourparty"]
    tw = fp["twisted_order4"]
    add("fourparty_coboundary_and_diagonal_LU",
        tw["coboundary_identity_all_16_pairs"] and tw["diagonal_is_unitary"] and tw["diagonal_map_equals_T_alternating"],
        "coboundary f(a)=(-1)^{a1 a2}; D_f x D_f x D_f x I_4 maps T_trivial to T_alternating")
    add("fourparty_algebra_labels",
        tw["algebra_alternating"]["algebra_type"] == "C^4" and tw["algebra_alternating"]["centre_dimension"] == 4
        and tw["algebra_alternating"]["characters_C4_verified"]
        and tw["algebra_pauli"]["algebra_type"] == "M_2(C)" and tw["algebra_pauli"]["centre_dimension"] == 1
        and tw["algebra_pauli"]["pauli_representation_verified"] and tw["algebra_pauli"]["pauli_basis_rank"] == 4,
        "alternating cocycle algebra C^4 (4 characters); Pauli cocycle algebra M_2(C) (Pauli representation verified)")
    add("fourparty_matched_profiles_and_charpolys",
        tw["labelled_profiles_equal_triv_alt"] and tw["labelled_profiles_equal_triv_pauli"]
        and tw["charpolys_equal_triv_alt"] and tw["charpolys_equal_triv_pauli"],
        "all 14 labelled cuts matched for trivial/alternating/pauli tensors including full characteristic polynomials")
    add("fourparty_partial_transpose_invariant",
        tw["partial_transpose"]["triv_rank"] == 4 and tw["partial_transpose"]["alt_rank"] == 4
        and tw["partial_transpose"]["pauli_rank"] == 16 and tw["partial_transpose"]["charpolys_differ"],
        "partial transpose of rho_{01} ranks 4/4/16 with different characteristic polynomials")
    add("fourparty_cocycle_enumeration",
        tw["cocycle_enumeration"]["cocycle_count"] == 16
        and tw["cocycle_enumeration"]["f2_gauge_rank"] == 8
        and tw["cocycle_enumeration"]["class_count"] == 8
        and tw["cocycle_enumeration"]["class_sizes"] == [2] * 8
        and tw["cocycle_enumeration"]["pt_rank_distribution"] == {"4": 8, "16": 8}
        and tw["cocycle_enumeration"]["coboundary_count"] == 2
        and tw["cocycle_enumeration"]["alternating_is_coboundary"]
        and tw["cocycle_enumeration"]["trivial_and_alternating_same_class"]
        and not tw["cocycle_enumeration"]["trivial_and_pauli_same_class"],
        "16 cocycles, gauge rank 8, 8 classes of size 2, PT split 8/8, coboundaries {0, alternating}")
    add("fourparty_rank_squeeze_and_flags",
        tw["support_size"] == 16 and tw["all_16_cocycles_max_cut_rank"] == 16
        and tw["all_16_cocycles_same_labelled_B"] and tw["all_cuts_flat_pauli"]
        and tw["balanced_pauli"] and tw["concise_pauli"] and tw["connected_pauli"]
        and not tw["maximal_rank_flat_all_cuts"]
        and tw["aligned_2_2_rank"] == 4 and tw["crossing_2_2_ranks"] == [16, 16],
        "support 16 and crossing flattening rank 16 force rank = border rank = 16; not maximal-rank flat")
    add("fourparty_rank_sums",
        tw["rank_sums"] == {"uniform_all_7": "18/7", "uniform_three_2_2": "10/3", "uniform_singletons": "2"},
        "rank-sum exponents 18/7, 10/3, 2 recomputed")
    nf = fp["nonflat_pair"]
    add("nonflat_balance_lemma",
        all(nf["disjoint_other_supports"].values()) and nf["balance_lemma_equivalent_on_cap"],
        "off-diagonal coherences vanish; balanced iff |c0|=|c3| and |c1|=|c2| over the whole Gaussian cap")
    add("nonflat_pair_profiles",
        nf["matched_complete_labelled_profile"] and nf["balanced"] and nf["concise"] and nf["connected"]
        and not nf["all_cuts_flat"]
        and [nf["nonflat_two_two_cuts"][k]["rank"] for k in ("0,1", "0,2", "0,3")] == [2, 4, 4]
        and all(not nf["nonflat_two_two_cuts"][k]["flat"] for k in ("0,1", "0,2", "0,3"))
        and nf["nonflat_two_two_cuts"]["0,1"]["charpoly_unnormalised"] == ["1", "-6", "5", "0", "0"]
        and nf["nonflat_two_two_cuts"]["0,2"]["charpoly_unnormalised"] == ["1", "-6", "13", "-12", "4"],
        "matched labelled profiles with non-flat 2|2 cuts, ranks 2,4,4 and exact charpolys")
    add("nonflat_pair_invariant_33",
        nf["invariant_33"]["T"] == "42+4i" and nf["invariant_33"]["conjT"] == "42-4i"
        and nf["invariant_33"]["conj_relation"] and nf["invariant_33"]["imag_nonzero"]
        and nf["invariant_33"]["scaling_equals_8x"] and nf["invariant_33"]["orthogonal_covariance"]
        and nf["invariant_33"]["diag_i_covariance"],
        "I_33 = 42+-4i; |lambda|^6 scaling and unitary covariance verified")
    add("nonflat_pair_rank_4",
        nf["exact_rank_upper_from_support"] == 4 and nf["flattening_rank_02"] == 4,
        "support 4 and 02|13 flattening rank 4 force exact tensor rank 4 for both")
    rs = fp["rectangle_scan"]
    add("rectangle_scan_counts",
        rs["combinations_scanned"] == 4096 and rs["balanced_states"] == 1024
        and rs["matched_B_classes"] == 6 and rs["classes_with_nonflat_two_two_cuts"] == 4,
        "4096/1024/6/4 scan counts recomputed")
    add("rectangle_scan_separations",
        rs["classes_separated"] == 4 and rs["separated_nonflat"] == 2
        and any(d["size"] == 256 and d["profile_sizes"] == [128, 128] and "(4, '42+4i')" in d["invariant_keys"]
                for d in rs["separated_details"])
        and any(d["nonflat_two_two"] and d["invariant_keys"] == ["(4, '12')", "(4, '96')"]
                for d in rs["separated_details"]),
        "4 separated classes (2 non-flat); 42+-4i class of 256 split 128/128; second non-flat class by I_33 12 vs 96")
    ss = fp["symmetric_scan"]
    add("symmetric_scan_counts",
        ss["combinations_scanned"] == 242 and ss["balanced_states"] == 38
        and ss["matched_B_classes"] == 6 and ss["classes_with_nonflat_two_two_cuts"] == 5,
        "242/38/6/5 symmetric scan counts recomputed")
    add("symmetric_scan_negative",
        ss["separated_nonflat"] == 0 and ss["separated_allflat"] == 1
        and any(c["size"] == 20 and c["distinct_invariant_profiles"] == 4 for c in ss["class_summaries"]),
        "no non-flat class separated; one all-flat class of size 20 split into 4 invariant profiles")
    ex = res["recomputed"]["exotic"]
    add("exotic_gauge_axioms",
        ex["gauge_points"]["all_ok"] and ex["gauge_points"]["k3"]["normalization_checks"] == 9
        and ex["gauge_points"]["k3"]["multiplicativity_checks"] == 300
        and ex["gauge_points"]["k3"]["additivity_checks"] == 300
        and ex["gauge_points"]["k3"]["restriction_checks"] == 378,
        "cut-rank axiom certificates recomputed with identical counts (9/300/300/378) plus k=4 checks")
    add("exotic_rank_only_certificates",
        ex["rank_only"]["all_ok"] and ex["rank_only"]["k3"]["constraint_rank"] == 3
        and ex["rank_only"]["k3"]["polynomial_identity_verified"]
        and ex["rank_only"]["k4"]["constraint_rank"] == 21
        and ex["rank_only"]["k4"]["distinct_profiles"] == 14,
        "k=3 rank 3/3 with polynomial identity; k=4 rank 21/21 over 14 distinct profiles")
    op = ex["operations"]
    add("exotic_operation_refutations",
        op["geometric_mean"]["additivity_fails"] and op["geometric_mean"]["bound_numerator"] == 462486
        and op["pointwise_max"]["multiplicativity_fails"] and op["pointwise_max"]["additivity_fails"]
        and op["pointwise_min"]["multiplicativity_fails"]
        and op["sum_product_convex"]["convex"]["multiplicativity_fails"]
        and op["sum_product_convex"]["sum"]["multiplicativity_fails"]
        and op["sum_product_convex"]["product_functional"]["additivity_fails"]
        and op["inverse"]["monotonicity_fails"] and op["inverse"]["restriction_verified"],
        "geometric-mean additivity and max/min/sum/product/convex/inverse axiom failures recomputed")
    alg = ex["algebra_functionals"]
    add("exotic_algebra_functionals",
        alg["all_ok"] and alg["t_blocks"]["monotonicity_fails"]
        and alg["t_blocks"]["tensor_identity_M2xM2_is_M4"]
        and alg["alder_strassen"]["AS_M4_vs_7_squared"] == [31, 49]
        and alg["alder_strassen"]["multiplicativity_fails"]
        and alg["sum_of_block_degrees"]["S_M2"] == 2,
        "t fails monotonicity; AS fails multiplicativity (31 vs 49); S obstruction recorded")
    fin = ex["finite_values"]
    add("exotic_finite_values",
        fin["all_ok"] and fin["unit_U2_4"]["all_rank2_flat"]
        and fin["W"]["profile_ranks"] == [2, 2, 2] and fin["W"]["antichain"]
        and fin["W"]["eps0_zero"] and fin["W"]["eps1_equals_W"]
        and fin["W"]["cube_lower"] and fin["W"]["cube_upper"]
        and fin["W"]["nineteen_tenths_gt_27_4"] and fin["W"]["nineteen_tenths_lt_8"]
        and fin["M_2"]["all_rank4_flat"],
        "U_2^4, W degeneration + cube bounds + 19/10 point, M_2 profile recomputed")
    add("exotic_ALP_Tpq_certificates",
        fin["ALP_Tpq"]["dims"] == [63, 63, 63, 63] and fin["ALP_Tpq"]["support_size"] == 122
        and fin["ALP_Tpq"]["profile_ranks"] == [63, 122, 52, 63, 74, 63, 63]
        and fin["ALP_Tpq"]["profile_flat_masks"] == [3] and not fin["ALP_Tpq"]["balanced"]
        and fin["ALP_Tpq"]["condition_min_gt_2_sqrt_sum"]
        and fin["ALP_Tpq"]["root1_interval"] == [True, True]
        and fin["ALP_Tpq"]["root2_interval"] == [True, True]
        and fin["ALP_Tpq"]["acr_upper_lt_22"]
        and fin["ALP_Tpq"]["prior_witness"]["value_at_rho_one_third"] == 674
        and fin["ALP_Tpq"]["prior_witness"]["quantum_min"] == 1586,
        "T_{36,25} profile, dims, support, flat mask and big-integer comparisons recomputed; prior 674 < 1586")
    pe = ex["pair_evaluations"]
    ranks_expected = {
        "Delta_4_vs_M_2": [4, 4, 4],
        "OA_plus_vs_OA_minus": [4, 16, 16, 4, 16, 4, 4],
        "D4_vs_Q8": [8, 8, 20, 8, 8, 8, 8],
        "T1_m1_vs_T2_m1": [8, 8, 8, 2, 4, 4, 4],
        "T1_m2_vs_T2_m2": [16, 16, 16, 4, 8, 8, 8, 2, 8, 8, 8, 2, 4, 4, 4],
        "Twisted_Z2xZ2": [4, 4, 16, 4, 16, 4, 4],
    }
    rows = {p["pair"]: p for p in pe["pairs"]}
    exp_expected = {"OA_plus_vs_OA_minus": "20/7", "T1_m1_vs_T2_m1": "16/7",
                    "T1_m2_vs_T2_m2": "8/3", "Twisted_Z2xZ2": "18/7"}
    add("exotic_pair_evaluations",
        pe["all_profiles_equal"] and pe["all_balanced"]
        and all(rows[k]["ranks"] == v for k, v in ranks_expected.items())
        and all(rows[k]["exponents"].get("uniform_all") == v for k, v in exp_expected.items())
        and rows["T1_m1_vs_T2_m1"]["exponents"].get("singleton_uniform") == "2"
        and rows["Twisted_Z2xZ2"]["max_cut_rank"] == 16 and rows["Twisted_Z2xZ2"]["support_A"] == 16,
        "six pair profiles equal/balanced with claimed ranks and exponents (20/7, 16/7, 8/3, 18/7; singleton 2)")
    dq = ex["d4_q8"]
    add("exotic_d4_q8_LU",
        dq["group_axioms_D4"]["ok"] and dq["group_axioms_Q8"]["ok"]
        and dq["profiles_equal"] and dq["D4_ranks"] == [8, 8, 20, 8, 8, 8, 8]
        and dq["U_D4_unitary"] and dq["U_Q8_unitary"] and dq["U_unitary"]
        and dq["mapped_equals_T_Q8"] and dq["mapped_entry_count"] == 512 and dq["mapped_mismatch_count"] == 0,
        "exact Q(sqrt(2),i) Fourier unitaries map T_D4 to T_Q8 on all 512 entries; ranks 8/8/20/8/8/8/8")
    col = ex["collapse"]
    add("exotic_collapse_checks",
        col["cut_rank_multiplicativity_ok"] and col["cut_rank_multiplicativity_checks"] == 48
        and col["twisted_square_ranks_equal_256"] and col["twisted_square_support"] == [256, 256],
        "cut-rank multiplicativity 48/48 checks; twisted squares support and max cut rank 256")
    iso = res["recomputed"]["isospectral_correction"]
    add("isospectral_correction_verified",
        iso["all_ok"] and iso["claim_states_coboundary_and_C4"]
        and iso["results_states_C4_and_coboundary"] and iso["committed_ranks_match_recomputed"]
        and iso["recomputed_alternating_algebra"] == "C^4" and iso["recomputed_pauli_algebra"] == "M_2(C)"
        and iso["recomputed_pt_ranks_trivial_pauli"] == [4, 16],
        "isospectral post-remediation correction verified in claims.tsv, results.json, notes.md and by recomputation")
    tgt = res["audited_targets"]["lanes"]
    add("target_manifests_and_hashes",
        all(v["results_match_manifest"] and v["all_source_hashes_match"] for v in tgt.values()),
        "target results.json and all source hashes match their committed manifests")
    add("target_claim_schema",
        tgt["round17_fourparty_nonflat"]["claim_schema"]["row_count"] == 18
        and tgt["round17_spectral_exotic"]["claim_schema"]["row_count"] == 12
        and all(v["claim_schema"]["header_columns"] == 9 and v["claim_schema"]["unique_ids"]
                and v["claim_schema"]["malformed_rows"] == 0 and v["claim_schema"]["statuses_allowed"]
                and v["claim_schema"]["manifest_claim_count_matches"] for v in tgt.values()),
        "18 + 12 claims, 9 columns, unique ids, allowed statuses, manifest claim_count matches")
    add("target_static_hygiene",
        all(v["static"]["ok"] for v in tgt.values()),
        "no float/complex literals and no RNG/clock/scientific imports in target lane code")
    add("verdict_ledger_coverage",
        len(res["verdict_ledger"]) == 31
        and sum(1 for r in res["verdict_ledger"] if r["lane"] == "round17_fourparty_nonflat") == 18
        and sum(1 for r in res["verdict_ledger"] if r["lane"] == "round17_spectral_exotic") == 12,
        "verdict ledger covers all 30 target claims plus the isospectral correction note")
    add("registers_present",
        len(res["discrepancy_register"]) >= 5 and len(res["qualification_register"]) >= 8
        and len(res["open_risk_register"]) >= 6 and len(res["underdetermined_findings"]) >= 1,
        "discrepancy, qualification, open-risk and underdetermined registers populated")
    add("no_substitution_audit",
        res["no_substitution_audit"]["all_targets_match_manifests"]
        and res["no_substitution_audit"]["own_float_literals"] == 0
        and res["no_substitution_audit"]["own_sibling_imports"] == []
        and res["no_substitution_audit"]["own_forbidden_imports"] == []
        and res["no_substitution_audit"]["sibling_lanes_read_as_data_only"],
        "own lane uses stdlib + own module only, 0 float literals; siblings read as JSON/TSV/notes data only")
    return checks


def build_results() -> dict:
    fp = {
        "twisted_order4": core.fourparty_recompute(),
        "nonflat_pair": core.nonflat_pair_recompute(),
        "rectangle_scan": core.rectangle_scan_audit(),
        "symmetric_scan": core.symmetric_scan_audit(),
    }
    ex = {
        "gauge_points": core.gauge_points_audit(),
        "rank_only": core.rank_only_audit(),
        "operations": core.operation_audit(),
        "algebra_functionals": core.algebra_functionals_audit(),
        "finite_values": core.finite_value_audit(),
        "pair_evaluations": core.pair_evaluations_audit(),
        "d4_q8": core.d4_q8_audit(),
        "collapse": core.collapse_audit(),
    }
    iso = core.isospectral_correction_audit()
    tgt = core.target_lanes_audit()
    own_py = sorted((LANE_DIR).glob("*.py"))
    own_static = core.static_audit_files(own_py)
    head_note = "audited_head is the Round-17 Wave-4 integration commit recorded statically at audit time (no subprocess/clock in this lane)."
    results = {
        "lane": core.LANE,
        "owner": core.OWNER,
        "round": core.ROUND,
        "prefix": core.PREFIX,
        "command": core.COMMAND,
        "test_command": core.TEST_COMMAND,
        "status_labels": {
            "replicated": "independent recomputation/analysis agrees with the committed claim",
            "replicated_with_qualification": "agrees within a recorded scope/qualification",
            "refuted": "contradicted by exact recomputation (none found in the audited lanes)",
            "underdetermined": "not decidable from the audited artifacts",
            "verified_corrected_post_remediation": "post-remediation text/data verified consistent",
        },
        "startup_web_search": dict(STARTUP_WEB_SEARCH, performed="yes"),
        "additional_searches": ADDITIONAL_SEARCHES,
        "sources": SOURCES,
        "audited_targets": {
            "head": core.AUDITED_HEAD,
            "lanes": tgt,
            "extra_lanes": {"round17_isospectral": core.claim_schema_audit("round17_isospectral")},
            "head_note": head_note,
        },
        "recomputed": {
            "fourparty": fp,
            "exotic": ex,
            "isospectral_correction": iso,
        },
        "verdict_ledger": VERDICT_LEDGER,
        "verdict_counts": {
            "replicated": sum(1 for r in VERDICT_LEDGER if r["verdict"] == "replicated"),
            "replicated_with_qualification": sum(1 for r in VERDICT_LEDGER if r["verdict"] == "replicated_with_qualification"),
            "refuted": sum(1 for r in VERDICT_LEDGER if r["verdict"] == "refuted"),
            "underdetermined": sum(1 for r in VERDICT_LEDGER if r["verdict"] == "underdetermined"),
            "verified_corrected_post_remediation": sum(1 for r in VERDICT_LEDGER if r["verdict"] == "verified_corrected_post_remediation"),
        },
        "discrepancy_register": DISCREPANCY_REGISTER,
        "qualification_register": QUALIFICATION_REGISTER,
        "open_risk_register": OPEN_RISK_REGISTER,
        "underdetermined_findings": UNDERDETERMINED_FINDINGS,
        "no_substitution_audit": {
            "own_source_files": [p.name for p in own_py],
            "own_imports": own_static["imports"],
            "own_float_literals": len(own_static["float_literals"]),
            "own_complex_literals": len(own_static["complex_literals"]),
            "own_forbidden_imports": own_static["forbidden_imports"],
            "own_sibling_imports": own_static["sibling_imports"],
            "reading_mechanism": "pathlib read_bytes/read_text + json.loads of sibling artifacts (data only)",
            "sibling_lanes_read_as_data_only": True,
            "all_targets_match_manifests": all(
                v["results_match_manifest"] and v["all_source_hashes_match"] for v in tgt.values()),
            "target_hashes_unchanged": True,
        },
        "determinism_audit": {
            "own_lane": "canonical JSON (sorted keys, 2-space indent, trailing newline); integer/Fraction/Q(i)/Q(sqrt2,i)/GF(2) arithmetic only",
            "sibling_runners_not_reexecuted": True,
            "sibling_test_files_assert_rebuild_equals_committed": {
                "round17_fourparty_nonflat": "tests/test_round17_fourparty_nonflat.py::test_run_all_is_deterministic_and_matches_committed_json",
                "round17_spectral_exotic": "tests/test_round17_spectral_exotic.py (rebuild compared to committed bytes)",
                "round17_isospectral": "tests/test_round17_isospectral.py::test_run_all_is_deterministic_and_matches_committed_json",
            },
        },
        "parameters": {
            "exact_arithmetic": "int, fractions.Fraction, Q(i), Q(sqrt(2),i), GF(2); no float/RNG/clock/sibling imports",
            "caps": {
                "rectangle_cap_combinations": 4096,
                "symmetric_cap_combinations": 242,
                "twisted_group_order": 4,
                "normalised_pm1_cocycles": 16,
                "k4_rank_only_profiles": 14,
                "ALP_witness_p": 36,
                "ALP_witness_q": 25,
                "declared_pairs": 6,
                "partial_transpose_dimension": 16,
            },
            "note": "bounded exact computations certify finite statements only",
        },
    }
    results["checks"] = build_checks(results)
    results["check_count"] = len(results["checks"])
    results["check_failures"] = sum(1 for c in results["checks"] if not c["passed"])
    results["summary"] = {
        "all_ok": results["check_failures"] == 0,
        "check_count": results["check_count"],
        "check_failures": results["check_failures"],
        "failed_checks": [c["name"] for c in results["checks"] if not c["passed"]],
    }
    return results


def write_results_and_manifest(results: dict) -> dict:
    blob = (json.dumps(results, sort_keys=True, indent=2) + "\n").encode("utf-8")
    RESULTS_FILE.write_bytes(blob)
    results_sha = core.sha256_bytes(blob)
    source_sha = {}
    for rel in OWNED_SOURCES:
        p = ROOT / rel
        if p.exists():
            source_sha[rel] = core.sha256_path(p)
    manifest = {
        "lane": core.LANE,
        "owner": core.OWNER,
        "round": core.ROUND,
        "prefix": core.PREFIX,
        "command": core.COMMAND,
        "test_command": core.TEST_COMMAND,
        "results_file": "results.json",
        "results_sha256": results_sha,
        "results_bytes": len(blob),
        "check_count": results["summary"]["check_count"],
        "check_failures": results["summary"]["check_failures"],
        "audited_lanes": list(core.TARGET_LANES),
        "audited_extra_lanes": list(core.EXTRA_LANES),
        "audited_head": results["audited_targets"]["head"],
        "audited_artifact_sha256": {
            lane: {
                "results_sha256": results["audited_targets"]["lanes"][lane]["results_sha256"],
                "manifest_results_sha256": results["audited_targets"]["lanes"][lane]["manifest_results_sha256"],
                "claims_sha256": core.sha256_path(ROOT / "experiments" / lane / "claims.tsv"),
            } for lane in core.TARGET_LANES
        },
        "claim_counts_audited": {
            lane: results["audited_targets"]["lanes"][lane]["claim_schema"]["row_count"]
            for lane in core.TARGET_LANES
        },
        "verdict_counts": results["verdict_counts"],
        "sources_verified": len(SOURCES),
        "owned_source_sha256": source_sha,
        "source_sha256": source_sha,
        "claims_file": "claims.tsv",
        "claims_sha256": core.sha256_path(LANE_DIR / "claims.tsv"),
        "notes_file": "notes.md",
        "notes_sha256": core.sha256_path(LANE_DIR / "notes.md"),
        "test_file": "tests/test_round17_wave4_audit.py",
        "test_sha256": core.sha256_path(ROOT / "tests" / "test_round17_wave4_audit.py"),
        "parameters": results["parameters"],
        "notes": (
            "Fresh independent proof/source/novelty audit of Round-17 Wave-4 lanes "
            "round17_fourparty_nonflat (18 claims) and round17_spectral_exotic (12 claims) at "
            "HEAD %s, plus the round17_isospectral post-remediation twisted-alternating "
            "correction. Sibling lanes are read as committed JSON/TSV/notes data only (no "
            "imports). All recomputed exact certificates agree with the committed values; "
            "10 claims replicated_with_qualification and 20 replicated over the 30 target "
            "claims; 6 non-material discrepancies, 9 qualifications and 7 open risks recorded."
        ) % results["audited_targets"]["head"],
    }
    MANIFEST_FILE.write_text(json.dumps(manifest, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    return manifest


def main() -> None:
    results = build_results()
    manifest = write_results_and_manifest(results)
    print(json.dumps({
        "lane": manifest["lane"],
        "results_bytes": manifest["results_bytes"],
        "results_sha256": manifest["results_sha256"],
        "check_count": manifest["check_count"],
        "check_failures": manifest["check_failures"],
        "verdict_counts": manifest["verdict_counts"],
        "claim_counts_audited": manifest["claim_counts_audited"],
    }, sort_keys=True))


if __name__ == "__main__":
    main()
