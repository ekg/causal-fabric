"""Round-17 lane `stabilizer`: exact core (Python standard library only).

Exact algebra for stabilizer / graph-state / CSS / linear-code / matroid /
perfect (holographic, AME) tensors with matching complete labeled bipartition
cut spectra.

Contents (all exact: integers, ``fractions.Fraction``, GF(p) arithmetic; no
floating point, no randomness, no wall clock, no sibling-lane imports):

1.  Exact linear algebra over Q and over GF(p).
2.  Binary linear-code tensors ``T_C = sum_{x in C} |x>``: flattening ranks,
    exact flat-spectrum certificates ``rho_A = 2^{-lambda} P`` via the integer
    identity ``G^2 = c G`` on ``G = M M^T``, and the identity
    ``rank_Q(fl_A T_C) = 2^{lambda_M(A)}`` with ``lambda_M`` the matroid
    connectivity of the column matroid of a generator matrix of ``C``.
3.  Exhaustive enumeration of all subspaces of GF(2)^n (n <= 5) and of all
    graphs on n <= 6 labeled vertices, with labeled cut-rank profiles and
    local-complementation (LC) orbits.
4.  Qubit stabilizer tensors: exact state construction from commuting Pauli
    generators, exact entanglement profile from the stabilizer group, and
    cross-checks against direct rational flattening ranks.
5.  Perfect / AME / holographic tensors: the 5-qubit code ([[5,1,3]]) logical
    states and the exact family ``T_c = |0_L> + c |1_L>`` (all ``c`` give
    AME(5,2) states with the identical complete labeled flat spectrum), plus
    the 4-qutrit AME(4,3) tensor and rank certificates.
6.  Exact SLOCC / local-unitary Lie-algebra invariants
    ``dim L(T)``, ``dim LS(T)``, ``dim LU-stab(T)`` and their projections.
7.  Qutrit (p = 3) weighted graph states: labeled cut-rank profiles over GF(3)
    and ``SL(2,3)^n`` Lagrangian orbits.
"""

from __future__ import annotations

from fractions import Fraction
from itertools import combinations, product
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

F = Fraction

# ---------------------------------------------------------------------------
# 1. Exact linear algebra
# ---------------------------------------------------------------------------


def rref_fraction(rows: Sequence[Sequence[object]]) -> Tuple[List[List[Fraction]], List[int], int]:
    """Reduced row echelon form over Q.  Returns (nonzero rows, pivots, rank)."""
    if not rows:
        return [], [], 0
    R = [[F(x) for x in row] for row in rows]
    m, ncol = len(R), len(R[0])
    pivots: List[int] = []
    r = 0
    for c in range(ncol):
        p = None
        for i in range(r, m):
            if R[i][c] != 0:
                p = i
                break
        if p is None:
            continue
        R[r], R[p] = R[p], R[r]
        pv = R[r][c]
        R[r] = [x / pv for x in R[r]]
        for i in range(m):
            if i != r and R[i][c] != 0:
                f = R[i][c]
                R[i] = [a - f * b for a, b in zip(R[i], R[r])]
        pivots.append(c)
        r += 1
    return R, pivots, r


def rank_Q(rows: Sequence[Sequence[object]]) -> int:
    return rref_fraction(rows)[2]


def nullspace_basis_Q(rows: Sequence[Sequence[object]]) -> List[List[Fraction]]:
    """Basis of {v : rows * v = 0} over Q."""
    R, pivots, r = rref_fraction(rows)
    ncol = len(R[0])
    free = [c for c in range(ncol) if c not in pivots]
    basis = []
    for f in free:
        v = [F(0)] * ncol
        v[f] = F(1)
        for i, p in enumerate(pivots):
            v[p] = -R[i][f]
        basis.append(v)
    return basis


def nullity_Q(rows: Sequence[Sequence[object]]) -> int:
    return len(nullspace_basis_Q(rows))


def rref_mod(rows: Sequence[Sequence[int]], p: int) -> Tuple[List[List[int]], int]:
    """Row-reduced echelon form over GF(p); returns (rows, rank)."""
    R = [[x % p for x in row] for row in rows]
    if not R:
        return [], 0
    m, ncol = len(R), len(R[0])
    r = 0
    for c in range(ncol):
        piv = None
        for i in range(r, m):
            if R[i][c] % p:
                piv = i
                break
        if piv is None:
            continue
        R[r], R[piv] = R[piv], R[r]
        inv = pow(R[r][c], p - 2, p)
        R[r] = [(x * inv) % p for x in R[r]]
        for i in range(m):
            if i != r and R[i][c] % p:
                f = R[i][c]
                R[i] = [(a - f * b) % p for a, b in zip(R[i], R[r])]
        r += 1
    return R, r


def rank_mod(rows: Sequence[Sequence[int]], p: int) -> int:
    return rref_mod(rows, p)[1]


def rank_f2_bitrows(rows: Iterable[int]) -> int:
    """GF(2) rank of a list of bitmask rows."""
    rows = [r for r in rows if r]
    if not rows:
        return 0
    rows = list(rows)
    r = 0
    maxb = max(rows).bit_length()
    for c in range(maxb):
        piv = None
        for i in range(r, len(rows)):
            if rows[i] >> c & 1:
                piv = i
                break
        if piv is None:
            continue
        rows[r], rows[piv] = rows[piv], rows[r]
        for i in range(len(rows)):
            if i != r and (rows[i] >> c & 1):
                rows[i] ^= rows[r]
        r += 1
    return r


# ---------------------------------------------------------------------------
# 2. Tensors over Q: arrays, flattenings, exact flat-spectrum certificates
# ---------------------------------------------------------------------------


def tensor_array(coeffs: Dict[int, object], n: int) -> List[Fraction]:
    """Dense array of length 2^n; party i is bit i; missing entries are 0."""
    arr = [F(0)] * (1 << n)
    for x, c in coeffs.items():
        arr[x] = F(c)
    return arr


def circle_cut_reps(n: int) -> List[int]:
    """One representative per complement pair of nontrivial cuts (bitmask)."""
    reps = []
    for A in range(1, (1 << n) - 1):
        if A & 1:  # canonical: contain vertex 0
            reps.append(A)
    return reps


def flatten_Q(arr: Sequence[Fraction], n: int, A_mask: int) -> List[List[Fraction]]:
    """Flattening across A | A^c.  Rows indexed by bits of A in increasing order."""
    A = [i for i in range(n) if A_mask >> i & 1]
    Ac = [i for i in range(n) if not (A_mask >> i & 1)]
    rows = []
    for r in range(1 << len(A)):
        mask = 0
        for t, i in enumerate(A):
            if r >> t & 1:
                mask |= 1 << i
        rows.append(mask)
    cols = []
    for c in range(1 << len(Ac)):
        mask = 0
        for t, i in enumerate(Ac):
            if c >> t & 1:
                mask |= 1 << i
        cols.append(mask)
    return [[arr[r | c] for c in cols] for r in rows]


def gram_Q(arr: Sequence[Fraction], n: int, A_mask: int) -> List[List[Fraction]]:
    """Unnormalized reduced operator rho_A = M M^T for M = flatten(A)."""
    M = flatten_Q(arr, n, A_mask)
    g, k = len(M), len(M[0])
    return [[sum(M[i][t] * M[j][t] for t in range(k)) for j in range(g)] for i in range(g)]


def spectrum_certificate(arr: Sequence[Fraction], n: int, A_mask: int) -> Dict[str, object]:
    """Exact rank + exact flatness certificate for the cut A | A^c.

    Flatness is certified by the exact integer/rational identity ``G^2 = c G``
    on ``G = M M^T`` with ``c = tr(G) / rank(G)``; then the nonzero spectrum of
    the normalized state is ``c / ||T||^2`` with multiplicity ``rank``.
    """
    M = flatten_Q(arr, n, A_mask)
    rk = rank_Q(M)
    G = gram_Q(arr, n, A_mask)
    d = len(G)
    norm2 = sum(x * x for x in arr)
    trace = sum(G[i][i] for i in range(d))
    if rk == 0:
        return {"rank": 0, "flat": True, "eigenvalue": F(0), "norm2": norm2}
    c = F(trace, rk)
    flat = all(
        sum(G[i][t] * G[t][j] for t in range(d)) == c * G[i][j]
        for i in range(d)
        for j in range(d)
    )
    return {
        "rank": rk,
        "flat": flat,
        "eigenvalue_unnormalized": c,
        "eigenvalue": F(c, norm2) if norm2 else F(0),
        "norm2": norm2,
    }


def complete_labeled_B(arr: Sequence[Fraction], n: int) -> Dict[int, Dict[str, object]]:
    """Complete labeled bipartition spectral profile on all nontrivial cuts."""
    out = {}
    for A in range(1, (1 << n) - 1):
        cert = spectrum_certificate(arr, n, A)
        out[A] = {
            "rank": cert["rank"],
            "flat": cert["flat"],
            "nonzero_eigenvalue": str(cert["eigenvalue"]),
        }
    return out


def B_signature(arr: Sequence[Fraction], n: int) -> Tuple:
    """Hashable exact signature of the complete labeled B(T)."""
    sig = []
    for A in range(1, (1 << n) - 1):
        cert = spectrum_certificate(arr, n, A)
        sig.append(
            (A, cert["rank"], cert["flat"], str(cert["eigenvalue"]))
        )
    return tuple(sig)


# ---------------------------------------------------------------------------
# 3. Binary linear codes: all subspaces of GF(2)^n, matroid connectivity
# ---------------------------------------------------------------------------


def all_subspaces_f2(n: int) -> List[Tuple[int, Tuple[int, ...]]]:
    """All subspaces of GF(2)^n as (dimension, RREF row bitmasks).

    Counts are the Gaussian binomials: n=1:2, 2:5, 3:16, 4:67, 5:374.
    """
    out: List[Tuple[int, Tuple[int, ...]]] = []
    for k in range(n + 1):
        if k == 0:
            out.append((0, ()))
            continue
        for piv in combinations(range(n), k):
            free_cols = [c for c in range(n) if c not in piv]
            # free entries: row i may have entries in non-pivot columns > piv[i]
            slots = [(i, c) for i in range(k) for c in free_cols if c > piv[i]]
            for bits in product((0, 1), repeat=len(slots)):
                rows = [1 << piv[i] for i in range(k)]
                for (i, c), b in zip(slots, bits):
                    if b:
                        rows[i] |= 1 << c
                out.append((k, tuple(rows)))
    return out


def code_support(rows: Sequence[int], n: int) -> List[int]:
    """All codewords (bitmasks) of the code spanned by ``rows``."""
    words = [0]
    for r in rows:
        words = words + [w ^ r for w in words]
    return words


def matroid_ranks(rows: Sequence[int], n: int) -> Dict[int, int]:
    """r_M(A) = dim proj_A C = rank_GF(2) of the generator matrix on columns A."""
    k = len(rows)
    out = {}
    for A in range(1 << n):
        out[A] = rank_f2_bitrows([r & A for r in rows])
    return out


def connectivity_profile(rows: Sequence[int], n: int) -> Dict[int, int]:
    """lambda_M(A) = r_M(A) + r_M(A^c) - r_M(E) (matroid connectivity)."""
    r = matroid_ranks(rows, n)
    k = r[(1 << n) - 1]
    full = (1 << n) - 1
    return {A: r[A] + r[full ^ A] - k for A in range(1 << n)}


def code_tensor(rows: Sequence[int], n: int) -> List[Fraction]:
    """Unnormalized equal-superposition tensor T_C = sum_{x in C} |x>."""
    return tensor_array({w: 1 for w in code_support(rows, n)}, n)


def support_subcode_dims(rows: Sequence[int], n: int) -> Dict[int, int]:
    """s(A) = dim(C cap F_2^A): number of codewords supported inside A."""
    k = len(rows)
    full = (1 << n) - 1
    r = matroid_ranks(rows, n)
    return {A: k - r[full ^ A] for A in range(1 << n)}


def is_stabilizer_code_tensor(rows: Sequence[int], n: int) -> bool:
    """Every linear-code tensor is a stabilizer state: X^a (a in C), Z^w (w in C^perp)."""
    words = set(code_support(rows, n))
    # C^perp
    perp = []
    for w in range(1 << n):
        if all(bin(w & x).count("1") % 2 == 0 for x in words):
            perp.append(w)
    # group generated by X^a (a in C) and Z^w (w in C^perp) has order 2^n and is abelian
    gen_count = len(rows) + len(perp).bit_length() - 1
    return len(words) * len(perp) == (1 << n) and gen_count == n


# ---------------------------------------------------------------------------
# 4. Qubit graphs, graph states, cut-rank profiles, LC orbits
# ---------------------------------------------------------------------------


def graph_adj(n: int, edges: Iterable[Tuple[int, int]]) -> Tuple[int, ...]:
    adj = [0] * n
    for (i, j) in edges:
        adj[i] |= 1 << j
        adj[j] |= 1 << i
    return tuple(adj)


def cutrank_profile_graph(n: int, adj: Sequence[int]) -> Tuple[int, ...]:
    """Labeled cut-rank profile rho_G(A) = rank_F2 Gamma[A, A^c] for A in 1..2^n-2."""
    return tuple(
        rank_f2_bitrows([adj[i] & ~A for i in range(n) if A >> i & 1])
        for A in range(1, (1 << n) - 1)
    )


def all_graphs(n: int) -> List[Tuple[int, ...]]:
    edges = list(combinations(range(n), 2))
    out = []
    for mask in range(1 << len(edges)):
        adj = [0] * n
        for t, (a, b) in enumerate(edges):
            if mask >> t & 1:
                adj[a] |= 1 << b
                adj[b] |= 1 << a
        out.append(tuple(adj))
    return out


def lc_step(n: int, adj: Sequence[int], v: int) -> Tuple[int, ...]:
    """Local complementation at v (toggle edges inside the neighbourhood of v)."""
    a = list(adj)
    nb = adj[v]
    for i in range(n):
        if nb >> i & 1:
            for j in range(n):
                if i != j and nb >> j & 1:
                    a[i] ^= 1 << j
    return tuple(a)


def lc_orbits(n: int, graphs: Optional[Sequence[Tuple[int, ...]]] = None) -> List[List[int]]:
    """LC orbits of labeled n-vertex graphs.  Returns list of orbits (as lists of adj tuples)."""
    if graphs is None:
        graphs = all_graphs(n)
    index = {g: i for i, g in enumerate(graphs)}
    seen = [False] * len(graphs)
    orbits = []
    for g in graphs:
        if seen[index[g]]:
            continue
        stack = [g]
        seen[index[g]] = True
        orb = [g]
        while stack:
            h = stack.pop()
            for v in range(n):
                h2 = lc_step(n, h, v)
                if h2 in index and not seen[index[h2]]:
                    seen[index[h2]] = True
                    stack.append(h2)
                    orb.append(h2)
        orbits.append(orb)
    return orbits


def permute_adj(n: int, adj: Sequence[int], perm: Sequence[int]) -> Tuple[int, ...]:
    """Relabel vertices: old vertex i becomes vertex perm[i]."""
    a = [0] * n
    for i in range(n):
        for j in range(n):
            if adj[i] >> j & 1:
                a[perm[i]] |= 1 << perm[j]
    return tuple(a)


def lc_isomorphism_orbits(n: int, graphs: Optional[Sequence[Tuple[int, ...]]] = None) -> List[List[int]]:
    """Orbits of labeled n-vertex graphs under the group generated by local
    complementation *and* vertex permutations (i.e. LC classes up to graph
    isomorphism, the convention of the graph-state literature)."""
    if graphs is None:
        graphs = all_graphs(n)
    index = {g: i for i, g in enumerate(graphs)}
    seen = [False] * len(graphs)
    orbits = []
    for g in graphs:
        if seen[index[g]]:
            continue
        stack = [g]
        seen[index[g]] = True
        orb = [g]
        while stack:
            h = stack.pop()
            nxts = [lc_step(n, h, v) for v in range(n)]
            for i in range(n - 1):
                perm = list(range(n))
                perm[i], perm[i + 1] = perm[i + 1], perm[i]
                nxts.append(permute_adj(n, h, perm))
            for h2 in nxts:
                if h2 in index and not seen[index[h2]]:
                    seen[index[h2]] = True
                    stack.append(h2)
                    orb.append(h2)
        orbits.append(orb)
    return orbits


def is_connected(n: int, adj: Sequence[int]) -> bool:
    if n == 0:
        return True
    seen = 1
    frontier = 1
    while frontier:
        nxt = 0
        for i in range(n):
            if frontier >> i & 1:
                nxt |= adj[i]
        nxt &= ~seen
        seen |= nxt
        frontier = nxt
    return seen == (1 << n) - 1


def graph_state_vector(n: int, adj: Sequence[int]) -> List[Fraction]:
    """Unnormalized qubit graph state |G> = sum_x (-1)^{q(x)} |x>, q(x)=sum_{i<j} Gamma_ij x_i x_j."""
    arr = [F(0)] * (1 << n)
    for x in range(1 << n):
        q = 0
        for i in range(n):
            if x >> i & 1:
                q ^= bin(adj[i] & x & ~((1 << (i + 1)) - 1)).count("1") % 2
        arr[x] = F(-1 if q else 1)
    return arr


# ---------------------------------------------------------------------------
# 5. Qubit stabilizer formalism (symplectic GF(2))
# ---------------------------------------------------------------------------

# Pauli convention: P(a,b)|x> = (-1)^{b.x} |x ^ a>; product rule below.
def pauli_bits(spec: str) -> Tuple[int, int]:
    a = b = 0
    for i, ch in enumerate(spec):
        if ch == "X":
            a |= 1 << i
        elif ch == "Z":
            b |= 1 << i
        elif ch == "Y":
            a |= 1 << i
            b |= 1 << i
    return (a, b)


def pauli_mul(g: Tuple[int, int, int], h: Tuple[int, int, int]) -> Tuple[int, int, int]:
    """(phase, a, b) product with the convention P(a,b)|x> = (-1)^{b.x}|x ^ a>."""
    p1, a1, b1 = g
    p2, a2, b2 = h
    ph = -1 if bin(b1 & a2).count("1") % 2 else 1
    return (p1 * p2 * ph, a1 ^ a2, b1 ^ b2)


def pauli_apply(g: Tuple[int, int, int], vec: Dict[int, Fraction]) -> Dict[int, Fraction]:
    p, a, b = g
    out: Dict[int, Fraction] = {}
    for x, c in vec.items():
        s = -1 if bin(b & x).count("1") % 2 else 1
        y = x ^ a
        out[y] = out.get(y, F(0)) + p * s * c
    return {k: v for k, v in out.items() if v != 0}


def stabilizer_state_from_generators(
    gens: Sequence[Tuple[int, int, int]], n: int
) -> Dict[int, Fraction]:
    """Unnormalized state (1/|S|) * sum_{g in S} g|0...0> from commuting Pauli generators.

    Exact rational coefficients; the state is normalized only up to the norm
    ||T||^2 = (number of group elements with trivial X-part)/|S|, which every
    consumer of this module divides out explicitly.
    """
    grp = [(1, 0, 0)]
    for g in gens:
        grp = grp + [pauli_mul(x, g) for x in grp]
    acc: Dict[int, Fraction] = {}
    for g in grp:
        for x, c in pauli_apply(g, {0: F(1)}).items():
            acc[x] = acc.get(x, F(0)) + c
    size = len(grp)
    return {k: F(v, size) for k, v in acc.items() if v != 0}


def stabilizer_profile(gens: Sequence[Tuple[int, int, int]], n: int) -> Dict[int, int]:
    """lambda(A) = |A| - dim_F2{stabilizers supported inside A} for all A."""
    # build the stabilizer group (a,b) vectors
    a_vecs = [(g[1], g[2]) for g in gens]
    grp = [(0, 0)]
    for g in a_vecs:
        grp = grp + [(x[0] ^ g[0], x[1] ^ g[1]) for x in grp]
    out = {}
    for A in range(1 << n):
        rows = []
        for (a, b) in grp:
            if (a & ~A) == 0 and (b & ~A) == 0:
                rows.append(a | (b << n))
        out[A] = bin(A).count("1") - rank_f2_bitrows(rows)
    return out


# ---------------------------------------------------------------------------
# 6. Perfect / AME tensors
# ---------------------------------------------------------------------------

# [[5,1,3]] code generators (standard five-qubit code)
CODE5_GENS = ["XZZXI", "IXZZX", "XIXZZ", "ZXIXZ"]


def five_qubit_code_states() -> Tuple[List[Fraction], List[Fraction]]:
    """Exact logical states |0_L>, |1_L> of the [[5,1,3]] code (rational, norm 1)."""
    n = 5
    gens = [(1,) + pauli_bits(s) for s in CODE5_GENS]
    zall = (1, 0, (1 << n) - 1)
    xall = (1, (1 << n) - 1, 0)
    psi0 = stabilizer_state_from_generators(gens + [zall], n)
    psi1 = pauli_apply(xall, psi0)
    arr0 = tensor_array(psi0, n)
    arr1 = tensor_array(psi1, n)
    return arr0, arr1


def ame5_family(c: Fraction) -> List[Fraction]:
    """T_c = |0_L> + c |1_L> (unnormalized).  Every c in C gives an AME(5,2) state."""
    a0, a1 = five_qubit_code_states()
    return [a0[i] + F(c) * a1[i] for i in range(32)]


FIVE_CYCLE_ADJ = graph_adj(5, [(0, 1), (1, 2), (2, 3), (3, 4), (4, 0)])


def ame43_state() -> List[List[List[List[int]]]]:
    """Unnormalized 4-qutrit AME tensor sum_{i,j in Z3} |i, j, i+j, i+2j> (integer entries)."""
    T = [[[[0] * 3 for _ in range(3)] for _ in range(3)] for _ in range(3)]
    for i in range(3):
        for j in range(3):
            T[i][j][(i + j) % 3][(i + 2 * j) % 3] += 1
    return T


def flatten_mod(arr: Sequence, n: int, A_mask: int, d: int) -> List[List[int]]:
    """Flattening of a d-ary n-party tensor across A (base-d index mapping)."""
    A = [i for i in range(n) if A_mask >> i & 1]
    Ac = [i for i in range(n) if not (A_mask >> i & 1)]
    rows, cols = [], []
    for r in range(d ** len(A)):
        idx = [0] * n
        t = r
        for i in A:
            idx[i] = t % d
            t //= d
        rows.append(idx)
    for c in range(d ** len(Ac)):
        idx = [0] * n
        t = c
        for i in Ac:
            idx[i] = t % d
            t //= d
        cols.append(idx)
    M = []
    for ri in rows:
        row = []
        for ci in cols:
            idx = [ri[i] + ci[i] for i in range(n)]
            row.append(arr[idx[0]][idx[1]][idx[2]][idx[3]])
        M.append(row)
    return M


def perfect_profile_n5_d2() -> Dict[int, int]:
    """lambda(A) = |A| for |A|<=2 else n-|A|; i.e. min(|A|,|A^c|)."""
    return {A: min(bin(A).count("1"), 5 - bin(A).count("1")) for A in range(1, 31)}


# ---------------------------------------------------------------------------
# 7. Exact SLOCC / LU stabilizer Lie-algebra invariants (qubits, real tensors)
# ---------------------------------------------------------------------------


def dim_local_annihilator(arr: Sequence[Fraction], n: int, d: int = 2) -> int:
    """dim{(A_1..A_n) : sum_i (I..A_i..)T = 0} - a SLOCC invariant."""
    rows = []
    N = d ** n
    ncol = n * d * d
    for x in range(N):
        digits = []
        t = x
        for _ in range(n):
            digits.append(t % d)
            t //= d
        row = [F(0)] * ncol
        for i in range(n):
            xi = digits[i]
            for b in range(d):
                y = x - xi * (d ** i) + b * (d ** i)
                row[i * d * d + xi * d + b] += arr[y]
        rows.append(row)
    return nullity_Q(rows)


def dim_local_line_stabilizer(arr: Sequence[Fraction], n: int, d: int = 2) -> Tuple[int, Dict]:
    """dim{(A_i, lambda) : sum_i (I..A_i..)T = lambda T} and its projection dims."""
    N = d ** n
    ncol = n * d * d + 1
    rows = []
    for x in range(N):
        digits = []
        t = x
        for _ in range(n):
            digits.append(t % d)
            t //= d
        row = [F(0)] * ncol
        for i in range(n):
            xi = digits[i]
            for b in range(d):
                y = x - xi * (d ** i) + b * (d ** i)
                row[i * d * d + xi * d + b] += arr[y]
        row[-1] = -arr[x]
        rows.append(row)
    basis = nullspace_basis_Q(rows)
    proj = {}
    for k in (1, 2):
        for S in combinations(range(n), k):
            cols = []
            for i in S:
                cols += [i * d * d + j for j in range(d * d)]
            M = [[v[c] for c in cols] for v in basis]
            proj[S] = rank_Q(M)
    return len(basis), proj


def dim_lu_stabilizer_real(arr: Sequence[Fraction], n: int, d: int = 2) -> Dict[str, int]:
    """Exact LU stabilizer Lie algebra dimensions for a real qubit tensor.

    Hermitian local generators A_i = R_i + i S_i with R_i real symmetric and
    S_i real antisymmetric.  For real T, ``sum_i (I..A_i..)T = lambda T`` with
    lambda real splits into the two independent real systems

        sum_i (I..R_i..)T = 0        and        sum_i (I..S_i..)T = nu T.

    Returns the two nullities and their sum (the LU stabilizer Lie algebra
    dimension).  This is a local-unitary invariant (not an SLOCC invariant).
    """
    N = d ** n
    # ---- System R: sum_i (R_i)T = 0, R_i symmetric -------------------------
    sym_keys = []
    for i in range(n):
        for a in range(d):
            for b in range(a, d):
                sym_keys.append((i, a, b))
    sym_idx = {k: t for t, k in enumerate(sym_keys)}
    rows_R = []
    for x in range(N):
        digits = []
        t = x
        for _ in range(n):
            digits.append(t % d)
            t //= d
        row = [F(0)] * len(sym_keys)
        for i in range(n):
            xi = digits[i]
            for b in range(d):
                y = x - xi * (d ** i) + b * (d ** i)
                key = (i, min(xi, b), max(xi, b))
                row[sym_idx[key]] += arr[y]
        rows_R.append(row)
    dim_R = nullity_Q(rows_R)
    # ---- System S: sum_i (S_i)T = nu T, S_i antisymmetric ------------------
    anti_keys = []
    for i in range(n):
        for a in range(d):
            for b in range(a + 1, d):
                anti_keys.append((i, a, b))
    anti_idx = {k: t for t, k in enumerate(anti_keys)}
    rows_S = []
    for x in range(N):
        digits = []
        t = x
        for _ in range(n):
            digits.append(t % d)
            t //= d
        row = [F(0)] * (len(anti_keys) + 1)
        for i in range(n):
            xi = digits[i]
            for b in range(d):
                if xi == b:
                    continue
                y = x - xi * (d ** i) + b * (d ** i)
                key = (i, min(xi, b), max(xi, b))
                sgn = 1 if xi < b else -1
                row[anti_idx[key]] += sgn * arr[y]
        row[-1] = -arr[x]
        rows_S.append(row)
    dim_S = nullity_Q(rows_S)
    return {"dim_R_symmetric": dim_R, "dim_S_antisymmetric_with_nu": dim_S, "total": dim_R + dim_S}


# ---------------------------------------------------------------------------
# 8. Qutrit (GF(3)) weighted graph states: profiles and SL(2,3)^n orbits
# ---------------------------------------------------------------------------


def weighted_graph_adj(p: int, n: int, weights: Sequence[int], edges: Sequence[Tuple[int, int]]):
    G = [[0] * n for _ in range(n)]
    for (i, j), w in zip(edges, weights):
        G[i][j] = w % p
        G[j][i] = w % p
    return G


def cutrank_profile_mod(n: int, G: Sequence[Sequence[int]], p: int) -> Tuple[int, ...]:
    out = []
    for A in range(1, (1 << n) - 1):
        cols = [j for j in range(n) if not (A >> j & 1)]
        rows_ = [[G[i][j] for j in cols] for i in range(n) if A >> i & 1]
        out.append(rank_mod(rows_, p))
    return tuple(out)


def symplectic_lagrangian(n: int, G: Sequence[Sequence[int]], p: int) -> Tuple[Tuple[int, ...], ...]:
    rows = []
    for v in range(n):
        a = [0] * n
        a[v] = 1
        rows.append(a + [G[v][u] for u in range(n)])
    R, _ = rref_mod(rows, p)
    return tuple(tuple(r) for r in R if any(r))


_SL2_GENS = {
    2: [((1, 1), (0, 1)), ((0, 1), (1, 0))],
    3: [((1, 1), (0, 1)), ((0, 2), (1, 0))],
}


def _act_single(vec: Sequence[int], g, i: int, n: int, p: int) -> List[int]:
    a = list(vec[:n])
    b = list(vec[n:])
    na, nb = (g[0][0] * a[i] + g[0][1] * b[i]) % p, (g[1][0] * a[i] + g[1][1] * b[i]) % p
    a[i], b[i] = na, nb
    return a + b


def lc_orbit_rep_lagrangian(n: int, G: Sequence[Sequence[int]], p: int) -> Tuple:
    """Canonical representative of the SL(2,p)^n orbit of the graph-state Lagrangian."""
    start = symplectic_lagrangian(n, G, p)
    seen = {start}
    stack = [start]
    gens = _SL2_GENS[p]
    while stack:
        cur = stack.pop()
        for i in range(n):
            for g in gens:
                newrows, _ = rref_mod(
                    [_act_single(list(v), g, i, n, p) for v in cur], p
                )
                new = tuple(tuple(r) for r in newrows if any(r))
                if new not in seen:
                    seen.add(new)
                    stack.append(new)
    return min(seen)


def qutrit_profile_orbit_table(n: int, p: int = 3):
    """For all weighted graphs on n vertices over GF(p): profile -> set of LC orbit reps."""
    edges = list(combinations(range(n), 2))
    table: Dict[Tuple[int, ...], set] = {}
    graph_count = 0
    for w in product(range(p), repeat=len(edges)):
        G = weighted_graph_adj(p, n, w, edges)
        graph_count += 1
        prof = cutrank_profile_mod(n, G, p)
        rep = lc_orbit_rep_lagrangian(n, G, p) if p == 3 else None
        table.setdefault(prof, set()).add(rep)
    return graph_count, table
