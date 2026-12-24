"""Exact core for lane ``round18_tensor_subrank5``.

All arithmetic uses Python integers, ``fractions.Fraction`` and Gaussian
rationals ``Q(i)`` represented as pairs of Fractions.  No floating point,
randomness, wall clock, third-party numerical library or sibling-lane import.
Bounded finite computations carry declared caps and certify finite facts only.
"""

from fractions import Fraction
from itertools import combinations, product, permutations
from math import gcd, comb

F = Fraction

# ---------------------------------------------------------------------------
# Caps and tensor catalogue
# ---------------------------------------------------------------------------

CAPS = {
    "max_support": 512,
    "max_local_dim": 8,
    "max_labelled_cuts_canonical": 7,
    "gram_side_cap": 16,
    "max_koszul_dim": 9,
    "max_koszul_p": 8,
    "max_box_local_dim_small": 4,
    "box_exhaustive_complement_order": 8,
    "max_tensor_power": 2,
    "sources": ["Ilten-Teitler 2015/2016", "Krishna-Makam 2018",
                "CVZ 2018", "GZ25 as cited text only"],
}

PHI_M0 = (3, 1, 1, 0, 0, 2, 2, 3, 2, 0, 3, 3, 2, 0, 1, 1)
SIGNS_M0 = (1, 1, 1, -1, -1, 1, 1, -1, -1, -1, -1, 1, -1, 1, -1, 1)
PHI_M1 = (2, 0, 2, 1, 0, 1, 2, 2, 0, 3, 3, 1, 3, 3, 1, 0)
SIGNS_M1 = (1, -1, -1, 1, 1, 1, -1, 1, -1, 1, 1, -1, -1, 1, 1, 1)

SIX_BOX = [[0, 1], [0, 3], [0, 3], [0, 2]]


# ---------------------------------------------------------------------------
# Exact integer linear algebra (sparse dict rows)
# ---------------------------------------------------------------------------

def rank_int_rows(row_dicts):
    """Exact rank over Q of a matrix given as a list of {col: int} dicts."""
    rows = [dict(r) for r in row_dicts]
    n = len(rows)
    cols = sorted({c for r in rows for c in r})
    r = 0
    for c in cols:
        piv = None
        for i in range(r, n):
            if rows[i].get(c, 0) != 0:
                piv = i
                break
        if piv is None:
            continue
        rows[r], rows[piv] = rows[piv], rows[r]
        pv = rows[r][c]
        for i in range(n):
            if i == r:
                continue
            f = rows[i].get(c, 0)
            if f == 0:
                continue
            di, dr = rows[i], rows[r]
            new = {}
            for k, v in di.items():
                val = pv * v - f * dr.get(k, 0)
                if val:
                    new[k] = val
            for k, v in dr.items():
                if k not in di:
                    val = -f * v
                    if val:
                        new[k] = val
            if new:
                g = 0
                for v in new.values():
                    g = gcd(g, abs(v))
                if g > 1:
                    new = {k: v // g for k, v in new.items()}
            rows[i] = new
        r += 1
        if r == n:
            break
    return r


def rank_dense_frac(rows):
    """Exact rank over Q of a dense Fraction/int matrix (small sizes)."""
    A = [[F(x) for x in row] for row in rows]
    if not A:
        return 0
    m, n = len(A), len(A[0])
    r = 0
    for c in range(n):
        piv = None
        for i in range(r, m):
            if A[i][c] != 0:
                piv = i
                break
        if piv is None:
            continue
        A[r], A[piv] = A[piv], A[r]
        pv = A[r][c]
        A[r] = [x / pv for x in A[r]]
        for i in range(m):
            if i != r and A[i][c] != 0:
                f = A[i][c]
                A[i] = [A[i][j] - f * A[r][j] for j in range(n)]
        r += 1
        if r == m:
            break
    return r


def det_dense_frac(rows):
    """Exact determinant over Q of a dense square matrix (small sizes)."""
    A = [[F(x) for x in row] for row in rows]
    n = len(A)
    det = F(1)
    for c in range(n):
        piv = None
        for i in range(c, n):
            if A[i][c] != 0:
                piv = i
                break
        if piv is None:
            return F(0)
        if piv != c:
            A[c], A[piv] = A[piv], A[c]
            det = -det
        pv = A[c][c]
        det *= pv
        for i in range(c + 1, n):
            if A[i][c] != 0:
                f = A[i][c] / pv
                for j in range(c, n):
                    A[i][j] -= f * A[c][j]
    return det


# ---------------------------------------------------------------------------
# Rational tensor constructors (integer coefficients)
# ---------------------------------------------------------------------------

def gf4_mul(a, b):
    x0, x1 = a & 1, (a >> 1) & 1
    y0, y1 = b & 1, (b >> 1) & 1
    c0 = (x0 * y0 ^ x1 * y1) & 1
    c1 = (x0 * y1 ^ x1 * y0 ^ x1 * y1) & 1
    return c0 | (c1 << 1)


def oa_tensor(minus=False):
    supp = {}
    for i in range(4):
        for j in range(4):
            val = -1 if (minus and i == 0 and j == 0) else 1
            supp[(i, j, i ^ j, gf4_mul(i, 2) ^ j)] = val
    return "OA_minus" if minus else "OA_plus", supp, (4, 4, 4, 4)


def function_lift(phi, signs, key):
    supp = {}
    for a in range(4):
        for b in range(4):
            idx = 4 * a + b
            supp[(a, b, a ^ b, phi[idx])] = int(signs[idx])
    return key, supp, (4, 4, 4, 4)


def t_sk_tensor():
    A = [{(1, 2): 1, (2, 1): -1},
         {(2, 0): 1, (0, 2): -1},
         {(0, 1): 1, (1, 0): -1}]
    supp = {}
    for a in range(3):
        for (b, c), v in A[a].items():
            supp[(a, b, c)] = int(v)
    return "T_sk", supp, (3, 3, 3)


def s_prime_tensor():
    Ns = [{(0, 0): 1, (1, 1): 1},
          {(0, 1): 1, (2, 2): 1},
          {(1, 2): 1, (2, 0): 1}]
    supp = {}
    for a in range(3):
        for (b, c), v in Ns[a].items():
            supp[(a, b, c)] = int(v)
    return "S_prime", supp, (3, 3, 3)


def alt3_tensor():
    supp = {}
    for perm in permutations(range(3)):
        inv = sum(1 for i in range(3) for j in range(i + 1, 3)
                  if perm[i] > perm[j])
        supp[perm] = -1 if inv % 2 else 1
    return "Alt3", supp, (3, 3, 3)


def u3_tensor():
    supp = {}
    for j in (1, 2):
        for p in range(3):
            t = [0, 0, 0]
            other = [q for q in range(3) if q != p]
            t[p] = 0
            t[other[0]] = j
            t[other[1]] = j
            supp[tuple(t)] = 1
    return "U3", supp, (3, 3, 3)


def unit_tensor(r, k=3):
    return "<%d>_%d" % (r, k), {tuple([j] * k): 1 for j in range(r)}, tuple([r] * k)


def k4_tensor():
    """CVZ graph tensor T_2(C_4) on local dimensions (4,4,4,4), support 16."""
    supp = {}
    for i1 in range(2):
        for i2 in range(2):
            for i3 in range(2):
                for i4 in range(2):
                    supp[(2 * i1 + i2, 2 * i2 + i3,
                          2 * i3 + i4, 2 * i4 + i1)] = 1
    return "K4", supp, (4, 4, 4, 4)


def tensor_power(supp, dims, n=2):
    """Kronecker tensor power with coordinate labels k1*d + k2."""
    cur, cd = dict(supp), tuple(dims)
    for _ in range(n - 1):
        out = {}
        for k1, v1 in cur.items():
            for k2, v2 in supp.items():
                nk = tuple(k1[i] * dims[i] + k2[i] for i in range(len(dims)))
                out[nk] = out.get(nk, 0) + v1 * v2
        out = {k: v for k, v in out.items() if v}
        cur, cd = out, tuple(cd[i] * dims[i] for i in range(len(dims)))
    return cur, cd


# ---------------------------------------------------------------------------
# Group tables, D4/Q8 tensors, Q(i) arithmetic and Wedderburn map
# ---------------------------------------------------------------------------

def group_d4():
    out = []
    for x in range(8):
        row = []
        for y in range(8):
            s1, r1 = x // 4, x % 4
            s2, r2 = y // 4, y % 4
            r = (r1 + (r2 if s1 == 0 else -r2)) % 4
            row.append((s1 ^ s2) * 4 + r)
        out.append(row)
    return out


def group_q8():
    tab = {(0, u): (0, u) for u in range(4)}
    for u in range(4):
        tab[(u, 0)] = (0, u)
    tab.update({(1, 1): (1, 0), (2, 2): (1, 0), (3, 3): (1, 0),
                (1, 2): (0, 3), (2, 1): (1, 3), (2, 3): (0, 1),
                (3, 2): (1, 1), (3, 1): (0, 2), (1, 3): (1, 2)})
    out = []
    for x in range(8):
        row = []
        for y in range(8):
            sx = 1 if x // 4 == 0 else -1
            ux = x % 4
            sy = 1 if y // 4 == 0 else -1
            uy = y % 4
            sgn, u = tab[(ux, uy)]
            s = sx * sy * (1 if sgn == 0 else -1)
            row.append((0 if s == 1 else 1) * 4 + u)
        out.append(row)
    return out


def group_inverses(M):
    n = len(M)
    out = []
    for g in range(n):
        inv = None
        for h in range(n):
            if M[g][h] == 0 and M[h][g] == 0:
                inv = h
                break
        out.append(inv)
    return out


def group_axioms(M):
    assoc = all(M[M[a][b]][c] == M[a][M[b][c]]
                for a in range(8) for b in range(8) for c in range(8))
    inv = group_inverses(M)
    iok = all(inv[i] is not None and M[i][inv[i]] == 0 and M[inv[i]][i] == 0
              for i in range(8))
    return {"associative": bool(assoc), "inverses": bool(iok),
            "ok": bool(assoc and iok)}


def group_tensor(M):
    inv = group_inverses(M)
    supp = {}
    for a in range(8):
        for b in range(8):
            for c in range(8):
                supp[(a, b, c, inv[M[M[a][b]][c]])] = 1
    return supp, (8, 8, 8, 8)


# --- Q(i) = {a + b i : a,b in Q}, i^2 = -1 -------------------------------

Q0 = (F(0), F(0))
Q1 = (F(1), F(0))


def qi(a, b=0):
    return (F(a), F(b))


def q_add(x, y):
    return (x[0] + y[0], x[1] + y[1])


def q_sub(x, y):
    return (x[0] - y[0], x[1] - y[1])


def q_mul(x, y):
    return (x[0] * y[0] - x[1] * y[1], x[0] * y[1] + x[1] * y[0])


def q_is_zero(x):
    return x[0] == 0 and x[1] == 0


def q_inv(x):
    n = x[0] * x[0] + x[1] * x[1]
    if n == 0:
        raise ZeroDivisionError("zero Gaussian rational")
    return (x[0] / n, -x[1] / n)


def q_str(x):
    a, b = x
    if b == 0:
        return str(a)
    if a == 0:
        return "%si" % (b,)
    return "%s%+si" % (a, b)


def rank_qi(rows):
    A = [[x for x in r] for r in rows]
    if not A:
        return 0
    m, n = len(A), len(A[0])
    r = 0
    for c in range(n):
        if r >= m:
            break
        piv = None
        for i in range(r, m):
            if not q_is_zero(A[i][c]):
                piv = i
                break
        if piv is None:
            continue
        A[r], A[piv] = A[piv], A[r]
        inv = q_inv(A[r][c])
        A[r] = [q_mul(x, inv) for x in A[r]]
        for i in range(m):
            if i != r and not q_is_zero(A[i][c]):
                f = A[i][c]
                A[i] = [q_sub(x, q_mul(f, y)) for x, y in zip(A[i], A[r])]
        r += 1
    return r


def mm2(A, B):
    return [[q_add(q_mul(A[i][0], B[0][j]), q_mul(A[i][1], B[1][j]))
             for j in range(2)] for i in range(2)]


def pow2(A, n):
    out = [[Q1, Q0], [Q0, Q1]]
    for _ in range(n):
        out = mm2(A, out)
    return out


def d4_chars():
    return [[(-1) ** (a * (g // 4) + b * (g % 4)) for g in range(8)]
            for a in (0, 1) for b in (0, 1)]


def d4_irreps():
    R = [[Q0, qi(-1)], [Q1, Q0]]
    S = [[Q1, Q0], [Q0, qi(-1)]]
    out = []
    for g in range(8):
        s, r = g // 4, g % 4
        A = pow2(R, r)
        if s:
            A = mm2(A, S)
        out.append(A)
    return out


def q8_unit_table():
    units = [(1, 'I'), (-1, 'I'), (1, 'i'), (-1, 'i'),
             (1, 'j'), (-1, 'j'), (1, 'k'), (-1, 'k')]
    tab = {('i', 'i'): (-1, 'I'), ('i', 'j'): (1, 'k'),
           ('i', 'k'): (-1, 'j'), ('j', 'i'): (-1, 'k'),
           ('j', 'j'): (-1, 'I'), ('j', 'k'): (1, 'i'),
           ('k', 'i'): (1, 'j'), ('k', 'j'): (-1, 'i'),
           ('k', 'k'): (-1, 'I')}

    def wmul(a, b):
        s1, u1 = a
        s2, u2 = b
        if u1 == 'I':
            return (s1 * s2, u2)
        if u2 == 'I':
            return (s1 * s2, u1)
        sgn, u = tab[(u1, u2)]
        return (s1 * s2 * sgn, u)
    return units, wmul


def q8_labeling(M):
    units, wmul = q8_unit_table()
    for perm in permutations(units[1:]):
        cand = [(1, 'I')] + list(perm)
        if all(wmul(cand[a], cand[b]) == cand[M[a][b]]
               for a in range(8) for b in range(8)):
            return cand
    raise ValueError("no quaternion labeling found")


def q8_irreps(M):
    labeling = q8_labeling(M)
    Mi = [[qi(0, 1), Q0], [Q0, qi(0, -1)]]
    Mj = [[Q0, Q1], [qi(-1), Q0]]
    out = []
    for g in range(8):
        s, u = labeling[g]
        base = [[qi(s), Q0], [Q0, qi(s)]]
        if u == 'i':
            out.append(mm2(base, Mi))
        elif u == 'j':
            out.append(mm2(base, Mj))
        elif u == 'k':
            out.append(mm2(mm2(base, Mi), Mj))
        else:
            out.append(base)
    return out


def q8_chars(M):
    out = []
    for f in product((1, -1), repeat=8):
        if all(f[M[a][b]] == f[a] * f[b]
               for a in range(8) for b in range(8)):
            out.append(list(f))
    return out


def wedderburn_matrix(chars, irreps):
    rows = [[qi(c) for c in ch] for ch in chars]
    for (a, b) in [(0, 0), (0, 1), (1, 0), (1, 1)]:
        rows.append([irreps[g][a][b] for g in range(8)])
    return rows


def apply_local_maps_qi(T, maps):
    cur = {k: (F(v), F(0)) for k, v in T.items()}
    for t, A in enumerate(maps):
        r = len(A)
        new = {}
        for key, val in cur.items():
            old = key[t]
            for p in range(r):
                c = A[p][old]
                if not q_is_zero(c):
                    nk = list(key)
                    nk[t] = p
                    nk = tuple(nk)
                    new[nk] = q_add(new.get(nk, Q0), q_mul(val, c))
        cur = {k: v for k, v in new.items() if not q_is_zero(v)}
    return cur


def wedderburn_report(M, key):
    if key == "D4":
        chars, irreps = d4_chars(), d4_irreps()
    else:
        chars, irreps = q8_chars(M), q8_irreps(M)
    Phi = wedderburn_matrix(chars, irreps)
    # homomorphism / character checks and span
    hom = all(irreps[M[a][b]] == mm2(irreps[a], irreps[b])
              for a in range(8) for b in range(8))
    chom = all(qi(chars[k][M[a][b]]) == q_mul(qi(chars[k][a]), qi(chars[k][b]))
               for k in range(4) for a in range(8) for b in range(8))
    span = [[irreps[g][a][b] for (a, b) in [(0, 0), (0, 1), (1, 0), (1, 1)]]
            for g in range(8)]
    T, dims = group_tensor(M)
    That = apply_local_maps_qi(T, [Phi, Phi, Phi, Phi])
    n_char = n_mat = mixed = 0
    char_ok = mat_ok = True
    for k, v in That.items():
        if all(x < 4 for x in k):
            n_char += 1
            want = qi(512) if len(set(k)) == 1 else Q0
            if v != want:
                char_ok = False
        elif all(x >= 4 for x in k):
            n_mat += 1
            kk = [x - 4 for x in k]
            ij = [(x // 2, x % 2) for x in kk]
            cond = all(ij[t][1] == ij[(t + 1) % 4][0] for t in range(4))
            want = qi(64) if cond else Q0
            if v != want:
                mat_ok = False
        else:
            mixed += 1
    # six-term box restriction via Phi rows
    maps = []
    for t in range(4):
        A = [[Q0] * 8 for _ in range(6)]
        for j in range(4):
            A[j] = list(Phi[j])
        for idx, lab in enumerate(SIX_BOX[t]):
            A[4 + idx] = list(Phi[4 + lab])
        maps.append(A)
    res = apply_local_maps_qi(T, maps)
    diag = {}
    diag_only = all(len(set(k)) == 1 for k in res)
    if diag_only:
        for k, v in res.items():
            diag[k[0]] = v
    coefs = [diag.get(p, Q0) for p in range(6)]
    six_ok = diag_only and len(res) == 6 and all(not q_is_zero(c) for c in coefs)
    return {
        "key": key,
        "phi_rank": rank_qi(Phi),
        "irrep_homomorphism": bool(hom),
        "character_homomorphisms": bool(chom),
        "irrep_span_rank": rank_qi(span),
        "transformed_support": len(That),
        "char_block_nonzero": n_char,
        "matrix_block_nonzero": n_mat,
        "mixed_nonzero": mixed,
        "char_block_is_512_unit4": bool(char_ok and n_char == 4),
        "matrix_block_is_64_K4": bool(mat_ok and n_mat == 16),
        "six_box_diagonal_only": bool(six_ok),
        "six_box_coefficients": [q_str(c) for c in coefs],
    }


# ---------------------------------------------------------------------------
# Profiles, flattening ranks, Gram flatness, monomial boxes
# ---------------------------------------------------------------------------

def flatten_rows(tensor, dims, mask):
    k = len(dims)
    S = [i for i in range(k) if (mask >> i) & 1]
    rest = [i for i in range(k) if not ((mask >> i) & 1)]
    row_keys = sorted({tuple(key[i] for i in S) for key in tensor})
    col_keys = sorted({tuple(key[i] for i in rest) for key in tensor})
    ridx = {x: i for i, x in enumerate(row_keys)}
    cidx = {x: i for i, x in enumerate(col_keys)}
    rows = [dict() for _ in row_keys]
    for key, val in tensor.items():
        r = ridx[tuple(key[i] for i in S)]
        c = cidx[tuple(key[i] for i in rest)]
        rows[r][c] = rows[r].get(c, 0) + int(val)
    return rows, len(row_keys), len(col_keys)


def flatten_rank(tensor, dims, mask):
    rows, nr, nc = flatten_rows(tensor, dims, mask)
    if nr == 0 or nc == 0:
        return 0
    return rank_int_rows(rows)


def mask_side_size(dims, mask):
    a = 1
    b = 1
    for i, d in enumerate(dims):
        if (mask >> i) & 1:
            a *= d
        else:
            b *= d
    return min(a, b)


def gram_flat_report(tensor, dims, mask):
    """Gram rank and flatness on the smaller side of a labelled cut."""
    k = len(dims)
    S = [i for i in range(k) if (mask >> i) & 1]
    rest = [i for i in range(k) if not ((mask >> i) & 1)]
    # choose the smaller side as left basis
    a = 1
    b = 1
    for i in S:
        a *= dims[i]
    for i in rest:
        b *= dims[i]
    if a > b:
        S, rest = rest, S
    basis = sorted({tuple(key[i] for i in S) for key in tensor})
    bidx = {x: i for i, x in enumerate(basis)}
    rows = [dict() for _ in basis]
    for key, val in tensor.items():
        i = bidx[tuple(key[i] for i in S)]
        rows[i][key] = rows[i].get(key, 0) + int(val)
    # Gram K[x,y] = sum_{rest r} T[x,r] T[y,r]
    # group support by rest coordinates
    by_rest = {}
    for key, val in tensor.items():
        r = tuple(key[i] for i in rest)
        x = bidx[tuple(key[i] for i in S)]
        by_rest.setdefault(r, []).append((x, int(val)))
    n = len(basis)
    G = [[F(0) for _ in range(n)] for _ in range(n)]
    for lst in by_rest.values():
        for x1, v1 in lst:
            for x2, v2 in lst:
                G[x1][x2] += F(v1 * v2)
    # exact rank over Q via dense Fraction
    rk = rank_dense_frac(G)
    trace = sum(G[i][i] for i in range(n))
    if rk == 0:
        flat = True
    else:
        c = trace / rk
        ok = True
        for i in range(n):
            for j in range(n):
                val = sum(G[i][t] * G[t][j] for t in range(n))
                if val != c * G[i][j]:
                    ok = False
                    break
            if not ok:
                break
        flat = ok
    return {"rank": rk, "trace": str(trace), "flat": bool(flat),
            "basis_size": n}


CANONICAL_MASKS = {3: [1, 3, 5], 4: [1, 3, 5, 7, 9, 11, 13]}


def profile_report(tensor, dims, gram=True):
    k = len(dims)
    masks = CANONICAL_MASKS[k]
    ranks = []
    flat_flags = []
    for m in masks:
        ranks.append(flatten_rank(tensor, dims, m))
        if gram and mask_side_size(dims, m) <= CAPS["gram_side_cap"]:
            gr = gram_flat_report(tensor, dims, m)
            flat_flags.append(gr["flat"])
        else:
            flat_flags.append(None)
    singleton_ranks = [flatten_rank(tensor, dims, 1 << i) for i in range(k)]
    concise = all(singleton_ranks[i] == dims[i] for i in range(k))
    connected = all(r > 1 for r in ranks)
    return {"canonical_masks": masks, "ranks": ranks,
            "flat_flags": flat_flags,
            "all_harnessed_flat": (all(x is True for x in flat_flags)
                                   if all(x is not None for x in flat_flags) else None),
            "singleton_ranks": singleton_ranks, "concise": bool(concise),
            "connected": bool(connected)}


def box_certificate(tensor, dims, subsets):
    """True monomial box: support in product box is exactly a matching."""
    r = len(subsets[0])
    if any(len(S) != r for S in subsets):
        return {"ok": False, "reason": "unequal subset sizes"}
    sets = [set(S) for S in subsets]
    inside = sorted([key for key in tensor
                     if all(key[t] in sets[t] for t in range(len(dims)))])
    if len(inside) != r:
        return {"ok": False, "r": r, "inside_count": len(inside),
                "inside": inside}
    ok = all(len({key[t] for key in inside}) == r for t in range(len(dims)))
    coefs = [tensor[key] for key in inside]
    return {"ok": bool(ok and all(c != 0 for c in coefs)), "r": r,
            "subsets": [list(S) for S in subsets], "inside": inside,
            "coefficients": coefs}


def true_monomial_box_search(tensor, dims, cap_dim=4):
    """Exhaustive true-box maximum for small local dimensions (cap_dim)."""
    if max(dims) > cap_dim:
        return {"searched": False, "reason": "local dimension above cap"}
    nodes = 0
    for r in range(min(dims), 0, -1):
        sets = [list(combinations(range(d), r)) for d in dims]
        for combo in product(*sets):
            nodes += 1
            cert = box_certificate(tensor, dims, combo)
            if cert["ok"]:
                return {"searched": True, "exhaustive": True, "best_r": r,
                        "witness": cert, "nodes": nodes,
                        "cap_hit": False}
    return {"searched": True, "exhaustive": True, "best_r": 0,
            "witness": None, "nodes": nodes, "cap_hit": False}


def group_tensor_size7_box_search(M):
    """Exhaustive complement search for a size-7 monomial box in T_G (|G|=8).

    Size 8 has all 8 labels selected per party so the product box contains all
    512 support terms, hence is impossible.  For r=7 the chosen subsets are
    complements of one label per party; all 8^4=4096 complement tuples are
    tested exactly.
    """
    inv = group_inverses(M)
    sols = [(a, b, c, inv[M[M[a][b]][c]])
            for a in range(8) for b in range(8) for c in range(8)]
    nodes = 0
    found = None
    counts = {}
    for a0 in range(8):
        for b0 in range(8):
            for c0 in range(8):
                for d0 in range(8):
                    nodes += 1
                    inside = [t for t in sols
                              if t[0] != a0 and t[1] != b0
                              and t[2] != c0 and t[3] != d0]
                    counts[len(inside)] = counts.get(len(inside), 0) + 1
                    if len(inside) == 7 and all(
                            len({t[p] for t in inside}) == 7
                            for p in range(4)):
                        found = [a0, b0, c0, d0]
                        break
                if found:
                    break
            if found:
                break
        if found:
            break
    return {"nodes": nodes, "cap_nodes": 4096, "exhaustive": True,
            "found_size7": found is not None, "witness_excluded": found,
            "inside_count_distribution": {str(k): v for k, v in sorted(counts.items())}}


# ---------------------------------------------------------------------------
# Koszul flattenings (exact integer sparse)
# ---------------------------------------------------------------------------

def koszul_matrix_sparse(tensor, dims, p):
    """K_p: Lambda^p A (x) B* -> Lambda^(p+1) A (x) C, rows as sparse dicts."""
    A, B, C = dims
    sets_p = list(combinations(range(A), p))
    sets_p1 = list(combinations(range(A), p + 1))
    rows_keys = [(I, b) for I in sets_p for b in range(B)]
    col_keys = [(J, c) for J in sets_p1 for c in range(C)]
    ridx = {x: i for i, x in enumerate(rows_keys)}
    cidx = {x: i for i, x in enumerate(col_keys)}
    rows = [dict() for _ in rows_keys]
    for (iA, b, c), val in tensor.items():
        if val == 0:
            continue
        for I in sets_p:
            if iA in I:
                continue
            seq = list(I) + [iA]
            inv = sum(1 for u in range(len(seq)) for v in range(u + 1, len(seq))
                      if seq[u] > seq[v])
            sign = -1 if inv % 2 else 1
            J = tuple(sorted(seq))
            r = ridx[(I, b)]
            col = cidx[(J, c)]
            rows[r][col] = rows[r].get(col, 0) + sign * int(val)
    return rows, len(rows_keys), len(col_keys)


def koszul_single_table(tensor, dims):
    out = []
    A = dims[0]
    for p in range(A):
        rows, nr, nc = koszul_matrix_sparse(tensor, dims, p)
        rk = rank_int_rows(rows) if nr and nc else 0
        div = comb(A - 1, p)
        out.append({"p": p, "rows": nr, "cols": nc, "rank": rk,
                    "divisor": div, "ratio": "%d/%d" % (rk, div) if div else None,
                    "ceil_bound": (rk + div - 1) // div if div else None})
    return out


def koszul_square_table(tensor, dims):
    sq, d2 = tensor_power(tensor, dims, 2)
    out = []
    A = d2[0]
    for p in range(A):
        rows, nr, nc = koszul_matrix_sparse(sq, d2, p)
        rk = rank_int_rows(rows) if nr and nc else 0
        div = comb(A - 1, p)
        out.append({"p": p, "rows": nr, "cols": nc, "rank": rk,
                    "divisor": div, "ratio": "%d/%d" % (rk, div) if div else None,
                    "ceil_bound": (rk + div - 1) // div if div else None})
    return {"square_support": len(sq), "square_dims": list(d2),
            "rows": out}


# ---------------------------------------------------------------------------
# 3-party slice-space certificates
# ---------------------------------------------------------------------------

def slice_matrices(tensor, dims, party=0):
    """Return slices M_a (matrix rows/cols are the other two parties)."""
    others = [i for i in range(3) if i != party]
    mats = []
    for a in range(dims[party]):
        M = [[0] * dims[others[1]] for _ in range(dims[others[0]])]
        for key, val in tensor.items():
            if key[party] == a:
                M[key[others[0]]][key[others[1]]] = int(val)
        mats.append(M)
    return mats


def slice_maxrank_witness(tensor, dims, coefs, party=0):
    mats = slice_matrices(tensor, dims, party)
    M = [[0] * dims[1] for _ in range(dims[1])]
    for c, A in zip(coefs, mats):
        for i in range(len(M)):
            for j in range(len(M[0])):
                M[i][j] += c * A[i][j]
    rk = rank_dense_frac(M)
    return {"coefs": list(coefs), "matrix": M, "rank": rk}


# ---------------------------------------------------------------------------
# 4-party OA invariants and partial transpose
# ---------------------------------------------------------------------------

def eps4_sign(a, b, c, d):
    if sorted((a, b, c, d)) != [0, 1, 2, 3]:
        return 0
    seq = [a, b, c, d]
    inv = sum(1 for i in range(4) for j in range(i + 1, 4) if seq[i] > seq[j])
    return -1 if inv % 2 else 1


def oa_invariant_I(tensor):
    """I(T) = sum T_a T_b T_c T_d prod_k eps[a_k,b_k,c_k,d_k]."""
    items = sorted(tensor.items())
    # precompute eps signs on 4-tuples of party values live in 0..3
    total = 0
    for ka, va in items:
        for kb, vb in items:
            for kc, vc in items:
                for kd, vd in items:
                    s = 1
                    for k in range(4):
                        e = eps4_sign(ka[k], kb[k], kc[k], kd[k])
                        if e == 0:
                            s = 0
                            break
                        s *= e
                    if s:
                        total += va * vb * vc * vd * s
    return total


def flatten_matrix_dense(tensor, dims, mask):
    rows, nr, nc = flatten_rows(tensor, dims, mask)
    M = [[0] * nc for _ in range(nr)]
    for i, row in enumerate(rows):
        for j, v in row.items():
            M[i][j] = v
    return M


def partial_transpose_rank_01(tensor, dims):
    """Exact rank over Q of rho_{01}^{T_1} (unormalised; dims all 4)."""
    # rho[(i0,i1),(j0,j1)] = sum_{i2,i3} T[i0,i1,i2,i3] T[j0,j1,i2,i3]
    by_rest = {}
    for key, val in tensor.items():
        by_rest.setdefault((key[2], key[3]), []).append((key[0], key[1], int(val)))
    rho = {}
    for lst in by_rest.values():
        for i0, i1, v1 in lst:
            for j0, j1, v2 in lst:
                k = (i0, i1, j0, j1)
                rho[k] = rho.get(k, 0) + v1 * v2
    # partial transpose on party 1: P[(i0,a),(j0,b)] = rho[(i0,b),(j0,a)]
    rows = [dict() for _ in range(16)]
    for (i0, a, j0, b), val in rho.items():
        # entry row (i0,a), col (j0,b)
        r = i0 * 4 + a
        c = j0 * 4 + b
        # rho[(i0,b),(j0,a)] is what we need; easier direct formula below
    rows = [dict() for _ in range(16)]
    # direct: sum over rest i2,i3: P[(i0,a),(j0,b)] = sum_{i2,i3} T[i0,b,i2,i3] T[j0,a,i2,i3]
    # (this is 01 partial transpose in the convention matching family)
    items = [(k, int(v)) for k, v in tensor.items()]
    for (ka, va) in items:
        for (kb, vb) in items:
            if ka[2] == kb[2] and ka[3] == kb[3]:
                # rho entry row (ka0,ka1) col (kb0,kb1); PT gives row (ka0,kb1) col(kb0,ka1)
                r = ka[0] * 4 + kb[1]
                c = kb[0] * 4 + ka[1]
                rows[r][c] = rows[r].get(c, 0) + va * vb
    return rank_int_rows(rows)


# ---------------------------------------------------------------------------
# Explicit rank decompositions
# ---------------------------------------------------------------------------

def alt3_five_term_check():
    """Exact 5-term decomposition of Alt3 (Krishna-Makam / Derksen form)."""
    e = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]

    def add(u, v):
        return [u[i] + v[i] for i in range(3)]

    def sub(u, v):
        return [u[i] - v[i] for i in range(3)]
    terms = [
        (add(e[1], e[2]), e[0], e[1], 1),
        (add(e[0], e[2]), e[1], e[0], -1),
        (e[1], add(e[0], e[2]), add(e[1], e[2]), -1),
        (sub(e[1], e[0]), e[2], add(add(e[0], e[1]), e[2]), 1),
        (e[0], add(e[1], e[2]), add(e[0], e[2]), 1),
    ]
    T = {}
    for u, v, w, c in terms:
        for a in range(3):
            for b in range(3):
                for cc in range(3):
                    key = (a, b, cc)
                    T[key] = T.get(key, 0) + c * u[a] * v[b] * w[cc]
    T = {k: v for k, v in T.items() if v}
    _, alt, _ = alt3_tensor()
    return {"term_count": len(terms), "equals_Alt3": bool(T == alt),
            "support": len(T), "terms": [
                {"u": list(u), "v": list(v), "w": list(w), "coef": c}
                for u, v, w, c in terms]}


def u3_four_term_check():
    """Exact rank-4 decomposition of U3 over Q(i) (symmetric-cube identity)."""
    # L^tensor3 for L=(l0,l1,l2) has entry l0^a l1^b l2^c
    Ls = [
        (qi(1), qi(2), qi(0)),
        (qi(1), qi(-2), qi(0)),
        (qi(-1), qi(0), qi(0, 2)),
        (qi(-1), qi(0), qi(0, -2)),
    ]
    eight = qi(8)
    inv8 = q_inv(eight)
    def qpow(x, n):
        out = Q1
        for _ in range(n):
            out = q_mul(out, x)
        return out
    T = {}
    for L in Ls:
        for a in range(3):
            for b in range(3):
                for c in range(3):
                    key = (a, b, c)
                    val = q_mul(inv8, q_mul(L[a], q_mul(L[b], L[c])))
                    T[key] = q_add(T.get(key, Q0), val)
    T = {k: v for k, v in T.items() if not q_is_zero(v)}
    _, u3, _ = u3_tensor()
    want = {k: qi(v) for k, v in u3.items()}
    dense = {}
    for k in set(T) | set(want):
        dense[k] = q_sub(T.get(k, Q0), want.get(k, Q0))
    ok = all(q_is_zero(v) for v in dense.values())
    return {"term_count": 4, "matches_U3_over_Qi": bool(ok),
            "field": "Q(i)", "coefficients": "1/8",
            "support": len(T)}
