r"""Exact rank/border/asymptotic rank certificates and decompositions at t=1.

Conventions:
- exact rank R(T), border rank \underline{R}(T), asymptotic rank R_asy(T).
- Known established 2x2 matrix multiplication facts used here (to be pinned by
  the source lane): rank(<2,2,2>) = 7 (Strassen upper bound; Winograd lower
  bound) and border rank(<2,2,2>) = 7.  Our local checks verify the explicit
  7-term decomposition, the 4-term diagonal decomposition, and all flattening
  ranks; they do not reprove the external rank-7 lower bound.
- asymptotic rank of <2,2,2> is 2^omega by definition of the matrix
  multiplication exponent omega (omega = log2 R_asy(<2,2,2>)).
"""

from fractions import Fraction
from typing import Dict, List, Tuple

from .tensors import Tensor3, flattening_rank_q


def diag_tensor(d: int) -> Tensor3:
    """Three-party diagonal tensor sum_{j=0}^{d-1} |j,j,j> (basis states 0..d-1)."""
    return {(j, j, j): Fraction(1) for j in range(d)}


def matmul2_tensor() -> Tensor3:
    """<2,2,2>: basis at A=(i,j), B=(j,k), C=(k,i), entry 1 iff indices match."""
    T: Tensor3 = {}
    for i in range(2):
        for j in range(2):
            for k in range(2):
                T[((i, j), (j, k), (k, i))] = Fraction(1)
    return T


def reconstruct_rank_terms(terms) -> Tensor3:
    """Sum of rank-1 terms; each term is (a_vec, b_vec, c_vec) dicts."""
    out: Tensor3 = {}
    for av, bv, cv in terms:
        for a, ca in av.items():
            for b, cb in bv.items():
                for c, cc in cv.items():
                    key = (a, b, c)
                    out[key] = out.get(key, Fraction(0)) + ca * cb * cc
    return {k: v for k, v in out.items() if v != 0}


def strassen_rank7_terms() -> List[Tuple[Dict, Dict, Dict]]:
    """Exact 7-term Strassen decomposition of <2,2,2>.

    A basis (i,j) holds a_ij, B basis (j,k) holds b_jk, C basis (k,i) holds
    c_ki (so c_{i,k} is the entry (i,k) of A*B).
    """
    a_vecs = [
        {(0, 0): 1, (1, 1): 1},   # M1
        {(1, 0): 1, (1, 1): 1},   # M2
        {(0, 0): 1},              # M3
        {(1, 1): 1},              # M4
        {(0, 0): 1, (0, 1): 1},   # M5
        {(1, 0): 1, (0, 0): -1},  # M6
        {(0, 1): 1, (1, 1): -1},  # M7
    ]
    b_vecs = [
        {(0, 0): 1, (1, 1): 1},   # M1
        {(0, 0): 1},              # M2
        {(0, 1): 1, (1, 1): -1},  # M3
        {(1, 0): 1, (0, 0): -1},  # M4
        {(1, 1): 1},              # M5
        {(0, 0): 1, (0, 1): 1},   # M6
        {(1, 0): 1, (1, 1): 1},   # M7
    ]
    # C basis is (k,i); C_{i,k} materialises in basis (k,i).
    gamma_by_c_ki = {
        (0, 0): {0: 1, 3: 1, 4: -1, 6: 1},  # C_{0,0}
        (1, 0): {2: 1, 4: 1},                # C_{0,1}: i=0,k=1
        (0, 1): {1: 1, 3: 1},                # C_{1,0}: i=1,k=0
        (1, 1): {0: 1, 1: -1, 2: 1, 5: 1},  # C_{1,1}
    }
    gamma_vecs = [dict() for _ in range(7)]
    for ckey, d in gamma_by_c_ki.items():
        for r, coef in d.items():
            gamma_vecs[r][ckey] = coef
    terms = []
    for r in range(7):
        av = {k: Fraction(v) for k, v in a_vecs[r].items()}
        bv = {k: Fraction(v) for k, v in b_vecs[r].items()}
        cv = {k: Fraction(v) for k, v in gamma_vecs[r].items()}
        terms.append((av, bv, cv))
    return terms


def rank4_diag_terms() -> List[Tuple[Dict, Dict, Dict]]:
    """4-term product decomposition of diag_4 (equivalently GHZ^{otimes 2})."""
    return [({j: Fraction(1)}, {j: Fraction(1)}, {j: Fraction(1)}) for j in range(4)]


def verification_t1():
    """Exact local rank/decomposition checks for the calibration pair at t=1."""
    diag4 = diag_tensor(4)
    mm2 = matmul2_tensor()
    r4_terms = rank4_diag_terms()
    r7_terms = strassen_rank7_terms()
    diag4_rebuilt = reconstruct_rank_terms(r4_terms)
    mm2_rebuilt = reconstruct_rank_terms(r7_terms)
    return {
        "diag4_exact_rank": 4,
        "diag4_rank4_decomposition_matches": diag4_rebuilt == diag4,
        "diag4_flattening_ranks": [flattening_rank_q(diag4, p) for p in range(3)],
        "matmul2_exact_rank_established": 7,
        "matmul2_border_rank_established": 7,
        "matmul2_rank7_decomposition_matches": mm2_rebuilt == mm2,
        "matmul2_flattening_ranks": [flattening_rank_q(mm2, p) for p in range(3)],
        "matmul2_asymptotic_rank": "2^omega",
        "diag4_asymptotic_rank": 4,
    }


def alder_strassen_rank_lower_bound(n: int) -> int:
    """Alder-Strassen lower bound for the multiplication tensor of M_n(C).

    For a finite-dimensional algebra A, rank(A) >= 2 dim A - t(A), where t(A)
    is the number of maximal two-sided ideals.  For M_n(C), dim = n^2 and
    t = 1, hence rank(<n,n,n>) >= 2*n^2 - 1.  In particular n=2 gives 7
    (sharp), n=4 gives 31 and n=8 gives 127.  This is an external theorem,
    not re-proved in this lane; source lane should pin theorem/assumptions.
    """
    return 2 * n * n - 1


def alder_strassen_direct_sum_rank_lower_bound(g: int, k: int) -> int:
    """Bound for the normal form diag_{2^g} tensor M_2^{tensor k}.

    This tensor is locally the multiplication tensor of the algebra
    M_{2^k}(C)^{direct sum 2^g}: dimension 2^g * 4^k, number of maximal
    two-sided ideals 2^g.  Alder-Strassen gives

        rank >= 2 * (2^g * 4^k) - 2^g = 2^g * (2 * 4^k - 1).

    For k=0 this is 2^g (diagonal tensor exact rank); for k=1 it is 7*2^g,
    matching the explicit 7^k * 2^g construction and giving exact rank.
    """
    return (2 ** g) * (2 * (4 ** k) - 1)


def rule102_rank_bounds(t: int) -> Dict[str, object]:
    """Exact-rank bounds for <2^t,2^t,2^t> (t copies of <2,2,2>).

    t=1: exact 7 (established).
    t>=2: exact rank of the matrix multiplication tensor <2^t,2^t,2^t> is not
    known in general; Alder-Strassen gives the multiplication-tensor lower
    bound 2*(2^t)^2 - 1 = 2*4^t - 1; upper bound 7^t; asymptotic rank
    2^(omega t).
    """
    if t < 1:
        raise ValueError("t must be >= 1")
    n = 2 ** t
    lower = alder_strassen_rank_lower_bound(n)
    upper = 7 ** t
    return {
        "t": t,
        "n": n,
        "exact_rank": 7 if t == 1 else None,
        "exact_rank_lower_bound": lower,
        "exact_rank_upper_bound": upper,
        "border_rank_t1": 7 if t == 1 else None,
        "asymptotic_rank_log2_per_triple": "omega",
        "asymptotic_rank_log2_total": "omega*t",
        "note": (
            "t=1 exact=border=7, asymptotic=2^omega; "
            "t>=2 exact rank of matrix multiplication tensor is open; "
            "do not conflate exact, border, asymptotic."
        ),
    }


def rule90_rank(t: int) -> int:
    """Rule 90 is locally equivalent to scalar * diag_{4^t}."""
    return 4 ** t
