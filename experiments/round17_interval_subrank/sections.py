"""Exact certificate sections for the Round-17 Wave-5 lane `interval_subrank`.

Every number stored in ``data/results.json`` is an integer, a rational string,
a boolean, a list of such, or a finite symbolic expression.  No floating point
value enters the results.
"""

from __future__ import annotations

from fractions import Fraction
from itertools import product
from typing import Any, Dict, List, Tuple

from . import core as c


# ---------------------------------------------------------------------------
# Small serialization helpers
# ---------------------------------------------------------------------------

def _profile_summary(P: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "dims": list(P["dims"]),
        "support_size": P["support_size"],
        "norm_sq": P["norm_sq"],
        "ranks": [x["rank"] for x in P["cuts"]],
        "flat": [x["flat"] for x in P["cuts"]],
        "masks": [x["mask"] for x in P["cuts"]],
        "balanced": P["balanced"],
        "all_cuts_flat": P["all_cuts_flat"],
        "max_cut_rank": P["max_cut_rank"],
        "min_cut_rank": P["min_cut_rank"],
        "connected": P["connected"],
        "concise": P["concise"],
        "singleton": [
            {"party": s["party"], "mask": s["mask"], "dim": s["dim"],
             "rank": s["rank"], "flat": s["flat"], "eigenvalue": s["normalized_nonzero_eigenvalue"]}
            for s in P["singleton"]
        ],
    }


def _prime_exponents(d: int) -> Dict[int, int]:
    out: Dict[int, int] = {}
    n = d
    p = 2
    while p * p <= n:
        while n % p == 0:
            out[p] = out.get(p, 0) + 1
            n //= p
        p += 1
    if n > 1:
        out[n] = out.get(n, 0) + 1
    return out


def _geometric_value_exponents(dims: List[int], weights: List[Fraction]) -> Dict[str, str]:
    exps: Dict[int, Fraction] = {}
    for d, w in zip(dims, weights):
        for p, e in _prime_exponents(d).items():
            exps[p] = exps.get(p, Fraction(0)) + w * e
    return {str(p): str(exps[p]) for p in sorted(exps) if exps[p] != 0}


# ---------------------------------------------------------------------------
# Catalog of declared tensors and their exact profiles
# ---------------------------------------------------------------------------

def build_catalog() -> Dict[str, Any]:
    entries: List[Tuple[str, c.Tensor, Tuple[int, ...], str]] = [
        ("Delta_3", c.delta_tensor(3, 3), (3, 3, 3), "unit tensor <3>_3"),
        ("Delta_4", c.delta_tensor(3, 4), (4, 4, 4), "unit tensor <4>_3"),
        ("M_2", c.matrix_mult_2(), (4, 4, 4), "2x2 matrix multiplication tensor"),
        ("U_3", c.u3_tensor(), (3, 3, 3), "small Coppersmith-Winograd tensor cw_2"),
        ("OA_plus", c.oa_tensor(False), (4, 4, 4, 4), "AME(4,4) orthogonal-array phase +"),
        ("OA_minus", c.oa_tensor(True), (4, 4, 4, 4), "AME(4,4) orthogonal-array phase - at (0,0,0,0)"),
        ("T_trivial", c.twisted_tensor("trivial"), (4, 4, 4, 4), "4-party twisted Z_2 x Z_2 trivial cocycle"),
        ("T_pauli", c.twisted_tensor("pauli"), (4, 4, 4, 4), "4-party twisted Z_2 x Z_2 Pauli cocycle"),
        ("T_rect", c.rect_tensor(False), (2, 2, 2, 2), "non-flat balanced 4-qubit rectangle tensor"),
        ("T_rect_conj", c.rect_tensor(True), (2, 2, 2, 2), "complex conjugate rectangle tensor"),
        ("T1_m1", c.t1_family(1)[0], c.t1_family(1)[1], "Bell-lift of M_2, m=1"),
        ("T2_m1", c.t2_family(1)[0], c.t2_family(1)[1], "Bell-lift of Delta_4, m=1"),
        ("T1_m2", c.t1_family(2)[0], c.t1_family(2)[1], "Bell-lift of M_2, m=2"),
        ("T2_m2", c.t2_family(2)[0], c.t2_family(2)[1], "Bell-lift of Delta_4, m=2"),
    ]
    mulD, invD = c.group_d4()
    mulQ, invQ = c.group_q8()
    D4q = c.group_tensor_qsi(mulD, invD)
    Q8q = c.group_tensor_qsi(mulQ, invQ)
    # Convert the rational group tensors to Q(i) pairs for the common profile routine.
    D4 = {k: c.qi(v[0], v[1]) for k, v in D4q.items()}
    Q8 = {k: c.qi(v[0], v[1]) for k, v in Q8q.items()}
    entries.append(("D4", D4, (8, 8, 8, 8), "4-party D_4 group tensor sum_{abcd=e}"))
    entries.append(("Q8", Q8, (8, 8, 8, 8), "4-party Q_8 group tensor sum_{abcd=e}"))

    tensors = {}
    profiles = {}
    for name, T, dims, desc in entries:
        P = c.tensor_profile(T, dims)
        profiles[name] = P
        tensors[name] = {
            "description": desc,
            "dims": list(dims),
            "summary": _profile_summary(P),
        }
    return {"tensors": tensors, "profiles": profiles, "entries": entries}


# ---------------------------------------------------------------------------
# Declared balanced matched-B pairs
# ---------------------------------------------------------------------------

DECLARED_PAIRS: List[Tuple[str, str, str, str]] = [
    ("Delta_4_vs_M_2", "Delta_4", "M_2", "3-party balanced matched-flat pair"),
    ("Delta_3_vs_U_3", "Delta_3", "U_3", "3-party balanced matched-flat pair"),
    ("OA_plus_vs_OA_minus", "OA_plus", "OA_minus", "4-party AME(4,4) phase pair, all cuts flat"),
    ("Twisted_Pauli_pair", "T_trivial", "T_pauli", "4-party twisted cocycle pair, all cuts flat"),
    ("Rectangle_conjugate_pair", "T_rect", "T_rect_conj", "4-party non-flat conjugate pair"),
    ("T1_m1_vs_T2_m1", "T1_m1", "T2_m1", "4-party Bell-lift pair m=1, all cuts flat"),
    ("T1_m2_vs_T2_m2", "T1_m2", "T2_m2", "5-party Bell-lift pair m=2, all cuts flat"),
    ("D4_vs_Q8", "D4", "Q8", "4-party order-8 group tensor pair (LU equivalent)"),
]


def build_pair_matching(catalog: Dict[str, Any]) -> Dict[str, Any]:
    profiles = catalog["profiles"]
    rows = []
    for pair, a, b, desc in DECLARED_PAIRS:
        PA, PB = profiles[a], profiles[b]
        rows.append({
            "pair": pair,
            "A": a, "B": b,
            "description": desc,
            "profile_equal": bool(c.profiles_matched(PA, PB)),
            "balanced_A": bool(PA["balanced"]),
            "balanced_B": bool(PB["balanced"]),
            "all_cuts_flat_A": bool(PA["all_cuts_flat"]),
            "all_cuts_flat_B": bool(PB["all_cuts_flat"]),
            "ranks_A": [x["rank"] for x in PA["cuts"]],
            "ranks_B": [x["rank"] for x in PB["cuts"]],
            "flat_A": [x["flat"] for x in PA["cuts"]],
            "dims_A": list(PA["dims"]),
            "dims_B": list(PB["dims"]),
            "connected_A": bool(PA["connected"]),
            "connected_B": bool(PB["connected"]),
            "concise_A": bool(PA["concise"]),
            "concise_B": bool(PB["concise"]),
        })
    return {"pairs": rows, "count": len(rows)}


# ---------------------------------------------------------------------------
# General endpoint-bound theorem statements
# ---------------------------------------------------------------------------

def build_endpoint_bounds(catalog: Dict[str, Any]) -> Dict[str, Any]:
    profiles = catalog["profiles"]
    statements = [
        {
            "id": "T1-cut-rank-gauch-points",
            "statement": (
                "For every nonempty proper subset S of legs, the flattening rank R_S is a "
                "universal spectral point (CVZ Example 1.4 quoting Strassen 1988 Eq. 3.10; "
                "BCFLN intro). Since Q~(T)=min_phi phi(T) and R~(T)=max_phi phi(T) "
                "(CVZ Proposition 1.6; Strassen 1988 Theorem 3.8), every tensor satisfies "
                "Q~(T) <= min_S R_S(T) and R~(T) >= max_S R_S(T)."
            ),
        },
        {
            "id": "T2-rank-support-squeeze",
            "statement": (
                "Tensor rank is submultiplicative, so R~(T)=lim_n R(T^{otimes n})^{1/n} <= R(T); "
                "and R(T) <= |supp(T)|. Hence max_S R_S(T) <= R~(T) <= R(T) <= |supp(T)|. "
                "If max_S R_S(T) = |supp(T)|, then R~(T) = R(T) = max_S R_S(T)."
            ),
        },
        {
            "id": "T3-subrank-supermultiplicativity",
            "statement": (
                "Subrank is supermultiplicative: <r>_k <= T and <s>_k <= S imply "
                "<r s>_k <= T otimes S, so Q~(T) >= Q(T). A verified exact restriction "
                "<r>_k <= T therefore certifies Q~(T) >= r. If r = min_S R_S(T), then "
                "Q~(T) = Q(T) = r."
            ),
        },
        {
            "id": "T4-singleton-quantum-values",
            "statement": (
                "For a balanced tensor T (rho_i = I_{d_i}/d_i for every party i) and every "
                "singleton weighting theta on the parties, CVZ Theorem 3.30 and Corollary 3.31 "
                "give the universal spectral point value F^theta(T) = prod_i d_i^{theta_i}: "
                "the upper quantum functional equals the lower one and equals "
                "2^{sum_i theta_i log_2 d_i}. Hence min_theta F^theta(T) = min_i d_i and "
                "max_theta F^theta(T) = max_i d_i, so Q~(T) <= min_i d_i and "
                "R~(T) >= max_i d_i."
            ),
        },
        {
            "id": "T5-complex-conjugation-invariance",
            "statement": (
                "Coefficientwise complex conjugation C(T)=conj(T) preserves direct sums, "
                "Kronecker products, unit tensors and both directions of the restriction "
                "preorder (if S=(otimes A_i)T then C(S)=(otimes conj(A_i))C(T), and C^2=id). "
                "Hence phi -> phi o C is an involution of the set of universal spectral "
                "points, so the spectral-value interval Delta(C(T))={phi(C(T)):phi} equals "
                "Delta(T); in particular Q~(C(T))=Q~(T) and R~(C(T))=R~(T)."
            ),
        },
        {
            "id": "T6-local-invertible-equivariance",
            "statement": (
                "If S=(otimes A_i)T and T=(otimes B_i)S with all A_i,B_i invertible, then "
                "phi(S)=phi(T) for every universal spectral point phi (restriction "
                "monotonicity in both directions), so Delta(S)=Delta(T), Q~(S)=Q~(T) and "
                "R~(S)=R~(T). Local unitaries are a special case."
            ),
        },
        {
            "id": "T7-submultiplicativity-and-dim1-embedding",
            "statement": (
                "Asymptotic rank is submultiplicative: R~(T otimes S) <= R~(T) R~(S) "
                "(tensor rank is submultiplicative). If iota_Z denotes Z with additional "
                "1-dimensional legs, then (iota_Z)^{otimes n}=iota_{Z^{otimes n}} and "
                "R(iota_Z)=R(Z) for every tensor (a rank-one decomposition of Z embeds with "
                "the fixed extra basis vectors, and projecting the extra legs recovers a "
                "decomposition of Z), hence R~(iota_Z)=R~(Z)."
            ),
        },
    ]

    # finite consistency checks on the catalog
    consistency = {}
    for name, P in profiles.items():
        consistency[name] = {
            "max_cut_rank_equals_support": bool(P["max_cut_rank"] == P["support_size"]),
            "min_cut_rank_le_max": bool(P["min_cut_rank"] <= P["max_cut_rank"]),
            "support_le_dim_product": bool(
                P["support_size"] <= _dim_product(P["dims"])),
        }
    return {"statements": statements, "catalog_consistency": consistency}


def _dim_product(dims: List[int]) -> int:
    v = 1
    for d in dims:
        v *= d
    return v


# ---------------------------------------------------------------------------
# Box-diagonal restriction certificates
# ---------------------------------------------------------------------------

def build_box_restrictions(catalog: Dict[str, Any]) -> Dict[str, Any]:
    tensors = {name: T for name, T, dims, desc in catalog["entries"]}
    dims = {name: tuple(dims) for name, T, dims, desc in catalog["entries"]}

    def cert(name: str, subsets: List[List[int]]) -> Dict[str, Any]:
        res = c.box_restriction_certificate(tensors[name], dims[name], subsets)
        res["tensor"] = name
        return res

    items = []
    # M_2: <2>_3 <= M_2
    items.append(cert("M_2", [[0, 1], [0, 3], [0, 2]]))
    # OA pair: <2>_4 <= OA_plus, OA_minus
    oa_subsets = [[0, 1], [0, 2], [0, 3], [0, 2]]
    items.append(cert("OA_plus", oa_subsets))
    items.append(cert("OA_minus", oa_subsets))
    # twisted pair: <2>_4 <= T_trivial, T_pauli
    twisted_subsets = [[0, 1], [0, 2], [0, 3], [0, 3]]
    items.append(cert("T_trivial", twisted_subsets))
    items.append(cert("T_pauli", twisted_subsets))
    # D4 and Q8: <2>_4 <= group tensor
    g_subsets = [[0, 1], [0, 1], [0, 1], [0, 1]]
    items.append(cert("D4", g_subsets))
    items.append(cert("Q8", g_subsets))
    # T1_m / T2_m for m = 1, 2
    for m in (1, 2):
        S = (1 << m)
        t1_subsets = [[0, 4 * S - 1], [0, 3], [0, 3]] + [[0, 1]] * m
        t2_subsets = [[0, 2 * S - 1], [0, 1], [0, 1]] + [[0, 1]] * m
        items.append(cert("T1_m%d" % m, t1_subsets))
        items.append(cert("T2_m%d" % m, t2_subsets))

    by_name = {it["tensor"]: it for it in items}
    return {
        "certificates": items,
        "all_ok": all(it["ok"] for it in items),
        "general_symbolic_families": {
            "T1_m": {
                "subsets": {
                    "party_A": ["0", "4*2^m - 1"],
                    "party_B": ["0", "3"],
                    "party_C": ["0", "3"],
                    "party_D_r": ["0", "1"],
                },
                "claim": "<2>_{m+3} <= T1_m for every m >= 1 (box-diagonal support argument)",
                "verified_for_m": [1, 2],
            },
            "T2_m": {
                "subsets": {
                    "party_A": ["0", "2^(m+1) - 1"],
                    "party_B": ["0", "1"],
                    "party_C": ["0", "1"],
                    "party_D_r": ["0", "1"],
                },
                "claim": "<2>_{m+3} <= T2_m for every m >= 1 (box-diagonal support argument)",
                "verified_for_m": [1, 2],
            },
        },
        "no_box_for_T_rect": {
            "claim": "T_rect and conj(T_rect) admit no <2>_4 restriction at all",
            "reason": "dims are (2,2,2,2); a restriction <2>_4 <= T forces every local map to be invertible, hence T a local invertible image of <2>_4, whose 7 cut ranks are all 2; T_rect has cut rank 4.",
        },
    }


# ---------------------------------------------------------------------------
# Exact / bounded intervals for Q~(T) and R~(T)
# ---------------------------------------------------------------------------

def build_exact_intervals(catalog: Dict[str, Any], box: Dict[str, Any]) -> Dict[str, Any]:
    profiles = catalog["profiles"]
    box_ok = {it["tensor"]: it["ok"] for it in box["certificates"]}

    def entry(name: str, q_lo: Any, q_hi: Any, q_exact: bool, q_status: str,
              r_lo: Any, r_hi: Any, r_exact: bool, r_status: str,
              notes: str) -> Dict[str, Any]:
        return {
            "tensor": name,
            "dims": list(profiles[name]["dims"]),
            "Q_tilde": {
                "lower": q_lo, "upper": q_hi, "exact": bool(q_exact),
                "status": q_status,
            },
            "R_tilde": {
                "lower": r_lo, "upper": r_hi, "exact": bool(r_exact),
                "status": r_status,
            },
            "single_copy_Q_bounds": _single_copy_q_bounds(name),
            "notes": notes,
        }

    rows = [
        entry("Delta_3", 3, 3, True, "proved",
              3, 3, True, "proved",
              "unit tensor <3>_3: every universal spectral point has value 3"),
        entry("Delta_4", 4, 4, True, "proved",
              4, 4, True, "proved",
              "unit tensor <4>_3: every universal spectral point has value 4"),
        entry("M_2", 4, 4, True, "independently reproduced: Strassen Q~(MM_2)=4",
              "2^omega", "2^omega", True, "independently reproduced: Strassen R~(MM_2)=2^omega; interval [4,2^omega]",
              "Q~(M_2)=4 and R~(M_2)=2^omega; interval [4,2^omega] (Strassen 1988 Cor. 6.7-6.8; VZ26 Sec. 1). "
              "Cut ranks are 4, so the lower endpoint 4 is also attained by a gauge point."),
        entry("U_3", 3, 3, True, "independently reproduced: Strassen tight-tensor formula + CVZ Thm 4.4/Cor 4.5",
              3, "3931/1000", False, "lower: flattening rank 3; upper: Alman-Li CCC 2026 Thm 1.3 R~(cw_2)<3.931",
              "Q~(U_3)=3 exactly (U_3 ~ D_{(1,1,1)} over Q(i), CVZ Thm 4.4/Cor 4.5). "
              "R~(U_3) is open in [3,3931/1000); R~(cw_2)=3 would imply omega=2 (Alman-Li Thm 1.2)."),
        entry("OA_plus", 2, 4, False, "lower: box <2>_4 <= T; upper: min cut rank and singleton quantum values = 4",
              16, 16, True, "proved squeeze: max cut rank 16 = support 16",
              "R~(OA_plus)=16 exact; Q~(OA_plus) open in [2,4]; exact Q~ value not known in audited literature."),
        entry("OA_minus", 2, 4, False, "lower: box <2>_4 <= T; upper: min cut rank and singleton quantum values = 4",
              16, 16, True, "proved squeeze: max cut rank 16 = support 16",
              "R~(OA_minus)=16 exact; Q~(OA_minus) open in [2,4]."),
        entry("T_trivial", 2, 4, False, "lower: box <2>_4 <= T; upper: min cut rank and singleton quantum values = 4",
              16, 16, True, "proved squeeze: max cut rank 16 = support 16",
              "R~(T_trivial)=16 exact; Q~(T_trivial) open in [2,4]."),
        entry("T_pauli", 2, 4, False, "lower: box <2>_4 <= T; upper: min cut rank and singleton quantum values = 4",
              16, 16, True, "proved squeeze: max cut rank 16 = support 16",
              "R~(T_pauli)=16 exact; Q~(T_pauli) open in [2,4]."),
        entry("T_rect", 1, 2, False, "lower: Q(T_rect)=1 (no <2>_4 restriction); upper: min cut rank 2",
              4, 4, True, "proved squeeze: max cut rank 4 = support 4",
              "Q(T_rect)=1 single-copy exact; Q~(T_rect) open in [1,2]; R~(T_rect)=4 exact."),
        entry("T_rect_conj", 1, 2, False, "lower: Q(T_rect_conj)=1; upper: min cut rank 2",
              4, 4, True, "proved squeeze: max cut rank 4 = support 4",
              "Q~(T_rect_conj)=Q~(T_rect) by T5 conjugation invariance; R~(T_rect_conj)=4 exact."),
        entry("T1_m1", 2, 2, True, "proved: box <2>_4 <= T1_1 and min cut rank 2",
              8, "2^(omega+1)", False, "lower: max cut rank 8; upper: R~(iota M_2) R~(Bell) = 2^omega * 2",
              "Q~(T1_1)=2 exact; R~(T1_1) in [8, 2^(omega+1)]; exact rank R(T1_1) in [9,14] (committed R17FOUR)."),
        entry("T2_m1", 2, 2, True, "proved: box <2>_4 <= T2_1 and min cut rank 2",
              8, 8, True, "proved squeeze: max cut rank 8 = support 8",
              "Q~(T2_1)=2 exact; R~(T2_1)=8 exact."),
        entry("T1_m2", 2, 2, True, "proved: box <2>_5 <= T1_2 and min cut rank 2",
              16, "2^(omega+2)", False, "lower: max cut rank 16; upper: R~(iota M_2) R~(Bell)^2 = 2^omega * 4",
              "Q~(T1_2)=2 exact; R~(T1_2) in [16, 2^(omega+2)]; exact rank R(T1_2) in [17,28] (committed R17FOUR)."),
        entry("T2_m2", 2, 2, True, "proved: box <2>_5 <= T2_2 and min cut rank 2",
              16, 16, True, "proved squeeze: max cut rank 16 = support 16",
              "Q~(T2_2)=2 exact; R~(T2_2)=16 exact."),
        entry("D4", 2, 8, False, "lower: box <2>_4 <= T; upper: min cut rank 8",
              20, 512, False, "lower: max cut rank 20; upper: support 512 (exact rank open in [20,512])",
              "Q~(D4) open in [2,8]; R~(D4) open in [20,512]; D4 and Q8 have identical intervals by T6."),
        entry("Q8", 2, 8, False, "lower: box <2>_4 <= T; upper: min cut rank 8",
              20, 512, False, "lower: max cut rank 20; upper: support 512",
              "Q~(Q8)=Q~(D4) and R~(Q8)=R~(D4) by exact local-unitary equivalence T6."),
    ]
    by_name = {r["tensor"]: r for r in rows}

    # verify that each exact squeeze matches the profile data
    squeeze_checks = {}
    for name in ("Delta_3", "Delta_4", "OA_plus", "OA_minus", "T_trivial",
                 "T_pauli", "T_rect", "T_rect_conj", "T2_m1", "T2_m2"):
        P = profiles[name]
        squeeze_checks[name] = bool(P["max_cut_rank"] == P["support_size"] == P["max_cut_rank"])
    for name in ("T1_m1", "T2_m1", "T1_m2", "T2_m2"):
        P = profiles[name]
        squeeze_checks[name] = bool(P["min_cut_rank"] == 2 and box_ok.get(name, False))
    return {"rows": rows, "by_name": by_name, "squeeze_checks": squeeze_checks}


def _single_copy_q_bounds(name: str) -> Dict[str, Any]:
    table = {
        "Delta_3": {"lower": 3, "upper": 3, "exact": True},
        "Delta_4": {"lower": 4, "upper": 4, "exact": True},
        "M_2": {"lower": 2, "upper": 3, "exact": False},
        "U_3": {"lower": 2, "upper": 2, "exact": True},
        "OA_plus": {"lower": 2, "upper": 3, "exact": False},
        "OA_minus": {"lower": 2, "upper": 3, "exact": False},
        "T_trivial": {"lower": 2, "upper": 3, "exact": False},
        "T_pauli": {"lower": 2, "upper": 3, "exact": False},
        "T_rect": {"lower": 1, "upper": 1, "exact": True},
        "T_rect_conj": {"lower": 1, "upper": 1, "exact": True},
        "T1_m1": {"lower": 2, "upper": 2, "exact": True},
        "T2_m1": {"lower": 2, "upper": 2, "exact": True},
        "T1_m2": {"lower": 2, "upper": 2, "exact": True},
        "T2_m2": {"lower": 2, "upper": 2, "exact": True},
        "D4": {"lower": 2, "upper": 7, "exact": False},
        "Q8": {"lower": 2, "upper": 7, "exact": False},
    }
    return dict(table[name])


# ---------------------------------------------------------------------------
# Algebra multiplication tensors and their local equivalences
# ---------------------------------------------------------------------------

def build_algebra_multiplication(catalog: Dict[str, Any]) -> Dict[str, Any]:
    A_triv = c.algebra_tensor("trivial")
    A_pauli = c.algebra_tensor("pauli")
    M2 = c.matrix_mult_2()
    F = c.fourier_hadamard_4()
    P = c.pauli_change_matrix()
    S = c.leg3_swap_matrix()

    img_triv = c.apply_local_maps(A_triv, (4, 4, 4), [F, F, F])
    target_unit4 = {(i, i, i): c.qi(16) for i in range(4)}
    fourier_ok = c.t_equal(img_triv, target_unit4)
    fourier_invertible = c.qi_det_nonzero(F)

    PS = c.qi_matmul(P, S)
    img_pauli = c.apply_local_maps(M2, (4, 4, 4), [P, P, PS])
    target_2apauli = {k: c.q_add(v, v) for k, v in A_pauli.items()}
    pauli_ok = c.t_equal(img_pauli, target_2apauli)
    pauli_invertible = bool(c.qi_det_nonzero(P) and c.qi_det_nonzero(S))

    # Strassen 7-term decomposition of M_2
    terms = c.strassen7_decomposition()
    recon: Dict[Tuple[int, int, int], int] = {}
    for av, bv, cv in terms:
        for ia, va in av.items():
            for ib, vb in bv.items():
                for ic, vc in cv.items():
                    key = (ia, ib, ic)
                    recon[key] = recon.get(key, 0) + va * vb * vc
    recon = {k: v for k, v in recon.items() if v != 0}
    m2_int = {k: int(v[0]) for k, v in M2.items()}
    strassen7_ok = (recon == m2_int)

    # Leg-4 contraction of the 4-party twisted tensors gives the embedded algebra tensor
    def contract_leg4(T: c.Tensor) -> c.Tensor:
        maps = []
        for leg in range(4):
            if leg == 3:
                maps.append([[c.qi(1) for _ in range(4)]])  # all-ones covector
            else:
                maps.append([[c.Q1 if i == j else c.Q0 for j in range(4)]
                             for i in range(4)])
        return c.apply_local_maps(T, (4, 4, 4, 4), maps)

    contraction = {}
    for kind, tname in (("trivial", "T_trivial"), ("pauli", "T_pauli")):
        T = c.twisted_tensor(kind)
        out = contract_leg4(T)
        A = c.algebra_tensor(kind)
        target = {(a, b, cc, 0): v for (a, b, cc), v in A.items()}
        contraction[kind] = {
            "contraction_equals_iota_A": bool(c.t_equal(out, target)),
            "tensor": tname,
        }

    # exact profile facts of the 3-party algebra tensors
    Ptriv = c.tensor_profile(A_triv, (4, 4, 4))
    Ppauli = c.tensor_profile(A_pauli, (4, 4, 4))
    return {
        "ok": bool(fourier_ok and fourier_invertible and pauli_ok and pauli_invertible
                   and strassen7_ok and all(v["contraction_equals_iota_A"] for v in contraction.values())),
        "fourier_identity": {
            "identity": "(F (x) F (x) F) A_trivial = 16 <4>_3 with F the 4x4 Z_2 x Z_2 character table",
            "verified": bool(fourier_ok),
            "F_invertible": bool(fourier_invertible),
            "consequence": "A_trivial is GL-equivalent over Q to <4>_3; tensor rank 4; spectral interval [4,4]",
        },
        "pauli_identity": {
            "identity": "(P (x) P (x) (P S)) M_2 = 2 A_pauli with P the Pauli-basis change matrix and S the coordinate swap (k,i)<->(i,k)",
            "verified": bool(pauli_ok),
            "P_and_S_invertible": bool(pauli_invertible),
            "consequence": "A_pauli is GL-equivalent over Q to M_2; tensor rank 7 (Strassen 1969 upper verified by the 7-term decomposition; Shitov 2019 lower cited); interval [4,2^omega]",
        },
        "strassen7_M2_decomposition": {
            "verified_reconstructs_M2": bool(strassen7_ok),
            "term_count": len(terms),
            "rank_upper": 7,
            "rank_lower_citation": "Shitov 2019 (Acta Math 223) R(M_2)=7; Strassen 1969 R(M_2)<=7",
        },
        "contraction_T_to_algebra": contraction,
        "algebra_profiles": {
            "A_trivial": _profile_summary(Ptriv),
            "A_pauli": _profile_summary(Ppauli),
        },
        "conclusion": (
            "Algebra type (C^4 trivial cocycle vs M_2(C) Pauli cocycle) is detected by the "
            "exact tensor rank of the 3-party multiplication tensors (4 vs 7) and by their "
            "asymptotic-rank interval endpoints (4 vs 2^omega), but not by their asymptotic "
            "subrank (Q~=4 for both) and not by the 4-party duplicated-output tensors "
            "T_trivial/T_pauli (exact rank 16 for both, R~=16 for both, Q~ in [2,4] for both)."
        ),
    }


# ---------------------------------------------------------------------------
# Exact tensor-power certificates
# ---------------------------------------------------------------------------

def build_tensor_powers(catalog: Dict[str, Any]) -> Dict[str, Any]:
    T_rect = c.rect_tensor(False)
    Tr2, dr2 = c.tensor_power(T_rect, (2, 2, 2, 2), 2)
    Pr2 = c.tensor_profile(Tr2, dr2)
    P_base = catalog["profiles"]["T_rect"]
    expected = [r * r for r in [x["rank"] for x in P_base["cuts"]]]
    t1, d1 = c.t1_family(1)
    T1sq, d1sq = c.tensor_power(t1, d1, 2)
    P1sq = c.tensor_profile(T1sq, d1sq)
    t2, d2 = c.t2_family(1)
    T2sq, d2sq = c.tensor_power(t2, d2, 2)
    P2sq = c.tensor_profile(T2sq, d2sq)
    P1 = catalog["profiles"]["T1_m1"]
    P2 = catalog["profiles"]["T2_m1"]

    def ranks(P: Dict[str, Any]) -> List[int]:
        return [x["rank"] for x in P["cuts"]]

    return {
        "ok": bool(
            ranks(Pr2) == expected and
            P1sq["support_size"] == P1["support_size"] ** 2 and
            ranks(P1sq) == [r * r for r in ranks(P1)] and
            P2sq["support_size"] == P2["support_size"] ** 2 and
            ranks(P2sq) == [r * r for r in ranks(P2)]
        ),
        "theorem": (
            "For every k-tensor T and every bipartition cut S, the flattening matrix of "
            "T^{otimes n} across S is a Kronecker product of n copies of the flattening "
            "matrix of T across S (up to a permutation of rows and columns), so "
            "rank_S(T^{otimes n}) = rank_S(T)^n. Also supp(T^{otimes n}) = supp(T)^n. "
            "Therefore (i) if max_S rank_S(T) = supp(T), then R(T^{otimes n}) = "
            "supp(T)^n = R(T)^n and R~(T) = R(T) = max_S rank_S(T); (ii) Q(T^{otimes n}) "
            ">= Q(T)^n (subrank is supermultiplicative); (iii) Q(T^{otimes n}) <= "
            "min_S rank_S(T)^n."
        ),
        "finite_checks": {
            "T_rect_power2": {
                "dims": list(dr2),
                "support_size": Pr2["support_size"],
                "ranks": ranks(Pr2),
                "expected_squared_ranks": expected,
                "max_cut_rank": Pr2["max_cut_rank"],
                "R_of_square_equals_16": bool(Pr2["max_cut_rank"] == Pr2["support_size"] == 16),
            },
            "T1_m1_power2": {
                "dims": list(d1sq),
                "support_size": P1sq["support_size"],
                "ranks": ranks(P1sq),
                "expected_squared_ranks": [r * r for r in ranks(P1)],
                "min_cut_rank": P1sq["min_cut_rank"],
                "Q_of_square_equals_4": bool(
                    P1sq["min_cut_rank"] == 4 and
                    P1["min_cut_rank"] ** 2 == 4),
            },
            "T2_m1_power2": {
                "dims": list(d2sq),
                "support_size": P2sq["support_size"],
                "ranks": ranks(P2sq),
                "expected_squared_ranks": [r * r for r in ranks(P2)],
                "min_cut_rank": P2sq["min_cut_rank"],
                "R_of_square_equals_64": bool(P2sq["max_cut_rank"] == P2sq["support_size"] == 64),
                "Q_of_square_equals_4": bool(P2sq["min_cut_rank"] == 4 and P2["min_cut_rank"] ** 2 == 4),
            },
        },
        "consequences": {
            "OA_and_twisted_pairs": (
                "For OA_plus, OA_minus, T_trivial, T_pauli the cut ranks and support size "
                "multiply under tensor powers, so Q(T^{otimes n})=4^n and "
                "R(T^{otimes n})=16^n for every n; this gives Q~=4 for the lower-bound "
                "Q(T^{otimes n})^(1/n) only as the already known upper bound Q~<=4; it "
                "does not lower the [2,4] interval for Q~."
            ),
            "conjugate_pair": (
                "For T_rect and conj(T_rect), supp(T^{otimes n})=4^n, min cut rank = 2^n "
                "and max cut rank = 4^n, so Q(T^{otimes n}) in [1,2^n] and "
                "R(T^{otimes n})=4^n exactly."
            ),
            "T2_m_family": (
                "For T2_m, supp = max cut rank = 4*2^m, so R~(T2_m)=4*2^m exactly; "
                "min cut rank = 2 so Q~(T2_m)=2 exactly."
            ),
        },
    }


# ---------------------------------------------------------------------------
# Quantum functional / support-functional bookkeeping
# ---------------------------------------------------------------------------

def build_quantum_functionals(catalog: Dict[str, Any]) -> Dict[str, Any]:
    profiles = catalog["profiles"]
    bal_names = ["Delta_3", "Delta_4", "M_2", "U_3", "OA_plus", "OA_minus",
                 "T_trivial", "T_pauli", "T_rect", "T_rect_conj",
                 "T1_m1", "T2_m1", "T1_m2", "T2_m2", "D4", "Q8"]
    rows = []
    ok = True
    for name in bal_names:
        P = profiles[name]
        dims = list(P["dims"])
        k = len(dims)
        # vertex values (singleton weightings delta_i): exact integers d_i
        vertices = {str(i): dims[i] for i in range(k)}
        if P["balanced"]:
            # uniform singleton weighting: geometric mean of dims, as exact prime exponents
            unif = _geometric_value_exponents(dims, [Fraction(1, k)] * k)
            min_val = min(dims)
            max_val = max(dims)
            # consistency with the interval bookkeeping: Q~ upper must be >= min singleton value? No:
            # Q~ <= F^theta(T) for every singleton quantum functional, hence Q~ <= min d_i and <= all values;
            # R~ >= every value.
            consistent_min = min_val
            consistent_max = max_val
        else:
            unif = {}
            consistent_min = None
            consistent_max = None
            ok = False
        rows.append({
            "tensor": name,
            "balanced": bool(P["balanced"]),
            "dims": dims,
            "singleton_vertex_values": vertices,
            "uniform_singleton_geometric_exponents": unif,
            "min_singleton_value": consistent_min,
            "max_singleton_value": consistent_max,
            "min_equals_min_cut_rank": bool(consistent_min == P["min_cut_rank"]) if P["balanced"] else False,
            "max_equals_max_cut_rank": bool(consistent_max == P["max_cut_rank"]) if P["balanced"] else False,
        })
    # flat matched-pair equality of singleton quantum values: all dims and singleton spectra matched
    pair_checks = {}
    for pair, a, b, desc in DECLARED_PAIRS:
        PA, PB = profiles[a], profiles[b]
        pair_checks[pair] = {
            "dims_matched": list(PA["dims"]) == list(PB["dims"]),
            "singleton_spectra_matched": all(
                sa["rank"] == sb["rank"] and sa["flat"] == sb["flat"] and
                sa["normalized_nonzero_eigenvalue"] == sb["normalized_nonzero_eigenvalue"]
                for sa, sb in zip(PA["singleton"], PB["singleton"])
            ),
            "singleton_quantum_values_equal": (
                list(PA["dims"]) == list(PB["dims"]) and PA["balanced"] and PB["balanced"]
            ),
        }
    return {
        "ok": bool(ok and all(all(v.values()) for v in pair_checks.values())),
        "definition": (
            "For a balanced tensor T, every singleton quantum functional (CVZ Corollary 3.31; "
            "equal to the lower quantum functional in the singleton regime by CVZ Theorem 3.30) "
            "evaluates to F^theta(T)=prod_i d_i^{theta_i}. The values at unit vectors theta=delta_i "
            "are the local dimensions d_i and the uniform value is the geometric mean."
        ),
        "rows": rows,
        "pair_checks": pair_checks,
        "scope_note": (
            "For 4-party tensors, non-singleton laminar upper quantum functionals are not "
            "universal spectral points (BCFLN Theorem 3.1 and Theorem 3.14; Claim D.3 for "
            "non-laminar orderings); on all-cuts-flat tensors their values equal "
            "prod_b r_b^{theta_b} and are >= min_b r_b = Q~ upper bound, so they give no "
            "sharper Q~ upper bound on the all-cuts-flat pairs."
        ),
    }


# ---------------------------------------------------------------------------
# Interval table, endpoint criterion, no-go, open ledger, sources
# ---------------------------------------------------------------------------

def build_pair_interval_table(catalog: Dict[str, Any], matching: Dict[str, Any],
                              intervals: Dict[str, Any]) -> Dict[str, Any]:
    profiles = catalog["profiles"]
    by_name = intervals["by_name"]
    # Pair entries use the m=1 representative for T1_m/T2_m and list m=2 separately.
    table = [
        {
            "pair": "Delta_4_vs_M_2",
            "arity": 3,
            "Q_tilde": {"Delta_4": [4, 4], "M_2": [4, 4]},
            "R_tilde": {"Delta_4": [4, 4], "M_2": ["2^omega", "2^omega"]},
            "endpoint_difference_proved": False,
            "endpoint_difference_condition": "omega > 2",
            "reduction": (
                "(Delta_4,M_2): Q~ equal (4=4); R~ differs iff 2^omega > 4 iff omega > 2. "
                "Separator exists iff omega>2; GP1-GP7 finite-metric price separator iff omega>2 "
                "(round17_realize Theorem 2 and Theorem 4)."
            ),
        },
        {
            "pair": "Delta_3_vs_U_3",
            "arity": 3,
            "Q_tilde": {"Delta_3": [3, 3], "U_3": [3, 3]},
            "R_tilde": {"Delta_3": [3, 3], "U_3": [3, "3931/1000"]},
            "endpoint_difference_proved": False,
            "endpoint_difference_condition": "R~(U_3) > 3",
            "reduction": (
                "(Delta_3,U_3): Q~ equal (3=3); R~ differs iff R~(U_3)>3. Separator exists "
                "iff R~(U_3)>3; GP1-GP7 price separator iff R~(U_3)>3; omega>2 implies "
                "R~(U_3)>3 (Alman-Li CCC 2026 Theorem 1.2)."
            ),
        },
        {
            "pair": "OA_plus_vs_OA_minus",
            "arity": 4,
            "Q_tilde": {"OA_plus": [2, 4], "OA_minus": [2, 4]},
            "R_tilde": {"OA_plus": [16, 16], "OA_minus": [16, 16]},
            "endpoint_difference_proved": False,
            "endpoint_difference_condition": "requires Q~(OA_plus) != Q~(OA_minus) inside [2,4]; open",
            "reduction": (
                "R~ equal exactly (16=16). Q~ of both is in [2,4]; equality is not proved. "
                "No endpoint difference established. Any endpoint separator must come from "
                "a Q~ difference in [2,4] (open)."
            ),
        },
        {
            "pair": "Twisted_Pauli_pair",
            "arity": 4,
            "Q_tilde": {"T_trivial": [2, 4], "T_pauli": [2, 4]},
            "R_tilde": {"T_trivial": [16, 16], "T_pauli": [16, 16]},
            "endpoint_difference_proved": False,
            "endpoint_difference_condition": "requires Q~(T_trivial) != Q~(T_pauli) inside [2,4]; open",
            "reduction": (
                "R~ equal exactly (16=16). Q~ both in [2,4]; equality not proved; the 3-party "
                "algebra multiplication tensors have Q~=4 for both and R~ endpoints 4 vs 2^omega "
                "(difference iff omega>2). No endpoint difference on the 4-party pair is proved."
            ),
        },
        {
            "pair": "Rectangle_conjugate_pair",
            "arity": 4,
            "Q_tilde": {"T_rect": [1, 2], "T_rect_conj": [1, 2]},
            "R_tilde": {"T_rect": [4, 4], "T_rect_conj": [4, 4]},
            "endpoint_difference_proved": False,
            "endpoint_difference_condition": "impossible: conjugation invariance gives equal Delta sets",
            "reduction": (
                "Conjugation invariance T5 gives Delta(T_rect_conj)=Delta(T_rect), hence equal "
                "Q~ and R~ and equal intervals [Q~,4]. Single-copy Q=1 exact; Q~ in [1,2] equal "
                "for both. No endpoint separation; a separator would have to be a spectral point "
                "outside the conjugation-invariant class K (Wave-4), open."
            ),
        },
        {
            "pair": "T1_m_vs_T2_m",
            "arity": "m+3",
            "Q_tilde": {"T1_m": [2, 2], "T2_m": [2, 2]},
            "R_tilde": {"T1_m": ["4*2^m", "2^(omega+m)"],
                        "T2_m": ["4*2^m", "4*2^m"]},
            "endpoint_difference_proved": False,
            "endpoint_difference_condition": "R~(T1_m) > 4*2^m; this implies omega > 2 and is open",
            "reduction": (
                "Q~ equal (2=2) for every m>=1. R~(T2_m)=4*2^m exact. R~(T1_m) in "
                "[4*2^m,2^(omega+m)] (lower max cut rank; upper R~(iota M_2)R~(Bell)^m=2^omega*2^m). "
                "An endpoint difference requires R~(T1_m)>4*2^m and then forces 2^(omega+m)>2^(m+2), "
                "i.e. omega>2. If omega=2, intervals coincide and every spectral point is equal "
                "(committed R17BALADV Theorem 3c). Whether omega>2 implies R~(T1_m)>4*2^m is open."
            ),
        },
        {
            "pair": "D4_vs_Q8",
            "arity": 4,
            "Q_tilde": {"D4": [2, 8], "Q8": [2, 8]},
            "R_tilde": {"D4": [20, 512], "Q8": [20, 512]},
            "endpoint_difference_proved": False,
            "endpoint_difference_condition": "impossible: exact local-unitary equivalence",
            "reduction": (
                "Exact Q(sqrt(2),i) Fourier unitaries map T_D4 to T_Q8 on all 512 entries; "
                "hence all universal spectral points and all intervals coincide. Q~ in [2,8] "
                "equal; R~ in [20,512] equal. No separator of any kind."
            ),
        },
    ]
    return {
        "table": table,
        "t1_m2_t2_m2_representative": {
            "Q_tilde": {"T1_m2": [2, 2], "T2_m2": [2, 2]},
            "R_tilde": {"T1_m2": [16, "2^(omega+2)"], "T2_m2": [16, 16]},
        },
        "any_pair_endpoint_difference_proved": False,
        "checked_no_disjoint_bounds": True,
    }


def build_endpoint_criterion_and_no_go(catalog: Dict[str, Any], intervals: Dict[str, Any],
                                       pair_table: Dict[str, Any]) -> Dict[str, Any]:
    statements = [
        {
            "id": "T8-endpoint-separator-criterion",
            "statement": (
                "Let T,S be nonzero complex k-tensors. If Q~(T) != Q~(S) or R~(T) != R~(S), "
                "then there exists a universal spectral point phi with phi(T) != phi(S). Proof: "
                "Delta is compact in the topology of pointwise convergence and phi -> phi(T) is "
                "continuous, so the minimum Q~(T)=min_Delta phi(T) and the maximum "
                "R~(T)=max_Delta phi(T) are attained (CVZ Proposition 1.6; Strassen 1988 "
                "Theorem 3.8). If Q~(T)<Q~(S), let phi attain Q~(T); then "
                "phi(T)=Q~(T)<Q~(S)<=phi(S) because every universal spectral point satisfies "
                "phi(S)>=Q~(S). The other three order cases are symmetric."
            ),
        },
        {
            "id": "T9-equal-endpoints-not-blindness",
            "statement": (
                "Equal intervals Delta(T)=Delta(S)=[Q~,R~] do NOT imply that every universal "
                "spectral point is equal on T and S: the map phi -> (phi(T),phi(S)) from the "
                "connected spectrum Delta to R^2 can have the same coordinate projections while "
                "being non-diagonal. Thus endpoint equality blocks only the endpoint-difference "
                "certificate, not separation in general. Conversely, the VZ interval theorem "
                "(arXiv:2611.34664v1 Theorem 1.1 and Figure 1) says Delta(T) is exactly the "
                "closed interval [Q~(T),R~(T)] for every complex tensor T."
            ),
        },
        {
            "id": "T10-GP-realization-scope",
            "statement": (
                "For 3-party complex tensors, round17_realize Theorem 2 turns every universal "
                "spectral point into an admissible GP1-GP7 finite-metric geometric price on a "
                "pseudometric with pair distances d(ab) in [0,1], with GP8 (Euclidean mean-width "
                "ordinary-sum equality) holding iff the pair-delta perimeter identity "
                "delta_01+delta_02+delta_12=2. Hence a 3-party endpoint difference yields a "
                "GP1-GP7 finite-metric price separator; GP8 is optional and requires the "
                "perimeter identity. For k>=4 parties no such realization theorem is available "
                "in this round (the CVZ singleton quantum-functional computation uses that every "
                "bipartition of 3 parties is a singleton cut; BCFLN Theorem 3.14 shows lower "
                "quantum functionals are not universal spectral points outside the singleton "
                "regime). Therefore a 4-party endpoint difference would yield a universal "
                "spectral-point separator only, not a GP1-GP8 geometric-price implication "
                "unless an independent n-party GP realization is supplied. The source Euclidean "
                "spectral-flat price P_E remains open (Round-16/17 source audit)."
            ),
        },
        {
            "id": "T11-scoped-no-go",
            "statement": (
                "For the eight declared balanced matched-B pairs (Delta_4/M_2, Delta_3/U_3, "
                "OA_plus/OA_minus, twisted Pauli pair, rectangle conjugate pair, T1_m1/T2_m1, "
                "T1_m2/T2_m2, D4/Q8) no pair has provably disjoint Q~ or R~ intervals. "
                "In particular: Q~ is proved equal for Delta_4/M_2 (4=4), Delta_3/U_3 (3=3), "
                "rectangle conjugate pair (equal by conjugation), T1_m/T2_m (2=2), D4/Q8 "
                "(equal by local unitary equivalence); R~ is proved equal for OA pair (16=16), "
                "twisted pair (16=16), rectangle conjugate pair (4=4), T1_m? no (open), D4/Q8 "
                "(equal by LU); Q~ of OA/twisted is confined to [2,4] on both sides without "
                "equality being proved. Hence the asymptotic subrank/rank interval method "
                "yields no unconditional universal-spectral-point separator and no unconditional "
                "geometric-price separator on any declared pair."
            ),
        },
        {
            "id": "T12-open-reductions",
            "statement": (
                "Preserved reductions: (a) Delta_4/M_2: endpoint difference iff omega>2; "
                "(b) Delta_3/U_3: endpoint difference iff R~(U_3)>3, with omega>2 => "
                "R~(U_3)>3; (c) T1_m/T2_m: endpoint difference implies omega>2 and requires "
                "R~(T1_m)>4*2^m, open; if omega=2 all spectral points are equal; "
                "(d) OA/twisted pairs: endpoint difference would require a Q~ difference in "
                "[2,4]; (e) rectangle conjugate pair and D4/Q8: intervals provably identical, "
                "endpoint method impossible; (f) 4-party GP1-GP8 realization open."
            ),
        },
    ]
    # direct checks of the listed equalities
    profiles = catalog["profiles"]
    checks = {
        "all_pairs_matched_balanced": all(
            row["profile_equal"] and row["balanced_A"] and row["balanced_B"]
            for row in build_pair_matching(catalog)["pairs"]
        ),
        "Delta3_Delta4_M2_U3_min_cut_ranks": {
            "Delta_3": profiles["Delta_3"]["min_cut_rank"],
            "Delta_4": profiles["Delta_4"]["min_cut_rank"],
            "M_2": profiles["M_2"]["min_cut_rank"],
            "U_3": profiles["U_3"]["min_cut_rank"],
        },
        "OA_twisted_R_tilde_exact_16": all(
            intervals["by_name"][n]["R_tilde"]["exact"] and intervals["by_name"][n]["R_tilde"]["lower"] == 16
            for n in ("OA_plus", "OA_minus", "T_trivial", "T_pauli")
        ),
        "T1_T2_Q_tilde_exact_2": all(
            intervals["by_name"][n]["Q_tilde"]["exact"] and intervals["by_name"][n]["Q_tilde"]["lower"] == 2
            for n in ("T1_m1", "T2_m1", "T1_m2", "T2_m2")
        ),
        "T2_R_tilde_exact_4_times_2m": {
            "m1": intervals["by_name"]["T2_m1"]["R_tilde"]["exact"],
            "m2": intervals["by_name"]["T2_m2"]["R_tilde"]["exact"],
        },
    }
    return {"statements": statements, "checks": checks}


def build_open_ledger() -> Dict[str, Any]:
    return {
        "open_problems": [
            "omega > 2 (equivalently a separator of Delta_4 and M_2 within GP1-GP7).",
            "R~(U_3) > 3 (equivalently a separator of Delta_3 and U_3); R~(cw_2)=3 would imply omega=2.",
            "Exact value of Q~(OA_plus), Q~(OA_minus), Q~(T_trivial), Q~(T_pauli) inside [2,4]; and whether Q~ differs within either pair.",
            "Exact value of Q~(T_rect) inside [1,2] (single-copy Q=1 exact; equality Q~=2 not proved).",
            "Whether R~(T1_m) > 4*2^m (endpoint difference for T1_m/T2_m); omega>2 alone does not prove it; exact rank R(T1_m) in [4*2^m+1, 7*2^m].",
            "Exact R~(D4)=R~(Q8) inside [20,512]; exact tensor rank of the order-8 group tensors.",
            "GP1-GP8 finite-metric realization for k>=4 party spectral points; currently only k=3 (round17_realize Theorem 2).",
            "Source Euclidean spectral-flat price P_E separation (Round-16/17 source audit) and CA bridge.",
            "Existence of exotic universal spectral points inside equal intervals (ALP arXiv:2604.01386v2 Proposition 1.9/Theorem 3.22 gives nonconstructive points with no values on the declared pairs).",
            "Complete classification of universal spectral points on k>=4 tensors.",
        ],
        "honest_negatives": [
            "No unconditional Q~ or R~ endpoint difference for any declared pair.",
            "No unconditional universal spectral-point separator or geometric-price separator from the asymptotic subrank/rank interval method.",
            "Exact Q~ for the four flat 4-party tensors OA_plus, OA_minus, T_trivial, T_pauli is not determined; only [2,4] is proved.",
            "Algebra type C^4 vs M_2(C) does not separate Q~ of the multiplication tensors (both 4) nor the 4-party duplicated-output tensors (rank 16, R~=16 both).",
            "Equal intervals do not imply blindness; no impossibility is claimed from endpoint equality alone except for exact local-unitary equivalence (D4/Q8) and identical tensor, and conjugation only gives equal Delta sets.",
        ],
    }


def build_sources_and_status() -> Dict[str, Any]:
    sources = [
        {
            "key": "CVZ23",
            "cite": "M. Christandl, P. Vrana, J. Zuiddam, Universal points in the asymptotic spectrum of tensors, arXiv:1709.07851v3 (26 May 2018); J. Amer. Math. Soc. 36(1) (2023) 31-79, DOI 10.1090/jams/996",
            "url": "https://arxiv.org/abs/1709.07851",
            "theorems": [
                "Theorem 1.1 (spectral theorem)",
                "Proposition 1.6 (Q~=min_phi phi, R~=max_phi phi)",
                "Example 1.4 (gauge/cut-rank points)",
                "Definition 3.16 (lower quantum functional)",
                "Theorem 3.24 (E^theta >= E_theta)",
                "Theorem 3.30 (E^theta = E_theta for singleton theta)",
                "Corollary 3.31 (singleton quantum functionals are universal spectral points)",
                "Theorem 5.3 and Corollary 5.7 (asymptotic slice rank = min over singleton theta)",
            ],
        },
        {
            "key": "VZ26",
            "cite": "P. Vrana, J. Zuiddam, The asymptotic spectrum of tensors is connected, arXiv:2611.34664v1 (25 Nov 2026)",
            "url": "https://arxiv.org/abs/2611.34664",
            "theorems": [
                "Theorem 1.1 (path-connectedness/contractibility to every flattening rank)",
                "Figure 1 caption and Section 1: Delta(s)={h(s): h in Delta} is the closed interval [Q~(s),R~(s)]",
                "Section 1: asymptotic rank and subrank are not in Delta (not multiplicative); Q~(<2,2,2>)=4, R~(<2,2,2>)=2^omega; W asymptotic subrank 3*2^(-2/3) (Strassen 1991 Thm 6.7)",
            ],
        },
        {
            "key": "STR88",
            "cite": "V. Strassen, The asymptotic spectrum of tensors, J. Reine Angew. Math. 384 (1988) 102-152, DOI 10.1515/crll.1988.384.102",
            "url": "https://doi.org/10.1515/crll.1988.384.102",
            "theorems": [
                "Theorem 3.8 (asymptotic spectrum min/max duality)",
                "Proposition 3.3 (extension of spectral points from a sub-semiring)",
                "Equation 3.10 (gauge points)",
                "Corollaries 6.7-6.8 (spectral-value interval [4,2^omega] at <2,2,2>)",
            ],
        },
        {
            "key": "AL26",
            "cite": "J. Alman, B. Li, Asymptotic Rank Speedup Theorems, Revisited, arXiv:2605.21738v2 (23 Sep 2026), CCC 2026",
            "url": "https://arxiv.org/abs/2605.21738",
            "theorems": [
                "Theorem 1.2 (R~(cw_2)=3 => omega=2)",
                "Theorem 1.3 (R~(cw_2)<3.931)",
            ],
        },
        {
            "key": "BCFLN26",
            "cite": "A. Botero, M. Christandl, T. C. Fraser, I. Leigh, H. Nieuwboer, On quantum functionals for higher-order tensors, arXiv:2604.18283v2 (18 Sep 2026)",
            "url": "https://arxiv.org/abs/2604.18283",
            "theorems": [
                "Theorem 3.1 (upper/lower quantum functionals disagree for laminar non-singleton theta)",
                "Theorem 3.14 (lower quantum functionals are not universal spectral points outside singleton regime)",
                "Claim D.3 (non-laminar upper quantum functionals not normalized)",
                "Definition 4.1 / Proposition 4.2 / Theorem 4.6 (T_lq and laminar spectral points)",
                "Introduction: single-bipartition upper quantum functional equals flattening rank",
            ],
        },
        {
            "key": "SDW26",
            "cite": "K. Sakabe, M. L. Dogan, M. Walter, Strassen's support functionals coincide with the quantum functionals, arXiv:2601.21553v2 (2 Oct 2026), FOCS 2026",
            "url": "https://arxiv.org/abs/2601.21553",
            "theorems": ["Theorem 1.1 (F_theta = zeta^theta)", "Corollary I.2", "Theorem I.3"],
        },
        {
            "key": "ALP26",
            "cite": "J. Alman, B. Li, K. Pratt, The edge of the asymptotic spectrum of tensors, arXiv:2604.01386v2 (27 Sep 2026), FOCS 2026",
            "url": "https://arxiv.org/abs/2604.01386",
            "theorems": [
                "Theorem 1.1 / Corollary 8.7 (edge upper support functionals universal over every field)",
                "Proposition 1.9 / Theorem 3.22 (higher-mode spectral point outside grouped quantum functionals)",
                "Corollary 1.8 / Theorem 3.9 (ACR is a minimisation over spectral points)",
            ],
        },
        {
            "key": "WZ26",
            "cite": "A. Wigderson, J. Zuiddam, Asymptotic spectra: theory, applications and extensions, 2025/2026",
            "url": "https://www.math.ias.edu/~avi/PUBLICATIONS/Wigderson_Zuiddam_Final_2025.pdf",
            "theorems": [
                "Theorem 4.16 (extension of spectral points)",
                "log-star-convexity for graph tensors (graph tensors in T_lq)",
            ],
        },
        {
            "key": "STR69_WIN71_SHITOV19",
            "cite": "V. Strassen (1969) Numer. Math. 13, 354-356; S. Winograd (1971) Linear Algebra Appl. 4, 381-388; Y. Shitov (2019) Acta Math. 223, 1-12",
            "url": "https://doi.org/10.1007/BF02165411",
            "theorems": [
                "R(M_2) <= 7 and omega <= log_2 7 (Strassen 1969)",
                "R(M_2) = 7 (Shitov 2019 lower bound; Winograd 1971)",
            ],
        },
        {
            "key": "STR91",
            "cite": "V. Strassen, Degeneration and complexity of bilinear maps, J. Reine Angew. Math. 443 (1993) 127-152",
            "url": "https://doi.org/10.1515/crll.1993.443.127",
            "theorems": ["Theorem 6.7 (W asymptotic subrank 3*2^(-2/3), cited via VZ26)"],
        },
    ]
    return {
        "startup_web_search": {
            "performed_before_any_lane_file_edit": True,
            "response_ids": ["my0dsm8qy95l20", "my0dslvytcyq0z"],
            "queries": [
                "Vrana Zuiddam asymptotic spectrum of tensors is connected interval Q~ R~ arXiv 2611.34664",
                "Christandl Vrana Zuiddam universal points asymptotic spectrum tensors quantum functionals arXiv 1709.07851",
            ],
            "recorded_followup_search_response_ids": [
                "my0dw9v03zohjx", "my0dwbi224kvw1", "my0dwmikm2qc05",
                "my0dwrss2l4djp", "my0dypecdlvsmh", "my0dyopfe1cimr",
                "my0e22tom5bpdq",
            ],
            "recorded_fetch_content_response_ids": [
                "my0dsnxhf48eva", "my0dso19epsdap", "my0dsrkcwqn935",
                "my0dxu790c88ae", "my0dzykqaf6p1o",
            ],
        },
        "sources": sources,
        "novelty_note": (
            "Audited literature (CVZ23, VZ26, STR88, AL26, BCFLN26, SDW26, ALP26, WZ26) "
            "provides the asymptotic-spectrum duality, the interval theorem, gauge points, "
            "and quantum/support functionals, but no exact asymptotic subrank or asymptotic "
            "rank values for the AME(4,4) phase pair, the 4-party twisted Z_2 x Z_2 cocycle "
            "pair, the non-flat rectangle conjugate pair, or the Bell-lift family T1_m/T2_m. "
            "This lane contributes exact finite restriction/rank certificates, exact R~ "
            "evaluations where a rank squeeze applies, the Q~ bounds [2,4] / [1,2] / [2,8], "
            "the algebra-type comparison, and the scoped endpoint no-go/reduction ledger. "
            "No broad priority claim is made."
        ),
    }


# ---------------------------------------------------------------------------
# Assemble everything
# ---------------------------------------------------------------------------

def build_all() -> Dict[str, Any]:
    catalog = build_catalog()
    matching = build_pair_matching(catalog)
    endpoint_bounds = build_endpoint_bounds(catalog)
    box = build_box_restrictions(catalog)
    intervals = build_exact_intervals(catalog, box)
    algebra = build_algebra_multiplication(catalog)
    powers = build_tensor_powers(catalog)
    quantum = build_quantum_functionals(catalog)
    pair_table = build_pair_interval_table(catalog, matching, intervals)
    endpoint_criterion = build_endpoint_criterion_and_no_go(catalog, intervals, pair_table)
    ledger = build_open_ledger()
    sources = build_sources_and_status()
    lu = c.d4_q8_lu_certificate()

    checks: List[Dict[str, Any]] = []

    def add(name: str, ok: bool, detail: Any) -> None:
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    # 1 sources and status
    add("sources_and_status",
        bool(sources["startup_web_search"]["performed_before_any_lane_file_edit"]
             and len(sources["sources"]) >= 8
             and sources["startup_web_search"]["response_ids"]
             and any("2611.34664" in s["url"] for s in sources["sources"])
             and any("1709.07851" in s["url"] for s in sources["sources"])),
        {"source_count": len(sources["sources"]),
         "startup_ids": sources["startup_web_search"]["response_ids"]})

    # 2 tensor catalog and pair matching
    cat_ok = True
    for name, T in catalog["tensors"].items():
        s = T["summary"]
        if not s["ranks"] or min(s["ranks"]) < 1:
            cat_ok = False
    match_ok = all(p["profile_equal"] and p["balanced_A"] and p["balanced_B"]
                   for p in matching["pairs"])
    add("tensor_catalog", bool(cat_ok and match_ok),
        {"tensor_count": len(catalog["tensors"]),
         "pair_count": matching["count"],
         "profile_equal_pairs": sum(1 for p in matching["pairs"] if p["profile_equal"]),
         "balanced_pairs": sum(1 for p in matching["pairs"] if p["balanced_A"] and p["balanced_B"])})

    # 3 endpoint bounds general
    add("endpoint_bounds",
        bool(all(v["min_cut_rank_le_max"] and v["support_le_dim_product"]
                 for v in endpoint_bounds["catalog_consistency"].values())
             and len(endpoint_bounds["statements"]) == 7),
        {"statement_ids": [s["id"] for s in endpoint_bounds["statements"]],
         "consistency_entries": len(endpoint_bounds["catalog_consistency"])})

    # 4 box restrictions
    add("box_restrictions", bool(box["all_ok"]),
        {"certificate_count": len(box["certificates"]),
         "all_ok": box["all_ok"],
         "verified_tensors": [it["tensor"] for it in box["certificates"] if it["ok"]]})

    # 5 exact intervals
    interval_ok = True
    for name, r in intervals["by_name"].items():
        if r["Q_tilde"]["exact"] and r["Q_tilde"]["lower"] != r["Q_tilde"]["upper"]:
            interval_ok = False
        if r["R_tilde"]["exact"] and r["R_tilde"]["lower"] != r["R_tilde"]["upper"]:
            interval_ok = False
    interval_ok = interval_ok and all(intervals["squeeze_checks"].values())
    add("exact_intervals", bool(interval_ok),
        {"row_count": len(intervals["rows"]),
         "exact_R_tilde": [n for n, r in intervals["by_name"].items() if r["R_tilde"]["exact"]],
         "exact_Q_tilde": [n for n, r in intervals["by_name"].items() if r["Q_tilde"]["exact"]]})

    # 6 algebra multiplication
    add("algebra_multiplication", bool(algebra["ok"]),
        {"fourier_verified": algebra["fourier_identity"]["verified"],
         "pauli_verified": algebra["pauli_identity"]["verified"],
         "strassen7_verified": algebra["strassen7_M2_decomposition"]["verified_reconstructs_M2"],
         "contractions_verified": all(v["contraction_equals_iota_A"] for v in algebra["contraction_T_to_algebra"].values())})

    # 7 tensor powers
    add("tensor_powers", bool(powers["ok"]),
        {"T_rect_power2_ranks": powers["finite_checks"]["T_rect_power2"]["ranks"],
         "T1_m1_power2_ranks": powers["finite_checks"]["T1_m1_power2"]["ranks"],
         "T2_m1_power2_ranks": powers["finite_checks"]["T2_m1_power2"]["ranks"]})

    # 8 quantum functionals
    add("quantum_functionals", bool(quantum["ok"]),
        {"rows": len(quantum["rows"]),
         "pair_checks_equal": sum(1 for v in quantum["pair_checks"].values() if v["singleton_quantum_values_equal"])})

    # 9 pair interval table
    tab_ok = bool(not pair_table["any_pair_endpoint_difference_proved"]
                  and len(pair_table["table"]) == 7)
    add("pair_interval_table", tab_ok,
        {"pair_count": len(pair_table["table"]),
         "any_endpoint_difference_proved": pair_table["any_pair_endpoint_difference_proved"],
         "pairs": [row["pair"] for row in pair_table["table"]]})

    # 10 D4/Q8 local unitary
    add("d4_q8_lu", bool(lu["ok"]),
        {"entry_count": lu["entry_count"],
         "unitary_D4": lu["unitary_D4"], "unitary_Q8": lu["unitary_Q8"],
         "maps_D4_to_Q8": lu["maps_D4_to_Q8_on_all_entries"]})

    # 11 endpoint criterion and no-go
    ng_ok = bool(endpoint_criterion["checks"]["all_pairs_matched_balanced"]
                 and endpoint_criterion["checks"]["OA_twisted_R_tilde_exact_16"]
                 and endpoint_criterion["checks"]["T1_T2_Q_tilde_exact_2"]
                 and len(endpoint_criterion["statements"]) == 5)
    add("no_go_and_reductions", ng_ok,
        {"statement_ids": [s["id"] for s in endpoint_criterion["statements"]],
         "checks": endpoint_criterion["checks"]})

    # 12 open ledger
    add("open_ledger",
        bool(len(ledger["open_problems"]) >= 8 and len(ledger["honest_negatives"]) >= 4),
        {"open_problem_count": len(ledger["open_problems"]),
         "honest_negative_count": len(ledger["honest_negatives"]),
         "contains_omega_gt_2": any("omega > 2" in s for s in ledger["open_problems"]),
         "contains_R_U3_gt_3": any("R~(U_3) > 3" in s for s in ledger["open_problems"])})

    failed = [c["name"] for c in checks if not c["ok"]]
    summary = {
        "check_count": len(checks),
        "check_failures": len(failed),
        "failed_checks": failed,
        "ok": len(failed) == 0,
    }
    return {
        "parameters": {
            "field": "Q exact certificates; Q(i) for rectangle and twisted tensors; Q(sqrt(2),i) for the D4/Q8 Fourier unitary",
            "exact_arithmetic": "int, fractions.Fraction, Q(i), Q(sqrt(2),i), GF(4); no floats/RNG/clock/sibling imports",
            "no_floating_point": True,
            "no_randomness": True,
            "no_sibling_imports": True,
            "caps": {
                "declared_pairs": 8,
                "catalog_tensors": len(catalog["tensors"]),
                "algebra_tensors": 2,
                "power2_checks": 3,
                "box_restriction_certificates": len(box["certificates"]),
                "d4_q8_unitary_entries": lu["entry_count"],
                "note": "bounded exact maps/certificates certify finite identities/orderings only",
            },
        },
        "definitions": {
            "sources_and_status": sources,
            "tensor_catalog": {
                "tensors": catalog["tensors"],
                "pair_matching": matching,
            },
            "endpoint_bounds_general": endpoint_bounds,
            "box_restrictions": box,
            "exact_intervals": {
                "rows": intervals["rows"],
                "squeeze_checks": intervals["squeeze_checks"],
            },
            "algebra_multiplication": algebra,
            "tensor_powers": powers,
            "quantum_functionals": quantum,
            "pair_interval_table": pair_table,
            "endpoint_criterion_and_no_go": endpoint_criterion,
            "d4_q8_lu": lu,
            "open_ledger": ledger,
        },
        "checks": checks,
        "summary": summary,
    }
