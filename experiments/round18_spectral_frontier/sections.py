"""Static sections, provenance and ledgers for ``round18_spectral_frontier``.

Owned paths: ``experiments/round18_spectral_frontier/**`` and
``tests/test_round18_spectral_frontier.py``.  No floating point, randomness,
wall clock, third-party library or sibling-lane import enters this module.
Committed sibling lanes and root documents are treated only as hashed text
artefacts.
"""

from __future__ import annotations

import hashlib
from typing import Any, Dict, List

LANE = "round18_spectral_frontier"
OWNER = "round18-frontier"
PREFIX = "R18SPF-"
ROUND = 18
BASE_COMMIT = "2bbe63a"
COMMAND = "python3 -m experiments.round18_spectral_frontier.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round18_spectral_frontier.py"

RESULTS_FILE = "experiments/round18_spectral_frontier/data/results.json"
MANIFEST_FILE = "experiments/round18_spectral_frontier/manifest.json"

# ---------------------------------------------------------------------------
# Startup web-search / fetch provenance (obtained before any lane file edit)
# ---------------------------------------------------------------------------

STARTUP_WEB_SEARCH: Dict[str, Any] = {
    "search_response_ids": [
        "my0sjsv4lu4csv",
        "my0sjo52vvzgjj",
        "my0sl540mp72n5",
        "my0slg133ptvah",
        "my0spuwq72ydo7",
    ],
    "fetch_response_ids": [
        "my0sjvg47hy4a1",
        "my0skcl1s5iteu",
        "my0skkmbw2f3fa",
        "my0sknl5hq0gjn",
        "my0sl85da0sdgl",
    ],
    "queries": [
        "Christandl Vrana Zuiddam universal points asymptotic spectrum tensors quantum functionals arXiv 1709.07851",
        "Strassen asymptotic spectrum of tensors non-multiplicative asymptotic subrank matrix multiplication tensor",
        "entanglement polytope moment polytope tensor invariant theory Newton polytope Kirwan Ness",
        "slice algebra tensor rank lower bound noncommutative algebra of slices Landsberg",
        "asymptotic slice rank definition tensor Strassen support functional",
        "Asymptotic spectrum tensors connected Zuiddam 2026 non-crossing quantum functionals",
        "ring of invariants 2x2x2 hyperdeterminant generated degree 4 SL2^3 three qubits",
        "Strassen 1983 rank border rank bilinear maps commutator equations space of matrices abelian",
        "Walter Doran Gross Christandl Entanglement polytopes multiparticle entanglement single-particle information arXiv Science 2013",
        "Dur Vidal Cirac three qubits can be entangled in two inequivalent ways arXiv quant-ph/0002160",
    ],
    "fetched_urls": [
        "https://arxiv.org/abs/1709.07851",
        "https://arxiv.org/html/1709.07851v3",
        "https://arxiv.org/abs/2611.34664",
        "https://arxiv.org/html/2611.34664v1",
        "https://arxiv.org/abs/1811.05511",
        "https://arxiv.org/abs/1106.5068",
        "https://rendiconti.dmi.units.it/volumi/54/011.pdf",
    ],
}


def _quote_hash(q: str) -> str:
    return hashlib.sha256(q.encode("utf-8")).hexdigest()


_PRIMARY_SOURCE_DATA: List[Dict[str, Any]] = [
    {
        "id": "CVZ17",
        "citation": (
            "Matthias Christandl, Peter Vrana, Jeroen Zuiddam, 'Universal points in the "
            "asymptotic spectrum of tensors', arXiv:1709.07851v3 (26 May 2018), "
            "J. Amer. Math. Soc. 36(1) (2023) 31-79"
        ),
        "url": "https://arxiv.org/abs/1709.07851",
        "html_url": "https://arxiv.org/html/1709.07851v3",
        "version": "v3 (26 May 2018)",
        "doi": "10.1090/jams/996; arXiv 10.48550/arXiv.1709.07851",
        "verified_labels": [
            "Section 1.1 properties (a)-(d) defining a spectral point (monotone under restriction, multiplicative under tensor product, additive under direct sum, normalised phi(<n>)=n)",
            "Example 1.4 (Gauge points zeta_{(i)}(f) = dim V_i are universal spectral points; quoting Strassen 1988 Equation 3.10)",
            "Proposition 1.6 (Q~(a) = min_{xi in Delta} phi(a)(xi), R~(a) = max_{xi in Delta} phi(a)(xi))",
            "Theorem 1.1 (spectral theorem / asymptotic spectrum existence and uniqueness)",
            "Theorem 3.24 (E^theta(t) >= E_theta(t))",
            "Theorem 3.30 (E^theta(t) = E_theta(t) for theta in P_s(B))",
            "Corollary 3.31 (F^theta = F_theta is a universal spectral point)",
            "Corollary 5.7 (asymptotic slice rank equals min_theta 2^{E^theta(t)})",
        ],
        "quote": (
            "Proposition 1.6. Let X subset T be a semiring. Let (Delta, phi) be an "
            "asymptotic spectrum of X. Let a in X. Then Q~(a) = min_{xi in Delta} phi(a)(xi) "
            "and R~(a) = max_{xi in Delta} phi(a)(xi)."
        ),
        "status": "fetched_verified",
        "notes": (
            "Defines the asymptotic spectrum and spectral points used verbatim in this lane; "
            "quantum functionals are optima over the entanglement (moment) polytope Delta_t."
        ),
    },
    {
        "id": "VZ26",
        "citation": (
            "Jeroen Zuiddam, 'The asymptotic spectrum of tensors is connected', "
            "arXiv:2611.34664v1 (25 Nov 2026)"
        ),
        "url": "https://arxiv.org/abs/2611.34664",
        "html_url": "https://arxiv.org/html/2611.34664v1",
        "version": "v1 (25 Nov 2026)",
        "doi": "10.48550/arXiv.2611.34664 (DOI pending registration)",
        "verified_labels": [
            "Section 1 (Introduction): 'for k >= 3, asymptotic rank and asymptotic subrank are themselves not in Delta_F, since they are not multiplicative (use <2,2,2> = <2,1,1> (x) <1,2,1> (x) <1,1,2> and R~(<2,2,2>) < 8, Q~(<2,2,2>) = 4, R~(<2,1,1>) = 2, Q~(<2,1,1>) = 1 ...)'",
            "Section 1 and Figure 1(b): the asymptotic spectrum is contractible / path-connected and for every complex k-tensor s, Delta(s) = {h(s) : h in Delta} is the closed interval [Q~(s), R~(s)]",
            "Section 1: every flattening rank R_i(t) is a spectral point",
            "Section 1 (citing Strassen 1988 Corollaries 6.7 and 6.8): the values of the spectral points at <2,2,2> form the interval [4, 2^omega]",
            "Section 1 (citing Strassen 1991 Theorem 6.7): W is oblique with R_i(W) = 2 and the smallest value of the support functionals at W is 3*2^(-2/3)",
            "Section 6 (non-crossing upper quantum functionals are spectral points, stated in the abstract and Section 1)",
        ],
        "quote": (
            "We note that for k >= 3, asymptotic rank and asymptotic subrank are themselves "
            "not in Delta_F, since they are not multiplicative (use <2,2,2> = <2,1,1> (x) "
            "<1,2,1> (x) <1,1,2> ...)."
        ),
        "status": "fetched_verified",
        "notes": (
            "Unrefereed 2026 preprint (single v1). Supplies the interval theorem "
            "Delta(s) = [Q~(s), R~(s)] used for the separation criterion and the explicit "
            "statement that Q~ and R~ are not spectral points."
        ),
    },
    {
        "id": "LANDSBERG22",
        "citation": (
            "J. M. Landsberg, 'Secant varieties and the complexity of matrix multiplication', "
            "Rend. Istit. Mat. Univ. Trieste Vol. 54 (2022), Art. No. 11, 21 pages"
        ),
        "url": "https://rendiconti.dmi.units.it/volumi/54/011.pdf",
        "version": "Vol. 54 (2022), Art. 11",
        "doi": "10.13137/2464-8728/34006",
        "verified_labels": [
            "Section 2.1 / Equation (1): Strassen's equations for border rank at most m, XY^{wedge m-1} Z - Z Y^{wedge m-1} X = 0 for X,Y,Z in T(A*), with the commutator rank as 'a measure of the failure of commutivity' (sic)",
            "Section 5.3: Gerstenhaber's End-closed condition",
            "Section 6.1: the 111-equations dim((T(A*) (x) A) cap (T(B*) (x) B) cap (T(C*) (x) C)) >= m",
            "Definition 7.3 (compatible triples; the 111-algebra A^111_T) and Theorem 7.4 (the 111-algebra of a concise tensor is a commutative unital subalgebra of End(A) x End(B) x End(C) with injective projections)",
        ],
        "quote": (
            "The 111-algebra of a concise tensor T in A (x) B (x) C is a commutative unital "
            "subalgebra of End(A) x End(B) x End(C) and its projection to any factor is injective."
        ),
        "status": "fetched_verified",
        "notes": (
            "Survey of border-rank equations; grounds the noncommutative slice-algebra and "
            "111-algebra section. The commutator/111 constructions are classical border-rank "
            "obstructions, not spectral points."
        ),
    },
    {
        "id": "BREMNER12",
        "citation": (
            "Murray R. Bremner, Huajun Hu, 'On the invariants of 2 x 2 x 2 hypermatrices', "
            "arXiv:1106.5068v1, Linear Algebra and its Applications 437(1) (2012) 94-112"
        ),
        "url": "https://arxiv.org/abs/1106.5068",
        "version": "v1 (24 Jun 2011); journal version 2012",
        "doi": "10.1016/j.laa.2012.01.037",
        "verified_labels": [
            "Abstract: Cayley's hyperdeterminant is a homogeneous degree-4 polynomial in the 8 entries of a 2 x 2 x 2 array; the paper gives a new proof that it generates all the invariants",
            "Abstract: 'We then apply results from linear algebra to obtain a new proof that Cayley's hyperdeterminant generates all the invariants' (ring of SL_2^3-invariants of C^2 (x) C^2 (x) C^2)",
        ],
        "quote": (
            "Cayley's hyperdeterminant is a homogeneous polynomial of degree 4 in the 8 entries "
            "of a 2 x 2 x 2 array. It is the simplest (nonconstant) polynomial which is "
            "invariant under changes of basis in three directions."
        ),
        "status": "fetched_verified",
        "notes": (
            "Grounded novelty statement: on the 2 x 2 x 2 format polynomial SL-invariants "
            "are generated by Det alone, so no polynomial invariant beyond Det supplies new "
            "spectral information there."
        ),
    },
    {
        "id": "DVC00",
        "citation": (
            "W. Duerr, G. Vidal, J. I. Cirac, 'Three qubits can be entangled in two "
            "inequivalent ways', arXiv:quant-ph/0005115v2, Phys. Rev. A 62, 062314 (2000)"
        ),
        "url": "https://arxiv.org/abs/quant-ph/0005115",
        "version": "v2 (8 Jun 2000); PRA 62, 062314",
        "doi": "10.1103/PhysRevA.62.062314",
        "verified_labels": [
            "Abstract: invertible local transformations (SLOCC) define equivalence classes; three qubits admit two inequivalent genuine entangled classes (GHZ-like and W-like)",
        ],
        "quote": (
            "Invertible local transformations of a multipartite system are used to define "
            "equivalence classes in the set of entangled states."
        ),
        "status": "verified_via_search_metadata",
        "notes": (
            "Orbit-classification input for the complete k=3, dims-2 frontier table; "
            "verified from the APS/arXiv abstract metadata during the startup search "
            "(response id my0spuwq72ydo7), full text not read in this lane."
        ),
    },
    {
        "id": "AAJT00",
        "citation": (
            "A. Acin, A. Andrianov, L. Costa, E. Jane, J. I. Latorre, R. Tarrach, "
            "'Generalized Schmidt decomposition and classification of three-quantum-bit "
            "states', arXiv:quant-ph/0003050v3, Phys. Rev. Lett. 85 (2000) 1560"
        ),
        "url": "https://arxiv.org/abs/quant-ph/0003050",
        "version": "v3 (20 Sep 2000)",
        "doi": "10.1103/PhysRevLett.85.1560",
        "verified_labels": [
            "Five entanglement parameters determine the generic three-qubit state up to local unitaries (classification)",
        ],
        "quote": (
            "Generalized Schmidt decomposition and classification of three-quantum-bit states."
        ),
        "status": "carried_from_committed_lane_metadata",
        "notes": (
            "Cited for the 5-dimensional local-unitary moduli space of generic three-qubit "
            "states; metadata carried from the committed round18_heterodox provenance table, "
            "not re-fetched in this lane."
        ),
    },
    {
        "id": "STR88_91",
        "citation": (
            "V. Strassen, 'The asymptotic spectrum of tensors', J. Reine Angew. Math. 384 "
            "(1988) 102-152; 'Degeneration and complexity of bilinear maps', J. Reine Angew. "
            "Math. 413 (1991) 127-180"
        ),
        "url": "https://doi.org/10.1515/crll.1988.384.102",
        "version": "Crelle 384 (1988); Crelle 413 (1991)",
        "doi": "10.1515/crll.1988.384.102; 10.1515/crll.1991.413.127",
        "verified_labels": [
            "Quoted via CVZ17 Example 1.4 (Equation 3.10 gauge points) and Proposition 1.6 (Theorem 3.8 duality)",
            "Quoted via VZ26 Section 1: Corollaries 6.7 and 6.8 ([4, 2^omega] at <2,2,2>), Theorem 6.7 (smallest support functional value at W is 3*2^(-2/3))",
        ],
        "quote": "quoted only through CVZ17 and VZ26; not re-fetched in this lane",
        "status": "not_re_fetched",
        "notes": "Recorded honestly as carried/indirect secondary provenance.",
    },
]

PRIMARY_SOURCES: List[Dict[str, Any]] = []
for _src in _PRIMARY_SOURCE_DATA:
    _e = dict(_src)
    _e["quote_sha256"] = _quote_hash(_e["quote"])
    PRIMARY_SOURCES.append(_e)


# ---------------------------------------------------------------------------
# Declared class K and the candidate mechanisms beyond class K
# ---------------------------------------------------------------------------

CLASS_K_DEFINITION: Dict[str, Any] = {
    "declared_class": (
        "Class K = universal spectral points generated by: (K1) cut/gauge ranks R_b "
        "(CVZ Example 1.4); (K2) singleton quantum functionals F^{delta_b} = F_{delta_b} = R_b "
        "(CVZ Theorem 3.30 / Corollary 3.31); (K3) support/slice-rank type upper functionals "
        "and support size; (K4) groupings (cut ranks after merging parties); (K5) laminar "
        "lower/upper quantum functionals F_theta, F^theta (BCFLN; VZ26 Theorem 6.8)."
    ),
    "evaluable_exactly": [
        "gauge vector (R_b) over all canonical masks",
        "minimum cut rank (= asymptotic slice rank, CVZ Corollary 5.7, complex tensors)",
        "rank product M^theta = prod_b R_b^{theta_b}, which equals every lower/upper laminar "
        "quantum functional exactly on all-cuts-flat tensors (flat evaluation)",
    ],
    "beyond_class_K_mechanisms_tested": [
        "moment/orbit polytope support and rank-product functionals",
        "noncommutative slice algebra, commutator span and the 111-algebra",
        "polynomial/commutator identities (Cayley hyperdeterminant, Strassen equations)",
        "invariant theory on 2 x 2 x 2 (SL_2^3 invariant ring)",
        "orbit-closure infima and Fekete/tensor-power regularisation",
    ],
}

NO_GO_RESULTS: List[Dict[str, Any]] = [
    {
        "id": "NG-01",
        "statement": (
            "Spectral-pinning lemma: if Q~(T) = R~(T) = c then phi(T) = c for every "
            "universal spectral point phi.  Exact own certificates: unit tensors <r>_3, "
            "Delta_4 = <4>_3 pinned at 4, all 2-tensors (k = 2) pinned at their rank, and "
            "the unit-generated semiring closure (sums/products of units are units)."
        ),
        "status": "proved",
        "hypotheses": "universal spectral point axioms (S1)-(S4); CVZ Proposition 1.6 duality",
        "proof": (
            "Q~(T) <= phi(T) <= R~(T) for every spectral point phi (CVZ Proposition 1.6). "
            "If the two endpoints coincide the value is forced."
        ),
    },
    {
        "id": "NG-02",
        "statement": (
            "Rank-product (flat moment-polytope) functionals M^theta(T) = prod_b R_b(T)^{theta_b} "
            "are normalised, monotone and multiplicative, and are additive if and only if "
            "theta is supported on a single bipartition with weight 1 (a gauge point, class K). "
            "For any theta supported on two or more cuts with strictly positive weights, additivity "
            "fails as soon as the rank vectors of the summands are not proportional on supp(theta) "
            "(Holder equality case). For k = 3 and k = 4 the lane exhibits, for every two-cut "
            "theta, an exact witness pair with a strict superadditivity certificate (48 instances, "
            "0 uncovered cut pairs, 0 subadditive or equality cases), so no mixed-support member "
            "of the family is additive."
        ),
        "status": "proved",
        "hypotheses": "theta in P(B); exact rank profiles; additivity tested on direct sums",
        "proof": (
            "Holder: prod_b (x_b + y_b)^{theta_b} >= prod_b x_b^{theta_b} + prod_b y_b^{theta_b} "
            "with equality iff (x_b) and (y_b) are proportional on supp(theta); the single-cut "
            "case is the gauge point R_b, which is additive because flattening ranks of a block "
            "direct sum add."
        ),
    },
    {
        "id": "NG-03",
        "statement": (
            "Q~ and R~ are NOT universal spectral points for k >= 3: both fail "
            "multiplicativity, with exact in-lane certificates M_2 = <2,1,1> (x) <1,2,1> (x) "
            "<1,1,2>, Q~(M_2) >= Q(M_2) >= 2 > 1 = product of the factor Q~ values, and "
            "R~(M_2) <= R(M_2) <= 7 < 8 = product of the factor R~ values (explicit 7-term "
            "rank decomposition verified exactly)."
        ),
        "status": "proved",
        "hypotheses": "k = 3; Q~ supermultiplicative, R~ submultiplicative; exact rational tensors",
        "proof": (
            "Factor tensors have a 1-dimensional leg, so Q(~) = 1 and R(~) = 2 exactly "
            "(own exact profile computation).  M_2 has Q(M_2) >= 2 (explicit restriction to "
            "<2>_3) and R(M_2) <= 7 (explicit seven-term decomposition)."
        ),
    },
    {
        "id": "NG-04",
        "statement": (
            "The noncommutative slice algebra dimension, the commutator-span dimension and the "
            "111-algebra dimension are NOT restriction-monotone, hence are not spectral points: "
            "(a) the commutator span and slice algebra of <2>_3 change from (0, 2) to (1, 4) "
            "under the invertible local filter I (x) [[1,1],[1,2]] (x) I; (b) the 111-algebra "
            "dimension of <2>_3 (2) exceeds that of M_2 (1) although <2>_3 <= M_2 by an exact "
            "coordinate-selection restriction."
        ),
        "status": "proved",
        "hypotheses": "3-party square tensors; exact rational linear algebra",
        "proof": "Restriction monotonicity, combined with the invertibility of the filters, forces invariance on GL orbits; the explicit witnesses violate it.",
    },
    {
        "id": "NG-05",
        "statement": (
            "The commutator-span dimension (3 for M_2, 0 for Delta_4) and the 111-algebra "
            "dimension (1 for M_2, 4 for Delta_4) separate M_2 from Delta_4 - the pair whose "
            "separation by a spectral point is equivalent to omega > 2 - but neither is a "
            "restriction monotone or a spectral point, so neither resolves the spectral "
            "question."
        ),
        "status": "proved",
        "hypotheses": "exact computations in this lane; Landsberg survey Definition 7.3 / Theorem 7.4",
        "proof": "Values differ exactly; NG-04 shows non-monotonicity.",
    },
    {
        "id": "NG-06",
        "statement": (
            "On the 2 x 2 x 2 format the ring of SL_2^3-invariant polynomials is generated by "
            "Cayley's degree-4 hyperdeterminant, so no polynomial invariant beyond Det can "
            "supply new spectral information there; combined with the GL-orbit classification "
            "the entire k = 3, dims-2 spectral frontier reduces to five orbit classes with "
            "exact intervals (0, 1, [1,2], [3*2^(-2/3), 2], pinned 2)."
        ),
        "status": "independently_reproduced",
        "hypotheses": "cited Bremner-Hu invariant ring; cited DVC/AAJT orbit classification; cited Strassen W value; own exact Det and rank computations",
        "proof": "Exact Det values (GHZ 1, W 0, D_2 2) and the exact GL law Det((A x B x C)T) = (det A det B det C)^2 Det(T); GHZ_3 = <2>_3 pinned at 2.",
    },
    {
        "id": "NG-07",
        "statement": (
            "Naive orbit-closure regularisation of non-monotone invariants is trivial: for "
            "every nonzero concise tensor the GL-orbit closure contains a rank-one tensor "
            "(monomial-order leading-term argument, verified exactly for T_trivial), so orbit "
            "infima of the commutator span, slice-algebra dimension or support size are "
            "rank-one trivial.  Fekete regularisation is the identity on all declared "
            "candidates (ranks and support sizes are exactly multiplicative), so it cannot "
            "repair an axiom failure."
        ),
        "status": "proved",
        "hypotheses": "exact rational filters; bounded caps declared",
        "proof": "Unique leading term under the weight w_i(x) = x; rank/support multiplicativity is exact.",
    },
    {
        "id": "NG-08",
        "statement": (
            "Additivity is the binding axiom for moment/rank-product candidates and "
            "multiplicativity is the binding axiom for max/min-flattening ranks; exact "
            "counterexamples: support size fails monotonicity (support 8 > 2 under an "
            "invertible filter on <2>_3); max-flattening fails multiplicativity on profiles "
            "(2,2,3) x (3,2,2) (6 != 9); min-flattening fails multiplicativity on profiles "
            "(2,3,3) x (3,2,3) (6 != 4)."
        ),
        "status": "proved",
        "hypotheses": "exact integer tensors with computed profiles",
        "proof": "Direct exact profile computation of the Kronecker products.",
    },
]

COMPLETE_FRONTIER_NOTES: List[Dict[str, Any]] = [
    {
        "id": "FR-01",
        "statement": (
            "Class-K value vectors on the declared matched pairs are identical: "
            "T_trivial/T_pauli share profile [4,4,16,4,16,4,4] (min cut rank 4, uniform-theta "
            "rank product 2^18, root 7); OA_plus/OA_minus share [4,16,16,4,16,4,4] (min 4, "
            "2^20, root 7); M_2/Delta_4 share [4,4,4] (min 4, 2^6, root 3 = 4)."
        ),
        "status": "proved",
        "evidence": "exact recomputation in core.class_k_report plus integer power certificates",
    },
    {
        "id": "FR-02",
        "statement": (
            "By the interval theorem the set of values of all spectral points at T is exactly "
            "[Q~(T), R~(T)].  Consequences: (a) Delta_4 has pinned interval {4} and "
            "[4, 2^omega] != {4} iff omega > 2, so Delta_4 and M_2 are separable by a spectral "
            "point iff omega > 2; (b) a pair whose intervals coincide in a nondegenerate "
            "interval is not decided by interval data alone (both members of each declared "
            "matched pair lie in this case)."
        ),
        "status": "independently_reproduced",
        "evidence": "VZ26 Section 1 / Figure 1(b) interval theorem; own pinning certificates",
    },
    {
        "id": "FR-03",
        "statement": (
            "Complete k = 3, dims-2 frontier (given cited orbit classification and cited "
            "Strassen W endpoint): zero -> 0; product -> 1; biseparable (rank 2, one leg of "
            "rank 1, GL-equivalent to <2,1,1>) -> [1, 2]; W class (Det = 0, rank 3) -> "
            "[3*2^(-2/3), 2]; GHZ class (Det != 0, e.g. <2>_3) -> pinned 2.  The D_2 vs W "
            "separation is the classical GHZ/W dichotomy with exact certificate 8 > 27/4."
        ),
        "status": "independently_reproduced",
        "evidence": "core.invariant_k3_report; exact Det, exact rank(W_3)=3, exact 8 > 27/4",
    },
    {
        "id": "FR-04",
        "statement": (
            "Flat evaluation (elementary, exact): for an all-cuts-flat tensor the identity "
            "filter maximises the marginal entropy log_2 R_b on every cut, so every lower "
            "quantum functional equals prod_b R_b^{theta_b}.  Exact witness: filtering "
            "T_trivial by diag(1,1,2,1) on party 1 changes the spectrum to (4/7,1/7,1/7,1/7) "
            "with strictly smaller entropy, certified by 7^7 < 2^22."
        ),
        "status": "proved",
        "evidence": "core.motivating_filter_entropy_report",
    },
]

OPEN_LEDGER: List[Dict[str, str]] = [
    {
        "id": "OPEN-1",
        "question": "Is there any universal spectral point outside class K (cut/gauge/singleton quantum/support/groupings/laminar)?",
        "status": "open",
        "note": "Every candidate mechanism tested here is refuted or reduced to class K; exotic points cited in the Round-17/18 programme (ALP26, BCFLN, SDW26) have no explicit construction.",
    },
    {
        "id": "OPEN-2",
        "question": "Does any spectral point separate an all-cuts-flat matched-B pair (T_trivial/T_pauli, OA_plus/OA_minus, M_2/Delta_4)?",
        "status": "open",
        "note": "Class-K blind; M_2/Delta_4 separation is equivalent to omega > 2 by the interval criterion; the other two pairs need either unequal Q~ endpoints or a finer exotic point.",
    },
    {
        "id": "OPEN-3",
        "question": "Is Q~(T_trivial) equal to Q~(T_pauli), and is the common value 9/2^{4/3} or larger?",
        "status": "open",
        "note": "Only the monomial rate 9/2^{4/3} is exact (committed round17_pauli/balcon); own bracket [2, 4] from coordinate-selection subrank and min cut rank.",
    },
    {
        "id": "OPEN-4",
        "question": "What is phi(W_3) for a spectral point realising the lower endpoint 3*2^(-2/3), and is R~(W_3) = 2?",
        "status": "partially_open",
        "note": "R~(W_3) = 2 is committed exact (round17_spectral_exotic) and cited, own bound R(W_3) = 3 exact.",
    },
    {
        "id": "OPEN-5",
        "question": "Can a non-class-K monotone be made restriction-monotone without becoming constant on GL orbits?",
        "status": "open",
        "note": "The commutator/111/support/PT-type invariants are all GL-noninvariant; orbit minimisation is trivial by rank-one degeneration; orbit maximisation diverges.",
    },
    {
        "id": "OPEN-6",
        "question": "Is there a spectral point separating K_4 from any declared matched partner, or an exotic value inside [4,16] at K_4?",
        "status": "open",
        "note": "K_4 is separated from Delta_4 by class K (profile); its interval [4,16] is nondegenerate and no exotic point is known.",
    },
]

RESIDUAL_RISKS: List[str] = [
    "2026 preprints (VZ26 arXiv:2611.34664v1) are unrefereed single-version preprints; the interval theorem and the Q~/R~ non-multiplicativity statement are used as cited external theorems.",
    "Strassen 1988/1991 results (gauge points Equation 3.10, duality Theorem 3.8, [4, 2^omega], W endpoint 3*2^(-2/3)) are verified only through CVZ17 and VZ26, not re-fetched.",
    "DVC00 orbit classification is verified from abstract metadata only; the complete k=3, dims-2 frontier table inherits that citation.",
    "AAJT00 metadata is carried from committed round18_heterodox provenance, not re-fetched in this lane.",
    "Bounded exact scans (coordinate-selection unit restrictions, filter enumerations, profile products) certify finite facts only; no asymptotic claim is promoted from enumeration.",
    "The Holder additivity-rigidity statement covers the rank-product family M^theta only; general moment-polytope functions (non-multiplicative ones) are not classified here.",
    "The Fekete regularisation fixed-point statement is proved for the declared candidates via exact rank/support multiplicativity; other regularisations are not excluded.",
    "All separations claimed are exact orbit-level or GL-noninvariant quantities; none is a universal spectral point, and no priority is claimed over Strassen, Landsberg, DVC, AAJT, Bremner-Hu, CVZ or VZ26.",
]

NOVELTY_VERDICTS: List[Dict[str, Any]] = [
    {
        "item": "pinning lemma (Q~ = R~ forces phi(T))",
        "verdict": "trivial consequence of CVZ Proposition 1.6",
        "prior_source": "CVZ17 Proposition 1.6; VZ26 Section 1",
    },
    {
        "item": "rank-product additivity rigidity (Holder equality case)",
        "verdict": "elementary proof; consistent with, and a sharpening of, committed round17_spectral_exotic Theorem 2 (rank-only spectral points are gauge points)",
        "prior_source": "committed round17_spectral_exotic Theorem 2; classical Holder inequality",
    },
    {
        "item": "Q~, R~ are not spectral points",
        "verdict": "prior literature statement with exact in-lane certificate",
        "prior_source": "VZ26 Section 1 (explicit statement with <2,2,2> = <2,1,1> (x) <1,2,1> (x) <1,1,2>)",
    },
    {
        "item": "commutator span / slice algebra / 111-algebra exact values and non-monotonicity",
        "verdict": "methods are classical (Strassen's commutator equations; Landsberg 111-algebra); the exact non-monotonicity witnesses are new finite certificates in this lane",
        "prior_source": "LANDSBERG22 Section 2.1 Equation (1), Definition 7.3, Theorem 7.4; Strassen 1983",
    },
    {
        "item": "k=3 dims-2 frontier table and Det-based invariant no-go",
        "verdict": "classical ingredients (Cayley 1845; Bremner-Hu 2012 invariant ring; DVC 2000 / AAJT 2000 classification; CVZ quantum functionals); the exact interval table is a packaging result",
        "prior_source": "BREMNER12; DVC00; AAJT00; CVZ17",
    },
    {
        "item": "orbit-closure degeneration and Fekete fixed points",
        "verdict": "elementary; no new mechanism",
        "prior_source": "standard Zariski/Euclidean orbit-closure argument; Fekete subadditive limit",
    },
]

PARAMETERS: Dict[str, Any] = {
    "exact_arithmetic": "int, fractions.Fraction; integer Bareiss rank; exact integer power certificates; certified integer root brackets (no floats)",
    "no_floating_point_in_lane_math": True,
    "no_randomness": True,
    "no_clock": True,
    "no_sibling_imports": True,
    "caps": {
        "catalogue_tensors": 13,
        "declared_target_tensors": 7,
        "coordinate_selection_search": "exhaustive over all equal-size coordinate selections per tensor; caps: largest 4-party case 1296 selections at r=2",
        "mixed_theta_defects": "all 21 k=4 cut pairs and all 3 k=3 cut pairs x 2 weight splits (alpha = 1/2, 1/3) = 48 instances, each with a declared witness tensor (T_trivial, K_4, OA_plus, S_0..S_3 for k=4; profile tensors (2,2,3), (3,2,2), (2,3,3) for k=3)",
        "root_bracket_digits_max": 14,
        "filter_witnesses": 4,
    },
    "bounded_scan_disclaimer": "All bounded scans certify finite facts only; nothing is promoted to an asymptotic statement.",
}

CITED_COMMITTED_VALUES: List[Dict[str, Any]] = [
    {
        "value": "R~(T_trivial) = R~(T_pauli) = 16 and R(T_trivial) = R(T_pauli) = 16; class-K blindness on the pair",
        "source_file": "experiments/round17_pauli/notes.md",
        "source_claim": "round17_pauli Section 0 item 5",
    },
    {
        "value": "Q~(M_2) = 4, R~(M_2) = 2^omega, Q~(K_4) = 4, R~(K_4) = 16, Q~(T_trivial) in [(729/16)^(1/3), 4], Q~(OA_plus/OA_minus) in [3,4], R~(OA) = 16, Q~(U_3) in [3, 3931/1000)",
        "source_file": "experiments/round17_balcon/notes.md",
        "source_claim": "round17_balcon Section 2 master table and Section 4",
    },
    {
        "value": "R~(W_3) = 2 exact; spectral values at W_3 fill [3*2^(-2/3), 2]; spectral values at M_2 fill [4, 2^omega]; rank-only spectral points are exactly the gauge points",
        "source_file": "experiments/round17_spectral_exotic/notes.md",
        "source_claim": "round17_spectral_exotic Section 0 items 5 and 9; Theorem 2",
    },
    {
        "value": "flat evaluation theorem; regularised lower quantum functional F~_theta open status",
        "source_file": "experiments/round17_exotic_regularized/notes.md",
        "source_claim": "round17_exotic_regularized Theorem 1 and Theorem 2",
    },
    {
        "value": "F~_theta minimal spectral envelope; declared-pair blindness ledger",
        "source_file": "experiments/round17_ftilde_status/notes.md",
        "source_claim": "round17_ftilde_status Theorem A and Section 8",
    },
    {
        "value": "gauge mismatch B vs GL-invariant prices; PT-rank GL non-invariance; Q_M basis dependence",
        "source_file": "experiments/round18_heterodox/notes.md",
        "source_claim": "round18_heterodox Sections 2, 6, 7",
    },
]
