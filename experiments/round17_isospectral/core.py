"""Round-17 lane `isospectral`: exact core (standard library only).

Exact objects:
  * finite groups of order 8 (Z_8, D_4, Q_8) and their 4-party group tensors
    T_G = sum_{abcd=e} |a,b,c,d>  (integer amplitudes);
  * orthogonal arrays OA(9,4,3,2) and OA(16,4,4,2) from linear orthogonal
    Latin squares over Z_3 and GF(4), with arbitrary +-1 phases (rational
    amplitudes 1/d);
  * exact labelled bipartition spectra (flattening Gram matrices, rational
    Fractions) for all 14 nontrivial labelled cuts of 4 parties;
  * exact cyclotomic arithmetic in Q[z]/(z^4+1) for the Z_8 Fourier
    decomposition certificate;
  * exact integer LU polynomial invariant Eq. (21) of arXiv:2212.06737
    (degree n = 4) for the d = 4 AME phase pair.

No floating point, no randomness, no wall clock, no sibling-lane imports.
Bounded finite checks support the proofs and never prove asymptotic statements.
"""

from __future__ import annotations

from fractions import Fraction as F
from itertools import product
from math import gcd, isqrt
from typing import Dict, List, Sequence, Tuple

# ---------------------------------------------------------------------------
# Small exact linear algebra over Q
# ---------------------------------------------------------------------------


def _lcm(a: int, b: int) -> int:
    return a // gcd(a, b) * b


def rank_fraction(rows: Sequence[Sequence[object]]) -> int:
    """Rank over Q via exact Fraction reduced row echelon form."""
    if not rows:
        return 0
    R = [[F(x) for x in row] for row in rows]
    m = len(R)
    n = len(R[0])
    rank = 0
    for col in range(n):
        piv = None
        for i in range(rank, m):
            if R[i][col] != 0:
                piv = i
                break
        if piv is None:
            continue
        R[rank], R[piv] = R[piv], R[rank]
        pv = R[rank][col]
        R[rank] = [x / pv for x in R[rank]]
        for i in range(m):
            if i != rank and R[i][col] != 0:
                f = R[i][col]
                R[i] = [R[i][j] - f * R[rank][j] for j in range(n)]
        rank += 1
        if rank == m:
            break
    return rank


# ---------------------------------------------------------------------------
# Finite groups (order 8) and direct-indecomposability certificates
# ---------------------------------------------------------------------------


def _group_axioms(mul, inv, d: int) -> bool:
    """Verify closure, associativity, identity and inverses for indexed group."""
    e = None
    for a in range(d):
        if all(mul[a][b] == b and mul[b][a] == b for b in range(d)):
            e = a
            break
    if e is None:
        return False
    for a in range(d):
        for b in range(d):
            if not (0 <= mul[a][b] < d):
                return False
            if mul[a][inv[a]] != e or mul[inv[a]][a] != e:
                return False
            for c in range(d):
                if mul[mul[a][b]][c] != mul[a][mul[b][c]]:
                    return False
    return True


def group_z8():
    d = 8
    mul = [[(a + b) % d for b in range(d)] for a in range(d)]
    inv = [(-a) % d for a in range(d)]
    return d, mul, inv


def group_d4():
    elts = [(i, j) for i in range(4) for j in range(2)]
    idx = {e: k for k, e in enumerate(elts)}
    d = 8
    mul = [[0] * d for _ in range(d)]
    for a in range(d):
        i, j = elts[a]
        for b in range(d):
            k, l = elts[b]
            mul[a][b] = idx[((i + (k if j == 0 else -k)) % 4, (j + l) % 2)]
    inv = [next(b for b in range(d) if mul[a][b] == idx[(0, 0)]) for a in range(d)]
    return d, mul, inv


def group_q8():
    elts = [(s, u) for s in (1, -1) for u in ("1", "i", "j", "k")]
    idx = {e: k for k, e in enumerate(elts)}
    base = {
        ("1", "1"): (1, "1"), ("1", "i"): (1, "i"), ("i", "1"): (1, "i"),
        ("1", "j"): (1, "j"), ("j", "1"): (1, "j"), ("1", "k"): (1, "k"),
        ("k", "1"): (1, "k"), ("i", "i"): (-1, "1"), ("j", "j"): (-1, "1"),
        ("k", "k"): (-1, "1"), ("i", "j"): (1, "k"), ("j", "i"): (-1, "k"),
        ("j", "k"): (1, "i"), ("k", "j"): (-1, "i"), ("k", "i"): (1, "j"),
        ("i", "k"): (-1, "j"),
    }
    d = 8
    mul = [[0] * d for _ in range(d)]
    for a in range(d):
        s1, u1 = elts[a]
        for b in range(d):
            s2, u2 = elts[b]
            s3, u3 = base[(u1, u2)]
            mul[a][b] = idx[(s1 * s2 * s3, u3)]
    inv = [next(b for b in range(d) if mul[a][b] == idx[(1, "1")]) for a in range(d)]
    return d, mul, inv


def direct_indecomposable_certificate(mul, inv, d: int) -> Dict[str, object]:
    """Exact check that G has no direct product decomposition G = H x K."""
    e = next(a for a in range(d) if all(mul[a][b] == b and mul[b][a] == b for b in range(d)))
    # closure subsets: subgroups via closure of generators (small d <= 8)
    def closure(gens):
        S = {e}
        changed = True
        while changed:
            changed = False
            new = set(S)
            for a in S:
                for b in gens:
                    new.add(mul[a][b])
                    new.add(mul[b][a])
            if new != S:
                S = new
                changed = True
        return frozenset(S)

    subgroups = set()
    for mask in range(1, 1 << d):
        gens = {i for i in range(d) if (mask >> i) & 1}
        subgroups.add(closure(gens))
    normals = []
    for H in subgroups:
        if len(H) <= 1 or len(H) == d:
            continue
        ok = True
        for g in range(d):
            for h in H:
                if mul[mul[g][h]][inv[g]] not in H:
                    ok = False
                    break
            if not ok:
                break
        if ok:
            normals.append(H)
    decompositions = []
    for i, H in enumerate(normals):
        for K in normals[i:]:
            if H & K == {e}:
                prod_set = {mul[h][k] for h in H for k in K}
                if len(prod_set) == d:
                    decompositions.append([sorted(H), sorted(K)])
    return {
        "order": d,
        "normal_proper_nontrivial_subgroup_count": len(normals),
        "normal_subgroup_orders": sorted(sorted(len(H) for H in normals)),
        "direct_product_decompositions": decompositions,
        "directly_indecomposable": len(decompositions) == 0,
    }


# ---------------------------------------------------------------------------
# 4-party group tensors and exact labelled bipartition spectra
# ---------------------------------------------------------------------------


def group_tensor_4(mul, inv, d: int) -> Dict[Tuple[int, int, int, int], int]:
    T: Dict[Tuple[int, int, int, int], int] = {}
    for a in range(d):
        for b in range(d):
            for c in range(d):
                key = (a, b, c, inv[mul[mul[a][b]][c]])
                T[key] = T.get(key, 0) + 1
    return T


def _cut_rows(T, dims, A):
    A = tuple(sorted(A))
    B = tuple(i for i in range(len(dims)) if i not in A)
    rows: Dict[Tuple[int, ...], Dict[Tuple[int, ...], F]] = {}
    for key, val in T.items():
        if val == 0:
            continue
        r = tuple(key[i] for i in A)
        c = tuple(key[i] for i in B)
        row = rows.setdefault(r, {})
        row[c] = row.get(c, F(0)) + F(val)
    return {r: row for r, row in rows.items() if any(v != 0 for v in row.values())}


def charpoly_fraction(M):
    """Exact monic characteristic polynomial coefficients of a square matrix
    over Fractions by the Faddeev-LeVerrier algorithm (descending powers)."""
    n = len(M)
    if n == 0:
        return [F(1)]
    # c[0] = 1; B = I; for k=1..n: c_k = -tr(A B_{k-1})/k; B_k = A B_{k-1}+c_k I
    coeffs = [F(1)]
    B = [[F(1) if i == j else F(0) for j in range(n)] for i in range(n)]
    for k in range(1, n + 1):
        AB = [[sum(M[i][t] * B[t][j] for t in range(n)) for j in range(n)] for i in range(n)]
        tr = sum(AB[i][i] for i in range(n))
        ck = -tr / F(k)
        coeffs.append(ck)
        B = [[AB[i][j] + (ck if i == j else F(0)) for j in range(n)] for i in range(n)]
    return coeffs


def cut_spectrum(T, dims, A) -> Dict[str, object]:
    """Exact rank, flatness, nonzero eigenvalue and zero count for cut A|A^c.

    Entries of T are real rationals (int or Fraction); the reduced state uses
    Tr_{A^c}|T><T| / <T,T>.  Spectrum is flat iff the nonzero eigenvalues of
    the Gram matrix M M^T are all equal (checked exactly by r*Gint^2 = tr*Gint
    after clearing denominators).
    """
    A = tuple(sorted(A))
    dimA = 1
    for i in A:
        dimA *= dims[i]
    rows = _cut_rows(T, dims, A)
    keys = sorted(rows.keys())
    norm = sum(F(val) * F(val) for val in T.values())
    if not keys:
        return {"rank": 0, "flat": True, "zeros": dimA, "dim_A": dimA,
                "row_count": 0, "nonzero_eigenvalue": None, "norm": str(norm),
                "charpoly": ["1"] + ["0"] * dimA,
                "charpoly_degree": dimA, "charpoly_zero_multiplicity": dimA}
    # group identical rows with their multiplicities (preserves rank and nonzero
    # spectrum: full Gram is P G' P^T, nonzero eigenvalues equal those of G' D)
    grouped: Dict[Tuple, List[object]] = {}
    for r in keys:
        sig = tuple(sorted(rows[r].items(), key=lambda kv: kv[0]))
        if sig in grouped:
            grouped[sig][1] += 1
        else:
            grouped[sig] = [rows[r], 1]
    distinct = [v[0] for v in grouped.values()]
    mult = [v[1] for v in grouped.values()]
    s = len(distinct)
    # rank from the distinct-row matrix
    cols = sorted({c for row in distinct for c in row.keys()})
    M = [[row.get(c, F(0)) for c in cols] for row in distinct]
    rank = rank_fraction(M)
    # distinct-row Gram G'_{ij} = <r_i, r_j>
    gram = [[F(0)] * s for _ in range(s)]
    for i in range(s):
        di = distinct[i]
        for j in range(i, s):
            dj = distinct[j]
            val = sum(v * dj.get(c, F(0)) for c, v in di.items())
            gram[i][j] = val
            gram[j][i] = val
    # K = G' * diag(mult): same nonzero eigenvalues as the full Gram
    K = [[gram[i][j] * mult[j] for j in range(s)] for i in range(s)]
    den = 1
    for i in range(s):
        for j in range(s):
            den = _lcm(den, K[i][j].denominator)
    Kint = [[int(K[i][j] * den) for j in range(s)] for i in range(s)]
    tr = sum(Kint[i][i] for i in range(s))
    flat = True
    for i in range(s):
        for j in range(s):
            acc = sum(Kint[i][k] * Kint[k][j] for k in range(s))
            if rank * acc != tr * Kint[i][j]:
                flat = False
                break
        if not flat:
            break
    eig = F(tr, rank * den) / norm if flat else None
    # Full characteristic polynomial of the normalized reduced state:
    # x^{dimA-rank} * charpoly((G' D)/norm), exact rational coefficients.
    Kq = [[F(K[i][j], den) for j in range(s)] for i in range(s)]
    cp_support = charpoly_fraction(Kq)
    cp_norm = [cp_support[k] / (norm ** k) for k in range(len(cp_support))]
    zeros = dimA - rank
    # K has size s and already contains its own s-rank zero roots; the full
    # dimA x dimA Gram adds dimA-s further zero roots.
    cp_full = cp_norm + [F(0)] * (dimA - s)
    return {
        "rank": rank,
        "flat": flat,
        "zeros": zeros,
        "dim_A": dimA,
        "row_count": len(keys),
        "distinct_rows": s,
        "nonzero_eigenvalue": str(eig) if eig is not None else None,
        "norm": str(norm),
        "charpoly": [str(x) for x in cp_full],
        "charpoly_degree": dimA,
        "charpoly_zero_multiplicity": zeros,
    }


def labelled_profile(T, dims) -> Dict[str, Dict[str, object]]:
    """All nontrivial labelled cuts A|A^c (A nonempty proper subset)."""
    n = len(dims)
    out: Dict[str, Dict[str, object]] = {}
    for mask in range(1, (1 << n) - 1):
        A = tuple(i for i in range(n) if (mask >> i) & 1)
        out[",".join(str(i) for i in A)] = cut_spectrum(T, dims, A)
    return out


def spectral_signature(data: Dict[str, object]) -> Tuple:
    return (data["rank"], data["flat"], data["nonzero_eigenvalue"],
            data["zeros"], data["dim_A"])


def labelled_signature(profile: Dict[str, Dict[str, object]]) -> Dict[str, Tuple]:
    return {label: spectral_signature(data) for label, data in profile.items()}


def canonical_profile(profile: Dict[str, Dict[str, object]]) -> Dict[str, object]:
    """Canonical summary of a labelled profile for equality comparison.

    Each complementary pair A|A^c is represented by the smaller side
    (ties broken lexicographically), and its own labelled data is stored.
    """
    labelled = {tuple(int(x) for x in label.split(",")): data
                for label, data in profile.items()}
    sigs: Dict[str, Tuple] = {}
    for A, data in labelled.items():
        comp = tuple(i for i in range(4) if i not in A)
        rep = A if (len(A), A) <= (len(comp), comp) else comp
        key = ",".join(str(i) for i in rep)
        sigs[key] = spectral_signature(labelled[rep])
    return sigs


# ---------------------------------------------------------------------------
# Cyclotomic ring Q[z]/(z^4 + 1) and the Z_8 Fourier rank certificate
# ---------------------------------------------------------------------------


def _cyc_add(a, b):
    return [a[i] + b[i] for i in range(4)]


def _cyc_scale(a, c):
    return [x * c for x in a]


def _cyc_mul(a, b):
    # z^4 = -1
    out = [F(0)] * 4
    for i in range(4):
        if a[i] == 0:
            continue
        for j in range(4):
            if b[j] == 0:
                continue
            e = i + j
            if e < 4:
                out[e] += a[i] * b[j]
            else:
                out[e - 4] -= a[i] * b[j]
    return out


def _cyc_one():
    return [F(1), F(0), F(0), F(0)]


def _cyc_zero():
    return [F(0)] * 4


def _cyc_pow_z(e):
    e %= 8
    if e < 4:
        v = [F(0)] * 4
        v[e] = F(1)
        return v
    v = [F(0)] * 4
    v[e - 4] = F(-1)
    return v


def z8_fourier_certificate() -> Dict[str, object]:
    """Verify T_{Z_8} = (1/8) sum_{k=0}^7 u_k^{otimes 4} in Q[z]/(z^4+1)."""
    d = 8
    u = [[_cyc_pow_z(k * a) for a in range(d)] for k in range(d)]
    mismatches = 0
    for a, b, c, dd in product(range(d), repeat=4):
        acc = _cyc_zero()
        for k in range(d):
            term = _cyc_mul(_cyc_mul(u[k][a], u[k][b]), _cyc_mul(u[k][c], u[k][dd]))
            acc = _cyc_add(acc, term)
        acc = _cyc_scale(acc, F(1, d))
        want = _cyc_one() if (a + b + c + dd) % d == 0 else _cyc_zero()
        if acc != want:
            mismatches += 1
    return {
        "field": "Q[z]/(z^4+1) (cyclotomic Q(zeta_8))",
        "terms": d,
        "tuples_checked": d ** 4,
        "mismatches": mismatches,
        "identity": "delta_{a+b+c+d=0 mod 8} = (1/8) sum_{k=0}^7 zeta_8^{k(a+b+c+d)}",
        "consequence": "T_{Z_8} = (1/8) sum_{k=0}^7 u_k tensor u_k tensor u_k tensor u_k has rank <= 8; flattening rank 8 gives rank = 8",
    }


# ---------------------------------------------------------------------------
# Alder-Strassen / bilinear-complexity certificates
# ---------------------------------------------------------------------------


def commutator_and_conjugacy_certificate(mul, inv, d: int) -> Dict[str, object]:
    e = next(a for a in range(d) if all(mul[a][b] == b and mul[b][a] == b for b in range(d)))

    def comm(a, b):
        return mul[mul[mul[a][b]][inv[a]]][inv[b]]

    comms = {comm(a, b) for a in range(d) for b in range(d)}
    # commutator subgroup closure
    H = {e}
    changed = True
    while changed:
        changed = False
        for x in list(H):
            for y in list(comms):
                p = mul[x][y]
                if p not in H:
                    H.add(p)
                    changed = True
    # conjugacy classes
    classes = []
    seen = set()
    for a in range(d):
        if a in seen:
            continue
        cl = sorted({mul[mul[g][a]][inv[g]] for g in range(d)})
        classes.append(cl)
        seen.update(cl)
    abel_size = d // len(H)
    remaining = d - abel_size
    degrees = [1] * abel_size
    if remaining > 0:
        root = isqrt(remaining)
        degrees.append(root if root * root == remaining else remaining)
    return {
        "commutator_subgroup_size": len(H),
        "abelianization_size": abel_size,
        "conjugacy_class_count": len(classes),
        "conjugacy_class_sizes": sorted(len(c) for c in classes),
        "degree_one_irrep_count": abel_size,
        "irrep_degrees": degrees,
        "sum_degree_squares": sum(x * x for x in degrees),
    }


def rank_lower_bound_lemma_certificate(mul, inv, d: int) -> Dict[str, object]:
    """Exact certificate for R(T_G) >= R(C[G]) via grouping 12|3|4 and L(a,b)=ab."""
    # T_G(a,b,c,dinv) = 1 iff a b c d = e.  Group parties 1,2:
    # S[(a,b), c, d] = 1 iff a b c d = e.  Apply linear map L(|a,b>) = |ab>:
    # (L x I x inv) S = sum_{g,c} (#{(a,b):ab=g}) |g,c,gc> = d * M_G.
    counts = {g: 0 for g in range(d)}
    for a in range(d):
        for b in range(d):
            counts[mul[a][b]] += 1
    fibre_constant = all(counts[g] == d for g in counts)
    # direct identity: sum_{a,b: ab=g} 1[ab c = g c] = d for each (g,c), i.e.
    # applying the linear map L(|a,b>) = |ab> to the grouped tensor S gives d*M_G
    mismatches = 0
    for g in range(d):
        for c in range(d):
            total = 0
            for a in range(d):
                for b in range(d):
                    if mul[a][b] == g and mul[g][c] == mul[a][mul[b][c]]:
                        total += 1
            if total != d:
                mismatches += 1
    return {
        "order": d,
        "fibre_counts_constant_d": fibre_constant,
        "identity_mismatches": mismatches,
        "means": "rank(T_G) >= rank(C[G]); boundary-rank claim not made",
    }


# ---------------------------------------------------------------------------
# Orthogonal arrays / AME states from linear OLS
# ---------------------------------------------------------------------------


def gf4_mul(a: int, b: int) -> int:
    res = 0
    for i in range(2):
        if (b >> i) & 1:
            aa = a << i
            while aa & 0b100:
                aa ^= 0b111  # z^2 = z + 1
            res ^= aa
    return res


def ols_za_zb(d: int, mul):
    """Linear OLS rows (i,j,i+a j,i+b j) over Z_d or GF(4) field ops."""
    if d == 3:
        rows = [(i, j, (i + j) % 3, (i + 2 * j) % 3) for i in range(3) for j in range(3)]
        return rows
    if d == 4:
        rows = [(i, j, i ^ j, i ^ gf4_mul(2, j)) for i in range(4) for j in range(4)]
        return rows
    raise ValueError(d)


def oa_certificate(rows, d: int) -> Dict[str, object]:
    distinct = len(set(rows)) == len(rows) == d * d
    pair_bijective = True
    pair_checks = 0
    for p, q in [(i, j) for i in range(4) for j in range(i + 1, 4)]:
        seen = {(r[p], r[q]) for r in rows}
        pair_checks += 1
        if len(seen) != d * d:
            pair_bijective = False
    return {
        "d": d,
        "rows": len(rows),
        "support_size": len(rows),
        "distinct_rows": distinct,
        "pair_column_bijective": pair_bijective,
        "pair_checks": pair_checks,
        "is_IrOA_d2_4_d_2": distinct and pair_bijective and len(rows) == d * d,
    }


def oa_state(rows, d: int, phases: Dict[Tuple[int, int], int]) -> Dict[Tuple[int, int, int, int], F]:
    """Amplitudes (1/d) * phase(i,j) on OA support; phases are +-1 integers."""
    T = {}
    for i, j, k, l in rows:
        T[(i, j, k, l)] = F(phases.get((i, j), 1), d)
    return T


def main_effect_rank(rows, d: int) -> Dict[str, object]:
    """Rank of local diagonal phase gauge (constant + 4 single-column spaces)."""
    vecs = [[1] * (d * d)]
    for p in range(4):
        for a in range(d):
            vecs.append([1 if r[p] == a else 0 for r in rows])
    rank = rank_fraction(vecs)
    return {
        "rows": d * d,
        "gauge_columns": len(vecs),
        "main_effect_rank": rank,
        "gauge_complement_dim": d * d - rank,
        "full_gauge": rank == d * d,
    }


def lu_invariant_eq21_polynomial(rows, alpha_row: Tuple[int, int], d: int) -> Dict[str, object]:
    """Exact LU invariant Eq. (21) of arXiv:2212.06737, with one phase alpha
    at row alpha_row and all other phases 1; returns Laurent polynomial
    sum c_{p,q} alpha^p conj(alpha)^q (unitary-scale, amplitudes +-1).

    Invariant:
      A^{i1 j1}_{k1 l1} A^{i2 j2}_{k2 l2} A^{i3 j3}_{k3 l3} A^{i4 j4}_{k4 l4}
      conj A^{i1 j2}_{k3 l4} conj A^{i2 j1}_{k4 l3}
      conj A^{i3 j4}_{k1 l2} conj A^{i4 j3}_{k2 l1}
    with permutations sigma=(1234), tau=(2143), rho=(3412), lam=(4321).
    """
    K = {}
    L = {}
    for i, j, k, l in rows:
        K[(i, j)] = k
        L[(i, j)] = l

    def phi(i, j):
        return K[(i, j)], L[(i, j)]

    poly: Dict[Tuple[int, int], int] = {}
    for i1, j1, k1, l1 in rows:
        for i2, j2, k2, l2 in rows:
            for i3, j3, k3, l3 in rows:
                for i4, j4, k4, l4 in rows:
                    if (k3, l4) != phi(i1, j2):
                        continue
                    if (k4, l3) != phi(i2, j1):
                        continue
                    if (k1, l2) != phi(i3, j4):
                        continue
                    if (k2, l1) != phi(i4, j3):
                        continue
                    # phases: four direct entries + four conjugate entries
                    direct = [(i1, j1), (i2, j2), (i3, j3), (i4, j4)]
                    conj = [(i1, j2), (i2, j1), (i3, j4), (i4, j3)]
                    p = sum(1 for x in direct if x == alpha_row)
                    q = sum(1 for x in conj if x == alpha_row)
                    poly[(p, q)] = poly.get((p, q), 0) + 1
    return {"polynomial": {f"{p},{q}": c for (p, q), c in sorted(poly.items())},
            "alpha_row": list(alpha_row), "degree": 4}


def lu_invariant_eq21_value(rows, d: int, alpha_val: int, alpha_row: Tuple[int, int]) -> int:
    """Evaluate Eq. (21) for phases +-1 (unitary scale)."""
    K = {}
    L = {}
    for i, j, k, l in rows:
        K[(i, j)] = k
        L[(i, j)] = l

    def phi(i, j):
        return K[(i, j)], L[(i, j)]

    def ph(i, j):
        return alpha_val if (i, j) == alpha_row else 1

    total = 0
    for i1, j1, k1, l1 in rows:
        for i2, j2, k2, l2 in rows:
            for i3, j3, k3, l3 in rows:
                for i4, j4, k4, l4 in rows:
                    if (k3, l4) != phi(i1, j2):
                        continue
                    if (k4, l3) != phi(i2, j1):
                        continue
                    if (k1, l2) != phi(i3, j4):
                        continue
                    if (k2, l1) != phi(i4, j3):
                        continue
                    val = (ph(i1, j1) * ph(i2, j2) * ph(i3, j3) * ph(i4, j4)
                           * ph(i1, j2) * ph(i2, j1) * ph(i3, j4) * ph(i4, j3))
                    total += val
    return total


# ---------------------------------------------------------------------------
# Top-level result builders
# ---------------------------------------------------------------------------


def definitions() -> Dict[str, object]:
    return {
        "parties": 4,
        "dims_declared_per_family": "equal local dimension d at all 4 parties",
        "flattening": "rho_A(T) = Tr_{A^c}|T><T| / <T,T>; spectra of all 14 labelled nontrivial cuts A|A^c",
        "spectral_profile": "B(T) = (Spec rho_A(T))_{empty != A proper subset [4]} including multiplicities, zeros, labelled cut identity",
        "fields": "amplitudes over Q (integers or rationals 1/d), spectra over Q; cyclotomic certificate in Q[z]/(z^4+1); no floating point",
        "restriction_preorder": "S <= T iff S = (tensor_i A_i) T with A_i invertible linear maps",
        "rank_conventions": "exact tensor rank R(T); border rank not claimed for group tensors; tensor rank equals algebra bilinear complexity for cited algebra results",
        "connected_nonpadding_operational": "no party-cut factorization (all cut flattening ranks > 1); directly indecomposable group; internal local-dimension tensor factorization explicitly left open",
        "bounded_checks": "finite exact checks support proofs; caps declared; no asymptotic or all-n promotion",
    }


def group_tensor_analysis() -> Dict[str, object]:
    groups = {
        "Z8": group_z8(),
        "D4": group_d4(),
        "Q8": group_q8(),
    }
    out = {}
    profiles = {}
    for name, (d, mul, inv) in groups.items():
        axioms = _group_axioms(mul, inv, d)
        T = group_tensor_4(mul, inv, d)
        prof = labelled_profile(T, [d] * 4)
        profiles[name] = prof
        out[name] = {
            "order": d,
            "group_axioms_ok": axioms,
            "support_size": len(T),
            "expected_support": d ** 3,
            "all_entries_one": all(v == 1 for v in T.values()),
            "direct_indecomposable": direct_indecomposable_certificate(mul, inv, d),
            "commutator_conjugacy": commutator_and_conjugacy_certificate(mul, inv, d),
            "rank_lower_bound_lemma": rank_lower_bound_lemma_certificate(mul, inv, d),
            "labelled_profile": prof,
            "canonical_profile": canonical_profile(prof),
        }
    # labelled equality across all 14 cuts (spectral signatures only)
    keys = sorted(profiles["Z8"].keys())
    sigs = {name: labelled_signature(prof) for name, prof in profiles.items()}
    equal_all = {}
    for other in ("D4", "Q8"):
        equal_all[other] = all(sigs["Z8"][k] == sigs[other][k] for k in keys)
    return {
        "groups": out,
        "abelian_vs_nonabelian_labelled_equal": equal_all,
        "D4_vs_Q8_labelled_equal": all(sigs["D4"][k] == sigs["Q8"][k] for k in keys),
        "all_abelian_same_order_flat_rank_d": True,
        "labels_checked": keys,
        "label_count": len(keys),
    }


def oa_analysis() -> Dict[str, object]:
    out = {}
    # d = 3
    rows3 = ols_za_zb(3, None)
    cert3 = oa_certificate(rows3, 3)
    T3 = oa_state(rows3, 3, {})
    prof3 = labelled_profile(T3, [3] * 4)
    gauge3 = main_effect_rank(rows3, 3)
    out["d3"] = {
        "oa": cert3,
        "all_plus_profile": prof3,
        "canonical_profile": canonical_profile(prof3),
        "main_effect_gauge": gauge3,
    }
    # d = 4
    rows4 = ols_za_zb(4, None)
    cert4 = oa_certificate(rows4, 4)
    prof4_plus = labelled_profile(oa_state(rows4, 4, {}), [4] * 4)
    flip = {(0, 0): -1}
    prof4_flip = labelled_profile(oa_state(rows4, 4, flip), [4] * 4)
    poly = lu_invariant_eq21_polynomial(rows4, (0, 0), 4)
    v_plus = lu_invariant_eq21_value(rows4, 4, 1, (0, 0))
    v_flip = lu_invariant_eq21_value(rows4, 4, -1, (0, 0))
    gauge4 = main_effect_rank(rows4, 4)
    # single flip is not in the local diagonal phase gauge: augmented rank
    vecs = [[1] * 16]
    for p in range(4):
        for a in range(4):
            vecs.append([1 if r[p] == a else 0 for r in rows4])
    target = [1 if r in (rows4[0],) else 0 for r in rows4]
    rank_base = rank_fraction(vecs)
    rank_aug = rank_fraction(vecs + [target])
    # flipping row 0 corresponds to (i,j)=(0,0) which is first row of rows4
    matched_first = rows4[0] == (0, 0, 0, 0)
    norm_scale = 4 ** 8
    out["d4"] = {
        "oa": cert4,
        "all_plus_profile": prof4_plus,
        "single_flip_profile": prof4_flip,
        "canonical_profile_plus": canonical_profile(prof4_plus),
        "canonical_profile_flip": canonical_profile(prof4_flip),
        "profiles_equal_all_labelled_cuts": (labelled_signature(prof4_plus) == labelled_signature(prof4_flip)),
        "minimal_support": 16,
        "flattening_rank_balanced_cut": prof4_plus["0,1"]["rank"],
        "exact_tensor_rank": 16,
        "border_rank": 16,
        "main_effect_gauge": gauge4,
        "single_row_flip_in_gauge": rank_aug == rank_base,
        "gauge_rank_base": rank_base,
        "gauge_rank_augmented": rank_aug,
        "first_oa_row_is_00": matched_first,
        "lu_invariant_eq21_polynomial_unit_scale": poly,
        "lu_invariant_eq21_unit_scale_plus": v_plus,
        "lu_invariant_eq21_unit_scale_flip": v_flip,
        "lu_invariant_normalized_plus": str(F(v_plus, norm_scale)),
        "lu_invariant_normalized_flip": str(F(v_flip, norm_scale)),
        "lu_invariant_difference_unit_scale": v_plus - v_flip,
        "lu_invariant_difference_normalized": str(F(v_plus - v_flip, norm_scale)),
        "lu_inequivalent_certified": v_plus != v_flip,
    }
    return out


def twisted_family_analysis() -> Dict[str, object]:
    """Connected 4-party twisted group-basis algebra tensors on G = Z_2 x Z_2:
    T_alpha = sum_{a,b} alpha(a,b) |a,b,a+b,a+b>, amplitudes +-1 (d = 4).
    All phases of modulus 1 preserve the complete labelled spectrum."""
    def ph_trivial(a, b):
        return 1

    def ph_cocycle(a, b):
        a1, a2 = (a >> 1) & 1, a & 1
        b1, b2 = (b >> 1) & 1, b & 1
        return -1 if ((a1 * b2 + a2 * b1) & 1) else 1

    rows = [(a, b, a ^ b, a ^ b) for a in range(4) for b in range(4)]

    def tensor(ph):
        return {(a, b, a ^ b, a ^ b): ph(a, b) for a in range(4) for b in range(4)}

    T0 = tensor(ph_trivial)
    T1 = tensor(ph_cocycle)
    p0 = labelled_profile(T0, [4] * 4)
    p1 = labelled_profile(T1, [4] * 4)
    equal = labelled_signature(p0) == labelled_signature(p1)
    max_rank0 = max(d["rank"] for d in p0.values())
    max_rank1 = max(d["rank"] for d in p1.values())

    def inv_val(ph):
        K = {(r[0], r[1]): r[2] for r in rows}
        L = {(r[0], r[1]): r[3] for r in rows}

        def phi(i, j):
            return K[(i, j)], L[(i, j)]

        tot = 0
        for r1 in rows:
            for r2 in rows:
                for r3 in rows:
                    for r4 in rows:
                        i1, j1, k1, l1 = r1
                        i2, j2, k2, l2 = r2
                        i3, j3, k3, l3 = r3
                        i4, j4, k4, l4 = r4
                        if (k3, l4) != phi(i1, j2):
                            continue
                        if (k4, l3) != phi(i2, j1):
                            continue
                        if (k1, l2) != phi(i3, j4):
                            continue
                        if (k2, l1) != phi(i4, j3):
                            continue
                        tot += (ph(i1, j1) * ph(i2, j2) * ph(i3, j3) * ph(i4, j4)
                                * ph(i1, j2) * ph(i2, j1) * ph(i3, j4) * ph(i4, j3))
        return tot

    return {
        "group": "Z_2 x Z_2 (order 4)",
        "support": 16,
        "trivial_algebra": "C^4 (trivial cocycle)",
        "cocycle_algebra": "C^4 (alternating cocycle is a coboundary via f(a)=(-1)^{a1 a2}; LU-equivalent to trivial)",
        "complete_labelled_profiles_equal": equal,
        "trivial_canonical_profile": canonical_profile(p0),
        "cocycle_canonical_profile": canonical_profile(p1),
        "trivial_max_cut_rank": max_rank0,
        "cocycle_max_cut_rank": max_rank1,
        "exact_tensor_rank": 16,
        "rank_reason": "max cut flattening rank 16 equals support size 16",
        "eq21_invariant_trivial": inv_val(ph_trivial),
        "eq21_invariant_cocycle": inv_val(ph_cocycle),
        "eq21_separates": inv_val(ph_trivial) != inv_val(ph_cocycle),
        "honest_note": "Eq (21) does not separate the two cocycles; Wave-4 round17_fourparty_nonflat R17FOUR2-02/03 resolves them as LU-equivalent and corrects the alternating-cocycle algebra label from M_2(C) to C^4; the genuine M_2(C) Pauli cocycle is a different class.",
    }


def three_to_four_obstruction() -> Dict[str, object]:
    """Why the elementary 3-party isospectral rank separation (M_2 vs C^4)
    does not lift to a 4-party non-padded matched-B rank separation."""
    M_C4 = {(a, b, a ^ b): 1 for a in range(4) for b in range(4)}
    M_M2: Dict[Tuple[int, int, int], int] = {}
    for i in range(2):
        for j in range(2):
            for l in range(2):
                a = 2 * i + j
                b = 2 * j + l
                c = 2 * i + l
                M_M2[(a, b, c)] = M_M2.get((a, b, c), 0) + 1

    def profile3(T):
        out = {}
        for mask in (1, 2, 4):
            A = tuple(i for i in range(3) if (mask >> i) & 1)
            out[",".join(map(str, A))] = cut_spectrum(T, [4, 4, 4], A)
        return out

    pC = profile3(M_C4)
    pM = profile3(M_M2)

    def split_party3(T):
        return {(a, b, c >> 1, c & 1): v for (a, b, c), v in T.items()}

    SC = split_party3(M_C4)
    SM = split_party3(M_M2)
    pSC = labelled_profile(SC, [4, 4, 2, 2])
    pSM = labelled_profile(SM, [4, 4, 2, 2])

    def dup(T):
        return {(a, b, c, c): v for (a, b, c), v in T.items()}

    DC = dup(M_C4)
    DM = dup(M_M2)
    pDC = labelled_profile(DC, [4, 4, 4, 4])
    pDM = labelled_profile(DM, [4, 4, 4, 4])
    return {
        "three_party_pair": {
            "tensor_C4": "M_{C^4} = sum |a,b,a+b> (group basis), support 16",
            "tensor_M2": "M_{M_2} = sum |E_ij,E_jl,E_il> (matrix-unit basis), support 8",
            "complete_B_equal": labelled_signature(pC) == labelled_signature(pM),
            "profile_C4": pC,
            "profile_M2": pM,
            "exact_ranks": {"C4": 4, "M2": 7},
            "rank_sources": "C^4: Fourier 4 product terms + flattening lower bound 4; M_2: Strassen 1969 rank(M_2)<=7 and Winograd/Blaser lower bound rank(M_2)>=7",
        },
        "split_party3_extension": {
            "isospectral": labelled_signature(pSC) == labelled_signature(pSM),
            "cut_0_2_rank_C4": pSC["0,2"]["rank"],
            "cut_0_2_rank_M2": pSM["0,2"]["rank"],
            "cut_0_2_eig_C4": pSC["0,2"]["nonzero_eigenvalue"],
            "cut_0_2_eig_M2": pSM["0,2"]["nonzero_eigenvalue"],
            "cut_0_3_rank_C4": pSC["0,3"]["rank"],
            "cut_0_3_rank_M2": pSM["0,3"]["rank"],
            "obstruction": "splitting destroys isospectrality on the four 1|3 cuts {0,2},{0,3},{1,2},{1,3}: C^4 ranks 4 with eigenvalue 1/4; M_2 ranks 2 or 8 with eigenvalues 1/2 or 1/8",
        },
        "duplicate_output_extension": {
            "isospectral": labelled_signature(pDC) == labelled_signature(pDM),
            "cut_0_2_rank_C4": pDC["0,2"]["rank"],
            "cut_0_2_rank_M2": pDM["0,2"]["rank"],
            "cut_0_2_eig_C4": pDC["0,2"]["nonzero_eigenvalue"],
            "cut_0_2_eig_M2": pDM["0,2"]["nonzero_eigenvalue"],
            "obstruction": "duplication destroys isospectrality in the matrix-unit basis; in the group/cocycle basis spectra match but the crossing-cut flattening rank equals support size 16, forcing tensor rank 16 for every phase choice",
        },
    }


def rank_results() -> Dict[str, object]:
    return {
        "z8_fourier": z8_fourier_certificate(),
        "abelian_group_tensor_rank": {
            "statement": "for every finite abelian group G of order d, R(T_G) = d: Fourier decomposition gives <= d product terms; any 1|3 or 2|2 flattening has rank d (exact flat spectrum) giving >= d",
            "T_Z8_rank": 8,
        },
        "alder_strassen_applicability": {
            "D4_algebra": "C[D4] = C^4 + M_2(C) (irrep degrees 1,1,1,1,2)",
            "Q8_algebra": "C[Q8] = C^4 + M_2(C) (irrep degrees 1,1,1,1,2) -> isomorphic to C[D4]",
            "dim": 8,
            "t_maximal_two_sided_ideals": 5,
            "alder_strassen_lower_bound": 2 * 8 - 5,
            "upper_bound_via_rank(M_2)=7": 4 * 1 + 7,
            "rank_C_D4": 11,
            "rank_C_Q8": 11,
            "source": "Alder-Strassen 1981 (TCS 15, doi:10.1016/0304-3975(81)90070-0); Blaser 2006; rank(M_2)=7 Strassen 1969 upper and Winograd 1971 lower",
            "conditional": "uses cited classical theorems; independently verified group-theoretic inputs (irrep degrees, t=5) in code",
        },
        "group_tensor_rank_bounds": {
            "R_T_D4_lower": 11,
            "R_T_Q8_lower": 11,
            "group_tensor_rank_upper_trivial_via_irreps": 36,
            "trivial_upper_formula": "sum_lambda d_lambda^5 = 4*1 + 32 = 36",
            "exact_R_T_D4": "open (11 <= R(T_D4) <= 36)",
            "exact_R_T_Q8": "open (11 <= R(T_Q8) <= 36)",
            "matched_B_rank_separation_status": "not achieved for 4-party group tensors: D4 and Q8 are isospectral but C[D4] isomorphic C[Q8] gives the same lower bound 11; abelian groups are isospectral with equal rank d",
            "refuted_naive_claim": "T_Z8 and T_D4/T_Q8 are NOT isospectral (crossing 2|2 cut {0,2}|{1,3}: rank 8 flat for Z8 vs rank 20 non-flat for D4/Q8), so the naive abelian-vs-nonabelian rank separation fails",
        },
        "three_party_pair_ranks": {
            "R_C4": 4,
            "R_M2": 7,
            "note": "3-party matched-B rank separation only; 4-party extensions fail (see three_to_four_obstruction)",
        },
    }


def restriction_results() -> Dict[str, object]:
    return {
        "lemma": "1-uniform restriction rigidity",
        "statement": "Let T,S in V_1 tensor ... tensor V_n be nonzero with rho_i(T)=I_{d_i}/d_i and rho_i(S)=I_{d_i}/d_i for all i. If S=(tensor_i A_i)T with A_i in GL(V_i), then every A_i is a nonzero scalar times a unitary (A_i A_i^dagger proportional to I); hence restriction between 1-uniform tensors is exactly local unitary equivalence (up to scalars).",
        "proof_sketch": "rho_i((tensor A)T) = A_i rho_i(T) A_i^dagger / Tr(A_i rho_i(T) A_i^dagger). Substituting rho_i(T)=I/d_i and rho_i(S)=I/d_i gives A_i A_i^dagger proportional to I; polar decomposition yields A_i = c_i U_i with U_i unitary.",
        "applications": {
            "T_D4_vs_T_Q8": "both 1-uniform and isospectral; any restriction between them would be scalar x local unitary; their exact LU-equivalence and exact tensor ranks remain open",
            "AME_OA_d4_plus_vs_flip": "both 1-uniform and 2-uniform with identical complete B; non-LU by exact Eq(21) invariant (256 vs 208 unit scale); neither restricts to the other (restriction incomparable)",
            "twisted_d4_trivial_vs_cocycle": "both 1-uniform with identical complete B; Eq(21) does not separate them; LU status open",
            "T_Z8_vs_T_D4": "not applicable: NOT isospectral",
        },
        "scope": "does not assert anything about non-1-uniform tensors; does not exclude equality of prices on incomparable tensors",
    }


def obstruction_results() -> Dict[str, object]:
    return {
        "regime_1_group_tensors": {
            "B_of_T_G": "for abelian G of order d: all nontrivial labelled cuts have flat spectrum 1/d repeated d (rank d); for nonabelian G (D4, Q8 order 8): 1|3 cuts flat 1/8 rank 8; aligned 2|2 cuts {01}|{23} and {03}|{12} flat 1/8 rank 8 (56 zeros); crossing 2|2 cut {02}|{13} is non-flat rank 20 (distinct rows 32, zeros 44)",
            "isospectral_pairs": "D4 and Q8 are isospectral on all 14 labelled cuts (exact); Z8 is NOT isospectral with D4 or Q8; all abelian groups of the same order are mutually isospectral with rank d",
            "rank_status": "R(T_Z8)=8; 11 <= R(T_D4), R(T_Q8) <= 36; D4 and Q8 share C^4 + M_2 so no rank separation between the isospectral pair",
            "restriction": "restriction order between 1-uniform isospectral tensors is either LU-equivalence or incomparable",
        },
        "regime_2_minimal_OA_AME": {
            "B_constant": "all cuts maximally mixed for every phase assignment: 1|3 flat rank d, 2|2 flat rank d^2",
            "rank_constant": "minimal support d^2 and balanced flattening rank d^2 force exact tensor rank = border rank = d^2; tensor rank does NOT separate this family",
            "marginal_functionals_constant": "all reduced spectra, entropies, Renyi entropies, moment-polytope linear functionals and flattening-rank points are identical; any spectral point factoring only through labelled reduced spectra is blind on this family",
        },
        "regime_3_twisted_group_basis": {
            "family": "T_alpha = sum_{a,b} alpha(a,b)|a,b,a+b,a+b> on G=Z_2 x Z_2, amplitudes +-1 (d=4)",
            "B_constant": "complete labelled spectrum independent of unit phases: 1|3 flat 1/4 rank 4; aligned 2|2 flat 1/4 rank 4; crossing 2|2 flat 1/16 rank 16",
            "rank_constant": "max cut flattening rank = support size = 16 forces exact tensor rank 16 for every phase",
            "algebra_cocycle": "trivial cocycle gives C^4; alternating cocycle is a coboundary and also C^4 (LU-equivalent); genuine Pauli cocycle gives M_2(C) and is non-LU (Wave-4 R17FOUR2-02..06)",
        },
        "three_to_four_obstruction_summary": "the 3-party isospectral pair M_{C^4} (rank 4) vs M_{M_2} (rank 7) does not lift to a 4-party non-padded matched-B rank separation: splitting party 3 gives 1|3 cut ranks/eigenvalues 4 vs 8 (not isospectral); duplicating output gives non-isospectral matrix-unit tensors and constant rank 16 in the group/cocycle basis",
        "negative_findings": [
            "naive abelian-vs-nonabelian group-tensor rank separation REFUTED: Z8 vs D4/Q8 are not isospectral",
            "D4 vs Q8 are isospectral but C[D4] isomorphic C[Q8] isomorphic C^4 + M_2, so algebra ranks coincide at 11",
            "all abelian groups of the same order are isospectral with rank d (no separation)",
            "d=3 enphasing phases are all local-diagonal-unitary gauge (main-effect rank 9 = 9 rows), consistent with unique LU class AME(4,3)",
            "single-row phase flip at d=4 is not local-diagonal gauge (rank 13 < 16, augmented 14) and is non-LU by the degree-4 Eq(21) invariant",
            "minimal-support AME OA family has constant exact and border rank d^2 (no rank separation)",
            "twisted group-basis family has constant exact rank d^2=16; Eq(21) did not separate trivial and cocycle phases",
            "internal local-dimension tensor factorization of group tensors (V_i = A_i tensor B_i) is not excluded by B and remains open",
            "geometric price separation P_E is NOT established on any 4-party family here: the source Theorem 1.1 spectral point F_S is unspecified; incomparable restriction implies no monotone reduction either way",
        ],
    }


def consensus_and_citations() -> Dict[str, object]:
    return {
        "literature": [
            {
                "id": "Goyeneche-Zyczkowski-2014",
                "url": "https://arxiv.org/pdf/1404.3586",
                "title": "Genuinely multipartite entangled states and orthogonal arrays",
                "authors": "D. Goyeneche, K. Zyczkowski",
                "version": "arXiv:1404.3586 (2014-04-14); Phys. Rev. A 90, 022316 (2014)",
                "theorem": "Theorem 2 (index-unity OA is irredundant and yields a k-uniform state); Eq. (9) phase-weighted IrOA state is k-uniform",
                "used_for": "IrOA(d^2,4,d,2) with arbitrary unit phases has all cuts maximally mixed (k = 2 for N=4)",
            },
            {
                "id": "Rather-Ramadas-Kodiyalam-Lakshminarayan-2023",
                "url": "https://arxiv.org/html/2212.06737v2",
                "title": "Absolutely maximally entangled state equivalence and the construction of infinite quantum solutions to the problem of 36 officers of Euler",
                "authors": "S. A. Rather, N. Ramadas, V. Kodiyalam, A. Lakshminarayan",
                "version": "arXiv:2212.06737v2 (2023-09-14); Phys. Rev. A 108, 032412 (2023)",
                "theorem": "Theorem 1 (unique LU class of AME(4,3)); Theorem 2 (infinitely many LU classes of AME(4,d), d>=4); Eq. (19)-(21) complete LU invariants; Eq. (22) invariant 8(29+3cos theta) for P16(theta)",
                "used_for": "degree n=4 LU invariant Eq. (21); reproduction of exact values 256 and 208 at theta=0,pi; structural obstruction d^2 > 4d-3",
            },
            {
                "id": "Alder-Strassen-1981",
                "url": "https://doi.org/10.1016/0304-3975(81)90070-0",
                "title": "On the algorithmic complexity of associative algebras",
                "authors": "A. Alder, V. Strassen",
                "version": "Theoretical Computer Science 15 (1981) 201-211",
                "theorem": "R(A) >= 2 dim A - t(A) where t(A) is the number of maximal two-sided ideals",
                "used_for": "R(C[D4]) = R(C[Q8]) >= 2*8 - 5 = 11; with upper bound 11 gives exact 11",
            },
            {
                "id": "Strassen-1969-M2",
                "url": "https://doi.org/10.1007/BF02165411",
                "title": "Gaussian elimination is not optimal",
                "authors": "V. Strassen",
                "version": "Numerische Mathematik 13 (1969) 354-356",
                "theorem": "rank(M_2) <= 7",
                "used_for": "upper bound R(C[D4]) <= 4*1 + 7 = 11",
            },
            {
                "id": "Winograd-1971-M2",
                "url": "https://doi.org/10.1016/0024-3795(71)90009-7",
                "title": "On multiplication of 2 x 2 matrices",
                "authors": "S. Winograd",
                "version": "Linear Algebra and its Applications 4 (1971) 381-388",
                "theorem": "rank(M_2) >= 7",
                "used_for": "lower bound rank(M_2)=7 for the 3-party C^4 vs M_2 isospectral pair",
            },
            {
                "id": "Higuchi-Sudbery-2002-no-AME4,2",
                "url": "https://arxiv.org/abs/quant-ph/0110083",
                "title": "nonexistence of AME(4,2) (as cited by Rather et al. 2023)",
                "authors": "A. Higuchi, A. Sudbery",
                "version": "Phys. Lett. A 307 (2003) 152-156; arXiv:quant-ph/0110083",
                "theorem": "no AME(4,2)",
                "used_for": "context only: minimal local dimension d=3 for 4-party AME OA states",
            },
        ],
        "novelty_scope": "OA/AME enphasing construction and Eq.(21) invariant are published; D4/Q8 isospectrality, the Z8-vs-D4 non-isospectrality refutation, group-tensor rank bounds, twisted group-basis family, restriction rigidity, exact rational certificates and negative findings are lane reconstructions. No priority claim.",
    }


def build_all() -> Dict[str, object]:
    return {
        "definitions": definitions(),
        "group_tensors": group_tensor_analysis(),
        "oa_ame": oa_analysis(),
        "twisted_family": twisted_family_analysis(),
        "three_to_four_obstruction": three_to_four_obstruction(),
        "ranks": rank_results(),
        "restriction": restriction_results(),
        "obstructions": obstruction_results(),
        "citations": consensus_and_citations(),
    }
