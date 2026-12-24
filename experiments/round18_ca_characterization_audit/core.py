"""Independent exact core (audit lane): my own arithmetic, no sibling code.

Ring: R_n = GF(2)[S]/(S^n+1).  Mask bit e = coeff of S^e.
Multiplication by explicit cyclic convolution; inversion by GF(2) Gaussian
elimination on the circulant matrix (independent of any EEA).
"""
from fractions import Fraction
from math import gcd, comb

# ---------- ring ----------
def sup(a, n):
    return tuple(e for e in range(n) if (a >> e) & 1)

def wt(a):
    return bin(a).count("1")

def rot(a, t, n):
    t %= n
    if t == 0:
        return a
    m = (1 << n) - 1
    return ((a << t) | (a >> (n - t))) & m

def mul(a, b, n):
    r = 0
    for e in sup(b, n):
        r ^= rot(a, e, n)
    return r

def dec(a, m, n):
    r = 0
    for e in sup(a, n):
        r ^= 1 << ((m * e) % n)
    return r

def rev(a, n):
    return dec(a, n - 1, n)

def units(n):
    return [m for m in range(1, n) if gcd(m, n) == 1]

def gf2_rank(rows):
    basis = []
    for x in rows:
        for b in basis:
            x = min(x, x ^ b)
        if x:
            basis.append(x)
            basis.sort(reverse=True)
    return len(basis)

def inv(a, n):
    """Inverse of a in R_n via GF(2) elimination; None if a is a non-unit."""
    cols = [rot(a, i, n) for i in range(n)]          # column i = S^i * a
    # solve sum x_i cols[i] = 1
    rows = []
    for bit in range(n):
        row = 0
        for i in range(n):
            if (cols[i] >> bit) & 1:
                row |= 1 << i
        rows.append([row, (1 >> bit) & 1])
    piv = []
    for r in rows:
        cur = r[0]
        rhs = r[1]
        for pc, prhs in piv:
            p = pc.bit_length() - 1
            if (cur >> p) & 1:
                cur ^= pc
                rhs ^= prhs
        if cur:
            piv.append((cur, rhs))
        elif rhs:
            return None
    if len(piv) < n:
        return None
    # back substitution
    pivot_at = {}
    for pc, prhs in piv:
        pivot_at[pc.bit_length() - 1] = (pc, prhs)
    sol = 0
    for p in sorted(pivot_at):
        pc, prhs = pivot_at[p]
        v = prhs
        for q in range(p):
            if (pc >> q) & 1 and (sol >> q) & 1:
                v ^= 1
        if v:
            sol |= 1 << p
    assert mul(a, sol, n) == 1 % (1 << n) or mul(a, sol, n) == 1
    return sol

def tau(a, n):
    i = inv(a, n)
    return None if i is None else rev(i, n)

# ---------- geometry / coordinates ----------
def rho(a, n):
    s = sup(a, n)
    return max((min(e, n - e) for e in s), default=0)

def ell(a, n):
    s = sorted(sup(a, n))
    if not s:
        return 0
    if len(s) == n:
        return n
    gaps = [(s[(i + 1) % len(s)] - s[i]) % n or n for i in range(len(s))]
    return n - max(gaps) + 1

def R_circ(a, n):
    return min(rho(dec(a, m, n), n) for m in units(n))

def R_tw(a, n):
    return min(ell(dec(a, m, n), n) // 2 for m in units(n))

def srep(e, n):
    return e if 2 * e <= n else e - n

def sspan(a, n):
    r = [srep(e, n) for e in sup(a, n)]
    return 0 if not r else max(r) - min(r)

def q_min_lin(a, n):
    return 1 << sspan(a, n)

def q_circ_lin(a, n):
    return 1 << min(sspan(dec(a, m, n), n) for m in units(n))

def orbit(a, n):
    return frozenset(dec(a, m, n) for m in units(n))

def aff_orbit(a, n):
    return frozenset(rot(dec(a, m, n), t, n) for m in units(n) for t in range(n))

def sigma_star(a, n):
    return min(sspan(rot(dec(a, m, n), t, n), n)
               for m in units(n) for t in range(n))

# ---------- graph code / cut rank / lambda ----------
def code_gens(a, n):
    """Generators of C_P = {(x, Px)} with input bits 0..n-1, output n..2n-1.

    (Px)_j = sum_e p_e x_{j+e}, so column i (x = e_i) has output bit j set
    iff (i - j) mod n in supp(p)  i.e. p_{(i-j) mod n} = 1.
    """
    gens = []
    for i in range(n):
        out = 0
        for j in range(n):
            if (a >> ((i - j) % n)) & 1:
                out |= 1 << j
        gens.append((1 << i) | (out << n))
    return gens

def cut_rank(a, n, B):
    return gf2_rank([g & B for g in code_gens(a, n)])

def lam(a, n, B):
    full = (1 << (2 * n)) - 1
    return cut_rank(a, n, B) + cut_rank(a, n, full ^ B) - n

def codewords(a, n):
    words = [0]
    for g in code_gens(a, n):
        words += [w ^ g for w in words]
    return words

def pt_rank(a, n, B):
    """Exact rank over Q of partial transpose of |T><T| (0/1 scaled) on B."""
    words = codewords(a, n)
    full = (1 << (2 * n)) - 1
    notB = full ^ B
    rows = {}
    for x in words:
        xb, xnb = x & B, x & notB
        for y in words:
            xp = xnb | (y & B)
            yp = (y & notB) | xb
            rows.setdefault(xp, set()).add(yp)
    return sparse_q_rank(rows)

def sparse_q_rank(rows):
    piv = {}
    for r, cols in rows.items():
        row = {c: Fraction(1) for c in cols}
        while row:
            c = min(row)
            f = row[c]
            if c in piv:
                for cc, val in piv[c].items():
                    nv = row.get(cc, Fraction(0)) - f * val
                    if nv:
                        row[cc] = nv
                    elif cc in row:
                        del row[cc]
            else:
                piv[c] = {cc: val / f for cc, val in row.items()}
                break
    return len(piv)

# ---------- reduced density / flat Gram spectrum ----------
def reduced_rho(a, n, A):
    """Exact reduced density matrix of |T><T| / 2^n on leg subset A.

    |T> = 2^{-n/2} sum_{x in C_P} |x>.  rho_A[P,Q] = 2^{-n} #{x in C_P : x|_A = P, ...}
    normalized trace 1 automatically since sum over x,y with x|A=y|A.
    """
    words = codewords(a, n)
    notA = ((1 << (2 * n)) - 1) ^ A
    # index of leg set A is compressed bit positions
    pos = [i for i in range(2 * n) if (A >> i) & 1]
    def compress(v):
        r = 0
        for k, i in enumerate(pos):
            if (v >> i) & 1:
                r |= 1 << k
        return r
    # rho_A[P,Q] = 2^{-n} * #{x in C: x|A=P and x|A=Q}?  No:
    # |T><T| = 2^{-n} sum_{x,y in C} |x><y|; tracing out A^c keeps terms with
    # x|_{A^c} = y|_{A^c}, giving rho_A[P,Q] = 2^{-n} #{x,y in C : x|A=P, y|A=Q, x|A^c=y|A^c}.
    bysuffix = {}
    for x in words:
        bysuffix.setdefault(x & notA, []).append(compress(x))
    dim = 1 << len(pos)
    M = [[Fraction(0)] * dim for _ in range(dim)]
    for suf, lst in bysuffix.items():
        for p in lst:
            for q in lst:
                M[p][q] += 1
    for i in range(dim):
        for j in range(dim):
            M[i][j] /= (1 << n)
    return M

def dense_rank_frac(M):
    M = [row[:] for row in M]
    R = len(M)
    C = len(M[0]) if R else 0
    r = 0
    for c in range(C):
        p = None
        for i in range(r, R):
            if M[i][c]:
                p = i
                break
        if p is None:
            continue
        M[r], M[p] = M[p], M[r]
        pv = M[r][c]
        for i in range(R):
            if i != r and M[i][c]:
                f = M[i][c] / pv
                for j in range(C):
                    M[i][j] -= f * M[r][j]
        r += 1
    return r

# ---------- Boolean rules on a cyclic ring of size n ----------
def apply_r1(tt, x, n):
    """Apply a radius-1 Boolean rule (3-bit truth table) on the ring Z_n."""
    out = 0
    for i in range(n):
        idx = (((x >> ((i - 1) % n)) & 1) << 2) | (((x >> i) & 1) << 1) \
            | ((x >> ((i + 1) % n)) & 1)
        if (tt >> idx) & 1:
            out |= 1 << i
    return out

def dep_radius_map(table, n):
    """Circular dependency radius of a translation-invariant map table.

    ``table[x]`` is the output bit vector on input ``x``.  Because the map is
    translation invariant, offset ``d`` is in the dependency set iff flipping
    input bit ``d`` can change output bit 0 (the whole-vector comparison would
    instead report the union of all rotated offsets).
    """
    b0 = [v & 1 for v in table]
    dep = []
    for d in range(n):
        for x in range(1 << n):
            if b0[x] != b0[x ^ (1 << d)]:
                dep.append(d)
                break
    return max((min(d, n - d) for d in dep), default=0)

# ---------- Myhill-Nerode on finite binary rules ----------
def rule_tt(offsets, F):
    W = len(offsets) - 1
    tt = 0
    for idx in range(1 << (W + 1)):
        bits = [(idx >> (W - i)) & 1 for i in range(W + 1)]
        if F(bits):
            tt |= 1 << idx
    return tt

def tt_eval(tt, bits):
    idx = 0
    for b in bits:
        idx = (idx << 1) | (b & 1)
    return (tt >> idx) & 1

def dep_set_of_tt(tt, W):
    d = []
    for j in range(W + 1):
        for idx in range(1 << (W + 1)):
            if ((tt >> idx) & 1) != ((tt >> (idx ^ (1 << (W - j)))) & 1):
                d.append(j)
                break
    return d

def q_nerode(tt, a, b, d):
    """Myhill-Nerode state classes for reduced rule on [a,b] at delay d."""
    W = b - a
    L = d - a
    if L < W:
        raise ValueError("infeasible delay")
    if L == 0:
        return 1
    ns = 1 << L
    mask = ns - 1
    def emit(w, v):
        seq = [(w >> (L - 1 - j)) & 1 for j in range(L)] + [v]
        return tt_eval(tt, seq[:W + 1])
    sig = {}
    cls = []
    for w in range(ns):
        s = (emit(w, 0), emit(w, 1))
        cls.append(sig.setdefault(s, len(sig)))
    while True:
        new = {}
        nc = []
        for w in range(ns):
            s = (cls[w], cls[(w << 1) & mask], cls[((w << 1) | 1) & mask])
            nc.append(new.setdefault(s, len(new)))
        if len(new) == len(set(cls)):
            return len(new)
        cls = nc

def q_reduced(tt, a, b):
    return q_nerode(tt, a, b, max(0, b))

def profile_classes(tt, a, b):
    """Count distinct suffix-profile signatures at d0=max(0,b)."""
    W = b - a
    d0 = max(0, b)
    L = d0 - a
    ns = 1 << L
    seen = set()
    for w in range(ns):
        bits = [(w >> (L - 1 - j)) & 1 for j in range(L)]
        comps = []
        for r in range(min(W, L), 0, -1):
            alpha = bits[L - r:]
            prof = []
            for u in range(1 << (W + 1 - r)):
                ub = [(u >> (W - r - j)) & 1 for j in range(W - r + 1)]
                prof.append(tt_eval(tt, alpha + ub))
            comps.append(tuple(prof))
        if L > W:
            for s in range(L - W):
                comps.append(tt_eval(tt, bits[s:s + W + 1]))
        seen.add(tuple(comps))
    return len(seen)

# ---------- 2D torus automorphisms ----------
def aut_2d(m, n):
    """Group automorphisms of Z_m x Z_n as pairs of images of generators."""
    def add(p, q):
        return ((p[0] + q[0]) % m, (p[1] + q[1]) % n)
    def order(p):
        a, b = p
        o = 1
        cur = p
        while cur != (0, 0):
            cur = add(cur, p)
            o += 1
        return o
    pts = [(i, j) for i in range(m) for j in range(n)]
    els = [p for p in pts if p != (0, 0)]
    cands = []
    for u in els:
        if order(u) == m:
            cands.append(("r", u))
    candv = [v for v in els if order(v) == n]
    mats = []
    for u in els:
        if order(u) != m:
            continue
        for v in candv:
            img = {}
            ok = True
            for i in range(m):
                for j in range(n):
                    p = ((i * u[0] + j * v[0]) % m, (i * u[1] + j * v[1]) % n)
                    img[(i, j)] = p
            if len(set(img.values())) == len(pts):
                mats.append((u, v))
    return mats

def vol_aut(supp, m, n):
    best = None
    for u, v in aut_2d(m, n):
        rr = 0
        rc = 0
        for (i, j) in supp:
            x = (i * u[0] + j * v[0]) % m
            y = (i * u[1] + j * v[1]) % n
            rr = max(rr, min(x, m - x))
            rc = max(rc, min(y, n - y))
        val = (2 * rr + 1) * (2 * rc + 1)
        if best is None or val < best:
            best = val
    return best
