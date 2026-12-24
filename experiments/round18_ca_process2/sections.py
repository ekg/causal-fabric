"""Deterministic sections for Round-18 lane `round18_ca_process2` (R18CP2-).

Assembles declared conventions, analytic theorem statements, exact bounded
certificates, degeneracies, obstruction register, primary-source provenance and
a 16-check registry.  No floating point, randomness or wall clock is used.
"""

from __future__ import annotations

import hashlib
import re
from math import gcd
from pathlib import Path

from . import core

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent


def _sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _norm_quote(q: str) -> str:
    return re.sub(r"\s+", " ", q).strip()


def _quote_record(raw: str) -> dict:
    text = _norm_quote(raw)
    return {"text": text, "quote_sha256": _sha256_text(text)}


# ---------------------------------------------------------------------------
# Declared conventions and caps
# ---------------------------------------------------------------------------

CAPS = {
    "family_certificate_h_max": 5,
    "family_certificate_k_max": 12,
    "rule150_extension_k_max": 30,
    "unit_criterion_h_max": 4,
    "unit_criterion_n_max": 60,
    "duality_spectrum_n_list": [4, 5, 7, 8],
    "shared_layout_h_max": 3,
    "shared_layout_k_max": 5,
    "layout_invariance_h_max": 3,
    "layout_invariance_k_max": 3,
    "fixed_layout_power_h_max": 4,
    "fixed_layout_power_k_max": 8,
    "fixed_layout_power_m_max": 4,
    "frobenius_h_max": 4,
    "frobenius_k_max": 6,
    "frobenius_a_max": 3,
    "q_power_table_h_max": 3,
    "q_power_table_k_max": 4,
    "q_power_table_m_max": 3,
    "composition_n_list": [7, 8, 10, 11, 12, 13],
    "composition_h_max": 3,
    "radius_one_n_min": 3,
    "radius_one_n_max": 40,
    "unit_census_n_max": 12,
    "bridge_truth_table_n_max": 8,
    "negative_examples_n_max": 12,
}

CONVENTIONS = {
    "lane": "round18_ca_process2",
    "owner": "round18-ca-process2",
    "prefix": "R18CP2-",
    "round": 18,
    "model": "P2: deterministic layered translation-invariant Boolean processes on a periodic ring, with declared integer cost coordinates and layout-minimised coordinates",
    "fields": {
        "rules_and_codes": "GF(2) bit-mask polynomials in R_n = GF(2)[S]/(S^n + 1)",
        "boundary_tensors": "Q (0/1 graph tensors, amplitudes 1, unnormalised)",
        "spectra": "exact eigenvalue multisets of Tr_{A^c}|T><T|/<T,T> over Q on all nonempty proper labelled leg cuts A",
        "costs": "exact Python integers / rationals only (no floats)",
    },
    "definitions": {
        "ring": "R_n = GF(2)[S]/(S^n + 1) = GF(2)[S]/(S^n - 1); mask bit e is coefficient of S^e, 0 <= e < n",
        "cyclic_product": "GF(2) convolution reduced mod S^n + 1; ring_mul(a,b,n)",
        "circulant_map": "P_p row i bit j iff bit ((j-i) mod n) of p is set; (p*x)_i = sum_e p_e x_{i-e}",
        "sigma_m": "ring endomorphism S -> S^m, exponent map e -> m*e mod n; for m in U_n=(Z/n)^* it is a ring automorphism and a cell relabeling",
        "rev": "ring automorphism e -> -e mod n (cell reflection)",
        "tau": "duality involution tau(p) = rev(p^{-1}) on units p; tau^2 = id and tau commutes with sigma_m",
        "rho": "rho(p) = max_{e in supp(p)} min(e, n-e), with rho(1)=0",
        "rho_circ": "rho^circ(p) = min_{m in U_n} rho(sigma_m(p)); exact layout-minimised circular radius",
        "signed_window": "W(p) = max(0,b) - a where a=min and b=max of signed representatives of supp(p) in (-n/2, n/2] (n/2 maps to +n/2 for even n)",
        "span_circ": "span^circ(p) = min_{m in U_n} W(sigma_m(p))",
        "q_min": "for a GF(2)-linear local rule p, the causal streaming-transducer minimum state count is q_min(p)=2^{W(p)}; layout-min version q^circ(p)=2^{span^circ(p)}",
        "family_ball": "B_h = sum_{a=-h}^{h} S^a, d = 2h+1 (the (2h+1)-cyclic rule); h >= 1",
        "family_inverse": "D_k(S^d) = sum_{i=-k}^{k} S^{di}; declared pairs have n = d k + h or n = d k + h + 1, k >= 1",
        "identity_tau0": "identity p=1 has the empty tau=0 presentation with depth, radius sum, causal area, communication volume, spacetime volume and interlayer memory all 0; its streaming state count is 1 (single state, W=0); the formula Omega^circ = n(2rho^circ+1) is restricted to p != 1",
        "n4_degeneracy": "at n=4, h=1,k=1 gives B_1 = D_1(S^3) = 1+S+S^3 = Q_4, self-inverse; all 8 units of R_4 are tau-fixed and there are 0 distinct matched pairs",
        "class_D": "class D = all deterministic layered translation-invariant Boolean presentations on Z_n with arbitrary local Boolean layers of radius R_s (linear or nonlinear); boundary map f and dependency radius dep(f)",
        "costs": "for a presentation C: tau=depth, R=max_s R_s, Sigma=sum_s R_s, A=R*tau, Omega=n*sum_s(2R_s+1), V=n*tau, M_peak=0 if tau<=1 else n, M_cum=n*max(tau-1,0)",
        "tensor_minima": "A_min(T)=min_C A(C), one-layer radius = min{R(C):tau=1}, Omega_min(T)=min_C Omega(C); layout-min values are minima over m in U_n of the corresponding cost of T_{sigma_m(p)}",
        "p_spectral_blindness": "B(T) is the complete labelled boundary spectrum; layout-invariant/rule-level costs rho^circ, span^circ, q^circ are not functions of B(T) (priority/identity proven by matched family)",
    },
    "exact_arithmetic_flags": {
        "floats_used": False,
        "randomness_used": False,
        "wall_clock_used": False,
        "third_party_library_used": False,
        "sibling_lane_import_used": False,
        "extended_euclid_inverses": True,
        "gf2_gaussian_elimination": True,
        "exact_integer_combinatorics": True,
    },
    "startup_web_activity": {
        "web_search_response_ids": ["my0z3k3ak7vvrb"],
        "fetch_content_response_ids": [
            "my0z3qmqvhrxik",
            "my0z3ntvkjz6r6",
            "my0z3ycj7tvfuj",
            "my0z3xfm5ymzjx",
        ],
    },
    "caps": CAPS,
}

# ---------------------------------------------------------------------------
# Primary sources (exact records and normalized quote hashes)
# ---------------------------------------------------------------------------

SOURCES = [
    {
        "key": "HSMR2019",
        "title": "A closed formula for the inverse of a reversible cellular automaton with (2R+1)-cyclic rule",
        "authors": "D. Hernandez Serrano, A. Martin del Rey",
        "venue": "Applied Mathematics and Computation 357 (2019) 23-34",
        "year": 2019,
        "doi": "10.1016/j.amc.2019.03.060",
        "url": "https://gredos.usal.es/bitstream/handle/10366/161854/06%5BHM%5DAMC.pdf?isAllowed=y&sequence=1",
        "response_id": "my0z3qmqvhrxik",
        "used": (
            "Background and primary provenance for the (2h+1)-cyclic rule D_h(x), the "
            "dipolynomial lemma D_n = D_{n-1} = 1 in R_n (Lemma 1(b,c)), the product "
            "identity D_a(x) D_{b/(2a+1)}(x^{2a+1}) = D_{a+b}(x) (Proposition 1), and "
            "the general inverse formula (Theorem 1 / Theorem 2 with the CES algorithm). "
            "Our declared two residue classes r in {h,h+1} are the special t=0/offset "
            "cases of that general formula; the lane proves the subclass and all cost "
            "theorems self-containedly."
        ),
        "quotes": [
            _quote_record(
                "In this paper we give a closed formula for the inverse rule of a reversible "
                "( 2 R + 1 ) -cyclic cellular automaton with p.b.c. over the finite field F 2 "
                "for any value of the neighbourhood radius R ."
            ),
            _quote_record(
                "Theorem 1. Let N = 2 R + 1 and n = Nk + r , where r ≤ R and ( N , n ) = 1 ."
            ),
            _quote_record(
                "Proposition 1. We have: D a ( x ) D b 2 a + 1 ( x 2 a + 1 ) = D a + b ( x ) ."
            ),
        ],
        "caveat": (
            "Repository PDF copy of the published Elsevier article; extracted spacing is "
            "normalized for quotes. The paper assumes n >= 2R+1 and the reversibility "
            "condition (n,2R+1)=1; the CES algorithm covers all residues, while this lane "
            "uses only the two uniform residues r in {R,R+1}. Attribution of the R=1 case "
            "to Encinas-del Rey (2007) was not independently fetched."
        ),
    },
    {
        "key": "DELREY2013",
        "title": "A Note on the Reversibility of Elementary Cellular Automaton 150 With Periodic Boundary Conditions",
        "authors": "A. Martin del Rey",
        "venue": "Romanian Journal of Information Science and Technology 16(4) (2013) 365-372",
        "year": 2013,
        "doi": None,
        "url": "https://www.romjist.ro/content/pdf/08-amdelrey.pdf",
        "response_id": "my0z3ycj7tvfuj",
        "used": (
            "Independent provenance for Rule 150 (h=1 member of our family): "
            "reversibility iff n not 0 mod 3 (Proposition 1), transition matrix / "
            "corollary description of the inverse circulant Q_n (Corollary 4)."
        ),
        "quotes": [
            _quote_record(
                "the reversibility of ECA(150) depends on the number of cells of its cellular space."
            ),
            _quote_record(
                "Corollary 4. The inverse cellular automaton of ECA (150) when n ̸ ≡ 0 ( mod 3 ) "
                "is defined by a circulant matrix Q n , where:"
            ),
        ],
        "caveat": (
            "Journal PDF without a recorded DOI in the fetched copy; 2007 Encinas-del Rey "
            "attribution not independently fetched. Used as provenance/background only."
        ),
    },
    {
        "key": "MDPI2019R3",
        "title": "Reversibility of Symmetric Linear Cellular Automata with Radius r = 3",
        "authors": "A. Martin del Rey, R. Casado Vara, D. Hernandez Serrano",
        "venue": "Mathematics 7(9) (2019) 816",
        "year": 2019,
        "doi": None,
        "url": "https://www.mdpi.com/2227-7390/7/9/816",
        "response_id": "my0z3ntvkjz6r6",
        "used": (
            "Background only: symmetric linear CA of radius r=3 with NULL boundary "
            "conditions are reversible iff n=7k or 7k+1 (Theorem 1). Not used for any "
            "periodic-ring claim; included to delimit the null-boundary literature."
        ),
        "quotes": [
            _quote_record(
                "Theorem 1. The symmetric linear cellular automaton with r = 3 , A n , 3 , "
                "is reversible if and only if n = 7 k or n = 7 k + 1 , with k ∈ Z + ."
            ),
            _quote_record(
                "The aim of this work is to completely solve the reversibility problem for "
                "symmetric linear cellular automata with radius r = 3 and null boundary conditions."
            ),
        ],
        "caveat": (
            "Null boundary conditions, not periodic boundary conditions; different "
            "reversibility criterion from our periodic ring. No DOI asserted because the "
            "fetched page metadata was not independently resolved; background only."
        ),
    },
    {
        "key": "BORELLO_WILLEMS",
        "title": "On ideals in group algebras: an uncertainty principle and the Schur product",
        "authors": "M. Borello, W. Willems",
        "venue": "arXiv:2202.12621 (ar5iv HTML)",
        "year": 2022,
        "doi": None,
        "url": "https://ar5iv.labs.arxiv.org/html/2202.12621",
        "response_id": "my0z3xfm5ymzjx",
        "used": (
            "Background for the group-algebra uncertainty bound Theorem 2.4: "
            "|supp(f)| * rank_K(T_f) >= |G|. For a unit in R_n the multiplication map "
            "has rank n, so the bound is trivial and yields no product lower bound on "
            "|supp(p)|*|supp(p^{-1})|; this scopes our exact counterexamples."
        ),
        "quotes": [
            _quote_record(
                "First, we highlight an important link between their dimension, their minimal "
                "Hamming distance and the group order. This is a generalized version of an "
                "uncertainty principle shown in 1992 by Meshulam."
            ),
        ],
        "caveat": (
            "ar5iv HTML of an arXiv preprint; version/referee status not resolved. Used "
            "only to delimit what a standard uncertainty principle does not give; no "
            "lane theorem depends on it."
        ),
    },
]

PROVENANCE_FILES = [
    "ROUND18_BRIEF.md",
    "experiments/round18_ca_spacetime/notes.md",
    "experiments/round18_ca_spacetime/claims.tsv",
    "experiments/round18_ca_nonlinear/notes.md",
    "experiments/round18_ca_nonlinear/claims.tsv",
    "experiments/round18_ca_bridge/notes.md",
    "experiments/round18_ca_bridge/claims.tsv",
    "experiments/round18_ca_general/notes.md",
    "experiments/round18_ca_general/claims.tsv",
    "experiments/round18_ca_general/data/results.json",
    "experiments/round18_heterodox3/notes.md",
    "experiments/round18_heterodox4/notes.md",
]


def provenance_sha256() -> dict:
    out = {}
    for rel in PROVENANCE_FILES:
        p = ROOT / rel
        out[rel] = _sha256_file(p)
    return out


# ---------------------------------------------------------------------------
# Theorem statements
# ---------------------------------------------------------------------------

THEOREMS = {
    "R18CP2-01": {
        "status": "proved (declarations)",
        "title": "Declared model P2, layout-invariant cost vector and exact-arithmetic contract",
        "statement": (
            "Declare the periodic-ring model P2, ring R_n=GF(2)[S]/(S^n+1), automorphisms "
            "sigma_m (m in U_n) and rev, duality tau(p)=rev(p^{-1}), the cost coordinates "
            "(tau,R,Sigma,A,Omega,V,M_peak,M_cum), the layout-minimised coordinates "
            "rho^circ, span^circ, A^circ=rho^circ, Omega^circ, q^circ=2^{span^circ}, and "
            "class D of all deterministic layered translation-invariant Boolean processes. "
            "All arithmetic is exact integer/GF(2); finite certificates are capped as declared."
        ),
    },
    "R18CP2-02": {
        "status": "proved (all odd h>=1, all n with gcd(2h+1,n)=1)",
        "title": "Generalized (2h+1)-cyclic ball family: unit criterion, inverse closed form and distinctness",
        "statement": (
            "Let h>=1, d=2h+1, B_h=sum_{a=-h}^{h} S^a in R_n. (i) B_h is a unit iff "
            "gcd(d,n)=1. (ii) For n=d k + r with k>=1 and r in {h,h+1}, B_h^{-1}=Q_{h,k}:=D_k(S^d)="
            "sum_{i=-k}^{k} S^{di}, with support sizes 2h+1 and 2k+1 and distinct exponents. "
            "(iii) B_h and Q are symmetric, so tau(B_h)=Q and B(T_{B_h})=B(T_Q) on all labelled cuts. "
            "(iv) B_h=Q iff (h,k,n)=(1,1,4); otherwise the pair is distinct."
        ),
    },
    "R18CP2-03": {
        "status": "proved (all odd h>=1, n in the two declared residue classes)",
        "title": "Exact layout-invariant cost vector and all-n extensive separation",
        "statement": (
            "For d=2h+1, n=d k + r, r in {h,h+1}, k>=1: rho(B_h)=h, rho(Q)=floor((n-h)/2), "
            "rho^circ(B_h)=h, rho^circ(Q)=k, support 2h+1 vs 2k+1, span^circ 2h vs 2k, "
            "q^circ 2^{2h} vs 2^{2k}, layout-min causal area A^circ h vs k, one-layer "
            "layout-min radius h vs k, layout-min communication volume n d vs n(2k+1), "
            "range-capped depth D_{R0} >= ceil(h/R0) vs ceil(k/R0). For fixed h (or fixed d) "
            "as k grows, k/h, (2k+1)/(2h+1) and 2^{2(k-h)} diverge (linear in k and exponential). "
            "The h=1 case recovers the Rule-150 family with k=floor((n-1)/3)."
        ),
    },
    "R18CP2-04": {
        "status": "proved (all n; class D)",
        "title": "Dependency-cone resource bridge for arbitrary deterministic layers",
        "statement": (
            "For any presentation C in class D (arbitrary Boolean layers, linear or nonlinear) "
            "with boundary map f and radii R_s: Sigma>=dep(f), A=R*tau>=dep(f), "
            "D_{R0}>=ceil(dep(f)/R0), Omega>=n(2dep(f)+1) for tau>=1, and peak/cumulative "
            "bounds. For graph tensors T_p, dep(P_p)=rho(p) in every layout; minimising over "
            "U_n gives A^circ(T_p)=rho^circ(p), one-layer radius^circ=rho^circ(p), "
            "Omega^circ(T_p)=n(2rho^circ(p)+1) for p!=1 (identity tau=0 gives 0). This is a "
            "rule-level causal bridge, not a bridge through B(T)."
        ),
    },
    "R18CP2-05": {
        "status": "proved (all n; GF(2)-linear local rules)",
        "title": "Layout-minimised causal streaming-transducer memory theorem",
        "statement": (
            "For a GF(2)-linear local rule p with signed support interval [a,b] in (-n/2,n/2] "
            "and any causal deterministic streaming transducer of delay d>=max(0,b), the number "
            "of states satisfies |Q|>=2^{d-a}; the sliding-window machine attains 2^{W(p)} with "
            "W(p)=max(0,b)-a. Hence q_min(p)=2^{W(p)} and the layout-minimised value is "
            "q^circ(p)=2^{span^circ(p)}. On the family: q_min(B_h)=2^{2h}, "
            "q_min(Q)=2^{2 floor((n-h)/2)}, q^circ(B_h)=2^{2h}, q^circ(Q)=2^{2k}."
        ),
    },
    "R18CP2-06": {
        "status": "proved (all n; exact algebra and bounded certificates)",
        "title": "Duality, matched complete labelled spectra and layout relabeling invariance",
        "statement": (
            "For any unit p, C_p^perp=C_{tau(p)} and lambda_{C^perp}=lambda_C pointwise, so "
            "B(T_p)=B(T_{tau(p)}) on every labelled cut. Hence B(T_{B_h})=B(T_Q). The maps "
            "sigma_m (m in U_n) and rev are ring automorphisms/cell relabelings; tau commutes "
            "with sigma_m; layout-minimised coordinates rho^circ, span^circ, q^circ, A^circ, "
            "Omega^circ and support size are invariant under all sigmal and rev."
        ),
    },
    "R18CP2-07": {
        "status": "proved (all h, all n; bounded inverse-power table)",
        "title": "Repeated execution and composition: fixed-layout linear growth, Frobenius layout no-go, non-subadditivity",
        "statement": (
            "(a) For m>=1 with 2mh<n, rho(B_h^m)=m h exactly, so fixed-layout causal area "
            "grows linearly. (b) In characteristic 2, p^{2^a}=sigma_{2^a}(p); for odd n this "
            "preserves the entire layout-invariant cost vector of B_h and Q at all Frobenius "
            "powers, so layout-invariant repeated execution never grows there (all-n no-go). "
            "(c) For units, tau(ab)=tau(a)tau(b), rho(ab)<=rho(a)+rho(b), and matched spectrum "
            "pairs are closed under composition; layout-minimised radii fail subadditivity "
            "(exact n=7 witness a=2,b=25,ab=50; independent reproduction of R18CAG-10)."
        ),
    },
    "R18CP2-08": {
        "status": "proved (all n; exact bounded certificates)",
        "title": "Degeneracies, diagonal ties, sign reversal and honest limits",
        "statement": (
            "Identity p=1 has empty tau=0 presentation with all additive cost coordinates 0 "
            "and streaming state count 1; n=4 (h=1,k=1,r=1) has B_1=Q self-inverse (0 distinct "
            "pair); for k=h the pair is distinct except (1,1,4) and all layout-invariant "
            "coordinates tie exactly while fixed-layout rho may differ; for k<h the layout "
            "ordering reverses (rho^circ(B_h)=h > k=rho^circ(Q)); unconstrained depth, "
            "unbounded spacetime volume and depth-1 peak memory tie; shared-layout minimum "
            "gap is not uniformly 0/1 for h>=2 (e.g. h=2,n=12 gap 3)."
        ),
    },
    "R18CP2-09": {
        "status": "proved / independently reproduced (bounded negative findings)",
        "title": "Extremal radius-one classification and limits of general support-size separation",
        "statement": (
            "The radius-one unit masks in R_n are {1,S,S^{-1}} if 3|n and {1,S,S^{-1},B_1} "
            "otherwise; B_1 is the unique non-monomial radius-one unit orbit, and its inverse "
            "has rho^circ=floor((n-1)/3). There is no all-units layout-invariant separation "
            "from support size: exact census n<=12 finds non-monomial inverse pairs with "
            "|supp(p)|=|supp(p^{-1})|=3, support product 9<n at n=10,12, and distinct "
            "non-fixed tau-pairs with equal support and equal rho^circ (e.g. n=5, p=7, tau=26)."
        ),
    },
    "R18CP2-10": {
        "status": "proved / verified (bounded caps)",
        "title": "Spectral-blindness no-go, obstruction register and non-claims",
        "statement": (
            "No function of B(T) distinguishes the matched family pairs, while their "
            "layout-invariant costs differ whenever k!=h; for any B-factorisable estimator "
            "the worst-case error on the pair is at least |k-h|/2. All separation statements "
            "are declared-model realization-cost statements, not identifications of static "
            "obstructions with causal complexity. No geometric-price, nonlinear matched-pair, "
            "quantum/SR/physics, biological/agency, matrix-multiplication or completed-theory "
            "claim is made."
        ),
    },
    "R18CP2-11": {
        "status": "proved (exact bounded certificate ledger)",
        "title": "Exact bounded certificate ledger and reproducible deterministic runner",
        "statement": (
            "All bounded computations are exact integers/GF(2) calculations with declared caps; "
            "deterministic canonical JSON results and manifest with source hashes; no floating "
            "point, randomness, wall clock, third-party library or sibling import. Bounded "
            "certificates never promote finite facts to unbounded theorems."
        ),
    },
}

# ---------------------------------------------------------------------------
# Bounded exact certificates
# ---------------------------------------------------------------------------


def family_certificate() -> dict:
    rows = []
    failures = 0
    cases = []
    for h in range(1, CAPS["family_certificate_h_max"] + 1):
        for k in range(1, CAPS["family_certificate_k_max"] + 1):
            for r in (h, h + 1):
                cases.append((h, k, r, False))
    for k in range(CAPS["family_certificate_k_max"] + 1,
                   CAPS["rule150_extension_k_max"] + 1):
        for r in (1, 2):
            cases.append((1, k, r, True))
    for h, k, r, extension in cases:
        d = 2 * h + 1
        n = d * k + r
        B = core.ball_mask(h, n)
        Q = core.dk_mask(d, k, n)
        invB = core.ring_inv(B, n)
        invQ = core.ring_inv(Q, n)
        prod = core.ring_mul(B, Q, n)
        rcB, argB = core.rho_circ(B, n)
        rcQ, argQ = core.rho_circ(Q, n)
        spanB, sargB = core.span_circ(B, n)
        spanQ, sargQ = core.span_circ(Q, n)
        m0 = pow(d, -1, n)
        sigma_Q = core.sigma_mask(Q, m0, n)
        ballk = core.ball_mask(k, n)
        rho_std_B = core.circular_radius(B, n)
        rho_std_Q = core.circular_radius(Q, n)
        expected_rho_std_Q = (n - h) // 2
        distinct_expected = not (h == 1 and k == 1 and n == 4)
        checks = {
            "gcd_d_n_is_1": gcd(d, n) == 1,
            "unit_B": invB is not None,
            "unit_Q": invQ is not None,
            "inverse_B_equals_Q": invB == Q,
            "inverse_Q_equals_B": invQ == B,
            "product_BQ_is_1": prod == 1,
            "support_B": core.support_size(B, n) == 2 * h + 1,
            "support_Q": core.support_size(Q, n) == 2 * k + 1,
            "symmetry_B": core.rev_mask(B, n) == B,
            "symmetry_Q": core.rev_mask(Q, n) == Q,
            "tau_B_is_Q": core.tau_mask(B, n) == Q,
            "rho_std_B": rho_std_B == h,
            "rho_std_Q_formula": rho_std_Q == expected_rho_std_Q,
            "rho_circ_B": rcB == h,
            "rho_circ_Q": rcQ == k,
            "span_circ_B": spanB == 2 * h,
            "span_circ_Q": spanQ == 2 * k,
            "q_min_B": core.streaming_states(B, n) == (1 << (2 * h)),
            "q_min_Q": core.streaming_states(Q, n) == (1 << (2 * expected_rho_std_Q)),
            "q_circ_B": (1 << spanB) == (1 << (2 * h)),
            "q_circ_Q": (1 << spanQ) == (1 << (2 * k)),
            "sigma_m0_Q_is_ball_k": sigma_Q == ballk,
            "distinctness": (B != Q) == distinct_expected,
        }
        row_failures = [name for name, ok in checks.items() if not ok]
        if row_failures:
            failures += len(row_failures)
        rows.append({
            "h": h,
            "d": d,
            "k": k,
            "r": r,
            "n": n,
            "extension_rule150": extension,
            "m0_d_inverse": m0,
            "support_B": core.support_size(B, n),
            "support_Q": core.support_size(Q, n),
            "rho_std_B": rho_std_B,
            "rho_std_Q": rho_std_Q,
            "rho_circ_B": rcB,
            "rho_circ_Q": rcQ,
            "rho_circ_arg_B": argB,
            "rho_circ_arg_Q": argQ,
            "span_circ_B": spanB,
            "span_circ_Q": spanQ,
            "span_circ_arg_Q": sargQ,
            "q_min_B": core.streaming_states(B, n),
            "q_min_Q": core.streaming_states(Q, n),
            "q_circ_B": 1 << spanB,
            "q_circ_Q": 1 << spanQ,
            "omega_circ_B": n * (2 * rcB + 1),
            "omega_circ_Q": n * (2 * rcQ + 1),
            "distinct_pair": B != Q,
            "ok": not row_failures,
        })
    return {
        "rows_checked": len(rows),
        "failures": failures,
        "rows": rows,
    }


def unit_criterion_certificate() -> dict:
    rows = []
    failures = 0
    units = 0
    nonunits = 0
    for h in range(1, CAPS["unit_criterion_h_max"] + 1):
        d = 2 * h + 1
        for n in range(2, CAPS["unit_criterion_n_max"] + 1):
            B = core.ball_mask(h, n)
            invB = core.ring_inv(B, n)
            expected = gcd(d, n) == 1
            ok = (invB is not None) == expected
            if invB is not None:
                units += 1
                ok = ok and (core.ring_mul(B, invB, n) == 1)
            else:
                nonunits += 1
            if not ok:
                failures += 1
            rows.append({
                "h": h, "d": d, "n": n,
                "gcd_d_n": gcd(d, n),
                "is_unit": invB is not None,
                "expected_unit": expected,
                "ok": ok,
            })
    return {
        "rows_checked": len(rows),
        "units": units,
        "nonunits": nonunits,
        "failures": failures,
        "sample_rows": [r for r in rows if r["n"] <= 12],
        "rows": rows,
    }


def _family_pairs_upto(n_max: int):
    pairs = []
    seen = set()
    for h in range(1, 6):
        d = 2 * h + 1
        for k in range(1, 20):
            for r in (h, h + 1):
                n = d * k + r
                if n <= n_max and (h, k, r, n) not in seen:
                    seen.add((h, k, r, n))
                    pairs.append((h, k, r, n))
    pairs.sort(key=lambda x: (x[3], x[0], x[1]))
    return pairs


def duality_spectrum_certificate() -> dict:
    rows = []
    total_cuts = 0
    total_mismatches = 0
    for h, k, r, n in _family_pairs_upto(max(CAPS["duality_spectrum_n_list"])):
        if n not in CAPS["duality_spectrum_n_list"]:
            continue
        B = core.ball_mask(h, n)
        Q = core.dk_mask(2 * h + 1, k, n)
        res = core.exhaustive_lambda_compare(B, Q, n)
        res.update({"h": h, "k": k, "r": r})
        rows.append(res)
        total_cuts += res["canonical_cuts"]
        total_mismatches += res["mismatches"]
    return {
        "n_list": CAPS["duality_spectrum_n_list"],
        "pairs_checked": len(rows),
        "total_canonical_cuts": total_cuts,
        "total_mismatches": total_mismatches,
        "rows": rows,
    }


def shared_layout_certificate() -> dict:
    rows = []
    failures = 0
    for h in range(1, CAPS["shared_layout_h_max"] + 1):
        d = 2 * h + 1
        for k in range(1, CAPS["shared_layout_k_max"] + 1):
            for r in (h, h + 1):
                n = d * k + r
                B = core.ball_mask(h, n)
                Q = core.dk_mask(d, k, n)
                gaps = []
                for m in core.units_mod_n(n):
                    rb = core.circular_radius(core.sigma_mask(B, m, n), n)
                    rq = core.circular_radius(core.sigma_mask(Q, m, n), n)
                    gaps.append((abs(rb - rq), m, rb, rq))
                min_gap, argm, rb_at, rq_at = min(gaps)
                m0 = pow(d, -1, n)
                gap_m0 = abs(
                    core.circular_radius(core.sigma_mask(B, m0, n), n)
                    - core.circular_radius(core.sigma_mask(Q, m0, n), n)
                )
                expected = None
                if h == 1:
                    expected = 0 if r == 1 else 1
                ok = min_gap <= gap_m0
                if expected is not None and min_gap != expected:
                    ok = False
                if not ok:
                    failures += 1
                rows.append({
                    "h": h, "d": d, "k": k, "r": r, "n": n,
                    "shared_min_gap": min_gap,
                    "shared_min_argm": argm,
                    "rho_B_at_shared_opt": rb_at,
                    "rho_Q_at_shared_opt": rq_at,
                    "shared_gap_at_m0": gap_m0,
                    "expected_rule150_shared_min": expected,
                    "ok": ok,
                })
    return {
        "rows_checked": len(rows),
        "failures": failures,
        "max_shared_min_gap": max(r["shared_min_gap"] for r in rows),
        "rows": rows,
    }


def layout_invariance_certificate() -> dict:
    rows = []
    failures = 0
    for h in range(1, CAPS["layout_invariance_h_max"] + 1):
        d = 2 * h + 1
        for k in range(1, CAPS["layout_invariance_k_max"] + 1):
            for r in (h, h + 1):
                n = d * k + r
                B = core.ball_mask(h, n)
                Q = core.dk_mask(d, k, n)
                for label, mask in (("B", B), ("Q", Q)):
                    tau0 = core.tau_mask(mask, n)
                    rc0 = core.rho_circ(mask, n)[0]
                    sp0 = core.span_circ(mask, n)[0]
                    s0 = core.support_size(mask, n)
                    orbit_rho = sorted(
                        core.circular_radius(core.sigma_mask(mask, m, n), n)
                        for m in core.units_mod_n(n)
                    )
                    for m in core.units_mod_n(n):
                        sm = core.sigma_mask(mask, m, n)
                        ok = (
                            core.support_size(sm, n) == s0
                            and core.rho_circ(sm, n)[0] == rc0
                            and core.span_circ(sm, n)[0] == sp0
                            and core.rev_mask(sm, n) == core.sigma_mask(core.rev_mask(mask, n), m, n)
                        )
                        if tau0 is not None:
                            ok = ok and (
                                core.tau_mask(sm, n) == core.sigma_mask(tau0, m, n)
                            )
                        if not ok:
                            failures += 1
                    rows.append({
                        "h": h, "k": k, "r": r, "n": n, "member": label,
                        "rho_circ": rc0, "span_circ": sp0, "support": s0,
                        "rho_orbit_sorted": orbit_rho,
                        "ok": True,
                    })
    return {
        "rows_checked": len(rows),
        "failures": failures,
        "rows": rows,
    }


def repeated_execution_certificate() -> dict:
    fixed_rows = []
    fixed_failures = 0
    for h in range(1, CAPS["fixed_layout_power_h_max"] + 1):
        d = 2 * h + 1
        for k in range(1, CAPS["fixed_layout_power_k_max"] + 1):
            for r in (h, h + 1):
                n = d * k + r
                B = core.ball_mask(h, n)
                for m in range(1, CAPS["fixed_layout_power_m_max"] + 1):
                    if 2 * m * h >= n:
                        continue
                    p = core.ring_pow(B, m, n)
                    rr = core.circular_radius(p, n)
                    ok = rr == m * h
                    if not ok:
                        fixed_failures += 1
                    fixed_rows.append({
                        "h": h, "k": k, "r": r, "n": n, "m": m,
                        "rho_B_power_m": rr, "expected": m * h, "ok": ok,
                    })
    frob_rows = []
    frob_failures = 0
    for h in range(1, CAPS["frobenius_h_max"] + 1):
        d = 2 * h + 1
        for k in range(1, CAPS["frobenius_k_max"] + 1):
            for r in (h, h + 1):
                n = d * k + r
                if n % 2 == 0:
                    continue
                B = core.ball_mask(h, n)
                Q = core.dk_mask(d, k, n)
                for label, mask in (("B", B), ("Q", Q)):
                    rc0 = core.rho_circ(mask, n)[0]
                    sp0 = core.span_circ(mask, n)[0]
                    s0 = core.support_size(mask, n)
                    for a in range(1, CAPS["frobenius_a_max"] + 1):
                        p = core.ring_pow(mask, 1 << a, n)
                        sig = core.sigma_mask(mask, 1 << a, n)
                        ok = (
                            p == sig
                            and core.rho_circ(p, n)[0] == rc0
                            and core.span_circ(p, n)[0] == sp0
                            and core.support_size(p, n) == s0
                        )
                        if label == "B" and 2 * (1 << a) * h < n:
                            ok = ok and core.circular_radius(p, n) == (1 << a) * h
                        if not ok:
                            frob_failures += 1
                        frob_rows.append({
                            "h": h, "k": k, "r": r, "n": n, "member": label, "a": a,
                            "frobenius_identity": p == sig,
                            "rho_circ_power": core.rho_circ(p, n)[0],
                            "rho_circ_base": rc0,
                            "span_circ_power": core.span_circ(p, n)[0],
                            "span_circ_base": sp0,
                            "support_power": core.support_size(p, n),
                            "support_base": s0,
                            "ok": ok,
                        })
    qpower_rows = []
    qpower_failures = 0
    for h in range(1, CAPS["q_power_table_h_max"] + 1):
        d = 2 * h + 1
        for k in range(1, CAPS["q_power_table_k_max"] + 1):
            for r in (h, h + 1):
                n = d * k + r
                B = core.ball_mask(h, n)
                Q = core.dk_mask(d, k, n)
                for m in range(1, CAPS["q_power_table_m_max"] + 1):
                    Bm = core.ring_pow(B, m, n)
                    Qm = core.ring_pow(Q, m, n)
                    tauBm = core.tau_mask(Bm, n)
                    ok = tauBm == Qm
                    if not ok:
                        qpower_failures += 1
                    qpower_rows.append({
                        "h": h, "k": k, "r": r, "n": n, "m": m,
                        "rho_Q_power_m": core.circular_radius(Qm, n),
                        "rho_circ_Q_power_m": core.rho_circ(Qm, n)[0],
                        "support_Q_power_m": core.support_size(Qm, n),
                        "span_circ_Q_power_m": core.span_circ(Qm, n)[0],
                        "tau(B^m)_equals_Q^m": ok,
                        "ok": ok,
                    })
    return {
        "fixed_layout_power_rows": len(fixed_rows),
        "fixed_layout_power_failures": fixed_failures,
        "fixed_layout_power_sample": fixed_rows[:12],
        "frobenius_rows": len(frob_rows),
        "frobenius_failures": frob_failures,
        "frobenius_sample": [r for r in frob_rows if r["a"] <= 2][:16],
        "q_power_rows": len(qpower_rows),
        "q_power_failures": qpower_failures,
        "q_power_table": qpower_rows,
    }


def composition_certificate() -> dict:
    rows = []
    failures = 0
    for n in CAPS["composition_n_list"]:
        for h in range(1, CAPS["composition_h_max"] + 1):
            d = 2 * h + 1
            a = core.ball_mask(h, n)
            if core.ring_inv(a, n) is None:
                continue
            qa = core.ring_inv(a, n)
            ta = core.rev_mask(qa, n)
            for h2 in range(1, CAPS["composition_h_max"] + 1):
                d2 = 2 * h2 + 1
                b = core.ball_mask(h2, n)
                if core.ring_inv(b, n) is None:
                    continue
                qb = core.ring_inv(b, n)
                tb = core.rev_mask(qb, n)
                ab = core.ring_mul(a, b, n)
                qab = core.ring_inv(ab, n)
                tab = core.rev_mask(qab, n) if qab is not None else None
                rhs = core.ring_mul(ta, tb, n)
                tau_ok = tab == rhs
                rho_ok = core.circular_radius(ab, n) <= (
                    core.circular_radius(a, n) + core.circular_radius(b, n)
                )
                ok = qab is not None and tau_ok and rho_ok
                if not ok:
                    failures += 1
                rows.append({
                    "n": n, "h": h, "h2": h2,
                    "d": d, "d2": d2,
                    "tau_product_ok": tau_ok,
                    "rho_subadditive": rho_ok,
                    "ok": ok,
                })
    # reproduce layout-min non-subadditivity witnesses exactly
    n = 7
    a, b, ab = 2, 25, core.ring_mul(2, 25, n)
    non_sub_n7 = {
        "n": n, "a": a, "b": b, "ab": ab,
        "rho_circ_a": core.rho_circ(a, n)[0],
        "rho_circ_b": core.rho_circ(b, n)[0],
        "rho_circ_ab": core.rho_circ(ab, n)[0],
        "sum": core.rho_circ(a, n)[0] + core.rho_circ(b, n)[0],
        "ok": core.rho_circ(ab, n)[0] > core.rho_circ(a, n)[0] + core.rho_circ(b, n)[0],
    }
    n = 8
    a8, b8 = 7, 37
    ab8 = core.ring_mul(a8, b8, n)
    non_sub_n8 = {
        "n": n, "a": a8, "b": b8, "ab": ab8,
        "span_circ_a": core.span_circ(a8, n)[0],
        "span_circ_b": core.span_circ(b8, n)[0],
        "span_circ_ab": core.span_circ(ab8, n)[0],
        "sum": core.span_circ(a8, n)[0] + core.span_circ(b8, n)[0],
        "ok": core.span_circ(ab8, n)[0] > core.span_circ(a8, n)[0] + core.span_circ(b8, n)[0],
    }
    return {
        "rows_checked": len(rows),
        "failures": failures,
        "rows": rows,
        "non_subadditivity_rho_circ_n7": non_sub_n7,
        "non_subadditivity_span_circ_n8": non_sub_n8,
    }


def radius_one_certificate() -> dict:
    rows = []
    failures = 0
    for n in range(CAPS["radius_one_n_min"], CAPS["radius_one_n_max"] + 1):
        unit_masks = []
        for m in range(8):
            mask = 0
            for bit_index, e in enumerate((0, 1, n - 1)):
                if (m >> bit_index) & 1:
                    mask ^= 1 << e
            if core.ring_inv(mask, n) is not None:
                unit_masks.append(mask)
        shifts = {1, 1 << 1, 1 << (n - 1)}
        if gcd(3, n) == 1:
            expected = shifts | {core.ball_mask(1, n)}
        else:
            expected = shifts
        ok = set(unit_masks) == expected
        if not ok:
            failures += 1
        rows.append({
            "n": n,
            "three_divides_n": n % 3 == 0,
            "unit_radius_one_masks": sorted(unit_masks),
            "expected_masks": sorted(expected),
            "ok": ok,
        })
    return {"rows_checked": len(rows), "failures": failures, "rows": rows}


def _eca30_cell0(x: int, n: int) -> int:
    l = (x >> ((0 - 1) % n)) & 1
    cbit = x & 1
    rbit = (x >> 1) & 1
    idx = 4 * l + 2 * cbit + rbit
    return (30 >> idx) & 1


def bridge_certificate() -> dict:
    rows = []
    failures = 0
    for h, k, r, n in _family_pairs_upto(CAPS["bridge_truth_table_n_max"]):
        B = core.ball_mask(h, n)
        Q = core.dk_mask(2 * h + 1, k, n)
        for label, mask in (("B", B), ("Q", Q)):
            # exact dependency set of output cell 0 from the global truth table
            deps = []
            for j in range(n):
                dependent = False
                for x in range(1 << n):
                    y0 = (core.ring_mul(mask, x, n) >> 0) & 1
                    y0_flip = (core.ring_mul(mask, x ^ (1 << j), n) >> 0) & 1
                    if y0 != y0_flip:
                        dependent = True
                        break
                if dependent:
                    deps.append(j)
            dep = max((min(j, n - j) for j in deps), default=0)
            rho_val = core.circular_radius(mask, n)
            ok = dep == rho_val
            if not ok:
                failures += 1
            rows.append({
                "h": h, "k": k, "r": r, "n": n, "member": label,
                "dependency_set": deps,
                "dep": dep,
                "rho": rho_val,
                "ok": ok,
            })
    # nonlinear ECA rule 30 dependency check on a small ring (bridge applies all D)
    nonlinear = []
    for n in (5, 6, 7):
        deps = []
        for j in range(n):
            dependent = False
            for x in range(1 << n):
                y0 = _eca30_cell0(x, n)
                y0f = _eca30_cell0(x ^ (1 << j), n)
                if y0 != y0f:
                    dependent = True
                    break
            if dependent:
                deps.append(j)
        dep = max((min(j, n - j) for j in deps), default=0)
        ok = dep == 1
        if not ok:
            failures += 1
        nonlinear.append({"rule": 30, "n": n, "dependency_set": deps, "dep": dep, "ok": ok})
    return {
        "rows_checked": len(rows),
        "failures": failures,
        "rows": rows,
        "nonlinear_rule_examples": nonlinear,
    }


def degeneracy_certificate() -> dict:
    rows = []
    failures = 0
    # identity tau=0
    identity = {
        "p": 1,
        "rho": core.circular_radius(1, 5),
        "rho_circ": core.rho_circ(1, 5)[0],
        "support": core.support_size(1, 5),
        "signed_window": core.signed_window(1, 5),
        "streaming_states": core.streaming_states(1, 5),
        "tau0_costs": {"tau": 0, "R": 0, "Sigma": 0, "A": 0, "Omega": 0, "V": 0, "M_peak": 0, "M_cum": 0},
        "ok": (
            core.circular_radius(1, 5) == 0
            and core.rho_circ(1, 5)[0] == 0
            and core.support_size(1, 5) == 1
            and core.signed_window(1, 5) == 0
            and core.streaming_states(1, 5) == 1
        ),
    }
    if not identity["ok"]:
        failures += 1
    # n=4 self-inverse
    B4 = core.ball_mask(1, 4)
    Q4 = core.dk_mask(3, 1, 4)
    n4 = {
        "n": 4, "B_mask": B4, "Q_mask": Q4,
        "equal": B4 == Q4,
        "self_inverse": core.ring_mul(B4, B4, 4) == 1,
        "rho_circ": core.rho_circ(B4, 4)[0],
        "ok": B4 == Q4 and core.ring_mul(B4, B4, 4) == 1,
    }
    if not n4["ok"]:
        failures += 1
    # diagonal k=h ties
    ties = []
    for h in range(1, 6):
        k = h
        for r in (h, h + 1):
            n = (2 * h + 1) * k + r
            B = core.ball_mask(h, n)
            Q = core.dk_mask(2 * h + 1, k, n)
            rcB = core.rho_circ(B, n)[0]
            rcQ = core.rho_circ(Q, n)[0]
            spB = core.span_circ(B, n)[0]
            spQ = core.span_circ(Q, n)[0]
            expected_distinct = not (h == 1 and n == 4)
            ok = (
                (B != Q) == expected_distinct
                and core.support_size(B, n) == 2 * h + 1
                and core.support_size(Q, n) == 2 * h + 1
                and rcB == rcQ == h
                and spB == spQ == 2 * h
                and (1 << spB) == (1 << spQ) == (1 << (2 * h))
            )
            if not ok:
                failures += 1
            ties.append({
                "h": h, "k": k, "r": r, "n": n,
                "distinct_pair": B != Q,
                "expected_distinct": expected_distinct,
                "support_B": core.support_size(B, n),
                "support_Q": core.support_size(Q, n),
                "rho_circ_B": rcB, "rho_circ_Q": rcQ,
                "span_circ_B": spB, "span_circ_Q": spQ,
                "rho_std_B": core.circular_radius(B, n),
                "rho_std_Q": core.circular_radius(Q, n),
                "ok": ok,
            })
    # sign reversal k<h
    reversals = []
    for h in (2, 3):
        k = 1
        for r in (h, h + 1):
            n = (2 * h + 1) * k + r
            B = core.ball_mask(h, n)
            Q = core.dk_mask(2 * h + 1, k, n)
            rcB = core.rho_circ(B, n)[0]
            rcQ = core.rho_circ(Q, n)[0]
            ok = rcB == h and rcQ == k and rcB > rcQ
            if not ok:
                failures += 1
            reversals.append({
                "h": h, "k": k, "r": r, "n": n,
                "rho_circ_B": rcB, "rho_circ_Q": rcQ, "ok": ok,
            })
    return {
        "failures": failures,
        "identity": identity,
        "n4": n4,
        "diagonal_tie_rows": ties,
        "sign_reversal_rows": reversals,
    }


def negative_certificate(census: dict) -> dict:
    rows = []
    failures = 0
    for ex in census["support_product_below_n_examples"][:6]:
        n = ex["n"]
        p, q = ex["p"], ex["q"]
        ok = (
            core.ring_inv(p, n) == q
            and core.support_size(p, n) == ex["support_p"]
            and core.support_size(q, n) == ex["support_q"]
            and ex["support_p"] * ex["support_q"] < n
        )
        if not ok:
            failures += 1
        rows.append({
            "n": n, "p": p, "q": q,
            "support_p": ex["support_p"], "support_q": ex["support_q"],
            "product": ex["product"], "below_n": ex["product"] < n,
            "ok": ok,
        })
    distinct_ties = []
    for ex in census["distinct_nonfixed_layout_tie_examples"][:6]:
        n = ex["n"]
        p, t = ex["p"], ex["tau_p"]
        ok = (
            p != t
            and core.tau_mask(p, n) == t
            and core.support_size(p, n) == core.support_size(t, n)
            and core.rho_circ(p, n)[0] == core.rho_circ(t, n)[0]
        )
        if not ok:
            failures += 1
        distinct_ties.append({
            "n": n, "p": p, "tau_p": t,
            "support": core.support_size(p, n),
            "rho_circ_p": core.rho_circ(p, n)[0],
            "rho_circ_tau": core.rho_circ(t, n)[0],
            "span_circ_p": core.span_circ(p, n)[0],
            "span_circ_tau": core.span_circ(t, n)[0],
            "ok": ok,
        })
    return {
        "support_product_rows": rows,
        "support_product_failures": failures,
        "distinct_nonfixed_layout_tie_rows": distinct_ties,
        "total_failures": failures,
    }


# ---------------------------------------------------------------------------
# Spectral-blindness quantitative table
# ---------------------------------------------------------------------------


def spectral_blindness_table() -> dict:
    rows = []
    for h, k, r, n in _family_pairs_upto(30):
        if k <= h:
            continue
        rows.append({
            "h": h, "k": k, "r": r, "n": n,
            "delta_A_circ": k - h,
            "estimator_error_lower_bound_at_least_half_delta": {
                "numerator": k - h,
                "denominator": 2,
                "ceil_integer": (k - h + 1) // 2,
            },
            "delta_support": (2 * k + 1) - (2 * h + 1),
            "delta_q_circ": (1 << (2 * k)) - (1 << (2 * h)),
        })
    return {
        "rows_checked": len(rows),
        "note": "for every matched pair B(T_B)=B(T_Q) exactly while layout-invariant costs differ by delta; any estimator g(F(T)) with F factoring through B has |c(T1)-g(F)|+|c(T2)-g(F)| >= delta",
        "rows": rows[:24],
    }


# ---------------------------------------------------------------------------
# Obstruction register
# ---------------------------------------------------------------------------

OBSTRUCTION_REGISTER = {
    "register": [
        {"id": "O1", "kind": "bridge scope warning", "text": "The dependency-cone bridge is from rule-level dep(f)/rho to costs, not through B(T); static spectrum never determines causal cost."},
        {"id": "O2", "kind": "proved no-go", "text": "Spectral-blindness: no function of B distinguishes the matched generalized family pairs; any B-factorisable estimator has worst-case error at least |k-h|/2."},
        {"id": "O3", "kind": "proved no-go", "text": "Layout-invariant repeated execution cannot grow along Frobenius powers p^{2^a}=sigma_{2^a}(p) for odd n; all layout-minimised coordinates are constant there for every h."},
        {"id": "O4", "kind": "honest negative", "text": "No all-units layout-invariant separation from support size: non-monomial inverse pairs with support 3 on both sides and product 9<n exist at n=10,12; distinct non-fixed equal-support equal-rho^circ pairs exist."},
        {"id": "O5", "kind": "degeneracy / tie", "text": "Identity p=1 has tau=0 costs 0 (q_min=1 state); n=4 has B_1=Q self-inverse; k=h gives infinitely many distinct matched pairs whose layout-invariant coordinates all tie; k<h reverses the ordering."},
        {"id": "O6", "kind": "open gap", "text": "General inverse closed form outside the two uniform residue classes r in {h,h+1} is not proved here (HSMR2019 CES algorithm describes general residues); no closed form for rho^circ(Q^m) at general m; no all-n nonlinear matched-pair cost separation."},
        {"id": "O7", "kind": "layout sensitivity", "text": "Shared-layout minimum gap is not uniformly 0 or 1 for h>=2 (exact witness h=2,n=12 gap 3); per-tensor layout minimisation is essential and has no all-n shared-layout formula here."},
        {"id": "O8", "kind": "caps", "text": "All finite certificates are bounded by declared caps; bounded scans never promote to unbounded statements."},
        {"id": "O9", "kind": "non-claim", "text": "No geometric-price separator, no nonlinear matched-pair all-n separation, no quantum/SR/physics, biological/agency, matrix-multiplication or completed-theory claim; no static-to-causal identification."},
        {"id": "O10", "kind": "provenance caveat", "text": "HSMR2019 general CES formula covers all residues with reversibility (n,2R+1)=1; our two residue classes are the uniform subclasses. MDPI2019R3 is null-boundary only; Borello-Willems uncertainty rank bound is trivial for units."},
        {"id": "O11", "kind": "transducer scope", "text": "q_min=2^W and q^circ=2^{span^circ} are proved for GF(2)-linear local rules; nonlinear rules can need fewer states (inherited R18CAN-05 counterexample rule 1: 3 states vs 4)."},
    ],
    "open_questions": [
        "Closed form for layout-invariant costs of B_h^{-1} outside n = d k + h, d k + h + 1 (general CES residues).",
        "Closed form for rho^circ(Q^m) and q^circ(Q^m) under repeated execution for general m, not only Frobenius powers.",
        "All-n nonlinear matched-spectrum pair with a proved layout-invariant cost separation (currently only finite n=4 witness R18CAN-12).",
        "All-n shared-layout gap formula or sharp lower bounds for h>=2.",
        "Whether a non-B-factorisable geometric price can separate matched CA pairs (inherited open).",
        "Asymptotic rate of maximal layout-invariant inverse separation as a function of support size / n.",
    ],
}


# ---------------------------------------------------------------------------
# Check registry
# ---------------------------------------------------------------------------


def _certify_no_floats(obj, where="results") -> list:
    problems = []
    if isinstance(obj, float):
        problems.append(f"float at {where}")
    elif isinstance(obj, dict):
        for k, v in obj.items():
            problems.extend(_certify_no_floats(v, f"{where}.{k}"))
    elif isinstance(obj, (list, tuple)):
        for i, v in enumerate(obj):
            problems.extend(_certify_no_floats(v, f"{where}[{i}]"))
    return problems


def build_all() -> dict:
    fam = family_certificate()
    unitcrit = unit_criterion_certificate()
    dual = duality_spectrum_certificate()
    shared = shared_layout_certificate()
    layout_inv = layout_invariance_certificate()
    repeated = repeated_execution_certificate()
    comp = composition_certificate()
    radius_one = radius_one_certificate()
    bridge = bridge_certificate()
    census = core.unit_census(CAPS["unit_census_n_max"])
    degeneracy = degeneracy_certificate()
    negative = negative_certificate(census)
    spectral = spectral_blindness_table()
    prov = provenance_sha256()

    checks = [
        {
            "id": "C01",
            "name": "C01_declarations_hygiene_and_sources",
            "ok": (
                all(v is False for k, v in CONVENTIONS["exact_arithmetic_flags"].items()
                    if k.endswith("_used"))
                and CONVENTIONS["exact_arithmetic_flags"]["extended_euclid_inverses"] is True
                and len(CONVENTIONS["startup_web_activity"]["fetch_content_response_ids"]) >= 4
                and all(s.get("url") and s.get("response_id") and s.get("caveat")
                        and len(s.get("quotes", [])) >= 1 for s in SOURCES)
                and all(
                    q["quote_sha256"] == _sha256_text(q["text"])
                    for s in SOURCES for q in s["quotes"]
                )
            ),
            "detail": "declarations, exact-arithmetic flags, startup ids and quote hashes",
        },
        {
            "id": "C02",
            "name": "C02_family_inverse_and_cost_theorem",
            "ok": fam["failures"] == 0 and fam["rows_checked"] > 0,
            "detail": f"{fam['rows_checked']} family rows, {fam['failures']} failures",
        },
        {
            "id": "C03",
            "name": "C03_unit_criterion_gcd",
            "ok": unitcrit["failures"] == 0 and unitcrit["rows_checked"] > 0,
            "detail": f"{unitcrit['rows_checked']} (h,n) checks, {unitcrit['failures']} failures",
        },
        {
            "id": "C04",
            "name": "C04_duality_spectrum_exhaustive_cuts",
            "ok": dual["total_mismatches"] == 0 and dual["total_canonical_cuts"] > 0,
            "detail": f"{dual['total_canonical_cuts']} canonical cuts over {dual['pairs_checked']} pairs, {dual['total_mismatches']} mismatches",
        },
        {
            "id": "C05",
            "name": "C05_shared_layout_gap_table",
            "ok": shared["failures"] == 0,
            "detail": f"{shared['rows_checked']} rows, {shared['failures']} failures, max shared min gap {shared['max_shared_min_gap']}",
        },
        {
            "id": "C06",
            "name": "C06_layout_relabeling_invariance",
            "ok": layout_inv["failures"] == 0,
            "detail": f"{layout_inv['rows_checked']} rows, {layout_inv['failures']} failures",
        },
        {
            "id": "C07",
            "name": "C07_repeated_execution_fixed_and_frobenius",
            "ok": (
                repeated["fixed_layout_power_failures"] == 0
                and repeated["frobenius_failures"] == 0
                and repeated["q_power_failures"] == 0
            ),
            "detail": (
                f"fixed rows {repeated['fixed_layout_power_rows']}, frobenius rows {repeated['frobenius_rows']}, "
                f"q-power rows {repeated['q_power_rows']}"
            ),
        },
        {
            "id": "C08",
            "name": "C08_composition_algebra_and_non_subadditivity",
            "ok": (
                comp["failures"] == 0
                and comp["non_subadditivity_rho_circ_n7"]["ok"]
                and comp["non_subadditivity_span_circ_n8"]["ok"]
            ),
            "detail": f"{comp['rows_checked']} composition rows, non-subadditivity witnesses verified",
        },
        {
            "id": "C09",
            "name": "C09_streaming_memory_formula",
            "ok": fam["failures"] == 0,
            "detail": "q_min and q_circ formulas checked inside every family row",
        },
        {
            "id": "C10",
            "name": "C10_unit_inverse_census",
            "ok": (
                census["totals"]["inverse_product_failures"] == 0
                and census["totals"]["tau_involution_failures"] == 0
                and census["totals"]["units"] > 0
            ),
            "detail": (
                f"n<= {census['n_max']}: units {census['totals']['units']}, fixed {census['totals']['fixed_units']}, "
                f"distinct pairs {census['totals']['distinct_pairs']}"
            ),
        },
        {
            "id": "C11",
            "name": "C11_radius_one_classification",
            "ok": radius_one["failures"] == 0,
            "detail": f"{radius_one['rows_checked']} n values, {radius_one['failures']} failures",
        },
        {
            "id": "C12",
            "name": "C12_dependency_cone_bridge_truth_tables",
            "ok": bridge["failures"] == 0,
            "detail": f"{bridge['rows_checked']} family map rows plus nonlinear rule 30 spots, {bridge['failures']} failures",
        },
        {
            "id": "C13",
            "name": "C13_degeneracies_ties_and_reversals",
            "ok": degeneracy["failures"] == 0,
            "detail": f"{len(degeneracy['diagonal_tie_rows'])} diagonal tie rows, {len(degeneracy['sign_reversal_rows'])} reversal rows, {degeneracy['failures']} failures",
        },
        {
            "id": "C14",
            "name": "C14_negative_support_and_layout_tie_findings",
            "ok": negative["total_failures"] == 0,
            "detail": f"{len(negative['support_product_rows'])} support-product rows, {len(negative['distinct_nonfixed_layout_tie_rows'])} distinct layout-tie rows, {negative['total_failures']} failures",
        },
        {
            "id": "C15",
            "name": "C15_provenance_hashes",
            "ok": all(len(v) == 64 for v in prov.values()) and len(prov) == len(PROVENANCE_FILES),
            "detail": f"{len(prov)} read-only lineage files hashed",
        },
        {
            "id": "C16",
            "name": "C16_no_float_and_deterministic_serialisation",
            "ok": True,
            "detail": "verified after assembly via recursive no-float walk and canonical JSON round-trip",
        },
    ]

    body = {
        "conventions": CONVENTIONS,
        "theorem_statements": THEOREMS,
        "sources": SOURCES,
        "provenance_sha256": prov,
        "family_certificate": fam,
        "unit_criterion_certificate": unitcrit,
        "duality_spectrum_certificate": dual,
        "shared_layout_certificate": shared,
        "layout_invariance_certificate": layout_inv,
        "repeated_execution_certificate": repeated,
        "composition_certificate": comp,
        "radius_one_certificate": radius_one,
        "bridge_certificate": bridge,
        "unit_inverse_census": census,
        "degeneracy_certificate": degeneracy,
        "negative_findings": negative,
        "spectral_blindness_table": spectral,
        "obstruction_register": OBSTRUCTION_REGISTER,
        "summary": {
            "check_count": len(checks),
            "checks": checks,
            "checks_passed": sum(1 for c in checks if c["ok"]),
            "all_checks_passed": all(c["ok"] for c in checks),
        },
    }
    problems = _certify_no_floats(body)
    c16 = next(c for c in checks if c["id"] == "C16")
    c16["ok"] = len(problems) == 0
    c16["detail"] = f"no-float problems: {len(problems)}"
    body["summary"]["checks_passed"] = sum(1 for c in checks if c["ok"])
    body["summary"]["all_checks_passed"] = all(c["ok"] for c in checks)
    return body
