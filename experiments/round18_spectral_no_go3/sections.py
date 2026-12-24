"""Static declarations, sources and caps for ``round18_spectral_no_go3``."""

from __future__ import annotations

LANE = "round18_spectral_no_go3"
OWNER = "round18-spectral-no-go3"
PREFIX = "R18SNG3-"
ROUND = 18
BASE_COMMIT = "fbaf7c8"
COMMAND = "python3 -m experiments.round18_spectral_no_go3.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round18_spectral_no_go3.py"

STARTUP_WEB_SEARCH_IDS = ["my144zejvvjr5d", "my144yw631qhi1"]
STARTUP_FETCH_IDS = ["my1451osbp59hj", "my1454gj18ag0m", "my145a91ezh3o5"]

DEFINITIONS = {
    "parties": "party set [n] = {0,...,n-1}; labelled cut encoded by bit mask; canonical masks contain party 0 and exclude the full mask: n=3 [1,3,5], n=4 [1,3,5,7,9,11,13]",
    "reduced_state": "rho_A(T) = Tr_{A^c}|T><T| / <T,T>; exact Gram computed on the smaller side of each canonical cut",
    "profile_B": "B(T) = tuple over canonical cuts of the sorted normalized nonzero eigenvalue spectrum of rho_A(T)",
    "moment_polytope": "Delta_T = pi(M(T)); M(T) = closure{B((x)_i A_i T) : A_i in GL(V_i)}; pi maps a profile to the tuple of one-party spectra; for n=3 pi is a bijection so M(T)=Delta_T",
    "universal_spectral_point": "CVZ17 Section 1.1: (S1) normalized xi(<r>_k)=r; (S2) restriction-monotone S<=T => xi(S)<=xi(T); (S3) tensor-multiplicative xi(S(x)T)=xi(S)xi(T); (S4) direct-sum additive xi(S(+)T)=xi(S)+xi(T)",
    "T_G_alpha": "four-party group/cocycle tensor T_{G,alpha} = sum_{a,b in G} alpha(a,b) |a,b,ab,(ab)^{-1}>; support d^2; d=|G|; all amplitudes unit modulus; inverse-output convention differs from duplicated output by a local basis permutation of party 3",
    "C4_distance": "distance between tensors measured by the exact labelled profile on canonical masks",
    "operator_invariants": {
        "stab_dim": "dim{(X,Y) in Mat_m x Mat_n : X M + M Y^T in W for all M in W} for a matrix slice space W",
        "maxrank": "max{rank M : M in W} (Derksen-Makam Definition 1.3)",
        "ncrank": "max_d maxrank(W tensor Mat_d) / d (Derksen-Makam Definition 1.9 blow-up noncommutative rank)",
        "dual_maxrank": "maxrank(W^perp) with W^perp = {Y : tr(M^T Y)=0 for all M in W}",
        "slice_det": "homogeneous polynomial D_W(lambda)=det(sum_i lambda_i B_i) for a square slice-space basis",
        "I_d": "alternating d-linear contraction I_d(T) = sum prod_p eps_d(x_{1,p},...,x_{d,p}) prod_k T_{x_k}; GL-covariant with character prod_p det(A_p)",
        "R_d": "absolute GL invariant det(X_{02|13}) / I_d(T)^d, defined only when I_d != 0 and the crossing flattening is invertible",
        "LP": "rank-1 line-pencil multiset: for tensors whose support subspace has exactly d rank-1 lines with invertible slices, the multiset of projective similarity classes of M_i^{-1} M_j over unordered pairs",
    },
    "top_weight_oracle": "for rational/finite integer weight vectors a_i, the top-weight sub-tensor selects support terms maximising sum_i a_i[t_i]; it lies in the GL-orbit closure M(T)",
    "simplex_vertices": "vertices of the sorted probability simplex are v_k = (1/k,...,1/k,0,...,0) for k=1..d",
    "fields": "exact Python int and fractions.Fraction over Q for all in-lane certificates; real/complex only in cited spectral-point statements",
}

CAPS = {
    "four_party_records": 6,
    "max_group_order": 8,
    "max_support": 64,
    "canonical_cuts": "n=4: 7; n=3: 3",
    "diagonal_filter_grid_n4_d4": "6^4 = 1296 per cocycle record (four-party)",
    "diagonal_filter_grid_n4_d8": "2^4 = 16 per cocycle record (four-party; filtered profile Gram size <= 64)",
    "top_weight_vertex_enumeration": "subsets of size <= d; subgroup enumeration over 2^d <= 256 subsets for d <= 8",
    "weight_grid_n4": "8^4 = 4096 per-party weight combinations",
    "maxrank_grid_search": "coefficient grid {-1,0,1}^k for k <= 4 (at most 81 tuples); paired with a structural active-row/column upper bound",
    "stab_dim_linear_systems": "matrix spaces of size at most 4 x 4 and basis dimension <= 4 (at most 36 variables and 64 equations for the four-party slice spaces)",
    "slice_det_polynomials": "square slice spaces up to 4 x 4, 24 Leibniz terms",
    "alternating_contraction": "format 4^4, 4! = 24 permutations",
    "polytope_vertices": "2x2x2 corrected vertex lists: 5 (Kronecker/GHZ class) and 4 (W class)",
    "bounded_scan_disclaimer": "all bounded scans certify finite facts only; nothing is promoted to an asymptotic theorem",
}

PRIMARY_SOURCES = [
    {
        "id": "CVZ17",
        "authors": "M. Christandl, P. Vrana, J. Zuiddam",
        "title": "Universal points in the asymptotic spectrum of tensors",
        "version": "arXiv:1709.07851v3 (26 May 2018); J. Amer. Math. Soc. 36(1) (2023) 31-79; DOI 10.1090/jams/996",
        "url": "https://arxiv.org/abs/1709.07851v3",
        "fetched_ids": ["my1451osbp59hj", "my145a91ezh3o5"],
        "used": [
            "Section 1.1 items (a)-(d): spectral-point axioms (monotone, multiplicative, additive, normalized)",
            "Theorem 1.1: spectral theorem/asymptotic spectrum",
            "Example 1.4: gauge points zeta_(i)(f)=dim V_i",
            "Proposition 1.6: Q~(a)=min_xi xi(a), R~(a)=max_xi xi(a)",
        ],
        "verified_snippets": [
            "monotone under restriction",
            "multiplicative under tensor product",
            "additive under direct sum",
            "normalised to have value n at the unit tensor",
            "Proposition 1.6. Let X subset T be a semiring",
        ],
    },
    {
        "id": "VZ26",
        "authors": "J. Zuiddam",
        "title": "The asymptotic spectrum of tensors is connected",
        "version": "arXiv:2611.34664v1 (25 Nov 2026); DOI 10.48550/arXiv.2611.34664; unrefereed v1 preprint",
        "url": "https://arxiv.org/abs/2611.34664v1",
        "fetched_ids": ["my1451osbp59hj"],
        "used": [
            "abstract: asymptotic spectrum evaluated at any fixed tensor is a closed interval [Q~(s),R~(s)]",
            "abstract: one-leg-versus-the-rest flattening rank; spectral point interpolation",
        ],
        "verified_snippets": [
            "In particular, the asymptotic spectrum evaluated at any fixed tensor is a closed interval",
        ],
    },
    {
        "id": "VBCLNWZ25",
        "authors": "M. van den Berg, M. Christandl, V. Lysikov, H. Nieuwboer, M. Walter, J. Zuiddam",
        "title": "The moment polytope of matrix multiplication is not maximal",
        "version": "arXiv:2503.22633v1 (28 Mar 2025); DOI 10.48550/arXiv.2503.22633; unrefereed v1 preprint",
        "url": "https://arxiv.org/abs/2503.22633v1",
        "fetched_ids": ["my1451osbp59hj"],
        "used": [
            "abstract: separation between moment polytopes of matrix multiplication tensors and unit tensors; strict containment in the corresponding Kronecker polytope",
            "abstract: no-go for a natural operational characterization of moment polytope inclusion in terms of asymptotic restriction",
        ],
        "verified_snippets": [
            "matrix multiplication moment polytopes are not maximal",
            "no-go result for a natural operational characterization of moment polytope inclusion in terms of asymptotic restriction",
        ],
    },
    {
        "id": "DM18",
        "authors": "H. Derksen, V. Makam",
        "title": "On non-commutative rank and tensor rank",
        "version": "Linear and Multilinear Algebra 66(6) (2018) 1069-1084; DOI 10.1080/03081087.2017.1337058; arXiv:1606.06701v1 (21 Jun 2016)",
        "url": "https://arxiv.org/abs/1606.06701v1",
        "fetched_ids": ["my1454gj18ag0m"],
        "used": [
            "Definition 1.3: rk(X) = max_{M in X} rank(M)",
            "Definition 1.9: ncrk(X) = max_d rk(X^{d}) / d with blow-up X tensor Mat_d",
            "Proposition 1.11: maxrank <= ncrank < 2 maxrank",
        ],
        "verified_snippets": [
            "the commutative and the non-commutative rank of a linear matrix",
            "ncrk(X)=max_{d>=1} rk(X^{d})/d",
        ],
    },
    {
        "id": "LANDSBERG22",
        "authors": "J. M. Landsberg",
        "title": "Geometry and complexity theory (survey)",
        "version": "Rend. Istit. Mat. Univ. Trieste 54 (2022) Art. 11; DOI 10.13137/2464-8728/34006",
        "url": "https://rendiconti.dmi.units.it/volumi/54/011.pdf",
        "fetched_ids": ["my1454gj18ag0m", "my144yw631qhi1"],
        "used": [
            "Definition 7.3 and Theorem 7.4: 111-algebra commutative unital with injective projections",
            "Section 2.1 Strassen commutator equations; Section 7.4 minimal-border-rank obstruction",
        ],
        "verified_snippets": [
            "Theorem 7.4",
            "A^T_{111} is a commutative unital subalgebra",
        ],
    },
    {
        "id": "WDGC13",
        "authors": "M. Walter, B. Doran, D. Gross, M. Christandl",
        "title": "Entanglement Polytopes: Multiparticle Entanglement from Single-Particle Information",
        "version": "arXiv:1208.0365v4 (14 Nov 2014); Science 340(6137) (2013) 1205-1208; DOI 10.1126/science.1232957",
        "url": "https://arxiv.org/abs/1208.0365v4",
        "fetched_ids": ["my1454gj18ag0m", "my144yw631qhi1"],
        "used": [
            "three-qubit GHZ and W entanglement-polytope classes (corrected rational vertex lists in lane)",
        ],
        "verified_snippets": [
            "entanglement polytope",
            "distinct GHZ- and W-type classes",
        ],
    },
]

OPEN_LEDGER = [
    "OPEN-SNG3-1: M(T_trivial) = M(T_pauli) for the four-party F2_2 duplicated-output pair remains open.",
    "OPEN-SNG3-2: M(T_F2_3_triv) = M(T_F2_3_k1) for the order-8 four-party pair remains open.",
    "OPEN-SNG3-3: M(T_C4_triv) = M(T_F2_2_triv) across different groups of order 4 remains open.",
    "OPEN-SNG3-4: whether any non-diagonal filter or non-Schubert support functional separates any same-order four-party group/cocycle pair remains open.",
    "OPEN-SNG3-5: exact moment polytopes of four-party group/cocycle tensors (local dim 4 or 8) are not determined in this lane.",
    "OPEN-SNG3-6: Q~(T_{G,alpha}) for four-party T_{G,alpha} remains open in [1,d].",
    "OPEN-SNG3-7: whether a monotone/additive/multiplicative scalar exists beyond class K and the CVZ quantum functionals remains open; no such scalar is constructed here.",
    "OPEN-SNG3-8: omega > 2 remains open and no omega claim is made.",
]

RESIDUAL_RISKS = [
    "Bounded finite computations (filter grids, vertex lists, weight grids, coefficient grids) certify finite facts only.",
    "The 2x2x2 polytope vertex lists are carried from the cited entanglement-polytope literature/corrected sibling transcription; the in-lane rational maximisation is exact but the polytope shapes are external premisses.",
    "VBCLNWZ25 and VZ26 are unrefereed v1 preprints; only abstract-level statements are cited here.",
    "The operator-invariant axiom failures are proved on declared small witness spaces and unit tensors; they refute the invariants as universal spectral points but do not classify all conceivable scalar functions of them.",
    "The ambient-box sandwich certifies blindness only for the explicitly maximising vertex tuples that are also realised by coordinate-box selections; undecided weight vectors are recorded honestly and not claimed to separate.",
    "No priority or novelty over cited authors or committed sibling lanes is claimed; no omega>2, physics, or completed-theory claim is made.",
]

NOVELTY_VERDICTS = [
    "The four-party diagonal/torus cocycle-blindness theorem is elementary and consistent with committed sibling torus-blindness text; in-lane contribution is the exact structural statement for all unit-modulus cocycles on a fixed group.",
    "The operator-invariant axiom audit reproduces and extends committed sibling obstruction statements with explicit exact certificates; no new invariant is constructed.",
    "The ambient-box sandwich for support functionals on all-cuts-flat matched tensors is an elementary exact no-go package; no new universal spectral point is claimed.",
    "The 2x2x2 rational polytope separation is a reproduction of the cited D_2/W_3 phenomenon with corrected vertex lists.",
]
