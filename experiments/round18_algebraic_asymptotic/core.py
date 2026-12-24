"""Exact-arithmetic core for the Round-18 lane ``round18_algebraic_asymptotic``.

Owned paths: ``experiments/round18_algebraic_asymptotic/`` and
``tests/test_round18_algebraic_asymptotic.py``.  No floating point, no
randomness, no wall clock, no third-party library and no sibling-lane import
enters this module.

Exact arithmetic is over ``Q`` (``int`` / ``fractions.Fraction``) and the
cyclotomic field ``Q(zeta_3) = {a + b*zeta_3 : a,b in Q}`` with
``zeta_3^2 = -1 - zeta_3``.  Bounded finite computations have declared caps
and certify finite facts only; no finite computation is promoted to an
unbounded or asymptotic theorem.
"""

from __future__ import annotations

from collections import defaultdict
from fractions import Fraction
from typing import Any, Dict, Iterable, List, Sequence, Tuple


# ---------------------------------------------------------------------------
# Fields: Q and Q(zeta_3)
# ---------------------------------------------------------------------------

F = Fraction
Z3_ZERO = (F(0), F(0))
Z3_ONE = (F(1), F(0))
Z3_ZETA = (F(0), F(1))
Z3_ZETA2 = (F(-1), F(-1))


def has_frac(x: Any) -> bool:
    return isinstance(x, Fraction)


def frac_str(x: Any) -> str:
    x = Fraction(x)
    return str(x.numerator) + ("/" + str(x.denominator) if x.denominator != 1 else "")


def frac_add(x: Any, y: Any) -> Fraction:
    return Fraction(x) + Fraction(y)


def frac_mul(x: Any, y: Any) -> Fraction:
    return Fraction(x) * Fraction(y)


def z3_add(x, y):
    return (x[0] + y[0], x[1] + y[1])


def z3_sub(x, y):
    return (x[0] - y[0], x[1] - y[1])


def z3_neg(x):
    return (-x[0], -x[1])


def z3_mul(x, y):
    a, b = x
    c, d = y
    # zeta_3^2 = -1 - zeta_3
    return (a * c - b * d, a * d + b * c - b * d)


def z3_conj(x):
    # conj(zeta_3) = zeta_3^2 = -1 - zeta_3
    a, b = x
    return (a - b, -b)


def z3_norm(x):
    a, b = x
    return a * a - a * b + b * b


def z3_inv(x):
    nrm = z3_norm(x)
    if nrm == 0:
        raise ZeroDivisionError("zero in Q(zeta_3)")
    a, b = x
    return ((a - b) / nrm, (-b) / nrm)


def z3_div(x, y):
    return z3_mul(x, z3_inv(y))


def z3_pow(k: int):
    k = k % 3
    if k == 0:
        return Z3_ONE
    if k == 1:
        return Z3_ZETA
    return Z3_ZETA2


def z3_str(x) -> str:
    a, b = x
    if b == 0:
        return frac_str(a)
    return "(" + frac_str(a) + ")+(" + frac_str(b) + ")*zeta_3"


def f_from_int(n: int, field: str):
    if field == "Q":
        return F(n)
    return (F(n), F(0))


def f_zero(field: str):
    return F(0) if field == "Q" else Z3_ZERO


def f_one(field: str):
    return F(1) if field == "Q" else Z3_ONE


def f_from_any(x, field: str):
    if field == "Q":
        return F(x)
    if isinstance(x, tuple):
        return (F(x[0]), F(x[1]))
    return (F(x), F(0))


def f_add(x, y, field: str):
    return x + y if field == "Q" else z3_add(x, y)


def f_sub(x, y, field: str):
    return x - y if field == "Q" else z3_sub(x, y)


def f_neg(x, field: str):
    return -x if field == "Q" else z3_neg(x)


def f_mul(x, y, field: str):
    return x * y if field == "Q" else z3_mul(x, y)


def f_conj(x, field: str):
    return x if field == "Q" else z3_conj(x)


def f_is_zero(x, field: str) -> bool:
    if field == "Q":
        return x == 0
    return x[0] == 0 and x[1] == 0


def f_div(x, y, field: str):
    if field == "Q":
        return x / y
    return z3_div(x, y)


def f_str(x, field: str) -> str:
    return frac_str(x) if field == "Q" else z3_str(x)


def f_to_real_frac(x, field: str) -> Fraction:
    """Diagonal/marginal traces in this lane are rational; extract the Q part."""
    if field == "Q":
        return Fraction(x)
    if x[1] != 0:
        raise ValueError("expected rational element of Q(zeta_3), got " + z3_str(x))
    return Fraction(x[0])


# ---------------------------------------------------------------------------
# Exact linear algebra over Q and Q(zeta_3)
# ---------------------------------------------------------------------------

def matrix_rank_field(rows: Sequence[Sequence[Any]], field: str) -> int:
    if not rows:
        return 0
    M = [[f_from_any(x, field) for x in row] for row in rows]
    m = len(M)
    n = len(M[0]) if m else 0
    r = 0
    for c in range(n):
        piv = None
        for i in range(r, m):
            if not f_is_zero(M[i][c], field):
                piv = i
                break
        if piv is None:
            continue
        M[r], M[piv] = M[piv], M[r]
        pv = M[r][c]
        M[r] = [f_div(x, pv, field) for x in M[r]]
        for i in range(m):
            if i != r and not f_is_zero(M[i][c], field):
                fac = M[i][c]
                M[i] = [f_sub(M[i][j], f_mul(fac, M[r][j], field), field) for j in range(n)]
        r += 1
        if r == m:
            break
    return r


def matrix_mul_field(A, B, field: str):
    n = len(A)
    p = len(B)
    m = len(B[0]) if p else 0
    out = [[f_zero(field) for _ in range(m)] for _ in range(n)]
    for i in range(n):
        for k in range(p):
            aik = A[i][k]
            if f_is_zero(aik, field):
                continue
            for j in range(m):
                out[i][j] = f_add(out[i][j], f_mul(aik, B[k][j], field), field)
    return out


def matrix_dag(A, field: str):
    n = len(A)
    m = len(A[0]) if n else 0
    return [[f_conj(A[j][i], field) for j in range(n)] for i in range(m)]


def matrix_is_equal(A, B, field: str) -> bool:
    if len(A) != len(B):
        return False
    for ra, rb in zip(A, B):
        if len(ra) != len(rb):
            return False
        for x, y in zip(ra, rb):
            if not f_is_zero(f_sub(x, y, field), field):
                return False
    return True


# ---------------------------------------------------------------------------
# Tensors: (dims, support, field)
# ---------------------------------------------------------------------------

def tensor_add_entry(supp: Dict[Tuple[int, ...], Any], key: Tuple[int, ...], val: Any, field: str):
    old = supp.get(key, f_zero(field))
    new = f_add(old, f_from_any(val, field), field)
    if f_is_zero(new, field):
        supp.pop(key, None)
    else:
        supp[key] = new


def canonical_cuts(n: int) -> List[Tuple[int, ...]]:
    out = []
    for mask in range(1, (1 << n) - 1):
        if mask & 1:
            out.append(tuple(i for i in range(n) if (mask >> i) & 1))
    return out


def all_proper_cuts(n: int) -> List[Tuple[int, ...]]:
    out = []
    for mask in range(1, (1 << n) - 1):
        out.append(tuple(i for i in range(n) if (mask >> i) & 1))
    return out


def flatten_report(dims, supp, cut, field: str):
    """Exact flattening Gram report on the smaller side of a bipartition."""
    n = len(dims)
    cut = set(cut)
    left = [i for i in range(n) if i in cut]
    right = [i for i in range(n) if i not in cut]
    lk: Dict[Tuple[int, ...], int] = {}
    rk: Dict[Tuple[int, ...], int] = {}
    rows = []
    for key in sorted(supp.keys()):
        val = supp[key]
        L = tuple(key[i] for i in left)
        R = tuple(key[i] for i in right)
        if L not in lk:
            lk[L] = len(lk)
        if R not in rk:
            rk[R] = len(rk)
        rows.append((lk[L], rk[R], val))
    # Build the smaller matrix side and its Gram.
    if len(lk) <= len(rk):
        nr, nc = len(lk), len(rk)
        M = [[f_zero(field) for _ in range(nc)] for _ in range(nr)]
        for i, j, val in rows:
            M[i][j] = f_add(M[i][j], val, field)
        G = matrix_mul_field(M, matrix_dag(M, field), field)
        nkeys = nr
        side = "L"
    else:
        nr, nc = len(rk), len(lk)
        M = [[f_zero(field) for _ in range(nc)] for _ in range(nr)]
        for i, j, val in rows:
            M[j][i] = f_add(M[j][i], val, field)
        G = matrix_mul_field(M, matrix_dag(M, field), field)
        nkeys = nr
        side = "R"
    rank = matrix_rank_field(G, field)
    tr = f_zero(field)
    for i in range(nkeys):
        tr = f_add(tr, G[i][i], field)
    tr_q = f_to_real_frac(tr, field)
    flat = True
    if rank > 0:
        lam = f_from_any(tr_q / rank, field)
        G2 = matrix_mul_field(G, G, field)
        scaled = [[f_mul(lam, G[i][j], field) for j in range(nkeys)] for i in range(nkeys)]
        flat = matrix_is_equal(G2, scaled, field)
    else:
        flat = False
    diag_only = True
    diag = []
    for i in range(nkeys):
        if not f_is_zero(G[i][i], field):
            diag.append(f_to_real_frac(G[i][i], field))
        for j in range(nkeys):
            if i != j and not f_is_zero(G[i][j], field):
                diag_only = False
    diag.sort(reverse=True)
    out = {
        "side": side,
        "side_key_count": nkeys,
        "rank": rank,
        "flat": flat,
        "trace": frac_str(tr_q),
        "normalized_eigenvalue_if_flat": frac_str(F(1, rank)) if (flat and rank > 0) else None,
        "diagonal_gram": diag_only,
        "diagonal_nonzero_entries": [frac_str(x) for x in diag] if diag_only else None,
    }
    return out


def complete_profile(dims, supp, field: str):
    out = {}
    for cut in canonical_cuts(len(dims)):
        mask = sum(1 << i for i in cut)
        out[str(mask)] = flatten_report(dims, supp, cut, field)
    return out


def balanced_concise_connected_report(dims, supp, field: str):
    """Check concise, balanced and connected from exact flattening ranks/spectra."""
    n = len(dims)
    singleton_concise = []
    singleton_balanced = []
    all_cuts = []
    for i in range(n):
        cut = (i,)
        rep = flatten_report(dims, supp, cut, field)
        # complement cut has the same nonzero spectrum; use canonical containing 0
        comp = tuple(j for j in range(n) if j != i)
        rep2 = flatten_report(dims, supp, comp, field)
        singleton_concise.append(rep["rank"] == dims[i] and rep2["rank"] == dims[i])
        balanced_here = (
            rep["flat"]
            and rep["rank"] == dims[i]
            and rep["normalized_eigenvalue_if_flat"] == frac_str(Fraction(1, dims[i]))
            and rep2["flat"]
            and rep2["rank"] == dims[i]
            and rep2["normalized_eigenvalue_if_flat"] == frac_str(Fraction(1, dims[i]))
        )
        singleton_balanced.append(balanced_here)
    connected = True
    for cut in all_proper_cuts(n):
        rep = flatten_report(dims, supp, cut, field)
        all_cuts.append({"cut": list(cut), "rank": rep["rank"], "flat": rep["flat"]})
        if rep["rank"] <= 1:
            connected = False
    return {
        "concise": all(singleton_concise),
        "balanced": all(singleton_balanced),
        "connected": connected,
        "singleton_concise_flags": singleton_concise,
        "singleton_balanced_flags": singleton_balanced,
        "all_cut_ranks": all_cuts,
    }


# ---------------------------------------------------------------------------
# Groups, cocycles, and group-basis tensors
# ---------------------------------------------------------------------------

def bit(x: int, i: int) -> int:
    return (x >> i) & 1


def add_f2(a: int, b: int) -> int:
    return a ^ b


def f2_alpha(r: int, k: int, a: int, b: int) -> int:
    """Normalised +-1 cocycle alpha(a,b)=(-1)^{sum_{j<k} a_{2j} b_{2j+1}}."""
    q = 0
    for j in range(k):
        q ^= bit(a, 2 * j) & bit(b, 2 * j + 1)
    return -1 if q else 1


def activation_f2(r: int, k: int) -> str:
    if k == 0:
        return "trivial"
    return "q_k%d" % k


def d4_elems():
    return [(i, j) for i in range(4) for j in range(2)]


def d4_index():
    return {(i, j): 2 * i + j for i in range(4) for j in range(2)}


def mul_d4(a, b):
    i, j = a
    k, l = b
    # s r = r^{-1} s; elements r^i s^j
    ii = (i + (k if j == 0 else (-k))) % 4
    return (ii, j ^ l)


def group_table_f2(r: int):
    d = 1 << r
    elems = list(range(d))
    idx = {a: a for a in elems}
    return elems, idx, add_f2, d


def group_table_d4():
    elems = d4_elems()
    idx = d4_index()
    d = 8

    def mul_idx(a, b):
        return idx[mul_d4(elems[a], elems[b])]

    table = [[mul_idx(a, b) for b in range(d)] for a in range(d)]
    return elems, idx, table, d


def group_table_z3sq():
    elems = [(a0, a1) for a0 in range(3) for a1 in range(3)]
    idx = {e: 3 * e[0] + e[1] for e in elems}
    d = 9

    def mul_idx(a, b):
        e1 = elems[a]
        e2 = elems[b]
        e = ((e1[0] + e2[0]) % 3, (e1[1] + e2[1]) % 3)
        return idx[e]

    table = [[mul_idx(a, b) for b in range(d)] for a in range(d)]
    return elems, idx, table, d


def z3sq_alpha(nondeg: bool, a: int, b: int):
    if not nondeg:
        return Z3_ONE
    ea = (a // 3, a % 3)  # (a0,a1)
    eb = (b // 3, b % 3)
    q = (ea[1] * eb[0]) % 3  # a1 b0
    return z3_pow(q)


def tensor_A_f2(r: int, k: int):
    d = 1 << r
    supp: Dict[Tuple[int, ...], Any] = {}
    for a in range(d):
        for b in range(d):
            c = a ^ b
            supp[(a, b, c)] = F(f2_alpha(r, k, a, b))
    return (d, d, d), supp, "Q"


def tensor_A_d4():
    elems, idx, table, d = group_table_d4()
    supp: Dict[Tuple[int, ...], Any] = {}
    for a in range(d):
        for b in range(d):
            c = table[a][b]
            supp[(a, b, c)] = F(1)
    return (d, d, d), supp, "Q"


def tensor_A_z3sq(nondeg: bool):
    elems, idx, table, d = group_table_z3sq()
    supp: Dict[Tuple[int, ...], Any] = {}
    for a in range(d):
        for b in range(d):
            c = table[a][b]
            supp[(a, b, c)] = z3sq_alpha(nondeg, a, b)
    return (d, d, d), supp, "QZ3"


def tensor_T_f2(r: int, k: int):
    d = 1 << r
    supp: Dict[Tuple[int, ...], Any] = {}
    for a in range(d):
        for b in range(d):
            c = a ^ b
            # (c)^{-1} = c in F_2^r; duplicated-output tensor of algebraic sep
            supp[(a, b, c, c)] = F(f2_alpha(r, k, a, b))
    return (d, d, d, d), supp, "Q"


def tensor_A_f2_power_check(r: int, k: int, n: int = 2):
    """Compare A^{tensor n} for F_2^r with the direct group G^n construction."""
    d = 1 << r
    base = tensor_A_f2(r, k)[1]
    # tensor power entries on concatenated coordinates
    power: Dict[Tuple[int, ...], Any] = {}
    # iterate support tuples via product; support size d^2 each
    base_items = list(base.items())
    # build recursively
    cur = {(): F(1)}
    for _ in range(n):
        nxt = {}
        for k1, v1 in cur.items():
            for k2, v2 in base_items:
                key = k1 + k2
                nxt[key] = nxt.get(key, F(0)) + v1 * v2
        cur = nxt
    power = cur
    # Group G^n elements encoded as tuples of digits; build multiplication and alpha product
    expected: Dict[Tuple[int, ...], Any] = {}
    total = d ** n
    # enumerate element tuples and pair tuples
    import itertools
    for avec in itertools.product(range(d), repeat=n):
        for bvec in itertools.product(range(d), repeat=n):
            cvec = tuple(avec[t] ^ bvec[t] for t in range(n))
            coeff = F(1)
            for t in range(n):
                coeff *= F(f2_alpha(r, k, avec[t], bvec[t]))
            key = tuple(x for pair in zip(avec, bvec, cvec) for x in pair)
            expected[key] = coeff
    return {
        "n": n,
        "support_power": len(power),
        "support_expected": len(expected),
        "equal": power == expected,
        "all_unit_modulus": all(abs(v) == 1 for v in power.values()),
    }


def tensor_T_f2_power_check(r: int, k: int, n: int = 2):
    d = 1 << r
    base = tensor_T_f2(r, k)[1]
    base_items = list(base.items())
    cur = {(): F(1)}
    for _ in range(n):
        nxt = {}
        for k1, v1 in cur.items():
            for k2, v2 in base_items:
                key = k1 + k2
                nxt[key] = nxt.get(key, F(0)) + v1 * v2
        cur = nxt
    import itertools
    expected: Dict[Tuple[int, ...], Any] = {}
    for avec in itertools.product(range(d), repeat=n):
        for bvec in itertools.product(range(d), repeat=n):
            cvec = tuple(avec[t] ^ bvec[t] for t in range(n))
            coeff = F(1)
            for t in range(n):
                coeff *= F(f2_alpha(r, k, avec[t], bvec[t]))
            key = tuple(x for pair in zip(avec, bvec, cvec, cvec) for x in pair)
            expected[key] = coeff
    return {
        "n": n,
        "support_power": len(cur),
        "support_expected": len(expected),
        "equal": cur == expected,
        "all_unit_modulus": all(abs(v) == 1 for v in cur.values()),
    }


# ---------------------------------------------------------------------------
# Twisted group algebra structure constants, centre and representation checks
# ---------------------------------------------------------------------------

def structure_from_group(mul_table, alpha_fn, d: int, field: str):
    supp: Dict[Tuple[int, int, int], Any] = {}
    for a in range(d):
        for b in range(d):
            c = mul_table[a][b]
            supp[(a, b, c)] = f_from_any(alpha_fn(a, b), field)
    return supp


def structure_f2(r: int, k: int, field: str = "Q"):
    d = 1 << r
    return structure_from_group([[a ^ b for b in range(d)] for a in range(d)],
                                lambda a, b: f2_alpha(r, k, a, b), d, field)


def structure_d4(field: str = "Q"):
    elems, idx, table, d = group_table_d4()
    return structure_from_group(table, lambda a, b: 1, d, field)


def structure_z3sq(nondeg: bool, field: str = "QZ3"):
    elems, idx, table, d = group_table_z3sq()
    return structure_from_group(table, lambda a, b: z3sq_alpha(nondeg, a, b), d, field)


def associativity_violations(struct: Dict[Tuple[int, int, int], Any], d: int, field: str):
    """Count triples (a,b,c) where (e_a e_b) e_c != e_a (e_b e_c)."""
    by_pair: Dict[Tuple[int, int], List[Tuple[int, Any]]] = defaultdict(list)
    for (a, b, c), v in struct.items():
        if not f_is_zero(v, field):
            by_pair[(a, b)].append((c, v))
    viol = 0
    for a in range(d):
        for b in range(d):
            for c in range(d):
                lhs: Dict[int, Any] = defaultdict(lambda: f_zero(field))
                for x, v1 in by_pair.get((a, b), []):
                    for y, v2 in by_pair.get((x, c), []):
                        lhs[y] = f_add(lhs[y], f_mul(v1, v2, field), field)
                rhs: Dict[int, Any] = defaultdict(lambda: f_zero(field))
                for y, v2 in by_pair.get((b, c), []):
                    for x, v1 in by_pair.get((a, y), []):
                        rhs[x] = f_add(rhs[x], f_mul(v1, v2, field), field)
                keys = set(lhs) | set(rhs)
                ok = True
                for k in keys:
                    if f_sub(lhs.get(k, f_zero(field)), rhs.get(k, f_zero(field)), field) != f_zero(field):
                        # generic field zero check
                        diff = f_sub(lhs.get(k, f_zero(field)), rhs.get(k, f_zero(field)), field)
                        if field == "Q" or not (diff[0] == 0 and diff[1] == 0):
                            ok = False
                            break
                if not ok:
                    viol += 1
    return viol


def center_dimension(struct: Dict[Tuple[int, int, int], Any], d: int, field: str):
    """Dimension of {z=sum c_a e_a : z e_b = e_b z for all b}."""
    rows = []
    for b in range(d):
        for k in range(d):
            row = []
            for a in range(d):
                coeff = f_sub(struct.get((a, b, k), f_zero(field)),
                              struct.get((b, a, k), f_zero(field)), field)
                row.append(coeff)
            rows.append(row)
    rank = matrix_rank_field(rows, field)
    return {"center_dim": d - rank, "equation_system_rows": len(rows), "equation_system_rank": rank}


def verify_rep(d: int, reps: List[Any], struct: Dict[Tuple[int, int, int], Any], field: str):
    """Verify reps[a] reps[b] = sum_k struct[a,b,k] reps[k] and report span rank."""
    mat_size = len(reps[0])
    violations = 0
    entries_checked = 0
    for a in range(d):
        for b in range(d):
            prod = matrix_mul_field(reps[a], reps[b], field)
            expected = [[f_zero(field) for _ in range(mat_size)] for _ in range(mat_size)]
            for (aa, bb, k), c in struct.items():
                if aa == a and bb == b and not f_is_zero(c, field):
                    for i in range(mat_size):
                        for j in range(mat_size):
                            expected[i][j] = f_add(expected[i][j], f_mul(c, reps[k][i][j], field), field)
            for i in range(mat_size):
                for j in range(mat_size):
                    entries_checked += 1
                    diff = f_sub(prod[i][j], expected[i][j], field)
                    if field == "Q":
                        bad = diff != 0
                    else:
                        bad = not (diff[0] == 0 and diff[1] == 0)
                    if bad:
                        violations += 1
    # span rank of flattened generator matrices
    flat_rows = []
    for M in reps:
        flat_rows.append([M[i][j] for i in range(mat_size) for j in range(mat_size)])
    span_rank = matrix_rank_field(flat_rows, field)
    return {
        "matrix_size": mat_size,
        "entries_checked": entries_checked,
        "violations": violations,
        "basis_matrix_rank": span_rank,
    }


def char_rep_f2_trivial(r: int):
    """Direct sum of all d Walsh characters as d x d diagonal matrices."""
    d = 1 << r
    reps = []
    for a in range(d):
        M = [[F(0) for _ in range(d)] for _ in range(d)]
        for x in range(d):
            M[x][x] = F(-1 if (bin(a & x).count("1") & 1) else 1)
        reps.append(M)
    return reps


def pauli_2x2(a0: int, a1: int):
    # P(a) = Z^{a1} X^{a0}; ZX = -XZ gives P(a)P(b) = (-1)^{a0 b1} P(a+b)
    X = [[F(0), F(1)], [F(1), F(0)]]
    Z = [[F(1), F(0)], [F(0), F(-1)]]

    def mm(A, B):
        return [[A[i][0] * B[0][j] + A[i][1] * B[1][j] for j in range(2)] for i in range(2)]

    def mpow(M, e):
        R = [[F(1), F(0)], [F(0), F(1)]]
        for _ in range(e):
            R = mm(R, M)
        return R

    Zp = mpow(Z, a1)
    Xp = mpow(X, a0)
    return mm(Zp, Xp)


def rep_f2_k1(r: int):
    """Block representation for q=a_0 b_1; central bits 2..r-1 give 2^{r-2} blocks."""
    d = 1 << r
    nblocks = 1 << (r - 2)
    size = 2 * nblocks
    reps = []
    for a in range(d):
        a0 = bit(a, 0)
        a1 = bit(a, 1)
        cent = a >> 2
        P = pauli_2x2(a0, a1)
        M = [[F(0) for _ in range(size)] for _ in range(size)]
        for c in range(nblocks):
            sign = -1 if (bin(c & cent).count("1") & 1) else 1
            for i in range(2):
                for j in range(2):
                    M[2 * c + i][2 * c + j] = sign * P[i][j]
        reps.append(M)
    return reps


def rep_f2_k2_trivial_gen(r: int):
    """For r=4,k=2: tensor product of two Pauli blocks (M_2 tensor M_2)."""
    d = 1 << r
    assert r == 4
    reps = []
    for a in range(d):
        a0, a1 = bit(a, 0), bit(a, 1)
        a2, a3 = bit(a, 2), bit(a, 3)
        P = pauli_2x2(a0, a1)
        Q = pauli_2x2(a2, a3)
        M = [[P[i][j] * Q[k][l] for k in range(2) for j in range(2)]
             for i in range(2) for l in range(2)]
        # The loop above is awkward; construct explicitly as Kronecker product.
        M = [[F(0) for _ in range(4)] for _ in range(4)]
        for i in range(2):
            for j in range(2):
                for k in range(2):
                    for l in range(2):
                        M[2 * i + k][2 * j + l] = P[i][j] * Q[k][l]
        reps.append(M)
    return reps


def d4_reps():
    """Four 1-dim characters and the 2-dim standard irrep of D_4."""
    elems = d4_elems()

    def chi(eps, delta, e):
        i, j = e
        val = 1
        if eps == -1 and (i % 2):
            val *= -1
        if delta == -1 and j:
            val *= -1
        return val

    R = [[F(0), F(-1)], [F(1), F(0)]]
    S = [[F(0), F(1)], [F(1), F(0)]]

    def mm(A, B):
        return [[A[i][0] * B[0][j] + A[i][1] * B[1][j] for j in range(2)] for i in range(2)]

    def mpow(M, e):
        Rm = [[F(1), F(0)], [F(0), F(1)]]
        for _ in range(e):
            Rm = mm(Rm, M)
        return Rm

    reps = []
    chars = [(1, 1), (1, -1), (-1, 1), (-1, -1)]
    for e in elems:
        i, j = e
        vals = [F(chi(eps, delta, e)) for eps, delta in chars]
        Ri = mpow(R, i)
        Sj = mpow(S, j)
        Std = mm(Ri, Sj)
        M = [[F(0) for _ in range(6)] for _ in range(6)]
        for t in range(4):
            M[t][t] = vals[t]
        for r0 in range(2):
            for c0 in range(2):
                M[4 + r0][4 + c0] = Std[r0][c0]
        reps.append(M)
    return reps


def rep_z3sq_trivial():
    """Direct sum of the nine dual characters as 9 x 9 diagonal matrices."""
    elems = [(a0, a1) for a0 in range(3) for a1 in range(3)]
    reps = []
    # characters chi_(p,q)(a0,a1) = zeta_3^{p a0 + q a1}
    for e in elems:
        a0, a1 = e
        M = [[Z3_ZERO for _ in range(9)] for _ in range(9)]
        t = 0
        for p in range(3):
            for q in range(3):
                M[t][t] = z3_pow(p * a0 + q * a1)
                t += 1
        reps.append(M)
    return reps


def rep_z3sq_nondeg():
    elems = [(a0, a1) for a0 in range(3) for a1 in range(3)]
    X = [[Z3_ZERO for _ in range(3)] for _ in range(3)]
    for j in range(3):
        X[(j + 1) % 3][j] = Z3_ONE
    Z = [[Z3_ZERO for _ in range(3)] for _ in range(3)]
    for j in range(3):
        Z[j][j] = z3_pow(j)

    def mm(A, B):
        return [[sum_field([z3_mul(A[i][k], B[k][j]) for k in range(3)]) for j in range(3)]
                for i in range(3)]

    def mpow(M, e):
        R = [[Z3_ONE if i == j else Z3_ZERO for j in range(3)] for i in range(3)]
        for _ in range(e):
            R = mm(R, M)
        return R

    reps = []
    for a0, a1 in elems:
        # P(a) = X^{a0} Z^{a1} with Z X = zeta_3 X Z gives cocycle zeta_3^{a1 b0}
        Xa = mpow(X, a0)
        Za = mpow(Z, a1)
        reps.append(mm(Xa, Za))
    return reps


def sum_field(vals):
    out = vals[0]
    for v in vals[1:]:
        out = z3_add(out, v)
    return out


def verify_all_representations():
    records = []
    for name, r, k, struct, reps, field, kind, blocks in [
        ("alg_F2_2_trivial", 2, 0, structure_f2(2, 0), char_rep_f2_trivial(2), "Q", "C^4", [1, 1, 1, 1]),
        ("alg_F2_2_pauli", 2, 1, structure_f2(2, 1), None, "Q", "M_2(C)", [2]),
        ("alg_F2_3_trivial", 3, 0, structure_f2(3, 0), char_rep_f2_trivial(3), "Q", "C^8", [1] * 8),
        ("alg_F2_3_k1", 3, 1, structure_f2(3, 1), rep_f2_k1(3), "Q", "M_2(C)^{oplus 2}", [2, 2]),
        ("alg_D4_trivial", None, None, structure_d4(), d4_reps(), "Q", "C^4+M_2", [1, 1, 1, 1, 2]),
        ("alg_F2_4_trivial", 4, 0, structure_f2(4, 0), char_rep_f2_trivial(4), "Q", "C^{16}", [1] * 16),
        ("alg_F2_4_k1", 4, 1, structure_f2(4, 1), rep_f2_k1(4), "Q", "M_2(C)^{oplus 4}", [2, 2, 2, 2]),
        ("alg_F2_4_k2", 4, 2, structure_f2(4, 2), rep_f2_k2_trivial_gen(4), "Q", "M_4(C)", [4]),
        ("alg_Z3_2_trivial", None, None, structure_z3sq(False), rep_z3sq_trivial(), "QZ3", "C^9", [1] * 9),
        ("alg_Z3_2_nondeg", None, None, structure_z3sq(True), rep_z3sq_nondeg(), "QZ3", "M_3(C)", [3]),
    ]:
        d = sum(b * b for b in blocks)
        if reps is None:
            # F_2^2 Pauli: 2x2 matrices P(a)
            reps = [pauli_2x2(bit(a, 0), bit(a, 1)) for a in range(4)]
        assoc = associativity_violations(struct, d, field)
        centre = center_dimension(struct, d, field)
        rep = verify_rep(d, reps, struct, field)
        rec = {
            "key": name,
            "field": field,
            "dim": d,
            "blocks": blocks,
            "wedderburn_kind": kind,
            "centre_dim": centre["center_dim"],
            "centre_expected": len(blocks),
            "centre_matches": centre["center_dim"] == len(blocks),
            "associativity_violations": assoc,
            "associativity_rows_checked": d ** 3,
            "rep_matrix_size": rep["matrix_size"],
            "rep_entries_checked": rep["entries_checked"],
            "rep_violations": rep["violations"],
            "rep_basis_matrix_rank": rep["basis_matrix_rank"],
            "rep_basis_rank_expected": sum(b * b for b in blocks),
            "rep_basis_rank_matches": rep["basis_matrix_rank"] == sum(b * b for b in blocks),
            "alder_strassen_lower": 2 * d - len(blocks),
        }
        records.append(rec)
    return records


# ---------------------------------------------------------------------------
# Exact rank decompositions and Alder-Strassen data
# ---------------------------------------------------------------------------

def M2_tensor_basis():
    """Matrix multiplication tensor of M_2 in basis e_{ij} (4x4x4, support 8)."""
    elems = [(i, j) for i in range(2) for j in range(2)]
    idx = {e: 2 * e[0] + e[1] for e in elems}
    supp: Dict[Tuple[int, int, int], Fraction] = {}
    for i in range(2):
        for j in range(2):
            for k in range(2):
                a = idx[(i, j)]
                b = idx[(j, k)]
                c = idx[(k, i)]
                supp[(a, b, c)] = F(1)
    return (4, 4, 4), supp


def strassen_7_term_check():
    """Verify Strassen's 7-term rank decomposition of M_2 exactly."""
    elems = [(i, j) for i in range(2) for j in range(2)]
    idx = {e: 2 * e[0] + e[1] for e in elems}
    # vectors in A-space (i,j), B-space (j,k), C-space (k,i)
    def vec(pairs):
        v = [F(0)] * 4
        for pair, c in pairs:
            v[idx[pair]] += F(c)
        return v

    terms = [
        # (u for A, v for B, w for C)
        (vec([((0, 0), 1), ((1, 1), 1)]), vec([((0, 0), 1), ((1, 1), 1)]), vec([((0, 0), 1), ((1, 1), 1)])),  # M1
        (vec([((1, 0), 1), ((1, 1), 1)]), vec([((0, 0), 1)]), vec([((0, 1), 1), ((1, 1), -1)])),                 # M2
        (vec([((0, 0), 1)]), vec([((0, 1), 1), ((1, 1), -1)]), vec([((1, 0), 1), ((1, 1), 1)])),                 # M3
        (vec([((1, 1), 1)]), vec([((1, 0), 1), ((0, 0), -1)]), vec([((0, 0), 1), ((0, 1), 1)])),                 # M4
        (vec([((0, 0), 1), ((0, 1), 1)]), vec([((1, 1), 1)]), vec([((0, 0), -1), ((1, 0), 1)])),                 # M5
        (vec([((1, 0), 1), ((0, 0), -1)]), vec([((0, 0), 1), ((0, 1), 1)]), vec([((1, 1), 1)])),                 # M6
        (vec([((0, 1), 1), ((1, 1), -1)]), vec([((1, 0), 1), ((1, 1), 1)]), vec([((0, 0), 1)])),                 # M7
    ]
    recon: Dict[Tuple[int, int, int], Fraction] = {}
    for u, v, w in terms:
        for a in range(4):
            if u[a] == 0:
                continue
            for b in range(4):
                if v[b] == 0:
                    continue
                for c in range(4):
                    if w[c] == 0:
                        continue
                    key = (a, b, c)
                    recon[key] = recon.get(key, F(0)) + u[a] * v[b] * w[c]
    recon = {k: v for k, v in recon.items() if v != 0}
    dims, target = M2_tensor_basis()
    return {
        "term_count": len(terms),
        "terms": len(terms),
        "reconstruction_equal": recon == target,
        "reconstructed_support": len(recon),
        "target_support": len(target),
    }


def alder_strassen_window(dim_A: int, blocks: List[int]):
    d = dim_A
    t = len(blocks)
    lower = 2 * d - t
    exact = False
    upper = None
    if all(b == 1 for b in blocks):
        upper = d
        exact = True
    elif all(b in (1, 2) for b in blocks):
        # exact for direct sums of C and M_2 blocks: lower = a + 7b equals upper
        bcount = sum(1 for b in blocks if b == 2)
        acount = sum(1 for b in blocks if b == 1)
        upper = acount + 7 * bcount
        exact = upper == lower
    elif blocks == [3]:
        upper = 27  # naive 3^3
    elif blocks == [4]:
        upper = 49  # M_4 ~= M_2 tensor M_2, 7^2
    return {
        "dim": d,
        "block_count_t": t,
        "blocks": blocks,
        "alder_strassen_lower": lower,
        "upper": upper,
        "exact": exact,
    }


def omega_form(blocks: List[int]):
    """Exact symbolic expression sum_i d_i^omega and evaluations for the two regimes."""
    if all(b == 1 for b in blocks):
        simplified = str(len(blocks))
    elif all(b == 2 for b in blocks):
        k = len(blocks)
        simplified = "2^omega" if k == 1 else ("%d*2^omega" % k)
    elif sorted(blocks) == [1, 1, 1, 1, 2]:
        simplified = "4+2^omega"
    elif blocks == [3]:
        simplified = "3^omega"
    elif blocks == [4]:
        simplified = "4^omega"
    else:
        simplified = "+".join("%d^omega" % b for b in blocks)
    return {
        "blocks": blocks,
        "expression": simplified,
        "value_at_omega_eq_2": sum(b * b for b in blocks),
        "value_if_omega_gt_2_form": [{"base": b, "exponent": "omega"} for b in blocks],
        "strictly_greater_than_dim_if_omega_gt_2": any(b >= 2 for b in blocks),
    }


def sign_linear_for_t_gt4(c0: Fraction, c1: Fraction):
    """Sign of c0 + c1*t for all t>4: -1, 0, +1, or None if indeterminate."""
    c0 = Fraction(c0)
    c1 = Fraction(c1)
    if c1 == 0:
        return 0 if c0 == 0 else (1 if c0 > 0 else -1)
    val4 = c0 + 4 * c1
    if val4 > 0 and c1 >= 0:
        return 1
    if val4 == 0 and c1 > 0:
        return 1
    if val4 < 0 and c1 <= 0:
        return -1
    if val4 == 0 and c1 < 0:
        return -1
    # crosses the axis on (4, infinity)
    return None


def omega_blocks_to_linear_t(blocks: List[int]):
    """For blocks in {1,2}, return (c0,c1) with sum = c0 + c1*t, t=2^omega."""
    if not all(b in (1, 2) for b in blocks):
        raise ValueError("not a C/M_2 block list")
    c0 = sum(1 for b in blocks if b == 1)
    c1 = sum(1 for b in blocks if b == 2)
    return Fraction(c0), Fraction(c1)


def compare_omega_forms(blocks1: List[int], blocks2: List[int]):
    """Compare sum d^omega forms at omega=2 and under omega>2."""
    v1 = sum(b * b for b in blocks1)
    v2 = sum(b * b for b in blocks2)
    at2 = 0 if v1 == v2 else (1 if v1 > v2 else -1)
    gt2 = None
    if all(b in (1, 2) for b in blocks1) and all(b in (1, 2) for b in blocks2):
        c1_0, c1_1 = omega_blocks_to_linear_t(blocks1)
        c2_0, c2_1 = omega_blocks_to_linear_t(blocks2)
        gt2 = sign_linear_for_t_gt4(c1_0 - c2_0, c1_1 - c2_1)
    elif blocks1 == blocks2:
        gt2 = 0
    elif blocks1 == [3] and all(b == 1 for b in blocks2):
        # 3^omega vs constant c (dim of trivial); 3^omega > 9 for omega>2
        c = sum(b * b for b in blocks2)
        gt2 = 1 if c <= 9 else None
    elif blocks2 == [3] and all(b == 1 for b in blocks1):
        c = sum(b * b for b in blocks1)
        gt2 = -1 if c <= 9 else None
    elif blocks1 == [4] and all(b == 1 for b in blocks2):
        c = sum(b * b for b in blocks2)
        gt2 = 1 if c <= 16 else None
    elif blocks2 == [4] and all(b == 1 for b in blocks1):
        c = sum(b * b for b in blocks1)
        gt2 = -1 if c <= 16 else None
    return {"omega_eq_2_comparison": at2, "omega_gt_2_comparison": gt2}


# ---------------------------------------------------------------------------
# Moment-polytope exact certificates (membership side)
# ---------------------------------------------------------------------------

def p4_weighted_certificate():
    entries = [
        ((0, 0, 0), F(1, 4)),
        ((0, 1, 1), F(1, 6)),
        ((1, 0, 1), F(1, 12)),
        ((0, 2, 2), F(1, 12)),
        ((1, 1, 2), F(1, 6)),
        ((1, 2, 3), F(1, 4)),
    ]
    total = sum(w for _, w in entries)
    # Marginals: for each party, check each rest-fibre occurs at most once (diagonal Gram)
    marg = []
    for party in range(3):
        rest_map = {}
        diag = [F(0)] * 4
        for key, w in entries:
            rest = tuple(key[q] for q in range(3) if q != party)
            if rest in rest_map:
                raise ValueError("non-diagonal rest-fibre in p4 certificate")
            rest_map[rest] = key
            diag[key[party]] += w
        marg.append([frac_str(x) for x in diag])
    target = [
        [frac_str(F(1, 2)), frac_str(F(1, 2)), "0", "0"],
        [frac_str(F(1, 3)), frac_str(F(1, 3)), frac_str(F(1, 3)), "0"],
        ["1/4", "1/4", "1/4", "1/4"],
    ]
    return {
        "entries": [
            {"key": list(k), "squared_weight": frac_str(w)} for k, w in entries
        ],
        "weights_sum": frac_str(total),
        "weights_sum_is_one": total == 1,
        "marginal_diagonals": marg,
        "target_marginals": target,
        "marginals_match_target": marg == target,
        "all_rest_fibres_unique": True,
    }


def uniform_point_ranks(c: int):
    return {
        "c": c,
        "formula": "(u_2 | u_{c-1} | u_c)",
        "first_rank": 2,
        "second_rank": c - 1,
        "third_rank": c,
        "first_length": c,
        "second_length": c,
        "third_length": c,
        "rational_coordinates": {
            "first": [frac_str(F(1, 2) if i < 2 else F(0)) for i in range(c)],
            "second": [frac_str(F(1, c - 1) if i < c - 1 else F(0)) for i in range(c)],
            "third": [frac_str(F(1, c)) for i in range(c)],
        },
    }


# ---------------------------------------------------------------------------
# Non-flat balanced matched-spectrum 4-party family (exact pair)
# ---------------------------------------------------------------------------

PHI_M0 = (3, 1, 1, 0, 0, 2, 2, 3, 2, 0, 3, 3, 2, 0, 1, 1)
SIGNS_M0 = (1, 1, 1, -1, -1, 1, 1, -1, -1, -1, -1, 1, -1, 1, -1, 1)
PHI_M1 = (2, 0, 2, 1, 0, 1, 2, 2, 0, 3, 3, 1, 3, 3, 1, 0)
SIGNS_M1 = (1, -1, -1, 1, 1, 1, -1, 1, -1, 1, 1, -1, -1, 1, 1, 1)


def tensor_function_lift(phi: Sequence[int], signs: Sequence[int]):
    supp: Dict[Tuple[int, ...], Fraction] = {}
    for a in range(4):
        for b in range(4):
            idx = 4 * a + b
            c = a ^ b
            dt = phi[idx]
            supp[(a, b, c, dt)] = F(signs[idx])
    return (4, 4, 4, 4), supp, "Q"


def partial_transpose_rank_4party(supp: Dict[Tuple[int, ...], Fraction]) -> int:
    """Exact rank over Q of rho_{01}^{T_1} (16x16 integer/rational matrix)."""
    rho = [[[ [F(0) for _ in range(4)] for _ in range(4)] for _ in range(4)] for _ in range(4)]  # i0,i1,j0,j1
    # sum over i2,i3 T[i0,i1,i2,i3] * T[j0,j1,i2,i3]
    by_rest = defaultdict(list)
    items = sorted(supp.items())
    for key, val in items:
        by_rest[(key[2], key[3])].append((key[0], key[1], val))
    rho4 = [[[[F(0) for _ in range(4)] for _ in range(4)] for _ in range(4)] for _ in range(4)]
    for rest, lst in by_rest.items():
        for i0, i1, v1 in lst:
            for j0, j1, v2 in lst:
                rho4[i0][i1][j0][j1] += v1 * v2
    # partial transpose on party 1: P[i0][j1][j0][i1] = rho[i0][i1][j0][j1]
    P = [[[[F(0) for _ in range(4)] for _ in range(4)] for _ in range(4)] for _ in range(4)]
    for i0 in range(4):
        for i1 in range(4):
            for j0 in range(4):
                for j1 in range(4):
                    P[i0][j1][j0][i1] = rho4[i0][i1][j0][j1]
    rows = []
    for i0 in range(4):
        for i1 in range(4):
            row = []
            for j0 in range(4):
                for j1 in range(4):
                    row.append(P[i0][i1][j0][j1])
            rows.append(row)
    return matrix_rank_field(rows, "Q")


def profile_signature_exact(dims, supp):
    prof = complete_profile(dims, supp, "Q")
    sig = {}
    for mask, rep in prof.items():
        sig[mask] = (rep["rank"], rep["flat"], rep["trace"], tuple(rep["diagonal_nonzero_entries"] or []))
    return sig, prof


# ---------------------------------------------------------------------------
# Provenance helpers / self checks
# ---------------------------------------------------------------------------

def startup_provenance_report():
    return {
        "web_search": [
            {"response_id": "my0y5wjgue2tuw", "provider": "openai/exa",
             "topic": "omega lower bound / Strassen asymptotic rank Q~"},
            {"response_id": "my0y5qoy5ao0lr", "provider": "exa",
             "topic": "CVZ restriction preorder / twisted group algebra"},
            {"response_id": "my0y64woyyz9j6", "provider": "exa",
             "topic": "Strassen Q~(M_2)=4 and asymptotic subrank direct sums"},
            {"response_id": "my0ym3s4xw81yg", "provider": "exa",
             "topic": "Strassen 1987 Q~(MM_m)=m^2"},
        ],
        "fetch_content": [
            {"response_id": "my0y61ylsoy7sg", "url": "https://arxiv.org/abs/1709.07851"},
            {"response_id": "my0y61ud52pwtn", "url": "https://arxiv.org/abs/2503.22633"},
            {"response_id": "my0y61pktrblul", "url": "https://arxiv.org/abs/2601.21553"},
            {"response_id": "my0y64ll6xehnf", "url": "https://arxiv.org/html/2503.22633v1"},
            {"response_id": "my0y7mfc6qsqeg", "url": "https://arxiv.org/abs/2604.01386"},
            {"response_id": "my0y7pm4xyvch4", "url": "https://arxiv.org/html/2604.01386v2"},
            {"response_id": "my0yqmwz48jhoc", "url": "https://arxiv.org/abs/2411.15789"},
            {"response_id": "my0yqox7tiffeh",
             "url": "https://www.math.ias.edu/~avi/PUBLICATIONS/Wigderson_Zuiddam_Final_2025.pdf"},
            {"response_id": "my0ym3oqwxi21j", "url": "https://arxiv.org/abs/1709.07851v3"},
            {"response_id": "my0ystfj6zui2p", "url": "https://arxiv.org/abs/1704.07170"},
            {"response_id": "my0ysxhqw3c502", "url": "https://arxiv.org/html/1709.07851v3"},
        ],
    }


def caps_report():
    return {
        "groups": ["F_2^2", "F_2^3", "D_4", "Z_3^2", "F_2^4"],
        "max_order": 16,
        "max_support_3party": 256,
        "max_support_4party": 256,
        "labelled_cuts_3party": 6,
        "labelled_cuts_4party": 14,
        "algebra_matrix_size_max": 8,
        "algebra_centre_system_rows_max": 256,
        "functional_lift_tensor_support": 16,
        "partial_transpose_matrix_dim": 16,
        "note": ("bounded exact computations certify finite facts only; no finite cap "
                 "is promoted to an unbounded/asymptotic theorem"),
    }


def definitions_report():
    return {
        "parties_3party": [0, 1, 2],
        "parties_4party": [0, 1, 2, 3],
        "fields": "Q and Q(zeta_3) exact; GF(2) for group arithmetic; C for cited asymptotic statements",
        "A_G_alpha": "sum_{a,b in G} alpha(a,b) |a,b,a*b> (multiplication tensor of C^alpha[G])",
        "T_G_alpha": "sum_{a,b in G} alpha(a,b) |a,b,a*b,(a*b)^(-1)> (4-party duplicated-output tensor)",
        "restriction": "S <= T iff S = (x_i A_i) T with linear A_i (GL preorder if all A_i invertible)",
        "asymptotic_restriction": "S <~ T iff S^{tensor n} <= T^{tensor (n+o(n))}",
        "spectral_point": ("normalised restriction-monotone additive-under-direct-sum "
                           "multiplicative-under-tensor-product functional (CVZ/Sec.1.2)"),
        "Q_tilde": "lim_n Q(T^{tensor n})^{1/n} = min over spectral points xi(T)",
        "R_tilde": "lim_n R(T^{tensor n})^{1/n} = max over spectral points xi(T)",
        "moment_polytope": "Delta(T) = closure spec(mu(S)) for S in closure(GL.T) (2503.22633 Def 1.1)",
        "omega": "infimum of tau such that n x n matrix multiplication has tensor rank O(n^tau); omega = log_2 R~(MM_2)",
        "declared_regimes": ["omega = 2 (open hypothesis)", "omega > 2 (open hypothesis)"],
        "status_labels": ["proved", "independently reproduced", "conditional", "open", "refuted"],
    }
