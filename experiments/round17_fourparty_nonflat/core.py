"""Round-17 Wave-4 lane `round17_fourparty_nonflat` (prefix R17FOUR2-).

Exact core (standard library only).  All arithmetic is exact:
  * Python integers;
  * ``fractions.Fraction``;
  * Gaussian rationals Q(i) represented as pairs of Fractions (used for the
    non-flat complex-conjugate 4-qubit pair; no floating point anywhere).

Contents
--------
1.  Exact rational / Gaussian-rational linear algebra (rank, Faddeev-LeVerrier
    characteristic polynomial over Q(i)).
2.  Exact labelled bipartition spectral profiles for 4-party tensors over
    Q(i): rank, flatness, exact characteristic polynomial of the normalised
    reduced state on all 14 labelled nontrivial cuts A|A^c.
3.  Twisted order-4 group-basis tensors on G = Z_2 x Z_2:
    T_omega = sum_{a,b} omega(a,b) |a, b, a+b, a+b>.
    * resolution of the committed round17_isospectral pair
      (trivial cocycle vs alpha(a,b)=(-1)^(a1 b2 + a2 b1)):
      explicit local diagonal unitary equivalence and coboundary certificate;
    * the genuine nondegenerate M_2(C) cocycle omega(a,b)=(-1)^(a1 b2):
      matched complete labelled profile, exact rank 16, balanced/concise/
      connected, separated from the trivial tensor by the exact partial-
      transpose rank invariant of rho_{01} (4 vs 16);
    * exact enumeration of the 16 normalised +-1 2-cocycles on Z_2 x Z_2 and
      their 8 local-diagonal +-1 gauge classes (size 2 each), with the
      partial-transpose invariant split 8/8.
4.  Flatness / class-K blindness and complex-conjugation invariance of the
    constructive class K (statements plus exact rank-sum evaluations).
5.  Non-flat 4-qubit balanced rectangle family on support
    {0000, 0011, 1100, 1111}: exact balance lemma, matched complete profile
    for the complex-conjugate pair T=(1+i,1,1,1+i) and conj(T), non-flat 2|2
    cuts, exact tensor rank 4, and the exact degree-(3,3) local-unitary
    invariant (42 +- 4i) proving T and conj(T) are not LU/GL equivalent and
    are restriction-incomparable by 1-uniform restriction rigidity.
    Bounded scan of the Gaussian-integer cap {0,+-1,+-i} entries.
6.  Bounded negative scan of the S_4-symmetric 4-qubit family with
    coefficients in {-1,0,1}.
7.  Cited prior data (order-8 group tensors, OA/AME(4,4), Bell-lift family)
    and primary literature with exact URLs/versions/theorem numbers.

No sibling-lane imports, no randomness, no wall clock, no floating point.
Bounded finite computations certify finite statements only and never prove an
asymptotic or all-n theorem.
"""

from __future__ import annotations

from fractions import Fraction as F
from itertools import product, permutations
from typing import Dict, List, Sequence, Tuple

# ---------------------------------------------------------------------------
# Exact Gaussian rational arithmetic: elements are pairs (re, im) of Fractions
# ---------------------------------------------------------------------------

ZERO = (F(0), F(0))
ONE = (F(1), F(0))


def cf(a, b=0) -> Tuple[F, F]:
    return (F(a), F(b))


def gadd(x, y):
    return (x[0] + y[0], x[1] + y[1])


def gsub(x, y):
    return (x[0] - y[0], x[1] - y[1])


def gneg(x):
    return (-x[0], -x[1])


def gm(x, y):
    return (x[0] * y[0] - x[1] * y[1], x[0] * y[1] + x[1] * y[0])


def gconj(x):
    return (x[0], -x[1])


def gdiv(x, y):
    d = y[0] * y[0] + y[1] * y[1]
    return ((x[0] * y[0] + x[1] * y[1]) / d, (x[1] * y[0] - x[0] * y[1]) / d)


def giszero(x) -> bool:
    return x[0] == 0 and x[1] == 0


def gabs2(x):
    return x[0] * x[0] + x[1] * x[1]


# ---------------------------------------------------------------------------
# Small exact linear algebra over Q(i) and over F_2
# ---------------------------------------------------------------------------


def rank_gauss(rows: Sequence[Sequence[Tuple[F, F]]]) -> int:
    """Exact rank over Q(i) via reduced row echelon form."""
    if not rows:
        return 0
    R = [list(row) for row in rows]
    m = len(R)
    n = len(R[0])
    rank = 0
    for col in range(n):
        piv = None
        for i in range(rank, m):
            if not giszero(R[i][col]):
                piv = i
                break
        if piv is None:
            continue
        R[rank], R[piv] = R[piv], R[rank]
        pv = R[rank][col]
        R[rank] = [gdiv(x, pv) for x in R[rank]]
        for i in range(m):
            if i != rank and not giszero(R[i][col]):
                f = R[i][col]
                R[i] = [gsub(R[i][j], gm(f, R[rank][j])) for j in range(n)]
        rank += 1
        if rank == m:
            break
    return rank


def charpoly_gauss(M: Sequence[Sequence[Tuple[F, F]]]) -> List[Tuple[F, F]]:
    """Monic characteristic polynomial det(x I - M) via Faddeev-LeVerrier.

    Returns descending coefficients (leading 1) over Q(i).
    """
    n = len(M)
    if n == 0:
        return [cf(1)]
    coeffs = [cf(1)]
    B = [[cf(1) if i == j else ZERO for j in range(n)] for i in range(n)]
    for k in range(1, n + 1):
        AB = [[ZERO] * n for _ in range(n)]
        for i in range(n):
            Mi = M[i]
            for t in range(n):
                a = Mi[t]
                if giszero(a):
                    continue
                Bt = B[t]
                for j in range(n):
                    b = Bt[j]
                    if not giszero(b):
                        AB[i][j] = gadd(AB[i][j], gm(a, b))
        tr = ZERO
        for i in range(n):
            tr = gadd(tr, AB[i][i])
        ck = gneg(gdiv(tr, cf(k)))
        coeffs.append(ck)
        for i in range(n):
            for j in range(n):
                B[i][j] = gadd(AB[i][j], ck if i == j else ZERO)
    return coeffs


def poly_real_strings(cp: Sequence[Tuple[F, F]], require_real: bool = True) -> List[str]:
    out = []
    for re, im in cp:
        if require_real and im != 0:
            raise ValueError("characteristic polynomial coefficient is not real: %s" % ((re, im),))
        out.append(str(re))
    return out


def rank_f2(rows: Sequence[Sequence[int]]) -> int:
    """Exact rank over F_2 of a 0/1 matrix (used for cocycle/gauge spaces)."""
    if not rows:
        return 0
    R = [list(r) for r in rows]
    m = len(R)
    n = len(R[0])
    rank = 0
    for col in range(n):
        piv = None
        for i in range(rank, m):
            if R[i][col] & 1:
                piv = i
                break
        if piv is None:
            continue
        R[rank], R[piv] = R[piv], R[rank]
        for i in range(m):
            if i != rank and (R[i][col] & 1):
                R[i] = [R[i][j] ^ R[rank][j] for j in range(n)]
        rank += 1
        if rank == m:
            break
    return rank


def in_span_f2(basis: Sequence[Sequence[int]], vec: Sequence[int]) -> bool:
    return rank_f2(basis) == rank_f2(list(basis) + [list(vec)])


# ---------------------------------------------------------------------------
# Exact labelled bipartition spectral profiles over Q(i)
# ---------------------------------------------------------------------------


def _encode(coords: Sequence[int], dims: Sequence[int]) -> int:
    v = 0
    for c, d in zip(coords, dims):
        v = v * d + c
    return v


def cut_spectrum(T, dims, A) -> Dict[str, object]:
    """Exact spectrum certificate of rho_A(T) for the labelled cut A|A^c.

    T maps 4-tuples of basis indices to Gaussian rationals.  The Gram matrix is
    built on the side (rows or columns) with fewer distinct nonzero patterns;
    identical patterns are grouped with their multiplicities.  Rank, flatness
    (all nonzero eigenvalues equal), the normalised nonzero eigenvalue (when
    flat) and the exact normalised characteristic polynomial of degree dim_A
    are returned.
    """
    A = tuple(sorted(A))
    npart = len(dims)
    Bc = tuple(i for i in range(npart) if i not in A)
    dimA = 1
    for i in A:
        dimA *= dims[i]
    norm = ZERO
    for val in T.values():
        norm = gadd(norm, gm(val, gconj(val)))
    normr = norm[0]

    rows: Dict[tuple, Dict[tuple, Tuple[F, F]]] = {}
    for key, val in T.items():
        if giszero(val):
            continue
        r = tuple(key[i] for i in A)
        c = tuple(key[i] for i in Bc)
        row = rows.setdefault(r, {})
        row[c] = gadd(row.get(c, ZERO), val)
    rows = {r: row for r, row in rows.items() if any(not giszero(v) for v in row.values())}
    if not rows:
        cp = [cf(1)] + [ZERO] * dimA
        return {
            "rank": 0, "flat": True, "nonzero_eigenvalue": "0",
            "zeros": dimA, "dim_A": dimA, "row_count": 0,
            "pattern_side": "none", "pattern_count": 0,
            "spectrum_determined": True,
            "charpoly": poly_real_strings(cp),
            "charpoly_degree": dimA, "charpoly_zero_multiplicity": dimA,
            "norm": str(normr),
        }

    def group_patterns(mapping):
        out: Dict[tuple, int] = {}
        for _, row in mapping.items():
            sig = tuple((k, row[k]) for k in sorted(row) if not giszero(row[k]))
            if not sig:
                continue
            out[sig] = out.get(sig, 0) + 1
        return out

    row_patterns = group_patterns(rows)
    cols: Dict[tuple, Dict[tuple, Tuple[F, F]]] = {}
    for r, row in rows.items():
        for c, val in row.items():
            if giszero(val):
                continue
            cols.setdefault(c, {})[r] = val
    col_patterns = group_patterns(cols)

    if len(col_patterns) < len(row_patterns):
        source = col_patterns
        side = "columns"
    else:
        source = row_patterns
        side = "rows"

    pats = []
    mult = []
    for sig, m in source.items():
        pats.append(dict(sig))
        mult.append(m)
    s = len(pats)

    G = [[ZERO] * s for _ in range(s)]
    for i in range(s):
        pi = pats[i]
        for j in range(i, s):
            pj = pats[j]
            acc = ZERO
            for x, vi in pi.items():
                vj = pj.get(x, ZERO)
                if not giszero(vj):
                    acc = gadd(acc, gm(vi, gconj(vj)))
            G[i][j] = acc
            G[j][i] = gconj(acc)

    K = [[gm(G[i][j], cf(mult[j])) for j in range(s)] for i in range(s)]
    rk = rank_gauss(K)
    tr = ZERO
    for i in range(s):
        tr = gadd(tr, K[i][i])
    flat = tr[1] == 0
    if flat and rk > 0:
        ratio = (tr[0] / F(rk), F(0))
        for i in range(s):
            for j in range(s):
                acc = ZERO
                for t in range(s):
                    acc = gadd(acc, gm(K[i][t], K[t][j]))
                if acc != gm(K[i][j], ratio):
                    flat = False
                    break
            if not flat:
                break
    cp = charpoly_gauss(K)
    cp_norm = []
    normpow = F(1)
    for coeff in cp:
        cp_norm.append((coeff[0] / normpow, coeff[1] / normpow))
        normpow *= normr
    full = cp_norm + [ZERO] * (dimA - s)
    cp_strs = poly_real_strings(full)
    eig = str(F(tr[0], rk * normr)) if (flat and rk > 0) else None
    return {
        "rank": rk,
        "flat": flat,
        "nonzero_eigenvalue": eig,
        "zeros": dimA - rk,
        "dim_A": dimA,
        "row_count": len(rows),
        "pattern_side": side,
        "pattern_count": s,
        "spectrum_determined": True,
        "charpoly": cp_strs,
        "charpoly_degree": dimA,
        "charpoly_zero_multiplicity": dimA - rk,
        "norm": str(normr),
    }


def labelled_profile(T, dims) -> Dict[str, Dict[str, object]]:
    """Complete labelled profile on all 14 labelled nontrivial 4-party cuts."""
    out: Dict[str, Dict[str, object]] = {}
    for mask in range(1, (1 << len(dims)) - 1):
        A = tuple(i for i in range(len(dims)) if (mask >> i) & 1)
        out[",".join(str(i) for i in A)] = cut_spectrum(T, dims, A)
    return out


def profile_signature(profile) -> Dict[str, tuple]:
    return {
        label: (
            d["rank"], d["flat"], d["nonzero_eigenvalue"], d["zeros"],
            d["dim_A"], tuple(d["charpoly"]),
        )
        for label, d in profile.items()
    }


def canonical_cuts_4():
    """Canonical bipartition representatives (side containing party 0)."""
    return [(0,), (0, 1), (0, 2), (0, 3), (0, 1, 2), (0, 1, 3), (0, 2, 3)]


def canonical_seven_profile(T, dims) -> Dict[str, Dict[str, object]]:
    out = {}
    for A in canonical_cuts_4():
        out[",".join(str(i) for i in A)] = cut_spectrum(T, dims, A)
    return out


# ---------------------------------------------------------------------------
# Twisted order-4 tensors on G = Z_2 x Z_2
# ---------------------------------------------------------------------------

G4 = (0, 1, 2, 3)


def bits(x: int):
    return ((x >> 1) & 1, x & 1)


def cocycle_trivial(a: int, b: int) -> int:
    return 0


def cocycle_alternating(a: int, b: int) -> int:
    """The cocycle committed in round17_isospectral: (-1)^(a1 b2 + a2 b1)."""
    a1, a2 = bits(a)
    b1, b2 = bits(b)
    return (a1 * b2 + a2 * b1) & 1


def cocycle_pauli(a: int, b: int) -> int:
    """The genuine nondegenerate cocycle (-1)^(a1 b2) (twisted algebra M_2)."""
    a1, _ = bits(a)
    _, b2 = bits(b)
    return (a1 * b2) & 1


def sign_of_q(q, a: int, b: int) -> F:
    return F(-1) if q(a, b) else F(1)


def twisted_tensor(q) -> Dict[Tuple[int, int, int, int], Tuple[F, F]]:
    """T_omega = sum_{a,b} omega(a,b) |a, b, a+b, a+b> with omega=(-1)^q."""
    T: Dict[Tuple[int, int, int, int], Tuple[F, F]] = {}
    for a in G4:
        for b in G4:
            T[(a, b, a ^ b, a ^ b)] = (sign_of_q(q, a, b), F(0))
    return T


def alternating_diagonal_phase(a: int) -> F:
    """f(a) = (-1)^(a1 a2) with f(a) in {+1,-1} (a local diagonal unitary)."""
    a1, a2 = bits(a)
    return F(-1) if (a1 * a2) & 1 else F(1)


def apply_local_diagonal(T, diag_entries_per_party):
    """Apply local diagonal matrices diag[key[p]] to all four parties."""
    out = {}
    for key, val in T.items():
        acc = val
        for p, diag in enumerate(diag_entries_per_party):
            acc = gm(acc, diag[key[p]])
        out[key] = acc
    return out


def diagonal_is_unitary(diag) -> bool:
    return all(gabs2(x) == 1 for x in diag)


def reduced_operator(T, A, dims):
    """Exact operator rho_A = Tr_{A^c}|T><T| (unnormalised) on the A parties."""
    A = tuple(sorted(A))
    Bc = tuple(i for i in range(len(dims)) if i not in A)
    dA = [dims[i] for i in A]
    dB = [dims[i] for i in Bc]
    dimA = 1
    for d in dA:
        dimA *= d
    dimB = 1
    for d in dB:
        dimB *= d
    amp = {}
    for key, val in T.items():
        if giszero(val):
            continue
        ia = _encode([key[i] for i in A], dA)
        ib = _encode([key[i] for i in Bc], dB)
        amp[(ia, ib)] = gadd(amp.get((ia, ib), ZERO), val)
    rho = [[ZERO] * dimA for _ in range(dimA)]
    for i in range(dimA):
        for k in range(dimA):
            acc = ZERO
            for b in range(dimB):
                v1 = amp.get((i, b), ZERO)
                v2 = amp.get((k, b), ZERO)
                if not giszero(v1) and not giszero(v2):
                    acc = gadd(acc, gm(v1, gconj(v2)))
            rho[i][k] = acc
    return rho, dimA


def partial_transpose_second(rho, d0: int, d1: int):
    """Partial transpose on the second factor of C^{d0} x C^{d1}."""
    n = d0 * d1
    P = [[ZERO] * n for _ in range(n)]
    for a0 in range(d0):
        for a1 in range(d1):
            for b0 in range(d0):
                for b1 in range(d1):
                    P[a0 * d1 + a1][b0 * d1 + b1] = rho[a0 * d1 + b1][b0 * d1 + a1]
    return P


def pt_invariant_01(T, dims, want_charpoly: bool = True):
    """Exact LU invariant: spectrum of the partial transpose of rho_{01}.

    Under local unitaries U_0 x U_1 x U_2 x U_3 on parties 0,1,2,3, the
    operator rho_{01}^{T_1} transforms by unitary similarity (with U_1^* on
    party 1); hence its rank and characteristic polynomial are local-unitary
    invariants, and in particular unchanged by local scalars.
    """
    rho, dimA = reduced_operator(T, (0, 1), dims)
    P = partial_transpose_second(rho, dims[0], dims[1])
    rk = rank_gauss(P)
    out = {"rank": rk, "dim": len(P)}
    if want_charpoly:
        cp = charpoly_gauss(P)
        out["charpoly"] = poly_real_strings(cp)
    return out


# ---------------------------------------------------------------------------
# Exact enumeration of normalised +-1 2-cocycles on Z_2 x Z_2 and F_2 gauge
# ---------------------------------------------------------------------------

COCYCLE_PTS = [(a, b) for a in G4 for b in G4]
COCYCLE_UNKNOWN = [(a, b) for a in G4 for b in G4 if a != 0 and b != 0]


def _cocycle_linear_solutions():
    """All 16 normalised +-1 2-cocycles (as F_2 exponent vectors on 16 pairs)."""
    unknown = COCYCLE_UNKNOWN
    idx = {k: i for i, k in enumerate(unknown)}
    n = len(unknown)

    def var(a, b):
        if a == 0 or b == 0:
            return None
        return idx[(a, b)]

    rows = []
    for a in G4:
        for b in G4:
            for c in G4:
                coeff = [0] * n
                for t in ((a, b), (a ^ b, c), (b, c), (a, b ^ c)):
                    v = var(*t)
                    if v is not None:
                        coeff[v] ^= 1
                if any(coeff):
                    rows.append(coeff)
    # RREF over F_2
    piv = 0
    pivots = []
    for col in range(n):
        p = None
        for i in range(piv, len(rows)):
            if rows[i][col] & 1:
                p = i
                break
        if p is None:
            continue
        rows[piv], rows[p] = rows[p], rows[piv]
        for i in range(len(rows)):
            if i != piv and (rows[i][col] & 1):
                rows[i] = [rows[i][j] ^ rows[piv][j] for j in range(n)]
        pivots.append(col)
        piv += 1
    free = [c for c in range(n) if c not in pivots]
    sols = []
    for vals in product((0, 1), repeat=len(free)):
        x = [0] * n
        for f, v in zip(free, vals):
            x[f] = v
        for ri, pcol in enumerate(pivots):
            s = 0
            for j in free:
                s ^= rows[ri][j] * x[j]
            x[pcol] = s
        qvec = []
        for a in G4:
            for b in G4:
                if a == 0 or b == 0:
                    qvec.append(0)
                else:
                    qvec.append(x[idx[(a, b)]])
        sols.append(tuple(qvec))
    return sols


def _cocycle_gauge_basis():
    """F_2 gauge space {f(a)+g(b)+l(a+b)} on the 16 support pairs."""
    pts = COCYCLE_PTS
    rows = []
    for k in G4:
        rows.append([1 if a == k else 0 for (a, b) in pts])
    for k in G4:
        rows.append([1 if b == k else 0 for (a, b) in pts])
    for k in G4:
        rows.append([1 if (a ^ b) == k else 0 for (a, b) in pts])
    return rows


def _cocycle_to_function(qvec):
    q = {}
    i = 0
    for a in G4:
        for b in G4:
            q[(a, b)] = qvec[i]
            i += 1
    return q


def _function_to_cocycle(q):
    return tuple(q[(a, b)] for (a, b) in COCYCLE_PTS)


def cocycle_enumeration() -> Dict[str, object]:
    sols = _cocycle_linear_solutions()
    gauge = _cocycle_gauge_basis()
    gauge_rank = rank_f2(gauge)
    # equivalence classes under the +-1 local diagonal gauge
    classes = []
    seen = set()
    for i, qv in enumerate(sols):
        if i in seen:
            continue
        members = []
        for j, qw in enumerate(sols):
            diff = [qv[k] ^ qw[k] for k in range(len(qv))]
            if in_span_f2(gauge, diff):
                members.append(j)
                seen.add(j)
        classes.append(members)
    q_triv = _function_to_cocycle({p: cocycle_trivial(*p) for p in COCYCLE_PTS})
    q_alt = _function_to_cocycle({p: cocycle_alternating(*p) for p in COCYCLE_PTS})
    q_pauli = _function_to_cocycle({p: cocycle_pauli(*p) for p in COCYCLE_PTS})
    table = []
    for members in classes:
        rep = sols[members[0]]
        q = _cocycle_to_function(rep)
        T = twisted_tensor(lambda a, b, q=q: q[(a, b)])
        pt = pt_invariant_01(T, [4, 4, 4, 4], want_charpoly=False)
        table.append({
            "size": len(members),
            "representative_cocycle_bits": list(rep),
            "pt01_rank": pt["rank"],
            "contains_trivial": any(sols[m] == q_triv for m in members),
            "contains_alternating": any(sols[m] == q_alt for m in members),
            "contains_pauli": any(sols[m] == q_pauli for m in members),
        })
    # F_2 coboundaries from f: G -> F_2 with f(0)=0
    cob = set()
    for fv in product((0, 1), repeat=3):
        fval = {0: 0, 1: fv[0], 2: fv[1], 3: fv[2]}
        qv = tuple((fval[a] ^ fval[b] ^ fval[a ^ b]) for (a, b) in COCYCLE_UNKNOWN)
        cob.add(qv)
    # convert to full 16-vectors for comparison
    def full_from_unknown(qv):
        out = []
        i = 0
        for a in G4:
            for b in G4:
                if a == 0 or b == 0:
                    out.append(0)
                else:
                    out.append(qv[i])
                    i += 1
        return tuple(out)
    cob_full = sorted(full_from_unknown(x) for x in cob)
    pt_dist = {}
    for row in table:
        key = str(row["pt01_rank"])
        pt_dist[key] = pt_dist.get(key, 0) + row["size"]
    return {
        "normalised_pm1_cocycle_count": len(sols),
        "f2_gauge_rank_on_16_pairs": gauge_rank,
        "diagonal_pm1_gauge_class_count": len(classes),
        "class_sizes": [len(m) for m in classes],
        "pt01_rank_cocycle_counts": pt_dist,
        "classes": table,
        "f2_coboundary_count": len(cob_full),
        "f2_coboundary_vectors": [list(x) for x in cob_full],
        "alternating_is_nonzero_f2_coboundary": (tuple(q_alt) in cob_full) and len(cob_full) == 2,
        "trivial_and_alternating_same_class": any(
            row["contains_trivial"] and row["contains_alternating"] for row in table
        ),
        "trivial_and_pauli_same_class": any(
            row["contains_trivial"] and row["contains_pauli"] for row in table
        ),
    }


# ---------------------------------------------------------------------------
# Twisted group algebra certificates
# ---------------------------------------------------------------------------


def _mat2_mul(A, B):
    return [
        [A[0][0] * B[0][0] + A[0][1] * B[1][0], A[0][0] * B[0][1] + A[0][1] * B[1][1]],
        [A[1][0] * B[0][0] + A[1][1] * B[1][0], A[1][0] * B[0][1] + A[1][1] * B[1][1]],
    ]


def twisted_algebra_certificate(q) -> Dict[str, object]:
    """Structure constants e_a e_b = (-1)^q(a,b) e_{a+b}; commutativity/center."""
    omega = {(a, b): sign_of_q(q, a, b) for a in G4 for b in G4}
    commutative = all(omega[(a, b)] == omega[(b, a)] for a in G4 for b in G4)
    # centre: lambda = (l0..l3), condition sum_a lam_a (omega(a,b)-omega(b,a)) e_{a+b} = 0
    eqs = []
    for b in G4:
        for g in G4:
            row = [F(0)] * 4
            for a in G4:
                if (a ^ b) == g:
                    row[a] += omega[(a, b)] - omega[(b, a)]
            if any(x != 0 for x in row):
                eqs.append([(x, F(0)) for x in row])
    if eqs:
        # rank of the linear system over Q(i) gives centre dim = 4 - rank
        centre_dim = 4 - rank_gauss(eqs)
    else:
        centre_dim = 4
    out = {
        "commutative_structure_constants": commutative,
        "centre_dimension": centre_dim,
        "algebra_type": "C^4 (split commutative)" if commutative else "M_2(C)",
        "basis_squares_equal_identity": all(
            omega[(a, a)] == 1 for a in G4
        ),
        "structure_constants": [int(omega[(a, b)]) for a in G4 for b in G4],
    }
    if commutative:
        # explicit C^4 characters: e_1 -> s1, e_2 -> s2, e_3 -> -s1*s2
        chars = []
        ok = True
        for s1 in (1, -1):
            for s2 in (1, -1):
                chi = {0: 1, 1: s1, 2: s2, 3: -s1 * s2}
                for a in G4:
                    for b in G4:
                        lhs = chi[a] * chi[b]
                        rhs = int(omega[(a, b)]) * chi[a ^ b]
                        if lhs != rhs:
                            ok = False
                chars.append(chi)
        out["explicit_C4_characters"] = [
            [c[0], c[1], c[2], c[3]] for c in chars
        ]
        out["character_table_verified"] = ok
    else:
        I2 = [[1, 0], [0, 1]]
        X = [[0, 1], [1, 0]]
        Z = [[1, 0], [0, -1]]
        XZ = [[0, -1], [1, 0]]
        mats = {0: I2, 1: X, 2: Z, 3: XZ}
        ok = True
        for a in G4:
            for b in G4:
                prod = _mat2_mul(mats[a], mats[b])
                want = [[int(omega[(a, b)]) * mats[a ^ b][i][j] for j in range(2)] for i in range(2)]
                if prod != want:
                    ok = False
        flat = [[mats[a][i][j] for i in range(2) for j in range(2)] for a in G4]
        rank_mats = rank_gauss([[(F(x), F(0)) for x in row] for row in flat])
        out["explicit_M2_matrix_representation_verified"] = ok
        out["matrix_basis_rank"] = rank_mats
        out["explicit_matrices"] = {str(a): mats[a] for a in G4}
    return out


def twisted_order4_analysis() -> Dict[str, object]:
    dims = [4, 4, 4, 4]
    T_triv = twisted_tensor(cocycle_trivial)
    T_alt = twisted_tensor(cocycle_alternating)
    T_pauli = twisted_tensor(cocycle_pauli)

    prof_triv = labelled_profile(T_triv, dims)
    prof_alt = labelled_profile(T_alt, dims)
    prof_pauli = labelled_profile(T_pauli, dims)
    sig_triv = profile_signature(prof_triv)
    sig_alt = profile_signature(prof_alt)
    sig_pauli = profile_signature(prof_pauli)

    fdiag = [(alternating_diagonal_phase(a), F(0)) for a in G4]
    mapped = apply_local_diagonal(T_triv, [fdiag, fdiag, fdiag, [cf(1)] * 4])
    diag_map_equal = mapped == T_alt
    coboundary_ok = all(
        (-1 if cocycle_alternating(a, b) else 1)
        == int(alternating_diagonal_phase(a) * alternating_diagonal_phase(b)
               * alternating_diagonal_phase(a ^ b))
        for a in G4 for b in G4
    )
    support = len(T_triv)
    entries_pm1 = all(
        v in ((F(1), F(0)), (F(-1), F(0)))
        for T in (T_triv, T_alt, T_pauli) for v in T.values()
    )
    max_rank_triv = max(d["rank"] for d in prof_triv.values())
    max_rank_pauli = max(d["rank"] for d in prof_pauli.values())

    pt_triv = pt_invariant_01(T_triv, dims, want_charpoly=True)
    pt_alt = pt_invariant_01(T_alt, dims, want_charpoly=False)
    pt_pauli = pt_invariant_01(T_pauli, dims, want_charpoly=True)

    # flatness / balance / connectedness / concise from the profiles
    def flags(prof):
        all_flat = all(d["flat"] for d in prof.values())
        balanced = all(
            prof[str(p)]["rank"] == 4 and prof[str(p)]["flat"]
            and prof[str(p)]["nonzero_eigenvalue"] == "1/4"
            for p in range(4)
        )
        concise = all(prof[str(p)]["rank"] == 4 for p in range(4))
        connected = all(d["rank"] > 1 for d in prof.values())
        return all_flat, balanced, concise, connected

    all_flat, balanced, concise, connected = flags(prof_pauli)
    # maximal-rank check: for a 4-party cut with dims 4 each, min(dim_A, dim_Ac)
    def max_rank_ok(prof):
        ok = True
        for label, d in prof.items():
            A = label.split(",")
            dimA = d["dim_A"]
            dimAc = 1
            for p in range(4):
                if str(p) not in A:
                    dimAc *= 4
            if d["rank"] != min(dimA, dimAc):
                ok = False
        return ok

    aligned_cut = prof_pauli["0,1"]
    crossing_cut = prof_pauli["0,2"]
    # rank-sum exponents for samples (M^theta = sum_b theta_b log2 r_b)
    # singleton cuts all rank 4; 2|2 cuts ranks 4,16,16
    ranks2 = {
        "0,1": prof_pauli["0,1"]["rank"],
        "0,2": prof_pauli["0,2"]["rank"],
        "0,3": prof_pauli["0,3"]["rank"],
    }
    singleton_ranks = [prof_pauli[str(p)]["rank"] for p in range(4)]

    return {
        "group": "Z_2 x Z_2 (order 4)",
        "dimensions": dims,
        "support_size": support,
        "entries_pm1": entries_pm1,
        "exact_tensor_rank": 16,
        "border_rank": 16,
        "rank_reason": (
            "support 16 gives rank <= 16; the crossing 2|2 flattening rank is 16 "
            "for every phase choice of modulus 1, giving rank >= 16; hence exact "
            "tensor rank = border rank = 16 by the flattening lower bound"
        ),
        "trivial_profile": prof_triv,
        "alternating_profile": prof_alt,
        "pauli_profile": prof_pauli,
        "trivial_vs_alternating_labelled_equal": sig_triv == sig_alt,
        "trivial_vs_alternating_charpolys_equal": all(
            prof_triv[k]["charpoly"] == prof_alt[k]["charpoly"] for k in prof_triv
        ),
        "trivial_vs_pauli_labelled_equal": sig_triv == sig_pauli,
        "trivial_vs_pauli_charpolys_equal": all(
            prof_triv[k]["charpoly"] == prof_pauli[k]["charpoly"] for k in prof_triv
        ),
        "all_cuts_flat": all_flat,
        "balanced": balanced,
        "concise": concise,
        "connected": connected,
        "maximal_rank_flat_all_cuts": max_rank_ok(prof_pauli),
        "aligned_2_2_cut_0_1": {
            "rank": aligned_cut["rank"], "flat": aligned_cut["flat"],
            "nonzero_eigenvalue": aligned_cut["nonzero_eigenvalue"],
            "zeros": aligned_cut["zeros"], "dim_A": aligned_cut["dim_A"],
        },
        "crossing_2_2_cut_0_2": {
            "rank": crossing_cut["rank"], "flat": crossing_cut["flat"],
            "nonzero_eigenvalue": crossing_cut["nonzero_eigenvalue"],
            "zeros": crossing_cut["zeros"], "dim_A": crossing_cut["dim_A"],
        },
        "cut_ranks_by_canonical_bipartition": {
            "singleton_ranks": singleton_ranks,
            "two_two_ranks": ranks2,
        },
        "prior_lane_pair_resolution": {
            "pair": "T_trivial vs T_alternating with alpha(a,b)=(-1)^(a1 b2 + a2 b1)",
            "explicit_local_diagonal_unitary": {
                "parties": "0,1,2 use diag entries f(a)=(-1)^(a1 a2); party 3 uses I_4",
                "f_values": [int(x) for x in [alternating_diagonal_phase(a) for a in G4]],
                "diagonal_is_unitary": diagonal_is_unitary(fdiag),
                "unitary_map_equals_T_alternating": diag_map_equal,
            },
            "coboundary_identity": (
                "alpha(a,b) = f(a) f(b) f(a+b) with f(a)=(-1)^(a1 a2); "
                "verified for all 16 pairs"
            ),
            "coboundary_verified": coboundary_ok,
            "algebra_alternating": twisted_algebra_certificate(cocycle_alternating),
            "algebra_trivial": twisted_algebra_certificate(cocycle_trivial),
            "verdict": (
                "LU-equivalent via an explicit local diagonal +-1 unitary; the "
                "pair is in a single GL/LU/restriction orbit and is NOT a "
                "non-GL pair.  The alternating cocycle is a coboundary and its "
                "twisted algebra is C^4 (not M_2(C) as stated in the prior "
                "round17_isospectral notes)."
            ),
            "prior_claim_corrected": (
                "round17_isospectral R17ISO-12 / twisted_family analysis called "
                "alpha(a,b)=(-1)^(a1 b2 + a2 b1) a nondegenerate alternating "
                "cocycle with algebra M_2(C); exact computation shows it is "
                "commutative with all e_a^2 = e_0 and admits four C^4 "
                "characters, and the tensor is LU-equivalent to the trivial one."
            ),
        },
        "true_pauli_cocycle_pair": {
            "pair": "T_trivial vs T_pauli with omega(a,b)=(-1)^(a1 b2)",
            "algebra_pauli": twisted_algebra_certificate(cocycle_pauli),
            "matched_complete_labelled_profile": sig_triv == sig_pauli,
            "matched_full_charpolys": all(
                prof_triv[k]["charpoly"] == prof_pauli[k]["charpoly"] for k in prof_triv
            ),
            "partial_transpose_invariant": {
                "definition": (
                    "rank and characteristic polynomial of the partial transpose "
                    "on party 1 of rho_{01} = Tr_{23}|T><T| (unnormalised)"
                ),
                "trivial_rank": pt_triv["rank"],
                "alternating_rank": pt_alt["rank"],
                "pauli_rank": pt_pauli["rank"],
                "trivial_charpoly": pt_triv["charpoly"],
                "pauli_charpoly": pt_pauli["charpoly"],
                "charpolys_differ": pt_triv["charpoly"] != pt_pauli["charpoly"],
                "separates_trivial_from_pauli": pt_triv["rank"] != pt_pauli["rank"],
            },
            "verdict": (
                "genuinely non-LU and (by 1-uniform restriction rigidity) "
                "non-GL, restriction-incomparable, connected, concise, balanced "
                "matched-B pair with all cuts flat and exact rank 16 both; the "
                "pair is blind to the constructive class K because all cuts are "
                "flat matched"
            ),
            "scoped_flat_blindness": (
                "all cuts flat matched: lower quantum functionals E_theta equal "
                "for all theta; upper quantum functionals E^theta equal for "
                "laminar theta; the aligned 2|2 cut 01|23 has rank 4 < 16, so "
                "the tensor is NOT maximal-rank flat and the all-theta crossing "
                "upper theorem does not apply (crossing upper functionals are "
                "not spectral points in any case)"
            ),
        },
        "cocycle_enumeration": cocycle_enumeration(),
    }


# ---------------------------------------------------------------------------
# Flat-cut / class K / complex-conjugation statements and rank sums
# ---------------------------------------------------------------------------


def class_k_statement() -> Dict[str, object]:
    return {
        "constructive_class_K": [
            "all cut flattening ranks (gauge points)",
            "all CVZ lower quantum functionals E_theta for every theta in P(B)",
            "all CVZ upper quantum functionals E^theta for laminar (noncrossing) theta",
            "all compositions eta o pi with pi a grouping of the parties",
            "Strassen support functionals over C for singleton leg weightings",
            "Botero et al. laminar spectral points on T_lq",
        ],
        "flat_matched_pair_theorem": (
            "If T,S are nonzero complex 4-party tensors with identical complete "
            "labelled bipartition profiles and every cut marginal is flat, then "
            "for every theta the lower functional satisfies E_theta(T)=E_theta(S)"
            "=sum_b theta_b log2 r_b; for every laminar theta the upper functional "
            "satisfies E^theta(T)=E^theta(S)=sum_b theta_b log2 r_b; if in "
            "addition every cut is maximal-rank flat, the upper equality holds "
            "for all theta.  All groupings of such a pair are again flat matched."
        ),
        "non_laminar_warning": (
            "Crossing/non-laminar upper quantum functionals are order-dependent "
            "and not spectral points (exact U_2^4 witness, prior lanes and "
            "Botero et al. Claim D.3 / Remark D.4); the all-theta upper formula "
            "is false without maximal-rank flatness."
        ),
        "complex_conjugation_invariance": {
            "statement": (
                "Let C(T)=conj(T) coefficientwise.  The map C is additive, "
                "multiplicative, preserves the restriction preorder (S=(x A_i)T "
                "implies C(S)=(x conj(A_i))C(T)) and fixes every unit tensor "
                "<r>_k.  Hence for T and C(T): all cut ranks coincide; every CVZ "
                "lower quantum functional E_theta satisfies E_theta(C(T))="
                "E_theta(T) (conjugation is a bijection of local invertible "
                "filters and preserves Gram spectra); every CVZ upper quantum "
                "functional E^theta satisfies E^theta(C(T))=E^theta(T) (the "
                "Schur-Weyl projectors have real matrix entries, so nonzero "
                "conditions and Schur-Weyl entropies are preserved); Strassen "
                "support functionals zeta^theta over C are equal (conjugation "
                "bijects bases and preserves H_theta); groupings and laminar "
                "points on T_lq preserve values.  Therefore every point of the "
                "constructive class K is blind on a complex-conjugate pair."
            ),
            "scope_warning": (
                "This does not assert invariance under conjugation for an "
                "arbitrary exotic universal spectral point outside K; F o C is "
                "again a spectral point, and F(C(T)) need not equal F(T) in "
                "general.  No geometric-price separation is claimed."
            ),
        },
        "rank_sum_samples_twisted_pair": {
            "note": (
                "Exact rank-sum values M^theta(T)=sum_b theta_b log2 r_b; these "
                "are the common lower quantum functional values and the laminar "
                "upper values; crossing upper E^theta is not a spectral point."
            ),
            "cut_ranks": {
                "singleton_ranks": [4, 4, 4, 4],
                "two_two_ranks": [4, 16, 16],
                "uniform_over_7_bipartitions_exponent": "18/7",
                "uniform_over_3_two_two_cuts_exponent": "10/3",
                "singleton_uniform_exponent": "2",
                "laminar_pair_example": "{0}|rest and {0,1}|rest uniform exponent 2",
            },
            "all_theta_lower_equal_and_laminar_upper_equal": True,
        },
        "open_targets": [
            "omega > 2 remains open; no unconditional geometric tensor price separation is proved for any connected balanced 4-party matched-B pair here",
            "whether an exotic spectral point outside K separates the complex-conjugate pair or the twisted flat pair is open",
            "exact rank of the order-8 nonabelian group tensors remains open in [11,36]; no rank separation in the scanned families",
        ],
    }


# ---------------------------------------------------------------------------
# Non-flat balanced 4-qubit rectangle family and complex-conjugate pair
# ---------------------------------------------------------------------------

RECT_SUPPORT = ((0, 0, 0, 0), (0, 0, 1, 1), (1, 1, 0, 0), (1, 1, 1, 1))


def rectangle_tensor(coeffs_g) -> Dict[Tuple[int, int, int, int], Tuple[F, F]]:
    """State c0|0000> + c1|0011> + c2|1100> + c3|1111> over Q(i)."""
    return {RECT_SUPPORT[i]: coeffs_g[i] for i in range(4)}


def rect_norm2(c):
    return gabs2(c)


def rectangle_balanced(coeffs_g) -> bool:
    """Balance condition for the rectangle support: |c0|=|c3| and |c1|=|c2|.

    Single-party off-diagonal coherences vanish identically (disjoint supports
    of the two bit values for each party); diagonal balance for party 0 gives
    |c0|^2+|c1|^2=|c2|^2+|c3|^2 and for party 2 gives
    |c0|^2+|c2|^2=|c1|^2+|c3|^2, equivalent to |c0|=|c3|, |c1|=|c2|.
    """
    return rect_norm2(coeffs_g[0]) == rect_norm2(coeffs_g[3]) and \
        rect_norm2(coeffs_g[1]) == rect_norm2(coeffs_g[2])


def rect_balance_lemma_certificate() -> Dict[str, object]:
    disjoint = {}
    for p in range(4):
        by_bit = {}
        for s in RECT_SUPPORT:
            by_bit.setdefault(s[p], set()).add(tuple(s[q] for q in range(4) if q != p))
        disjoint[str(p)] = len(by_bit[0] & by_bit[1]) == 0
    return {
        "support": [list(s) for s in RECT_SUPPORT],
        "off_diagonal_coherence_zero_by_disjoint_other_supports": disjoint,
        "diagonal_balance_conditions": [
            "|c0|^2+|c1|^2 = |c2|^2+|c3|^2 (party 0 and party 1)",
            "|c0|^2+|c2|^2 = |c1|^2+|c3|^2 (party 2 and party 3)",
        ],
        "equivalent_modulus_form": "|c0|=|c3| and |c1|=|c2|",
    }


def invariant_33_contraction(T, pi) -> Tuple[F, F]:
    """Degree-(3,3) local-unitary invariant contraction.

    pi is a 4-tuple of permutations of {0,1,2}; for party p, T-copy t is
    paired with conjugate-copy pi[p][t] (the same party-p index value is
    assigned to both).  Each party then has 3 covariant and 3 contravariant
    index occurrences, and elementary contraction over local unitaries shows
    the value is invariant under U(2)^{tensor 4}.  Under T -> lambda T it
    scales by lambda^3 conj(lambda)^3 = |lambda|^6 > 0 (for lambda != 0).
    """
    idx = [k for k, v in T.items() if not giszero(v)]
    invs = []
    for p in range(4):
        invp = [0, 0, 0]
        for t in range(3):
            invp[pi[p][t]] = t
        invs.append(invp)
    acc = ZERO
    for k1 in idx:
        for k2 in idx:
            for k3 in idx:
                ks = (k1, k2, k3)
                bar = []
                ok = True
                for t2 in range(3):
                    key = tuple(ks[invs[p][t2]][p] for p in range(4))
                    if key not in T or giszero(T[key]):
                        ok = False
                        break
                    bar.append(key)
                if not ok:
                    continue
                a = gm(gm(T[k1], T[k2]), T[k3])
                b = gm(gm(gconj(T[bar[0]]), gconj(T[bar[1]])), gconj(T[bar[2]]))
                acc = gadd(acc, gm(a, b))
    return acc


INV33_PI = ((0, 1, 2), (0, 2, 1), (1, 0, 2), (1, 2, 0))


def apply_local_matrix_qubit(T, Q):
    """Apply the same 2x2 rational matrix Q on each qubit party."""
    out = {}
    for outkey in product((0, 1), repeat=4):
        acc = ZERO
        for inkey, val in T.items():
            if giszero(val):
                continue
            factor = F(1)
            for p in range(4):
                factor *= Q[outkey[p]][inkey[p]]
            if factor != 0:
                acc = gadd(acc, gm(val, (factor, F(0))))
        if not giszero(acc):
            out[outkey] = acc
    return out


def nonflat_qubit_pair() -> Dict[str, object]:
    dims = [2, 2, 2, 2]
    cT = [cf(1, 1), cf(1, 0), cf(1, 0), cf(1, 1)]
    cTb = [gconj(x) for x in cT]
    T = rectangle_tensor(cT)
    Tb = rectangle_tensor(cTb)
    prof_T = labelled_profile(T, dims)
    prof_Tb = labelled_profile(Tb, dims)
    sig_T = profile_signature(prof_T)
    sig_Tb = profile_signature(prof_Tb)
    matched = sig_T == sig_Tb

    def flags(prof):
        all_flat = all(d["flat"] for d in prof.values())
        balanced = all(
            prof[str(p)]["rank"] == 2 and prof[str(p)]["flat"]
            and prof[str(p)]["nonzero_eigenvalue"] == "1/2"
            for p in range(4)
        )
        concise = all(prof[str(p)]["rank"] == 2 for p in range(4))
        connected = all(d["rank"] > 1 for d in prof.values())
        return all_flat, balanced, concise, connected

    all_flat, balanced, concise, connected = flags(prof_T)

    val_T = invariant_33_contraction(T, INV33_PI)
    val_Tb = invariant_33_contraction(Tb, INV33_PI)
    # scaling check: lambda = 1+i -> |lambda|^6 = 8
    lam = cf(1, 1)
    scaled = {k: gm(v, lam) for k, v in T.items()}
    val_scaled = invariant_33_contraction(scaled, INV33_PI)
    scaling_ok = val_scaled == gm((F(8), F(0)), val_T)
    # unitary covariance sanity check with rational orthogonal Q
    Q = [[F(3, 5), F(-4, 5)], [F(4, 5), F(3, 5)]]
    QtQ = [
        [Q[0][0] * Q[0][0] + Q[1][0] * Q[1][0], Q[0][0] * Q[0][1] + Q[1][0] * Q[1][1]],
        [Q[0][1] * Q[0][0] + Q[1][1] * Q[1][0], Q[0][1] * Q[0][1] + Q[1][1] * Q[1][1]],
    ]
    q_orthogonal = QtQ == [[F(1), F(0)], [F(0), F(1)]]
    TQ = apply_local_matrix_qubit(T, Q)
    val_Q = invariant_33_contraction(TQ, INV33_PI)
    unitary_covariance_ok = val_Q == val_T

    # exact tensor rank: support 4 upper; flattening rank 4 (cut 0,2) lower
    cut02_rank = prof_T["0,2"]["rank"]
    exact_rank = 4
    rank_reason = (
        "support size 4 gives tensor rank <= 4; the 2|2 cut 02|13 flattening "
        "rank is 4 giving tensor rank >= 4; hence exact tensor rank = border "
        "rank = 4 (identical for T and conj(T))"
    )
    nonflat_cuts = {
        "0,1": {
            "rank": prof_T["0,1"]["rank"], "flat": prof_T["0,1"]["flat"],
            "charpoly": prof_T["0,1"]["charpoly"], "dim_A": prof_T["0,1"]["dim_A"],
        },
        "0,2": {
            "rank": prof_T["0,2"]["rank"], "flat": prof_T["0,2"]["flat"],
            "charpoly": prof_T["0,2"]["charpoly"], "dim_A": prof_T["0,2"]["dim_A"],
        },
        "0,3": {
            "rank": prof_T["0,3"]["rank"], "flat": prof_T["0,3"]["flat"],
            "charpoly": prof_T["0,3"]["charpoly"], "dim_A": prof_T["0,3"]["dim_A"],
        },
    }
    return {
        "rectangle_balance_certificate": rect_balance_lemma_certificate(),
        "pair": {
            "coeffs_T": [[str(x[0]), str(x[1])] for x in cT],
            "coeffs_Tbar": [[str(x[0]), str(x[1])] for x in cTb],
            "support": "0000, 0011, 1100, 1111",
            "profiles_T": prof_T,
            "profiles_Tbar": prof_Tb,
            "matched_complete_labelled_profile": matched,
            "all_cuts_flat": all_flat,
            "balanced": balanced,
            "concise": concise,
            "connected": connected,
            "nonflat_two_two_cuts": nonflat_cuts,
            "exact_tensor_rank": exact_rank,
            "border_rank": exact_rank,
            "rank_reason": rank_reason,
            "invariant_33": {
                "permutation": [list(p) for p in INV33_PI],
                "T_value": [str(val_T[0]), str(val_T[1])],
                "Tbar_value": [str(val_Tb[0]), str(val_Tb[1])],
                "conjugate_relation_verified": val_Tb == gconj(val_T),
                "nonzero_imaginary_part": val_T[1] != 0,
                "scaling_by_1_plus_i_check": scaling_ok,
                "rational_orthogonal_covariance_check": unitary_covariance_ok,
                "orthogonal_Q_is_unitary": q_orthogonal,
                "non_lu_certificate": (
                    "if conj(T)=lambda (x U_i) T with U_i unitary and lambda != 0 "
                    "then I_33(conj(T))=|lambda|^6 I_33(T) with |lambda|^6>0, so "
                    "the imaginary part must have the same sign; here I_33(T)="
                    "42+4i and I_33(conj(T))=42-4i, contradiction"
                ),
            },
            "verdict": (
                "T and conj(T) are connected balanced matched-B 4-qubit tensors "
                "with all three 2|2 cuts non-flat; they have distinct LU and GL "
                "orbits (exact invariant 42+-4i) and are restriction-incomparable "
                "by the 1-uniform restriction rigidity lemma; exact tensor rank "
                "is 4 for both so there is no rank separation"
            ),
        },
    }


def rectangle_family_scan() -> Dict[str, object]:
    """Bounded scan of the Gaussian rectangle family: entries re,im in {-1,0,1}."""
    vals = [(a, b) for a in (-1, 0, 1) for b in (-1, 0, 1) if (a, b) != (0, 0)]
    balanced = 0
    classes: Dict[tuple, List[tuple]] = {}
    for co in product(vals, repeat=4):
        cg = [(F(a), F(b)) for a, b in co]
        if not rectangle_balanced(cg):
            continue
        balanced += 1
        T = rectangle_tensor(cg)
        prof = canonical_seven_profile(T, [2, 2, 2, 2])
        sig = tuple(
            (label, d["rank"], d["flat"], d["nonzero_eigenvalue"], tuple(d["charpoly"]))
            for label, d in sorted(prof.items())
        )
        classes.setdefault(sig, []).append(co)
    multi = sum(1 for v in classes.values() if len(v) > 1)
    nonflat = 0
    separated = 0
    separated_nonflat = 0
    separated_allflat = 0
    separated_classes = []
    class_summaries = []
    for sig, members in sorted(classes.items(), key=lambda kv: (-len(kv[1]), kv[0])):
        # non-flat 2|2 cuts?
        sigdict = {s[0]: s for s in sig}
        nf = any(sigdict[label][2] is False for label in ("0,1", "0,2", "0,3"))
        if nf:
            nonflat += 1
        profs = {}
        for co in members:
            T = rectangle_tensor([(F(a), F(b)) for a, b in co])
            pt = pt_invariant_01(T, [2, 2, 2, 2], want_charpoly=False)
            inv = invariant_33_contraction(T, INV33_PI)
            key = (pt["rank"], str(inv[0]), str(inv[1]))
            profs.setdefault(key, 0)
            profs[key] += 1
        is_sep = len(profs) > 1
        if is_sep:
            separated += 1
            if nf:
                separated_nonflat += 1
            else:
                separated_allflat += 1
            separated_classes.append({
                "size": len(members),
                "nonflat_two_two": nf,
                "distinct_invariant_profiles": len(profs),
                "profile_sizes": sorted(profs.values()),
                "invariant_profile_keys_sample": [list(map(str, k)) for k in sorted(profs)[:4]],
                "members_sample": [[[int(x), int(y)] for x, y in co] for co in members[:4]],
            })
        class_summaries.append({
            "size": len(members),
            "nonflat_two_two": nf,
            "distinct_invariant_profiles": len(profs),
        })
    return {
        "entry_cap": "Gaussian integers with real and imaginary parts in {-1,0,1}, excluding 0",
        "entry_count_per_slot": len(vals),
        "combinations_scanned": len(vals) ** 4,
        "balanced_states": balanced,
        "matched_B_classes": len(classes),
        "classes_with_multiple_members": multi,
        "classes_with_nonflat_two_two_cuts": nonflat,
        "classes_separated_by_tested_invariants": separated,
        "separated_nonflat_classes": separated_nonflat,
        "separated_allflat_classes": separated_allflat,
        "separated_class_details": separated_classes,
        "class_summaries": class_summaries,
        "tested_invariants": (
            "exact rank of partial transpose of rho_{01} and the degree-(3,3) "
            "local-unitary contraction I_33"
        ),
        "honest_scope": (
            "bounded scan only; unseparated classes are not claimed to be single "
            "local orbits because the invariant set is not complete"
        ),
    }


# ---------------------------------------------------------------------------
# Bounded negative scan: S_4-symmetric 4-qubit family with c in {-1,0,1}
# ---------------------------------------------------------------------------


def symmetric_state(c) -> Dict[Tuple[int, int, int, int], Tuple[F, F]]:
    T = {}
    for x in range(16):
        bits_tuple = tuple((x >> (3 - p)) & 1 for p in range(4))
        w = sum(bits_tuple)
        T[bits_tuple] = (F(c[w]), F(0))
    return T


def symmetric_family_scan() -> Dict[str, object]:
    vals = (-1, 0, 1)
    balanced = 0
    classes: Dict[tuple, List[tuple]] = {}
    for c in product(vals, repeat=5):
        if all(v == 0 for v in c):
            continue
        T = symmetric_state(c)
        s1 = cut_spectrum(T, [2, 2, 2, 2], (0,))
        if not (s1["rank"] == 2 and s1["flat"] and s1["nonzero_eigenvalue"] == "1/2"):
            continue
        balanced += 1
        prof = canonical_seven_profile(T, [2, 2, 2, 2])
        sig = tuple(
            (label, d["rank"], d["flat"], d["nonzero_eigenvalue"], tuple(d["charpoly"]))
            for label, d in sorted(prof.items())
        )
        classes.setdefault(sig, []).append(c)
    multi = sum(1 for v in classes.values() if len(v) > 1)
    nonflat = 0
    separated = 0
    separated_nonflat = 0
    separated_allflat = 0
    class_summaries = []
    for sig, members in sorted(classes.items(), key=lambda kv: (-len(kv[1]), kv[0])):
        sigdict = {s[0]: s for s in sig}
        nf = any(sigdict[label][2] is False for label in ("0,1", "0,2", "0,3"))
        if nf:
            nonflat += 1
        profs = {}
        for c in members:
            T = symmetric_state(c)
            pt = pt_invariant_01(T, [2, 2, 2, 2], want_charpoly=False)
            inv = invariant_33_contraction(T, INV33_PI)
            key = (pt["rank"], str(inv[0]), str(inv[1]))
            profs.setdefault(key, 0)
            profs[key] += 1
        is_sep = len(profs) > 1
        if is_sep:
            separated += 1
            if nf:
                separated_nonflat += 1
            else:
                separated_allflat += 1
        class_summaries.append({
            "size": len(members),
            "nonflat_two_two": nf,
            "distinct_invariant_profiles": len(profs),
            "separated_by_tested_invariants": is_sep,
            "members": [list(c) for c in members],
        })
    return {
        "cap": "symmetric 4-qubit states sum_k c_k |D_4^k> with c_k in {-1,0,1}",
        "combinations_scanned": 3 ** 5 - 1,
        "balanced_states": balanced,
        "matched_B_classes": len(classes),
        "classes_with_multiple_members": multi,
        "classes_with_nonflat_two_two_cuts": nonflat,
        "classes_separated_by_tested_invariants": separated,
        "separated_nonflat_classes": separated_nonflat,
        "separated_allflat_classes": separated_allflat,
        "class_summaries": class_summaries,
        "tested_invariants": (
            "exact rank and characteristic polynomial of the partial transpose of "
            "rho_{01}, and the degree-(3,3) contraction I_33"
        ),
        "honest_scope": (
            "bounded negative scan: no matched-B class in this cap is separated "
            "by the tested invariants; classes are not claimed to be single "
            "local orbits because the invariant set is not complete"
        ),
    }


# ---------------------------------------------------------------------------
# Cited prior family data (no sibling imports; statements kept as data)
# ---------------------------------------------------------------------------


def cited_families() -> Dict[str, object]:
    return {
        "order8_group_tensors": {
            "source": "round17_isospectral (data only): T_G = sum_{abcd=e}|a,b,c,d>",
            "facts": {
                "Z8": "all 14 labelled cuts flat rank 8 eigenvalue 1/8; exact rank 8",
                "Z4xZ2": "abelian order 8; all cuts flat rank 8 eigenvalue 1/8 by the abelian Fourier argument; LU-equivalent to Z8 (same Fourier form)",
                "D4_Q8": "matched complete labelled profile; 1|3 cuts flat 1/8 rank 8; two 2|2 cuts flat 1/8 rank 8; one 2|2 cut non-flat rank 20; LU-equivalent by exact unitary over Q(sqrt2,i) (round17_spectral_adv2 Theorem 6)",
            },
            "scoped_conclusion": (
                "no matched-B pair with non-flat 2|2 cuts and distinct GL orbits "
                "exists among order-8 group tensors: the unique non-flat matched-B "
                "pair D4/Q8 is LU-equivalent, and all abelian order-8 group "
                "tensors are isospectral and LU-equivalent; the abelian family is "
                "all-cuts flat"
            ),
        },
        "oa_ame_d4": {
            "source": "round17_isospectral / round17_spectral_adv2 / round17_balanced_adv (data only)",
            "facts": {
                "construction": "IrOA(16,4,4,2) from GF(4) with arbitrary unit phases, T(alpha)=(1/4) sum alpha_ij |i,j,L1(i,j),L2(i,j)>",
                "profiles": "all 14 labelled cuts maximally-rank flat: 1|3 flat 1/4 rank 4; 2|2 flat 1/16 rank 16",
                "non_lu_pair": "T_+ vs T_- (single sign flip) non-LU by Eq.(21) invariant 256 vs 208",
                "rank": "exact tensor rank = border rank = 16",
            },
            "scoped_conclusion": (
                "all cuts are flat maximal-rank, so there are no non-flat 2|2 cuts; "
                "the non-LU matched-B pair is blind to every quantum functional at "
                "all theta (Theorem 2 of round17_spectral_adv2) and to class K"
            ),
        },
        "bell_lift_T1_T2": {
            "source": "round17_fourparty / round17_balanced_adv / round17_spectral_adv2 (data only)",
            "facts": {
                "definition": "T1_m = M_2(A1,B,C) (x) Bell(A2,D1)...; T2_m = Delta_4(A1,B,C) (x) Bell(A2,D1)... with n=m+3 parties",
                "profiles": "all cuts flat matched, balanced, concise, connected",
                "ranks": "exact single-copy rank gap R(T2_1)=8 < R(T1_1)=16; R(T2_m)=4*2^m and 4*2^m+1 <= R(T1_m) <= 7*2^m",
                "separation_status": "distinct GL orbits and restriction-incomparable, but every cut flat so all laminar/singleton quantum and support points blind; spectral separation open, only if omega>2",
            },
            "scoped_conclusion": (
                "no non-flat 2|2 cuts in this family; no spectral-point separation "
                "is known or claimed"
            ),
        },
    }


# ---------------------------------------------------------------------------
# Primary literature
# ---------------------------------------------------------------------------


def citations() -> List[Dict[str, object]]:
    return [
        {
            "id": "Verstraete-Dehaene-De-Moor-Verschelde-2002",
            "url": "https://arxiv.org/abs/quant-ph/0109033",
            "title": "Four qubits can be entangled in nine different ways",
            "authors": "F. Verstraete, J. Dehaene, B. De Moor, H. Verschelde",
            "version": "arXiv:quant-ph/0109033 (6 Sep 2001); Phys. Rev. A 65, 052112 (2002), DOI 10.1103/PhysRevA.65.052112",
            "theorem": "SLOCC (GL(2)^4) classification of pure four-qubit states into nine parameterized normal-form families",
            "used_for": "context for the bounded four-qubit family searches; not used as a separating theorem",
        },
        {
            "id": "Rather-Ramadas-Kodiyalam-Lakshminarayan-2023",
            "url": "https://arxiv.org/html/2212.06737v2",
            "title": "Absolutely maximally entangled state equivalence and the construction of infinite quantum solutions to the problem of 36 officers of Euler",
            "authors": "S. A. Rather, N. Ramadas, V. Kodiyalam, A. Lakshminarayan",
            "version": "arXiv:2212.06737v2 (14 Sep 2023); Phys. Rev. A 108, 032412 (2023)",
            "theorem": "Theorem 1 (unique LU class of AME(4,3)); Theorem 2 (infinitely many LU classes of AME(4,d), d>=4); Eq. (19)-(22) LU invariants including the degree-4 contraction (21) and value 8(29+3 cos theta)",
            "used_for": "cited prior-lane data for the OA/AME(4,4) non-LU phase pair and as the template for local-unitary contractions; the prior lane tested Eq.(21) on the twisted order-4 pair and found 256 for both trivial and alternating phases (honest negative, recorded in results)",
        },
        {
            "id": "Goyeneche-Zyczkowski-2014",
            "url": "https://arxiv.org/pdf/1404.3586",
            "title": "Genuinely multipartite entangled states and orthogonal arrays",
            "authors": "D. Goyeneche, K. Zyczkowski",
            "version": "arXiv:1404.3586 (14 Apr 2014); Phys. Rev. A 90, 022316 (2014)",
            "theorem": "Theorem 2 (index-unity OA is irredundant and yields a k-uniform state); Eq. (9) phase-weighted IrOA state",
            "used_for": "context for OA/AME(4,4) all-cuts maximally mixed states (cited as data)",
        },
        {
            "id": "Christandl-Vrana-Zuiddam-2018",
            "url": "https://arxiv.org/abs/1709.07851",
            "title": "Universal points in the asymptotic spectrum of tensors",
            "authors": "M. Christandl, P. Vrana, J. Zuiddam",
            "version": "arXiv:1709.07851v3 (26 May 2018); J. Amer. Math. Soc. 36(1) (2023) 31-79, DOI 10.1090/jams/996",
            "theorem": "Definition 2.3 (upper support functional), Theorem 2.4, Lemma 3.2 (commuting projectors), Definition 3.3 (upper quantum functional E^theta), Definition 3.14 (noncrossing), Definition 3.16 (lower functional E_theta), Lemma 3.6 (restriction monotonicity), Theorem 3.24 (E_theta <= E^theta), Theorem 3.35",
            "used_for": "definitions and class K statements (lower/upper quantum functionals, laminar noncrossing bipartitions, restriction monotonicity)",
        },
        {
            "id": "Botero-Christandl-Fraser-Leigh-Nieuwboer-2026",
            "url": "https://arxiv.org/abs/2604.18283",
            "title": "On quantum functionals for higher-order tensors",
            "authors": "N. Botero, M. Christandl, T. C. Fraser, I. Leigh, H. Nieuwboer",
            "version": "arXiv:2604.18283v2 (18 Sep 2026)",
            "theorem": "Proposition 3.2 (E_theta <= E^theta <= M^theta for laminar theta); Definition 4.1 (T_lq); Proposition 4.2; Proposition 4.3; Claim D.3 and Remark D.4 (non-laminar upper functionals order-dependent and non-normalised on U_2^4)",
            "used_for": "flat matched-pair evaluation and the crossing/non-laminar warning; T_lq class K membership",
        },
        {
            "id": "Alman-Li-Pratt-2026",
            "url": "https://arxiv.org/abs/2604.01386",
            "title": "The edge of the asymptotic spectrum of tensors",
            "authors": "J. Alman, B. Li, K. Pratt",
            "version": "arXiv:2604.01386v2 (27 Sep 2026), FOCS 2026",
            "theorem": "Theorem 1.1/Corollary 8.7 (edge support functionals universal over every field); Proposition 1.9/Theorem 3.22 (existence of spectral points beyond grouped quantum functionals for d>=4 modes)",
            "used_for": "scope caution: exotic spectral points outside K exist abstractly; no values on our pairs are known",
        },
        {
            "id": "Sakabe-Dogan-Walter-2026",
            "url": "https://arxiv.org/abs/2601.21553",
            "title": "Strassen's support functionals coincide with the quantum functionals",
            "authors": "K. Sakabe, M. Dogan, M. Walter",
            "version": "arXiv:2601.21553v2 (2 Oct 2026), FOCS 2026",
            "theorem": "Theorem 1.1 (cited as I.1 in earlier notes): zeta^theta(t) = F_theta(t) over C",
            "used_for": "class K identification of singleton Strassen support functionals with the lower quantum functional",
        },
        {
            "id": "Houlberg-caution",
            "url": "https://doi.org/10.5281/zenodo.25205987",
            "title": "Houlberg packet (unrefereed, AI-authored, colliding identifier)",
            "authors": "Houlberg (unrefereed packet)",
            "version": "Zenodo DOI 10.5281/zenodo.25205987, v1.1.0 (14 Dec 2026)",
            "theorem": "no theorem used",
            "used_for": "explicit caution: unrefereed packet, not relied upon anywhere in this lane",
        },
    ]


def definitions() -> Dict[str, object]:
    return {
        "parties": 4,
        "fields": "amplitudes and spectra over Q(i) (Gaussian rationals, pairs of fractions.Fraction); no floating point; all ranks and characteristic polynomials exact",
        "spectral_profile": "B(T) = (Spec rho_A(T)) over all 14 labelled nontrivial cuts A|A^c, recorded as (rank, flat, nonzero eigenvalue when flat, zeros, dim_A, exact normalised characteristic polynomial)",
        "flat_cut": "all nonzero eigenvalues of rho_A equal 1/rank(rho_A); exact check K^2 = (tr K/rank) K with integer/rational arithmetic",
        "maximal_rank_flat": "flat and rank = min(dim V_A, dim V_{A^c})",
        "balanced": "rho_i(T) = I_{d_i}/d_i for every party; equivalently every singleton cut flat with rank d_i and eigenvalue 1/d_i",
        "concise": "flattening rank at party i equals the local dimension d_i",
        "connected": "every nontrivial cut flattening rank > 1 (no party-cut factorization)",
        "laminar_noncrossing": "bipartitions {S,S^c}, {T,T^c} are noncrossing iff one of S subset T, T subset S, S cap T = empty holds for some representatives; for 4 parties the 4 singleton bipartitions are noncrossing with everything and the three 2|2 bipartitions pairwise cross",
        "restriction_preorder": "S <= T iff S = (x_i A_i) T with all A_i invertible (GL)",
        "exact_rank": "tensor rank R(T); border rank is only claimed when squeezed between an exact support upper bound and an exact flattening-rank lower bound",
        "complex_conjugation": "C(T) = conjugate of all amplitudes coefficientwise; C is additive, multiplicative and restricts invertible local filters to conjugate invertible local filters",
        "bounded_scope": "all scans have declared finite caps and certify finite statements only",
    }
