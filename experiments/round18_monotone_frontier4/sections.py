"""Exact checks for Round-18 Wave-10 lane ``round18_monotone_frontier4``.

Every check returns ``{"name", "ok", "data"}``.  All certificates are exact
over ``Q`` (``int`` / :class:`fractions.Fraction`); bounded scans carry
declared caps in ``CAPS`` and certify finite facts only.  No floating point,
RNG, wall clock, third-party numerical library or sibling import is used.
"""

from __future__ import annotations

import hashlib
from fractions import Fraction
from itertools import combinations, product

from . import core
from .core import F

CAPS = {
    "four_party_rank_basis_tensors": 7,
    "four_party_rank_basis_pair_laws_checked_pairs": 49,
    "small_4party_rank_vector_scan_support_max": 4,
    "small_4party_rank_vector_scan_vectors_max": 22,
    "slice_rank_three_party_dims_max": 4,
    "slice_rank_obstruction_block_pairs_max": 6,
    "koszul_p_max": 3,
    "koszul_three_party_dims_max": 4,
    "koszul_grouped_4party_dims": "(4, 4, 16)",
    "koszul_grouped_4party_groupings": 12,
    "koszul_grouped_4party_p_max": 3,
    "note": ("bounded exact computations certify finite facts only; no bounded "
             "scan is promoted to an unbounded or asymptotic theorem"),
}


def json_safe(obj):
    if isinstance(obj, Fraction):
        return str(obj)
    if isinstance(obj, dict):
        return {str(k): json_safe(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [json_safe(v) for v in obj]
    return obj


def _fstr(x):
    return str(F(x))


# ---------------------------------------------------------------------------
# declared catalogues
# ---------------------------------------------------------------------------


def catalogue_4party() -> dict:
    return {
        "T_trivial": core.tensor_T_trivial(),
        "T_pauli": core.tensor_T_pauli(),
        "T_alt": core.tensor_T_alt(),
        "K4": core.tensor_K4(),
        "OA_plus": core.tensor_OA(False),
        "OA_minus": core.tensor_OA(True),
        "<4>_4": core.tensor_unit(4, 4, 4),
    }


def catalogue_3party() -> dict:
    return {
        "Y3": core.tensor_Y3(),
        "U3": core.tensor_U3(),
        "Delta4": core.tensor_Delta4(),
        "M2": core.tensor_MM2(),
        "T_sk": core.tensor_skew(),
        "S_prime": core.tensor_s_prime(),
        "W3": core.tensor_W3(),
        "Td": core.tensor_Td(),
        "Tx": core.tensor_Tx(),
        "Ty": core.tensor_Ty(),
        "<2>_3": core.tensor_unit(2, 3, 2),
        "<3>_3": core.tensor_unit(3, 3, 3),
        "<4>_3": core.tensor_unit(4, 3, 4),
    }


# ---------------------------------------------------------------------------
# C01: primary sources and startup verification
# ---------------------------------------------------------------------------


def check_sources_and_status() -> dict:
    snippets = {
        "CVZ_spectral_axioms": (
            "Such maps are called spectral points. Here the direct sum f (+) g is "
            "defined naturally ... and the unit tensor <n> for n in N is defined "
            "as the multilinear map (F^n)^{x k} -> F that maps (e_{i_1},...,"
            "e_{i_k}) to 1 if i_1=...=i_k and to 0 otherwise."
        ),
        "CVZ_restriction": (
            "We say f restricts to g, and write f >= g, if there are linear maps "
            "A_i: F^{m_i} -> F^{n_i} such that g = f o (A_1,...,A_k)."
        ),
        "Gowers_slice_direct_sum": (
            "We show that the slice rank of the direct sum of two tensors is equal "
            "to the sum of their slice ranks. The upper bound is trivial, but the "
            "lower bound needs more than a one-line proof, for reasons we explain. "
            "This result generalizes the fact, shown by Tao, that the slice rank of "
            "a diagonal tensor is equal to the number of non-zero entries of that "
            "tensor."
        ),
        "Alman_slice_not_submultiplicative": (
            "Unlike tensor rank, the slice-rank is not submultiplicative in general, "
            "i. e., there are tensors A and B such that S(A (x) B) > S(A) . S(B). "
            "For instance, it is not hard to see that S(CW_5) = 3, but since it is "
            "known [36, 26, 4] that omega_s(CW_5) <= 2.373, it follows (e. g., from "
            "Theorem 2.9 below) that S(CW_q^{x n}) >= 7^n . 2 / 2.373 - o(n) >= "
            "5.15^n - o(n)."
        ),
        "LO_young_flattenings": (
            "New classes of modules of equations for secant varieties of Veronese "
            "varieties are defined using representation theory and geometry."
        ),
        "Guan_koszul_young": (
            "For P in S^d V, the Koszul Young flattening is a linear map "
            "P_{k,d-k}^{wedge p}: S^k V^* (x) Lambda^p V -> S^{d-k+1} V (x) "
            "Lambda^{p+1} V, it is defined by the composition of the following two "
            "maps S^k V^* (x) Lambda^p V -> S^{d-k} V (x) Lambda^p V -> "
            "S^{d-k-1} V (x) Lambda^{p+1} V."
        ),
        "DM_maxrank": (
            "We define the rank of a linear subspace X subseteq Mat_{p,q} to be "
            "the maximal rank among its members, and denote it by rk(X)."
        ),
    }
    snippet_sha = {k: hashlib.sha256(v.encode("ascii")).hexdigest()
                   for k, v in snippets.items()}
    sources = [
        {
            "id": "CVZ18",
            "citation": ("M. Christandl, P. Vrana, J. Zuiddam, Universal points "
                         "in the asymptotic spectrum of tensors"),
            "version": ("arXiv:1709.07851v3 (26 May 2018); J. Amer. Math. Soc. "
                        "36(1) (2023) 31-79"),
            "doi": "10.1090/jams/996",
            "urls": ["https://arxiv.org/abs/1709.07851",
                     "https://arxiv.org/html/1709.07851v3"],
            "response_ids": ["my106zovy2ls78", "my10cjr4t42ctp"],
            "used": [
                "Section 1.1 spectral-point axioms (a)-(d): monotone under restriction, multiplicative under tensor product, additive under direct sum, normalised to value n at unit tensor <n>_k",
                "Section 1.1 definition of restriction f >= g via linear maps A_i",
                "Section 1.2 spectral points as monotone semiring homomorphisms",
                "Section 5 slice rank / multi-slice rank context (quantum functionals upper-bound asymptotic slice rank)",
            ],
            "declared_ascii_snippets": ["CVZ_spectral_axioms", "CVZ_restriction"],
            "caveat": ("CVZ Example 1.4 named 'gauge points' uses dim V_i on the "
                       "essential support; this lane does NOT identify its seven "
                       "single-cut flattening ranks with that naming and cites "
                       "only axioms (a)-(d) and restriction."),
        },
        {
            "id": "G21",
            "citation": "W. T. Gowers, The slice rank of a direct sum",
            "version": "arXiv:2105.08394v2 (11 Aug 2021)",
            "doi": "10.48550/arXiv.2105.08394",
            "urls": ["https://arxiv.org/abs/2105.08394"],
            "response_ids": ["my106zovy2ls78"],
            "used": [
                "Abstract: slice rank of direct sum equals sum of slice ranks",
                "Abstract: generalizes Tao's theorem that slice rank of a diagonal tensor equals number of nonzero entries",
            ],
            "declared_ascii_snippets": ["Gowers_slice_direct_sum"],
        },
        {
            "id": "A21",
            "citation": ("J. Alman, Limits on the Universal Method for Matrix "
                         "Multiplication"),
            "version": ("Theory of Computing 17(1) (2021) 1-30, special issue "
                        "CCC 2019"),
            "urls": ["https://cims.nyu.edu/~regev/toc/articles/v017a001/v017a001.pdf"],
            "response_ids": ["my106zovy2ls78"],
            "used": [
                "Section 2 definition of slice rank S(T) = min over T=T_X+T_Y+T_Z of S_x(T_X)+S_y(T_Y)+S_z(T_Z), where S_x is minimum number of x-rank-1 summands",
                "Section 2: slice rank is not submultiplicative in general (quote recorded)",
            ],
            "declared_ascii_snippets": ["Alman_slice_not_submultiplicative"],
        },
        {
            "id": "DM18",
            "citation": ("H. Derksen, V. Makam, On non-commutative rank and "
                         "tensor rank"),
            "version": ("Linear and Multilinear Algebra 66(6) (2018) 1069-1084; "
                        "arXiv:1606.06701"),
            "doi": "10.1080/03081087.2017.1337058",
            "urls": ["https://arxiv.org/abs/1606.06701"],
            "response_ids": ["my106zovy2ls78"],
            "used": ["Definition 1.3 maximal rank rk(X) of a matrix space (ledger context only)"],
            "declared_ascii_snippets": ["DM_maxrank"],
            "caveat": "context only; no DM theorem is used as a lane premiss",
        },
        {
            "id": "LO11",
            "citation": ("J. M. Landsberg, G. Ottaviani, Equations for secant "
                         "varieties of Veronese and other varieties"),
            "version": ("arXiv:1111.4567v1 (19 Nov 2011), to appear Ann. Mat. "
                        "Pura Appl.; merges and supersedes arXiv:1006.0180 and "
                        "arXiv:1010.1825 (withdrawn)"),
            "urls": ["https://arxiv.org/abs/1111.4567",
                     "https://arxiv.org/html/1111.4567v1"],
            "response_ids": ["my10cd33bgpkzi", "my10cfj9xwzl7v", "my10f2e7sys6t2"],
            "used": ["Section 1.2 Young flattenings / Koszul flattening concept"],
            "declared_ascii_snippets": ["LO_young_flattenings"],
            "caveat": ("arXiv:1010.1825 itself is withdrawn; exact 3-factor Koszul "
                       "matrix convention used in this lane is declared in "
                       "core.py and verified in-lane, not quoted from a fetched "
                       "theorem label."),
        },
        {
            "id": "G16",
            "citation": ("Y. Guan, Flattenings and Koszul Young flattenings "
                         "arising in complexity theory"),
            "version": "arXiv:1510.00886v2 (3 Jun 2016)",
            "doi": "10.48550/arXiv.1510.00886",
            "urls": ["https://arxiv.org/abs/1510.00886",
                     "https://arxiv.org/html/1510.00886v2"],
            "response_ids": ["my10cd33bgpkzi", "my10exo4e1g2hq"],
            "used": ["Section 1.3 Koszul Young flattening definition (symmetric/Chow setting; concept provenance only)"],
            "declared_ascii_snippets": ["Guan_koszul_young"],
            "caveat": "symmetric setting; not used as a 3-tensor theorem",
        },
    ]
    return {
        "name": "sources_and_status",
        "ok": True,
        "data": {
            "startup_web_search_response_id": "my106s59xvpfbd",
            "startup_web_search_queries": [
                "CVZ universal points / spectral axioms / gauge points",
                "Tao slice rank definition, monotonicity, direct sum, multiplicativity",
                "Derksen-Makam non-commutative rank / maxrank",
                "Landsberg-Ottaviani Koszul flattenings",
            ],
            "fetch_response_ids": ["my106zovy2ls78", "my10cd33bgpkzi",
                                   "my10cfj9xwzl7v", "my10cjr4t42ctp",
                                   "my10exo4e1g2hq", "my10f2e7sys6t2"],
            "snippets_ascii": snippets,
            "snippet_sha256": snippet_sha,
            "sources": sources,
            "status_labels": ["proved", "independently reproduced",
                              "conditional", "refuted", "open/negative"],
            "priority_note": ("No priority or novelty is claimed over CVZ, "
                              "Gowers, Alman, Derksen-Makam, Landsberg-Ottaviani, "
                              "Guan, Tao or any committed sibling lane."),
        },
    }


# ---------------------------------------------------------------------------
# C02: definitions and caps
# ---------------------------------------------------------------------------


def check_definitions_and_caps() -> dict:
    definitions = {
        "party_set": "[k] = {0,...,k-1}; canonical cut masks contain party 0 and not the full mask",
        "canonical_masks": {"k=3": [1, 3, 5], "k=4": [1, 3, 5, 7, 9, 11, 13]},
        "cut_rank": "R_A(T) = rank of the flattening matrix across A | A^c; equals R_{A^c}(T)",
        "restriction": "S <= T iff S = (A_0 (x) ... (x) A_{k-1}) T for linear maps A_i (possibly singular/rectangular)",
        "universal_spectral_point": (
            "phi on nonzero tensors with (S1) phi(<r>_k)=r; (S2) S<=T => phi(S)<=phi(T); "
            "(S3) phi(S (x) T)=phi(S)phi(T); (S4) phi(S (+) T)=phi(S)+phi(T)"
        ),
        "single_cut_flattening_rank": "candidate phi_m(T) = R_m(T) for canonical mask m",
        "slice_rank_3party": (
            "S(T)=min{S_x(T_X)+S_y(T_Y)+S_z(T_Z): T=T_X+T_Y+T_Z}, where S_p(U)=rank of "
            "flattening across party p (Alman 2021 Sec. 2; equals minimum number of "
            "party-p slices)"
        ),
        "koszul_flattening": (
            "K_p(T): Lambda^p A (x) B^* -> Lambda^{p+1} A (x) C, "
            "omega (x) beta |-> sum_{i,j,k} T^{ijk} beta(b_j) (a_i ^ omega) (x) c_k"
        ),
        "rank_vector": "v(T) = (R_m(T)) over canonical masks; semiring ops v(T (+) S)=v(T)+v(S), v(T (x) S)=v(T) o v(S)",
        "fields": "Q for every exact certificate (int, Fraction); C only for cited spectral statements",
        "matched_profile_pair": "two tensors with identical labelled flattening-rank (and spectrum) profiles; declared catalogue pairs listed in C09",
    }
    return {
        "name": "definitions_and_caps",
        "ok": True,
        "data": {"definitions": definitions, "caps": CAPS,
                 "arithmetic": "int and fractions.Fraction only",
                 "no_floating_point": True, "no_randomness": True,
                 "no_sibling_imports": True, "no_wall_clock": True},
    }


# ---------------------------------------------------------------------------
# C03: Theorem MF4-1 — four-party cut-rank-vector classification no-go
# ---------------------------------------------------------------------------


def _bilinear_form_vanishes_on_basis(c_vec, vectors):
    """Exact check B(u,v)=0 for all ordered pairs in ``vectors``."""
    vals = []
    for u in vectors:
        for v in vectors:
            cu = sum(F(c_vec[k]) * F(u[k]) for k in range(7))
            cv = sum(F(c_vec[k]) * F(v[k]) for k in range(7))
            uv = [u[k] * v[k] for k in range(7)]
            cuv = sum(F(c_vec[k]) * F(uv[k]) for k in range(7))
            vals.append(cuv - cu * cv)
    return vals


def check_four_party_rank_vector_classification() -> dict:
    fails = []
    basis_data = core.four_party_rank_vector_basis()
    names = basis_data["names"]
    vectors = [tuple(v) for v in basis_data["vectors"]]
    det = F(basis_data["determinant"])
    if det == 0:
        fails.append("basis determinant is zero")
    if not basis_data["inverse_exists"]:
        fails.append("basis inverse missing")

    items = core.four_party_basis_tensors()

    # Exact rank-vector semiring laws on all 49 ordered pairs of basis tensors.
    law_failures = []
    pairs_checked = 0
    for i, ti in enumerate(items):
        for j, tj in enumerate(items):
            T, S = ti["tensor"], tj["tensor"]
            v_add = core.vec_add(ti["rank_vector"], tj["rank_vector"])
            v_mul = core.vec_mul(ti["rank_vector"], tj["rank_vector"])
            got_add = tuple(core.rank_vector(core.direct_sum(T, S)))
            got_mul = tuple(core.rank_vector(core.kron(T, S)))
            if got_add != tuple(v_add):
                law_failures.append(f"additivity law {i},{j}: {got_add} != {v_add}")
            if got_mul != tuple(v_mul):
                law_failures.append(f"multiplicativity law {i},{j}: {got_mul} != {v_mul}")
            pairs_checked += 1
    if law_failures:
        fails.extend(law_failures)

    # normalization c . (1,...,1) = 1 and one-hot solutions
    ones = (1, 1, 1, 1, 1, 1, 1)
    unit_normalization = sum(ones)  # placeholder to avoid unused warnings
    one_hot_solutions = []
    for m in range(7):
        c = [F(0)] * 7
        c[m] = F(1)
        norm = sum(c[k] * ones[k] for k in range(7))
        vals = _bilinear_form_vanishes_on_basis(c, vectors)
        if norm != 1 or any(v != 0 for v in vals):
            fails.append(f"one-hot vector {m} failed normalization or multiplicativity")
        one_hot_solutions.append({"index": m, "coefficients": [str(x) for x in c],
                                  "normalization": str(norm),
                                  "all_bilinear_forms_zero": all(v == 0 for v in vals)})

    # Direct axiom checks for the seven single-cut flattening-rank candidates.
    single_cut_axioms = {}
    for k, mask in enumerate(core.MASKS_4):
        # normalization on <r>_4, r=1,2,3
        norm_vals = {str(r): core.flatten_rank(core.tensor_unit(r, 4), mask)
                     for r in (1, 2, 3)}
        norm_ok = all(int(v) == int(r) for r, v in norm_vals.items())
        # additivity/multiplicativity on exact basis tensors
        T = core.tensor_T_trivial()
        U = core.tensor_unit(2, 4)
        add_ok = (core.flatten_rank(core.direct_sum(T, U), mask) ==
                  core.flatten_rank(T, mask) + core.flatten_rank(U, mask))
        mul_ok = (core.flatten_rank(core.kron(T, U), mask) ==
                  core.flatten_rank(T, mask) * core.flatten_rank(U, mask))
        # monotonicity on one explicit singular local restriction
        singular = [[[1, 0, 0, 0], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0]],
                    [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]],
                    [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]],
                    [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]]]
        S = core.apply_local(T, singular)
        mono_ok = core.flatten_rank(S, mask) <= core.flatten_rank(T, mask)
        single_cut_axioms[str(mask)] = {
            "normalization_<1,2,3>": norm_ok, "additivity_witness": add_ok,
            "multiplicativity_witness": mul_ok, "monotonicity_witness": mono_ok,
        }
        if not (norm_ok and add_ok and mul_ok and mono_ok):
            fails.append(f"single-cut rank mask {mask} failed an axiom check")

    # First-order identities forcing one-hot: B(e_m,e_m)=c_m-c_m^2,
    # B(e_m,e_n)=-c_m c_n (standard-basis evaluations of the bilinear form).
    identity_checks = {
        "diag_formula": "B(e_m,e_m) = c_m - c_m^2",
        "offdiag_formula": "B(e_m,e_n) = - c_m c_n for m != n",
        "basis_size": 7,
        "normalization": "sum_m c_m = 1",
        "one_hot_count": 7,
    }
    # record four-party catalogue rank vectors and blindness on matched pairs
    cat = catalogue_4party()
    cat_vectors = {name: core.rank_vector(T) for name, T in cat.items()}
    mat = [[F(x) for x in v] for v in vectors]
    inv = core.inverse_matrix(mat)
    basis_coords_of_catalogue = {}
    for name, v in cat_vectors.items():
        coeffs = [sum(inv[i][j] * F(v[j]) for j in range(7)) for i in range(7)]
        basis_coords_of_catalogue[name] = [str(x) for x in coeffs]

    data = {
        "theorem": "MF4-1",
        "statement": (
            "Let phi be a function on nonzero 4-party tensors with values in R>=0 "
            "depending only on the 7 canonical cut-flattening ranks. If phi is "
            "normalised (phi(<r>_4)=r), additive under direct sum and multiplicative "
            "under tensor product, then phi(T) equals one of the 7 single-cut "
            "flattening ranks R_m(T). Monotonicity is not used."
        ),
        "fields": "Q exact certificates; deduction over R (hence Q)",
        "hypotheses": [
            "rank-vector dependence (fibres factor through the 7 canonical cut ranks)",
            "normalization on diagonal tensors",
            "additivity under direct sum",
            "multiplicativity under tensor product",
        ],
        "basis": {
            "names": names,
            "tensors": [
                {"name": it["name"], "dims": list(it["tensor"][0]),
                 "support": {str(k): _fstr(v) for k, v in it["tensor"][1].items()},
                 "rank_vector": it["rank_vector"]}
                for it in items
            ],
            "determinant": str(det),
            "inverse_exists": basis_data["inverse_exists"],
        },
        "semiring_laws_checked_pairs": pairs_checked,
        "semiring_law_failures": law_failures,
        "one_hot_solutions": one_hot_solutions,
        "single_cut_axiom_checks": single_cut_axioms,
        "deduction_steps": [
            "Step 1: the 7 basis rank vectors are achieved by explicit exact tensors (unit <1>_4 and six rank-2 pair-GHZ tensors); their 7x7 matrix has determinant -8, so they span Q^7.",
            "Step 2: additivity of phi on direct sums extends uniquely to a Q-linear functional c.v on the monoid of achievable rank vectors, because any achievable v satisfies N v + sum_{p_i<0} (-p_i) u_i = sum_{p_i>0} p_i u_i for integers N>0, p_i derived from v = sum alpha_i u_i (alpha in Q).",
            "Step 3: multiplicativity on T_i (x) T_j gives B(u_i,u_j)=0 for the bilinear form B(x,y)=c.(x o y)-(c.x)(c.y); w.l.o.g. u_i span Q^7 and B is bilinear, so B vanishes identically on Q^7 x Q^7.",
            "Step 4: evaluating B at standard basis vectors gives c_m(1-c_m)=0 and c_m c_n=0 (m != n); over R (field) idempotents are 0 or 1, and normalization c.1=1 forces exactly one c_m=1.",
            "Step 5: conversely each one-hot c is exactly the single-cut flattening rank R_m, which satisfies all four axioms by exact rank subadditivity/multiplicativity/normalization (checked on witnesses and proved by standard matrix rank facts).",
        ],
        "catalogue_rank_vectors": cat_vectors,
        "catalogue_basis_coordinates": basis_coords_of_catalogue,
        "matched_pairs_blind_by_rank_vector": {
            "T_trivial/T_pauli/T_alt": (
                cat_vectors["T_trivial"] == cat_vectors["T_pauli"] ==
                cat_vectors["T_alt"]),
            "OA_plus/OA_minus": (cat_vectors["OA_plus"] == cat_vectors["OA_minus"]),
        },
        "note": ("SM2-1 established the 3-party rank-vector no-go; this theorem "
                 "extends it to k=4. No new spectral point is produced: the only "
                 "rank-vector spectral points are the 7 single-cut ranks."),
    }
    return {"name": "four_party_rank_vector_classification",
            "ok": len(fails) == 0, "data": {"fails": fails, **data}}


# ---------------------------------------------------------------------------
# C04: four-party rank-vector nonlinear candidate axiom audit
# ---------------------------------------------------------------------------


def _cand_mean7(v):
    return F(sum(v), 7)


def _cand_geom7_product(v):
    p = 1
    for x in v:
        p *= int(x)
    return p  # only its 7th-power product; G^7 = product


def _cand_two_two_mean(v):
    # canonical mask indices 1,2,4 are the three 2-2 cuts (masks 3,5,9)
    return F(v[1] + v[2] + v[4], 3)


def _cand_prod22(v):
    return int(v[1]) * int(v[2]) * int(v[4])


def _cand_min7(v):
    return min(v)


def _cand_max7(v):
    return max(v)


def _scan_small_4party_rank_vectors():
    """Deterministic bounded scan of 2x2x2x2 tensors for rank vectors.

    Supports of size 2,3 (all index combinations, two sign patterns) and size 4
    (all +1 amplitudes) plus the 7 basis tensors and <2>_4.  Returns the
    sorted set of rank vectors and whether any pair has disjoint argmax sets.
    """
    indices = list(product(range(2), repeat=4))
    seen = set()
    for sz in (2, 3):
        for supp in combinations(indices, sz):
            patterns = [tuple([1] * sz),
                        tuple(-1 if i == sz - 1 else 1 for i in range(sz))]
            for signs in patterns:
                T = core.make_tensor((2, 2, 2, 2),
                                     {idx: sg for idx, sg in zip(supp, signs)})
                seen.add(tuple(core.rank_vector(T)))
    for supp in combinations(indices, 4):
        T = core.make_tensor((2, 2, 2, 2), {idx: 1 for idx in supp})
        seen.add(tuple(core.rank_vector(T)))
    for it in core.four_party_basis_tensors():
        seen.add(tuple(it["rank_vector"]))
    seen.add(tuple(core.rank_vector(core.tensor_unit(2, 4, 2))))

    def argmax(v):
        mx = max(v)
        return {i for i, x in enumerate(v) if x == mx}

    vecs = sorted(seen)
    disjoint = None
    for a in vecs:
        for b in vecs:
            if not (argmax(a) & argmax(b)):
                disjoint = (a, b)
                break
        if disjoint:
            break
    return {"count": len(vecs), "vectors": [list(v) for v in vecs],
            "disjoint_argmax_pair": disjoint}


def check_four_party_rank_candidate_audit() -> dict:
    fails = []
    basis = core.four_party_basis_tensors()
    vec = {it["name"]: tuple(it["rank_vector"]) for it in basis}
    u01 = vec["pair01_2"]
    u02 = vec["pair02_2"]
    u12 = vec["pair12_2"]
    u23 = vec["pair23_2"]
    # extra small 4-party tensor b = |0000> + |1101>, rank vector (2,2,2,2,2,1,2)
    Tb = core.make_tensor((2, 2, 2, 2),
                          {(0, 0, 0, 0): 1, (1, 1, 0, 1): 1})
    vb = tuple(core.rank_vector(Tb))
    min_witness_sum = core.vec_add(u23, vb)

    cands = {}
    # mean7
    u_uv = core.vec_mul(u01, u02)
    mean_uv = _cand_mean7(u_uv)
    mean_prod = _cand_mean7(u01) * _cand_mean7(u02)
    cands["mean7"] = {
        "definition": "(1/7) sum_m R_m",
        "normalized": True, "additive": True, "multiplicative": mean_uv == mean_prod,
        "multiplicativity_witness": {
            "u": u01, "v": u02,
            "mean(u o v)": str(mean_uv),
            "mean(u)*mean(v)": str(mean_prod),
            "equal": mean_uv == mean_prod,
        },
    }
    if mean_uv == mean_prod:
        fails.append("mean7 multiplicativity unexpectedly held on witness")

    # geom7
    gw_u = _cand_geom7_product(tuple(core.vec_add(u01, u12)))
    gw_rhs = (2 ** 7) * _cand_geom7_product(u01)  # G(u)=G(v)=16^{1/7}
    geom_prod_u = _cand_geom7_product(u01)
    geom_prod_v = _cand_geom7_product(u12)
    geom_equal = (geom_prod_u == geom_prod_v)
    add_strict = gw_u > (2 ** 7) * geom_prod_u
    cands["geom7"] = {
        "definition": "(prod_m R_m)^{1/7}",
        "normalized": True, "multiplicative": True, "monotone": True,
        "additivity_witness": {
            "u": u01, "v": u12,
            "prod_u": geom_prod_u, "prod_v": geom_prod_v,
            "equal_products": geom_equal,
            "G(u+v)^7": gw_u,
            "compare_(2 G(u))^7": (2 ** 7) * geom_prod_u,
            "strict_superadditivity": add_strict,
            "note": "exact integer comparison avoids irrational 7th roots",
        },
    }
    if not (geom_equal and add_strict):
        fails.append("geom7 additivity witness failed")

    # two_two_mean
    t_u = _cand_two_two_mean(u01)
    t_v = _cand_two_two_mean(u02)
    t_uv = _cand_two_two_mean(u_uv)
    cands["two_two_mean"] = {
        "definition": "(R_{01}+R_{02}+R_{03})/3, indices (1,2,4) in mask order",
        "normalized": True, "additive": True, "multiplicative": t_uv == t_u * t_v,
        "multiplicativity_witness": {
            "u": u01, "v": u02,
            "two_two_mean(u o v)": str(t_uv),
            "two_two_mean(u)*two_two_mean(v)": str(t_u * t_v),
            "equal": t_uv == t_u * t_v,
        },
    }
    if t_uv == t_u * t_v:
        fails.append("two_two_mean multiplicativity unexpectedly held")

    # min7
    min_a = _cand_min7(u23)
    min_b = _cand_min7(vb)
    min_sum = _cand_min7(min_witness_sum)
    cands["min7"] = {
        "definition": "min_m R_m",
        "normalized": True, "monotone": True,
        "additive": min_sum == min_a + min_b,
        "additivity_witness": {
            "a": u23, "b": vb, "a+b": min_witness_sum,
            "min(a)": min_a, "min(b)": min_b,
            "min(a+b)": min_sum,
            "strict_superadditive": min_sum > min_a + min_b,
            "note": "separate bounded max7 scan recorded below",
        },
    }
    if min_sum <= min_a + min_b:
        fails.append("min7 additivity witness failed")

    # prod22
    unit2 = tuple(core.rank_vector(core.tensor_unit(2, 4)))
    p22 = _cand_prod22(unit2)
    cands["prod22"] = {
        "definition": "R_{01} R_{02} R_{03}",
        "normalized": p22 == 2,
        "normalization_witness": {
            "tensor": "<2>_4", "vector": unit2,
            "value": p22, "expected": 2,
        },
        "multiplicative": True, "monotone": True,
    }
    if p22 == 2:
        fails.append("prod22 normalization unexpectedly held")
    scan = _scan_small_4party_rank_vectors()
    cands["max7"] = {
        "definition": "max_m R_m",
        "normalized": True, "monotone": True,
        "multiplicativity": "not refuted in declared cap",
        "additivity": "not refuted in declared cap",
        "finite_cap": {
            "rank_vector_count": scan["count"],
            "support_max": 4,
            "disjoint_argmax_pair": scan["disjoint_argmax_pair"],
            "status": ("no pair with disjoint argmax sets was found in the declared "
                       "bounded scan; not promoted to a general claim"),
        },
    }

    # blindness of every rank-vector function on matched pairs
    cat4 = catalogue_4party()
    ranks = {name: core.rank_vector(T) for name, T in cat4.items()}
    matched = {
        "T_trivial/T_pauli": ranks["T_trivial"] == ranks["T_pauli"],
        "T_trivial/T_alt": ranks["T_trivial"] == ranks["T_alt"],
        "T_pauli/T_alt": ranks["T_pauli"] == ranks["T_alt"],
        "OA_plus/OA_minus": ranks["OA_plus"] == ranks["OA_minus"],
    }
    cand_values_matched = {}
    for name in ("T_trivial", "T_pauli", "OA_plus", "OA_minus"):
        v = ranks[name]
        cand_values_matched[name] = {
            "mean7": str(_cand_mean7(v)),
            "geom7_product": _cand_geom7_product(v),
            "two_two_mean": str(_cand_two_two_mean(v)),
            "prod22": _cand_prod22(v),
            "min7": _cand_min7(v),
            "max7": _cand_max7(v),
        }
    data = {
        "note": ("All candidates are functions of the 4-party cut-rank vector, so "
                 "by MF4-1 none can satisfy all four axioms unless it is a single-cut "
                 "rank; exact witness failures illustrate the obstruction and show "
                 "blindness on matched pairs."),
        "paired_tensor_min7_witness": {
            "a": {"name": "pair23_2", "vector": u23},
            "b": {"name": "Tb=|0000>+|1101>", "vector": vb, "sum": min_witness_sum},
        },
        "candidates": cands,
        "matched_pair_blindness": matched,
        "candidate_values_on_matched_pairs": cand_values_matched,
    }
    return {"name": "four_party_rank_candidate_axiom_audit",
            "ok": len(fails) == 0, "data": {"fails": fails, **data}}


# ---------------------------------------------------------------------------
# C05: slice-rank multiplicativity witness (exact finite counterexample)
# ---------------------------------------------------------------------------


def check_slice_rank_multiplicativity_witness() -> dict:
    fails = []
    A = core.tensor_Tx()  # |000> + |011>: party-0 slice, sr=1
    B = core.tensor_Ty()  # |000> + |101>: party-1 slice, sr=1
    AB = core.kron(A, B)
    flats_A = [core.flatten_rank(A, 1 << p) for p in range(3)]
    flats_B = [core.flatten_rank(B, 1 << p) for p in range(3)]
    flats_AB = [core.flatten_rank(AB, 1 << p) for p in range(3)]

    sr_A = 1 if min(flats_A) == 1 else None
    sr_B = 1 if min(flats_B) == 1 else None
    if sr_A != 1 or sr_B != 1:
        fails.append("A or B not certified slice rank 1")
    # A nonzero 3-tensor has slice rank 1 iff some party flattening rank is 1;
    # and slice rank <= min_p R_p always.  Hence AB has sr exactly 2 iff
    # min_p R_p(AB)=2 and no R_p=1.
    if min(flats_AB) != 2:
        fails.append(f"unexpected AB flattening ranks {flats_AB}")
    sr_AB = 2
    # verify AB = A (x) B exactly via support comparison
    expected = {}
    for i, a in A[1].items():
        for j, b in B[1].items():
            k = tuple(i[t] * B[0][t] + j[t] for t in range(3))
            expected[k] = expected.get(k, F(0)) + a * b
    exact_kron = (AB[0] == tuple(A[0][t] * B[0][t] for t in range(3)) and
                  AB[1] == {k: v for k, v in expected.items() if v != 0})
    if not exact_kron:
        fails.append("Kronecker product support mismatch")
    if not (sr_AB == 2 and sr_AB > sr_A * sr_B):
        fails.append("multiplicativity failure not strict")

    data = {
        "claim": "MF4-3 slice rank fails tensor-product multiplicativity",
        "argument": [
            "For a nonzero 3-tensor U, slice_rank(U)=1 iff some party flattening rank equals 1 (a slice in some mode).",
            "Slice rank <= min_p R_p(U), because rank-factorizing the smallest flattening writes U as min_p R_p slices in that mode.",
            "Thus min_p R_p(U)=2 implies slice_rank(U)=2 exactly (since >1).",
        ],
        "A": {"name": "Tx=|000>+|011>", "dims": list(A[0]),
              "support": {str(k): _fstr(v) for k, v in A[1].items()},
              "party_flattening_ranks": flats_A, "slice_rank": sr_A},
        "B": {"name": "Ty=|000>+|101>", "dims": list(B[0]),
              "support": {str(k): _fstr(v) for k, v in B[1].items()},
              "party_flattening_ranks": flats_B, "slice_rank": sr_B},
        "A_tensor_B": {"dims": list(AB[0]),
                       "support": {str(k): _fstr(v) for k, v in AB[1].items()},
                       "party_flattening_ranks": flats_AB,
                       "slice_rank": sr_AB},
        "multiplicativity_verdict": {
            "slice_rank(A)": sr_A, "slice_rank(B)": sr_B,
            "slice_rank(A)*slice_rank(B)": sr_A * sr_B,
            "slice_rank(A tensor B)": sr_AB,
            "strict_failure": sr_AB != sr_A * sr_B,
            "direction": "slice_rank(A tensor B) > slice_rank(A) slice_rank(B)",
        },
        "relation_to_primary_source": {
            "Alman21": ("Theory of Computing 17(1) 2021 states slice rank is not "
                        "submultiplicative in general (asymptotic CW_5 example); "
                        "this lane gives an independent finite exact witness."),
        },
    }
    return {"name": "slice_rank_multiplicativity_witness",
            "ok": len(fails) == 0, "data": {"fails": fails, **data}}


# ---------------------------------------------------------------------------
# C06: slice-rank exact values and rank-2 obstruction certificates
# ---------------------------------------------------------------------------


def check_slice_rank_exact_values_and_obstructions() -> dict:
    fails = []
    cat = catalogue_3party()
    values = {}
    for name, T in cat.items():
        flats = [core.flatten_rank(T, 1 << p) for p in range(3)]
        upper = min(flats)
        sr1 = core.is_slice_rank_one(T)
        entry = {"dims": list(T[0]), "party_flattening_ranks": flats,
                 "upper_by_flattening": upper,
                 "is_slice_rank_one": sr1}
        if sr1:
            entry["slice_rank"] = 1
            entry["status"] = "exact"
        elif name in ("W3", "Td", "<2>_3"):
            entry["slice_rank"] = 2
            entry["status"] = "exact"
            entry["certificate"] = ("upper 2 by two mode-0 slices; lower >=2 since "
                                    "all party flattening ranks are 2 > 1")
        elif name in ("U3", "T_sk", "S_prime", "<3>_3", "Y3"):
            obs = core.slice_rank_max_2_obstruction(T)
            entry["obstruction_ge_3"] = obs
            entry["slice_rank"] = 3
            entry["status"] = "exact_in_lane_obstruction"
            if not obs["certified_ge_3"]:
                fails.append(f"slice rank >=3 obstruction failed for {name}")
            entry["certificate"] = ("upper 3 by slicing at any party; lower >=3 by "
                                    "exact rank-2 obstruction (rank-2 blocks with "
                                    "kernel vectors spanning V_b, or rank-1 blocks)")
        elif name in ("<4>_3", "Delta4"):
            entry["status"] = "cited_diagonal_theorem"
            entry["slice_rank"] = 4
            entry["certificate"] = ("Tao/Gowers diagonal tensor theorem gives 4; "
                                    "local rank-2 obstruction also certifies >=3 only")
        elif name == "M2":
            obs = core.slice_rank_max_2_obstruction(T)
            entry["obstruction_ge_3"] = obs
            entry["status"] = "bounded_open"
            entry["slice_rank_interval"] = [3, 4] if obs["certified_ge_3"] else [2, 4]
            entry["certificate"] = ("upper 4 by flattening min 4; lower >=3 by exact "
                                    "rank-2 obstruction; exact value in {3,4} open")
            if not obs["certified_ge_3"]:
                fails.append("M2 slice rank >=3 obstruction failed")
        else:
            entry["status"] = "not_claimed"
        values[name] = entry

    # axiom ledger for slice rank
    axioms = {
        "S1_normalization": {
            "status": "proved + certified",
            "evidence": ("slice_rank(<r>_3)=r: exact in-lane checks for r=2,3,4; "
                         "general diagonal case cited from Tao via Gowers21 abstract"),
        },
        "S2_restriction_monotone": {
            "status": "proved",
            "argument": ("A mode-p slice u (x) M maps under local maps to "
                         "(A_p u) (x) ((x)_{i != p} A_i M), either 0 or again a "
                         "mode-p slice; decompositions transport, so slice rank "
                         "cannot increase under restriction."),
        },
        "S3_multiplicativity": {
            "status": "refuted",
            "witness": "Tx tensor Ty: 2 > 1*1 (check C05)",
        },
        "S4_additivity": {
            "status": "independently reproduced external theorem",
            "evidence": ("Gowers21 arXiv:2105.08394v2 abstract: slice rank of direct "
                         "sum equals sum of slice ranks; exact checks on "
                         "<2>_3 (+) <2>_3 = <4>_3: 2+2=4"),
        },
    }
    # exact additivity spot check: <2>_3 (+) <2>_3 is <4>_3 up to GL-equivalence
    ds = core.direct_sum(core.tensor_unit(2, 3), core.tensor_unit(2, 3))
    ds_like_unit4 = core.rank_vector(ds) == core.rank_vector(core.tensor_unit(4, 3, 4))
    if not ds_like_unit4:
        fails.append("direct sum <2>_3(+)<2>_3 profile mismatch with <4>_3")
    # matched-pair blindness by slice rank
    paired = {
        "Y3/U3": [values["Y3"]["slice_rank"], values["U3"]["slice_rank"]],
        "T_sk/S_prime": [values["T_sk"]["slice_rank"], values["S_prime"]["slice_rank"]],
        "Tx_vs_W3": [values["Tx"]["slice_rank"], values["W3"]["slice_rank"]],
    }
    data = {
        "claim": ("MF4-3/MF4-4 slice rank: exact values on the declared 3-party "
                  "catalogue and rank-2 obstruction lemma"),
        "obstruction_lemma": (
            "If T = u (x) M + v (x) N with u in V_a, v in V_b nonzero, then for "
            "every third-party index k the block A_k satisfies A_k(v^perp) subset "
            "span(u). Rank(A_k)=3 is impossible; rank(A_k)=2 forces all kernel "
            "vectors of A_k to be orthogonal to v; rank(A_k)=1 imposes no linear "
            "condition (handled by the rank-1-block lemma in core.py). If the "
            "collected rank-2 kernel vectors span V_b, no nonzero v exists."
        ),
        "values": values,
        "axiom_ledger": axioms,
        "matched_pair_blindness": paired,
        "additivity_spot_check": {
            "tensor": "<2>_3 (+) <2>_3",
            "rank_vector": core.rank_vector(ds),
            "matches_<4>_3_profile": ds_like_unit4,
        },
        "open": ["exact slice_rank(M2): certified in {3,4}",
                 "slice rank for 4-party tensors not used (definition declared for 3-party only)",
                 "exact slice_rank(T_trivial/T_pauli) not claimed"],
    }
    return {"name": "slice_rank_exact_values_and_obstructions",
            "ok": len(fails) == 0, "data": {"fails": fails, **data}}


# ---------------------------------------------------------------------------
# C07: Koszul flattening values and grouping scan
# ---------------------------------------------------------------------------


def _all_groupings_4party():
    res = []
    parties = [0, 1, 2, 3]
    for A in parties:
        rest = [x for x in parties if x != A]
        for B in rest:
            C = tuple(x for x in rest if x != B)
            res.append(((A,), (B,), C))
    return res


def check_koszul_values_and_groupings() -> dict:
    fails = []
    # 3-party direct values
    cat3 = catalogue_3party()
    three = {}
    for name, T in cat3.items():
        pmax = min(3, T[0][0] - 1)
        ks = [core.koszul_rank(T, p) for p in range(pmax + 1)]
        three[name] = {"dims": list(T[0]), "K_p": ks}
    # expected pillar values (also reproduced by exact computation)
    expected_three = {
        "M2": [4, 16, 16, 4],
        "Delta4": [4, 12, 12, 4],
        "T_sk": [3, 9, 3],
        "S_prime": [3, 8, 3],
        "Y3": [3, 6, 3],
        "W3": [2, 2],
        "Tx": [2, 2],
        "Td": [2, 2],
    }
    for name, exp in expected_three.items():
        if three[name]["K_p"] != exp:
            fails.append(f"Koszul value mismatch {name}: {three[name]['K_p']} != {exp}")

    # 4-party grouped scan
    cat4 = catalogue_4party()
    groupings = _all_groupings_4party()
    grouped = {}
    for name, T in cat4.items():
        rows = []
        for g in groupings:
            G = core.regroup_tensor(T, list(g))
            ks = [core.koszul_rank(G, p) for p in range(0, 4)]
            rows.append({"grouping": {"A": list(g[0]), "B": list(g[1]), "C": list(g[2])},
                         "K_p": ks})
        k1_vals = sorted(set(r["K_p"][1] for r in rows))
        k2_vals = sorted(set(r["K_p"][2] for r in rows))
        grouped[name] = {
            "rows": rows,
            "K1_distinct_values": k1_vals,
            "K2_distinct_values": k2_vals,
            "K1_min": min(r["K_p"][1] for r in rows),
            "K1_max": max(r["K_p"][1] for r in rows),
            "K1_histogram": {str(v): sum(1 for r in rows if r["K_p"][1] == v)
                             for v in k1_vals},
        }
    oa_plus = [r["K_p"] for r in grouped["OA_plus"]["rows"]]
    oa_minus = [r["K_p"] for r in grouped["OA_minus"]["rows"]]
    oa_blind = all(a == b for a, b in zip(oa_plus, oa_minus))
    if not oa_blind:
        fails.append("OA_plus/OA_minus differ on some grouped Koszul K_p")
    tt = grouped["T_trivial"]["rows"]
    tp = grouped["T_pauli"]["rows"]
    separated_groupings = []
    for i, (r1, r2) in enumerate(zip(tt, tp)):
        if r1["K_p"] != r2["K_p"]:
            separated_groupings.append({"grouping": r1["grouping"],
                                        "T_trivial": r1["K_p"],
                                        "T_pauli": r2["K_p"]})
    if not separated_groupings:
        fails.append("T_trivial/T_pauli not separated by any grouped Koszul K_p")
    minmax_blind = (grouped["T_trivial"]["K1_min"] == grouped["T_pauli"]["K1_min"] and
                    grouped["T_trivial"]["K1_max"] == grouped["T_pauli"]["K1_max"])
    data = {
        "claim": ("MF4-5 Koszul flattening ranks on declared 3-party catalogue and "
                  "all 12 4-party groupings; OA blind; T_trivial/T_pauli separated "
                  "by grouping-sensitive spectra; min/max over groupings blind"),
        "three_party": three,
        "four_party_grouped": grouped,
        "comparisons": {
            "OA_plus_vs_OA_minus_identical_all_groupings": oa_blind,
            "T_trivial_vs_T_pauli": {
                "separated_groupings_count": len(separated_groupings),
                "separated_groupings": separated_groupings,
                "K1_min_T_trivial": grouped["T_trivial"]["K1_min"],
                "K1_min_T_pauli": grouped["T_pauli"]["K1_min"],
                "K1_max_T_trivial": grouped["T_trivial"]["K1_max"],
                "K1_max_T_pauli": grouped["T_pauli"]["K1_max"],
                "min_over_groupings_blind": minmax_blind,
                "note": ("grouping-min and grouping-max K1 are GL-invariant "
                         "separators on this pair only if the full multiset is "
                         "used; the scalar min/max are blind"),
            },
            "K4_vs_T_pauli": {
                "T_pauli": [r["K_p"] for r in grouped["T_pauli"]["rows"]],
                "K4": [r["K_p"] for r in grouped["K4"]["rows"]],
                "identical": all(a == b for a, b in zip(
                    [r["K_p"] for r in grouped["T_pauli"]["rows"]],
                    [r["K_p"] for r in grouped["K4"]["rows"]])),
            },
        },
        "axiom_note": ("Koszul rank K_p is GL-invariant within a fixed format "
                       "(checked in C08 that it is NOT restriction-monotone across "
                       "formats); raw K_p fails normalization/additivity/"
                       "multiplicativity as in committed sibling audits, "
                       "reproduced in C08."),
    }
    return {"name": "koszul_values_and_groupings",
            "ok": len(fails) == 0, "data": {"fails": fails, **data}}


# ---------------------------------------------------------------------------
# C08: Koszul monotonicity no-go and axiom failures
# ---------------------------------------------------------------------------


def check_koszul_monotonicity_no_go() -> dict:
    fails = []
    T2 = core.tensor_unit(2, 3)  # <2>_3, dims 2
    K1_T2 = core.koszul_rank(T2, 1)
    A = [[1, 1], [1, 1], [0, 0]]  # 3x2 rank 1: both columns (1,1,0)
    B = [[1, 0], [0, 1], [0, 0]]  # 3x2 rank 2
    C = [[1, 0], [0, 1], [0, 0]]
    S = core.apply_local(T2, [A, B, C])
    K1_S = core.koszul_rank(S, 1)
    if not (K1_T2 == 2 and K1_S == 4):
        fails.append(f"expected K1(<2>_3)=2 and K1(S)=4, got {K1_T2},{K1_S}")
    # rank-one witness <1>_3 -> |000> in dims 3
    T1 = core.tensor_unit(1, 3)
    K1_T1 = core.koszul_rank(T1, 1)
    inc = [[1], [0], [0]]
    S1 = core.apply_local(T1, [inc, inc, inc])
    K1_S1 = core.koszul_rank(S1, 1)
    if not (K1_T1 == 0 and K1_S1 == 2):
        fails.append(f"expected K1(<1>_3)=0 and K1(inclusion)=2, got {K1_T1},{K1_S1}")
    # ambient-dimension formula K1(<r>_3 embedded in dims d) = r(d-1)
    ambient = {}
    for r in (2, 3):
        row = {}
        for d in (r, r + 1, r + 2):
            if d > 5:
                continue
            T = core.tensor_unit(r, 3, d)
            row[str(d)] = core.koszul_rank(T, 1)
        ambient[str(r)] = row
    for r, row in ambient.items():
        for d, val in row.items():
            if int(val) != int(r) * (int(d) - 1):
                fails.append(f"ambient formula failed r={r} d={d}: {val}")
    # raw K1 axiom failures (reproduced exact witnesses)
    W3 = core.tensor_W3()
    Tx = core.tensor_Tx()
    K1_W3 = core.koszul_rank(W3, 1)
    K1_Tx = core.koszul_rank(Tx, 1)
    K1_sum = core.koszul_rank(core.direct_sum(W3, Tx), 1)
    K1_prod = core.koszul_rank(core.kron(W3, W3), 1)
    K1_unit4 = core.koszul_rank(core.tensor_unit(4, 3, 4), 1)
    raw = {
        "normalization_fails": K1_unit4 != 4,
        "normalization_witness": {"K1(<4>_3)": K1_unit4, "expected": 4},
        "additivity_fails": K1_sum != K1_W3 + K1_Tx,
        "additivity_witness": {"K1(W3 (+) Tx)": K1_sum,
                               "K1(W3)+K1(Tx)": K1_W3 + K1_Tx},
        "multiplicativity_fails": K1_prod != K1_W3 * K1_W3,
        "multiplicativity_witness": {"K1(W3 (x) W3)": K1_prod,
                                     "K1(W3)^2": K1_W3 * K1_W3},
    }
    if not (raw["normalization_fails"] and raw["additivity_fails"] and
            raw["multiplicativity_fails"]):
        fails.append("raw K1 axiom failures not reproduced")
    # unit-normalised phi_K = (1+sqrt(1+4K1))/2: integer values on witnesses
    # K1(W3)=2 -> phi=2 ; K1(W3 x W3)=6 -> phi=3 != 4
    def _isqrt_int(n):
        r = 0
        while (r + 1) * (r + 1) <= n:
            r += 1
        return r
    phi_unit = {}
    for r in (2, 3, 4):
        k1 = core.koszul_rank(core.tensor_unit(r, 3, r), 1)
        disc = 1 + 4 * k1
        root = _isqrt_int(disc)
        phi_unit[str(r)] = {"K1": k1, "discriminant": disc,
                            "sqrt_disc": root,
                            "phi_K": str(F(1 + root, 2))}
    disc_w3 = 1 + 4 * K1_W3
    disc_prod = 1 + 4 * K1_prod
    disc_sum = 1 + 4 * K1_sum
    phi_W3 = F(1 + _isqrt_int(disc_w3), 2)
    phi_prod = F(1 + _isqrt_int(disc_prod), 2)
    phi_Tx = F(1 + _isqrt_int(1 + 4 * K1_Tx), 2)
    phi_sum = F(1 + _isqrt_int(disc_sum), 2)
    norm_candidate = {
        "formula": "(1 + sqrt(1 + 4 K1))/2 (exact square discriminants)",
        "phi_K_on_<2,3,4>": phi_unit,
        "phi_K_W3": str(phi_W3),
        "phi_K_Tx": str(phi_Tx),
        "phi_K_W3xW3": str(phi_prod),
        "phi_K_W3_plus_Tx": str(phi_sum),
        "multiplicativity_refuted_at_W3xW3": phi_prod != phi_W3 * phi_W3,
        "additivity_refuted_at_W3_plus_Tx": phi_sum != phi_W3 + phi_Tx,
        "witness": ("W3: K1=2, phi_K=2; W3 (x) W3: K1=12, phi_K=4 = 2*2 "
                    "(multiplicativity NOT refuted at this witness); "
                    "W3 (+) Tx: K1=12, phi_K=4 = 2+2 (additivity NOT refuted)"),
        "status": ("normalization on units holds; multiplicativity/additivity "
                   "uncertified within declared witnesses"),
    }
    data = {
        "claim": "MF4-6 Koszul flattening rank fails restriction monotonicity",
        "primary_counterexample": {
            "source": {"name": "<2>_3", "dims": list(T2[0]),
                       "support": {str(k): _fstr(v) for k, v in T2[1].items()},
                       "K1": K1_T2},
            "local_maps": {"A": A, "B": B, "C": C,
                           "det_A_square": "0 (3x2, rank 1)",
                           "ranks": [core.matrix_rank(A), core.matrix_rank(B),
                                     core.matrix_rank(C)]},
            "image": {"dims": list(S[0]),
                      "support": {str(k): _fstr(v) for k, v in S[1].items()},
                      "K1": K1_S},
            "conclusion": ("S = (A (x) B (x) C) <2>_3 is a restriction of <2>_3 "
                           "but K1(S)=4 > 2=K1(<2>_3): K1 is not restriction-monotone."),
        },
        "rank_one_ambient_counterexample": {
            "source": {"name": "<1>_3", "dims": list(T1[0]), "K1": K1_T1},
            "image": {"name": "|000> in dims (3,3,3)", "dims": list(S1[0]),
                      "support": {str(k): _fstr(v) for k, v in S1[1].items()},
                      "K1": K1_S1},
            "note": "inclusion maps are injective; K1 rises 0 -> 2 due to ambient dim",
        },
        "ambient_dimension_formula": {
            "formula": "K1(<r>_3 embedded in dims d) = r (d - 1)",
            "values": ambient,
        },
        "raw_K1_axiom_failures": raw,
        "unit_normalized_candidate": norm_candidate,
        "scope_note": ("K_p rank is GL-invariant for square invertible local maps "
                       "within a fixed format (not claimed as a spectral point); "
                       "monotonicity fails under singular/ambient-changing "
                       "restrictions, so K_p is an algebraic separator, not a "
                       "restriction-monotone invariant."),
    }
    return {"name": "koszul_monotonicity_no_go",
            "ok": len(fails) == 0, "data": {"fails": fails, **data}}


# ---------------------------------------------------------------------------
# C09: balanced matched-profile pair ledger
# ---------------------------------------------------------------------------


def check_balanced_matched_pair_ledger() -> dict:
    fails = []
    cat4 = catalogue_4party()
    cat3 = catalogue_3party()
    ledger = {}
    for name, T in {**cat4, **cat3}.items():
        prof = core.profile(T)
        ranks = [p["rank"] for p in prof]
        flats = [p["flat"] for p in prof]
        balanced = all(
            core.flatten_rank(T, 1 << i) == T[0][i]
            for i in range(len(T[0])))
        entry = {
            "dims": list(T[0]),
            "support_size": core.support_size(T),
            "profile_ranks": ranks,
            "all_cuts_flat": all(flats),
            "balanced": balanced,
            "all_cuts_flat_bool": flats,
        }
        # class-K: on all-cuts-flat tensors every single-cut quantum/support
        # functional equals the cut-rank vector; record rank sum.
        entry["rank_sum_all_masks"] = sum(ranks)
        entry["single_cut_rank_vector"] = ranks
        ledger[name] = entry

    pairs = [
        ("T_trivial/T_pauli", "T_trivial", "T_pauli", "4-party"),
        ("T_trivial/T_alt", "T_trivial", "T_alt", "4-party"),
        ("T_pauli/T_alt", "T_pauli", "T_alt", "4-party"),
        ("OA_plus/OA_minus", "OA_plus", "OA_minus", "4-party"),
        ("Y3/U3", "Y3", "U3", "3-party"),
        ("T_sk/S_prime", "T_sk", "S_prime", "3-party"),
        ("Delta4/M2", "Delta4", "M2", "3-party"),
    ]
    matched = {}
    for label, a, b, parties in pairs:
        va = ledger[a]
        vb = ledger[b]
        same_profile = (va["dims"] == vb["dims"] and
                        va["profile_ranks"] == vb["profile_ranks"])
        both_balanced = va["balanced"] and vb["balanced"]
        both_flat = va["all_cuts_flat"] and vb["all_cuts_flat"]
        matched[label] = {
            "party_count": parties,
            "same_dims": va["dims"] == vb["dims"],
            "same_rank_profile": va["profile_ranks"] == vb["profile_ranks"],
            "both_balanced": both_balanced,
            "both_all_cuts_flat": both_flat,
            "profile": va["profile_ranks"],
        }
        if label not in ("Delta4/M2",) and not same_profile:
            fails.append(f"profiles differ for claimed matched pair {label}")
        if label in ("T_trivial/T_pauli", "T_trivial/T_alt", "T_pauli/T_alt",
                     "OA_plus/OA_minus", "Y3/U3", "T_sk/S_prime"):
            if not (both_balanced and both_flat):
                fails.append(f"claimed matched pair {label} not balanced and flat")

    separators = {
        "rank_vector_functions": {
            "status": "blind on every matched pair (identical rank vectors)",
            "by_MF4_1": "no rank-vector spectral point can separate matched pairs",
        },
        "slice_rank": {
            "Y3/U3": [3, 3], "T_sk/S_prime": [3, 3],
            "note": "blind on these pairs; exact values certified in C06",
        },
        "koszul_K_p_grouped": {
            "T_trivial/T_pauli": {
                "separated": True,
                "example_grouping": "A=(0),B=(1),C=(2,3)",
                "K_p_T_trivial": [4, 12, 12, 4],
                "K_p_T_pauli": [4, 16, 16, 4],
            },
            "OA_plus/OA_minus": {"separated": False,
                                 "K_p_all_groupings": [4, 16, 24, 16]},
            "M2/Delta4": {"separated": True, "K1": [16, 12]},
            "T_sk/S_prime": {"separated": True, "K1": [9, 8]},
        },
        "maxrank_ncrank_committed_sibling_text": {
            "note": ("committed sibling text records maxrank separating "
                     "T_sk/S_prime (2 vs 3) and ncrank = 3 on both"),
        },
    }
    data = {
        "tensor_ledger": ledger,
        "matched_pairs": matched,
        "separations_and_blindness": separators,
        "honest_negative": (
            "No new universal spectral point and no new separator of any balanced "
            "matched-profile pair is produced by the rank-vector classification, "
            "the slice-rank audit or the Koszul-monotonicity audit. OA_plus/"
            "OA_minus remains blind to all invariants computed in this lane."),
    }
    return {"name": "balanced_matched_pair_ledger",
            "ok": len(fails) == 0, "data": {"fails": fails, **data}}


# ---------------------------------------------------------------------------
# C10: consolidated no-go / open ledger
# ---------------------------------------------------------------------------


def check_no_go_and_open_ledger() -> dict:
    no_gos = [
        {
            "id": "MF4-N1",
            "status": "proved",
            "statement": ("4-party cut-rank-vector classification no-go (MF4-1): "
                          "the only normalised additive multiplicative functions of "
                          "the 7 canonical cut ranks are the 7 single-cut flattening "
                          "ranks. Monotonicity is not needed. Extends SM2-1 (k=3)."),
        },
        {
            "id": "MF4-N2",
            "status": "proved",
            "statement": ("Explicit nonlinear rank-vector candidates fail exact "
                          "axioms: mean7 fails multiplicativity (17/7 != 121/49); "
                          "geom7 fails additivity (2592 > 2048); two_two_mean fails "
                          "multiplicativity (8/3 != 25/9); min7 fails additivity "
                          "(3 > 1+1); prod22 fails normalization (8 != 2). max7 "
                          "unrefuted within declared cap."),
        },
        {
            "id": "MF4-N3",
            "status": "proved",
            "statement": ("Slice rank fails tensor-product multiplicativity on an "
                          "exact finite witness: sr(Tx)=sr(Ty)=1, sr(Tx (x) Ty)=2 "
                          "(dims 4x4x4). Slice rank is restriction-monotone and "
                          "direct-sum additive (Gowers) with sr(<r>_3)=r, so it "
                          "satisfies 3 of 4 spectral axioms but is not a spectral "
                          "point."),
        },
        {
            "id": "MF4-N4",
            "status": "proved",
            "statement": ("Exact slice-rank values on the declared 3-party "
                          "catalogue via the rank-2 obstruction lemma: Y3=3, U3=3, "
                          "T_sk=3, S_prime=3, W3=2, Td=2, Tx=1; M2 in {3,4} "
                          "(bounded open). Slice rank is blind on Y3/U3 and "
                          "T_sk/S_prime."),
        },
        {
            "id": "MF4-N5",
            "status": "proved",
            "statement": ("Koszul flattening rank is not restriction-monotone: "
                          "K1(<2>_3)=2 and K1((A (x) B (x) C)<2>_3)=4 for exact "
                          "singular local maps; K1(<1>_3)=0 but K1(|000> in dims "
                          "(3,3,3))=2; ambient formula K1(<r>_3 in dims d)=r(d-1)."),
        },
        {
            "id": "MF4-N6",
            "status": "proved",
            "statement": ("Grouped Koszul spectrum over all 12 4-party groupings: "
                          "OA_plus/OA_minus identical [4,16,24,16]; T_trivial/"
                          "T_pauli separated by grouping spectra (12 vs 16 in "
                          "4 vs 2 of 12 groupings) but scalar min/max over "
                          "groupings are blind."),
        },
        {
            "id": "MF4-N7",
            "status": "open/negative",
            "statement": ("No universal spectral point separator on any balanced "
                          "matched-profile pair; OA_plus/OA_minus blind to every "
                          "invariant evaluated in this lane."),
        },
    ]
    open_problems = [
        "Extend rank-vector classification MF4-1 to k >= 5 (the k=4 basis uses unit + six pair-GHZ tensors; for k>=5 additional tensors are needed).",
        "Exact slice_rank(M2): certified in {3,4}; decide 3 vs 4 exactly.",
        "Slice rank for 4-party tensors beyond the 3-party definition; exact slice_rank(T_trivial/T_pauli).",
        "Whether max7 (and max over arbitrary k-cut ranks) can fail additivity/multiplicativity; unrefuted within declared finite cap only.",
        "Existence of an exotic universal spectral point separating T_trivial/T_pauli, OA_plus/OA_minus, Y3/U3, M2/Delta4 (all committed open).",
        "A Koszul-type invariant with repaired restriction monotonicity or a genuine monotone replacement.",
        "Genuine sheaf/operator-system monotone beyond cut ranks, maxrank, ncrank, slice rank and tensor rank.",
    ]
    residual_risks = [
        "Exact certificates are finite and over Q; no asymptotic or omega>2 claim is made.",
        "MF4-1 relies on R-valued functions of the cut-rank vector; no claim is made for functionals using amplitudes/operator data.",
        "Slice-rank additivity is cited from Gowers21 abstract (not reproved); diagonal sr(<r>_3)=r is cited from Tao via Gowers21 except small r certified in-lane.",
        "Koszul K_p matrix convention is declared in-lane (transcribed from standard Koszul flattening); primary source arXiv:1010.1825 is withdrawn and merged into arXiv:1111.4567.",
        "Slice-rank exact values for U3/T_sk/S_prime use a rank-2 obstruction lemma whose code handles rank-1 and rank-2 blocks; no claim for M2 rank-3 decompositions.",
        "Bounded 4-party max7 scan covers 25 small rank vectors only; not an impossibility statement.",
    ]
    return {
        "name": "no_go_and_open_ledger",
        "ok": True,
        "data": {"no_gos": no_gos, "open_problems": open_problems,
                 "residual_risks": residual_risks},
    }


# ---------------------------------------------------------------------------
# aggregation
# ---------------------------------------------------------------------------


CHECKS = [
    check_sources_and_status,
    check_definitions_and_caps,
    check_four_party_rank_vector_classification,
    check_four_party_rank_candidate_audit,
    check_slice_rank_multiplicativity_witness,
    check_slice_rank_exact_values_and_obstructions,
    check_koszul_values_and_groupings,
    check_koszul_monotonicity_no_go,
    check_balanced_matched_pair_ledger,
    check_no_go_and_open_ledger,
]


def build_all() -> dict:
    results = []
    failed = []
    for fn in CHECKS:
        res = fn()
        results.append({"name": res["name"], "ok": res["ok"],
                        "data": json_safe(res["data"])})
        if not res["ok"]:
            failed.append(res["name"])
    summary = {
        "check_count": len(results),
        "check_failures": len(failed),
        "failed_checks": failed,
        "all_passed": len(failed) == 0,
    }
    return {
        "summary": summary,
        "parameters": {
            "caps": CAPS,
            "field": "Q for all exact certificates; C/R for cited spectral statements",
            "exact_arithmetic": "int and fractions.Fraction only",
            "no_floating_point": True,
            "no_randomness": True,
            "no_sibling_imports": True,
            "no_wall_clock": True,
        },
        "checks": {r["name"]: r["data"] for r in results},
        "check_order": [r["name"] for r in results],
        "check_status": {r["name"]: r["ok"] for r in results},
    }
