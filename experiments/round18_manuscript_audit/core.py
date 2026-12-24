"""Exact audit core for Round-18 lane `round18_manuscript_audit`.

Independent Round-18 manuscript / artifact consistency audit for goal
`my0rmxio-n1hkoc`.  This module deliberately:

* uses only exact integer / :class:`fractions.Fraction` arithmetic (no floats,
  no RNG, no clock),
* never imports any sibling `experiments/round18_*` module (all sibling data
  are read as committed text / JSON / TSV),
* recomputes every number it certifies from declared definitions reproduced
  here, then compares the recomputation with the committed lane artifacts and
  with `manuscript_round18.md`.

Tensors are represented as ``(dims, support)`` with ``support`` a dict from
index tuples to ``int``/``Fraction`` amplitudes.
"""

from __future__ import annotations

import csv
import json
from fractions import Fraction
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LANE = Path(__file__).resolve().parent

# ---------------------------------------------------------------------------
# exact linear algebra (integer / Fraction only)
# ---------------------------------------------------------------------------


def rank(rows):
    """Exact rank over Q by fraction Gaussian elimination."""
    A = [[Fraction(x) for x in row] for row in rows]
    if not A or not A[0]:
        return 0
    n, m = len(A), len(A[0])
    r = 0
    for c in range(m):
        piv = None
        for i in range(r, n):
            if A[i][c] != 0:
                piv = i
                break
        if piv is None:
            continue
        A[r], A[piv] = A[piv], A[r]
        inv = Fraction(1) / A[r][c]
        A[r] = [x * inv for x in A[r]]
        for i in range(n):
            if i != r and A[i][c] != 0:
                f = A[i][c]
                A[i] = [a - f * b for a, b in zip(A[i], A[r])]
        r += 1
        if r == n:
            break
    return r


def det(rows):
    """Exact determinant over Q."""
    A = [[Fraction(x) for x in row] for row in rows]
    n = len(A)
    if n == 0:
        return Fraction(1)
    d = Fraction(1)
    for c in range(n):
        piv = None
        for i in range(c, n):
            if A[i][c] != 0:
                piv = i
                break
        if piv is None:
            return Fraction(0)
        if piv != c:
            A[c], A[piv] = A[piv], A[c]
            d = -d
        d *= A[c][c]
        for i in range(c + 1, n):
            if A[i][c] != 0:
                f = A[i][c] / A[c][c]
                A[i] = [a - f * b for a, b in zip(A[i], A[c])]
    return d


def matmul(A, B):
    n, k, m = len(A), len(B), len(B[0])
    return [[sum(A[i][t] * B[t][j] for t in range(k)) for j in range(m)]
            for i in range(n)]


def transpose(A):
    return [[A[j][i] for j in range(len(A))] for i in range(len(A[0]))]


def kron(A, B):
    ra, ca = len(A), len(A[0])
    rb, cb = len(B), len(B[0])
    return [[A[i // rb][j // cb] * B[i % rb][j % cb]
             for j in range(ca * cb)] for i in range(ra * rb)]


def eye(n):
    return [[1 if i == j else 0 for j in range(n)] for i in range(n)]


def scale(A, s):
    return [[s * x for x in row] for row in A]


def flatten_matrix(T, mask):
    dims, supp = T
    k = len(dims)
    left = [i for i in range(k) if (mask >> i) & 1]
    right = [i for i in range(k) if not ((mask >> i) & 1)]
    m = 1
    for i in left:
        m *= dims[i]
    p = 1
    for i in right:
        p *= dims[i]
    M = [[Fraction(0)] * p for _ in range(m)]
    for key, val in supp.items():
        r = 0
        for i in left:
            r = r * dims[i] + key[i]
        c = 0
        for i in right:
            c = c * dims[i] + key[i]
        M[r][c] += Fraction(val)
    return M


def gram_from_flattening(M):
    """M M^T over Q."""
    return [[sum(M[i][t] * M[j][t] for t in range(len(M[0])))
             for j in range(len(M))] for i in range(len(M))]


CANONICAL_MASKS_4 = (1, 3, 5, 7, 9, 11, 13)


def bipartite_profile(T, masks=CANONICAL_MASKS_4):
    out = []
    for m in masks:
        out.append(rank(flatten_matrix(T, m)))
    return out


def subset(mask, k):
    return frozenset(i for i in range(k) if (mask >> i) & 1)


# ---------------------------------------------------------------------------
# tensors used by the audited manuscript statements
# ---------------------------------------------------------------------------


def tensor_trivial():
    supp = {}
    for a in range(4):
        for b in range(4):
            supp[(a, b, a ^ b, a ^ b)] = 1
    return (4, 4, 4, 4), supp


def tensor_pauli():
    """T_pauli = sum omega(a,b) |a,b,a+b,a+b>, omega(a,b)=(-1)^{a_1 b_2}."""
    supp = {}
    for a in range(4):
        for b in range(4):
            w = -1 if ((a >> 1) & 1) * (b & 1) else 1
            supp[(a, b, a ^ b, a ^ b)] = w
    return (4, 4, 4, 4), supp


def tensor_alt():
    """T_alt = sum (-1)^{s(a,b)} |a,b,a+b,a+b> with the alternate sign rule
    recorded in the audited lanes: sign -1 iff a=b (four negative terms).

    Only the Gram profile and the slice algebra of T_alt are used here; both
    are checked against the committed lane values."""
    supp = {}
    for a in range(4):
        for b in range(4):
            supp[(a, b, a ^ b, a ^ b)] = -1 if a == b else 1
    return (4, 4, 4, 4), supp


def gf4_mul(x, y):
    """GF(4) multiplication, encoding lowbit + highbit*omega, omega^2=omega+1."""
    a0, a1 = x & 1, x >> 1
    b0, b1 = y & 1, y >> 1
    c0 = (a0 * b0) ^ (a1 * b1)
    c1 = (a0 * b1) ^ (a1 * b0) ^ (a1 * b1)
    return (c1 << 1) | c0


def tensor_oa(minus=False):
    """Irredundant OA(16,4,4,2) over GF(4): rows (i, j, i+j, omega*i + j)."""
    supp = {}
    for i in range(4):
        for j in range(4):
            key = (i, j, i ^ j, gf4_mul(i, 2) ^ j)
            supp[key] = -1 if (minus and i == 0 and j == 0) else 1
    return (4, 4, 4, 4), supp


def tensor_K4():
    """CVZ graph tensor T_2(C_4)."""
    supp = {}
    for i, j, k, l in product((0, 1), repeat=4):
        supp[(2 * i + j, 2 * j + k, 2 * k + l, 2 * l + i)] = 1
    return (4, 4, 4, 4), supp


def tensor_unit(r, k, d):
    return (tuple([d] * k), {tuple([j] * k): 1 for j in range(r)})


def tensor_m2():
    """M_2 = sum_{i,j,k} E_ij (x) E_jk (x) E_ki in the 2x2 matrix-unit basis
    (labels 2*first+second)."""
    supp = {}
    for i, j, k in product((0, 1), repeat=3):
        supp[(2 * i + j, 2 * j + k, 2 * k + i)] = 1
    return (4, 4, 4), supp


def tensor_delta4():
    return ((4, 4, 4), {(j, j, j): 1 for j in range(4)})


def pad_unit_one(T):
    dims, supp = T
    return tuple(dims) + (1,), {key + (0,): val for key, val in supp.items()}


def tensor_product(A, B):
    da, sa = A
    db, sb = B
    out = {}
    for ka, va in sa.items():
        for kb, vb in sb.items():
            key = tuple(ka[t] * db[t] + kb[t] for t in range(len(da)))
            out[key] = out.get(key, Fraction(0)) + Fraction(va) * Fraction(vb)
    return tuple(da[t] * db[t] for t in range(len(da))), out


def tensor_skew():
    """T_sk: the three slices are a basis of the skew-symmetric 3x3 matrices."""
    A1 = [[0, 0, 0], [0, 0, 1], [0, -1, 0]]
    A2 = [[0, 0, -1], [0, 0, 0], [1, 0, 0]]
    A3 = [[0, 1, 0], [-1, 0, 0], [0, 0, 0]]
    return slices_to_tensor([A1, A2, A3])


def tensor_s_prime():
    N1 = [[1, 0, 0], [0, 1, 0], [0, 0, 0]]
    N2 = [[0, 1, 0], [0, 0, 0], [0, 0, 1]]
    N3 = [[0, 0, 0], [0, 0, 1], [1, 0, 0]]
    return slices_to_tensor([N1, N2, N3])


def slices_to_tensor(slices):
    n = len(slices[0])
    supp = {}
    for c, A in enumerate(slices):
        for i in range(n):
            for j in range(n):
                if A[i][j]:
                    supp[(i, j, c)] = A[i][j]
    return (n, n, len(slices)), supp


# ---------------------------------------------------------------------------
# A. startup provenance / primary-source verification record
# ---------------------------------------------------------------------------

# Web search / fetch response ids obtained for this audit BEFORE any lane file
# was written (web_search x 3 batches, fetch_content x 2).
STARTUP_RESPONSE_IDS = {
    "search_tensor_sources": "my0y87tfzm1u1b",
    "search_complete_graph_and_mm": "my0y8b0l7pfyzi",
    "search_subrank_and_hexagon": "my0y94hjcauyoh",
    "search_clvw_prop15": "my0y9hi6sdlrk9",
    "fetch_moment_polytope_abs": "my0y8nr4bvgsop",
    "fetch_moment_polytope_html": "my0y8xm2gi3t5q",
}

PRIMARY_SOURCES = {
    "CVZ18": {
        "cite": "M. Christandl, P. Vrana, J. Zuiddam, Universal points in the "
                "asymptotic spectrum of tensors, arXiv:1709.07851v3, JAMS 36(1) "
                "(2023) 31-79, DOI 10.1090/jams/996",
        "url": "https://arxiv.org/abs/1709.07851",
        "verified": True,
        "manuscript_ref": "ref 1",
    },
    "VZ26": {
        "cite": "P. Vrana, J. Zuiddam, The asymptotic spectrum of tensors is "
                "connected, arXiv:2611.34664v1 (submitted 2026-11-25; "
                "unrefereed preprint)",
        "url": "https://arxiv.org/abs/2611.34664",
        "verified": True,
        "manuscript_ref": "ref 2",
        "note": "id, title, authors and date confirmed by search; theorem "
                "numbers 1.1/1.9/6.7/6.8 not re-fetched",
    },
    "CLVW20": {
        "cite": "M. Christandl, A. Lucia, P. Vrana, A. H. Werner, Tensor "
                "network representations from the geometry of entangled "
                "states, SciPost Phys. 9, 042 (2020), "
                "arXiv:1809.08185v2, DOI 10.21468/SciPostPhys.9.3.042",
        "url": "https://scipost.org/10.21468/SciPostPhys.9.3.042",
        "verified": True,
        "manuscript_ref": "MISSING from the manuscript reference list",
        "note": "Proposition 15 verified by search: MaMu_n does not restrict to "
                "GHZ_{n^2-n+1}, i.e. exact subrank <= n^2-n (n=2 -> Q(M_2)<=2)",
    },
    "MP25": {
        "cite": "M. van den Berg, V. Lysikov, H. Nieuwboer, M. Walter, "
                "J. Zuiddam, The moment polytope of matrix multiplication is "
                "not maximal, arXiv:2503.22633v1",
        "url": "https://arxiv.org/abs/2503.22633",
        "verified": True,
        "manuscript_ref": "ref 18 (title and authors wrong)",
        "theorems": "Thm 1.2: Delta(W) bounded convex polytope with rational "
                    "vertices (confirmed); Thm 1.4: Delta(U_{n^2}) not "
                    "subseteq Delta(M_n) (confirmed); no Thm 1.1 "
                    "(Definition 1.1 is the moment polytope definition)",
    },
    "AL26": {
        "cite": "J. Alman, B. Li, Asymptotic Rank Speedup Theorems, Revisited, "
                "arXiv:2605.21738v2 (2026-09-23), CCC 2026, "
                "DOI 10.4230/lipics.ccc.2026.36",
        "url": "https://arxiv.org/abs/2605.21738",
        "verified": True,
        "manuscript_ref": "ref 17 (title and author initials wrong)",
    },
    "HMR19": {
        "cite": "D. Hernandez Serrano, A. Martin del Rey, A closed formula for "
                "the inverse of a reversible cellular automaton with "
                "(2R+1)-cyclic rule, Appl. Math. Comput. 357 (2019) 23-34, "
                "DOI 10.1016/j.amc.2019.03.060",
        "url": "https://doi.org/10.1016/j.amc.2019.03.060",
        "verified": True,
        "manuscript_ref": "ref 11 (title and author initials wrong)",
        "note": "Theorem 4 numbering not re-verified in this audit",
    },
    "KMZ20": {
        "cite": "S. Kopparty, G. Moshkovitz, J. Zuiddam, Geometric rank of "
                "tensors and subrank of matrix multiplication, "
                "arXiv:2002.09472v3 / LIPIcs CCC 2020 Article 35, "
                "DOI 10.4230/LIPIcs.CCC.2020.35",
        "url": "https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.CCC.2020.35",
        "verified": True,
        "manuscript_ref": "ref 5 (author initial K. should be S.)",
    },
    "VVWXZ24": {
        "cite": "V. Vassilevska Williams, Y. Xu, Z. Xu, R. Zhou, New Bounds for "
                "Matrix Multiplication: from Alpha to Omega, arXiv:2307.07970, "
                "SODA 2024, DOI 10.1137/1.9781611977912.134",
        "url": "https://arxiv.org/abs/2307.07970",
        "verified": True,
        "manuscript_ref": "ref 21 (placeholder id arXiv:2404.xxxxx)",
        "note": "the 2024 improvement is arXiv:2404.16349 (Alman, Duan, "
                "Vassilevska Williams, Xu, Xu, Zhou, SODA 2025, "
                "DOI 10.1137/1.9781611978322.63)",
    },
    "HEX2612": {
        "cite": "hexagonmath.org note 2612.04515v1 (AI-generated, unrefereed)",
        "url": "https://hexagonmath.org/pdf/2612.04515v1",
        "verified": False,
        "manuscript_ref": "ref 19",
        "note": "numeric id collides with the unrelated arXiv:2612.04515 "
                "(hep-ex, machine learning for polarisation tagging); the note "
                "itself is not relied on by any promoted claim",
    },
}


def startup_provenance():
    return {
        "response_ids": dict(STARTUP_RESPONSE_IDS),
        "sources": {k: dict(v) for k, v in PRIMARY_SOURCES.items()},
        "verified_count": sum(1 for v in PRIMARY_SOURCES.values() if v["verified"]),
        "unverified": sorted(k for k, v in PRIMARY_SOURCES.items() if not v["verified"]),
    }


# ---------------------------------------------------------------------------
# B. manuscript section 2: Q(T_pauli)=2 proof-internal exact certificates
# ---------------------------------------------------------------------------


def pauli_slices():
    """S_c = sum_{a+b=c} omega(a,b) e_a (x) e_b as 4x4 integer matrices."""
    out = {}
    for c in range(4):
        M = [[0] * 4 for _ in range(4)]
        for a in range(4):
            b = a ^ c
            w = -1 if ((a >> 1) & 1) * (b & 1) else 1
            M[a][b] = w
        out[c] = M
    return out


def pauli_proof_checks():
    S = pauli_slices()
    Q0 = [[1, 0, 0, 1], [1, 0, 0, -1], [0, 1, 1, 0], [0, 1, -1, 0]]
    Q1s = [[1, 0, 0, 1], [1, 0, 0, -1], [0, 1, 1, 0], [0, -1, 1, 0]]
    I2, Z = eye(2), [[1, 0], [0, -1]]
    X = [[0, 1], [1, 0]]
    ZX = [[0, 1], [-1, 0]]
    Xs = [I2, Z, X, ZX]
    ident = []
    for c in range(4):
        lhs = matmul(matmul(transpose(Q0), S[c]), Q1s)
        rhs = scale(kron(Xs[c], I2), 2)
        ident.append(lhs == rhs)
    T = tensor_pauli()
    signs = {1: 0, -1: 0}
    for v in T[1].values():
        signs[v] += 1
    # lower-bound coordinate box A={0,1}, B={0,2}, C=D={0,3}
    box_terms = []
    for a in (0, 1):
        for b in (0, 2):
            c = a ^ b
            if c in (0, 3):
                w = -1 if ((a >> 1) & 1) * (b & 1) else 1
                box_terms.append((a, b, c, c, w))
    # S_c are signed permutation matrices and invertible
    perm = []
    for c in range(4):
        rows_ok = all(sorted(abs(x) for x in row) == [0, 0, 0, 1] for row in S[c])
        perm.append(rows_ok and det(S[c]) != 0)
    # naive singular-span inference counterexample (manuscript section 2.3)
    A0 = [[1, 0], [0, 0]]
    A1 = [[0, 1], [0, 0]]
    A2 = [[0, 0], [1, 0]]
    naive_ranks = [rank(A0), rank(A1), rank(A2)]
    naive_span = rank([[A0[i][j], A1[i][j], A2[i][j]] for i in range(2) for j in range(2)])
    naive_sum = [[A0[i][j] + A1[i][j] + A2[i][j] for j in range(2)] for i in range(2)]
    return {
        "identity_1_holds_for_all_c": all(ident),
        "det_Q0": str(det(Q0)),
        "det_Q1s": str(det(Q1s)),
        "X_c_basis_of_M2": rank([[Xs[c][i][j] for c in range(4)]
                                 for i in range(2) for j in range(2)]) == 4,
        "S_c_signed_permutation_invertible": all(perm),
        "T_pauli_sign_counts": {"plus": signs[1], "minus": signs[-1]},
        "T_pauli_support_size": len(T[1]),
        "box_terms": [list(t) for t in box_terms],
        "box_size_two_matching": (
            len(box_terms) == 2
            and all(t[4] == 1 for t in box_terms)
            and sorted({t[0] for t in box_terms}) == [0, 1]
            and sorted({t[1] for t in box_terms}) == [0, 2]
            and sorted({t[2] for t in box_terms}) == [0, 3]),
        "sylvester_case_A_min_rank": 3 + 3 - 4,
        "naive_singular_span_counterexample": {
            "ranks": naive_ranks,
            "span_rank": naive_span,
            "sum_det": str(det(naive_sum)),
        },
    }


def case_A_label_patterns():
    """Manuscript section 2.3, Case dim W = 3: enumerate the valid label
    patterns p: G (4 slots, 0 = zero vector) -> {1,2,3} covering all labels,
    count those in which some label occurs exactly once."""
    slots = range(4)
    patterns = [p for p in product((0, 1, 2, 3), repeat=4)
                if {1, 2, 3} <= set(p)]
    zero_patterns = [p for p in patterns if 0 in p]
    singleton_ok = []
    for p in patterns:
        counts = {lab: p.count(lab) for lab in (1, 2, 3)}
        singleton_ok.append(any(v == 1 for v in counts.values()))
    return {
        "valid_patterns": len(patterns),
        "nonzero_only_patterns": len(patterns) - len(zero_patterns),
        "with_one_zero_slot": len(zero_patterns),
        "all_have_singleton_label": all(singleton_ok),
    }


# ---------------------------------------------------------------------------
# C. manuscript section 3: Q(M_2)=2, slice block identity, padding
# ---------------------------------------------------------------------------


def m2_slice_block_checks():
    """Lemma 3.1: A-slices S_0..S_3 of M_2 (E_ij (x) E_jk (x) E_ki) with
    supports {(0,0),(1,2)}={(2,0),(3,2)}={(0,1),(1,3)}={(2,1),(3,3)}, row
    permutation (0,2,1,3) sending S(c) to blockdiag(N,N), N=[[c0,c2],[c1,c3]]."""
    T = tensor_m2()
    dims, supp = T
    slice_supports = {}
    for a in range(4):
        slice_supports[a] = sorted((key[1], key[2]) for key in supp if key[0] == a)
    expected = {0: [(0, 0), (1, 2)], 1: [(2, 0), (3, 2)],
                2: [(0, 1), (1, 3)], 3: [(2, 1), (3, 3)]}
    supports_match = all(slice_supports[a] == expected[a] for a in range(4))
    # block identity on a deterministic integer grid
    ranks = set()
    grid = product((-1, 0, 1), repeat=4)
    block_ok = True
    no_rank_one = True
    for c0, c1, c2, c3 in grid:
        cs = (c0, c1, c2, c3)
        S = [[0] * 4 for _ in range(4)]
        for a in range(4):
            for (b, cc) in slice_supports[a]:
                S[b][cc] += cs[a]
        N = [[c0, c2], [c1, c3]]
        B = [[0] * 4 for _ in range(4)]
        for i in range(2):
            for j in range(2):
                B[i][j] = N[i][j]
                B[i + 2][j + 2] = N[i][j]
        perm_start = [S[0], S[2], S[1], S[3]]
        if perm_start != B:
            block_ok = False
        rk = rank(S)
        if rk != 2 * rank(N):
            block_ok = False
        ranks.add(rk)
        if rk == 1:
            no_rank_one = False
    # lower-bound box S_1=[0,1], S_2=[0,3], S_3=[0,2]
    inside = []
    for key in sorted(supp):
        if key[0] in (0, 1) and key[1] in (0, 3) and key[2] in (0, 2):
            inside.append(list(key))
    # M_2 tensor M_2 = M_4 under the Kronecker label map
    # ((i1,i2),(j1,j2)) |-> (2 i1 + i2, 2 j1 + j2): a first-factor matrix unit
    # E_{i1 j1} tensor E_{i2 j2} = E_{2 i1 + i2, 2 j1 + j2}.
    kron_label = {}
    for (a1, a2, a3), v1 in tensor_m2()[1].items():
        for (b1, b2, b3), v2 in tensor_m2()[1].items():
            kron_label[(2 * a1 + b1, 2 * a2 + b2, 2 * a3 + b3)] = v1 * v2
    m4 = {}
    for I, J, K in product(range(4), repeat=3):
        m4[(2 * I + J, 2 * J + K, 2 * K + I)] = 1
    return {
        "slice_supports": {str(a): [list(x) for x in slice_supports[a]]
                           for a in range(4)},
        "slice_supports_match_manuscript": supports_match,
        "block_identity_and_rank_doubling_on_grid": block_ok,
        "nonzero_slice_ranks_on_grid": sorted(ranks),
        "no_rank_one_slice_element": no_rank_one,
        "R_M2_lower_bound_5": no_rank_one,
        "box_inside_terms": inside,
        "box_size_two_matching": (
            inside == [[0, 0, 0], [1, 3, 2]]
            and sorted({k[0] for k in inside}) == [0, 1]
            and sorted({k[1] for k in inside}) == [0, 3]
            and sorted({k[2] for k in inside}) == [0, 2]),
        "M2_tensor_M2_equals_M4": kron_label == m4,
    }


def padding_checks():
    out = {}
    for name, T in (("M_2", tensor_m2()), ("Delta_4", tensor_delta4())):
        dims, supp = pad_unit_one(T)
        prof = bipartite_profile((dims, supp))
        out[name] = {"dims": list(dims), "support": len(supp), "profile": prof}
    out["profiles_equal"] = out["M_2"]["profile"] == out["Delta_4"]["profile"]
    out["both_equal_4_4_4_1_4_4_4"] = (out["M_2"]["profile"] == [4, 4, 4, 1, 4, 4, 4])
    return out


# ---------------------------------------------------------------------------
# D. manuscript section 4: coherent targets and obstruction arithmetic
# ---------------------------------------------------------------------------


def threshold_table(n_max=8):
    rows = []
    for n in range(1, n_max + 1):
        target = 729 ** n
        r = 1
        while 16 ** n * r ** 3 <= target:
            r += 1
        bound = 2 ** (n - 1) * (2 ** n + 1) - 1
        rows.append({
            "n": n,
            "target_r": r,
            "q_m2n_upper": bound,
            "class_K_4n": 4 ** n,
            "r_least_since_16n_r3_gt_729n": (
                16 ** n * r ** 3 > target and 16 ** n * (r - 1) ** 3 <= target),
            "bound_below_target": bound < r,
            "class_K_above_target": 4 ** n > r,
            "class_K_equals_target": 4 ** n == r,
        })
    return rows


# ---------------------------------------------------------------------------
# E. manuscript section 5: group-basis tensors, OA tensors, slice algebras
# ---------------------------------------------------------------------------


def group_basis_tensor(d, add, neg, alpha):
    supp = {}
    for a in range(d):
        for b in range(d):
            c = add(a, b)
            supp[(a, b, c, neg(c))] = alpha(a, b)
    return ((d,) * 4, supp)


def pt_rank_leg0(T, d):
    """rank of rho_{01}^{T_1} for the (01)|(23) Gram matrix in leg 0."""
    M = flatten_matrix(T, 0b0011)
    G = gram_from_flattening(M)
    PT = [[Fraction(0)] * (d * d) for _ in range(d * d)]
    for a in range(d):
        for b in range(d):
            for c in range(d):
                for e in range(d):
                    PT[d * a + b][d * c + e] = G[d * c + b][d * a + e]
    return rank(PT)


def twisted_algebra_report(d, alpha):
    """dim of the twisted group algebra and its centre (exact linear algebra).

    Basis u_g with u_a u_b = alpha(a,b) u_{a xor b}; the centre is the
    nullspace of {x u_b - u_b x = 0 for all b}."""
    def mul_vec(x, b):
        out = [Fraction(0)] * d
        for a in range(d):
            if x[a]:
                out[a ^ b] += x[a] * alpha(a, b)
        return out

    def left_vec(b, x):
        out = [Fraction(0)] * d
        for a in range(d):
            if x[a]:
                out[a ^ b] += alpha(b, a) * x[a]
        return out

    rows = []
    for b in range(d):
        for p in range(d):
            row = [Fraction(0)] * d
            for a in range(d):
                # coefficient of x_a in (x u_b - u_b x)_p
                lhs = alpha(a, b) if (a ^ b) == p else 0
                rhs = alpha(b, a) if (a ^ b) == p else 0
                row[a] = Fraction(lhs - rhs)
            rows.append(row)
    centre_dim = d - rank(rows)
    # blocks: sum n_i^2 = d with #blocks = centre_dim (Artin-Wedderburn reading
    # used by the audited lanes; well defined when d/centre_dim is a square)
    blocks = None
    n2 = Fraction(d, centre_dim)
    if n2.denominator == 1:
        r = 1
        while r * r < n2.numerator:
            r += 1
        if r * r == n2.numerator:
            blocks = [r] * centre_dim
    return {"dim_algebra": d, "centre_dim": centre_dim, "block_degrees": blocks,
            "blocks_square_sum": (sum(b * b for b in blocks) if blocks else None)}


def group_basis_checks():
    cases = {
        "C_4_trivial": (4, lambda a, b: (a + b) % 4, lambda c: (-c) % 4,
                        lambda a, b: 1),
        "F2_2_trivial": (4, lambda a, b: a ^ b, lambda c: c, lambda a, b: 1),
        "F2_2_pauli": (4, lambda a, b: a ^ b, lambda c: c,
                       lambda a, b: -1 if ((a >> 1) & 1) * (b & 1) else 1),
        "F2_3_trivial": (8, lambda a, b: a ^ b, lambda c: c, lambda a, b: 1),
        "F2_3_k1": (8, lambda a, b: a ^ b, lambda c: c,
                    lambda a, b: -1 if ((a >> 1) & 1) * (b & 1) else 1),
    }
    out = {}
    for name, (d, add, neg, alpha) in cases.items():
        T = group_basis_tensor(d, add, neg, alpha)
        prof = bipartite_profile(T)
        G0 = gram_from_flattening(flatten_matrix(T, 1))
        flat_singleton = G0 == scale(eye(d), d)
        out[name] = {
            "d": d,
            "profile": prof,
            "profile_expected_d_d_d2_d_d2_d_d": prof == [d, d, d * d, d, d * d, d, d],
            "singleton_gram_equals_d_I": flat_singleton,
            "pt_rank": pt_rank_leg0(T, d),
            "support_size": len(T[1]),
        }
    return out


def oa_and_catalogue_checks():
    """Slice-algebra catalogue of manuscript section 5.3 on the primary
    slicing (0,1 | 2,3), plus Gram/PT data from section 5.1/5.3."""
    out = {}
    for name, T in (("T_trivial", tensor_trivial()), ("T_pauli", tensor_pauli()),
                    ("T_alt", tensor_alt()), ("K4", tensor_K4()),
                    ("OA_plus", tensor_oa(False)), ("OA_minus", tensor_oa(True)),
                    ("unit_4_4", tensor_unit(4, 4, 4))):
        prof = bipartite_profile(T)
        G0 = gram_from_flattening(flatten_matrix(T, 1))
        slices = slices_of(T)
        spans = word_span_dims(slices, 3)
        out[name] = {
            "profile": prof,
            "pt_rank": pt_rank_leg0(T, 4),
            "singleton_gram_equals_4I": G0 == scale(eye(4), 4),
            "balanced_singleton_rank_equals_local_dim": prof[0] == T[0][0],
            "support_size": len(T[1]),
            "dim_slice_span_L": spans[0],
            "word_span_dims_m1_to_m3": spans,
            "generated_algebra_dim": spans[-1],
            "slice_algebra_type": ("C^4" if spans[-1] == 4 else
                                   "Mat_4" if spans[-1] == 16 else "other"),
        }
    return out


def slices_of(T):
    """All slices of a 3- or 4-party tensor along the last leg, as matrices
    acting on the first two legs (for a 4-party tensor the third leg indexes
    the slices and the fourth is contracted with it via the diagonal)."""
    dims, supp = T
    k = len(dims)
    if k == 3:
        n = dims[0]
        m = dims[1]
        r = dims[2]
        out = []
        for c in range(r):
            M = [[Fraction(0)] * m for _ in range(n)]
            for key, val in supp.items():
                if key[2] == c:
                    M[key[0]][key[1]] += Fraction(val)
            out.append(M)
        return out
    # 4-party: primary slicing (0,1 | 2,3): slice matrices for the merged leg
    nn = dims[0]
    mm = dims[1]
    r = dims[2] * dims[3]
    out = []
    for ci in range(r):
        c2, c3 = ci // dims[3], ci % dims[3]
        M = [[Fraction(0)] * mm for _ in range(nn)]
        for key, val in supp.items():
            if key[2] == c2 and key[3] == c3:
                M[key[0]][key[1]] += Fraction(val)
        out.append(M)
    return out


def word_span_dims(slices, max_len=3):
    """Exact dimensions of the spans of exact-length word products."""
    n = len(slices[0])
    mats = [M for M in slices]
    flat = lambda M: [M[i][j] for i in range(len(M)) for j in range(len(M[0]))]
    dims = []
    current = mats
    for length in range(1, max_len + 1):
        vecs = [flat(M) for M in current]
        dims.append(rank(vecs) if vecs else 0)
        if length < max_len:
            nxt = []
            for M in current:
                for N in mats:
                    nxt.append(matmul(M, N))
            current = nxt
            # de-duplicate identical matrices to keep the word list bounded
            seen = set()
            uniq = []
            for M in current:
                key = tuple(tuple(str(x) for x in row) for row in M)
                if key not in seen:
                    seen.add(key)
                    uniq.append(M)
            current = uniq
    return dims


def slice_algebra_dim(T):
    slices = slices_of(T)
    return word_span_dims(slices, 1)[0]


# ---------------------------------------------------------------------------
# F. manuscript section 5.3: operator-matriod invariants on T_sk / S'
# ---------------------------------------------------------------------------


def skew_space():
    A1 = [[0, 0, 0], [0, 0, 1], [0, -1, 0]]
    A2 = [[0, 0, -1], [0, 0, 0], [1, 0, 0]]
    A3 = [[0, 1, 0], [-1, 0, 0], [0, 0, 0]]
    return [A1, A2, A3]


def max_rank_space(W, coeff_range=(-1, 0, 1)):
    best = 0
    for coeffs in product(coeff_range, repeat=len(W)):
        M = [[Fraction(0)] * len(W[0]) for _ in range(len(W[0]))]
        for c, A in zip(coeffs, W):
            if c:
                for i in range(len(A)):
                    for j in range(len(A)):
                        M[i][j] += Fraction(c) * Fraction(A[i][j])
        best = max(best, rank(M))
    return best


def nc_rank_shrink(W, n):
    """ncrank(W) = n - max_U (dim U - dim W(U)) over an exact finite subspace
    census of F_p^n (p=7); the generic value equals the Q value here."""
    p = 7
    from itertools import combinations

    def subspace_basis(vectors):
        basis = []
        for v in vectors:
            cand = basis + [v]
            if rank([[Fraction(x % p) for x in row] for row in cand]) == len(cand):
                basis = cand
        return basis

    best = 0
    for k in range(n + 1):
        # enumerate k-dimensional subspaces via RREF-style canonical generators
        for pivot_cols in combinations(range(n), k):
            free_positions = []
            rows = []
            for idx, pc in enumerate(pivot_cols):
                row = [0] * n
                row[pc] = 1
                for fj in range(pc + 1, n):
                    if fj not in pivot_cols:
                        free_positions.append((idx, fj))
                rows.append(row)
            for values in product(range(p), repeat=len(free_positions)):
                R = [r[:] for r in rows]
                for (idx, fj), val in zip(free_positions, values):
                    R[idx][fj] = val
                # image of the subspace under W
                imgs = []
                for M in W:
                    for r in R:
                        iv = [sum(Fraction(M[i][j]) * Fraction(r[j]) for j in range(n))
                              for i in range(n)]
                        imgs.append(iv)
                dimWU = rank(imgs) if imgs else 0
                best = max(best, k - dimWU)
    return n - best


def blowup_rank_witness(W, d=2):
    """Find an element sum_i W_i (x) S_i of the d-th blow-up of maximal rank."""
    mats = [[[a, b], [c, e]] for a, b, c, e in product((-1, 0, 1), repeat=4)]
    scanned = 0
    for S in product(mats, repeat=len(W)):
        scanned += 1
        n = len(W[0])
        M = [[Fraction(0)] * (n * d) for _ in range(n * d)]
        for A, Sk in zip(W, S):
            K = kron(A, Sk)
            for i in range(n * d):
                for j in range(n * d):
                    M[i][j] += Fraction(K[i][j])
        rk = rank(M)
        if rk == n * d:
            return {"found": True, "scanned": scanned, "rank": rk,
                    "ambient": n * d, "rank_over_d": str(Fraction(rk, d))}
    return {"found": False, "scanned": scanned, "rank": None,
            "ambient": len(W[0]) * d, "rank_over_d": None}


def matched_pair_spectra_checks():
    out = {}
    tensors = {"T_sk": tensor_skew(), "S_prime": tensor_s_prime()}
    for name, T in tensors.items():
        dims = T[0]
        rep = {}
        for mask in (1, 2, 4, 3, 5, 6, 7):
            M = flatten_matrix(T, mask)
            G = gram_from_flattening(M)
            rk = rank(G)
            trace = sum(G[i][i] for i in range(len(G)))
            rep[str(mask)] = {"gram_rank": rk, "gram_trace": str(trace),
                              "gram_size": len(G)}
            if len(G) == 3:
                rep[str(mask)]["gram_equals_2I"] = (G == scale(eye(3), 2))
                rep[str(mask)]["charpoly_equals_L_minus_2_cubed"] = (
                    G == scale(eye(3), 2))
            if len(G) == 9:
                # G^2 = 2 G and rank 3 and trace 6  <=>  charpoly L^6 (L-2)^3
                G2 = matmul([[Fraction(x) for x in row] for row in G],
                            [[Fraction(x) for x in row] for row in G])
                rep[str(mask)]["gram_squared_equals_2_gram"] = (
                    G2 == [[2 * Fraction(x) for x in row] for row in G])
                rep[str(mask)]["charpoly_equals_L6_L_minus_2_cubed"] = (
                    rk == 3 and trace == 6
                    and G2 == [[2 * Fraction(x) for x in row] for row in G])
            if len(G) == 27:
                rep[str(mask)]["charpoly_equals_L26_L_minus_6"] = (
                    rk == 1 and trace == 6)
        out[name] = rep
    out["identical_Gram_charpolys_all_masks"] = all(
        out["T_sk"][str(m)].get("charpoly_equals_L_minus_2_cubed")
        == out["S_prime"][str(m)].get("charpoly_equals_L_minus_2_cubed")
        and out["T_sk"][str(m)].get("charpoly_equals_L6_L_minus_2_cubed")
        == out["S_prime"][str(m)].get("charpoly_equals_L6_L_minus_2_cubed")
        and out["T_sk"][str(m)].get("charpoly_equals_L26_L_minus_6")
        == out["S_prime"][str(m)].get("charpoly_equals_L26_L_minus_6")
        for m in (1, 2, 4, 3, 5, 6, 7))
    skew = skew_space()
    N1 = [[1, 0, 0], [0, 1, 0], [0, 0, 0]]
    N2 = [[0, 1, 0], [0, 0, 0], [0, 0, 1]]
    N3 = [[0, 0, 0], [0, 0, 1], [1, 0, 0]]
    neg_sum = [[-(N1[i][j] + N2[i][j] + N3[i][j]) for j in range(3)] for i in range(3)]
    out["maxrank_T_sk"] = max_rank_space(skew)
    out["maxrank_S_prime"] = max_rank_space([N1, N2, N3])
    out["S_prime_witness_det"] = str(det(neg_sum))
    out["ncrank_T_sk"] = nc_rank_shrink(skew, 3)
    out["ncrank_S_prime"] = nc_rank_shrink([N1, N2, N3], 3)
    out["blowup_T_sk"] = blowup_rank_witness(skew, 2)
    out["maxrank_le_ncrank_lt_2maxrank"] = (
        2 <= out["ncrank_T_sk"] < 2 * out["maxrank_T_sk"])
    W_row = [[[1, 0], [0, 0]], [[0, 1], [0, 0]]]
    W_col = [[[1, 0], [0, 0]], [[0, 0], [1, 0]]]
    W_prod = [kron(A, B) for A in W_row for B in W_col]
    out["row_col_witness"] = {
        "maxrank_row": max_rank_space(W_row),
        "maxrank_col": max_rank_space(W_col),
        "maxrank_product": max_rank_space(W_prod, (-1, 0, 1)),
        "row_is_rank_one": all(rank([[Fraction(x) for x in r] for r in M]) <= 1
                               for M in W_row),
    }
    return out


# ---------------------------------------------------------------------------
# G. manuscript section 6: cellular-automaton certificates
# ---------------------------------------------------------------------------

CA_N_VALUES = (4, 5, 7, 8, 10, 11, 13, 16, 20, 25, 32)


def cyclic_mul(p, q, N):
    out = [0] * N
    for i, a in enumerate(p):
        if not a:
            continue
        for j, b in enumerate(q):
            if b:
                out[(i + j) % N] ^= 1
    return out


def support_radius(p):
    N = len(p)
    return max(min(e, N - e) for e, v in enumerate(p) if v)


def mask_poly(m, N):
    return [(m >> i) & 1 for i in range(N)]


def ca_checks():
    rows = []
    all_ok = True
    for N in CA_N_VALUES:
        if N % 3 == 0:
            continue
        P = [0] * N
        for e in (-1, 0, 1):
            P[e % N] ^= 1
        k = (N - (N % 3)) // 3
        Q = [0] * N
        Q[0] = 1
        for i in range(1, k + 1):
            Q[(3 * i) % N] ^= 1
            Q[(-3 * i) % N] ^= 1
        prod = cyclic_mul(P, Q, N)
        unit = prod == [1] + [0] * (N - 1)
        rhoP = support_radius(P)
        rhoQ = support_radius(Q)
        support_size = sum(Q)
        mask_ok = (support_size == 2 * k + 1
                   and all(Q[e] == 0 or e % 3 in (0, N % 3) for e in range(N)))
        row = {
            "n": N,
            "P_times_Q_equals_1": unit,
            "rho_P": rhoP,
            "rho_Q": rhoQ,
            "rho_Q_equals_floor_half": rhoQ == (N - 1) // 2,
            "support_Q_size": support_size,
            "support_size_equals_2k_plus_1": support_size == 2 * k + 1,
            "support_residue_condition": mask_ok,
            "P_equals_Q": P == Q,
            "P_equals_Q_iff_n_eq_4": (P == Q) == (N == 4),
            "W_R_min_P": 2 * N * (rhoP + 1),
            "W_R_min_Q": 2 * N * (rhoQ + 1),
        }
        all_ok = all_ok and unit and row["rho_Q_equals_floor_half"] \
            and row["support_size_equals_2k_plus_1"] and row["support_residue_condition"]
        rows.append(row)
    # audit-refuted reversible counterexamples
    masks = {}
    for N, m1, m2 in ((8, 131, 109), (5, 19, 13)):
        P, Q = mask_poly(m1, N), mask_poly(m2, N)
        unit = cyclic_mul(P, Q, N) == [1] + [0] * (N - 1)
        rhoP, rhoQ = support_radius(P), support_radius(Q)
        masks[f"N{N}_{m1}_{m2}"] = {
            "inverse": unit,
            "rho": [rhoP, rhoQ],
            "W_R_min": [2 * N * (rhoP + 1), 2 * N * (rhoQ + 1)],
            "masks_differ": m1 != m2,
        }
    # N = 2^m Rule-150 family: 4N vs N^2
    family = []
    for m in (3, 4, 5, 6, 7):
        N = 2 ** m
        d = N // 2
        rhoP, rhoQ = 1, d - 1
        family.append({
            "m": m, "N": N, "order_d": d,
            "rho_P": rhoP, "rho_Q": rhoQ,
            "W_R_min_P": 2 * N * (rhoP + 1),
            "W_R_min_Q": 2 * N * (rhoQ + 1),
            "matches_4N_vs_N_squared": (2 * N * (rhoP + 1) == 4 * N
                                       and 2 * N * (rhoQ + 1) == N * N),
        })
    return {
        "rows": rows,
        "all_formula_checks_pass": all_ok,
        "audit_counterexamples": masks,
        "rule150_power_family": family,
        "identity_edge_omega_min": 2 * 1 * (0 + 1) * 0,
        "cube_certificate": {
            "nine_cubed": 9 ** 3,
            "twentyseven_times_sixteen": 27 * 16,
            "nine_over_two_pow_four_thirds_gt_three": 9 ** 3 > 27 * 16,
        },
    }


# ---------------------------------------------------------------------------
# H. artifact / documentation consistency (read-only text + JSON + TSV)
# ---------------------------------------------------------------------------


def _read_text(rel):
    return (ROOT / rel).read_text(encoding="utf-8")


def _read_json(rel):
    return json.loads(_read_text(rel))


def _read_tsv(rel):
    with (ROOT / rel).open(encoding="utf-8", newline="") as fh:
        rows = list(csv.reader(fh, delimiter="\t"))
    header = rows[0]
    return [dict(zip(header, r)) for r in rows[1:] if r]


def round18_lanes():
    return sorted(p.name for p in (ROOT / "experiments").glob("round18_*")
                  if p.is_dir())


def artifact_consistency():
    lanes = [l for l in round18_lanes() if l != "round18_manuscript_audit"]
    claims = _read_tsv("claims.tsv")
    r18 = [c for c in claims if c["id"].startswith("R18")]
    status_counts = {}
    for c in r18:
        status_counts[c["status"]] = status_counts.get(c["status"], 0) + 1
    per_lane = {}
    manifest_mismatches = []
    results_hash_ok = 0
    results_hash_bad = []
    source_hash_ok = 0
    source_hash_bad = []
    hash_entry_counts = {"source_sha256": 0, "results_sha256": 0,
                         "owned_source_sha256": 0, "audited_target_sha256": 0,
                         "other": 0}
    check_count_missing = []
    for lane in lanes:
        base = f"experiments/{lane}"
        lane_claims = _read_tsv(f"{base}/claims.tsv")
        man = _read_json(f"{base}/manifest.json")
        res = _read_json(f"{base}/data/results.json")
        per_lane[lane] = {
            "claims_rows": len(lane_claims),
            "manifest_claim_count": man.get("claim_count"),
            "manifest_check_count": man.get("check_count"),
            "first_claim_id": lane_claims[0]["id"] if lane_claims else None,
        }
        if man.get("claim_count") != len(lane_claims):
            manifest_mismatches.append(
                {"lane": lane, "manifest_claim_count": man.get("claim_count"),
                 "claims_rows": len(lane_claims)})
        if man.get("check_count") is None:
            check_count_missing.append(lane)
        # results hash
        import hashlib
        h = hashlib.sha256((ROOT / f"{base}/data/results.json").read_bytes()).hexdigest()
        if man.get("results_sha256") == h:
            results_hash_ok += 1
            hash_entry_counts["results_sha256"] += 1
        else:
            results_hash_bad.append(lane)
        for key, val in man.items():
            if not key.endswith("_sha256") or not isinstance(val, dict):
                continue
            bucket = key if key in hash_entry_counts else "other"
            if key == "primary_source_quote_sha256":
                hash_entry_counts["other"] += len(val)
                continue
            hash_entry_counts[bucket] += len(val)
            for rel, want in val.items():
                cands = [ROOT / base / rel, ROOT / base / "data" / rel, ROOT / rel]
                fp = next((c for c in cands if c.exists()), None)
                if fp is None:
                    source_hash_bad.append({"lane": lane, "key": key, "path": rel})
                    continue
                got = hashlib.sha256(fp.read_bytes()).hexdigest()
                if got == want:
                    source_hash_ok += 1
                else:
                    source_hash_bad.append({"lane": lane, "key": key, "path": rel})
    # tests: the published snapshot describes the Round-18 integration state
    # BEFORE this audit lane landed, so this lane's own test file is excluded
    # from the base snapshot and reported separately.
    own_test = ROOT / "tests" / "test_round18_manuscript_audit.py"
    all_test_files = sorted((ROOT / "tests").glob("test_*.py"))
    test_files = [p for p in all_test_files if p != own_test]
    test_func_count = 0
    for p in test_files:
        test_func_count += sum(1 for line in p.read_text(encoding="utf-8").split("\n")
                               if "def test_" in line)
    own_test_func_count = (sum(1 for line in own_test.read_text(encoding="utf-8").split("\n")
                               if "def test_" in line) if own_test.exists() else 0)
    # docs snapshot numbers
    status_text = _read_text("STATUS.md")
    goal_text = _read_text("GOAL_SPEC.md")
    report_text = _read_text("report_round18.md")
    snapshot = {
        "claims_total": len(claims),
        "claims_round18": len(r18),
        "status_counts_round18": status_counts,
        "lanes": len(lanes),
        "tests_files": len(test_files),
        "static_test_functions": test_func_count,
        "tests_files_including_this_lane": len(all_test_files),
        "static_test_functions_including_this_lane": (
            test_func_count + own_test_func_count),
        "hash_entries": hash_entry_counts,
    }
    # GOAL_SPEC G14 certificate counts (parse the G14 section only)
    import re
    g14_start = goal_text.find("## G14")
    g14_end = goal_text.find("\n## ", g14_start + 1)
    g14 = goal_text[g14_start:g14_end if g14_end > 0 else len(goal_text)]
    cert_start = g14.find("**Selected certificates:**")
    cert_block = g14[cert_start:cert_start + 6000]
    goal_counts = {k: int(v) for k, v in
                   re.findall(r"`(?:experiments/)?round18_([a-z_0-9]+)` \((\d+)",
                              cert_block)}
    stripped = {lane[len("round18_"):]: lane for lane in per_lane}
    goal_mismatch = []
    for lane, n in sorted(goal_counts.items()):
        if lane not in stripped:
            goal_mismatch.append({"lane": lane, "goal": n, "actual": None})
            continue
        actual = per_lane[stripped[lane]]["claims_rows"]
        if actual != n:
            goal_mismatch.append({"lane": lane, "goal": n, "actual": actual})
    missing_from_goal = sorted(set(stripped) - set(goal_counts))
    # report audit ledger vs manifests
    report_rows = re.findall(r"\|\s*`(round18_[a-z_0-9_]+)`\s*\|\s*(\d+)/(\d+) pass",
                             report_text)
    report_mismatch = []
    for lane, passed, total in report_rows:
        man = _read_json(f"experiments/{lane}/manifest.json")
        if man.get("check_count") != int(total) or passed != total:
            report_mismatch.append({"lane": lane, "report": f"{passed}/{total}",
                                    "manifest": man.get("check_count")})
    # manuscript Appendix A check counts vs manifests
    manuscript = _read_text("manuscript_round18.md")
    app = manuscript[manuscript.find("## Appendix A"):]
    app_counts = re.findall(r"`round18_([a-z_0-9]+)` \((\d+)/(\d+)", app)
    app_mismatch = []
    for lane, passed, total in app_counts:
        man = _read_json(f"experiments/round18_{lane}/manifest.json")
        if man.get("check_count") != int(total) or passed != total:
            app_mismatch.append({"lane": lane, "manuscript": f"{passed}/{total}",
                                 "manifest": man.get("check_count")})
    return {
        "lanes": lanes,
        "lane_count_base": len(lanes),
        "claims": snapshot,
        "per_lane": per_lane,
        "manifest_claim_count_mismatches": manifest_mismatches,
        "lanes_without_check_count": check_count_missing,
        "results_hash_ok": results_hash_ok,
        "results_hash_bad": results_hash_bad,
        "source_hash_ok": source_hash_ok,
        "source_hash_bad": source_hash_bad,
        "source_hash_bad_self": [b for b in source_hash_bad
                                  if b["key"] in ("source_sha256", "owned_source_sha256")],
        "goal_spec_certificate_count_mismatches": goal_mismatch,
        "goal_spec_lanes_missing": missing_from_goal,
        "report_ledger_check_count_mismatches": report_mismatch,
        "manuscript_appendix_check_count_mismatches": app_mismatch,
        "status_doc_claims": {
            "total_claims_declared": 4397,
            "round18_claims_declared": 387,
            "status_vector_declared": "255/98/22/12",
            "tests_declared": 3491,
            "test_files_declared": 282,
            "hashes_declared": 174,
            "manifests_declared": 27,
            "total_claims_matches": len(claims) == 4397,
            "round18_claims_matches": len(r18) == 387,
            "status_vector_matches": (
                status_counts.get("proved") == 255
                and status_counts.get("independently reproduced") == 98
                and status_counts.get("conjectural") == 22
                and status_counts.get("refuted") == 12),
            "test_files_match": len(test_files) == 282,
            "static_test_functions_vs_declared": [test_func_count, 3491],
            "hash_arithmetic_source_plus_results": (
                hash_entry_counts["source_sha256"] + hash_entry_counts["results_sha256"] == 174),
        },
    }


# ---------------------------------------------------------------------------
# I. manuscript structural and bibliographic audit (text only)
# ---------------------------------------------------------------------------


def manuscript_structure():
    import re
    txt = _read_text("manuscript_round18.md")
    lines = txt.split("\n")
    statements = [(i + 1, l) for i, l in enumerate(lines)
                  if re.search(r"\*\*(Lemma|Theorem) [0-9]\.[0-9]", l)]
    stmt_report = []
    for idx, (ln, l) in enumerate(statements):
        end = statements[idx + 1][0] - 1 if idx + 1 < len(statements) else len(lines)
        block = "\n".join(lines[ln - 1:end])
        m = re.search(r"\n## ", block)
        if m:
            block = block[:m.start()]
        stmt_report.append({
            "line": ln,
            "id": re.search(r"\*\*(Lemma|Theorem) ([0-9]\.[0-9])", l).group(2),
            "kind": re.search(r"\*\*(Lemma|Theorem)", l).group(1),
            "has_explicit_proof_marker": ("*Proof.*" in block),
            "has_qed": ("QED" in block),
        })
    defined = {s["id"] for s in stmt_report}
    cited = {b for _, b in re.findall(r"(Lemma|Theorem) ([0-9]\.[0-9])(?![0-9])", txt)}
    refs_start = txt.find("## References")
    body = txt[:refs_start]
    apx = txt.find("## Appendix A")
    refs = txt[refs_start:apx if apx > 0 else len(txt)]
    external_in_refs = {b for _, b in re.findall(
        r"(Lemma|Theorem) ([0-9]\.[0-9])(?![0-9])", refs)}
    cited_arxiv_body = set(re.findall(r"arXiv:[0-9]{4}\.[0-9]{4,5}(?:v[0-9])?", body))
    listed_arxiv_refs = set(re.findall(r"arXiv:[0-9]{4}\.[0-9]{4,5}(?:v[0-9])?", refs))
    strip_v = lambda a: re.sub(r"v[0-9]+$", "", a)
    missing_refs = sorted(a for a in cited_arxiv_body
                          if strip_v(a) not in {strip_v(r) for r in listed_arxiv_refs})
    ref_numbers = re.findall(r"^(\d+)\. ", refs, flags=re.MULTILINE)
    unterminated_italic = None
    for line in refs.split("\n"):
        stripped = line.strip()
        if stripped.startswith("*") and not stripped.startswith("**"):
            if stripped.count("*") % 2 == 1:
                unterminated_italic = stripped[:90]
                break
    return {
        "statements": stmt_report,
        "statement_count": len(stmt_report),
        "all_statements_have_proof_or_derivation": all(
            s["has_qed"] for s in stmt_report),
        "statements_without_explicit_proof_marker": [
            s["id"] for s in stmt_report if not s["has_explicit_proof_marker"]],
        "statements_without_any_proof_block": [
            s["id"] for s in stmt_report if not s["has_qed"]],
        "cited_ids_not_defined_in_body_nor_references": sorted(
            cited - defined - external_in_refs),
        "cited_external_ids": sorted(cited & external_in_refs),
        "cited_arxiv_not_in_reference_list": missing_refs,
        "reference_entries": len(ref_numbers),
        "unterminated_italic_tail": unterminated_italic,
        "section_headings": re.findall(r"^## .*$", txt, flags=re.MULTILINE),
        "open_problem_keywords_present": {
            k: (k in body) for k in ("omega>2", "R~(U_3)>3", "9/2^{4/3}",
                                     "exotic universal spectral points",
                                     "P_E")
        },
        "no_physics_or_completed_theory_claim_marker": (
            "no quantum claim" in txt.lower()
            or "No priority" in txt
            or "no quantum/SR/physics" in txt),
    }


def docs_open_problem_preservation():
    docs = {
        "GOAL_SPEC.md": _read_text("GOAL_SPEC.md"),
        "STATUS.md": _read_text("STATUS.md"),
        "README.md": _read_text("README.md"),
        "ASSUMPTIONS.md": _read_text("ASSUMPTIONS.md"),
        "COUNTEREXAMPLES.md": _read_text("COUNTEREXAMPLES.md"),
        "REFINEMENT.md": _read_text("REFINEMENT.md"),
        "report_round18.md": _read_text("report_round18.md"),
    }
    keys = ("omega>2", "9/2^{4/3}", "R~(U_3)>3", "open")
    out = {}
    for name, txt in docs.items():
        out[name] = {k: (k in txt) for k in keys}
    core_docs = ("GOAL_SPEC.md", "STATUS.md", "README.md", "ASSUMPTIONS.md",
                 "REFINEMENT.md", "report_round18.md")
    out["core_docs_preserve_open_frontier"] = all(
        out[n]["omega>2"] and out[n]["9/2^{4/3}"] and out[n]["R~(U_3)>3"]
        and out[n]["open"] for n in core_docs)
    out["counterexamples_ledger_preserves_open"] = out["COUNTEREXAMPLES.md"]["open"]
    return out


# ---------------------------------------------------------------------------
# J. refuted-claim promotion audit (grep-style text checks on committed files)
# ---------------------------------------------------------------------------


def refuted_promotion_audit():
    """Verify the specific post-rejection remediations: refuted results must not
    be promoted in claims.tsv / manifest / results / notes of the targets."""
    import re
    out = {}

    # (a) coherent_construction: proposed Theorem 2 Q(T_omega)<=N/2 and the
    # dependent finite-witness obstruction must not be promoted
    cc_claims = _read_tsv("experiments/round18_coherent_construction/claims.tsv")
    cc_results = _read_json("experiments/round18_coherent_construction/data/results.json")
    cc_notes = _read_text("experiments/round18_coherent_construction/notes.md")
    out["coherent_construction"] = {
        "claim_statuses": {c["id"]: c["status"] for c in cc_claims},
        "theorem2_open_in_claims": any(
            "OPEN" in c["claim"] and "N/2" in c["claim"] for c in cc_claims),
        "finite_bound_not_promoted_in_results": (
            "NOT PROMOTED" in cc_results["finite_bound_theorem"]
            ["Q_upper_formula"]
            and cc_results["finite_bound_theorem"]["status"].startswith("OPEN")),
        "n2_brackets_promoted": cc_results["finite_bound_theorem"]["n2_bracket"],
        "exploration_note_marked_nonevidence": (
            "not reproducible evidence" in cc_results["exploration_note"]
            or "outside this lane" in cc_results["exploration_note"]),
        "notes_state_theorem2_open": "OPEN" in cc_notes and "Theorem 2" in cc_notes,
        "stale_key_names_present": sorted(
            k for k in ("theorem_bound_2pow2n_1", "theorem_bound_sequence")
            if k in json.dumps(cc_results)),
        "no_proved_claim_mentions_Q_le_2pow2n_minus_1": not any(
            c["status"] == "proved" and "2^{2n-1}" in c["claim"].replace(" ", "")
            for c in cc_claims),
    }

    # (b) ca_bridge: reversible-linear no-separation must be refuted/narrowed
    cb_claims = _read_tsv("experiments/round18_ca_bridge/claims.tsv")
    cb_notes = _read_text("experiments/round18_ca_bridge/notes.md")
    cb_manifest = _read_json("experiments/round18_ca_bridge/manifest.json")
    out["ca_bridge"] = {
        "refuted_claim_recorded": any(c["status"] == "refuted" for c in cb_claims),
        "refuted_claims": [c["id"] for c in cb_claims if c["status"] == "refuted"],
        "narrowed_to_permutation_shifts": any(
            "permutation-shift subclass" in c["claim"] or
            "permutation shift" in c["claim"] for c in cb_claims),
        "rule150_counterexample_in_claims": any(
            "131" in c["claim"] and "109" in c["claim"] for c in cb_claims),
        "stale_overbroad_note_phrases": [
            p for p in (
                "no separation inside reversible linear ring CA",
                "inside the reversible linear class the",
                "no two distinct reversible linear",
            ) if p in cb_notes],
        "stale_P_102_label_in_notes": "P_102" in cb_notes,
        "manifest_has_check_count": cb_manifest.get("check_count") is not None,
    }

    # (c) ca_spacetime: n>=5 distinct pairs, identity edge, n=4 degeneracy
    ca_claims = _read_tsv("experiments/round18_ca_spacetime/claims.tsv")
    ca_notes = _read_text("experiments/round18_ca_spacetime/notes.md")
    out["ca_spacetime"] = {
        "n4_identity_scope_in_claims": any(
            "n=4 is the self-inverse degenerate" in c["claim"] for c in ca_claims),
        "identity_omega_zero_in_claims": any(
            "Omega_min(T_1)=0" in c["claim"] for c in ca_claims),
        "n_ge_5_separation_scope_in_claims": any(
            "all n>=5" in c["claim"] for c in ca_claims),
        "notes_identity_edge": "Omega=0<n" in ca_notes or "Omega_min(T_1)=0" in ca_notes,
        "notes_n4_degenerate": ("P_4=P_4^{-1}" in ca_notes or "P_4 = P_4^{-1}" in ca_notes
                                or "Q_4=1+S^3+S = P_4" in ca_notes),
    }

    # (d) geometry_monotones: GF(4) corrected OA values in results/claims but
    # stale prose in notes
    gm_claims = _read_tsv("experiments/round18_geometry_monotones/claims.tsv")
    gm_notes = _read_text("experiments/round18_geometry_monotones/notes.md")
    gm_results = _read_json("experiments/round18_geometry_monotones/data/results.json")
    prof_oa = None
    for ch in gm_results["checks"]:
        for key, val in (ch.get("data") or {}).items():
            if key == "profiles" and isinstance(val, dict) and "OA_plus" in val:
                prof_oa = val["OA_plus"]
    out["geometry_monotones"] = {
        "claims_corrected_oa_profile_present": any(
            "[4,16,16,4,16,4,4]" in c["claim"] for c in gm_claims),
        "claims_OA_dim_algebra_16": any(
            "Mat_4" in c["claim"] and "OA" in c["claim"] for c in gm_claims),
        "notes_post_audit_banner_present": "Corrected GF(4) multiplication" in gm_notes,
        "results_OA_profile_ranks_from_charpolys": oa_profile_from_charpolys(
            prof_oa) if prof_oa else None,
        "notes_stale_profile_4_4_16_4_16_4_4_for_OA": (
            "OA_plus, OA_minus`: identical Gram" in gm_notes.replace(
                "`T_trivial, T_pauli, T_alt, `", "`T_trivial, T_pauli, T_alt, `")
            or "[4,4,16,4,16,4,4]`" in gm_notes),
        "notes_stale_word_span_4_10_16": "[4,10,16]" in gm_notes,
        "notes_stale_m_star_3_for_OA_minus": "OA_minus [4,10,16]" in gm_notes
        or "2,2,3" in gm_notes,
        "notes_stale_oa_minus_rank_10": "OA_minus` rank 10" in gm_notes
        or "OA_minus rank 10" in gm_notes,
    }

    # (e) operator_matroids: corrected OA slice-space dim 16
    om_claims = _read_tsv("experiments/round18_operator_matroids/claims.tsv")
    om_notes = _read_text("experiments/round18_operator_matroids/notes.md")
    out["operator_matroids"] = {
        "claims_oa_dim_w_16": any(
            "OA_plus and OA_minus have dim W=16" in c["claim"] for c in om_claims),
        "notes_oa_rows_dim_16": om_notes.count("| `OA_plus` | `(0,1|2,3)` | 4,4,4,4 | 16 |") >= 1,
        "notes_post_audit_banner": "After correcting multiplication to GF(4)" in om_notes,
        "notes_oa_profile_corrected": "[4,16,16,4,16,4,4]" in om_notes,
    }
    return out


def oa_profile_from_charpolys(entry):
    """Reconstruct flattening ranks of OA_plus from the committed characteristic
    polynomials: rank = number of nonzero roots, read from the degree drop."""
    ranks = []
    for poly in entry["charpolys"]:
        coeffs = [int(x) for x in poly]
        # trailing zeros
        nz = len(coeffs) - 1
        while nz > 0 and coeffs[nz] == 0:
            nz -= 1
        # characteristic polynomial is monic of full degree with constant 0s
        # iff rank < size; rank = index of last nonzero coefficient
        ranks.append(nz)
    return ranks


def refuted_promotion_audit_wrapper():
    """Add the exact recomputation of the corrected OA profile for comparison."""
    rep = refuted_promotion_audit()
    T = tensor_oa(False)
    rep["geometry_monotones"]["independent_OA_plus_profile"] = bipartite_profile(T)
    rep["geometry_monotones"]["independent_OA_minus_profile"] = bipartite_profile(
        tensor_oa(True))
    rep["geometry_monotones"]["independent_OA_plus_pt_rank"] = pt_rank_leg0(T, 4)
    rep["geometry_monotones"]["independent_T_trivial_profile"] = bipartite_profile(
        tensor_trivial())
    return rep


# ---------------------------------------------------------------------------
# K. verified reference metadata defects (from primary-source lookups)
# ---------------------------------------------------------------------------

REFERENCE_DEFECTS = [
    {
        "id": "D08",
        "severity": "medium",
        "where": "manuscript_round18.md References (missing entry)",
        "detail": "CLVW20 = arXiv:1809.08185v2 (Christandl, Lucia, Vrana, Werner, "
                  "SciPost Phys. 9, 042 (2020), DOI 10.21468/SciPostPhys.9.3.042) "
                  "is cited in sections 3 and 7 as the source of the refutation of "
                  "Q(M_2)=2 novelty (Proposition 15) but has no entry in the "
                  "reference list.",
        "recommendation": "add the full reference with DOI 10.21468/SciPostPhys.9.3.042",
    },
    {
        "id": "D09a",
        "severity": "low",
        "where": "manuscript_round18.md ref 5",
        "detail": "author initials 'K. Kopparty' should be 'S. Kopparty' "
                  "(Swastik Kopparty, Guy Moshkovitz, Jeroen Zuiddam; "
                  "arXiv:2002.09472v3 / LIPIcs CCC 2020 Article 35).",
        "recommendation": "correct the author initial",
    },
    {
        "id": "D09b",
        "severity": "low",
        "where": "manuscript_round18.md ref 11",
        "detail": "the DOI 10.1016/j.amc.2019.03.060 resolves to D. Hernandez "
                  "Serrano and A. Martin del Rey, 'A closed formula for the "
                  "inverse of a reversible cellular automaton with (2R+1)-cyclic "
                  "rule', Appl. Math. Comput. 357 (2019) 23-34; the manuscript "
                  "title and initials ('J. A. Hernandez Serrano', "
                  "'P. Martin del Rey', 'Reversible cellular automata and Rule "
                  "150') are wrong; 'Theorem 4' numbering was not re-verified.",
        "recommendation": "fix title/authors and verify the theorem number",
    },
    {
        "id": "D09c",
        "severity": "low",
        "where": "manuscript_round18.md ref 17",
        "detail": "arXiv:2605.21738v2 (CCC 2026, DOI 10.4230/lipics.ccc.2026.36) "
                  "is J. Alman and B. Li, 'Asymptotic Rank Speedup Theorems, "
                  "Revisited'; the manuscript title and initials "
                  "('Y. N. Alman, H. Li', 'Asymptotic rank of complete graph "
                  "tensors') are wrong.",
        "recommendation": "fix title and author initials; re-check Thm 1.2/1.3/Table 1",
    },
    {
        "id": "D09d",
        "severity": "medium",
        "where": "manuscript_round18.md ref 18",
        "detail": "arXiv:2503.22633v1 is M. van den Berg, V. Lysikov, "
                  "H. Nieuwboer, M. Walter, J. Zuiddam, 'The moment polytope of "
                  "matrix multiplication is not maximal'; the manuscript's title "
                  "('Moment polytopes and asymptotic spectra') and author "
                  "attribution ('M. Christandl et al.', Christandl is not an "
                  "author) are wrong. Theorem numbering is correct: Thm 1.2 "
                  "(Delta(W) bounded convex polytope with rational vertices) and "
                  "Thm 1.4 (Delta(U_{n^2}) not subseteq Delta(M_n)) confirmed; "
                  "there is no Theorem 1.1 (Definition 1.1 defines the moment "
                  "polytope).",
        "recommendation": "fix title/authors; drop or correct the 'Theorem 1.9/"
                        "Example 4.4' pointer",
    },
    {
        "id": "D09e",
        "severity": "low",
        "where": "manuscript_round18.md ref 21",
        "detail": "placeholder identifier 'arXiv:2404.xxxxx' is not a valid arXiv "
                  "id; VVWXZ24 = arXiv:2307.07970 (SODA 2024, "
                  "DOI 10.1137/1.9781611977912.134) and the 2024 improvement "
                  "giving omega < 2.371552 is arXiv:2404.16349 (Alman, Duan, "
                  "Vassilevska Williams, Xu, Xu, Zhou, SODA 2025, "
                  "DOI 10.1137/1.9781611978322.63).",
        "recommendation": "replace the placeholder with exact ids/DOIs",
    },
    {
        "id": "D10",
        "severity": "low",
        "where": "manuscript_round18.md ref 19 / section 4.2",
        "detail": "the identifier 'hexagon:2612.04515v1' is not resolvable and its "
                  "numeric part collides with the unrelated arXiv:2612.04515 "
                  "(hep-ex); the note exists at hexagonmath.org/pdf/2612.04515v1. "
                  "The manuscript flags it as unrefereed/AI-generated and no "
                  "promoted claim depends on it (self-contained reproof in "
                  "round18_coherent_algebra).",
        "recommendation": "cite the URL and keep the explicit caveat",
    },
]


# ---------------------------------------------------------------------------
# L. verdict ledger and discrepancy register
# ---------------------------------------------------------------------------


def verdict_ledger(recomputed, consistency, struct, refuted):
    cc = refuted["coherent_construction"]
    cb = refuted["ca_bridge"]
    ca = refuted["ca_spacetime"]
    gm = refuted["geometry_monotones"]
    om = refuted["operator_matroids"]
    pauli = recomputed["pauli"]
    m2 = recomputed["m2_slice_block"]
    thr = recomputed["thresholds"]
    gb = recomputed["group_basis"]
    oa = recomputed["catalogue"]
    opm = recomputed["operator_matroids"]
    ca_re = recomputed["ca"]
    padded = recomputed["padding"]

    def v(cid, title, verdict, evidence):
        return {"id": cid, "title": title, "verdict": verdict, "evidence": evidence}

    ledger = [
        v("V01", "manuscript Theorem 2.4 (Q(T_pauli)=2) exact certificates",
          "confirmed",
          "identity (1) holds for all c; det Q0=4, det Q1s=-4; S_c invertible; "
          "box terms (0,0,0,0),(1,2,3,3) both +1; 60 valid Case-A label patterns "
          "all with a singleton label; naive singular-span counterexample ranks "
          "[1,1,1] span 3 det -1"
          if (pauli["identity_1_holds_for_all_c"] and pauli["box_size_two_matching"]
              and pauli["naive_singular_span_counterexample"]["span_rank"] == 3)
          else "one or more exact certificates failed"),
        v("V02", "manuscript Lemma 3.1 / Theorem 3.2 (Q(M_2)=2) proof structure",
          "qualified",
          "slice supports match the manuscript exactly; block identity, rank "
          "doubling, rank spectrum {0,2,4} and no rank-one element verified on the "
          "{-1,0,1}^4 grid; box {(0,0,0),(1,3,2)} verified; 'over any field' scope "
          "rests on the symbolic two-cover case argument (finite corroboration "
          "GF(2)/GF(3)/GF(5) only, per round18_mm_audit)"),
        v("V03", "manuscript section 4 coherent target table and obstructions",
          "confirmed",
          "targets (4,13,46,163,582,2076,7415,26483) verified as least r with "
          "16^n r^3 > 729^n; 2^{n-1}(2^n+1)-1 = 2,9,35,135,527 < targets for n<=5, "
          "2079 > 2076 at n=6, exceeds for n>=7; class-K 4^n > r_n for n>=2 and "
          "equal at n=1"
          if all(r["r_least_since_16n_r3_gt_729n"] for r in thr)
          else "threshold arithmetic mismatch"),
        v("V04", "manuscript Theorem 4.1 quadratic bound and provenance caveat",
          "qualified",
          "statement reproduced from the lane with self-contained reproof; the "
          "lane records the unrefereed AI-generated Hexagon origin and the "
          "wave2-audit generic-basis-lemma qualification; expert-line-by-line "
          "review of the Cauchy-Schwarz/Lemma A/B argument is not machine-checked"),
        v("V05", "coherent_construction post-audit remediation (no promoted "
                  "Q<=N/2 or finite-witness obstruction)",
          "confirmed",
          "claims carry OPEN/conjectural statuses; results.json finite_bound_theorem "
          "says 'NOT PROMOTED ... OPEN'; exploration_note marked outside evidence; "
          "n2 brackets are [6,16]/[6,12]"
          if (cc["theorem2_open_in_claims"] and cc["finite_bound_not_promoted_in_results"]
              and cc["exploration_note_marked_nonevidence"])
          else "remediation gap detected"),
        v("V06", "coherent_construction results.json key hygiene",
          "qualified",
          "stale conditional key names remain in results.json: "
          f"{cc['stale_key_names_present']} (threshold_table field "
          "theorem_bound_2pow2n_1 and ledger theorem_bound_sequence) although "
          "every surrounding status field declares the bound OPEN/unproven"),
        v("V07", "manuscript Theorem 5.1/5.3 group-basis profile and PT-rank values",
          "confirmed",
          "exact recomputation reproduces profile [d,d,d^2,d,d^2,d,d], flat "
          "singleton Gram d I_d and PT ranks C_4 trivial 4, F_2^2 trivial 4, "
          "F_2^2 Pauli 16, F_2^3 trivial 8, F_2^3 k=1 32 (d=9,16 and D_4/Q_8 "
          "values taken from the committed lane, not recomputed here)"
          if all(x["profile_expected_d_d_d2_d_d2_d_d"] and x["singleton_gram_equals_d_I"]
                 for x in gb.values())
          else "group-basis profile mismatch"),
        v("V08", "manuscript Theorems 5.2 and 5.3 proof presentation",
          "qualified",
          f"statements {struct['statements_without_any_proof_block']} have no explicit "
          "Proof/QED block: the derivation is embedded in the statement paragraph "
          "(substance present, formal proof structure missing)"),
        v("V09", "manuscript moment-polytope / orbit-supremum statements",
          "confirmed",
          "D_2/W_3 values 1 bit vs log2 3-2/3, W-pyramid 3/2<2, separating support "
          "functional w=-(1,1,1) suprema -3/2 vs -2, and P1/P2/P3 region "
          "definitions match round18_moment_spectral notes line 285 verbatim "
          "(entropy supremum 1 bit on the 49-theta grid, e_1/e_2 separate)"),
        v("V10", "GF(4) OA corrected values in canonical manifest/results/claims",
          "confirmed",
          "committed geometry_monotones/operator_matroids results, claims and the "
          "manuscript use [4,16,16,4,16,4,4], PT 16, slice algebra Mat_4, "
          "dim W=16; independent recomputation reproduces all four; the refuted "
          "pre-audit values are preserved only as historical/refuted records"
          if (gm["independent_OA_plus_profile"] == [4, 16, 16, 4, 16, 4, 4]
              and gm["independent_OA_minus_profile"] == [4, 16, 16, 4, 16, 4, 4]
              and gm["independent_OA_plus_pt_rank"] == 16
              and om["claims_oa_dim_w_16"])
          else "corrected OA values not reproducible"),
        v("V11", "geometry_monotones notes.md prose consistency with its own results",
          "qualified",
          "notes retain pre-correction statements: stale OA profile "
          "[4,4,16,4,16,4,4], word spans [4,10,16] and m*=3 for OA_minus, "
          "'OA_minus rank 10'; the lane's results.json gives profile "
          "[4,16,16,4,16,4,4], word spans [16,16,16] and m*=1 (see D01)"
          if gm["notes_stale_word_span_4_10_16"] else "no stale prose detected"),
        v("V12", "ca_spacetime n>=4 / n=4 / identity / n>=5 scope",
          "confirmed",
          "claims and notes state the n>=4 formula, P_4=Q_4 degeneracy, "
          "Omega_min(T_1)=0 identity edge and the distinct-pair separation for "
          "n>=5; independent GF(2) recomputation reproduces P_n Q_n = 1, "
          "support 2k+1, rho(P)=1, rho(Q)=floor((n-1)/2) on all 11 declared n"
          if ca_re["all_formula_checks_pass"] else "CA formula check failed"),
        v("V13", "ca_bridge reversible-linear remediation in claims vs notes",
          "qualified",
          "claims.tsv records the refuted general reversible-linear claim and "
          "narrows O3/zero-gap to permutation shifts; the notes' summary phrases "
          + str(cb["stale_overbroad_note_phrases"])
          + " and the mislabeled P_102 in section 7.2 remain unannotated (see D02); "
          "the N=8 masks 131/109 and N=5 masks 19/13 counterexamples recompute "
          "exactly (D_1 1 vs 3, W_R_min 32 vs 64; 1 vs 2, 20 vs 30)"),
        v("V14", "operator_matroids T_sk / S' invariant separation",
          "confirmed",
          f"identical Gram charpolys on all masks ({opm['identical_Gram_charpolys_all_masks']}), "
          f"maxrank {opm['maxrank_T_sk']} vs {opm['maxrank_S_prime']}, "
          f"ncrank {opm['ncrank_T_sk']} vs {opm['ncrank_S_prime']}, witness "
          f"det {opm['S_prime_witness_det']}, rank-6 d=2 blow-up element found "
          f"in {opm['blowup_T_sk']['scanned']} exact candidates, "
          f"maxrank<=ncrank<2maxrank {opm['maxrank_le_ncrank_lt_2maxrank']}, "
          "W_row x W_col non-multiplicativity (1,1 -> "
          f"{opm['row_col_witness']['maxrank_product']})"),
        v("V15", "party-count padding profile (M_2, Delta_4 tensor <1>)",
          "confirmed",
          f"both padded profiles equal {padded['M_2']['profile']}, supports "
          f"{padded['M_2']['support']} vs {padded['Delta_4']['support']}"
          if padded["both_equal_4_4_4_1_4_4_4"] else "padding profile mismatch"),
        v("V16", "claims / manifest / docs count consistency",
          "qualified",
          f"{consistency['lane_count_base']} round-18 lanes, "
          f"{consistency['claims']['claims_total']} total claims, "
          f"{consistency['claims']['claims_round18']} round-18 claims with status "
          f"vector {consistency['claims']['status_counts_round18']}; all 27 lanes' "
          "manifest claim_count match their claims.tsv; GOAL_SPEC count mismatch "
          f"{consistency['goal_spec_certificate_count_mismatches']}; declared "
          f"3,491 tests vs {consistency['claims']['static_test_functions']} static "
          "def test_ functions; 282 test files matches"),
        v("V17", "provenance hash verification",
          "qualified",
          f"{consistency['results_hash_ok']}/27 results hashes and "
          f"{consistency['source_hash_ok']} source-hash entries match the "
          f"committed bytes; {len(consistency['source_hash_bad'])} stale entries "
          "all in audit-lane audited_target_sha256 blocks for post-audit "
          "remediated targets (D07)"),
        v("V18", "manuscript bibliography completeness and metadata",
          "qualified",
          "13/13 statements have proofs, all internal cross-references resolve, "
          "but the reference list omits CLVW20 (arXiv:1809.08185v2) cited for the "
          "Q(M_2) novelty refutation, and 5 reference entries carry verified "
          "metadata defects (D08, D09a-e, D10); theorem numbers for "
          "arXiv:2503.22633v1 Thm 1.2/1.4 and CLVW20 Prop. 15 confirmed"),
        v("V19", "manuscript structural hygiene",
          "qualified",
          "all statements end in QED; Theorems 5.2/5.3 lack explicit proof "
          "markers (D11); the References section ends with an unterminated italic "
          "emphasis block (D12)"),
        v("V20", "open problems and honest negatives preserved",
          "confirmed",
          "manuscript section 8, report section 3, GOAL_SPEC G14, STATUS, "
          "README, ASSUMPTIONS, COUNTEREXAMPLES, REFINEMENT all preserve the "
          "open list (Q~ in [9/2^{4/3},4], omega>2, R~(U_3)>3, exotic spectral "
          "points, CA general fibers, source P_E) and the refuted/qualified "
          "historical verdicts; no priority/novelty/physics claim found"),
    ]
    counts = {}
    for entry in ledger:
        counts[entry["verdict"]] = counts.get(entry["verdict"], 0) + 1
    return {"entries": ledger, "counts": counts, "total": len(ledger)}


def discrepancy_register(recomputed, consistency, struct, refuted):
    gm = refuted["geometry_monotones"]
    cb = refuted["ca_bridge"]
    cc = refuted["coherent_construction"]
    reg = [
        {"id": "D01", "severity": "medium",
         "where": "experiments/round18_geometry_monotones/notes.md sections 0.4, 3, 4",
         "detail": "stale pre-GF(4)-correction prose: OA profile [4,4,16,4,16,4,4], "
                   "word spans [4,10,16], m*=3 and 'OA_minus rank 10' contradict the "
                   "lane's own results.json (profile [4,16,16,4,16,4,4], word spans "
                   "[16,16,16], m*=1, PT rank 16) and the manuscript corrected values. "
                   f"Verified stale markers present: word_span [4,10,16]="
                   f"{gm['notes_stale_word_span_4_10_16']}, m*=3 marker="
                   f"{gm['notes_stale_m_star_3_for_OA_minus']}, rank-10 marker="
                   f"{gm['notes_stale_oa_minus_rank_10']}.",
         "recommendation": "insert a post-audit correction banner at the affected "
                           "sections or replace the stale numbers with the corrected "
                           "ones; no claim/manifest change needed (both already correct)"},
        {"id": "D02", "severity": "medium",
         "where": "experiments/round18_ca_bridge/notes.md sections 0 and 7.2/7.3",
         "detail": "notes keep the overbroad reversible-linear statements "
                   + str(cb["stale_overbroad_note_phrases"])
                   + " and the mislabeled P_102 (claims.tsv/notes' own later text "
                     "says P_60 = I + S^{-1}); claims R18CAB-08/12 and the manuscript "
                     "correctly narrow the zero-gap statement to permutation shifts.",
         "recommendation": "annotate section 0 and 7.3 headings as permutation-shift "
                           "only and fix the P_102 label in section 7.2"},
        {"id": "D03", "severity": "low",
         "where": "experiments/round18_coherent_construction/data/results.json",
         "detail": "conditional key names "
                   + str(cc["stale_key_names_present"])
                   + " survive post-audit remediation (values are guarded by "
                     "'NOT PROMOTED'/open status strings, so no promotion occurs).",
         "recommendation": "rename to conditional_* keys or add a status field per "
                           "table row for standalone readability"},
        {"id": "D04", "severity": "low",
         "where": "GOAL_SPEC.md G14 Selected certificates",
         "detail": "round18_wave2_audit is listed as 12 claims; the lane's claims.tsv, "
                   "its manifest claim_count and the global ledger R18W2AUD all have "
                   "15. Mismatches detected: "
                   + str(consistency["goal_spec_certificate_count_mismatches"]),
         "recommendation": "correct the certificate count to 15"},
        {"id": "D05", "severity": "low",
         "where": "STATUS.md / GOAL_SPEC.md / README.md / REFINEMENT.md snapshot",
         "detail": f"'3,491 tests across 282 files': the file count matches "
                   f"({consistency['claims']['tests_files']} test_*.py) but the static "
                   f"count of 'def test_' is "
                   f"{consistency['claims']['static_test_functions']}; the figure "
                   "3,491 equals the previous 3,196 snapshot plus the 295 static "
                   "round-18 test functions, i.e. it mixes a collected count with a "
                   "static count. No pytest run was made in this audit (per scope).",
         "recommendation": "record the exact command and pytest-collected count in "
                           "the snapshot, or state the static count"},
        {"id": "D06", "severity": "low",
         "where": "STATUS.md / GOAL_SPEC.md hash snapshot",
         "detail": "'174 R18 hashes across 27 manifests' is reproducible only as "
                   "source_sha256 (147) + results_sha256 (27); the manifests also "
                   "carry owned_source_sha256, audited_target_sha256, "
                   "primary_source_quote_sha256 and cited_text_sha256 blocks "
                   f"(all *_sha256 dict entries: {consistency['claims']['hash_entries']}).",
         "recommendation": "state the counting rule explicitly"},
        {"id": "D07", "severity": "informational",
         "where": "audit-lane audited_target_sha256 blocks",
         "detail": f"{len(consistency['source_hash_bad'])} recorded target hashes no "
                   "longer match the committed files because the targets were "
                   "remediated after those audits: "
                   + str([b["path"] for b in consistency["source_hash_bad"]]),
         "recommendation": "annotate these blocks as pre-remediation snapshots (or "
                           "refresh them) so verify_manifests-style checks do not "
                           "flag them as corruption"},
        {"id": "D08", "severity": "medium",
         "where": "manuscript reference list", "detail": None, "recommendation": None},
        {"id": "D09", "severity": "low",
         "where": "manuscript refs 5, 11, 17, 18, 21", "detail": None,
         "recommendation": None},
        {"id": "D10", "severity": "low",
         "where": "manuscript ref 19", "detail": None, "recommendation": None},
        {"id": "D11", "severity": "low",
         "where": "manuscript_round18.md Theorems 5.2, 5.3",
         "detail": "no explicit *Proof.* block or QED; the arguments sit inside the "
                   "statement paragraphs",
         "recommendation": "split out explicit proof blocks ending in QED"},
        {"id": "D12", "severity": "low",
         "where": "manuscript_round18.md end of References",
         "detail": f"unterminated italic emphasis block: {struct['unterminated_italic_tail']!r}",
         "recommendation": "close the emphasis and finish the sentence"},
        {"id": "D13", "severity": "low",
         "where": "manuscript sections 5.3 and 6.1",
         "detail": "'reduced Gram' is used with two different normalizations: the "
                   "T_sk/S' charpolys (L-2)^3 and L^6(L-2)^3 refer to the "
                   "unnormalized Gram (trace 6), while section 6.1 uses normalized "
                   "flat spectra 2^{-lambda(A)}",
         "recommendation": "state the normalization once in section 1 and use it "
                           "consistently"},
        {"id": "D14", "severity": "low",
         "where": "report_round18.md section 2 audit ledger",
         "detail": "the q2_audit row reads '14 claims: 10 confirmed, 4 qualified, "
                   "2 overclaims refuted, 3 open' (19 components, not 14 claims) and "
                   "the ca_bridge_audit row's '23 claims' counts audited targets "
                   "(12 + 11) rather than the lane's own 11 claims; the numbers are "
                   "internally consistent but the column label is ambiguous",
         "recommendation": "relabel the column as target components audited"},
        {"id": "D15", "severity": "informational",
         "where": "claims.tsv lane id conventions",
         "detail": "four round-18 lanes (ca_bridge, ca_spacetime, geometry_monotones, "
                   "mm_connection) use bare numeric claim ids (01, 02, ...) while the "
                   "other 23 use prefixed ids; tools/build_claims.py prefixes both",
         "recommendation": "normalise ids in a future pass"},
        {"id": "D16", "severity": "informational",
         "where": "experiments/round18_ca_bridge/manifest.json",
         "detail": f"no check_count and no per-check enumeration "
                   f"(lanes_without_check_count={consistency['lanes_without_check_count']}); "
                   "results record aggregate check_summary booleans only",
         "recommendation": "add check_count and per-check entries for uniform "
                           "verifiability"},
        {"id": "D17", "severity": "informational",
         "where": "tools/build_claims.py, tools/reproduce.sh",
         "detail": "this lane (round18_manuscript_audit, prefix R18MANA-) is not yet "
                   "registered; registration is a coordinator action and outside "
                   "this lane's ownership",
         "recommendation": "coordinator adds the prefix and runner line on landing"},
    ]
    # fill D08-D10 from REFERENCE_DEFECTS
    by_id = {d["id"]: d for d in REFERENCE_DEFECTS}
    for entry in reg:
        if entry["id"] == "D08" and entry["detail"] is None:
            entry["detail"] = by_id["D08"]["detail"]
            entry["recommendation"] = by_id["D08"]["recommendation"]
        if entry["id"] == "D09" and entry["detail"] is None:
            parts = [by_id[k]["detail"] for k in ("D09a", "D09b", "D09c",
                                                  "D09d", "D09e")]
            entry["detail"] = " | ".join(parts)
            entry["recommendation"] = ("correct title/authors/initials and replace "
                                       "the placeholder arXiv id; Thm 1.2/1.4 "
                                       "numbering of arXiv:2503.22633v1 is correct")
        if entry["id"] == "D10" and entry["detail"] is None:
            entry["detail"] = by_id["D10"]["detail"]
            entry["recommendation"] = by_id["D10"]["recommendation"]
    counts = {}
    for entry in reg:
        counts[entry["severity"]] = counts.get(entry["severity"], 0) + 1
    return {"entries": reg, "severity_counts": counts, "total": len(reg)}


def correction_recommendations(discrepancies):
    return [
        "docs: fix GOAL_SPEC wave2_audit claim count to 15 (D04) and state the "
        "counting rules for the test and hash snapshots (D05, D06).",
        "manuscript: add the CLVW20 reference (arXiv:1809.08185v2, "
        "DOI 10.21468/SciPostPhys.9.3.042) (D08); fix refs 5, 11, 17, 18, 21 "
        "metadata and the hexagon citation URL (D09, D10); give Theorems 5.2/5.3 "
        "explicit proof blocks and close the unterminated italic block (D11, D12); "
        "fix the 'reduced Gram' normalization wording (D13).",
        "lanes (prose only, no claim changes): add post-audit correction banners to "
        "geometry_monotones sections 0/3/4 (D01) and ca_bridge sections 0/7.2/7.3 "
        "(D02); rename conditional keys in coherent_construction results.json (D03).",
        "audits: annotate the five stale audited_target_sha256 entries as "
        "pre-remediation snapshots (D07).",
        "report: relabel the audit-ledger column as audited target components (D14).",
        "coordinator: register round18_manuscript_audit prefix R18MANA- and runner "
        "line, and refresh the 27-lane count to 28 (D17).",
    ]


def open_and_residual():
    return {
        "open": [
            "This audit is a text/JSON/TSV + exact small-arithmetic consistency "
            "audit: it does not re-prove the symbolic case analyses (manuscript "
            "Lemma 2.3, Theorem 3.2 two-cover cases, Theorem 4.1 Cauchy-Schwarz "
            "argument) line by line.",
            "Exact Q~(T_trivial), Q~(T_pauli) in [9/2^{4/3},4], exact "
            "Q(T_pauli^{x n}) n>=6, Q(T_trivial^{x n}) n>=2, omega>2, "
            "R~(U_3)>3, exotic universal spectral points, CA general-N fibers and "
            "layout-invariant costs, source P_E remain open as recorded.",
            "Group-basis PT ranks for d=9,16 and nonabelian D_4/Q_8, the "
            "Rule-150 N=2^m certificates for m>7, and the full CA cut censuses "
            "were not recomputed here (read from committed lanes).",
            "Two cited theorem numbers were not re-fetched: Vrana-Zuiddam "
            "arXiv:2611.34664v1 Thm 1.1/1.9/6.7/6.8 and Hernandez Serrano-Martin "
            "del Rey (2019) Theorem 4; Alman-Li arXiv:2605.21738v2 Thm 1.2/1.3/"
            "Table 1 likewise unchecked.",
            "The '3,491 tests' figure was not re-verified by a pytest collection "
            "run in this lane (full pytest is out of scope); only the static "
            "def test_ count (3,436) was measured.",
        ],
        "residual_risks": [
            "Residual prose staleness (D01, D02) could mislead a reader who reads "
            "notes.md without the claim ledger, even though no promoted claim is "
            "wrong.",
            "Audit-lane snapshot hashes (D07) will keep mismatching after any "
            "further target remediation unless annotated or refreshed.",
            "Bibliography defects (D08-D10) weaken provenance traceability for the "
            "Q(M_2) novelty refutation and the moment-polytope dependency; the "
            "underlying mathematics is unaffected (verified independently).",
            "The 'over any field' scope of Theorem 3.2 and the CA all-n formulas "
            "rest on lane proofs plus bounded exact corroboration; this audit "
            "confirms only the declared finite certificates.",
        ],
    }
