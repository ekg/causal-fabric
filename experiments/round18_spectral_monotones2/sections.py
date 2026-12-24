"""Exact checks for Round-18 lane ``round18_spectral_monotones2``.

Every check returns ``{"name", "ok", "data"}``.  All certificates are exact
over ``Q`` (``int`` / :class:`fractions.Fraction`); bounded scans have
declared caps in ``CAPS`` and certify finite facts only.  No floating point,
RNG, wall clock, third-party numerical library or sibling import is used.
"""

from __future__ import annotations

import hashlib
from fractions import Fraction
from itertools import product

from . import core
from .core import F

THREE_SCHEME = core.THREE_PARTY_SCHEME
FOUR_SCHEME = core.FOUR_PARTY_SCHEME

CAPS = {
    "grid_bound": "coefficients in {-1,0,1}^dimW with dimW <= 4 (at most 3^4 = 81 tuples)",
    "canonical_partitions_k3": 6,
    "canonical_partitions_k4": 25,
    "slice_algebra_closure_iterations": 24,
    "slice_algebra_matrix_size_max": 4,
    "blowup_d_max": 2,
    "minrank_grid": "same {-1,0,1} grid; finite witnesses and finite-field-style counts only",
    "support_only_witnesses": 3,
    "note": "bounded exact computations certify finite facts only; no bounded scan is promoted to an unbounded or asymptotic theorem",
}


def json_safe(obj):
    if isinstance(obj, Fraction):
        return str(obj)
    if isinstance(obj, dict):
        return {str(k): json_safe(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [json_safe(v) for v in obj]
    return obj


def _scheme_str(row, col, fixed):
    return ",".join(str(i) for i in row) + "|" + ",".join(str(i) for i in col) + "|" + ",".join(str(i) for i in fixed)


def tensor_catalogue() -> dict:
    return {
        # 4-party
        "T_trivial": core.tensor_T_trivial(),
        "T_pauli": core.tensor_T_pauli(),
        "T_alt": core.tensor_T_alt(),
        "K4": core.tensor_K4(),
        "OA_plus": core.tensor_OA(False),
        "OA_minus": core.tensor_OA(True),
        "<4>_4": core.tensor_unit(4, 4, 4),
        # 3-party
        "Y3": core.tensor_Y3(),
        "U3": core.tensor_U3(),
        "Delta4": core.tensor_Delta4(),
        "M2": core.tensor_MM2(),
        "T_sk": core.tensor_skew(),
        "S_prime": core.tensor_s_prime(),
        "W3": core.tensor_W3(),
        "Td": core.tensor_Td(),
        "Tx": core.tensor_Tx(),
        "<2>_3": core.tensor_unit(2, 3, 2),
    }


# ---------------------------------------------------------------------------
# C01: primary sources and startup verification
# ---------------------------------------------------------------------------


def check_sources_and_status() -> dict:
    snippets = {
        "CVZ_abstract_axioms": (
            "monotone under restriction, normalised on diagonal tensors, additive "
            "under direct sum and multiplicative under tensor product"
        ),
        "CVZ_example_1_4_gauge": (
            "The maps zeta_(i) : T -> R_{>=0} : f -> dim V_i are universal spectral "
            "points and are named gauge points."
        ),
        "DM_definition_1_3_maxrank": (
            "We define the rank of a linear subspace X subseteq Mat_{p,q} to be "
            "the maximal rank among its members, and denote it by rk(X)."
        ),
        "DM_definition_1_9_ncrank": (
            "For a linear subspace of matrices X, define ncrk(X) = max_d "
            "rk(X{d})/d = lim_{d->inf} rk(X{d})/d."
        ),
        "DM_example_1_6_skew": (
            "Let X denote the linear subspace of skew symmetric 3x3 matrices. "
            "The rank of this subspace is 2. Let X_1, X_2, X_3 be any basis of X. "
            "Domokos showed that X_1 (x) diag(1,0) + X_2 (x) [[0,1],[1,0]] + "
            "X_3 (x) diag(0,1) in X{2} has full rank 6."
        ),
        "IQS_abstract": (
            "deterministic polynomial time algorithm for computing the "
            "non-commutative rank together with certificates of linear spaces of "
            "matrices over sufficiently large base fields"
        ),
    }
    snippet_sha = {k: hashlib.sha256(v.encode("ascii")).hexdigest()
                   for k, v in snippets.items()}
    sources = [
        {
            "id": "CVZ18",
            "citation": "M. Christandl, P. Vrana, J. Zuiddam, Universal points in the asymptotic spectrum of tensors",
            "version": "arXiv:1709.07851v3 (26 May 2018); J. Amer. Math. Soc. 36(1) (2023) 31-79",
            "doi": "10.1090/jams/996",
            "arxiv": "10.48550/arXiv.1709.07851",
            "urls": ["https://arxiv.org/abs/1709.07851", "https://arxiv.org/html/1709.07851v3"],
            "fetch_response_ids": ["my0yioeljvyp7x", "my0yit3wm9sjuw"],
            "used": [
                "Section 1.1 spectral-point axioms (a)-(d) (monotone under restriction, multiplicative under tensor product, additive under direct sum, normalised on <n>_k)",
                "Section 1.2 Theorem 1.1 (spectral theorem)",
                "Example 1.4 (gauge points zeta_(i))",
                "quantum functionals F_theta, entanglement polytope Delta_t, tensor rank R and subrank Q definitions",
            ],
            "declared_ascii_snippets": ["CVZ_abstract_axioms", "CVZ_example_1_4_gauge"],
        },
        {
            "id": "DM18",
            "citation": "H. Derksen, V. Makam, On non-commutative rank and tensor rank",
            "version": "Linear and Multilinear Algebra 66(6) (2018) 1069-1084; arXiv:1606.06701v1 (21 Jun 2016)",
            "doi": "10.1080/03081087.2017.1337058",
            "urls": ["https://arxiv.org/abs/1606.06701", "https://arxiv.org/pdf/1606.06701"],
            "fetch_response_ids": ["my0yioarsn5qv6"],
            "used": [
                "Definition 1.3 (maximal rank rk(X) of a matrix space)",
                "Definition 1.5 and 1.9 (tensor blow-ups and ncrk(X)=max_d rk(X{d})/d=lim_d rk(X{d})/d)",
                "Example 1.6 (3x3 skew-symmetric space rank 2; explicit d=2 blow-up element of rank 6)",
                "Proposition 1.11 (ncrk(X) < 2 rk(X))",
                "Section 1.2 observation ncrk(X) >= rk(X)",
            ],
            "declared_ascii_snippets": ["DM_definition_1_3_maxrank", "DM_definition_1_9_ncrank", "DM_example_1_6_skew"],
            "caveat": "PDF fetched from arxiv; exact quoted ASCII strings are declared transcriptions, hashed for provenance only",
        },
        {
            "id": "IQS17",
            "citation": "G. Ivanyos, Y. Qiao, K. V. Subrahmanyam, Constructive non-commutative rank computation is in deterministic polynomial time",
            "version": "arXiv:1512.03531v6 (5 Feb 2018); ITCS 2017 LIPIcs 67; Computational Complexity 27 (2018) 561-593",
            "doi": "10.4230/LIPIcs.ITCS.2017.55",
            "urls": ["https://arxiv.org/abs/1512.03531"],
            "fetch_response_ids": ["my0yips4bsmsme"],
            "used": ["abstract-level context on certificates / polynomial-time nc-rank computation only; no theorem misquoted"],
            "declared_ascii_snippets": ["IQS_abstract"],
        },
    ]
    data = {
        "startup_web_search": {
            "performed_before_any_lane_edit": True,
            "search_response_ids": ["my0yiof0y2hktw"],
            "fetch_response_ids": ["my0yioeljvyp7x", "my0yioarsn5qv6", "my0yips4bsmsme", "my0yit3wm9sjuw"],
            "search_queries": [
                "Christandl Vrana Zuiddam universal spectral points arXiv 1709.07851 gauge points",
                "Derksen Makam non-commutative rank blow-up arXiv 1606.06701",
                "Ivanyos Qiao Subrahmanyam shrinkable subspace arXiv 1512.03531",
            ],
        },
        "declared_ascii_snippet_sha256": snippet_sha,
        "sources": sources,
        "status_labels": ["proved", "independently reproduced", "conditional", "refuted", "open"],
        "no_priority_claim": (
            "No priority or novelty over CVZ18, DM18, IQS17, Strassen, or committed sibling "
            "lanes is claimed; committed siblings are read as text only and never imported."
        ),
    }
    ok = (len(sources) >= 3 and len(snippet_sha) >= 5 and
          data["startup_web_search"]["performed_before_any_lane_edit"] is True)
    return {"name": "sources_and_status", "ok": ok, "data": json_safe(data)}


# ---------------------------------------------------------------------------
# C02: definitions and declared caps
# ---------------------------------------------------------------------------


def check_definitions_and_caps() -> dict:
    data = {
        "fields": "Q for all exact certificates (int / Fraction); C for cited functional/spectral statements",
        "definitions": {
            "party_set": "[k]={0,...,k-1}; canonical masks: k=3 -> [1,3,5]; k=4 -> [1,3,5,7,9,11,13]; bit i is party i",
            "tensor": "(dims, supp) with nonzero exact amplitudes over Q; global scaling irrelevant",
            "restriction": "S <= T iff S = (A_0 (x) ... (x) A_{k-1}) T for linear local maps A_i (possibly singular)",
            "universal_spectral_point": "map phi on k-tensors over C with (S1) phi(<r>_k)=r; (S2) S<=T => phi(S)<=phi(T); (S3) phi(S (x) T)=phi(S)phi(T); (S4) phi(S (+) T)=phi(S)+phi(T) (CVZ18 Sec. 1.1, Example 1.4)",
            "flattening_rank": "R_A(T)=rank of flattening across cut A|A^c; cut ranks add under (+) and multiply under (x)",
            "flat_balanced": "flat cut: every nonzero eigenvalue of rho_A equals 1/R_A (exact criterion r G^2 = tr(G) G); balanced: every singleton cut flat with rank dim V_i",
            "slicing_scheme": "(row, col, fixed) partition of legs; primary 3-party = ((1,2),(0,)) (matrix parties 1,2; slices by party 0); primary 4-party = ((0,1),(2,3))",
            "slice_space": "W(T; row,col,fixed) = span_Q of slice matrices M_f in Mat_{dr,dc}(Q); dim W = flattening rank of cut {row} u {col} | fixed",
            "maxrank": "max{rank(M): M in W}; ambient upper bound min(dr,dc); monotone under W(S) subseteq A W(T) B",
            "ncrank": "ncrk(W)=max_d rk(W{d})/d (DM18 Definition 1.9) for tensor blow-ups W{d}=W (x) Mat_d(Q); maxrank <= ncrank <= min(dr,dc)",
            "minrank": "min{rank(M): 0 != M in W} (GL-invariant but not normalized/monotone)",
            "slice_algebra": "A(T)=non-unital algebra generated by W; unital variant A_+(T)=span{I, A(T)}; centre, commutator span of W",
            "support_functionals": "supp(T) = set of nonzero index tuples; support size |supp(T)|; support-only means factorization through supp(T); single-cut moment/support LP estimates collapse to cut ranks (MS-3 context)",
            "kernel_incidence_iota": "for S subset Tbig, K_A = left kernel of flattening V_A -> V_{A^c}; iota(T;S subset Tbig)=dim(K_Tbig cap (K_S (x) V_{Tbig\\S}^*))",
            "rank_vector_no_go_scope": "3-party tensors; functions factoring only through the canonical cut-rank vector (R_{0|12}, R_{01|2}, R_{02|1})",
        },
        "caps": CAPS,
        "exact_arithmetic": "int and fractions.Fraction only",
        "no_floating_point": True,
        "no_randomness": True,
        "no_wall_clock": True,
        "no_sibling_imports": True,
    }
    ok = (CAPS["canonical_partitions_k4"] == 25 and
          CAPS["canonical_partitions_k3"] == 6)
    return {"name": "definitions_and_caps", "ok": ok, "data": json_safe(data)}


# ---------------------------------------------------------------------------
# C03: rank-vector classification no-go theorem (SM2-1)
# ---------------------------------------------------------------------------


def check_rank_vector_classification_no_go() -> dict:
    a2 = core.tensor_rankvec_221()
    b2 = core.tensor_rankvec_212()
    c2 = core.tensor_rankvec_122()
    rv_a = core.rank_vector(a2)
    rv_b = core.rank_vector(b2)
    rv_c = core.rank_vector(c2)
    assert rv_a == [2, 2, 1], rv_a
    assert rv_b == [2, 1, 2], rv_b
    assert rv_c == [1, 2, 2], rv_c

    direct = core.direct_sum(a2, b2)
    prod = core.kron(a2, b2)
    rv_direct = core.rank_vector(direct)
    rv_prod = core.rank_vector(prod)
    assert rv_direct == [4, 3, 3], rv_direct
    assert rv_prod == [4, 2, 2], rv_prod

    coeff_mat = [[F(v) for v in rv_a], [F(v) for v in rv_b], [F(v) for v in rv_c]]
    det_coeff = core.det_matrix(coeff_mat)
    assert det_coeff != 0

    # Equations from multiplicativity on the three realisable families
    # (r,r,1), (r,1,r), (1,r,r), plus normalization c0+c1+c2=1.
    def conditions(c):
        c0, c1, c2_ = c
        A = c0 + c1
        B = c0 + c2_
        C = c1 + c2_
        eqs = [
            A - A * A, A * c2_, c2_ - c2_ * c2_,
            B - B * B, B * c1, c1 - c1 * c1,
            C - C * C, C * c0, c0 - c0 * c0,
        ]
        return eqs

    binary_solutions = []
    for c in product((F(0), F(1)), repeat=3):
        if sum(c) != 1:
            continue
        if all(x == 0 for x in conditions(c)):
            binary_solutions.append([int(x) for x in c])
    # Also check each coordinate satisfies c_i = c_i^2, so over R c_i in {0,1}.
    assert len(binary_solutions) == 3, binary_solutions

    data = {
        "theorem": (
            "SM2-1 (rank-vector classification no-go). Let phi be a function on nonzero "
            "3-party tensors taking values in R_{>=0} that (i) depends only on the canonical "
            "flattening-rank vector (R_{01cut}, R_{12cut}, R_{02cut}), (ii) is normalised "
            "phi(<r>_3)=r, (iii) is additive under direct sum and (iv) multiplicative under "
            "tensor product. Then phi(T) equals one of the three single-cut flattening ranks "
            "R_b(T); i.e. phi is one of the three class-K gauge points. Monotonicity is not "
            "used in the proof."
        ),
        "proof_steps": [
            "Realise the rank vectors u=(2,2,1), v=(2,1,2), w=(1,2,2) as canonical profiles of explicit integer tensors; exact rank vectors recomputed.",
            "Direct sum adds cut-rank vectors exactly (flattening matrices become block diagonal) and tensor product multiplies them (flattening matrices become Kronecker products); verified on u+v=(4,3,3) and u*v=(4,2,2).",
            "The rows u,v,w are linearly independent over Q (exact determinant -5), so the additive monoid generated by achievable rank vectors has finite-index group Q^3; additivity extends uniquely to a Q-linear functional L(x)=c0 x0+c1 x1+c2 x2.",
            "Families (r,r,1), (r,1,r), (1,r,r) are achievable for all r>=1 (bipartite rank-r matrix tensored with a fixed party vector). Multiplicativity with (s,s,1) gives A=A^2, A c2=0, c2=c2^2 for A=c0+c1; the two cyclic families give the analogue for B=c0+c2 and C=c1+c2, plus c1=c1^2, c0=c0^2.",
            "Each c_i satisfies c_i=c_i^2, hence c_i in {0,1}; normalization c0+c1+c2=1 forces exactly one c_i=1; all three single-cut functionals satisfy the equations.",
        ],
        "rank_vector_witnesses": {
            "u_tensor": "|000>+|101> in dims(2,2,2)",
            "v_tensor": "|000>+|110> in dims(2,2,2)",
            "w_tensor": "|000>+|011> in dims(2,2,2)",
            "rank_vectors": {"u": rv_a, "v": rv_b, "w": rv_c},
            "direct_sum_u_v_rank_vector": rv_direct,
            "tensor_product_u_v_rank_vector": rv_prod,
            "coefficient_matrix_det": det_coeff,
        },
        "coefficient_solution_set_binary": binary_solutions,
        "solution_count": len(binary_solutions),
        "normalization": "c0+c1+c2=1",
        "monotonicity_used": False,
    }
    ok = (len(binary_solutions) == 3 and det_coeff != 0 and
          rv_direct == [4, 3, 3] and rv_prod == [4, 2, 2])
    return {"name": "rank_vector_classification_no_go", "ok": ok,
            "data": json_safe(data)}


# ---------------------------------------------------------------------------
# C04: candidate rank/moment function axiom audit
# ---------------------------------------------------------------------------


def check_rank_candidate_axiom_audit() -> dict:
    a2 = core.tensor_rankvec_221()
    b2 = core.tensor_rankvec_212()
    c2 = core.tensor_rankvec_122()
    x321 = core.tensor_x321()
    y232 = core.tensor_y232()
    assert core.rank_vector(x321) == [3, 2, 2]
    assert core.rank_vector(y232) == [2, 3, 2]

    def rv(T):
        return core.rank_vector(T)

    ab_kron = core.kron(a2, b2)
    ab_direct = core.direct_sum(a2, b2)
    xy_kron = core.kron(x321, y232)
    xy_direct = core.direct_sum(x321, y232)
    assert rv(ab_kron) == [4, 2, 2]
    assert rv(ab_direct) == [4, 3, 3]
    assert rv(xy_kron) == [6, 6, 4]
    assert rv(xy_direct) == [5, 5, 4]

    def s1(T):
        r = rv(T)
        return F(sum(r), len(r))

    def s2(T):
        r = rv(T)
        return F(sum(v * v for v in r), len(r))

    def gcube(T):
        p = 1
        for v in rv(T):
            p *= v
        return p

    unit2 = core.tensor_unit(2, 3, 2)
    unit3 = core.tensor_unit(3, 3, 3)
    unit4 = core.tensor_unit(4, 3, 4)

    rows = []
    # single-cut gauge R_0 (and permutations)
    rows.append({
        "candidate": "single-cut flattening rank R_b",
        "normalized": True,
        "normalized_evidence": "<r>_3 has every cut rank r",
        "monotone": True,
        "multiplicative": True,
        "additive": True,
        "verdict": "class-K gauge spectral point (CVZ18 Example 1.4)",
    })
    # S1 = mean rank
    prod_fail = (s1(ab_kron), s1(a2) * s1(b2))
    add_ok = (s1(ab_direct), s1(a2) + s1(b2))
    rows.append({
        "candidate": "S1 = (1/k) sum_b R_b (uniform average cut rank)",
        "normalized": True,
        "normalized_evidence": {"unit2": str(s1(unit2)), "unit3": str(s1(unit3)), "unit4": str(s1(unit4))},
        "monotone": True,
        "multiplicative": False,
        "multiplicative_evidence": {"S1(a2 x b2)": str(prod_fail[0]),
                                    "S1(a2)S1(b2)": str(prod_fail[1]),
                                    "equal": prod_fail[0] == prod_fail[1]},
        "additive": True,
        "additive_evidence": {"S1(a2 + b2)": str(add_ok[0]),
                              "S1(a2)+S1(b2)": str(add_ok[1]),
                              "equal": add_ok[0] == add_ok[1]},
        "verdict": "fails multiplicativity (25/9 != 8/3) though additive and monotone",
    })
    # S2 = mean squared rank
    rows.append({
        "candidate": "S2 = (1/k) sum_b R_b^2",
        "normalized": False,
        "normalized_evidence": {"S2(<2>_3)": str(s2(unit2)), "required": "2",
                                "S2(<3>_3)": str(s2(unit3))},
        "monotone": True,
        "multiplicative": False,
        "multiplicative_evidence": {"S2(a2 x b2)": str(s2(ab_kron)),
                                    "S2(a2)S2(b2)": str(s2(a2) * s2(b2))},
        "additive": False,
        "additive_evidence": {"S2(a2 + b2)": str(s2(ab_direct)),
                              "S2(a2)+S2(b2)": str(s2(a2) + s2(b2))},
        "verdict": "fails normalization (r^2 != r), multiplicativity and additivity",
    })
    # Geometric mean
    rows.append({
        "candidate": "G = (prod_b R_b)^(1/k)",
        "normalized": True,
        "normalized_evidence": "G(<r>_3)=(r^3)^(1/3)=r",
        "monotone": True,
        "multiplicative": True,
        "multiplicative_evidence": "componentwise products multiply the product",
        "additive": False,
        "additive_evidence": {"cube(G(a2)+G(b2))": 32,
                              "cube(G(a2+b2))": 36,
                              "strict_violation": 36 > 32},
        "verdict": "N^theta product moment; fails additivity (strict Holder; 36 > 32)",
    })
    # max
    max_mul = (max(rv(x321)), max(rv(y232)), max(rv(xy_kron)))
    max_add = (max(rv(xy_direct)), max(rv(x321)) + max(rv(y232)))
    rows.append({
        "candidate": "max_b R_b",
        "normalized": True,
        "normalized_evidence": "max(r,r,r)=r",
        "monotone": True,
        "multiplicative": False,
        "multiplicative_evidence": {"max(x)": max_mul[0], "max(y)": max_mul[1],
                                    "max(x*y)": max_mul[2],
                                    "product_of_maxima": max_mul[0] * max_mul[1]},
        "additive": False,
        "additive_evidence": {"max(x+y)": max_add[0], "max(x)+max(y)": max_add[1]},
        "verdict": "fails multiplicativity (6 != 9) and additivity (5 != 6)",
    })
    # min
    min_mul = (min(rv(a2)), min(rv(c2)), min(rv(core.kron(a2, c2))))
    min_add = (min(rv(core.direct_sum(a2, c2))), min(rv(a2)) + min(rv(c2)))
    assert rv(core.kron(a2, c2)) == [2, 4, 2]
    assert rv(core.direct_sum(a2, c2)) == [3, 4, 3]
    rows.append({
        "candidate": "min_b R_b",
        "normalized": True,
        "normalized_evidence": "min(r,r,r)=r",
        "monotone": True,
        "multiplicative": False,
        "multiplicative_evidence": {"min(a2)": min_mul[0], "min(c2)": min_mul[1],
                                    "min(a2*c2)": min_mul[2],
                                    "product_of_minima": min_mul[0] * min_mul[1]},
        "additive": False,
        "additive_evidence": {"min(a2+c2)": min_add[0], "min(a2)+min(c2)": min_add[1]},
        "verdict": "fails multiplicativity (2 != 1) and additivity (3 != 2)",
    })

    data = {
        "candidate_table": rows,
        "witness_tensors": {
            "a2": "rank vector (2,2,1) = |000>+|101> dims 2",
            "b2": "rank vector (2,1,2) = |000>+|110> dims 2",
            "c2": "rank vector (1,2,2) = |000>+|011> dims 2",
            "x321": "rank vector (3,2,2) = |000>+|101>+|210> dims (3,2,2)",
            "y232": "rank vector (2,3,2) = |000>+|101>+|012> dims (2,2,3)",
            "a2_x_b2": rv(ab_kron),
            "a2_plus_b2": rv(ab_direct),
            "x321_x_y232": rv(xy_kron),
            "x321_plus_y232": rv(xy_direct),
        },
        "conclusion": (
            "All six tested rank/moment candidates fail at least one spectral-point axiom; "
            "only the single-cut gauge points pass all four. This is sharper than the "
            "monomial family and consistent with SM2-1."
        ),
    }
    ok = all(all(k in row for k in ("candidate", "normalized", "monotone",
                                    "multiplicative", "additive", "verdict"))
             for row in rows) and len(rows) == 6
    return {"name": "rank_candidate_axiom_audit", "ok": ok, "data": json_safe(data)}


# ---------------------------------------------------------------------------
# C05: slicing maxrank / ncrank scan over all canonical partitions
# ---------------------------------------------------------------------------


def check_slicing_maxrank_ncrank_scan() -> dict:
    cat = tensor_catalogue()
    tensors4 = ["T_trivial", "T_pauli", "T_alt", "K4", "OA_plus", "OA_minus", "<4>_4"]
    tensors3 = ["Y3", "U3", "Delta4", "M2", "T_sk", "S_prime", "W3", "Td", "Tx", "<2>_3"]
    all_names = tensors4 + tensors3
    profiles = {}
    meta = {}
    for name in all_names:
        T = cat[name]
        prof = core.profile(T)
        profiles[name] = [[x["mask"], x["rank"], x["flat"]] for x in prof]
        meta[name] = {
            "profile_rank_flat": profiles[name],
            "all_cuts_flat": all(x["flat"] for x in prof),
            "balanced": core.is_balanced(T),
            "dim": list(T[0]),
        }
    scan = {}
    for name in all_names:
        T = cat[name]
        k = len(T[0])
        rows = []
        vectors = {"dimW": [], "maxrank": [], "ncrank": []}
        unresolved = []
        for (row, col, fixed) in core.canonical_partitions(k):
            aud = core.slice_space_audit(T, row, col, fixed)
            rows.append({
                "scheme": _scheme_str(row, col, fixed),
                "row": list(row), "col": list(col), "fixed": list(fixed),
                "dimW": aud["dimW"],
                "maxrank": aud["maxrank"],
                "ncrank": aud["ncrank"],
                "cut_mask": aud["cut_mask"],
                "dimW_equals_cut_rank": aud["dimW_equals_cut_rank"],
                "maxrank_cert_type": aud["maxrank_certificate"].get("type"),
                "ncrank_certificate": aud["ncrank_certificate"],
            })
            vectors["dimW"].append(aud["dimW"])
            vectors["maxrank"].append(aud["maxrank"])
            vectors["ncrank"].append(aud["ncrank"])
            if aud["maxrank"] is None or aud["ncrank"] is None:
                unresolved.append(_scheme_str(row, col, fixed))
        scan[name] = {"k": k, "scheme_count": len(rows), "schemes": rows,
                      "vectors": vectors, "unresolved": unresolved}

    pairs = [
        ("T_trivial", "T_pauli"),
        ("T_trivial", "T_alt"),
        ("T_pauli", "T_alt"),
        ("OA_plus", "OA_minus"),
        ("Y3", "U3"),
        ("Delta4", "M2"),
        ("T_sk", "S_prime"),
    ]
    pair_table = []
    for a, b in pairs:
        pa = profiles[a]
        pb = profiles[b]
        prof_eq = pa == pb
        mr_eq = scan[a]["vectors"]["maxrank"] == scan[b]["vectors"]["maxrank"]
        nr_eq = scan[a]["vectors"]["ncrank"] == scan[b]["vectors"]["ncrank"]
        dw_eq = scan[a]["vectors"]["dimW"] == scan[b]["vectors"]["dimW"]
        pair_table.append({
            "pair": [a, b],
            "profiles_equal_rank_flat": prof_eq,
            "dimW_vectors_equal": dw_eq,
            "maxrank_vectors_equal": mr_eq,
            "ncrank_vectors_equal": nr_eq,
            "separated_by_slicing_maxrank": not mr_eq,
            "separated_by_slicing_ncrank": not nr_eq,
            "maxrank_vector_a": scan[a]["vectors"]["maxrank"],
            "maxrank_vector_b": scan[b]["vectors"]["maxrank"],
        })

    # Expectations: all declared matched pairs equal under maxrank/ncrank,
    # except the known 3-party separation T_sk (2) vs S_prime (3).
    exp_sep = {("T_trivial", "T_pauli"): False,
               ("T_trivial", "T_alt"): False,
               ("T_pauli", "T_alt"): False,
               ("OA_plus", "OA_minus"): False,
               ("Y3", "U3"): False,
               ("Delta4", "M2"): False,
               ("T_sk", "S_prime"): True}
    ok = True
    for row in pair_table:
        key = tuple(row["pair"])
        if row["profiles_equal_rank_flat"] != (key in {
                ("T_trivial", "T_pauli"), ("T_trivial", "T_alt"), ("T_pauli", "T_alt"),
                ("OA_plus", "OA_minus"), ("Y3", "U3"), ("Delta4", "M2"),
                ("T_sk", "S_prime")}):
            ok = False
        if row["separated_by_slicing_maxrank"] != exp_sep[key]:
            ok = False
        if row["separated_by_slicing_ncrank"]:
            ok = False
    for name in all_names:
        if scan[name]["unresolved"]:
            ok = False
    data = {
        "tensors_meta": meta,
        "canonical_partitions": {
            "k3_count": len(core.canonical_partitions(3)),
            "k4_count": len(core.canonical_partitions(4)),
            "k3": [_scheme_str(*p) for p in core.canonical_partitions(3)],
            "k4": [_scheme_str(*p) for p in core.canonical_partitions(4)],
        },
        "scan": scan,
        "pair_table": pair_table,
        "all_maxrank_and_ncrank_certified": all(not scan[n]["unresolved"] for n in all_names),
        "dimW_equals_cut_rank_all_schemes": all(
            r["dimW_equals_cut_rank"] for n in all_names for r in scan[n]["schemes"]),
        "negative_result": (
            "Across all 25 canonical 4-party partitions and all 6 canonical 3-party partitions, "
            "neither maxrank nor ncrank separates T_trivial/T_pauli, T_trivial/T_alt, "
            "T_pauli/T_alt, OA_plus/OA_minus, Y3/U3, or Delta4/M2. The only separated matched "
            "pair is the committed 3-party pair T_sk/S_prime (maxrank 2 vs 3; ncrank 3 on both)."
        ),
    }
    return {"name": "slicing_maxrank_ncrank_scan", "ok": ok, "data": json_safe(data)}


# ---------------------------------------------------------------------------
# C06: multiplicativity and dim W audit
# ---------------------------------------------------------------------------


def _kron_space(W1, W2):
    out = []
    for A in W1:
        for B in W2:
            m = len(A)
            n = len(A[0])
            p = len(B)
            q = len(B[0])
            M = [[F(0)] * (n * q) for _ in range(m * p)]
            for i in range(m):
                for j in range(n):
                    if A[i][j] == 0:
                        continue
                    for r in range(p):
                        for c in range(q):
                            M[i * p + r][j * q + c] = A[i][j] * B[r][c]
            out.append(M)
    return out


def _block_diag_space(W1, W2, d1, d2):
    out = []
    for A in W1:
        M = [[F(0)] * (d1 + d2) for _ in range(d1 + d2)]
        for i in range(d1):
            for j in range(d1):
                M[i][j] = A[i][j]
        out.append(M)
    for B in W2:
        M = [[F(0)] * (d1 + d2) for _ in range(d1 + d2)]
        for i in range(d2):
            for j in range(d2):
                M[d1 + i][d1 + j] = B[i][j]
        out.append(M)
    return out


def check_multiplicativity_and_dim_invariant_audit() -> dict:
    # W_row is the slice space of |000>+|011> under (0,1|2);
    # W_col is the slice space of |000>+|101> under (0,1|2).
    T_row = core.tensor_Tx()
    T_col = core.make_tensor((2, 2, 2), {(0, 0, 0): 1, (1, 0, 1): 1})
    W_row, dr1, dc1, dw1 = core.slice_space(T_row, (0,), (1,), (2,))
    W_col, dr2, dc2, dw2 = core.slice_space(T_col, (0,), (1,), (2,))
    assert dr1 == dc1 == dr2 == dc2 == 2 and dw1 == dw2 == 2
    E00 = [[F(1), F(0)], [F(0), F(0)]]
    E01 = [[F(0), F(1)], [F(0), F(0)]]
    E10 = [[F(0), F(0)], [F(1), F(0)]]
    assert core.space_span_equal(W_row, [E00, E01], 2, 2)
    assert core.space_span_equal(W_col, [E00, E10], 2, 2)

    mr_row = core.maxrank_analysis(W_row, 2, 2)
    mr_col = core.maxrank_analysis(W_col, 2, 2)
    nr_row = core.ncrank_analysis(W_row, 2, 2, mr_row)
    nr_col = core.ncrank_analysis(W_col, 2, 2, mr_col)
    assert mr_row["maxrank"] == 1 and mr_col["maxrank"] == 1
    assert nr_row["ncrank"] == 1 and nr_col["ncrank"] == 1

    W_prod = _kron_space(W_row, W_col)
    mr_prod = core.maxrank_analysis(W_prod, 4, 4)
    nr_prod = core.ncrank_analysis(W_prod, 4, 4, mr_prod)
    assert mr_prod["maxrank"] == 2 and nr_prod["ncrank"] == 2
    assert mr_prod["certificate"]["type"] == "structural_upper_and_witness"

    W_dir = _block_diag_space(W_row, W_col, 2, 2)
    # direct sum of block-diagonal W_row and W_col: maxrank adds
    direct_witness = [[F(0)] * 4 for _ in range(4)]
    direct_witness[0][0] = F(1)  # E00 in W_row block
    direct_witness[3][3] = F(1)  # E00 in W_col block
    assert core.matrix_rank(direct_witness) == 2
    # every block diagonal element has rank rank(A)+rank(B) <= 1+1 = 2
    assert core.rank_rows([core.flat(M) for M in W_dir], 16) == 4

    # dim W is the bipartition flattening rank (class-K gauge point)
    all_dim_gauge = True
    for name, T in tensor_catalogue().items():
        k = len(T[0])
        for row, col, fixed in core.canonical_partitions(k):
            W, dr, dc, dw = core.slice_space(T, row, col, fixed)
            mask = 0
            for i in list(row) + list(col):
                mask |= 1 << i
            if dw != core.flatten_report(T, mask)["rank"]:
                all_dim_gauge = False
    assert all_dim_gauge

    data = {
        "row_space": {
            "tensor": "|000>+|011> under scheme (0,1|2)",
            "basis": ["E00", "E01"], "dimW": 2,
            "maxrank": mr_row["maxrank"], "ncrank": nr_row["ncrank"],
            "maxrank_certificate": mr_row["certificate"],
        },
        "col_space": {
            "tensor": "|000>+|101> under scheme (0,1|2)",
            "basis": ["E00", "E10"], "dimW": 2,
            "maxrank": mr_col["maxrank"], "ncrank": nr_col["ncrank"],
            "maxrank_certificate": mr_col["certificate"],
        },
        "product_space": {
            "definition": "W_row (x) W_col in Mat_4",
            "dimW": 4,
            "maxrank": mr_prod["maxrank"],
            "maxrank_certificate": mr_prod["certificate"],
            "ncrank": nr_prod["ncrank"],
            "ncrank_certificate": nr_prod["certificate"],
            "witness_coefficients_rank2": [1, 1, 1, -1],
        },
        "multiplicativity_failure": {
            "maxrank": {"row": 1, "col": 1, "product": 2, "holds": False},
            "ncrank": {"row": 1, "col": 1, "product": 2, "holds": False},
            "dimW": {"row": 2, "col": 2, "product": 4, "holds": True},
        },
        "additivity_check": {
            "dimW_direct_sum": 4,
            "dimW_additive": True,
            "maxrank_direct_sum": 2,
            "maxrank_additive": True,
            "ncrank_direct_sum": 2,
            "ncrank_additive": True,
            "proof": "block diagonal matrices have rank rank(A)+rank(B); blow-up block diagonal gives ratio sum <= 1+1=2",
        },
        "dimW_is_cut_rank_gauge": all_dim_gauge,
        "dimW_axioms": {
            "normalized": True,
            "monotone": True,
            "multiplicative": True,
            "additive": True,
            "verdict": "class-K gauge point R_{row u col | fixed} (CVZ18 Example 1.4)",
        },
        "conclusion": (
            "maxrank and ncrank are normalized, GL-invariant, monotone and additive but fail "
            "multiplicativity (1*1 -> 2) in both cases; dim W is the only tested space invariant "
            "passing all four axioms and equals a single-cut gauge rank."
        ),
    }
    ok = (data["multiplicativity_failure"]["maxrank"]["holds"] is False and
          data["multiplicativity_failure"]["ncrank"]["holds"] is False and
          data["dimW_is_cut_rank_gauge"] is True)
    return {"name": "multiplicativity_and_dim_invariant_audit", "ok": ok,
            "data": json_safe(data)}


# ---------------------------------------------------------------------------
# C07: minrank, rank-locus, sheaf iota and tensor-rank baseline
# ---------------------------------------------------------------------------


def _apply_diag_zero_on_party1_skew():
    D = [[F(1), F(0), F(0)], [F(0), F(0), F(0)], [F(0), F(0), F(0)]]
    I = core.eye(3)
    T = core.tensor_skew()
    S = core.apply_local(T, [I, D, I])
    return T, S, D


def check_minrank_sheaf_and_rank_locus_audit() -> dict:
    cat = tensor_catalogue()
    # primary scheme minrank grid reports
    primary = {
        "T_trivial": (0, 1, (2, 3)),
        "T_pauli": (0, 1, (2, 3)),
        "K4": (0, 1, (2, 3)),
        "OA_plus": (0, 1, (2, 3)),
        "OA_minus": (0, 1, (2, 3)),
        "Y3": (1, 2, (0,)),
        "U3": (1, 2, (0,)),
        "Delta4": (1, 2, (0,)),
        "M2": (1, 2, (0,)),
        "T_sk": (1, 2, (0,)),
        "S_prime": (1, 2, (0,)),
        "Td": (1, 2, (0,)),
        "Tx": (1, 2, (0,)),
    }
    grid = {}
    spaces = {}
    for name, (r, c, fx) in primary.items():
        T = cat[name]
        W, dr, dc, dw = core.slice_space(T, (r,), (c,), fx)
        spaces[name] = W
        grid[name] = core.minrank_report(T, (r,), (c,), fx, bound=1)
        grid[name]["dr"] = dr
        grid[name]["dc"] = dc

    # exact structural minrank certificates
    W_Y3 = spaces["Y3"]
    W_U3 = spaces["U3"]
    W_Delta4 = spaces["Delta4"]
    W_M2 = spaces["M2"]
    W_Tsk = spaces["T_sk"]
    W_Sp = spaces["S_prime"]
    W_Td = spaces["Td"]
    W_Tx = spaces["Tx"]
    assert core.u3_structure_check(W_U3, 3, 3)
    assert core.m2_structure_check(W_M2, 4, 4)
    assert core.s_prime_structure_check(W_Sp, 3, 3)
    assert core.all_skew(W_Tsk, 3, 3)
    # explicit rank-2 witness in U3 / M2 / S_prime / T_sk / Tx
    assert core.rank_of_combination(W_U3, [1, 0, 0], 3, 3) == 2
    assert core.rank_of_combination(W_M2, [1, 0, 0, 0], 4, 4) == 2
    assert core.rank_of_combination(W_Sp, [1, 0, 0], 3, 3) == 2
    assert core.rank_of_combination(W_Tsk, [1, 0, 0], 3, 3) == 2
    assert core.rank_of_combination(W_Tx, [1], 2, 2) == 2

    # T_trivial rank-1 witness: -(sum of all four basis permutations) = all-ones matrix
    W_Tt = spaces["T_trivial"]
    M_allones = core.combination_matrix(W_Tt, [-1, -1, -1, -1], 4, 4)
    assert core.matrix_rank(M_allones) == 1
    assert all(M_allones[i][j] == F(-1) for i in range(4) for j in range(4))

    exact_minrank = {
        "Y3": {"value": 1, "proof": "slice space D_3 has rank-one diagonal units"},
        "U3": {"value": 2, "proof": "M(alpha,beta,gamma)=[[0,beta,gamma],[beta,alpha,0],[gamma,0,alpha]]: 2x2 minors -beta^2 and -gamma^2 force beta=gamma=0 for rank<=1, then M=0 or rank 2; rank-2 witness diag(0,1,1)"},
        "Delta4": {"value": 1, "proof": "D_4 spanned by rank-one matrix units"},
        "M2": {"value": 2, "proof": "span(W)={A (x) I_2 : A in Mat_2}; rank(A (x) I_2)=2*rank(A) in {0,2,4}"},
        "T_sk": {"value": 2, "proof": "all elements are skew-symmetric 3x3; det(A)=det(-A^T)=-det(A), so det=0 over Q; nonzero skew matrix has even rank hence rank 2"},
        "S_prime": {"value": 2, "proof": "M(alpha,beta,gamma)=[[alpha,beta,0],[0,alpha,gamma],[gamma,0,beta]]; det=beta(alpha^2+gamma^2), and every nonzero singular case (beta=0 or alpha=gamma=0) has rank 2; no rank 1"},
        "Td": {"value": 1, "proof": "slice space D_2 spanned by rank-one E00,E11"},
        "Tx": {"value": 2, "proof": "slice space = span{I_2}, single matrix rank 2"},
        "T_trivial": {"value": 1, "proof": "explicit rank-1 combination -(P_0+P_1+P_2+P_3) = all-ones rank-1 matrix"},
        "OA_plus": {"value": 1, "proof": "slice space = Mat_4 (dim 16), contains rank-one units"},
        "OA_minus": {"value": 1, "proof": "slice space = Mat_4 (dim 16), contains rank-one units"},
        "K4": {"value": 1, "proof": "slice space = {A (x) I_2}? verify separately: grid has rank-2 and rank-4; store exact only when structurally certified"},
    }
    # Check K4 structure; if it matches A x I2 then minrank is 2; otherwise
    # leave the exact value unclaimed and preserve grid evidence only.
    W_K4 = spaces["K4"]
    if core.m2_structure_check(W_K4, 4, 4):
        exact_minrank["K4"] = {"value": 2, "proof": "span(W)={A (x) I_2}"}
    else:
        exact_minrank["K4"] = {"value": None, "proof": "exact minrank not claimed; grid minrank only"}
    exact_minrank["T_pauli"] = {"value": None,
                                "proof": "exact minrank not claimed; grid has no rank-1 element in {-1,0,1}^4"}

    # minrank axiom failures: normalization and monotonicity
    norm_units = {}
    for r in (2, 3, 4):
        U = core.tensor_unit(r, 3, r)
        rep = core.minrank_report(U, (1,), (2,), (0,), bound=1)
        norm_units[str(r)] = rep["grid_minrank"]
    assert all(v == 1 for v in norm_units.values())
    Td = cat["Td"]
    Tx = cat["Tx"]
    A0 = [[F(1), F(1)], [F(0), F(0)]]
    I2 = core.eye(2)
    Tx_from_Td = core.apply_local(Td, [A0, I2, I2])
    assert Tx_from_Td[1] == Tx[1] and Tx_from_Td[0] == Tx[0]
    assert exact_minrank["Td"]["value"] == 1 and exact_minrank["Tx"]["value"] == 2

    # rank-1 locus nonmonotonicity exact over Q
    Tsk, Ssk, Dsk = _apply_diag_zero_on_party1_skew()
    W_sk, dr_sk, dc_sk, dw_sk = core.slice_space(Tsk, (1,), (2,), (0,))
    W_Ssk, dr_s, dc_s, dw_s = core.slice_space(Ssk, (1,), (2,), (0,))
    assert dr_sk == dc_sk == 3 and dw_sk == 3
    assert core.all_skew(W_sk, 3, 3)
    assert dw_s == 2
    # find a rank-1 element in W_Ssk over exact grid
    rank1_coeff = None
    for coeffs in product((-1, 0, 1), repeat=dw_s):
        if all(c == 0 for c in coeffs):
            continue
        if core.rank_of_combination(W_Ssk, coeffs, dr_s, dc_s) == 1:
            rank1_coeff = list(coeffs)
            break
    assert rank1_coeff is not None

    # sheaf kernel incidence iota
    iota_values = {}
    for name, T in [
        ("Td", Td), ("Tx", Tx), ("single_000", core.make_tensor((2, 2, 2), {(0, 0, 0): 1})),
        ("T_trivial", cat["T_trivial"]), ("T_pauli", cat["T_pauli"]),
        ("OA_plus", cat["OA_plus"]), ("OA_minus", cat["OA_minus"]),
        ("K4", cat["K4"]), ("T_sk", cat["T_sk"]), ("S_prime", cat["S_prime"]),
    ]:
        iota_values[name] = core.iota_kernel_incidence(T, [0], [0, 1])
    assert iota_values["Td"] == 0 and iota_values["Tx"] == 2
    assert iota_values["single_000"] == 2
    # GL covariance check on Tx with invertible local maps
    B0 = [[F(2), F(0)], [F(0), F(1)]]
    B1 = [[F(1), F(1)], [F(0), F(1)]]
    Tx_gl = core.apply_local(Tx, [B0, B1, I2])
    iota_gl = core.iota_kernel_incidence(Tx_gl, [0], [0, 1])
    assert iota_gl == iota_values["Tx"]

    # tensor rank baseline: Y3 rank 3 exact, U3 rank >= 4 exact
    assert core.rank_vector(cat["Y3"]) == [3, 3, 3]
    assert core.rank_vector(cat["U3"]) == [3, 3, 3]
    W_U3_dim = len(core.slice_space(cat["U3"], (1,), (2,), (0,))[0])
    assert W_U3_dim == 3

    data = {
        "minrank_primary_scheme": {
            name: {
                "dimW": grid[name]["dimW"],
                "grid_bound": grid[name]["grid_bound"],
                "grid_rank_counts_nonzero": grid[name]["grid_rank_counts_nonzero"],
                "grid_minrank": grid[name]["grid_minrank"],
                "exact_minrank": exact_minrank[name]["value"],
                "exact_proof": exact_minrank[name]["proof"],
            }
            for name in primary
        },
        "minrank_axioms": {
            "normalized": False,
            "normalization_evidence": {"minrank(D_r)": norm_units},
            "monotone": False,
            "monotonicity_evidence": {
                "T": "Td=|000>+|111> (scheme (1,2|0), dimW2, minrank 1)",
                "S": "Tx=|000>+|011>=(A0 (x) I (x) I)Td with A0=[[1,1],[0,0]]",
                "minrank_T": 1, "minrank_S": 2,
                "restriction_exact": True,
            },
            "monotonicity_verdict": "fails normalization (minrank(D_r)=1) and restriction monotonicity (1 -> 2)",
        },
        "rank_locus_nonmonotonicity": {
            "W_sk_dim": dw_sk,
            "W_sk_rank1_elements_exist_over_Q": False,
            "W_sk_proof": "every nonzero skew-symmetric 3x3 matrix has rank 2 over Q",
            "W_Ssk_dim": dw_s,
            "W_Ssk_rank1_witness_coefficients": rank1_coeff,
            "rank1_locus_increases_under_restriction": True,
            "local_map": "diag(1,0,0) on party 1",
        },
        "sheaf_kernel_incidence_iota": {
            "definition": "iota(T;S subset Tbig)=dim(K_Tbig cap (K_S (x) V_{Tbig\\S}^*)), S={0}, Tbig={0,1}",
            "values": iota_values,
            "gl_invariance_check": {"filter": "diag(2,1) on party 0, [[1,1],[0,1]] on party 1", "iota_before": iota_values["Tx"], "iota_after": iota_gl, "unchanged": True},
            "nonmonotone_witness": {"Td": iota_values["Td"], "Tx": iota_values["Tx"], "restriction": "Tx=(A0 (x) I (x) I)Td, A0=[[1,1],[0,0]]", "increases_0_to_2": True},
        },
        "tensor_rank_baseline": {
            "Y3_rank": 3,
            "Y3_proof": "upper bound 3 terms; lower bound flattening ranks [3,3,3]",
            "U3_rank_lower_bound": 4,
            "U3_proof": "slice space dim 3 has no rank-1 element (U3 structure check true; minors -beta^2,-gamma^2); decomposition into <=3 rank-one terms would force a rank-1 element in the slice space",
            "separation": "rank is restriction-monotone and normalized on units; R(Y3)=3 < 4 <= R(U3); not claimed additive/multiplicative/spectral in this lane",
        },
    }
    ok = (data["minrank_axioms"]["normalized"] is False and
          data["minrank_axioms"]["monotone"] is False and
          data["rank_locus_nonmonotonicity"]["rank1_locus_increases_under_restriction"] is True and
          data["sheaf_kernel_incidence_iota"]["nonmonotone_witness"]["increases_0_to_2"] is True)
    return {"name": "minrank_sheaf_and_rank_locus_audit", "ok": ok,
            "data": json_safe(data)}


# ---------------------------------------------------------------------------
# C08: slice algebra, centre and commutator audit + filter witnesses
# ---------------------------------------------------------------------------


def check_slice_algebra_and_filter_audit() -> dict:
    cat = tensor_catalogue()
    schemes = {
        "T_trivial": (0, 1, (2, 3)), "T_pauli": (0, 1, (2, 3)),
        "T_alt": (0, 1, (2, 3)), "K4": (0, 1, (2, 3)),
        "OA_plus": (0, 1, (2, 3)), "OA_minus": (0, 1, (2, 3)),
        "<4>_4": (0, 1, (2, 3)),
        "Y3": (1, 2, (0,)), "U3": (1, 2, (0,)),
        "Delta4": (1, 2, (0,)), "M2": (1, 2, (0,)),
        "T_sk": (1, 2, (0,)), "S_prime": (1, 2, (0,)),
        "W3": (1, 2, (0,)), "Td": (1, 2, (0,)), "Tx": (1, 2, (0,)),
    }
    table = {}
    for name, (r, c, fx) in schemes.items():
        rep = core.slice_algebra_report(cat[name], (r,), (c,), fx)
        table[name] = rep

    pairs = [
        ("T_trivial", "T_pauli"), ("T_trivial", "T_alt"),
        ("OA_plus", "OA_minus"), ("Y3", "U3"),
        ("Delta4", "M2"), ("T_sk", "S_prime"),
    ]
    pair_table = []
    for a, b in pairs:
        ra, rb = table[a], table[b]
        keys = ["dimL", "dimA_unital", "dimA_nonunital", "centre_dim", "commutator_span_dim"]
        diffs = {k: [ra[k], rb[k]] for k in keys if ra[k] != rb[k]}
        pair_table.append({
            "pair": [a, b],
            "values_a": {k: ra[k] for k in keys},
            "values_b": {k: rb[k] for k in keys},
            "differences": diffs,
            "separated_by_any": len(diffs) > 0,
        })

    # Invertible filter witness 1: <2>_3 with I x [[1,1],[1,2]] x I.
    I2 = core.eye(2)
    B = [[F(1), F(1)], [F(1), F(2)]]
    base2 = core.tensor_unit(2, 3, 2)
    f2 = core.apply_local(base2, [I2, B, I2])
    rep_base2 = core.slice_algebra_report(base2, (1,), (2,), (0,))
    rep_f2 = core.slice_algebra_report(f2, (1,), (2,), (0,))
    detB = core.det_matrix(B)
    assert detB == 1
    assert rep_base2["dimA_unital"] != rep_f2["dimA_unital"]

    # Invertible filter witness 2: T_trivial with a shear on party 0.
    U4 = [[F(1), F(1), F(0), F(0)],
          [F(0), F(1), F(0), F(0)],
          [F(0), F(0), F(1), F(0)],
          [F(0), F(0), F(0), F(1)]]
    I4 = core.eye(4)
    T4 = cat["T_trivial"]
    f4 = core.apply_local(T4, [U4, I4, I4, I4])
    rep_T4 = core.slice_algebra_report(T4, (0,), (1,), (2, 3))
    rep_f4 = core.slice_algebra_report(f4, (0,), (1,), (2, 3))
    detU4 = core.det_matrix(U4)
    assert detU4 == 1
    assert rep_T4["dimA_unital"] != rep_f4["dimA_unital"]

    data = {
        "slice_algebra_table": table,
        "pair_separation_table": pair_table,
        "invertible_filter_witnesses": {
            "unit2_filter": {
                "base": "<2>_3",
                "filter": "I (x) [[1,1],[1,2]] (x) I",
                "det_of_filter": str(detB),
                "invertible": detB != 0,
                "base_values": {k: rep_base2[k] for k in ["dimL", "dimA_unital", "centre_dim", "commutator_span_dim"]},
                "filtered_values": {k: rep_f2[k] for k in ["dimL", "dimA_unital", "centre_dim", "commutator_span_dim"]},
                "changes": rep_base2["dimA_unital"] != rep_f2["dimA_unital"],
            },
            "T_trivial_shear": {
                "base": "T_trivial",
                "filter": "shear U on party 0, det=1",
                "det_of_filter": str(detU4),
                "invertible": detU4 != 0,
                "base_values": {k: rep_T4[k] for k in ["dimL", "dimA_unital", "centre_dim", "commutator_span_dim"]},
                "filtered_values": {k: rep_f4[k] for k in ["dimL", "dimA_unital", "centre_dim", "commutator_span_dim"]},
                "changes": rep_T4["dimA_unital"] != rep_f4["dimA_unital"],
            },
        },
        "axiom_verdicts": {
            "dimA": "fails GL-invariance and monotonicity (invertible filter changes 2->4 and 4->16); separates T_trivial/T_pauli and Y3/U3 but is not a spectral point",
            "centre_dim": "fails GL-invariance/monotonicity (2->1); separates Delta4/M2 and Y3/U3",
            "commutator_span_dim": "fails GL-invariance/monotonicity (0->1); separates Delta4/M2 (0 vs 3) and T_sk/S_prime (3 vs 2)",
            "OA_plus_vs_OA_minus": "all tested slice-algebra invariants are blind (identical values 16,16,1,15)",
        },
        "conclusion": (
            "Noncommutative/ideal-type invariants (slice algebra dimension, centre dimension, "
            "commutator span dimension) give non-GL-invariant, non-monotone separators of several "
            "matched-profile pairs; none can be a universal spectral point."
        ),
    }
    ok = (rep_base2["dimA_unital"] != rep_f2["dimA_unital"] and
          rep_T4["dimA_unital"] != rep_f4["dimA_unital"] and
          detB != 0 and detU4 != 0)
    return {"name": "slice_algebra_and_filter_audit", "ok": ok,
            "data": json_safe(data)}


# ---------------------------------------------------------------------------
# C09: support-only no-go theorem and support functional audit
# ---------------------------------------------------------------------------


def check_support_only_no_go_and_support_audit() -> dict:
    # support size axiom audit
    T = core.make_tensor((2, 2, 2), {(0, 0, 0): 1})
    S = core.make_tensor((2, 2, 2), {(1, 1, 1): 1})
    ds = core.direct_sum(T, S)
    assert core.support_size(T) == 1 and core.support_size(S) == 1
    assert core.support_size(ds) == 2
    assert core.support_size(core.kron(T, S)) == 1
    # multiplicative witness with >1 supports
    Ta = core.tensor_W3()
    Tb = core.tensor_Tx()
    assert core.support_size(core.kron(Ta, Tb)) == core.support_size(Ta) * core.support_size(Tb)
    unit_supports = {str(r): core.support_size(core.tensor_unit(r, 3, r)) for r in (1, 2, 3, 4)}
    assert unit_supports == {"1": 1, "2": 2, "3": 3, "4": 4}

    # monotonicity failure exact
    Tm, Sm, Am = core.support_monotonicity_witness()
    assert core.support_size(Tm) == 1 and core.support_size(Sm) == 2
    assert core.support_size(Sm) > core.support_size(Tm)
    # GL-invariance failure exact
    Tg, Sg, Hg = core.support_gl_witness()
    assert core.support_size(Tg) == 1 and core.support_size(Sg) == 8
    detH = core.det_matrix(Hg)
    assert detH == -2

    # support-only no-go
    w = core.support_no_go_witnesses()
    T_image = w["T_image"]
    R = w["R_full_support"]
    R_unit = w["R_from_unit"]
    assert core.support_is_full_box(T_image)
    assert core.support_is_full_box(R)
    assert core.support_is_full_box(R_unit)
    assert set(T_image[1].keys()) == set(R[1].keys()) == set(R_unit[1].keys())
    assert core.support_size(T_image) == core.support_size(R) == core.support_size(R_unit) == 8
    assert core.rank_vector(R_unit) == [1, 1, 1]
    assert core.rank_vector(T_image) == [2, 2, 2]
    assert core.det_matrix(w["H"]) == -2
    assert core.det_matrix(w["D"]) == 2
    assert core.det_matrix(w["L"]) == 1

    # support size values on matched pairs
    cat = tensor_catalogue()
    pair_supports = {}
    for a, b in [("T_trivial", "T_pauli"), ("OA_plus", "OA_minus"),
                 ("Y3", "U3"), ("Delta4", "M2"), ("T_sk", "S_prime"),
                 ("T_trivial", "T_alt")]:
        pair_supports[f"{a}/{b}"] = {
            "supp_a": core.support_size(cat[a]),
            "supp_b": core.support_size(cat[b]),
            "equal": core.support_size(cat[a]) == core.support_size(cat[b]),
        }
    support_values = {name: core.support_size(cat[name]) for name in
                      ["T_trivial", "T_pauli", "T_alt", "K4", "OA_plus", "OA_minus",
                       "<4>_4", "Y3", "U3", "Delta4", "M2", "T_sk", "S_prime", "Td", "Tx"]}

    data = {
        "support_size_values": support_values,
        "matched_pair_support": pair_supports,
        "support_size_axioms": {
            "normalized": True,
            "normalized_evidence": unit_supports,
            "additive": True,
            "additive_evidence": "disjoint block direct sum support size adds: 1+1=2",
            "multiplicative": True,
            "multiplicative_evidence": {
                "rule": "Kronecker indexing is injective and nonzero amplitudes multiply: |supp(S x T)|=|supp(S)||supp(T)|",
                "W3": 3, "Tx": 2, "kron_W3_Tx": 6, "product": 6,
                "equal": core.support_size(core.kron(core.tensor_W3(), core.tensor_Tx())) == 6,
            },
            "monotone": False,
            "monotonicity_evidence": {
                "T": "|000> support 1",
                "map": "A=[[1,0],[1,0]] on party 0 (rank 1)",
                "S": "(A x I x I)|000>=|000>+|100> support 2",
                "support_increase": True,
            },
            "gl_invariant": False,
            "gl_invariance_evidence": {
                "map": "H=[[1,1],[1,-1]] (det -2) on all three parties",
                "support_before": 1,
                "support_after": 8,
            },
            "verdict": "normalized, additive, multiplicative but neither GL-invariant nor restriction-monotone; not a spectral point",
        },
        "support_only_no_go_theorem": {
            "statement": (
                "SM2-4 (support-only no-go). No function phi on nonzero 3-party tensors "
                "satisfying unit normalization phi(<r>_3)=r and GL-invariance can factor through "
                "the support set supp(T). In particular no universal spectral point and no "
                "normalized GL-invariant monotone support/LP functional determined by the support "
                "incidence structure exists."
            ),
            "proof_witnesses": {
                "R_full_support": "|+> (x) |+> (x) |+> = sum_{i,j,k in {0,1}} |ijk> (all 8 entries 1), rank-one, GL-equivalent to <1>_3 via L=[[1,0],[1,1]] on each party (det L=1)",
                "T_image": "(H (x) H (x) D)<2>_3 with H=[[1,1],[1,-1]], D=diag(1,2); dets (-2,-2,2) all nonzero; profile [2,2,2]; all 8 entries nonzero",
                "same_support_set": sorted([",".join(map(str, k)) + ":" + str(T_image[1][k]) for k in sorted(T_image[1])]),
                "contradiction": "support-only phi gives phi(R_full_support)=phi(T_image); GL-invariance and normalization give 1=phi(<1>_3)=phi(R_full_support)=phi(T_image)=phi(<2>_3)=2, impossible",
            },
            "consequences": [
                "support size cannot be a spectral point (also fails GL-invariance/monotonicity explicitly)",
                "any linear-programming or combinatorial functional that is a function of the support incidence set alone (support-only LP) is ruled out as a normalized GL-invariant invariant",
            ],
        },
    }
    ok = (data["support_size_axioms"]["monotone"] is False and
          data["support_size_axioms"]["gl_invariant"] is False and
          core.support_is_full_box(T_image) and core.support_is_full_box(R))
    return {"name": "support_only_no_go_and_support_audit", "ok": ok,
            "data": json_safe(data)}


# ---------------------------------------------------------------------------
# C10: consolidated no-go ledger and open problems
# ---------------------------------------------------------------------------


def check_no_go_ledger_and_open_problems() -> dict:
    no_gos = [
        {"id": "SM2-N1", "status": "proved",
         "statement": "Rank-vector classification: any normalized additive multiplicative functional of the 3-party cut-rank vector is a single-cut gauge point; monotonicity is not needed."},
        {"id": "SM2-N2", "status": "proved (finite scan, caps declared)",
         "statement": "All six tested flattening-rank polynomial/moment candidates fail at least one spectral-point axiom (S1 uniform mean only fails S3; S2 fails S1/S3/S4; geometric mean fails S4; max fails S3/S4; min fails S3/S4)."},
        {"id": "SM2-N3", "status": "proved (finite scan, caps declared)",
         "statement": "Over all 25 canonical 4-party partitions and all 6 canonical 3-party partitions, maxrank and ncrank fail to separate T_trivial/T_pauli, T_trivial/T_alt, T_pauli/T_alt, OA_plus/OA_minus, Y3/U3, and Delta4/M2; only T_sk/S_prime is separated (maxrank 2 vs 3)."},
        {"id": "SM2-N4", "status": "refuted",
         "statement": "maxrank and ncrank fail multiplicativity on W_row (x) W_col (1*1 -> 2); dim W passes all four axioms but equals a class-K gauge rank."},
        {"id": "SM2-N5", "status": "refuted",
         "statement": "minrank fails normalization (minrank(D_r)=1) and restriction monotonicity (Td 1 -> Tx 2); rank-1 locus counts increase under restriction (W_sk has no rank-1 element, restricted W_Ssk has rank-1 elements)."},
        {"id": "SM2-N6", "status": "proved (non-monotone separator)",
         "statement": "minrank separates Y3/U3 (1 vs 2), Delta4/M2 (1 vs 2) and is non-monotone; sheaf iota is GL-invariant and non-monotone (Td 0 -> Tx 2); none is a spectral point."},
        {"id": "SM2-N7", "status": "proved (non-GL/non-monotone)",
         "statement": "Slice-algebra dimension, centre dimension and commutator span dimension are not GL-invariant/monotone (invertible filters change them: <2>_3 2->4, T_trivial 4->16); they nevertheless separate several matched pairs but never constitute spectral points."},
        {"id": "SM2-N8", "status": "proved",
         "statement": "Support-only no-go SM2-4: no normalized GL-invariant function depending only on the support set exists; exact witnesses are the rank-one full-support tensor and (H (x) H (x) D)<2>_3, both with support {0,1}^3 and normalized values 1 vs 2."},
        {"id": "SM2-N9", "status": "refuted",
         "statement": "Support size is normalized/additive/multiplicative but not GL-invariant (1 -> 8 under H^{x3}) and not restriction-monotone (1 -> 2); support size separates Y3/U3 (3 vs 6) and Delta4/M2 (4 vs 8) only non-invariantly."},
        {"id": "SM2-N10", "status": "proved (baseline)",
         "statement": "Tensor rank is a restriction-monotone normalized invariant separating Y3/U3 (rank 3 vs >=4) but is not claimed additive/multiplicative/spectral in this lane; no new universal spectral point is constructed."},
    ]
    open_ledger = [
        "OPEN-1: classify all restriction-monotone (not necessarily multiplicative) invariants of slice spaces/general tensors beyond maxrank, ncrank, dimW and tensor rank.",
        "OPEN-2: does any normalized additive multiplicative invariant beyond gauge/quantum/orbit-supremum families exist that separates a balanced matched-profile pair (T_trivial/T_pauli, OA_plus/OA_minus, Y3/U3, M_2/Delta_4)? (No such invariant is constructed here.)",
        "OPEN-3: exact asymptotic/regularized rates lim_n maxrank(W(T^{x n}))^{1/n} and lim_n ncrank(W(T^{x n}))^{1/n}; multiplicativity fails so no equality is claimed.",
        "OPEN-4: whether maxrank/ncrank can separate any other 4-party matched-profile pair outside the declared catalogue and partition cap (here all 25 canonical partitions are blind on all declared 4-party pairs).",
        "OPEN-5: a genuine sheaf cohomology/gluing obstruction across the full cut lattice beyond the single kernel-incidence dimension iota (iota is GL-invariant but non-monotone).",
        "OPEN-6: whether an LP/optimization functional that is genuinely monotone and support-plus-rank dependent (not support-only) can be a spectral point; support-only functionals are ruled out completely by SM2-4.",
        "OPEN-7: exact Q~, R~ intervals and any universal spectral point separator on T_sk/S_prime, Y3/U3, M_2/Delta_4, T_trivial/T_pauli (not computed here; requires external omega>2 or interval data).",
    ]
    data = {
        "no_go_ledger": no_gos,
        "open_ledger": open_ledger,
        "caps": CAPS,
        "committed_context_read_as_text_only": {
            "R18OPMAT": "maxrank/ncrank monotonicity, T_sk/S_prime separation, minrank/sheaf iota/dual anti-monotonicity; GF(4)-corrected OA values",
            "R18GEOM": "slice-algebra/centre/commutator/PI refutations, slicing dependence, conditional type no-go",
            "R18SPF": "class-K blindness, spectral pinning, rank-product additivity rigidity, Q~/R~ not spectral points",
            "R18MOM": "M(T)/Delta_T hierarchy, single-cut collapse, p_4 certificate, asymptotic restriction no-go",
            "R18GAUGE": "historical balanced 1-uniform rigidity (refuted R18AR-04), GAUGE/M strict hierarchy, noncommutative twist",
        },
        "honest_limitations": [
            "No new universal spectral point or new multiplicative invariant is constructed.",
            "The rank-vector classification theorem is proved for 3-party canonical cut-rank vectors; the k>=4 extension is not claimed.",
            "All scan results are finite exact facts under the declared partition/grid caps, not asymptotic theorems.",
            "Grid rank counts over {-1,0,1} are finite witnesses/counts, not global rational rank distributions; exact minrank is claimed only where a structural proof is given.",
            "Slicing conventions differ between lanes; values here are self-contained for the declared schemes ((1,2|0) and (0,1|2,3)) and sibling values are cited only as text context.",
        ],
    }
    ok = len(no_gos) >= 8 and len(open_ledger) >= 6
    return {"name": "no_go_ledger_and_open_problems", "ok": ok,
            "data": json_safe(data)}


CHECKS = [
    ("sources_and_status", check_sources_and_status),
    ("definitions_and_caps", check_definitions_and_caps),
    ("rank_vector_classification_no_go", check_rank_vector_classification_no_go),
    ("rank_candidate_axiom_audit", check_rank_candidate_axiom_audit),
    ("slicing_maxrank_ncrank_scan", check_slicing_maxrank_ncrank_scan),
    ("multiplicativity_and_dim_invariant_audit", check_multiplicativity_and_dim_invariant_audit),
    ("minrank_sheaf_and_rank_locus_audit", check_minrank_sheaf_and_rank_locus_audit),
    ("slice_algebra_and_filter_audit", check_slice_algebra_and_filter_audit),
    ("support_only_no_go_and_support_audit", check_support_only_no_go_and_support_audit),
    ("no_go_ledger_and_open_problems", check_no_go_ledger_and_open_problems),
]


def build_all() -> dict:
    results = {}
    failed = []
    for name, fn in CHECKS:
        out = fn()
        results[name] = out["data"]
        results[name]["check_ok"] = out["ok"]
        if not out["ok"]:
            failed.append(name)
    return {
        "parameters": {
            "field": "Q for all exact certificates; C for cited spectral statements",
            "exact_arithmetic": "int and fractions.Fraction only",
            "no_floating_point": True,
            "no_randomness": True,
            "no_wall_clock": True,
            "no_sibling_imports": True,
            "caps": CAPS,
        },
        "checks": results,
        "summary": {
            "check_count": len(CHECKS),
            "check_failures": len(failed),
            "failed_checks": failed,
            "check_names": [name for name, _ in CHECKS],
        },
    }
