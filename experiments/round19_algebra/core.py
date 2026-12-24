"""Round-19 lane ``round19_algebra``.

Owned paths: ``experiments/round19_algebra/**`` and
``tests/test_round19_algebra.py``.  No sibling-lane import, no floats, no
numpy/scipy, no randomness and no wall-clock call enters this module.

Exact linear specialization of ``ROUND19_BRIEF.md`` Sections 1-3:

* vector spaces over declared finite fields ``F2, F3, F5, F7, F11`` and ``Q``;
* linear edge messages ``m_e: V -> F^{k_e}`` with kernel subspace
  ``ker(m_e) <= V`` and rowspace ``R_e = image(m_e^*) <= V^*``;
* local kernel condition ``ker(m_out) supset ⋂ ker(m_in)`` is equivalent to
  factorization of the outgoing map through the stacked incoming map;
* sources, internal vertices, outputs and capacities are checked exactly;
* partition class counts / entropies map to subspace dimensions / ranks.
"""

from __future__ import annotations

from fractions import Fraction
from itertools import product
from typing import Any, Dict, List, Optional, Sequence, Tuple

FIELD_MOD = {"F2": 2, "F3": 3, "F5": 5, "F7": 7, "F11": 11}


# ---------------------------------------------------------------------------
# Exact field scalar arithmetic
# ---------------------------------------------------------------------------

def field_mod(field: str) -> Optional[int]:
    if field == "Q":
        return None
    return FIELD_MOD[field]


def sc(x, field: str):
    p = field_mod(field)
    if p is None:
        return Fraction(x)
    return int(x) % p


def s_zero(field: str):
    return sc(0, field)


def s_one(field: str):
    return sc(1, field)


def s_add(x, y, field: str):
    p = field_mod(field)
    if p is None:
        return Fraction(x) + Fraction(y)
    return (int(x) + int(y)) % p


def s_sub(x, y, field: str):
    p = field_mod(field)
    if p is None:
        return Fraction(x) - Fraction(y)
    return (int(x) - int(y)) % p


def s_mul(x, y, field: str):
    p = field_mod(field)
    if p is None:
        return Fraction(x) * Fraction(y)
    return (int(x) * int(y)) % p


def s_neg(x, field: str):
    p = field_mod(field)
    if p is None:
        return -Fraction(x)
    return (-int(x)) % p


def s_is_zero(x, field: str) -> bool:
    p = field_mod(field)
    if p is None:
        return Fraction(x) == 0
    return int(x) % p == 0


def s_inv(x, field: str):
    p = field_mod(field)
    if p is None:
        return Fraction(1) / Fraction(x)
    return pow(int(x) % p, p - 2, p)


# ---------------------------------------------------------------------------
# Exact matrix / subspace linear algebra
# ---------------------------------------------------------------------------

def mat(rows: Sequence[Sequence[Any]], field: str) -> List[List[Any]]:
    return [[sc(x, field) for x in row] for row in rows]


def mat_zero(r: int, c: int, field: str) -> List[List[Any]]:
    return [[s_zero(field) for _ in range(c)] for _ in range(r)]


def mat_eye(n: int, field: str) -> List[List[Any]]:
    M = mat_zero(n, n, field)
    for i in range(n):
        M[i][i] = s_one(field)
    return M


def mat_stack(*mats: Sequence[Sequence[Sequence[Any]]], field: str = "Q") -> List[List[Any]]:
    out: List[List[Any]] = []
    for M in mats:
        for row in M:
            out.append([sc(x, field) for x in row])
    return out


def mat_mul(A, B, field: str):
    if not A or not B:
        return []
    ra, ca = len(A), len(A[0])
    rb, cb = len(B), len(B[0])
    if ca != rb:
        raise ValueError("mat_mul dimension mismatch")
    C = mat_zero(ra, cb, field)
    for i in range(ra):
        for k in range(ca):
            if s_is_zero(A[i][k], field):
                continue
            for j in range(cb):
                C[i][j] = s_add(
                    C[i][j], s_mul(A[i][k], B[k][j], field), field
                )
    return C


def rref_with_transform(M, field: str):
    """Return (R, E, pivots) with E M = R and R in reduced row echelon form."""
    A = [[sc(x, field) for x in row] for row in M]
    rows = len(A)
    cols = len(A[0]) if rows else 0
    E = mat_eye(rows, field)
    piv: List[int] = []
    r = 0
    for c in range(cols):
        pr = None
        for i in range(r, rows):
            if not s_is_zero(A[i][c], field):
                pr = i
                break
        if pr is None:
            continue
        A[r], A[pr] = A[pr], A[r]
        E[r], E[pr] = E[pr], E[r]
        inv = s_inv(A[r][c], field)
        A[r] = [s_mul(inv, x, field) for x in A[r]]
        E[r] = [s_mul(inv, x, field) for x in E[r]]
        for i in range(rows):
            if i != r and not s_is_zero(A[i][c], field):
                fac = A[i][c]
                A[i] = [s_sub(A[i][j], s_mul(fac, A[r][j], field), field)
                        for j in range(cols)]
                E[i] = [s_sub(E[i][j], s_mul(fac, E[r][j], field), field)
                        for j in range(rows)]
        piv.append(c)
        r += 1
        if r == rows:
            break
    return A, E, piv


def rref(M, field: str):
    A, _, piv = rref_with_transform(M, field)
    return A, piv


def rank(M, field: str) -> int:
    return len(rref(M, field)[1])


def rowspace_basis(M, field: str):
    A, piv = rref(M, field)
    return A[:len(piv)]


def is_rowspace_contained(L, M, field: str) -> bool:
    """True iff rowspace(L) is contained in rowspace(M)."""
    S = mat_stack(M, L, field=field)
    return rank(M, field) == rank(S, field)


def factor_matrix(L, M, field: str):
    """Return A with A M = L, or None if no such linear A exists."""
    if not L:
        return []
    n = len(L[0])
    R, E, piv = rref_with_transform(M, field)
    r = len(piv)
    k = len(M)
    l = len(L)
    if not is_rowspace_contained(L, M, field):
        return None
    A = mat_zero(l, k, field)
    for t in range(l):
        row = [sc(x, field) for x in L[t]]
        coeffs = [row[piv[i]] for i in range(r)]
        for j in range(k):
            acc = s_zero(field)
            for i in range(r):
                acc = s_add(acc, s_mul(coeffs[i], E[i][j], field), field)
            A[t][j] = acc
    # exact verification
    prod = mat_mul(A, M, field)
    if len(prod) != len(L):
        return None
    for i in range(l):
        for j in range(n):
            if s_sub(prod[i][j], sc(L[i][j], field), field) != s_zero(field):
                return None
    return A


def kernel_basis(M, field: str):
    """Basis of {v in F^n : M v = 0}, as a list of length-n vectors."""
    if not M:
        return []
    n = len(M[0])
    R, piv = rref(M, field)
    free = [c for c in range(n) if c not in piv]
    basis = []
    for f in free:
        v = [s_zero(field) for _ in range(n)]
        v[f] = s_one(field)
        for i, p in enumerate(piv):
            v[p] = s_neg(R[i][f], field)
        basis.append(v)
    return basis


def kernel_dim(M, field: str) -> int:
    if not M:
        return 0
    return len(M[0]) - rank(M, field)


def subspace_sum_dim(bases_a: Sequence[Sequence[Any]], bases_b: Sequence[Sequence[Any]],
                     field: str) -> int:
    return rank(mat_stack(bases_a, bases_b, field=field), field)


def subspace_intersection_dim(bases_a, bases_b, n: int, field: str) -> int:
    """Exact dim(U cap W) via modularity of the subspace lattice."""
    du = rank(bases_a, field)
    dw = rank(bases_b, field)
    duw = rank(mat_stack(bases_a, bases_b, field=field), field)
    return du + dw - duw


def fit(x) -> Any:
    """Canonical exact JSON-friendly encoding (int / [num, den])."""
    if x is None:
        return None
    if isinstance(x, Fraction):
        if x.denominator == 1:
            return int(x.numerator)
        return [int(x.numerator), int(x.denominator)]
    if isinstance(x, bool) or isinstance(x, int) or isinstance(x, str):
        return x
    if isinstance(x, (list, tuple)):
        return [fit(y) for y in x]
    if isinstance(x, dict):
        return {str(k): fit(v) for k, v in x.items()}
    raise TypeError(f"non-exact value of type {type(x)}")


# ---------------------------------------------------------------------------
# Partitions, class counts, entropy products (no logarithms needed)
# ---------------------------------------------------------------------------

def partition_join_counts(partitions: Sequence[Sequence[Any]], n_x: int) -> Dict[int, int]:
    """For a 4-partition profile return mask -> number of joint classes."""
    k = len(partitions)
    counts: Dict[int, int] = {0: 1}
    for mask in range(1, 1 << k):
        idx = [i for i in range(k) if (mask >> i) & 1]
        seen = set()
        for x in range(n_x):
            seen.add(tuple(partitions[i][x] for i in idx))
        counts[mask] = len(seen)
    return counts


def entropy_submodularity_violations(counts: Dict[int, int]) -> int:
    """Number of (A,B) where H fails submodularity; exact product form."""
    masks = sorted(counts)
    bad = 0
    for a in masks:
        for b in masks:
            if counts[a] * counts[b] < counts[a | b] * counts[a & b]:
                bad += 1
    return bad


def raw_classcount_submodularity_violations(counts: Dict[int, int]) -> int:
    """Additive submodularity failures of raw class counts (without log)."""
    masks = sorted(counts)
    bad = 0
    for a in masks:
        for b in masks:
            if counts[a] + counts[b] < counts[a | b] + counts[a & b]:
                bad += 1
    return bad


def ingleton_entropy_product(counts: Dict[int, int]) -> Tuple[int, int]:
    """(lhs, rhs) of Ingleton in product form for variables 0,1,2,3.

    Masks: {0}=1, {1}=2, {2}=4, {3}=8; {0,1,2}=7, {0,1,3}=11,
    {2,3}=12, {0,1}=3, {0,2}=5, {0,3}=9, {1,2}=6, {1,3}=10.
    Ingleton: H0+H1+H012+H013+H23 <= H01+H02+H03+H12+H13.
    """
    lhs = (counts[1] * counts[2] * counts[7] * counts[11] * counts[12])
    rhs = (counts[3] * counts[5] * counts[9] * counts[6] * counts[10])
    return lhs, rhs


def ingleton_subspace_expression(rho: Dict[int, int]) -> Tuple[int, int]:
    """(lhs, rhs) of Ingleton on a 4-variable rank function (masks as above)."""
    lhs = rho[1] + rho[2] + rho[7] + rho[11] + rho[12]
    rhs = rho[3] + rho[5] + rho[9] + rho[6] + rho[10]
    return lhs, rhs


def subspace_profile(subspaces: Sequence[Sequence[Sequence[Any]]],
                     field: str) -> Dict[int, int]:
    """Rank profile rho(mask) = dim(sum_{i in mask} W_i) for a subspace list."""
    k = len(subspaces)
    rho: Dict[int, int] = {0: 0}
    for mask in range(1, 1 << k):
        rows: List[List[Any]] = []
        for i in range(k):
            if (mask >> i) & 1:
                rows.extend([list(r) for r in subspaces[i]])
        rho[mask] = rank(rows, field) if rows else 0
    return rho


def profile_is_submodular(rho: Dict[int, int]) -> bool:
    masks = sorted(rho)
    for a in masks:
        for b in masks:
            if rho[a] + rho[b] < rho[a | b] + rho[a & b]:
                return False
    return True


def profile_is_monotone_normalized(rho: Dict[int, int]) -> bool:
    if rho.get(0, None) != 0:
        return False
    masks = sorted(rho)
    for a in masks:
        for b in masks:
            if (a & b) == a and rho[a] > rho[b]:
                return False
    return True


# ---------------------------------------------------------------------------
# Small linear DAG network (sources / vertices / outputs / capacities)
# ---------------------------------------------------------------------------

def check_linear_network(spec: Dict[str, Any], field: str) -> Dict[str, Any]:
    """Exact check of a declared linear network.

    ``spec`` keys:
      n            ambient source dimension
      inputs       dict name -> matrix (k x n)
      edges        dict name -> matrix (k x n)
      edge_source  dict edge -> list of boundary input names (if source edge)
      edge_tail    dict edge -> vertex name (if internal edge)
      vertices     dict vertex -> {"in": [...], "out": [...]}
      outputs      dict name -> {"in": [...], "map": matrix}
      edge_rank_cap dict edge -> integer rank cap (optional)
    """
    n = spec["n"]
    inputs = spec["inputs"]
    edges = spec["edges"]
    n_ok = True
    local: Dict[str, Dict[str, Any]] = {}
    for e, M in edges.items():
        if e in spec.get("edge_source", {}):
            avail = spec["edge_source"][e]
            base = mat_stack(*[inputs[j] for j in avail], field=field)
            ok = is_rowspace_contained(M, base, field)
            A = factor_matrix(M, base, field)
            local[e] = {
                "kind": "source",
                "available": list(avail),
                "kernel_containment": bool(ok),
                "factor_exists": A is not None,
                "factor": fit(A),
                "rank": rank(M, field),
                "kernel_dim": kernel_dim(M, field),
            }
            n_ok = n_ok and ok and (A is not None)
        else:
            v = spec["edge_tail"][e]
            inc = spec["vertices"][v]["in"]
            base = mat_stack(*[edges[i] for i in inc], field=field)
            ok = is_rowspace_contained(M, base, field)
            A = factor_matrix(M, base, field)
            local[e] = {
                "kind": "vertex",
                "vertex": v,
                "incoming": list(inc),
                "kernel_containment": bool(ok),
                "factor_exists": A is not None,
                "factor": fit(A),
                "rank": rank(M, field),
                "kernel_dim": kernel_dim(M, field),
            }
            n_ok = n_ok and ok and (A is not None)
        cap = spec.get("edge_rank_cap", {}).get(e)
        if cap is not None and rank(M, field) > cap:
            n_ok = False
    outs: Dict[str, Dict[str, Any]] = {}
    for j, od in spec["outputs"].items():
        base = mat_stack(*[edges[i] for i in od["in"]], field=field)
        F = od["map"]
        ok = is_rowspace_contained(F, base, field)
        D = factor_matrix(F, base, field)
        outs[j] = {
            "incoming": list(od["in"]),
            "decodable": bool(ok),
            "decoder_exists": D is not None,
            "decoder": fit(D),
            "output_rank": rank(F, field),
            "output_kernel_dim": kernel_dim(F, field),
        }
        n_ok = n_ok and ok and (D is not None)
    return {"ok": bool(n_ok), "edges": local, "outputs": outs}


def period_subspace_dim(F_table: Sequence[Any], field: str, n: int) -> int:
    """dim {l in F^n : F(x+l)=F(x) for all x}.  Bounded by |F|^n cap."""
    p = field_mod(field)
    if p is None:
        raise ValueError("period subspace needs a finite field")
    vecs = list(product(range(p), repeat=n))

    def idx(v):
        z = 0
        for c in v:
            z = z * p + c
        return z

    good = []
    for l in vecs:
        ok = True
        for x in vecs:
            y = tuple((x[i] + l[i]) % p for i in range(n))
            if F_table[idx(x)] != F_table[idx(y)]:
                ok = False
                break
        if ok:
            good.append(list(l))
    return rank(good, field) if good else 0


# ---------------------------------------------------------------------------
# GF(2) transfer ring and multiplication matrices (CA recovery)
# ---------------------------------------------------------------------------

def poly_deg(p: int) -> int:
    return p.bit_length() - 1


def poly_mod(a: int, b: int) -> int:
    db = poly_deg(b)
    while a and poly_deg(a) >= db:
        a ^= b << (poly_deg(a) - db)
    return a


def poly_gcd(a: int, b: int) -> int:
    while b:
        a, b = b, poly_mod(a, b)
    return a


def poly_mul(a: int, b: int) -> int:
    out = 0
    while b:
        if b & 1:
            out ^= a
        b >>= 1
        a <<= 1
    return out


def poly_divmod(a: int, b: int) -> Tuple[int, int]:
    q = 0
    db = poly_deg(b)
    while a and poly_deg(a) >= db:
        sh = poly_deg(a) - db
        q ^= 1 << sh
        a ^= b << sh
    return q, a


def poly_inv_mod(a: int, mod: int) -> Optional[int]:
    """Inverse of a mod mod in GF(2)[S], or None."""
    old_r, r = a, mod
    old_s, s = 1, 0
    while r:
        q, rem = poly_divmod(old_r, r)
        old_r, r = r, rem
        old_s, s = s, old_s ^ poly_mul(q, s)
    if poly_deg(old_r) != 0:
        return None
    return old_s


def ring_mul(p: int, q: int, n: int) -> int:
    """Multiplication in GF(2)[S]/(S^n+1); S^n = 1 over GF(2)."""
    out = 0
    for i in range(n):
        if (p >> i) & 1:
            for j in range(n):
                if (q >> j) & 1:
                    out ^= 1 << ((i + j) % n)
    return out


def transfer_matrix(p: int, n: int) -> List[List[int]]:
    """(P_p x)_i = sum_{e in supp p} x_{i+e mod n} over GF(2)."""
    M = [[0] * n for _ in range(n)]
    for e in range(n):
        if (p >> e) & 1:
            for i in range(n):
                M[i][(i + e) % n] ^= 1
    return M


# ---------------------------------------------------------------------------
# Tensor flattenings and restriction (small exact tensors)
# ---------------------------------------------------------------------------

def flatten(tensor: List[Any], dims: Sequence[int], subset: Sequence[int],
            field: str = "Q") -> List[List[Any]]:
    """Flatten a tensor with multi-index order into (rows S) x (cols S^c)."""
    n = len(dims)
    left = list(subset)
    right = [i for i in range(n) if i not in left]

    def strides(ids):
        st = {}
        acc = 1
        for i in reversed(ids):
            st[i] = acc
            acc *= dims[i]
        return st

    sl = strides(left)
    sr = strides(right)
    rows = 1
    for i in left:
        rows *= dims[i]
    cols = 1
    for i in right:
        cols *= dims[i]
    M = [[s_zero(field) for _ in range(cols)] for _ in range(rows)]
    multi = list(product(*[range(d) for d in dims]))
    for idx in multi:
        flat = 0
        for i, c in enumerate(idx):
            flat = flat * dims[i] + c
        r = 0
        for i in left:
            r += idx[i] * sl[i]
        c_ = 0
        for i in right:
            c_ += idx[i] * sr[i]
        M[r][c_] = sc(tensor[flat], field)
    return M


def flatten_ranks(tensor: List[Any], dims: Sequence[int],
                  field: str = "Q") -> Dict[str, int]:
    """Complete labeled flattening-rank profile; canonical cut representative."""
    n = len(dims)
    out: Dict[str, int] = {}
    for mask in range(1, (1 << n) - 1):
        S = [i for i in range(n) if (mask >> i) & 1]
        out[",".join(map(str, S))] = rank(flatten(tensor, dims, S, field), field)
    return out


def apply_local_maps(tensor: List[Any], dims: Sequence[int],
                     maps: Sequence[Sequence[Sequence[Any]]],
                     field: str = "Q") -> Tuple[List[Any], List[int]]:
    """Apply linear map maps[i] (d_i x d_i) to tensor leg i (left action)."""
    n = len(dims)
    new_dims = [len(M) for M in maps]
    # brute over small tensors: compute output amplitudes by exact expansion
    out = [s_zero(field) for _ in range(1)]
    for d in new_dims:
        out = [s_zero(field) for _ in range(len(out) * d)]
    # build via iterating over old multi-indices and distributing
    old_multi = list(product(*[range(d) for d in dims]))
    for idx in old_multi:
        flat_old = 0
        for i, c in enumerate(idx):
            flat_old = flat_old * dims[i] + c
        amp = sc(tensor[flat_old], field)
        if s_is_zero(amp, field):
            continue
        # distribute coefficient of old basis e_{idx} through each map:
        # map[i] column idx[i] gives coefficients on new basis images
        choices = []
        for i in range(n):
            col = [sc(maps[i][r][idx[i]], field) for r in range(new_dims[i])]
            choices.append([(r, c) for r, c in enumerate(col) if not s_is_zero(c, field)])
        for combo in product(*choices):
            new_idx = [r for r, _ in combo]
            coeff = amp
            for _, c in combo:
                coeff = s_mul(coeff, c, field)
            flat_new = 0
            for i, c in enumerate(new_idx):
                flat_new = flat_new * new_dims[i] + c
            out[flat_new] = s_add(out[flat_new], coeff, field)
    return out, new_dims
